"""Isolated lower electronics deck, roll fork, pitch cradle and camera gateway."""

from kit import (BLACK, BOARD, COPPER, FOAM, GLASS, MINT, ORIGIN, SLATE, STEEL_BLUE, TEAL,
                 box, cut, join, slab, zrod, xrod, yrod, pack, bar)
from shapely.geometry import LineString, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from hub import PIVOT, LOWER_DROP

LOWER = "Módulo"
GIMBAL = "Gimbal"
ZC = PIVOT


DECK = 1.8
# Side offset of the lower pack, trims the payload centre of gravity.
CELL_X = 15


def deck():
    """Strap and screw stations joined by straight ribs, in one plate."""
    def strip(width,*points):
        return LineString(points).buffer(width/2,cap_style='flat',join_style='mitre')
    outline=unary_union([
        Point(0,0).buffer(10.5),
        *[strip(9,(CELL_X-18.4,y),(35.4,y)) for y in (-8,19)], strip(5,(8,-8),(8,19)), strip(5,(27,-8),(27,19)),
        *[strip(8,(-32,y),(-6,y)) for y in (-6,14)], strip(4.5,(-29,-6),(-29,14)),
        strip(5.5,(0,0),(-19,14)), strip(5.5,(0,0),(-14,-6)), strip(5.5,(0,0),(27,-8)),
        *[strip(7,(27,y),(42,y)) for y in (-3,14)],
        strip(6,(-14.5,34),(14.5,34)), strip(6,(-14.5,46),(14.5,46)),
        *[strip(5,(s*12.15,31.5),(s*12.15,48.5)) for s in (-1,1)],
        strip(5.5,(0,8),(-10,34)), strip(5.5,(8,19),(10,34)),
        strip(9,(-24.5,-31),(13,-31)), strip(6,(0,0),(-17,-31)), strip(6,(0,0),(8,-31)),
        strip(7,(3,-20),(28,-20)), strip(5,(25,-20),(25,-8))])
    plate=slab(orient(outline.buffer(1).buffer(-2).buffer(1).simplify(.01)),DECK).translate((0,0,-42))
    for sign in [-1,1]:
        for off in [-8,19]:
            plate=cut(plate,box(3.1,5.6,6,CELL_X+14.6*sign,off,-41))
        for i in [-1,1]:
            plate=cut(plate,box(3,4,6,-19+i*11,4+10*sign,-41))
    for y in [-3,14]:
        plate=cut(plate,box(3,4,6,38,y,-41))
    for i in [-1,1]:
        for j in [-1,1]:
            plate=cut(plate,zrod(-45,-38,2.35,i*12.15,40+j*6))
    # The narrow collar carries the inner race of the landing gear bearing.
    plate=join(plate,zrod(-47,-32,13),zrod(-32,-30.5+LOWER_DROP,9.6))
    return cut(plate,zrod(-50,-20,8.15),xrod(-12,12,2.15,0,-36.25))


def roll_bracket():
    low=ZC-3.4
    base=box(34,12,2.2,-5.8,-31.5,-43.1-LOWER_DROP)
    for x in [-20.3,8.7]:
        column=box(3.4,6,-42-LOWER_DROP-low,x,-35.5,(low-42-LOWER_DROP)/2)
        base=join(base,column,box(5.2,6,6.8,x,-35.5,ZC),box(3.4,9,8,x,-33,-48-LOWER_DROP))
        base=cut(base,yrod(-43,-24,2.05,x,ZC),zrod(-56-LOWER_DROP,-41-LOWER_DROP,1.75,x,-28.5))
    return base


def lower(kit):
    add=kit.add
    platform=deck()
    for x in [-20.3,8.7]:
        platform=cut(platform,zrod(-44,-38,2.25,x,-28.5))
    adapter=box(28,12,2,17,-19,-65.5)
    pillars=[]
    for x in [7,24]:
        platform=cut(platform,zrod(-45,-38,2.2,x,-20))
        adapter=cut(adapter,zrod(-69,-63,2.2,x,-20))
        pillars.append(join(zrod(-66.5,-38.6,2,x,-20),zrod(-64.5,-42,4.2,x,-20),
                            zrod(-68.1,-66.5,4.5,x,-20),zrod(DECK-42,DECK-40.4,3.8,x,-20)))
    add('G10','M2 × 30 de nylon e espaçadores 22,5 · par','yaw',LOWER,FOAM,pack(*pillars),1.1)
    add('G1','Mesa inferior Ø80','yaw',LOWER,SLATE,platform,print_as=ORIGIN,support=True)
    add('G2','Estribo do eixo de rolagem','yaw',GIMBAL,MINT,roll_bracket(),print_as=(90,0,0),support=True)
    add('BT2','Tattu 2S 450 mAh JST-SYP','yaw',LOWER,BLACK,box(25,44,14,CELL_X,6,-55),29,'Helitec')
    for y in [-8,19]:
        add('G01','Cinta · bateria inferior','yaw',LOWER,COPPER,box(29,5,.8,CELL_X,y,-62.4),.5)
    add('U5','Waveshare ESP32-S3-Zero','yaw',LOWER,BOARD,box(18,24,5,-19,5,-45.5),3.1)
    add('U6','GY-521 · MPU-6050','yaw',LOWER,STEEL_BLUE,box(16,21,4,-19,5,-53),2)
    add('U7','UBEC 5 V / 3 A · módulo','yaw',LOWER,BLACK,box(12,26,11,36.5,6,-50),
        7,'Action Modelismo')
    add('RX','EP1 · receptor e antena','yaw',LOWER,BOARD,box(10,10,6,-9,24,-47),1.3)
    tof=box(29.3,17,14.5,0,40,-52.5)
    for i in [-1,1]:
        for j in [-1,1]:
            tof=cut(tof,zrod(-61,-44,2.5,i*12.15,40+j*6))
    add('FLOW','MicoAir MTF-01 · fluxo e distância','yaw',LOWER,BOARD,tof,4.5,'MicoAir')
    # Harness envelopes stand in for the distributed small parts in the mass table.
    add('G02','Adaptador, sinal e proteção','yaw',LOWER,BOARD,adapter,3.8)
    add('G03','Parafusos M2, travas e espaçadores','yaw',LOWER,STEEL_BLUE,
        pack(*[zrod(-45.25,-42,4.3,i*12.15,40+j*6,bore=2.3) for i in [-1,1] for j in [-1,1]]),2.6)
    add('G04','Chicote e cabos flexíveis','yaw',LOWER,COPPER,bar((-3,5,-61),(-3,30,-61),2.1),4.6)


