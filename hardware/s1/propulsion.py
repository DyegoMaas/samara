"""Commercial propeller fit gauge and slotted motor plate for a tangential drive."""

from math import cos, sin, pi, radians, hypot, ceil
import json
import cadquery as cq
from kit import (RECORDS, AL, Y, STEEL_BLUE, COPPER, TEAL, BLACK, SLATE, BOARD,
                 bar, rot, xrod, yrod, zrod, cut, join, box, pack)

MOTOR = -180
FACE = 6
HEIGHT_RS = 14.8
HEIGHT_MT = 29.7 - 12
SPINNER = FACE - HEIGHT_RS
SCREWS = [(-8,0),(8,0),(0,-9.5),(0,9.5)]
PROP_Y = SPINNER - 6.858/2
BEAM_Y = 22
TRUNK_END = -200


def swept_radius(points):
    """Return the mesh radius in mm and the full-mm disc used for the travel check."""
    radius=max(hypot(x-MOTOR,z) for x,y,z in points)
    return radius,ceil(radius)


def blade_section(station):
    r,chord,sweep,rake,twist,thickness=station
    theta=radians(twist)
    def point(u, side):
        offset=side*thickness*.5*(max(0,4*u*(1-u))**.62)*(1.08-.16*u)
        along=sweep-u*chord*cos(theta)-offset*sin(theta)
        height=rake-u*chord*sin(theta)+offset*cos(theta)
        return cq.Vector(MOTOR+r,PROP_Y-height,along)
    us=[.5-.5*cos(i*pi/16) for i in range(17)]
    top=[point(u,1) for u in us]
    bottom=[point(u,-1) for u in us[::-1]]
    return cq.Wire.assembleEdges([cq.Edge.makeSpline(top),cq.Edge.makeSpline(bottom)])


def propeller():
    """Envelope for assembly checks only. The kit never exports the blades for printing."""
    data=json.loads((RECORDS/'apc.json').read_text())
    foil=cq.Solid.makeLoft([blade_section(row) for row in data['sections']],ruled=True)
    hub=yrod(SPINNER-6.858,SPINNER,12.7,MOTOR,bore=5)
    return join(hub,*(rot(foil,Y,a,(MOTOR,PROP_Y,0)) for a in [0,120,240]))


def mounting_holes(body, x=MOTOR, y=FACE):
    """Four radial M3 slots with centres between radii 8 and 9.5 mm."""
    body=cut(body,yrod(y-1,y+6,8.4,x))
    for sign in [-1,1]:
        for dx,dz in [(sign,0),(0,sign)]:
            a,b=[yrod(y-1,y+6,3.45,x+dx*t,dz*t)for t in (8,9.5)]
            bridge=box(3.45+abs(dx)*1.5,7,3.45+abs(dz)*1.5,x+8.75*dx,y+2,8.75*dz)
            body=cut(body,join(a,b,bridge))
    return body


def mount():
    base=yrod(FACE,FACE+4,33,MOTOR)
    # Two webs leave the centre clear for the hardware on the back of the plate.
    frame=box(32,14,14,MOTOR,BEAM_Y,0)
    for sign in [-1,1]:
        frame=join(frame,box(3.0,9,12,MOTOR+sign*13.3,12,0))
    body=join(base,frame)
    body=cut(body,box(35,10.4,10.4,MOTOR,BEAM_Y,0),zrod(-10,10,3.35,MOTOR,BEAM_Y))
    # Access the four socket heads before inserting the square tube.
    for dx,dz in SCREWS:
        body=cut(body,yrod(14,31,6.6,MOTOR+dx,dz))
    ledge=join(box(7,15.5,2,MOTOR,3.25,18.6),box(7,4,3.1,MOTOR,8,16.2))
    return mounting_holes(join(body,ledge))


def motor(kit, economy=False):
    add=kit.add
    shoulder=FACE-(HEIGHT_MT if economy else HEIGHT_RS)
    offset=shoulder-SPINNER
    add('P1','Suporte radial M3','rotor','Tração',TEAL,mount(),print_as=(90,0,0),support=True)
    add('RPM','QRE1113 em placa fina · leitura da campana','rotor','Tração',BOARD,
        join(box(6.8,6,.6,MOTOR,-2,17.3),box(3.6,2.9,1.7,MOTOR,-2,16.15)),.4)
    beam=cut(box(-12-TRUNK_END,10,10,(TRUNK_END-12)/2,BEAM_Y,0),
             box(-10-TRUNK_END,8,8,(TRUNK_END-12)/2,BEAM_Y,0))
    for x in [MOTOR,-22,-35]:
        beam=cut(beam,zrod(-6,6,3.25,x,BEAM_Y))
    add('D01','Braço Al 10 × 10 × 1 × 188','rotor','Tração',STEEL_BLUE,beam,density=AL)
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
    add('H1','APC 5×4E-3 · referência','prop','Tração',SLATE,propeller().translate((0,offset,0)),6.356,'APC PE0')
    add('D02','Porca M5 do fabricante','prop','Tração',BLACK,
        yrod(shoulder-12,shoulder-6.858,9,MOTOR,bore=5),1.6)
    add('D03','Parafuso do braço M3 × 18 + trava','rotor','Tração',BLACK,
        pack(zrod(-11,10,3,MOTOR,BEAM_Y),zrod(7,10,6,MOTOR,BEAM_Y,bore=3),
             zrod(-11,-7,6,MOTOR,BEAM_Y,bore=3)),2.0)
    for dx,dz in SCREWS:
        add('D04','Fixação M3 do estator','rotor','Tração',STEEL_BLUE,
            join(yrod(FACE-2,FACE+4,3,MOTOR+dx,dz),yrod(FACE+4,FACE+7,5.6,MOTOR+dx,dz)),.70)
