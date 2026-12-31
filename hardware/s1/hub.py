"""Centre module, root bearings, collective lever and the continuous yaw joint."""

from math import atan, acos, pi, sin, cos, sqrt, radians
from shapely.geometry import Polygon
from propulsion import BEAM_Y, SLEEVE, CLEAR, CLAMPS, through_bolt
from kit import (AL, CARBON, TUBE_BORE, coned, drooped, BLACK, BOARD, COPPER, FOAM, MINT, ORIGIN, SLATE, STEEL_BLUE, TEAL, YELLOW, X, Y, Z,
                 bar, box, cut, join, pack, slab, xrod, yrod, zrod, rot)

YAW_Y = -36.20
SERVO = (70.5,-38,3)
PIVOT = -87
RAIL, RAIL_Y = 2.0, 8.6
# Axes of the two booms along Y, battery in front and electronics behind.
PACK_X, PACK_BOOM = 28, -8
AFT_X, AFT_BOOM = 15.5, 4
LOWER_DROP = 5
GROUND = 115 + LOWER_DROP
UPPER = "Núcleo"
JOINT = "Junta"


def wing_root():
    """Two shear rails carry the outboard wing bearing. Drawn with the spar along X."""
    shell=None
    for sign in [-1,1]:
        rail=box(68,RAIL,16,34,sign*RAIL_Y)
        for x,length in [(47,24)]:
            rail=cut(rail,box(length,8,8,x,sign*RAIL_Y))
        shell=join(shell,rail) if shell else rail
    # The outer races bottom against the 1.8 mm shoulders, thrust runs towards the tip.
    front=cut(xrod(24,29.8,20),xrod(23,28,15.15),xrod(27,31,13))
    rear=cut(xrod(62.2,68,20),xrod(64,69,15.15),xrod(61,65,13))
    shell=servo_bracket(join(shell,front,rear))
    return cut(shell,xrod(17,28,15.15),xrod(23,31,13),xrod(61,66,13),xrod(64,69,15.15))


def tail():
    gusset=Polygon([(-38,11.5),(-38,20),(-8,22),(8,RAIL_Y),(8,-3),(-3,-8),(-12,-3)])
    shape=join(xrod(-38,-8,SLEEVE,BEAM_Y),*[slab(gusset,1.6).translate((0,0,z)) for z in (-6.6,5)],
               box(30,2,10,-15,11))
    return cut(shape,xrod(-39,-7,CLEAR,BEAM_Y),*[zrod(-10,10,2.2,x,BEAM_Y) for x in CLAMPS])


def body():
    """Shaft housing, coned wing root, drooped arm sleeve and the two boom sleeves."""
    shell=join(cut(zrod(-12,12,17.2),zrod(-13,13,10.5)),coned(wing_root()),drooped(tail()))
    fore=join(yrod(9,30,SLEEVE,PACK_X,PACK_BOOM),box(12,4,8,PACK_X,10.5,PACK_BOOM+1))
    aft=join(yrod(-32,-9,SLEEVE,AFT_X,AFT_BOOM),box(12,4,8,AFT_X,-10.5,AFT_BOOM))
    shell=join(shell,fore,aft)
    shell=cut(shell,yrod(11,31,CLEAR,PACK_X,PACK_BOOM),yrod(-33,-11,CLEAR,AFT_X,AFT_BOOM),
              zrod(PACK_BOOM-9,PACK_BOOM+9,2.2,PACK_X,24),zrod(AFT_BOOM-9,AFT_BOOM+9,2.2,AFT_X,-26),
              zrod(-13,13,10.5),zrod(-13,-8.5,12.15),zrod(8.5,13,12.15))
    shell=join(shell,box(6,12,5.2,27,0,12.4))
    return cut(shell,coned(xrod(17,28,15.15)),coned(xrod(27,34,13)))


def yaw_bracket(shape):
    support=join(box(17,38,2.4,0,-26,12.7),box(13,3,5,0,-10.5,9.5))
    for sign in [-1,1]:
        support=join(support,box(1.8,24,6,sign*7.6,-20.5,9))
    shape=join(shape,support)
    shape=cut(shape,zrod(8.5,16,12.15),zrod(11.85,16,14.8),
              zrod(9,16,5.3,0,YAW_Y),box(13,5.1,3,0,YAW_Y,14.5))
    for x in (-4.5,4.5):
        slot=join(zrod(9,16,1.9,x,YAW_Y-.65),zrod(9,16,1.9,x,YAW_Y+.65),
                  box(1.9,1.3,7,x,YAW_Y,12))
        shape=cut(shape,slot)
    return shape


