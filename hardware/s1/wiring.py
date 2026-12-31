"""Point-to-point harness and adapter circuits. Named module pads, numbered IC pins."""
from dataclasses import dataclass
from collections import defaultdict
from kit import RECORDS, csv_file


@dataclass
class Device:
    ref: str
    value: str
    left: list
    right: list
    kind: str = 'block'

    def pins(self):
        return self.left+self.right


def pins(text):
    """Pin fields: number, pad name, net and optional KiCad electrical role."""
    out=[]
    for spec in text.split():
        number,name,net,*role=spec.split(':')
        out.append((number,name,net,role[0] if role else 'passive'))
    return out


def block(ref,value,left,right):
    return Device(ref,value,pins(left),pins(right))


def pair(ref,value,a,b):
    kind=ref.rstrip('0123456789')
    ends={'D':('K','A'),'C':('+','-'),'F':('1','2')}.get(kind,('1','2'))
    return Device(ref,value,[('1',ends[0],a,'passive')],[('2',ends[1],b,'passive')],kind)


def buffer(ref,v,g,enable,signal,outputs):
    return block(ref,'SN74AHCT125 · SO14',
        f'14:VCC:{v} 7:GND:{g} 1:1OE#:{enable}:input 2:1A:{signal[0]}:input '
        f'4:2OE#:{g}:input 5:2A:{signal[1]}:input 9:3A:{g} 12:4A:{g}',
        f'3:1Y:{outputs[0]}:tri_state 6:2Y:{outputs[1]}:tri_state '
        f'10:3OE#:{v} 13:4OE#:{v} 8:3Y:- 11:4Y:-')


