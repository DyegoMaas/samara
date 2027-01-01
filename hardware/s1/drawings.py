"""Nine 1:1 A4 reference drawings from the joint axes and wing sections, in mm."""

import json
import math
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas
from kit import DROOP, OUT, RECORDS, TUBE, TUBE_BORE
from balance import AFT, BOOM_END, BOOM_START, PIN
from hub import LOWER_DROP
from propulsion import CLAMPS, HEIGHT_MT, HEIGHT_RS, HUB_HEIGHT, PLATE, SPARE, TRUNK_START
from wing import section, centerline, station, thickness, STATIONS, STRINGERS

INK='#102F3B'
TEAL='#00716B'
COLD='#52717D'
LINE='#ADBFC5'
MILD='#DDEEEB'
HOT='#AA441B'
ORANGE='#F2732E'
WHITE='#FFFFFF'
ROOT=11.5
WIDTH=297
H=210


def real(n,d=2):
    return (f'{n:.{d}f}'.rstrip('0').rstrip('.') if d else str(round(n))).replace('.',',')


class Drawing:
    def __init__(self,path):
        self.c=Canvas(str(path),pagesize=landscape(A4),invariant=1,pageCompression=1)
        self.c.setTitle('Sâmara S1 | Gabaritos de conferência | Escala 1:1')
        self.c.setAuthor('Sâmara')
        self.page=0

    def text(self,x,y,s,size=9,color=INK,bold=False,align='left',mono=False):
        c=self.c
        c.setFont(('Courier' if mono else 'Helvetica')+('-Bold' if bold else ''),size)
        c.setFillColor(HexColor(color))
        func={'left':c.drawString,'mid':c.drawCentredString,'right':c.drawRightString}[align]
        func(x*mm,(H-y)*mm,s)

    def stroke(self,color,width=.22,dash=False):
        self.c.setLineWidth(width*mm)
        self.c.setStrokeColor(HexColor(color))
        self.c.setDash([1.5*mm,mm] if dash else [])

    def line(self,x1,y1,x2,y2,color=INK,w=.2,dash=False):
        self.stroke(color,w,dash)
        self.c.line(x1*mm,(H-y1)*mm,x2*mm,(H-y2)*mm)

    def rect(self,x,y,w,h,stroke=INK,fill=None,pen=.23):
        self.stroke(stroke,pen)
        if fill:self.c.setFillColor(HexColor(fill))
        self.c.rect(x*mm,(H-y-h)*mm,w*mm,h*mm,fill=bool(fill))

    def circle(self,x,y,d,color=INK,width=.18):
        self.stroke(color,width)
        self.c.circle(x*mm,(H-y)*mm,.5*d*mm)

    def bore(self,x,y,d,color=TEAL,extent=2.3):
        self.circle(x,y,d,color)
        self.line(x-extent,y,x+extent,y,color,.13)
        self.line(x,y-extent,x,y+extent,color,.13)

    def path(self,points,color=TEAL,width=.23,close=True):
        self.stroke(color,width)
        p=self.c.beginPath()
        for i,(x,y) in enumerate(points):
            (p.lineTo if i else p.moveTo)(x*mm,(H-y)*mm)
        if close:p.close()
        self.c.drawPath(p,stroke=1,fill=0)

    def scale(self,x,y):
        self.line(x,y,x+100,y,TEAL,.2)
        for i in range(11):
            self.line(x+i*10,y-1.7 if i%5 else y-3,x+i*10,y,TEAL,.2)
        self.text(x+50,y-2.9,'CONTROLE   /   100 mm',7.5,TEAL,True,'mid',True)

    def start(self,title,tag):
        self.page+=1
        self.rect(ROOT,9,3,12,ORANGE,ORANGE)
        self.text(18,12.4,'SÂMARA   /   S1    +    PETG   0,4',8.4,TEAL,True,mono=True)
        self.text(18,20.5,title,18,INK,True)
        self.text(285.5,12.5,tag,8.6,COLD,True,'right',True)
        self.text(285.5,20.4,f'{self.page:02d}  /  09',13,INK,True,'right',True)
        self.line(ROOT,25,285.5,25,LINE)

    def end(self):
        self.line(ROOT,189,285.5,189,LINE)
        self.text(ROOT,195,'ESCALA  1:1   /   mm   /   A4   /   IMPRIMIR A 100%',8.2,TEAL,True,mono=True)
        self.text(ROOT,200.5,'Meça a régua antes de usar. Confira a peça real. Cotas numéricas prevalecem sobre o papel.',8.6,COLD)
        self.scale(185.5,200)
        self.c.showPage()

    def tube(self,x,y,length,height):
        self.rect(x,y-height/2,length,height)
        self.line(x-1.1,y,x+length+1.1,y,LINE,.14,True)

    def mark(self,x,y,d,txt,offset=0,col=TEAL,side=False):
        """Hole seen from above, or a dashed line across the tube when it runs side to side."""
        if side:
            self.line(x,y-6.5,x,y+6.5,col,.2,True)
        else:
            self.bore(x,y,d,col)
        self.line(x,y+2.5,x+offset,y+9,col,.18)
        self.text(x+offset,y+12.8,txt,8,col,True,'mid',True)


