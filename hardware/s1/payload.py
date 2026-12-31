"""Isolated lower electronics deck, roll fork, pitch cradle and camera gateway."""

from kit import (BLACK, BOARD, COPPER, FOAM, GLASS, MINT, ORIGIN, SLATE, STEEL_BLUE, TEAL,
                 box, cut, join, zrod, xrod, yrod, pack, bar)
from hub import PIVOT, LOWER_DROP

LOWER = "Módulo"
GIMBAL = "Gimbal"
ZC = PIVOT


def deck():
    plate=zrod(-42,-39.5,80)
    for sign in [-1,1]:
        for off in [-8,19]:
            plate=cut(plate,box(3.1,5.6,6,17+14.6*sign,off,-41))
        for i in [-1,1]:
            plate=cut(plate,box(3,4,6,-19+i*11,4+10*sign,-41))
    plate=join(plate,box(34,26,2.5,0,37,-40.75),box(14,27,2.5,35,6,-40.75))
    for y in [-3,14]:
        plate=cut(plate,box(3,4,6,38,y,-41))
    for x,y,d in [(17,4,19),(-20,0,14),(15,23,10),(-20,19,10),(-6,-20,12)]:
        plate=cut(plate,zrod(-45,-38,d,x,y))
    for i in [-1,1]:
        for j in [-1,1]:
            plate=cut(plate,zrod(-45,-38,2.35,i*12.15,40+j*6))
    boss=zrod(-48,-33,19,bore=8.15)
    plate=join(plate,boss)
    return cut(plate,zrod(-50,-32,8.2),xrod(-12,12,2.15,0,-36.25))


def roll_bracket():
    base=box(35,14,2.4,-5.8,-31,-43.2-LOWER_DROP)
    for x in [-20.3,8.7]:
        base=join(base,box(5.2,9,50-LOWER_DROP,x,-37,-69-LOWER_DROP/2),
                  box(5.2,14,14,x,-33.5,-50-LOWER_DROP))
        base=cut(base,yrod(-43,-24,2.15,x,ZC),zrod(-56-LOWER_DROP,-41-LOWER_DROP,2.1,x,-31))
    return base


def lower(kit):
    add=kit.add
    platform=deck()
    for x in [-20.3,8.7]:
        platform=cut(platform,zrod(-44,-38,2.25,x,-31))
    adapter=box(28,12,2,17,-19,-65.5)
    pillars=[]
    for x in [7,24]:
        platform=cut(platform,zrod(-45,-38,2.2,x,-20))
        adapter=cut(adapter,zrod(-69,-63,2.2,x,-20))
        pillars.append(join(zrod(-66.5,-36.5,2,x,-20),zrod(-64.5,-42,4.2,x,-20),
                            zrod(-68.5,-66.5,4,x,-20),zrod(-39.5,-37,4.4,x,-20)))
    add('G10','M2 × 30 e espaçadores 22,5 · par','yaw',LOWER,STEEL_BLUE,pack(*pillars),2.6)
    add('G1','Mesa inferior Ø80','yaw',LOWER,SLATE,platform,print_as=ORIGIN,support=True)
    add('G2','Estribo do eixo de rolagem','yaw',GIMBAL,MINT,roll_bracket(),print_as=(90,0,0),support=True)
    add('BT2','Tattu 2S 450 mAh JST-SYP','yaw',LOWER,BLACK,box(25,44,14,17,6,-55),29,'Helitec')
    for y in [-8,19]:
        add('G01','Cinta · bateria inferior','yaw',LOWER,COPPER,box(29,5,1,17,y,-62.5),.8)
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
    add('G03','Parafusos, travas e espaçadores','yaw',LOWER,STEEL_BLUE,
        pack(*[zrod(-45.25,-42,4.3,i*12.15,40+j*6,bore=2.3) for i in [-1,1] for j in [-1,1]]),4.9)
    add('G04','Chicote e cabos flexíveis','yaw',LOWER,COPPER,bar((-3,5,-61),(-3,30,-61),2.1),4.6)


def roll(kit):
    add=kit.add
    motor=join(box(22.8,23,12.2,-5.8,-39,ZC),box(32.4,2.2,12.2,-5.8,-31.4,ZC),
               yrod(-27.5,-24.25,5,0,ZC))
    for x in [-20.3,8.7]:
        motor=cut(motor,yrod(-36,-29,2.2,x,ZC))
    add('S2','MG90S · rolagem','yaw',GIMBAL,BLACK,motor,13.4,'Tower Pro')
    disk=yrod(-24.25,-21.75,15,0,ZC,bore=2.4)
    base=cut(box(62,3.5,10,-12,-20,ZC),yrod(-23,-17,4.6,0,ZC))
    for x in [-5,5]:
        disk=cut(disk,yrod(-25,-20,1.35,x,ZC))
        base=cut(base,yrod(-23,-17,1.9,x,ZC))
    add('G05','Cruzeta de rolagem · furação a 10','roll',GIMBAL,FOAM,disk,.9)
    base=join(base,box(3,24,10,17.5,-8,ZC),xrod(16,19,10,0,ZC))
    base=cut(base,xrod(15,21,2.15,0,ZC))
    base=join(base,box(17.5,42,2.2,-35,-.5,ZC-7.5),box(3,6,9,-32,-16,ZC-4))
    for y in [-8.7,20.3]:
        base=join(base,box(4.6,5.1,16.8,-27.7,y,ZC-.15),box(7.2,5,2.2,-29,y,ZC-7.5))
        base=cut(base,xrod(-31,-24,2.1,y,ZC))
    add('G3','Forquilha de rolagem','roll',GIMBAL,TEAL,base,print_as=ORIGIN,support=True)
    servo=join(box(23,22.8,12.2,-32,5.8,ZC),box(2.2,32.4,12.2,-24.3,5.8,ZC),
               xrod(-20.5,-17.25,5,0,ZC))
    for y in [-8.7,20.3]:
        servo=cut(servo,xrod(-26,-22,2.2,y,ZC))
    add('S3','MG90S · elevação','roll',GIMBAL,BLACK,servo,13.4,'Tower Pro')
    add('G06','Fixadores do garfo e chicote do servo','roll',GIMBAL,COPPER,
        box(12,5,3,-35,7,ZC+8),1.4)


def camera(kit):
    add=kit.add
    bracket=box(27,15,2,0,0,ZC-10.5)
    for sign in [-1,1]:
        bracket=join(bracket,box(2.5,15,20,sign*12.25,0,ZC-1.5))
    bracket=join(bracket,xrod(-14.5,-13,12,0,ZC))
    bracket=cut(bracket,xrod(10,15,2.2,0,ZC),box(15,6,5,0,0,ZC-11))
    disk=xrod(-17.25,-14.5,14,0,ZC,bore=2.4)
    bracket=cut(bracket,xrod(-16,-10,4.6,0,ZC))
    for y in [-4.6,4.6]:
        disk=cut(disk,xrod(-18,-13,1.35,y,ZC))
        bracket=cut(bracket,xrod(-16,-10,1.9,y,ZC),xrod(-12.35,-10,3.35,y,ZC))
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
