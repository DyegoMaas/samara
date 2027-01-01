"""S1-H1 propeller solid, slotted motor plate and arm of the tangential drive."""

from math import cos, sin, pi, radians, hypot, ceil
import json
import cadquery as cq
from foil import surface
from kit import (PA12, WOOD, plug, drooped, RECORDS, CARBON, TUBE, TUBE_BORE, Y, STEEL_BLUE, COPPER, TEAL, BLACK, SLATE, BOARD,
                 bar, rot, xrod, yrod, zrod, cut, join, box, pack)

# Reference station. The balance solver slides the motor mount along the arm.
MOTOR = -262
FACE = 6
PLATE = 3
HEIGHT_RS = 14.8
HEIGHT_MT = 29.7 - 12
SPINNER = FACE - HEIGHT_RS
SCREWS = [(-8,0),(8,0),(0,-9.5),(0,9.5)]
HUB_HEIGHT = 6.86
# The blades sit 2 mm ahead of the hub centre to clear the bell and the speed sensor.
PROP_Y = SPINNER - HUB_HEIGHT/2 - 2
BEAM_Y = 17
SLEEVE = 13.4
CLEAR = TUBE + .15
TRUNK_END = MOTOR - 13
TRUNK_START = -9
# Spare tube beyond the mount, trimmed after the dry balance.
SPARE = 20
CLAMPS = [-16,-31]


def swept_radius(points):
    """Return the mesh radius in mm and the full-mm disc used for the travel check."""
    radius=max(hypot(x-MOTOR,z) for x,y,z in points)
    return radius,ceil(radius)


def blade_section(station):
    r,chord,sweep,rake,twist,thickness=station
    c,s=cos(radians(twist)),sin(radians(twist))
    def point(u,v):
        return cq.Vector(MOTOR+r,PROP_Y-(rake-u*chord*s+v*chord*c),sweep-u*chord*c-v*chord*s)
    outline=[point(u,v) for u,v in surface(thickness/chord,17)]
    return cq.Wire.assembleEdges([cq.Edge.makeSpline(outline),cq.Edge.makeLine(outline[-1],outline[0])])


def propeller():
    """S1-H1, three blades on a 12.7 mm hub with a 5 mm bore."""
    data=json.loads((RECORDS/'h1.json').read_text())
    foil=cq.Solid.makeLoft([blade_section(row) for row in data['sections']],ruled=False)
    hub=yrod(SPINNER-HUB_HEIGHT,SPINNER,data['hub_mm'],MOTOR)
    body=join(hub,*(rot(foil,Y,a,(MOTOR,PROP_Y,0)) for a in [0,120,240]))
    return cut(body,yrod(SPINNER-20,SPINNER+20,5.05,MOTOR))


def through_bolt(x,y,half=SLEEVE/2,z=0):
    """M2 screw and locknut across a sleeve and its tube, axis along Z."""
    return pack(zrod(z-half-3,z+half+1.6,2,x,y),zrod(z+half,z+half+1.6,3.8,x,y,bore=2),
                zrod(z-half-2,z-half,4.5,x,y,bore=2))


def side_bolt(y,z,half=SLEEVE/2):
    """The same screw and locknut lying along X, under a tray whose top face must stay clear."""
    return pack(xrod(-half-3,half+1.6,2,y,z),xrod(half,half+1.6,3.8,y,z,bore=2),
                xrod(-half-2,-half,4.5,y,z,bore=2))


def mounting_holes(body, x=MOTOR, y=FACE):
    """Four radial M3 slots with centres between radii 8 and 9.5 mm."""
    body=cut(body,yrod(y-1,y+PLATE+.01,8.4,x))
    for sign in [-1,1]:
        for dx,dz in [(sign,0),(0,sign)]:
            a,b=[yrod(y-1,y+PLATE+.01,3.45,x+dx*t,dz*t)for t in (8,9.5)]
            bridge=box(3.45+abs(dx)*1.5,PLATE+1,3.45+abs(dz)*1.5,x+8.75*dx,y+PLATE/2-.5,8.75*dz)
            body=cut(body,join(a,b,bridge))
    return body