def mount_mark(model):
    """Distance along D01 from its hub end to the D03 hole."""
    return -1000*model['motorX']/math.cos(math.radians(DROOP))+TRUNK_START


def boom(d,x,y,length,holes,name,far):
    d.tube(x,y,length,TUBE)
    d.text(x,y-8.2,name,8.4,INK,True)
    d.text(x+length,y-8.2,far,7.5,TEAL,True,'right',True)
    d.text(x,y+13,'0',7.5,COLD)
    for at,key,color in holes:
        d.mark(x+at,y,2.1,key+'  '+real(at),0,color,key=='T09')


def arms(d,configs):
    d.start('Braço de tração e lanças','D01   /   T01   /   T10')
    d.text(ROOT,31.5,f'D01   ·   Tubo de carbono Ø{TUBE} × {TUBE_BORE}   /   vista de cima',12,INK,True)
    d.text(ROOT,37,'Meça a partir da ponta do núcleo. Sobreponha as marcas 90, 100 e 110 das duas tiras. O tubo sobra '+str(SPARE)+' mm além de P1 até o fim do ajuste.',9.1,COLD)
    d.tube(ROOT,52,120,TUBE)
    d.text(ROOT,44.6,'NÚCLEO   /   0   /   COMUM AOS DOIS MOTORES',7.8,TEAL,True,mono=True)
    for clamp in CLAMPS:
        at=TRUNK_START-clamp
        d.mark(ROOT+at,52,2.1,'C02  '+real(at),4 if at>10 else 0)
    for j,line in enumerate(['Furos de Ø2,1, na vertical, nas duas paredes.',
                             'Verde: comum aos dois motores. Laranja: depende do balanceamento.',
                             'P1 desliza sobre D01. Marque D03 só depois do equilíbrio a seco.',
                             'Corte a sobra rente a P1 depois de fixar D03.']):
        d.text(150,45.5+5.2*j,line,9,HOT if j==2 else COLD)
    start=80
    for j,(name,model) in enumerate(configs.items()):
        y=81+27*j
        at=mount_mark(model)
        length=at+13+SPARE
        d.tube(ROOT,y,length-start,TUBE)
        d.text(ROOT,y-8.2,name+f'   /   TUBO DE {length:.0f} mm',8.4,INK,True)
        d.text(ROOT+length-start,y-8.2,'PONTA DO MOTOR',7.5,TEAL,True,'right',True)
        d.mark(ROOT+at-start,y,2.1,'D03  '+real(at),0,HOT)
        cutting=ROOT+at+13-start
        d.line(cutting,y-6.5,cutting,y+6.5,HOT,.2,True)
        d.text(cutting+1.5,y+9.5,'corte '+real(at+13),7.5,HOT)
        for k in (90,100,110):
            d.line(ROOT+k-start,y-5,ROOT+k-start,y+5,LINE,.16,True)
            d.text(ROOT+k-start,y+9,str(k),7,COLD,False,'mid',True)
    for k in (90,100,110):
        d.line(ROOT+k,47,ROOT+k,57,LINE,.16,True)
        d.text(ROOT+k,61,str(k),7,COLD,False,'mid',True)
    d.line(ROOT,124,285.5,124,LINE)
    d.text(ROOT,130.5,f'T01 e T10   ·   Tubos de carbono Ø{TUBE} × {TUBE_BORE}   /   medida a partir do núcleo',11,INK,True)
    length=BOOM_END-BOOM_START
    for j,(name,model) in enumerate(configs.items()):
        holes=[(24-BOOM_START,'C02',TEAL),(1000*model['packStation']+PIN-14-BOOM_START,'T09',HOT)]
        boom(d,ROOT+j*139,143.7,length,holes,f'T01   /   {name}   /   {length} mm','BATERIA')
    aft=aft_length()
    boom(d,ROOT,172.5,aft,[(15,'C02',TEAL),(-(AFT+34)-11,'T09',TEAL)],f'T10   /   {aft} mm','ELETRÔNICA')
    for j,line in enumerate(['C02 fura na vertical. T09, tracejado, fura de lado a lado.',
                             'O furo laranja fica '+real(-(PIN-14))+' mm antes do centro da bateria.',
                             'Marcas válidas para as massas nominais. Com as peças pesadas,',
                             'gere a folha pela balança do projeto 3D.',
                             'Retire baterias, placas e cabos antes de furar.']):
        d.text(162,164.5+4.9*j,line,8.8,COLD)
    d.end()