def rotor():
    g,v,logic='G_R','5V_R','3V3_R'
    supply=[
        block('BT1','3S · 650 mAh · XT30','-:B-:G_R','+:B+:BT1_P'),
        pair('F1','15 A · 32 V DC','BT1_P','FUSED_R'),
        pair('R1','2 mΩ · 2 W · 1%','FUSED_R','BUS_R'),
        pair('X1','Armar · laço XT30','BUS_R','ESC_IN'),
        pair('C1','470 µF · 25 V','ESC_IN',g),
        pair('D1','SMBJ13A','ESC_IN',g),
        block('ESC1','Skywalker V2 · 20 A',
              'B+:VBAT:ESC_IN B-:GND:G_R SIG:PWM:THROTTLE:input S-:SGND:G_R R:BEC:-',
              'A:U:PH_U B:V:PH_V C:W:PH_W'),
        block('M1','EMAX · 2300 KV','U:U:PH_U V:V:PH_V W:W:PH_W',''),
        block('U8','THA005201 · 5 V / 3 A',
              'I+:IN+:BUS_R I-:IN-:G_R','O+:OUT+:5V_R:power_out O-:OUT-:G_R'),
        pair('C2','220 µF · 10 V',v,g),
        pair('FB1','600 Ω @ 100 MHz · 1 A',v,'MCU_R'),
        pair('C3','22 µF · 10 V','MCU_R',g),
        pair('C4','100 nF','MCU_R',g)]
    controller=[
        block('U1','ESP32-S3-Zero · rotor',
              '5V:5V:MCU_R GND:GND:G_R 3V3:3V3:3V3_R:power_out 1:GP1:RPM:input '
              '2:GP2:FAULT_N:input 4:GP4:SDA_R:bidirectional 5:GP5:SCL_R:output 12:GP12:ALERT_N:input',
              '6:GP6:WAKE:output 7:GP7:IN_A1:output 8:GP8:IN_A2:output '
              '9:GP9:ESC_3:output 10:GP10:STEP_3:output 11:GP11:ENABLE:output'),
        pair('R2','2,2 kΩ',logic,'SDA_R'),
        pair('R3','2,2 kΩ',logic,'SCL_R'),
        block('U3','INA226 · VSSOP10',
              '1:A1:G_R 2:A0:G_R 3:ALERT#:ALERT_N:open_collector 4:SDA:SDA_R:bidirectional 5:SCL:SCL_R:input',
              '6:VS:3V3_R 7:GND:G_R 8:VBUS:BUS_R 9:IN-:SENSE_L 10:IN+:SENSE_H'),
        pair('R4','10 Ω · Kelvin +','FUSED_R','SENSE_H'),
        pair('R5','10 Ω · Kelvin −','BUS_R','SENSE_L'),
        pair('C5','100 nF · X7R','SENSE_H','SENSE_L'),
        pair('R6','10 kΩ',logic,'ALERT_N'),
        pair('C6','100 nF · U3',logic,g),
        block('E1','AS5600 · SO8 · E02',
              '1:VDD5V:3V3_R 2:VDD3V3:3V3_R 3:OUT:- 4:GND:G_R',
              '5:PGO:- 6:SDA:SDA_R:bidirectional 7:SCL:SCL_R:input 8:DIR:G_R'),
        pair('C7','1 µF · E1',logic,g),
        pair('C8','100 nF · E1',logic,g)]
    control=[
        buffer('U4',v,g,'INHIBIT',('ESC_3','STEP_3'),('ESC_5','STEP_5')),
        pair('C9','100 nF · U4',v,g),
        pair('R7','47 kΩ','ESC_3',g),
        pair('R8','47 kΩ','STEP_3',g),
        pair('R9','100 Ω','ESC_5','THROTTLE'),
        pair('R10','10 kΩ','THROTTLE',g),
        pair('R11','100 Ω','STEP_5','PITCH_PWM'),
        block('S1','MG90S · passo','P:+5:5V_R G:GND:G_R','S:PWM:PITCH_PWM:input'),
        block('Q1','2N7002 · SOT23','1:G:ENABLE 2:S:G_R','3:D:INHIBIT:open_collector'),
        pair('R12','47 kΩ','ENABLE',g),
        pair('R13','10 kΩ',v,'INHIBIT'),
        block('E2','QRE1113GR · RPM',
              '1:A:IR_A 2:K:G_R','3:C:IR_C 4:E:G_R'),
        pair('R14','150 Ω',logic,'IR_A'),
        pair('R15','10 kΩ',logic,'IR_C'),
        block('U9','SN74LVC1G14 · DBV','1:NC:- 2:A:IR_C:input 3:GND:G_R','4:Y:RPM:output 5:VCC:3V3_R'),
        pair('C10','100 nF · U9',logic,g)]
    yaw=[
        block('U2','DRV8833 · PWP16',
              '1:nSLEEP:WAKE:input 2:AOUT1:Y_A:output 3:AISEN:Y_LIMIT 4:AOUT2:Y_B:output '
              '5:BOUT2:- 6:BISEN:G_R 7:BOUT1:- 8:nFAULT:FAULT_N:open_collector 17:PAD:G_R',
              '9:BIN1:G_R 10:BIN2:G_R 11:VCP:CP 12:VM:5V_R 13:GND:G_R 14:VINT:REG '
              '15:AIN2:IN_A2:input 16:AIN1:IN_A1:input'),
        pair('C11','10 nF · 25 V · X7R','CP',v),
        pair('C12','2,2 µF · 10 V','REG',g),
        pair('C13','10 µF · 16 V · X7R',v,g),
        pair('C14','100 nF · VM',v,g),
        pair('R16','0,82 Ω · 0,25 W','Y_LIMIT',g),
        pair('R17','10 kΩ',logic,'FAULT_N'),
        pair('R18','47 kΩ','WAKE',g),
        block('M2','GA12-N20 · 6 V em 5 V','A:A:Y_A','B:B:Y_B'),
        pair('C15','100 nF · no motor','Y_A','Y_B')]
    return [
        ('Potência e tração',supply,['X1 removido corta a potência do ESC.','Isole o fio vermelho do BEC do ESC.','Retorno de sinal separado até a estrela.']),
        ('Controle e medição',controller,['U3 em 0x40. E1 em 0x36, sem gravar OTP.','R4 e R5 saem dos terminais de R1.','Um único par de pull-ups no barramento.']),
        ('Passo, habilitação e RPM',control,['Q1 desliga a saída de comando no reset.','E2 lê uma marca por volta da campana.','Aferir a distância e o contraste em bancada.']),
        ('Guinada contínua',yaw,['Ponte A em PWM. Ponte B desabilitada.','Limite nominal de 244 mA em R16.','Use o encapsulamento PWP com pad térmico.'])]


