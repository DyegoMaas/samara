"""Write two editable KiCad 9 drawings and compare KiCad's extracted nets to the harness."""

from pathlib import Path
from uuid import NAMESPACE_DNS, uuid5
import json
import os
import subprocess
import xml.etree.ElementTree as ET

from kit import OUT
from wiring import rotor, payload, records, inspect

DIR=OUT/'eletrica'
GRID=1.27
CLI=os.environ.get('KICAD_CLI','kicad-cli')


def ident(label):
    return str(uuid5(NAMESPACE_DNS,'samara.s1.'+label))


def pos(x,y):
    return f'{x*GRID:.4f} {y*GRID:.4f}'


def style(size=1.27,align='',bold=False):
    weight='(bold yes)' if bold else ''
    side=f'(justify {align})' if align else ''
    return f'(effects (font (size {size} {size}) {weight}) {side})'


def quote(s):
    return json.dumps(s,ensure_ascii=False)


def prop(name,value,x,y,size=1.27,align='',bold=False):
    return f'(property "{name}" {quote(value)} (at {pos(x,y)} 0) {style(size,align,bold)})'


def line(points,fill='none',w=.254):
    xy=' '.join(f'(xy {pos(*p)})'for p in points)
    return f'(polyline (pts {xy}) (stroke (width {w}) (type default)) (fill (type {fill})))'


def icon(kind,h):
    if kind=='block':
        return f'(rectangle (start {pos(-16,3)}) (end {pos(16,-h+3)}) (stroke (width 0.254)(type default)) (fill (type background)))'
    if kind=='C':
        return ''.join(line([(x,-1.65),(x,1.65)],w=.38)for x in [-.45,.45])
    if kind=='D':
        return (line([(-1.3,0),(1.3,1.4),(1.3,-1.4),(-1.3,0)],'outline')+
                line([(-1.3,1.4),(-1.3,-1.4)]))
    if kind=='X':
        return line([(-2,0),(1.8,1.6)])
    rect=line([(-2,-.85),(-2,.85),(2,.85),(2,-.85),(-2,-.85)],'background')
    if kind=='F':rect+=line([(-2,0),(2,0)])
    if kind=='FB':rect+=line([(-1,-1.45),(1,1.45)])
    return rect


def symbol(device):
    block=device.kind=='block'
    length=4 if block else 6-{'C':.45,'D':1.3}.get(device.kind,2)
    width=20 if block else 6
    height=4*(max(len(device.left),len(device.right))-1)+6 if block else 0
    name=device.ref
    ends=[]
    body=[]
    for sign,pins in [(-1,device.left),(1,device.right)]:
        for i,(n,pad,net,role) in enumerate(pins):
            dx,dy=sign*width,i*4
            body.append(f'(pin {role} line (at {pos(dx,-dy)} {0 if sign<0 else 180})'
                        f' (length {length*GRID:.4f}) (name {quote(pad)} {style(1.38)})'
                        f' (number {quote(n)} {style(1.05)}))')
            ends.append((n,dx,dy,net,sign))
    visible='(pin_names (offset 1.016))' if block else '(pin_names (offset 0) hide)'
    if not block or device.ref in ('U1','U5','U6','U7','U8','U12','U13','U14','S1','S2','S3','M1','M2','BT1','BT2','ESC1'):
        visible+=' (pin_numbers hide)'
    definition=(f'(symbol "{name}" {visible} (in_bom yes)(on_board yes)'
                f' {prop("Reference",name.rstrip("0123456789"),0,7)} {prop("Value",device.value,0,4)}'
                f' (symbol "{name}_0_1" {icon(device.kind,height)})'
                f' (symbol "{name}_1_1" {" ".join(body)}))')
    return definition,ends,height


def instance(device,x,y,sheet):
    lib,ends,height=symbol(device)
    key=device.ref
    parts=[]
    pins=[]
    block=device.kind=='block'
    for n,dx,dy,net,sign in ends:
        tag=key+'-'+n
        pins.append(f'(pin {quote(n)} (uuid {ident(tag)}))')
        origin=pos(x+dx,y+dy)
        if net=='-':
            parts.append(f'(no_connect (at {origin}) (uuid {ident(tag+".nc")}))')
            continue
        end=pos(x+dx+sign*(5 if block else 13),y+dy)
        parts.append(f'(wire (pts(xy {origin})(xy {end}))(stroke(width 0)(type default))'
                     f'(uuid {ident(tag+".lead")}))')
        parts.append(f'(label {quote(net)} (at {end} {180 if sign<0 else 0})'
                     f' {style(1.43,"right bottom" if sign<0 else "left bottom")} (uuid {ident(tag+".net")}))')
    y0=y-6 if block else y-2.9
    attrs=(prop('Reference',key,x-16 if block else x-3,y0,1.65,'left' if block else 'right',True)
           +prop('Value',device.value,x-6 if block else x-1.3,y0,1.55,'left'))
    parts.append(f'(symbol (lib_id "Samara:{key}") (at {pos(x,y)} 0) (unit 1)'
                 f' (exclude_from_sim no)(in_bom yes)(on_board yes)(dnp no)(uuid {ident(key)})'
                 f' {attrs} {" ".join(pins)} (instances(project "samara-{sheet}"'
                 f' (path "/{ident(sheet)}" (reference "{key}")(unit 1)))))')
    return lib,parts,height+8 if block else 8