def aft_length():
    """Length of the electronics boom, as cut in balance.py."""
    return 35-AFT


def main_spar(d):
    d.start('Longarina e eixo central','A01   /   J01')
    d.text(ROOT,32,f'A01   ·   Tubo de carbono Ø{TUBE} × {TUBE_BORE}   /   500 mm',12,INK,True)
    d.text(ROOT,37.6,'Vista da lateral. Os três furos atravessam o tubo na mesma direção. As cotas partem da extremidade interna, correspondente a X = 18.',9.1,COLD)
    for start,y in [(0,54),(230,91)]:
        x0=13.5-start
        d.tube(13.5,y,270,10)
        d.text(13.5,y-11.6,'NÚCLEO   /   0' if not start else '230   /   TRECHO COMUM',8.1,TEAL,True,mono=True)
        d.text(283.5,y-11.6,'270   /   TRECHO COMUM' if not start else 'PONTA   /   500',8.1,TEAL,True,'right',True)
        for k in (240,250,260):
            d.line(x0+k,y-5,x0+k,y+5,LINE,.16,True)
            d.text(x0+k,y+9,str(k),7,COLD,False,'mid',True)
        for i,x in enumerate(STATIONS):
            at=x-18
            if start<at<start+270:
                u=x0+at
                d.line(u,y-7,u,y+7,TEAL,.25)
                d.text(u-1.2,y-7.4,'W'+str(i+1),7.5,TEAL,True,'right',True)
                d.text(u-1.2,y+10,real(at),8,TEAL,True,'right',True)
        for at,hole,off in [(3,2.1,6),(53,2.1,-6),(498,1.26,-22)]:
            if start<at<start+270:
                d.mark(x0+at,y,hole,real(at)+'  Ø'+real(hole),off,HOT)
    d.text(ROOT,111,'Alinhe as marcas 240, 250 e 260 ao sobrepor as tiras. Verde indica o centro de cada nervura. Laranja marca os furos dos pinos.',9.1,COLD)
    d.line(ROOT,117,285.5,117,LINE)
    shaft=75+LOWER_DROP
    low=30-shaft
    pins=[(-36.25-LOWER_DROP-low,'J05'),(26-low,'J04')]
    d.text(ROOT,125,f'J01   ·   Tubo de carbono Ø8 × 6   /   {shaft} mm',11.7,INK,True)
    d.text(ROOT,131,'Cotas a partir da base da mesa G1. Furos paralelos.',9,COLD)
    d.tube(18,144,shaft,8)
    for at,name in pins:
        d.mark(18+at,144,2.12,real(at),0)
        d.text(18+at,137.5,name,8,COLD,True,'mid')
    d.text(18,163.5,f'Z = {low}',8,COLD,False,mono=True)
    d.text(18+shaft,163.5,'Z = +30',8,COLD,False,'right',True)
    d.text(ROOT,174,'J04 e J05   /   Ø2,12 para os dois pinos de Ø2.',9.3,INK,True)
    d.text(ROOT,180,'Confirme o encaixe do tampão J3 antes da fixação.',9.2,COLD)
    d.line(130,123,130,184,LINE)
    d.text(139,125,'Sequência axial da asa',11.7,INK,True)
    for j,(label,line) in enumerate([
      ('0 a 6','A07, bucha A12 e pino de 13 mm.'),
      ('6 a 10','Primeiro 6700 ZZ. Encoste na pista interna.'),
      ('46 a 50','Segundo 6700 ZZ e arruela axial A09 logo após.'),
      ('50,7 a 56','W10, bucha A12 e pino de 15 mm a 53.'),
      ('64 a 496','W1 a W9 em intervalos de 54. Marque pelo centro.'),
      ('496,88','Arruela de segurança A10, espessura de 0,5.'),
      ('498','Pino A11 de Ø1,2. Comprimento final de 14.'),
      ('500','Fim da longarina. Inspecione a borda do furo.')]):
        d.text(139,133+6.7*j,label,8.9,TEAL,True,mono=True)
        d.text(167,133+6.7*j,line,9.2,INK)
    d.end()


