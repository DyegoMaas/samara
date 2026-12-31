"""A two-axis carriage. After weighing, slide the saddle and positive-Y tray, then lock both."""

from math import cos, sin, radians
import cadquery as cq
from kit import (AL, BLACK, BOARD, COPPER, FOAM, MINT, ORIGIN, SLATE, STEEL_BLUE, TEAL,
                 YELLOW, box, bar, cut, join, zrod, mass, cg, pack, rot, X)
from propulsion import BEAM_Y, MOTOR

PACK = "Energia"
AVIONICS = "Aviônica"
TRAY = "Travessa"
ESC_Y = -102
ELEV = -11.7
BANK = -7.25
DATUM = (0, BEAM_Y, ELEV)


def tray(w,length,offset):
    body=box(w,length,2,0,offset,-6)
    for i in [-1,1]:
        body=join(body,box(w,2,8,0,offset+i*(length/2-1),-2),
                  box(1.8,length,5,i*(w/2-.9),offset,-3.5))
        for sign in [-1,1]:
            body=cut(body,box(3,6.5,6,i*(w/2-4.3),offset+sign*length*.26,-6))
        for side in [-1,1]:
            body=cut(body,box(2.9,6,5,i*6.35,offset+side*length*.33,-6))
        for shift in (-.16,.16):
            body=cut(body,box(w*.21,length*.19,5,i*(w*.18),offset+shift*length,-6))
    return cut(body,zrod(-8,-4,2.3,0,offset),
               cq.Solid.makeCone(1.15,2.4,1.25,(0,offset,-6.1),(0,0,1)))


def tray_pin(kit,offset,group):
    bolt=join(zrod(-19,-6,2,0,offset),
              cq.Solid.makeCone(1,2,1,(0,offset,-6),(0,0,1)),
              zrod(-17.6,-15,4.5,0,offset))
    kit.add('T09','Trava da bandeja · M2 × 14 escareado','rotor',group,BLACK,bolt,.67)


def carriage(kit, x):
    add=kit.add
    beam=cut(box(8,274,8,x,0,ELEV),box(6,276,6,x,0,ELEV))
    add('T01','Travessa Al 8 × 8 × 1 × 274','rotor',TRAY,STEEL_BLUE,beam,density=AL)
    top=box(20,21,3,x,BEAM_Y,6.5)
    pad=cut(box(20,21,6,x,BEAM_Y,-8),
            rot(box(30,40,32,x,BEAM_Y,ELEV-12),X,BANK,DATUM))
    base=cut(box(20,21,6,x,BEAM_Y,-16),
             rot(box(30,40,32,x,BEAM_Y,ELEV+12),X,BANK,DATUM))
    for dx in [-7,7]:
        for dy in [-7.65,7.65]:
            hole=zrod(-23,13,2.35,x+dx,BEAM_Y+dy)
            top,pad,base=(cut(p,hole) for p in (top,pad,base))
            add('T02','M2 × 30 + trava · cabeça baixa','rotor',TRAY,BLACK,join(zrod(-20.2,11,2,x+dx,BEAM_Y+dy),
                zrod(-20.2,-19,3.8,x+dx,BEAM_Y+dy),zrod(8,10.5,4.7,x+dx,BEAM_Y+dy)),1.06)
    stem=zrod(-22,12,3.4,x,BEAM_Y)
    top,pad,base=(cut(p,stem) for p in (top,pad,base))
    add("T08","Trava do cruzamento · M3 × 30","rotor",TRAY,BLACK,
        join(zrod(-19,11,3,x,BEAM_Y),zrod(-21.6,-19,5.6,x,BEAM_Y),zrod(8,11,6,x,BEAM_Y)),2.58)
    add("T1","Sela superior","rotor",TRAY,TEAL,top,print_as=ORIGIN)
    add("T2","Cunha de incidência da travessa","rotor",TRAY,COPPER,pad,print_as=(180,0,0))
    add("T5","Sela inferior inclinada","rotor",TRAY,TEAL,base,print_as=ORIGIN)