def payload():
    g,v,logic='G_C','5V_C','3V3_C'
    supply=[
        block('BT2','2S · 450 mAh · JST-SYP','-:B-:G_C','+:B+:BT2_P'),
        pair('F2','3 A · 32 V DC','BT2_P','BUS_C'),
        block('U7','THA005201 · 5 V / 3 A','I+:IN+:BUS_C I-:IN-:G_C',
              'O+:OUT+:5V_C:power_out O-:OUT-:G_C'),
        pair('C16','100 µF · 16 V','BUS_C',g),
        pair('C17','470 µF · 10 V',v,g),
        pair('FB2','600 Ω @ 100 MHz · 1 A',v,'MCU_C'),
        pair('C18','22 µF · 10 V','MCU_C',g),
        pair('C19','100 nF','MCU_C',g),
        pair('R19','100 kΩ · 1%','BUS_C','ADC_2S'),
        pair('R20','33 kΩ · 1%','ADC_2S',g),
        pair('C20','100 nF · ADC','ADC_2S',g)]
    sensors=[
        block('U5','ESP32-S3-Zero · módulo',
              '5V:5V:MCU_C GND:GND:G_C 3V3:3V3:3V3_C:power_out 1:GP1:ADC_2S:input '
              '2:GP2:REC_OK:input 4:GP4:SDA_C:bidirectional 5:GP5:SCL_C:output 6:GP6:IMU_INT:input',
              '7:GP7:RC_TX:output 8:GP8:RC_RX:input 9:GP9:ROLL_3:output 10:GP10:TILT_3:output '
              '11:GP11:FLOW_TX:output 12:GP12:FLOW_RX:input 13:GP13:REC_CTL:output'),
        pair('R21','2,2 kΩ',logic,'SDA_C'),
        pair('R22','2,2 kΩ',logic,'SCL_C'),
        block('U6','GY-521 · MPU-6050',
              'V:VCC:3V3_C G:GND:G_C SCL:SCL:SCL_C:input SDA:SDA:SDA_C:bidirectional',
              'AD0:AD0:G_C INT:INT:IMU_INT:output XDA:XDA:- XCL:XCL:-'),
        pair('C21','100 nF · U6',logic,g),
        block('U13','MTF-01 · FLOW','5V:5V:5V_C G:GND:G_C','TX:TX:FLOW_RX:output RX:RX:FLOW_TX:input'),
        pair('C22','10 µF · 10 V',v,g)]
    servo=[
        buffer('U10',v,g,g,('ROLL_3','TILT_3'),('ROLL_5','TILT_5')),
        pair('C23','100 nF · U10',v,g),
        pair('R23','47 kΩ','ROLL_3',g),
        pair('R24','47 kΩ','TILT_3',g),
        pair('R25','100 Ω','ROLL_5','ROLL_PWM'),
        pair('R26','100 Ω','TILT_5','TILT_PWM'),
        block('S2','MG90S · rolagem','P:+5:5V_C G:GND:G_C','S:PWM:ROLL_PWM:input'),
        block('S3','MG90S · elevação','P:+5:5V_C G:GND:G_C','S:PWM:TILT_PWM:input')]
    radio=[
        block('U14','EP1 TCXO · RX','5V:5V:5V_C G:GND:G_C','TX:TX:RC_RX:output RX:RX:RC_TX:input'),
        pair('C24','10 µF · 10 V',v,g),
        pair('D2','SS34 · entrada da câmera','CAM_V',v),
        pair('C25','100 µF · 10 V','CAM_V',g),
        block('U12','XIAO S3 Sense · CAM','5V:5V:CAM_V G:GND:G_C','D0:D0:REC:input D1:D1:ACK:output'),
        pair('R27','1 kΩ','REC_CTL','REC'),
        pair('R28','1 kΩ','ACK','REC_OK'),
        pair('R29','47 kΩ','REC',g)]
    return [
        ('Energia e bateria',supply,['ADC1 em GP1. Relação 133 / 33.','Aferir a queda do chicote sob carga.','Meça cada célula no conector de balanço.']),
        ('Navegação',sensors,['U6 em 0x68. Confira a tensão após o LDO.','U13 em Micolink, UART 115200, 3,3 V.','Abaixo de 8 cm, descarte o fluxo óptico.']),
        ('Servos de câmera',servo,['GP9 controla a rolagem. GP10, a elevação.','PWM de 50 Hz. Limite o curso no berço.','Retornos de potência direto à saída de U7.']),
        ('Rádio e vídeo',radio,['UART CRSF 420000. TX e RX cruzados.','D0 solicita gravação. D1 confirma.','D2 com cátodo voltado para a câmera.'])]


def inspect(sections):
    nodes=defaultdict(list)
    references=set()
    for _,devices,_ in sections:
        for part in devices:
            assert part.ref not in references,part.ref
            references.add(part.ref)
            assert len({pin[0]for pin in part.pins()})==len(part.pins())
            for number,name,net,role in part.pins():
                if net!='-':
                    nodes[net].append((part.ref,number,name,role))
    for name,net in nodes.items():
        assert len(net)>1,(name,net)
        assert sum(r[-1] in ('output','power_out','tri_state') for r in net)<=1,(name,net)
    return nodes


def records():
    rows=[]
    material=[]
    sides={'rotor':rotor(),'module':payload()}
    nets={key:inspect(value)for key,value in sides.items()}
    assert not set(nets['rotor']) & set(nets['module'])
    for side,sections in sides.items():
        for title,devices,_ in sections:
            for d in devices:
                material.append(dict(domain=side,group=title,ref=d.ref,value=d.value))
                for number,name,wire,role in d.pins():
                    rows.append(dict(domain=side,ref=d.ref,pin=number,pad=name,net=wire,role=role))
    csv_file(RECORDS/'wires.csv',rows)
    csv_file(RECORDS/'electrical.csv',material)
    print(len(material),'elements,',len(rows),'pads,',sum(map(len,nets.values())),'distinct nets')


if __name__=='__main__':
    records()