def ribs(d,start):
    d.start(f'Nervuras W{start+1} a W{start+3}  /  seção de montagem','ASA   /   OLHAR DO NÚCLEO PARA A PONTA')
    d.text(ROOT,32,'Bordo de ataque à esquerda (+Y). Em neutro, alinhe a cruz do eixo e o centro dos dois furos das varetas. O contorno representa a face externa.',9.2,COLD)
    d.text(63,39,'EIXO A01',7.5,TEAL,True,'mid',True)
    d.line(63,41,63,182,LINE,.15,True)
    for i in range(3):
        j=start+i
        r=STATIONS[j]
        chord,angle=section(r)
        cy=56+48*i
        d.line(16,cy,182,cy,LINE,.15,True)
        us=[.5-.5*math.cos(math.pi*k/140)for k in range(141)]
        hull=[]
        for side,xs in [(1,us),(-1,us[::-1])]:
            for u in xs:
                _,y,z=station(r,u,side*thickness(u,chord))
                hull.append((63-y,cy-z))
        d.path(hull,INK,.22)
        chord_line=[station(r,u)for u in [0,1]]
        d.path([(63-y,cy-z)for _,y,z in chord_line],COLD,.12,False)
        d.bore(63,cy,10.28,TEAL,6.4)
        for u in STRINGERS:
            _,y,z=centerline(u,r)
            d.bore(63-y,cy-z,2.5,HOT,2.2)
        a,b=chord_line
        d.line(63-b[1],cy-b[2],63-b[1],cy+29,LINE,.14)
        d.line(63-a[1],cy-a[2],63-a[1],cy+29,LINE,.14)
        d.line(63-a[1],cy+27.5,63-b[1],cy+27.5,COLD,.15)
        for _,y,z in [a,b]:
            d.line(62-y,cy+28.5,64-y,cy+26.5,COLD,.25)
        d.text(189,cy-7,f'W{j+1}   /   X = '+real(r)+' mm',12,TEAL,True)
        d.text(189,cy,'Corda '+real(chord)+' mm    /    Incidência '+real(angle,3)+'°',9.5,INK,True)
        d.text(189,cy+6,'A partir de A01    /    Y, Z em mm',8.4,COLD)
        for t,u in enumerate(STRINGERS):
            _,y,z=centerline(u,r)
            d.text(189,cy+12+t*5.7,'A0'+str(2+t)+'    Y '+real(y).rjust(6)+'    Z '+real(z).rjust(6),8.5,HOT,True,mono=True)
        d.text(189,cy+24,'Projeção horizontal  '+real(a[1]-b[1])+' mm',8.8,COLD)
        if i<2:d.line(188,cy+30,285.5,cy+30,LINE)
    d.end()