def upper_power(kit):
    add=kit.add
    tray_pin(kit,0,PACK)
    add('T3','Bandeja com cintas · 3S','rotor',PACK,TEAL,tray(39,66,0),print_as=ORIGIN)
    add('BT1','Tattu 3S 650 mAh XT30','rotor',PACK,YELLOW,box(31,58,16,0,0,4),
        59,'Helitec')
    add('T03','Manta isolante 1 mm','rotor',PACK,SLATE,box(32,59,1,0,0,-4.5),.65)
    for i in [-1,1]:
        add('T04','Cinta travada · bateria','rotor',PACK,BLACK,box(36,5,1,0,17*i,12.5),1.2)
    add('T05','Cabo XT30, desconector e fusível','rotor',PACK,COPPER,box(18,21,7,0,0,15.5),6)
    add('T06','Cintas da travessa · par','rotor',PACK,SLATE,pack(*[
        box(13,4,1,0,i*22,-15.5) for i in [-1,1]]),.8)


def controller(kit):
    add=kit.add
    tray_pin(kit,-84,AVIONICS)
    add('T4','Bandeja da eletrônica','rotor',AVIONICS,SLATE,tray(38,98,-84),print_as=ORIGIN)
    add('ESC','Skywalker V2 20 A · 5 V / 3 A','rotor',AVIONICS,BLACK,
        box(23,45,8,0,ESC_Y,-.8),19,'Hobbywing')
    add('U1','Waveshare ESP32-S3-Zero','rotor',AVIONICS,BOARD,box(18,24,5,5,-53,-2),3.1)
    add('U2','Ponte DRV8833 · N20','rotor',AVIONICS,BOARD,box(16,20,4,-4,-54,6),2.4)
    add('U8','UBEC 5 V / 3 A · rotor','rotor',AVIONICS,BLACK,box(12,26,11,0,-114,10),7,'Action Modelismo')
    add('U3','INA226 e shunt Kelvin','rotor',AVIONICS,BOARD,box(21,22,4,0,-82,9),4.3)
    add('U4','Proteções, portas e adaptador','rotor',AVIONICS,STEEL_BLUE,
        box(29,28,1.6,0,-53,2.5),4.6)
    add('T06','Cintas da travessa · par','rotor',AVIONICS,SLATE,pack(*[
        box(13,4,1,0,-84+i*32,-15.5) for i in [-1,1]]),.8)
    add('T07','Espaçadores, tração de fios, fixação','rotor',AVIONICS,COPPER,
        box(24,5,5,0,-70,-2),2.8)


def fit_balance(kit):
    """Solve both first moments of the rotating members, before rounding the witness marks."""
    add=kit.add
    add('F01','Três fases, sinal e capa','rotor',AVIONICS,COPPER,
        bar((MOTOR+13,25,9),(-83,25,9),3.6),5)
    add('F02','Chicote e conectores','rotor',AVIONICS,COPPER,
        bar((-39,-29,2),(-39,9,2),3),6.6)
    fixed=kit.select('rotor','wing','prop')
    first=len(kit.parts)
    carriage(kit,0)
    controller(kit)
    upper_power(kit)
    moving=kit.parts[first:]
    for part in moving:
        if part.code=='T01':
            part.body=rot(part.body,X,BANK,DATUM)
        elif part.group!=TRAY:
            part.body=rot(part.body.translate((0,0,ELEV+11)),X,BANK,DATUM)
    whole=fixed+moving
    battery=[p for p in moving if p.group==PACK]
    # Drill both tubes only after dry balancing. Solve again for the removed metal.
    rails={p.code:p for p in whole if p.code in ('D01','T01')}
    arm,beam=rails['D01'],rails['T01']
    raw_arm,raw_beam=arm.body,beam.body
    slope=radians(BANK)
    previous=None
    for _ in range(4):
        x,y,_=cg(whole)*mass(whole)
        mount=round(-x/mass(moving),2)
        pack_y=round(-y/mass(battery)/cos(slope),2)
        if previous==(mount,pack_y):
            break
        previous=(mount,pack_y)
        arm.body=cut(raw_arm,zrod(-6,6,3.3,mount,BEAM_Y))
        beam.body=cut(raw_beam,zrod(-22,0,3.3,0,BEAM_Y),
                      *[rot(zrod(-24,-4,2.25,0,v),X,BANK,DATUM) for v in [pack_y,-84]])
        for rail in [arm,beam]:
            rail.grams=rail.body.Volume()*AL
    for part in moving:
        travel=pack_y if part.group==PACK else 0
        part.body=part.body.translate((mount,travel*cos(slope),travel*sin(slope)))
    centre=next(p for p in battery if p.code=="BT1").center
    kit.adjustment.update(beam_x=mount,battery_y=centre[1],pack_station=pack_y,bank=BANK)