def servo_bracket(shape):
    """Rear-entry servo cradle."""
    mount=join(box(6,48,2.2,58,-38,-4.7),box(6,9,10,58,-12.5,-.8))
    for y in [-58.5,-29.5]:
        mount=join(mount,box(3.6,5.4,15,59.2,y,2.0))
        mount=cut(mount,xrod(56,63,2.05,y,3))
    return join(shape,mount)


def upper_assembly(kit):
    add=kit.add
    shell=yaw_bracket(body())
    add('C1','Núcleo portante','rotor',UPPER,TEAL,shell,print_as=(0,0,0),support=True)
    for x in (24,64):
        add('B02','6700 ZZ · apoio de passo','rotor',UPPER,STEEL_BLUE,
            coned(xrod(x,x+4,15,bore=10)),2.1)
    for x in CLAMPS:
        add('C02','M2 × 18 + trava · braço','rotor',UPPER,BLACK,drooped(through_bolt(x,BEAM_Y)),.75)
    for x,y,z in [(PACK_X,24,PACK_BOOM),(AFT_X,-26,AFT_BOOM)]:
        add('C02','M2 × 18 + trava · lança','rotor',UPPER,BLACK,through_bolt(x,y,z=z),.75)
    servo=join(box(23,22.8,12.2,54.5,-44,3),box(2.2,32.4,12.2,62.1,-44,3),
               xrod(66,69.25,5,-38,3))
    for y in [-58.5,-29.5]:
        servo=cut(servo,xrod(60,65,2.2,y,3))
    add('S1','MG90S · passo','rotor',UPPER,BLACK,coned(servo),13.4,'Tower Pro')
    for y in (-58.5,-29.5):
        add('C05','M2 × 8 para plástico · servo','rotor',UPPER,BLACK,coned(join(xrod(57.4,63.2,1.9,y,3),xrod(63.2,64.6,3.6,y,3))),.2)
    ring=cut(xrod(47,48,9),xrod(46,49,TUBE_BORE-.6))
    add('C06','Cola das buchas, hastes e pinos','rotor',UPPER,FOAM,coned(ring),1.5)
    crank=join(xrod(69.25,71.75,7,-38,3),box(2.5,4,12,70.5,-38,9),xrod(69.25,71.75,4,-38,15))
    add('C03','Cruzeta do servo · raio 12','rotor',UPPER,FOAM,
        coned(cut(crank,xrod(68,73,1.7,-38,15))),.8)
    link=join(xrod(68,75.4,1.5,-38,15),yrod(-38,0,1.5,75.4,15),xrod(67,75.4,1.5,0,15))
    add('C04','Biela Z Ø1,5 · entre centros 38','rotor',UPPER,STEEL_BLUE,coned(link),.75)


FACE_WIDTH = 3.6


def gear(bore,half_tooth=False):
    """Involute gear, module 1, 36 teeth, 20° pressure angle. Clearance at the roots."""
    pitch, tip, root = 18, 19, 16.75
    pressure=radians(20)
    base=pitch*cos(pressure)
    tooth=pi/72+sin(pressure)/cos(pressure)-pressure-.002
    def angle(r):
        t=sqrt(max(0,(r/base)**2-1))
        return tooth-(t-atan(t))
    points=[]
    for k in range(36):
        phi=(k+.5*half_tooth)*pi/18
        for sign in [-1,1]:
            radii=[root,base,17.20,17.65,18.15,18.62,tip]
            for r in radii[:: -sign]:
                a=phi+sign*angle(r)
                points.append((r*cos(a),r*sin(a)))
    polygon=Polygon(points)
    assert polygon.is_valid
    blank = cut(slab(polygon,FACE_WIDTH),zrod(-1,7,bore))
    for j in range(6):
        a=pi*j/3
        blank=cut(blank,zrod(-1,7,8,10.9*cos(a),10.9*sin(a)))
    return blank