def actuator(d):
    d.start('Furação de referência dos atuadores','P1   /   M2   /   S1 A S3   /   G1')
    d.text(ROOT,33,'P1   /   Base M3',11.8,INK,True)
    d.text(110,33,'C1   /   N20',11.8,INK,True)
    d.text(199,33,'G1   /   MTF-01',11.8,INK,True)
    for x in [101,192]:d.line(x,30,x,98,LINE)
    x=51;y=56
    d.circle(x,y,25)
    d.rect(x-13,y-4,26,8,COLD)
    d.bore(x,y,8.4,TEAL,5.6)
    d.line(x-20,y,x+20,y,COLD,.12,True)
    d.line(x,y-20,x,y+20,COLD,.12,True)
    for i in range(4):
        d.c.saveState()
        d.c.translate(x*mm,(H-y)*mm)
        d.c.rotate(90*i)
        d.stroke(TEAL)
        d.c.roundRect(6.275*mm,-1.725*mm,4.95*mm,3.45*mm,1.725*mm)
        d.c.restoreState()
    for off in [-1,1]:
        d.bore(x+off*8,y,.42,HOT,1.1)
        d.bore(x,y+off*9.5,.42,HOT,1.1)
    x=147
    d.rect(x-6,y-5,12,10)
    d.bore(x,y,5.3)
    d.rect(x-6.5,y-2.55,13,5.1,HOT)
    for off in [-4.5,4.5]:
        d.stroke(TEAL)
        d.c.roundRect((x+off-.95)*mm,(H-y-1.6)*mm,1.9*mm,3.2*mm,.95*mm)
    d.circle(x,y,38,COLD,.14)
    x=240
    d.rect(x-29.3/2,y-8.5,29.3,17)
    for i in [-1,1]:
        for j in [-1,1]:
            d.bore(x+12.15*i,y+6*j,2.35)
    for left,lines in [(ROOT,[f'Face de {PLATE}. Rasgos de 3,45 × 4,95.','Cruz 16 × 19 no desenho. Centro Ø8,4.','Confirme M3 × 5 e folga das bobinas.']),
                       (110,['Entre centros de 9. Eixo D de 3.','Rasgos de 1,9 × 3,2. Vão central Ø5,3.','Rebaixo de 13 × 5,1, com 1,5 de fundo.']),
                       (199,['Malha 24,3 × 12. Furos da mesa Ø2,35.','Módulo de 29,3 × 17 com furos Ø2,5.','Oriente o sensor para baixo.'])]:
        for i,t in enumerate(lines):
            d.text(left,82+i*5.6,t,9.1,COLD)
    d.line(ROOT,102,285.5,102,LINE)
    d.text(ROOT,112,'S1, S2 e S3   /   abas MG90S',11.8,INK,True)
    d.text(114,112,'G05 e G07   /   cruzetas',11.8,INK,True)
    d.text(213,112,'C03 e W10   /   biela',11.8,INK,True)
    x,y=51,137
    d.rect(x-11.4,y-6.1,22.8,12.2)
    d.rect(x-16.2,y-6.1,32.4,12.2)
    for v in [-14.5,14.5]:d.bore(x+v,y,2.2)
    d.bore(x+5.8,y,5)
    for x,pitch in [(135,10),(174,9.2)]:
        d.circle(x,y,15 if pitch==10 else 14)
        d.bore(x,y,2.4)
        for i in [-1,1]:d.bore(x+i*pitch/2,y,1.35,HOT,1.6)
        d.text(x,y+12,real(pitch),8.6,TEAL,True,'mid',True)
    for x,r in [(222,12),(260,15)]:
        d.line(x,y-7,x,y-7+r)
        d.bore(x,y-7,1.7,HOT,2)
        d.bore(x,y-7+r,5 if r==12 else 10,TEAL,2)
    d.line(222,y-7,260,y-7,COLD,.17,True)
    d.text(241,y-10,'38',9,TEAL,True,'mid',True)
    for x,lines in [(ROOT,['Furos nas abas a 29. Corpo 22,8 × 12,2.','Veja se o eixo está deslocado 5,8 do centro.','Meça a altura do estriado antes de montar.']),
                    (114,['G05, rolagem, à esquerda. G07, elevação, à direita.','Use a cruzeta do estriado real como referência.','Teste o curso antes de inserir a câmera.']),
                    (213,['Eixos paralelos no neutro.','Raio de 12 no servo e 15 na asa.','Haste de aço de Ø1,5.'])]:
        for j,t in enumerate(lines):d.text(x,159+j*5.5,t,9.1,COLD)
    d.text(ROOT,182,'Tolerâncias de furação das peças impressas são propostas. Teste no cupom Q2. Não transfira medidas ao motor ou ao circuito comercial.',9.4,HOT,True)
    d.end()