def mount():
    base=join(yrod(FACE,FACE+PLATE,25,MOTOR),box(26,PLATE,8,MOTOR,FACE+PLATE/2,0))
    body=join(base,xrod(TRUNK_END,TRUNK_END+26,SLEEVE,BEAM_Y),box(26,3,8,MOTOR,FACE+PLATE+1,0))
    body=cut(body,xrod(TRUNK_END-1,TRUNK_END+27,CLEAR,BEAM_Y),zrod(-10,10,2.2,MOTOR,BEAM_Y))
    # Access the four socket heads before inserting the tube.
    for dx,dz in SCREWS:
        body=cut(body,yrod(FACE+PLATE,31,6.4,MOTOR+dx,dz))
    ledge=join(box(6,12,1.6,MOTOR,3,18.8),box(6,PLATE,7.5,MOTOR,FACE+PLATE/2,15.2))
    return mounting_holes(join(body,ledge))


def arm(station):
    """Carbon arm in the level frame, drilled for the sleeve screws and the motor mount."""
    tube=xrod(station-13-SPARE,TRUNK_START,TUBE,BEAM_Y,bore=TUBE_BORE)
    return cut(tube,*[zrod(-6,6,2.1,x,BEAM_Y) for x in (station,*CLAMPS)])


def motor(kit, economy=False):
    add=kit.add
    first=len(kit.parts)
    shoulder=FACE-(HEIGHT_MT if economy else HEIGHT_RS)
    offset=shoulder-SPINNER
    add('P1','Suporte radial M3','rotor','Tração',TEAL,mount(),print_as=(90,0,0),support=True)
    add('RPM','QRE1113 em placa fina · leitura da campana','rotor','Tração',BOARD,
        join(box(6.8,6,.6,MOTOR,-2,17.3),box(3.6,2.9,1.7,MOTOR,-2,16.15)),.4)
    add('D01','Braço de carbono Ø10 × 9','rotor','Tração',BLACK,arm(MOTOR),density=CARBON)
    for x in CLAMPS:
        add('D05','Bucha de madeira do braço Ø8,9 × 8','rotor','Tração',COPPER,plug((x,BEAM_Y,0)),density=WOOD)
    add('D06','Bucha de madeira sob P1 Ø8,9 × 8','rotor','Tração',COPPER,plug((MOTOR,BEAM_Y,0)),density=WOOD)
    name="MT2204" if economy else "RS2205S"
    reference='parte de 25 g' if economy else 'parte de 28,8 g'
    back=join(yrod(FACE-6,FACE,27.9,MOTOR),yrod(FACE,FACE+2.5,2.4,MOTOR))
    for dx,dz in SCREWS:
        back=cut(back,yrod(FACE-3,FACE+1,3,MOTOR+dx,dz))
    add('M1',f'EMAX {name} 2300 KV · estator','rotor','Tração',BLACK,
        back,15 if economy else 17.8,reference)
    bell=join(yrod(shoulder+2.5,FACE-6,27.9,MOTOR),yrod(shoulder,shoulder+2.5,12,MOTOR),
              yrod(shoulder-12,shoulder,5,MOTOR))
    add('M1R','Campana e eixo M5','prop','Tração',COPPER,bell,10 if economy else 11,reference)
    blades=propeller().translate((0,offset,0))
    add('H1','Hélice S1-H1 · Ø127 · PA12','prop','Tração',COPPER,blades,density=PA12)
    add('D02','Porca M5 do fabricante','prop','Tração',BLACK,
        yrod(shoulder-12,shoulder-HUB_HEIGHT,9,MOTOR,bore=5),1.6)
    add('D03','Parafuso do braço M2 × 18 + trava','rotor','Tração',BLACK,through_bolt(MOTOR,BEAM_Y),.75)
    for dx,dz in SCREWS:
        add('D04','M3 × 5 cabeça abaulada · estator','rotor','Tração',STEEL_BLUE,
            join(yrod(FACE-2,FACE+PLATE,3,MOTOR+dx,dz),yrod(FACE+PLATE,FACE+PLATE+1.7,5.7,MOTOR+dx,dz)),.50)
    add('F01','Três fases, sinal e capa · trecho do braço','rotor','Aviônica',COPPER,
        xrod(MOTOR+15,-62,3.6,BEAM_Y+8.8),5.9)
    for part in kit.parts[first:]:
        part.body=drooped(part.body)
