"""S1 adapter land patterns in mm, as seen from the component side."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Land:
    name: str
    body: tuple
    pads: tuple
    marker: bool = False


def chip(name, half, u, v, length, width):
    return Land(name,(length,width),((1,-half,0,u,v),(2,half,0,u,v)))


def leads(name,count,pitch,half,pad,width,body):
    side=count//2
    feet=[]
    for i in range(side):
        y=round((i-(side-1)/2)*pitch,4)
        feet.extend([(i+1,-half,y,pad,width),(count-i,half,y,pad,width)])
    return Land(name,body,tuple(sorted(feet)),True)


R=chip('R_0603',.825,.825,.95,1.6,.8)
C=chip('C_0603',.775,.9,.95,1.6,.8)
LARGE=chip('C_0805',.95,1,1.4,2,1.25)
BULK=chip('C_1206',1.475,1.15,1.8,3.2,1.6)
FERRITE=chip('FB_0805',1,1.05,1.45,2,1.25)
SENSE=chip('R_1206',1.4625,1.125,1.75,3.2,1.6)
SHUNT=chip('PA2512_2m',2.16,3.05,3.68,6.35,3.18)
SO14=leads('SO14_D',14,1.27,2.7,1.55,.60,(3.9,8.7))
SO8=leads('SO8',8,1.27,2.56,1.65,.6,(3.9,4.9))
DGS=leads('DGS10',10,.5,2.2,1.45,.3,(3,3))
HT=leads('PWP16',16,.65,2.9,1.5,.45,(4.4,5))
PWP=Land(HT.name,HT.body,HT.pads+((17,0,0,3.4,5),),True)
DBV=Land('DBV5',(1.6,2.9),((1,-1.3,-.95,1.1,.6),(2,-1.3,0,1.1,.6),
         (3,-1.3,.95,1.1,.6),(4,1.3,.95,1.1,.6),(5,1.3,-.95,1.1,.6)),True)
SOT=Land('SOT23',(1.3,2.9),((1,-.9375,-.95,1.475,.6),(2,-.9375,.95,1.475,.6),
         (3,.9375,0,1.475,.6)),True)
QRE=Land('QRE1113GR',(2.7,3.4),((1,-2,.9,1.66,.79),(2,2,.9,1.66,.79),
         (3,2,-.9,1.66,.79),(4,-2,-.9,1.66,.79)),True)


def lug(width,height):
    return Land(f'Lug_{width}x{height}',(width,height),((1,0,0,width,height),))


def mark(n,w,h):
    return (f'(fp_rect (start {-w/2} {-h/2}) (end {w/2} {h/2}) '
            f'(stroke (width 0) (type default)) (fill yes) (layer "{n}"))')


def footprint(land,ref,value,position,pins):
    """Keep solder contacts and the power pad separate from the mask/stencil openings."""
    x,y,theta=position
    props=(('Reference',ref),('Value',value))
    fields=[f'(property "{k}" "{v}" (at 0 0 {theta}) (layer "F.Fab") '
            f'{"(hide yes)" if k=="Value" else ""} (effects (font (size .58 .58)(thickness .10))))'
            for k,v in props]
    w,h=land.body
    lines=[f'(fp_rect (start {-w/2} {-h/2}) (end {w/2} {h/2}) '
           '(stroke (width .1) (type default)) (fill no) (layer "F.Fab"))']
    if land.marker:
        _,_,dy,_,_=land.pads[0]
        sign=1 if dy>0 else -1
        lines.append(f'(fp_circle (center {-w/3} {sign*h/3})(end {-w/3+.16} {sign*h/3}) '
                     '(stroke (width .12) (type default)) (fill yes) (layer "F.Fab"))')
    pads=[]
    for number,a,b,u,v in land.pads:
        mask='"F.Cu" "F.Mask"' if land.name.startswith('Lug') else '"F.Cu" "F.Mask" "F.Paste"'
        if land==PWP and number==17:
            mask='"F.Cu"'
            lines.extend(mark(layer,2.46,2.31) for layer in ['F.Mask','F.Paste'])
        pads.append(f'(pad "{number}" smd rect (at {a} {b} {theta}) (size {u} {v}) '
                    f'(layers {mask}) {pins.get(number,"")})')
    origin=f'(at {x} {y} {theta})' if pins else '(version 20241229)(generator "samara")'
    key='Samara:'+land.name if pins else land.name
    return (f'(footprint "{key}" {origin if not pins else ""}(layer "F.Cu") '
            f'{origin if pins else ""} (attr smd)\n'+'\n'.join(fields+lines+pads)+')\n')