def arc(chord, start, stop):
    """Develop a chord station without assuming that the twisted sheet is exactly flat."""
    us=[start+(stop-start)*(.5-.5*math.cos(math.pi*i/256)) for i in range(257)]
    pts=[(u*chord,thickness(u,chord)) for u in us]
    return math.fsum(math.dist(a,b) for a,b in zip(pts,pts[1:]))


def covering(d,outer):
    from wing import PIVOT
    d.page+=1
    left=28 if not outer else -164
    axis=75
    d.text(ROOT,12,'SÂMARA   /   S1',9,TEAL,True,mono=True)
    d.text(50,13,'Revestimento   /   '+('ponta' if outer else 'raiz'),14,INK,True)
    d.text(181,12,'A04  +  A05    /    CORTAR 2 VEZES',8.6,COLD,True,mono=True)
    d.text(285.5,13,f'{d.page:02d}  /  09',11.5,INK,True,'right',True)
    leading=[]; trailing=[]
    for j,t in enumerate(STATIONS):
        chord,_=section(t)
        leading.append((left+54*j,axis-arc(chord,0,PIVOT)))
        trailing.append((left+54*j,axis+arc(chord,PIVOT,1)))
    d.c.saveState()
    mask=d.c.beginPath()
    mask.rect((left+(192 if outer else -13))*mm,(H-190)*mm,253*mm,172*mm)
    d.c.clipPath(mask,stroke=0)
    for row,sign in [(leading,-1),(trailing,1)]:
        d.path(row,TEAL,.22,False)
        extended=[(x,y+9*sign)for x,y in row]
        d.path([(row[0][0]-9,extended[0][1]),*extended,
                (row[-1][0]+9,extended[-1][1])],HOT,.33,False)
    for j,((x,a),(_,b)) in enumerate(zip(leading,trailing)):
        d.line(x,a,x,b,LINE,.2,True)
        d.text(x,axis+7,'W'+str(j+1),9.3,TEAL,True,'mid',True)
        d.text(x,axis+12,real(b-a,1),8.1,COLD,False,'mid',True)
    for i,sign in [(0,-1),(-1,1)]:
        x=leading[i][0]+9*sign
        d.line(x,leading[i][1]-9,x,trailing[i][1]+9,HOT,.33)
    d.line(left,axis,left+432,axis,TEAL,.18,True)
    d.c.restoreState()
    for dx in (-14,14):
        for dy in (-23,63):
            d.bore(left+216+dx,axis+dy,4,HOT,4)
    x=left+(297 if outer else 75)
    d.text(x,axis-9,'BORDO DE ATAQUE',8.4,TEAL,True,mono=True)
    d.text(x,axis+46,'BORDO DE FUGA',8.4,TEAL,True,mono=True)
    d.text(x,axis+26,'9 mm',12,HOT,True)
    d.text(x,axis+31,'de sobra',8.6,COLD)
    d.text(ROOT,195,'SOBREPONHA AS 4 MIRAS DE W5.  /  1:1  /  IMPRIMIR A 100%',8.2,TEAL,True,mono=True)
    d.text(ROOT,200.5,'Marrom indica o recorte inicial. Verde marca o perfil desenvolvido. Faça a prova a seco e ajuste a torção.',8.3,COLD)
    d.scale(185.5,200)
    d.c.showPage()

