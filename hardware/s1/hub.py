"""Centre module, root bearings, collective lever and the continuous yaw joint."""

from math import atan, acos, pi, sin, cos, sqrt, radians
from shapely.geometry import Polygon
from kit import (AL, BLACK, BOARD, COPPER, FOAM, MINT, ORIGIN, SLATE, STEEL_BLUE, TEAL, YELLOW, X, Y, Z,
                 bar, box, cut, join, pack, slab, xrod, yrod, zrod, rot)

YAW_Y = -36.20
SERVO = (70.5,-38,3)
PIVOT = -87
LOWER_DROP = 5
GROUND = 115 + LOWER_DROP
UPPER = "Núcleo"
JOINT = "Junta"


def body():
    main = cut(zrod(-12,12,27,bore=12.5),zrod(-13,-7,16.2),zrod(7,13,16.2))
    tail = cut(box(31.5,15,15,-25.75,22),box(39,10.4,10.4,-28,22),
               zrod(-10,10,3.35,-22,22),zrod(-10,10,3.35,-35,22))
    main = join(main,box(16,10,11,-10,12),tail)
    main = cut(main,zrod(-13,13,13),zrod(-13,-7,16.2),zrod(7,13,16.2),
               box(40,10.4,10.4,-29,22))
    # The end faces of the two bearing outer races bottom against these shoulders.
    roots = [cut(box(7.5,25,24,x),xrod(x-5,x+5,15.5)) for x in [27.75,64.25]]
    for sign in [-1,1]:
        main=join(main,box(19,4,13,16,sign*10.35))
    main=join(main,roots[0])
    for sign in [-1,1]:
        main=join(main,box(38,3.5,16,46,sign*10.6))
    main=join(main,roots[1])
    main=cut(main,xrod(23.5,29,19.24),xrod(63,69,19.24),xrod(17,24,15.6))
    return main


def yaw_bracket(shape):
    support = box(23,39,3,0,-27,13)
    for sign in [-1,1]:
        support = join(support,box(3,29,7,sign*10,-22,9))
    shape=join(shape,support)
    shape=cut(shape,zrod(6,16,16.2),zrod(11.85,16,20),
              zrod(9,16,5.3,0,YAW_Y),box(13,5.1,3,0,YAW_Y,14.5))
    for x in (-4.5,4.5):
        slot=join(zrod(9,16,1.9,x,YAW_Y-.65),zrod(9,16,1.9,x,YAW_Y+.65),
                  box(1.9,1.3,7,x,YAW_Y,12))
        shape=cut(shape,slot)
    return shape


def servo_bracket(shape):
    # Rear-entry cradle. Servo lugs seat on the two cheeks of the fork.
    mount=box(9,52,3,56.5,-36,-4.8)
    for y in [-58.5,-29.5]:
        mount=join(mount,box(4,5.6,16,59,y,2.9))
        mount=cut(mount,xrod(56,63,2.05,y,3))
    mount=join(mount,box(4,21,9,55,-20,-.3))
    return join(shape,mount)


def upper_assembly(kit):
    add=kit.add
    shell=servo_bracket(yaw_bracket(body()))
    add('C1','Núcleo portante','rotor',UPPER,TEAL,shell,print_as=(0,0,0),support=True)
    for x in (24,63):
        add('B02','6800 ZZ · apoio de passo','rotor',UPPER,STEEL_BLUE,
            xrod(x,x+5,19,bore=10),5.0)
    for x in (-22,-35):
        add('C02','M3 × 20 + trava · braço','rotor',UPPER,BLACK,
            join(zrod(-11,10.5,3,x,22),zrod(-11,-7.5,6,x,22),zrod(7.5,10.5,6,x,22)),2)
    servo=join(box(23,22.8,12.2,54.5,-44,3),box(2.2,32.4,12.2,62.1,-44,3),
               xrod(66,69.25,5,-38,3))
    for y in [-58.5,-29.5]:
        servo=cut(servo,xrod(60,65,2.2,y,3))
    add('S1','MG90S · passo','rotor',UPPER,BLACK,servo,13.4,'Tower Pro')
    crank=join(xrod(69.25,71.75,7,-38,3),box(2.5,4,12,70.5,-38,9),xrod(69.25,71.75,4,-38,15))
    add('C03','Cruzeta do servo · raio 12','rotor',UPPER,FOAM,
        cut(crank,xrod(68,73,1.7,-38,15)),.8)
    link=join(xrod(68,75.4,1.5,-38,15),yrod(-38,0,1.5,75.4,15),xrod(67,75.4,1.5,0,15))
    add('C04','Biela Z Ø1,5 · entre centros 38','rotor',UPPER,STEEL_BLUE,link,.75)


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
    blank = cut(slab(polygon,5.5),zrod(-1,7,bore))
    for j in range(6):
        a=pi*j/3
        blank=cut(blank,zrod(-1,7,7,10.8*cos(a),10.8*sin(a)))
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
    bridge=box(44,26,2.2,0,0,38.6)
    bridge=cut(bridge,box(16,19,5,0,0,38.6))
    for x in [-19,19]:
        bridge=cut(bridge,box(2.4,16,5,x,0,38.6))
    bridge=join(bridge,box(3,19,27.6,25,0,25.8),box(9,19,2.2,22,0,38.6),
                box(3,20.5,32.1,-24,7.75,23.55),box(8,13,2.2,-22,6,38.6))
    add('C2','Ponte do encoder','rotor',UPPER,MINT,bridge,print_as=(180,0,0))


def spindle(kit):
    add=kit.add
    for z in [-12,7]:
        add('B03','688 ZZ · eixo central','rotor',JOINT,STEEL_BLUE,zrod(z,z+5,16,bore=8),4)
    tube=cut(zrod(-48-LOWER_DROP,30,8,bore=6),xrod(-5,5,2.12,0,-36.25-LOWER_DROP),xrod(-5,5,2.12,0,26))
    add('J01',f'Eixo 8 × 6 × {78+LOWER_DROP} · Al','yaw',JOINT,STEEL_BLUE,tube,density=AL)
    add('J04','Pino da coroa Ø2 × 14','yaw',JOINT,STEEL_BLUE,xrod(-7,7,2,0,26),.35)
    add('J05','Pino da mesa Ø2 × 19','yaw',JOINT,STEEL_BLUE,xrod(-9.5,9.5,2,0,-36.25-LOWER_DROP),.47)
    for a,b in [(-22.3-LOWER_DROP,-18),(-13,-12),(12,13),(-28-LOWER_DROP,-27.3-LOWER_DROP)]:
        add('J02','Distanciador pista interna','yaw',JOINT,SLATE,zrod(a,b,11,bore=8),density=AL)
    for z in [-33-LOWER_DROP,-18,13]:
        add('J03','Colar metálico Ø8 × 5','yaw',JOINT,BLACK,zrod(z,z+5,13 if z<-20 else 14,bore=8),2)
    driven=join(gear(8.15).translate((0,0,18)),zrod(23.5,29,14,bore=8.15))
    driven=cut(driven,xrod(-9,9,2.12,0,26))
    add('J1','Coroa 36 dentes · Ø8','yaw',JOINT,YELLOW,driven,print_as=ORIGIN)
    pinion=gear(3.12,True)
    # Fitted flat on the D shaft (measure the actual shaft first).
    pinion=join(pinion,zrod(-2.8,0,11.4,bore=3.12),box(.75,2.4,8.3,1.47,0,1.35))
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