def roll(kit):
    add=kit.add
    motor=join(box(22.8,23,12.2,-5.8,-39,ZC),box(32.4,2.2,12.2,-5.8,-31.4,ZC),
               yrod(-27.5,-24.25,5,0,ZC))
    for x in [-20.3,8.7]:
        motor=cut(motor,yrod(-36,-29,2.2,x,ZC))
    add('S2','MG90S · rolagem','yaw',GIMBAL,BLACK,motor,13.4,'Tower Pro')
    disk=yrod(-24.25,-21.75,15,0,ZC,bore=2.4)
    base=cut(box(62,3,9,-12,-20,ZC),yrod(-23,-17,4.6,0,ZC),
             *[box(9,6,4.4,x,-20,ZC) for x in (-36,-23)])
    for x in [-5,5]:
        disk=cut(disk,yrod(-25,-20,1.35,x,ZC))
        base=cut(base,yrod(-23,-17,1.9,x,ZC))
    add('G05','Cruzeta de rolagem · furação a 10','roll',GIMBAL,FOAM,disk,.9)
    base=join(base,box(2.4,22,8,17.5,-9.5,ZC),xrod(16.3,18.7,9,0,ZC))
    base=cut(base,xrod(15,21,2.15,0,ZC))
    base=join(base,cut(box(17.5,42,1.6,-35,-.5,ZC-7.2),box(9,24,5,-36.5,5.8,ZC-7.2)),box(3,4,9,-32,-18.5,ZC-4))
    for y in [-8.7,20.3]:
        base=join(base,box(3.8,5,12,-27.3,y,ZC-2))
        base=cut(base,xrod(-31,-24,2.1,y,ZC))
    add('G3','Forquilha de rolagem','roll',GIMBAL,TEAL,base,print_as=ORIGIN,support=True)
    servo=join(box(23,22.8,12.2,-32,5.8,ZC),box(2.2,32.4,12.2,-24.3,5.8,ZC),
               xrod(-20.5,-17.25,5,0,ZC))
    for y in [-8.7,20.3]:
        servo=cut(servo,xrod(-26,-22,2.2,y,ZC))
    add('S3','MG90S · elevação','roll',GIMBAL,BLACK,servo,13.4,'Tower Pro')
    add('G06','Fixadores do garfo e chicote do servo','roll',GIMBAL,COPPER,
        box(12,5,3,-35,7,ZC+8),1.1)


def camera(kit):
    add=kit.add
    bracket=box(26.6,13,1.6,0,0,ZC-10.3)
    for sign in [-1,1]:
        side=box(2,13,18,sign*12.3,0,ZC-2.1)
        bracket=join(bracket,side)
    bracket=join(bracket,xrod(-14.5,-13,12,0,ZC),xrod(11.3,13.3,9,0,ZC))
    bracket=cut(bracket,xrod(10,15,2.2,0,ZC),box(17,7,5,0,0,ZC-11))
    disk=xrod(-17.25,-14.5,14,0,ZC,bore=2.4)
    bracket=cut(bracket,xrod(-16,-10,4.6,0,ZC))
    for y in [-4.6,4.6]:
        disk=cut(disk,xrod(-18,-13,1.35,y,ZC))
        bracket=cut(bracket,xrod(-16,-10,1.9,y,ZC),xrod(-12.1,-10,3.35,y,ZC))
    add('G4','Berço 22 × 18 · trava por fita','camera',GIMBAL,COPPER,bracket,print_as=ORIGIN)
    add('G07','Cruzeta de elevação · furação a 9,2','camera',GIMBAL,FOAM,disk,.88)
    add('G08','Pivô liso M2 e porca','camera',GIMBAL,STEEL_BLUE,xrod(10.8,21,2,0,ZC),.5)
    pcb=box(21,9,17.8,0,-3,ZC)
    add('CAM','XIAO ESP32S3 Sense e microSD','camera',GIMBAL,GLASS,
        join(pcb,yrod(1.5,7.5,9,0,ZC)),6.6)
    add('G09','Cabo flexível e retenção da câmera','camera',GIMBAL,BLACK,box(11,3,2,0,-9,ZC-4),1.1)


def payload(kit):
    lower(kit)
    for part in kit.parts:
        if part.group==LOWER:
            part.body=part.body.translate((0,0,-LOWER_DROP))
    roll(kit)
    camera(kit)
