"""Define board footprints and connections from the project's pin table."""

from collections import defaultdict
import csv
import json
import os
from pathlib import Path
import subprocess

from lands import footprint, lug, R, C

HERE=Path(__file__).resolve().parent
DATA=HERE/'records'
OUT=Path(os.getenv('S1_BOARD',HERE/'build'))/'eletrica'/'placas'
LIB=OUT/'Samara.pretty'
CLI=os.getenv('KICAD_CLI','kicad-cli')


def read(name):
    with (DATA/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def coords(p):
    x,y=p
    return f'{x+80:.5f} {y+60:.5f}'


def rectangle(a,b,layer='Edge.Cuts'):
    return (f'(gr_rect(start {coords(a)})(end {coords(b)})(stroke(width .08)(type default))'
            f'(fill no)(layer "{layer}"))')


def rotate(x,y,angle):
    assert angle%90==0
    return [(x,y),(y,-x),(-x,-y),(-y,x)][(angle//90)%4]


class Board:
    def __init__(self,name,w,h,thickness,ground):
        self.name=name
        self.size=(w,h)
        self.holes=[]
        self.thickness=thickness
        self.ground=ground
        self.parts={}
        self.pads={}
        self.nets={}
        self.items=[]
        self.links=[]
        self.contact_areas={}
        self.wires=[]
        self.values={p['ref']:p['value'] for p in read('electrical')}
        self.parts_net=defaultdict(dict)
        for row in read('wires'):
            self.parts_net[row['ref']][row['pin']]=row['net']
        self.dir=OUT/name
        self.dir.mkdir(parents=True,exist_ok=True)
        LIB.mkdir(exist_ok=True)
        self.items.append(rectangle((0,0),self.size))

    def net(self,key):
        return self.nets.setdefault(key,len(self.nets)+1)

    def part(self,ref,x,y,angle=0,land=None,connector=None):
        land=land or {'R':R,'C':C}[ref[0]]
        names=connector or self.parts_net[ref]
        assert ref not in self.parts and set(names)=={str(row[0]) for row in land.pads},(ref,names)
        pins={}
        for n,u,v,w,h in land.pads:
            name=names[str(n)]
            key=f'{ref}.{n}'
            dx,dy=rotate(u,v,angle)
            if angle%180:
                w,h=h,w
            self.pads[key]=(name,(round(x+dx,5),round(y+dy,5)),w,h)
            pins[n]='' if name=='-' else f'(net {self.net(name)} "{name}")'
        a,b=land.body
        if angle%180:
            a,b=b,a
        bounds=[(x-a/2,y-b/2,x+a/2,y+b/2)]
        for pad,(_,pos,u,v) in self.pads.items():
            if pad.startswith(ref+'.'):
                bounds.append((pos[0]-u/2,pos[1]-v/2,pos[0]+u/2,pos[1]+v/2))
        self.contact_areas[ref]=bounds
        value=self.values.get(ref,names.get("1",""))
        self.parts[ref]=dict(land=land.name,x=x,y=y,angle=angle,value=value,body=[a,b],mark=land.marker)
        self.items.append(footprint(land,ref,value,(x+80,y+60,angle),pins))
        (LIB/(land.name+'.kicad_mod')).write_text(footprint(land,'REF**',land.name,(0,0,0),{}))

    def pad(self,ref,x,y,net,to,width=1.25,height=1.7):
        self.part(ref,x,y,land=lug(width,height),connector={'1':net})
        self.wires.append(dict(board=self.name,lug=ref,net=net,destination=to,x_mm=x,y_mm=y))

    def row(self,dest,signals,start,x,y,pitch=2,vertical=False,width=1.25,height=1.7):
        for i,n in enumerate(signals.split()):
            u,v=(x,y+i*pitch) if vertical else (x+i*pitch,y)
            self.pad(f'WP{start+i}',u,v,n,dest,height if vertical else width,width if vertical else height)

    def text(self,value,x,y,size=.65,angle=0,layer='F.SilkS'):
        self.items.append(f'(gr_text "{value}" (at {coords((x,y))} {angle}) (layer "{layer}") '
                          f'(effects(font(size {size} {size})(thickness .115))))')

    def hole(self,x,y,d):
        self.holes.append((x,y,d))
        self.items.append(f'(gr_circle(center {coords((x,y))})(end {coords((x+d/2,y))})'
                          '(stroke(width .08)(type default))(fill no)(layer "Edge.Cuts"))')

    def path(self,*nodes,width=.2,layer='F.Cu',net=None):
        points=[]
        for node in nodes:
            if isinstance(node,str):
                key=node+'.1' if '.' not in node else node
                name,point,_,_=self.pads[key]
                assert name!='-' and (net is None or name==net),(self.name,net,key,name)
                net=name
            else:
                point=node
            if not points or point!=points[-1]:
                points.append(point)
        assert net and len(points)>1
        for a,b in zip(points,points[1:]):
            self.items.append(f'(segment(start {coords(a)})(end {coords(b)})(width {width})'
                              f'(layer "{layer}")(net {self.net(net)}))')
        self.links.append([net,width,layer,points])

    def via(self,x,y,net,d=.62,drill=.30):
        self.items.append(f'(via (at {coords((x,y))})(size {d})(drill {drill})(layers "F.Cu" "B.Cu")'
                          f'(net {self.net(net)}))')
        self.links.append([net,d,'via',[(x,y)]])
        return x,y

    def gnd(self,pin,x,y,width=.3):
        self.path(pin,self.via(x,y,self.ground),net=self.ground,width=width)

    def plane(self):
        w,h=self.size
        points=' '.join(f'(xy {coords(p)})' for p in [(0,0),(w,0),(w,h),(0,h)])
        self.items.append(f'(zone (net {self.net(self.ground)})(net_name "{self.ground}")'
                          '(layer "B.Cu")(hatch edge .5)(connect_pads yes(clearance .22))'
                          '(min_thickness .2)(fill yes(thermal_gap .3)(thermal_bridge_width .4))'
                          f'(polygon(pts {points})))')

    def save(self):
        design={'rules':dict(min_clearance=.17,min_track_width=.16,min_copper_edge_clearance=.30,
                  min_through_hole_diameter=.25,min_via_diameter=.55,min_via_annular_width=.13,
                  min_hole_clearance=.22,min_hole_to_hole=.25,min_text_height=.55,min_text_thickness=.1)}
        project={'board':{'design_settings':design},'net_settings':{'classes':[{'name':'Default',
                 'clearance':.17,'track_width':.2,'via_diameter':.62,'via_drill':.3}]}}
        base=self.dir/self.name
        base.with_suffix('.kicad_pro').write_text(json.dumps(project,indent=2)+'\n')
        (self.dir/'fp-lib-table').write_text('(fp_lib_table (version 7)(lib(name "Samara")(type "KiCad")'
            '(uri "${KIPRJMOD}/../Samara.pretty")(options "")(descr "S1")))\n')
        pcb=base.with_suffix('.kicad_pcb')
        spec=[f'(kicad_pcb (version 20241229)(generator "samara")(general(thickness {self.thickness}))'
              '(paper "A4")(layers(0 "F.Cu" signal)(2 "B.Cu" signal)(13 "F.Paste" user)'
              '(5 "F.SilkS" user)(7 "B.SilkS" user)(1 "F.Mask" user)(3 "B.Mask" user)'
              '(25 "Edge.Cuts" user)(35 "F.Fab" user))(setup (pad_to_mask_clearance 0)(tenting front back))']
        spec+=[f'(net {i} "{name}")' for name,i in self.nets.items()]
        pcb.write_text('\n'.join(spec+self.items+[')'])+'\n')
        view=dict(name=self.name,size=self.size,thickness=self.thickness,parts=self.parts,
                  pads=self.pads,traces=self.links,holes=self.holes)
        (self.dir/'map.json').write_text(json.dumps(view,ensure_ascii=False,separators=(',',':'))+'\n')
        return pcb


def check(board):
    pcb=board.save()
    env=os.environ.copy()
    if 'PCBNEW_PATH' in env:
        env['PYTHONPATH']=env['PCBNEW_PATH']
    subprocess.run([os.getenv('KICAD_PYTHON','/usr/bin/python3'),str(HERE/'fill.py'),str(pcb)],
                   env=env,check=True)
    with pcb.with_suffix('.csv').open() as csv_file:
        actual=list(csv.DictReader(csv_file))
    assert len(actual)==len(board.pads)
    for row in actual:
        pin=row['ref']+'.'+row['pin']
        net,xy,_,_=board.pads[pin]
        assert net==row['net'] and xy==(float(row['x_mm']),float(row['y_mm'])),(pin,xy,row)
    result=pcb.with_suffix('.rpt')
    subprocess.run([CLI,'pcb','drc','--all-track-errors','--output',result,pcb],check=True)
    print(board.name,len(board.parts),'footprints,',len(board.wires),'terminals')
    text=result.read_text()
    return all(('Found 0 '+key) in text for key in ('DRC violations','unconnected pads','Footprint errors'))
