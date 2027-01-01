"""Battery and avionics booms. Slide the motor mount and the pack on their tubes, then lock both."""

from kit import (BLACK, BOARD, CARBON, WOOD, COPPER, ORIGIN, SLATE, STEEL_BLUE, TEAL, TUBE, TUBE_BORE,
                 YELLOW, DROOP, X, Y, Z, plug, xrod, drooped, box, bar, cut, join, zrod, yrod, mass, cg, pack)
from math import cos, sin, radians
from propulsion import MOTOR, SLEEVE, SPARE, TRUNK_START, CLEAR, arm, side_bolt
from hub import PACK_X, PACK_BOOM, AFT_X, AFT_BOOM

PACK = "Energia"
AVIONICS = "Aviônica"
TRAY = "Lanças"
# Everything that slides along the arm with the motor.
MOTOR_END = ('P1','RPM','M1','M1R','H1','D02','D03','D04','D06','F01')
# Distance from the hub axis to the middle of the electronics tray.
AFT = -106
# The pack rides on top of its boom.
PACK_Z = PACK_BOOM+TUBE/2+1.6+8.4
PIN = -8
BOOM_START, BOOM_END = 11, 146


def windows(body,w,length,z):
    """Lighten a plate with three pairs of openings between the straps."""
    for i in [-1,1]:
        for y in (-.31,0,.31):
            body=cut(body,box(w*.5-7.4,length*.31-5,6,i*(w*.25+1.9),y*length,z))
    return body


def pack_cradle():
    """Pack plate at the local origin, boom sleeves below. The outer lip takes the spin load."""
    z=PACK_BOOM+TUBE/2+.9
    body=windows(box(32,60,1.4,0,0,z),32,60,z)
    body=join(body,box(32,1.8,11,0,30.2,z+4.8))
    for y in (-22,22):
        body=join(body,yrod(y-4,y+4,SLEEVE,0,PACK_BOOM))
        body=cut(body,*[box(1.8,5.6,6,i*13.6,y,z) for i in (-1,1)])
    body=cut(body,yrod(-40,40,CLEAR,0,PACK_BOOM),xrod(-9,9,2.2,PIN-14,PACK_BOOM),
             box(40,80,20,0,0,z+10.7).intersect(box(31.6,58.6,30,0,0,z+10)))
    return body


def avionics_tray():
    w,length,z=36,96,AFT_BOOM+5.6
    body=box(w,length,1.4,0,AFT,z)
    for i in (-1,1):
        body=join(body,box(1.2,length,3,i*(w/2-.6),AFT,z+1.2))
    body=join(body,box(w,1.6,9,0,AFT-length/2+.8,z+3.8))
    for y in (AFT-34,AFT+34):
        body=join(body,yrod(y-3.5,y+3.5,SLEEVE,0,AFT_BOOM))
    return cut(body,yrod(AFT-60,AFT+60,CLEAR,0,AFT_BOOM),
               box(w-2.6,length-3.4,12,0,AFT,z+6.7),
               xrod(-9,9,2.2,AFT+34,AFT_BOOM))


def upper_power(kit):
    add=kit.add
    add('T3','Berço da bateria · 3S','rotor',PACK,TEAL,pack_cradle(),print_as=ORIGIN,support=True)
    add('T09','M2 × 18 + trava · berço','rotor',PACK,BLACK,side_bolt(PIN-14,PACK_BOOM),.75)
    add('T11','Bucha de madeira do berço Ø8,9 × 8','rotor',PACK,COPPER,plug((0,PIN-14,PACK_BOOM),Y,X),density=WOOD)
    add('BT1','Tattu 3S 650 mAh XT30','rotor',PACK,YELLOW,box(31,58,16,0,0,PACK_Z),59,'Helitec')
    add('T03','Manta de isolamento 0,4','rotor',PACK,BLACK,box(30,56,.4,0,0,PACK_Z-8.2),.4)
    for i in [-1,1]:
        add('T04','Cinta travada · bateria','rotor',PACK,BLACK,box(33,5,.8,0,22*i,PACK_Z+8.4),.6)
    add('T05','Cabo XT30, desconector e fusível','rotor',PACK,COPPER,box(18,21,7,0,0,PACK_Z+12.4),6)