def label(text,x,y,size=1.6,bold=False):
    return (f'(text {quote(text)} (exclude_from_sim no) (at {pos(x,y)} 0)'
            f' {style(size,"left",bold)} (uuid {ident(text+str(x)+str(y))}))')


def draw(sheet,sections,title,subtitle):
    library=[]
    art=[label('SÂMARA     /     S1      +      '+title,16,18,3.65,True),label(subtitle,16,27,1.95)]
    for column,(heading,items,notes) in enumerate(sections):
        mid=68+110*column
        art.append(label(f'{column+1:02d}     {heading}',mid-49,38,2.32,True))
        y=51
        for j,part in enumerate(items):
            if j and part.kind=='block' and items[j-1].kind!='block':
                y+=3
            entry,shapes,h=instance(part,mid,y,sheet)
            library.append(entry)
            art.extend(shapes)
            y+=h
        assert y<=269,(sheet,column,heading,y)
        for k,line in enumerate(notes):
            art.append(label(line,mid-49,275+k*5,1.62))
    art.append(label('Mesmo nome indica continuidade nesta folha.  X marca terminal isolado.  Não unir os retornos G_R e G_C.',17,304,1.86,True))
    art.append(label('Projeto de bancada   /   Valores de proteção propostos. Conferir componentes e polaridade antes de alimentar.',17,312,1.6))
    embedded='\n'.join(entry.replace('(symbol "','(symbol "Samara:',1)for entry in library)
    body='\n'.join(art)
    drawing=f"""(kicad_sch (version 20231120) (generator "samara")
 (uuid {ident(sheet)})(paper "A2")
 (title_block(title "Sâmara S1 / {title}")(rev "P1")(company "Samara Monocopter"))
 (lib_symbols {embedded})
 {body}
 (sheet_instances (path "/" (page "1"))))
"""
    (DIR/f'samara-{sheet}.kicad_sch').write_text(drawing)
    project=f'samara-{sheet}.kicad_pro'
    metadata=dict(meta=dict(filename=project,version=1),sheets=[[ident(sheet),'']])
    (DIR/project).write_text(json.dumps(metadata,indent=2)+'\n')
    return library


def build():
    records()
    DIR.mkdir(exist_ok=True,parents=True)
    lib=draw('rotor',rotor(),'Rotor e tração',
             '3S   /   BT1  11,1 V nom.   •   U8  5 V   •   lógica  3,3 V   •   terra G_R   •   U1 recebe fase relativa em E1')
    lib+=draw('modulo',payload(),'Módulo estabilizado',
              '2S   /   BT2  7,4 V nom.   •   U7  5 V   •   lógica  3,3 V   •   terra G_C   •   U5 troca dados com U1 por rádio')
    library='\n'.join(lib)
    (DIR/'Samara.kicad_sym').write_text(f'(kicad_symbol_lib (version 20231120) (generator "samara")\n{library}\n)\n')
    (DIR/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "Samara")(type "KiCad")'
                                    '(uri "$'+'{KIPRJMOD}/Samara.kicad_sym")(options "")(descr "S1")))\n')


def verify(sheet,groups):
    base='samara-'+sheet
    source=base+'.kicad_sch'
    def execute(*args):
        subprocess.run([CLI,'sch',*args,source],cwd=DIR,check=True)
    execute('export','pdf','-o',base+'.pdf')
    execute('export','netlist','--format','kicadxml','-o',base+'.xml')
    extracted={}
    for net in ET.parse(DIR/(base+'.xml')).iterfind('nets/net'):
        name=net.attrib['name'].lstrip('/')
        if name.startswith('unconnected-'):continue
        extracted[name]={(n.get('ref'),n.get('pin'))for n in net.findall('node')}
    expected={k:{(ref,number)for ref,number,*_ in all_pins}for k,all_pins in inspect(groups).items()}
    mismatch=[n for n in set(expected)|set(extracted) if expected.get(n)!=extracted.get(n)]
    assert not mismatch,{n:(expected.get(n),extracted.get(n))for n in mismatch[:4]}
    print(sheet,len(extracted),'nets matched')
    execute('erc','--severity-all','-o',base+'.rpt','--exit-code-violations')


if __name__=='__main__':
    build()
    verify('rotor',rotor())
    verify('modulo',payload())