def propeller_gauge(d):
    """Project H1 from the assembly mesh in the front view, with a separate shaft stack."""
    from shapely import polygons, union_all
    from meshes import read
    parts,meshes=read('rs')
    mesh=meshes['H1_01']
    # The disc centre is the shaft, the nut D02 is concentric with it.
    centre=parts['D02_01']['centre']
    front=mesh.vertices[:,[0,2]]-[centre[0],centre[2]]
    radius=math.hypot(*max(front,key=lambda p:math.hypot(*p)))
    disc=math.ceil(radius)
    d.start('Hélice e montagem no eixo','H1   /   D02   /   M1    +    M1R')
    x,y=79,103
    d.text(ROOT,33,'01    Vista pelo lado da porca',10.5,INK,True)
    d.text(84,46,'+Z',8,TEAL,True,'mid',True)
    d.circle(x,y,2*disc,COLD,.18)
    d.line(x-65.6,y,x+65.6,y,LINE,.15,True)
    d.line(x,y-65.6,x,y+65.6,LINE,.15,True)
    xy=front*[1,-1]+[x,y]
    contour=union_all(polygons(xy[mesh.faces])).simplify(.035)
    assert contour.geom_type=='Polygon'
    d.path(list(contour.exterior.coords),TEAL,.34)
    d.circle(x,y,12.7,COLD)
    d.bore(x,y,5,TEAL,4)
    arc=[(x+57*math.cos(math.radians(a)),y-57*math.sin(math.radians(a))) for a in range(28,67)]
    d.path(arc,HOT,.52,False)
    for a in (66-90+26,66-90-26):
        d.line(*arc[-1],arc[-1][0]+4*math.cos(math.radians(a)),arc[-1][1]-4*math.sin(math.radians(a)),HOT,.52)
    d.text(114,70,'GIRO',8,HOT,True,'mid',True)
    d.text(134,94,'+X',8,TEAL,True,'mid',True)
    d.text(ROOT,174,'S1-H1   /   Ø127 nominal   /   3 pás a 120°   /   PA12',9.2,INK,True)
    d.text(ROOT,180,'O círculo cobre o raio de '+real(radius)+' do CAD, arredondado para '+str(disc)+' mm.',9,COLD)
    d.line(151,30,151,182,LINE)
    left=159
    d.text(left,33,'02    Perfil axial do conjunto',10.5,INK,True)
    d.text(left,39,'Face de P1 à direita. A porca fica no lado de tração.',9,COLD)
    for top,name,h in [(64,'RS2205S',HEIGHT_RS),(108,'MT2204',HEIGHT_MT)]:
        x=202
        shaft=x-h
        d.rect(shaft-12,top-2.5,12,5,COLD,MILD)
        d.rect(shaft-12,top-4.5,12-HUB_HEIGHT,9,TEAL)
        d.rect(shaft-HUB_HEIGHT,top-6.35,HUB_HEIGHT,12.7,HOT)
        d.rect(shaft,top-6,2.5,12,INK)
        d.rect(shaft+2.5,top-13.95,h-2.5,27.9,INK)
        d.rect(x,top-12.5,PLATE,25,TEAL,MILD)
        d.line(164,top,209,top,COLD,.15,True)
        d.line(shaft-12,top-9.8,shaft,top-9.8,HOT)
        for pos in [shaft-12,shaft]:
            d.line(pos,top-11,pos,top-8.6,HOT)
        d.text(shaft-6,top-11.7,'12',8.6,HOT,True,'mid',True)
        d.text(215,top-8.5,name,10.2,INK,True)
        d.text(215,top-2.5,'Face a ombro   '+real(h)+' mm',9,TEAL)
        d.text(215,top+3.4,'Rosca além do cubo   '+real(12-HUB_HEIGHT)+' mm',9,COLD)
        d.text(215,top+9.4,'Espessura de P1   '+str(PLATE)+' mm',9,COLD)
    d.line(left,130,285,130,LINE)
    d.text(left,138,'03    Prova a seco',10.5,INK,True)
    for i,s in enumerate([
        'Meça o eixo M5 e o cubo real. A altura adotada é de '+real(HUB_HEIGHT)+' mm.',
        'Confira o tipo de rosca, o apoio e a retenção completa da porca.',
        'Com as baterias removidas, gire à mão e meça as folgas.',
        'Confira em especial a aba do sensor de rotação e os cabos.'
    ]):d.text(left,145+i*5.4,s,9,COLD)
    d.rect(left,169,126.4,13,MILD,MILD)
    d.text(left+3,174.3,'PROJETO PRÓPRIO    /    PA12 EM SLS OU MJF',8.5,TEAL,True,mono=True)
    d.text(left+3,179.2,'Encomende pelo sólido 3D. Nunca em PETG. Sem ensaio de rotação até agora.',8.6,INK)
    d.end()


if __name__=='__main__':
    folder=OUT/'output'/'pdf'
    folder.mkdir(exist_ok=True,parents=True)
    paper=Drawing(folder/'gabaritos-s1.pdf')
    configs={name:json.loads((RECORDS/f'dimensions{suffix}.json').read_text())['values']
             for name,suffix in [('RS2205S',''),('MT2204','-mt')]}
    arms(paper,configs)
    main_spar(paper)
    for start in (0,3,6):
        ribs(paper,start)
    actuator(paper)
    covering(paper,False)
    covering(paper,True)
    propeller_gauge(paper)
    paper.c.save()
