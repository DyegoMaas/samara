"""Estimate cut lengths and check every interconnect against the same electrical nets as KiCad."""

import csv
from collections import defaultdict
from kit import RECORDS, csv_file


# Layout groups are physical endpoints. Locally soldered parts use the same point name.
ROTOR = {
    'BT1': ('BT1', 'XT30 e cabo do pack superior'),
    'F1': ('F1', 'Fusível junto ao positivo da 3S'),
    'R-A': ('R1 U3 R4 R5 C5 R6 C6', 'Medição e distribuição na T4 · reserva U3'),
    'X1': ('X1', 'Laço de armar acessível com o conjunto imobilizado'),
    'ESC1': ('ESC1 C1 D1', 'Terminais do ESC e filtro na entrada'),
    'M1': ('M1', 'Motor de tração P1'),
    'U8': ('U8 C2', 'Regulador e distribuição de 5 V na T4'),
    'R-B': ('U1 R2 R3 U4 R7 R8 R9 R10 R11 Q1 R12 R13 C9 FB1 C3 C4 R14 R15 U9 C10',
            'Processador, habilitação e conformador na T4 · reserva U4'),
    'R-C': ('U2 C11 C12 C13 C14 R16 R17 R18', 'Ponte de potência na T4 · reserva U2'),
    'E1': ('E1 C7 C8', 'Sensor de fase E02 na ponte C2'),
    'E2': ('E2', 'Sensor de RPM na aba P1'),
    'M2': ('M2 C15', 'N20 e supressor na carcaça'),
    'S1': ('S1', 'Passo na C1'),
}
MODULE = {
    'BT2': ('BT2', 'JST-SYP da bateria de bordo'),
    'F2': ('F2', 'Fusível junto ao positivo da 2S'),
    'U7': ('U7 C16 C17', 'Regulador e distribuição de 5 V na G1'),
    'C-A': ('U10 C23 R23 R24 R25 R26 D2 C25 R27 R28 R29', 'Interface em G02, capacitor junto ao cabo'),
    'C-B': ('U5 FB2 C18 C19 R19 R20 C20 R21 R22', 'Processador, ADC e filtro sobre a mesa G1'),
    'U6': ('U6 C21', 'IMU no suporte de U5'),
    'U13': ('U13 C22', 'MTF-01 voltado para o piso'),
    'U14': ('U14 C24', 'Receptor EP1 na G1'),
    'U12': ('U12', 'Câmera no berço G4'),
    'S2': ('S2', 'Rolagem na G2'),
    'S3': ('S3', 'Elevação na G3'),
}

# (group, group, installed length in mm per wire, AWG, conductor names)
WIRE = [
    ('BT1','F1',35,18,'BT1_P'),
    ('F1','R-A',135,18,'FUSED_R'),
    ('R-A','X1',25,18,'BUS_R'),
    ('X1','ESC1',30,18,'ESC_IN'),
    ('BT1','R-A',190,18,'G_R'),
    ('R-A','ESC1',35,18,'G_R'),
    ('ESC1','M1',285,20,'PH_U PH_V PH_W'),
    ('R-A','U8',50,22,'BUS_R G_R'),
    ('U8','R-B',80,24,'5V_R G_R'),
    ('U8','R-C',85,24,'5V_R G_R'),
    ('R-A','R-B',50,28,'3V3_R ALERT_N SDA_R SCL_R'),
    ('R-B','R-C',35,28,'3V3_R IN_A1 IN_A2 FAULT_N WAKE'),
    ('R-B','ESC1',80,28,'THROTTLE G_R'),
    ('R-B','E1',145,28,'3V3_R G_R SDA_R SCL_R'),
    ('R-B','E2',250,28,'IR_A IR_C G_R'),
    ('R-C','M2',105,26,'Y_A Y_B'),
    ('U8','S1',230,24,'5V_R G_R'),
    ('R-B','S1',160,28,'PITCH_PWM'),
    ('BT2','F2',30,22,'BT2_P'),
    ('F2','U7',45,22,'BUS_C'),
    ('BT2','U7',75,22,'G_C'),
    ('U7','C-A',60,24,'5V_C G_C'),
    ('U7','C-B',90,24,'5V_C G_C'),
    ('U7','C-B',90,28,'BUS_C'),
    ('C-B','U6',30,28,'3V3_C G_C SDA_C SCL_C IMU_INT'),
    ('U7','U13',90,28,'5V_C G_C'),
    ('C-B','U13',80,28,'FLOW_TX FLOW_RX'),
    ('U7','U14',80,28,'5V_C G_C'),
    ('C-B','U14',50,28,'RC_TX RC_RX'),
    ('C-B','C-A',75,28,'ROLL_3 TILT_3 REC_CTL REC_OK'),
    ('C-A','U12',120,26,'CAM_V G_C'),
    ('C-A','U12',120,28,'REC ACK'),
    ('U7','S2',105,24,'5V_C G_C'),
    ('C-A','S2',80,28,'ROLL_PWM'),
    ('U7','S3',145,24,'5V_C G_C'),
    ('C-A','S3',125,28,'TILT_PWM'),
]

COPPER={18:.823,20:.518,22:.326,24:.205,26:.129,28:.081}


def grouping():
    groups={}
    places=[]
    for side,boards in [('rotor',ROTOR),('module',MODULE)]:
        for key,(members,note) in boards.items():
            for ref in members.split():
                assert ref not in groups
                groups[ref]=key
                places.append(dict(domain=side,ref=ref,point=key,location=note))
    csv_file(RECORDS/'locations.csv',places)
    with (RECORDS/'wires.csv').open() as f:
        records=list(csv.DictReader(f))
    assert set(groups)=={r['ref'] for r in records}
    nets=defaultdict(set)
    for r in records:
        if r['net']!='-':
            nets[r['net']].add(groups[r['ref']])
    return nets


def verify():
    nets=grouping()
    graph=defaultdict(lambda:defaultdict(set))
    rows=[]
    for a,b,length,gauge,signals in WIRE:
        side='rotor' if a in ROTOR else 'module'
        assert (a in ROTOR)==(b in ROTOR)
        for signal in signals.split():
            assert {a,b}<=nets[signal],(a,b,signal)
            graph[signal][a].add(b)
            graph[signal][b].add(a)
            rows.append(dict(domain=side,point_a=a,point_b=b,net=signal,
                             mm=length,awg=gauge,copper_g=round(length*COPPER[gauge]*.00896,4)))
    for name,points in nets.items():
        reached={min(points)}
        for _ in points:
            reached=reached.union(*(graph[name][x]for x in reached))
        assert reached==points,(name,points-reached)
    csv_file(RECORDS/'looms.csv',rows)
    for side in ['rotor','module']:
        section=[r for r in rows if r['domain']==side]
        print(side, len(section),'connections,',sum(r['mm']for r in section),'mm,',
              round(sum(r['copper_g']for r in section),2),'g bare copper')
    assert sum(x['mm'] for x in rows if x['awg']==18)==450


if __name__=='__main__':
    verify()