def controller(kit):
    add=kit.add
    add('T4','Bandeja da eletrônica','rotor',AVIONICS,SLATE,avionics_tray(),print_as=ORIGIN,support=True)
    add('T09','M2 × 18 + trava · bandeja','rotor',AVIONICS,BLACK,side_bolt(AFT+34,AFT_BOOM),.75)
    add('F03','Três fases e sinal · trecho da lança','rotor',AVIONICS,COPPER,yrod(-100,-14,3.6,5,AFT_BOOM-8.6),3.1)
    d,z=AFT+84,AFT_BOOM+12
    add('ESC','Skywalker V2 20 A · 5 V / 3 A','rotor',AVIONICS,BLACK,box(23,45,8,0,-102+d,z-1.6),19,'Hobbywing')
    add('U1','Waveshare ESP32-S3-Zero','rotor',AVIONICS,BOARD,box(18,24,5,5,-53+d,z-2.6),3.1)
    add('U2','Ponte DRV8833 · N20','rotor',AVIONICS,BOARD,box(16,20,4,-4,-54+d,z+5.2),2.4)
    add('U8','UBEC 5 V / 3 A · rotor','rotor',AVIONICS,BLACK,box(12,26,11,0,-114+d,z+9.2),7,'Action Modelismo')
    add('U3','INA226 e shunt Kelvin','rotor',AVIONICS,BOARD,box(21,22,4,0,-82+d,z+8.2),4.3)
    add('U4','Proteções, portas e adaptador','rotor',AVIONICS,STEEL_BLUE,box(29,28,1.6,0,-53+d,z+1.7),4.6)
    add('T06','Cintas da bandeja · par','rotor',AVIONICS,SLATE,pack(*[
        box(26,4,.8,0,AFT+i*14,z+2.9) for i in (-1.7,-.6)]),.5)
    add('T07','Espaçadores, tração de fios, fixação','rotor',AVIONICS,COPPER,box(24,5,4,0,-70+d,z-3),1.6)


def fit_balance(kit):
    """Solve both first moments of the rotating members, before rounding the witness marks."""
    add=kit.add
    add('F02','Chicote e conectores','rotor',AVIONICS,COPPER,
        bar((2,-13,-15.5),(38,-13,-15.5),3),6.6)
    aft=yrod(AFT-46,-11,TUBE,0,AFT_BOOM,bore=TUBE_BORE)
    aft=cut(aft,zrod(AFT_BOOM-6,AFT_BOOM+6,2.1,0,-26),xrod(-6,6,2.1,AFT+34,AFT_BOOM))
    first=len(kit.parts)
    add('T10',f'Lança da eletrônica · carbono Ø10 × 9 × {35-AFT}','rotor',TRAY,BLACK,aft,density=CARBON)
    for y,hole in [(-26,Z),(AFT+34,X)]:
        add('T12','Bucha de madeira da lança Ø8,9 × 8','rotor',TRAY,COPPER,plug((0,y,AFT_BOOM),Y,hole),density=WOOD)
    controller(kit)
    for part in kit.parts[first:]:
        part.body=part.body.translate((AFT_X,0,0))
    first=len(kit.parts)
    fore=yrod(BOOM_START,BOOM_END,TUBE,0,PACK_BOOM,bore=TUBE_BORE)
    fore=cut(fore,zrod(PACK_BOOM-6,PACK_BOOM+6,2.1,0,24))
    add('T01',f'Lança da bateria · carbono Ø10 × 9 × {BOOM_END-BOOM_START}','rotor',TRAY,BLACK,fore,density=CARBON)
    add('T12','Bucha de madeira da lança Ø8,9 × 8','rotor',TRAY,COPPER,plug((0,24,PACK_BOOM),Y,Z),density=WOOD)
    upper_power(kit)
    for part in kit.parts[first:]:
        part.body=part.body.translate((PACK_X,0,0))
    battery=kit.select_group(PACK)
    # Drill the tubes for the mount and the cradle only after dry balancing.
    motor=[p for p in kit.parts if p.code in MOTOR_END]
    whole=kit.select('rotor','wing','prop')
    beam,trunk=(next(p for p in whole if p.code==code) for code in ('T01','D01'))
    raw_beam=beam.body
    previous=None
    for _ in range(6):
        x,y,_=cg(whole)*mass(whole)
        slide=round(-x/mass(motor)/cos(radians(DROOP)),2)
        pack_y=round(-y/mass(battery),2)
        if previous and abs(slide)<.005 and pack_y==previous:
            break
        for part in motor:
            part.body=part.body.translate((slide*cos(radians(DROOP)),0,slide*sin(radians(DROOP))))
        shift=pack_y
        for part in battery:
            part.body=part.body.translate((0,shift,0))
        kit.adjustment['slide']=kit.adjustment.get('slide',0)+slide
        kit.adjustment['pack']=kit.adjustment.get('pack',0)+shift
        previous=pack_y
        beam.body=cut(raw_beam,xrod(PACK_X-8,PACK_X+8,2.1,kit.adjustment['pack']+PIN-14,PACK_BOOM))
        trunk.body=drooped(arm(MOTOR+kit.adjustment['slide']))
        for tube in (beam,trunk):
            tube.grams=tube.body.Volume()*CARBON
    station=MOTOR+kit.adjustment['slide']
    trunk.label+=f' × {TRUNK_START-station+13+SPARE:.0f}'
    kit.adjustment.update(motor_station=station,motor_x=station*cos(radians(DROOP)),
                          motor_z=station*sin(radians(DROOP)),beam_x=PACK_X,
                          battery_y=kit.adjustment['pack'],pack_station=kit.adjustment['pack'])