def encoder(kit):
    add=kit.add
    plug=join(zrod(27.5,30,5.85),zrod(30,30.6,8.5))
    add("J3","Tampa do eixo e base do ímã","yaw",JOINT,MINT,plug,print_as=(180,0,0))
    add('E01','Ímã diametral 6 × 2,5','yaw',JOINT,BLACK,zrod(30.6,33.1,6),.55)
    chip=box(5,6,1.5,0,0,34.85)
    add('E02','AS5600 · placa e sensor','rotor',JOINT,BOARD,
        join(chip,box(23,23,1.6,0,0,36.4)),2.1)
    add("E03","Calço adesivo do encoder 0,3","rotor",JOINT,FOAM,pack(*[
        box(2.5,17,.3,sign*9.8,0,37.35)for sign in [-1,1]]),.1)
    bridge=cut(box(23,20,1.6,0,0,38.3),box(16,14,5,0,0,38.3))
    bridge=join(bridge,box(17,10,1.6,19.5,0,38.3),box(2,10,23.4,27,0,26.7),
                box(2,10,30.2,-24,16,22.6),box(14,10,1.6,-18,14.5,38.3),box(6,10,1.6,-11,11,38.3))
    for x,y in [(27,0),(-24,16)]:
        bridge=cut(bridge,box(5,4.6,18,x,y,24))
    add('C2','Ponte do encoder','rotor',UPPER,MINT,bridge,print_as=(180,0,0))


def spindle(kit):
    add=kit.add
    for z in [-12,8.5]:
        add('B03','MR128 ZZ · eixo central','rotor',JOINT,STEEL_BLUE,zrod(z,z+3.5,12,bore=8),1.4)
    tube=cut(zrod(-45-LOWER_DROP,30,8,bore=6),xrod(-5,5,2.12,0,-36.25-LOWER_DROP),xrod(-5,5,2.12,0,26))
    add('J01',f'Eixo de carbono 8 × 6 × {75+LOWER_DROP}','yaw',JOINT,BLACK,tube,density=CARBON)
    add('J04','Pino da coroa Ø2 × 14','yaw',JOINT,STEEL_BLUE,xrod(-7,7,2,0,26),.35)
    add('J05','Pino da mesa Ø2 × 14','yaw',JOINT,STEEL_BLUE,xrod(-7,7,2,0,-36.25-LOWER_DROP),.35)
    for a,b in [(-27,-17),(-13,-12),(12,13)]:
        add('J02','Distanciador pista interna','yaw',JOINT,SLATE,zrod(a,b,9.6,bore=8),density=AL)
    for z in [-17,13]:
        add('J03','Colar de alumínio Ø8 × 12,5 × 4','yaw',JOINT,BLACK,zrod(z,z+4,12.5,bore=8),.9)
    driven=join(gear(8.15).translate((0,0,18)),zrod(17,29,12,bore=8.15))
    driven=cut(driven,xrod(-9,9,2.12,0,26))
    add('J1','Coroa 36 dentes · Ø8','yaw',JOINT,YELLOW,driven,print_as=ORIGIN)
    pinion=gear(3.12,True)
    # Fitted flat on the D shaft (measure the actual shaft first).
    pinion=join(pinion,zrod(-2.8,0,10.4,bore=3.12),box(.75,2.4,6.4,1.47,0,.4))
    pinion=cut(pinion,xrod(.85,6.5,1.65,0,-1.4))
    add('J2','Pinhão 36 dentes · D3','rotor',JOINT,COPPER,pinion.translate((0,YAW_Y,18)),print_as=(180,0,0))
    shaft=cut(zrod(11.5,21.5,3,0,YAW_Y),box(2,4,10,2.05,YAW_Y,19))
    n20=join(box(12,10,24,0,YAW_Y,-.5),shaft)
    for side in (-4.5,4.5):
        n20=cut(n20,zrod(8.9,12,1.65,side,YAW_Y))
        screw=join(zrod(9,13,1.6,side,YAW_Y),zrod(13,14.3,3.2,side,YAW_Y))
        add('J06','M1,6 × 4 de cabeça baixa','rotor',JOINT,STEEL_BLUE,screw,.12)
    # The tapped interface is drawn at the root diameter of the M2 thread.
    add('J07','Trava do pinhão · M2 × 4 sem cabeça','rotor',JOINT,STEEL_BLUE,
        xrod(1.05,5.05,1.56,YAW_Y,16.6),.08)
    add('M2','GA12-N20 6 V · 1000 rpm','rotor',JOINT,BLACK,n20,10,'Smart Kits')
    encoder(kit)
