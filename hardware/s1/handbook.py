"""Build the offline assembly book from the same parts, pin list and tests used by S1."""

from itertools import groupby
from collections import defaultdict
import csv
from math import hypot
from base64 import b64encode
from html import escape
import json
import re
from viewer import HERE, HOME, theme
import bom

DATA=HERE/'records'
VARIANTS=('rs','mt')
MOTORS=('RS2205S','MT2204')


def read(name):
    with (DATA/f'{name}.csv').open() as f:
        return list(csv.DictReader(f))


def doc(name):
    return json.loads((DATA/f'{name}.json').read_text())


def fmt(n,digits=2):
    return f'{float(n):,.{digits}f}'.translate(str.maketrans(',.','.,')).replace('-','−')


def download(name,label=None):
    blob=b64encode((DATA/f'{name}.csv').read_bytes()).decode()
    return f'<a download="{name}.csv" href="data:text/csv;base64,{blob}">{label or "Baixar CSV"} ↓</a>'


def anchor(url,label):
    return f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(label)} ↗</a>'


def table(head,rows,kind=''):
    headers=''.join(f'<th scope="col">{h}</th>' for h in head)
    body=[]
    for values in rows:
        assert len(values)==len(head)
        cells=''.join(f'<td data-column="{escape(h)}">{v}</td>' for h,v in zip(head,values))
        body.append('<tr>'+cells+'</tr>')
    return (f'<div class="scroll {kind}" tabindex="0"><table><thead><tr>{headers}</tr></thead>'
            '<tbody>'+''.join(body)+'</tbody></table></div>')


def pair(head,rows):
    return table([head,*MOTORS],rows,'paired')


def purchasing():
    bom.build()
    rows = []
    for row in read('bom'):
        links = row['source'].split()
        name = row['candidate']
        if len(links) == 2:
            choice = name.split(' ou ') if row['refs']=='M1' else ['RoboCore', 'DigiKey']
            candidate = ' / '.join(anchor(url, label) for url, label in zip(links,choice,strict=True))
        else:
            candidate = anchor(links[0],name) if links else 'A cotar'
        rows.append([escape(row['boards']),escape(row['refs']),row['quantity'],
                     escape(row['specification']+' · '+row['package']),candidate])
    return dict(PURCHASE=table(['Grupo','Referências','Qtd.','Especificação e padrão','Opção para cotar'],
                               rows,'hardware bom'), PURCHASE_CSV=download('bom','Lista elétrica'))


def costs():
    catalog=doc('supply')
    subtotal=[sum(x['qty']*x['price'] for x in catalog if x['price'] and x.get('variant',v)==v) for v in VARIANTS]
    vendors=[[r['ref'],str(r['qty'])+' × '+escape(r['item']),
              'R$ '+fmt(r['price']) if r['price'] else 'A cotar',(anchor(r['link'],r['shop']) if r['link'] else escape(r['shop']))+(' / '+anchor(r['alternative'],'DigiKey') if 'alternative' in r else ''),escape(r['note'])] for r in catalog]
    hardware=[[r['family'],r['ref'],r['quantity'],escape(r['item']),escape(r['fit'])]for r in read('materials')]
    return dict(RS_COST=fmt(subtotal[0]),MT_COST=fmt(subtotal[1]),
                SHOP=table(['Ref.','Quantidade e item','Unitário','Fornecedor','Observação'],vendors,'shop'),
                SUPPLIES=table(['Grupo','Referência','Qtd.','Material','Ajuste'],hardware,'hardware'),
                MATERIALS_CSV=download('materials'))


def wiring():
    wires=read('wires')
    parts=read('electrical')
    places={r['ref']:r['point'] for r in read('locations')}
    looms=read('looms')
    search=[]
    nets=defaultdict(list)
    for row in wires:
        if row['net']!='-':
            nets[row['net']].append(f'{row["ref"]}.{row["pin"]}')
    for part in parts:
        pins=[]
        for p in wires:
            if p['ref']!=part['ref']:
                continue
            net=p['net']
            own=p['ref']+'.'+p['pin']
            peers=[other for other in nets.get(net,()) if other!=own]
            label=net if net!='-' else 'NC'
            pin=f'<b>{p["pin"]}</b> {p["pad"]} → {label}'
            if 0<len(peers)<=6:
                pin+=f'<small>{" · ".join(peers)}</small>'
            pins.append(f'<span data-pin="{escape(own)}" data-pad="{escape(p["pad"])}" data-net="{escape(label)}">{pin}</span>')
        search.append([places[part['ref']],part['ref'],escape(part['value']),'<div class="pins">'+''.join(pins)+'</div>'])
    leads=defaultdict(list)
    for row in looms:
        leads[(row['point_a'],row['point_b'],row['awg'],row['mm'])].append(row['net'])
    cuts=[[a,b,', '.join(seq),g,len(seq),length] for (a,b,g,length),seq in leads.items()]
    nodes={r['point']:r['location']for r in read('locations')}
    return dict(PINS=table(['Local','Ref.','Dispositivo','Pino, sinal e rede'],search,'connections'),
                NETS=table(['Rede','Terminais ligados'],[[k,' · '.join(v)]for k,v in sorted(nets.items())]),
                CUTS=table(['De','Para','Redes','AWG','Vias','mm/via'],cuts,'leads'),
                NODES=table(['Local','Montagem'],list(nodes.items())),
                TOTAL_COPPER=fmt(sum(float(r['copper_g'])for r in looms)),
                CONNECTIONS=len(looms), DEVICES=len(parts), PADS=len(wires), WIRECOUNT=len(nets),
                WIRE_DOWNLOAD=''.join(download(a,b)for a,b in [('wires','Pinos'),('electrical','Componentes'),
                                             ('looms','Chicotes'),('locations','Localização')]))


def pcb():
    cards=read('cards')
    labels={p['board']:p['purpose']for p in cards}
    points=read('solder')
    specs=[[p['board'],p['purpose'], ' × '.join(fmt(p[k],2).rstrip('0').rstrip(',')
           for k in ['width_mm','height_mm','fr4_mm']),p['components'],p['terminals'],
           fmt(p['gap_mm'],3)] for p in cards]
    solder=[[r['net'],r['source'],r['target'],r['mm'] if r['awg'] else '—',r['awg'] or '—'] for r in points]
    data=dict(cards=doc('cards'),labels=labels,links=points)
    return dict(BOARD_DATA=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'),
                BOARD_TABLE=table(['Placa','Função','Medidas (mm)','Peças','Ilhas WP','Folga (mm)'],specs),
                SOLDER=table(['Rede','Ponto A','Ponto B','mm','AWG'],solder,'leads'),
                PCB_ACTIONS=''.join(download(k,v)for k,v in [('solder','Ponto a ponto'),('contacts','Ilhas'),
                            ('mounts','Componentes'),('cards','Dimensões')]))


def layouts(labels,rows):
    drawing=doc('layouts')
    pieces={row['code'] for row in read('slices')}
    def render(name,x,y,w,h):
        d=drawing['outlines'][name]
        tx,ty=round(x+w/2,2),round(220-y-h/2,2)
        if name.startswith('W') and name!='W10':
            tx=20
        if name in ('L3','J3'):
            ty+=13 if name=='L3' else -13
        body=(f'<path transform="translate({x} {220-y}) scale(1 -1)" d="{d}"/>'
              f'<text x="{tx}" y="{ty}">{name}</text>')
        return f'<a href="projeto.html?peca={name}" aria-label="Inspecionar {name}">{body}</a>' if name in pieces else body
    def figure(label,r):
        key=r['plate']
        content=''.join(render(*part) for part in drawing['plates'][key])
        return (f'<figure><figcaption><b>{key[:2]} · {label}</b><span>{fmt(r["grams"])} g</span></figcaption>'
                f'<svg viewBox="0 0 220 220" aria-label="Mesa {key[:2]}">'
                f'<rect width="220" height="220" fill="url(#grid)"/>{content}</svg></figure>')
    return ''.join(figure(*entry) for entry in zip(labels,rows,strict=True))


def printing():
    labels=['Cupons Q1 e Q2','Núcleo, suportes e bandejas','Aranha do trem e mesa',
            'Nervuras W1 a W9','Transmissão, câmera e sapatas','Berços Q3 a Q5']
    rows=read('plates')
    assembly=rows[1:-1]
    table_data=[[r['plate'][:2]+' · '+label,r['count'],fmt(r['grams']),r['duration'],
                 'Sim' if r['supports']=='True' else 'Não']for label,r in zip(labels,rows,strict=True)]
    pieces=read('slices')
    grams=sum(int(r['quantity'])*float(r['grams']) for r in pieces)
    seconds=0
    for r in assembly:
        h,m,s=map(int,re.findall(r'\d+',r['duration']))
        seconds+=h*3600+m*60+s
    return dict(LAYOUTS=layouts(labels,rows),PLATES=table(['Mesa','Peças','PETG (g)','Duração','Suportes'],table_data,'plates'),
                WEIGHT=fmt(grams), TOTAL_PRINT=fmt(sum(float(r['grams'])for r in rows)),
                PRINT=fmt(sum(float(r['grams'])for r in assembly)), STLS=len(pieces),
                TIME=f'{seconds//3600} h {(seconds//60)%60:02d} min',
                PIECES=sum(int(r['count'])for r in assembly), PLATE_CSV=download('plates','Mesas')+download('slices','Por peça'))


def balance():
    data=[doc('dimensions'+suffix)['values']for suffix in ('','-mt')]
    rows=[[label,*[fmt(d[k]*factor,2)+unit for d in data]]for label,k,factor,unit in [
        ('Rotor e asa','rotor',1000,' g'),('Módulo com câmera','lower',1000,' g'),
        ('Trem completo','gear',1000,' g'),('Conjunto','mass',1000,' g'),
        ('Motor no braço, X','motorX',1000,' mm'),('Centro da bateria 3S, Y','packStation',1000,' mm')]]
    gaps=[{r['test']:r for r in read(f'clearance-{x}')}for x in VARIANTS]
    pairs=[['Trem e mesa (L1 e G1)','legs-lower'],['Hélice e sensor','H1'],['Campana e sensor','bell'],
           ['Alavanca e núcleo','horn'],['Pino da raiz e núcleo','spar'],['Pinhão e cabeças de J06','motor-screws'],
           ['Flancos de J1 e J2','gears'],['Berço e mesa','camera-yaw'],['Câmera e garfo','pitch'],
           ['Gimbal e piso, sem carga','ground-flat']]
    limits=[[label,*[fmt(g[test]['gap_mm'],3)+' mm'for g in gaps]]for label,test in pairs]
    return dict(GAPS=pair('Folga geométrica mínima',limits),BALANCE=pair('Conjunto e posição',rows), RS=fmt(1000*data[0]['mass'],1), MT=fmt(1000*data[1]['mass'],1),
                BOM=download('mass','Massas RS')+download('mass-mt','Massas MT'))


def validation():
    study=doc('qualification')
    holdout=study['sets']['holdout']
    rows=[]
    for key,label in [('passed','Dentro das metas'),('completed','Missões concluídas'),
                      ('moveCross','Desvio lateral · P95'),('moveDz','Erro de altura · P95'),
                      ('moveMax','Erro de mira · P95'),('worstLean','Inclinação · P95'),('maxImpact','Toque · P95'),('dist','Freada · P95')]:
        def format_arm(arm):
            if key in arm:
                return fmt(arm[key],0)
            x=arm['p95'][key]
            if key in ('moveMax','worstLean'):
                return fmt(x)+'°'
            if key in ('moveCross','moveDz'):
                return fmt(x*100,1)+' cm'
            return fmt(x,3)+' m/s' if key=='maxImpact' else fmt(x)+' m'
        def before_after(variant):
            arms=holdout['models'][variant]
            return format_arm(arms['baseline'])+' → '+format_arm(arms['selected'])
        rows.append([label,*map(before_after,VARIANTS)])
    return pair('Antes → agora',rows)


def limits():
    trials = read('bench')
    rows = []
    for key,label,unit in [
        ('wing_g','Asa completa','g'), ('pack_g','Bateria superior','g'),
        ('yaw_rpm','N20 em vazio','rpm'),('hinge_mNm','Torque do passo','mN·m'),
        ('unseen_ms','Atraso com piloto em 4 ms','ms'),('known_ms','Atraso compensado','ms'),
        ('terminal_V','Tensão sob carga','V')
    ]:
        line = [f'<a href="index.html?serie={key}#ensaios">{escape(label)} ↗</a>']
        for variant in VARIANTS:
            points = [r for r in trials if r['model']==variant and r['series']==key]
            points.sort(key=lambda r:float(r['value']))
            # A lone pass beyond the first failure is no margin, so quote the longest unbroken run.
            runs = [list(g) for ok,g in groupby(points,lambda r:r['status']=='pass') if ok]
            passed = [float(r['value']) for r in max(runs,key=len)]
            digits = 1 if key in ('terminal_V','wing_g') else 0
            line.append(fmt(min(passed),digits)+' a '+fmt(max(passed),digits)+' '+unit)
        rows.append(line)
    return dict(LIMITS=pair('Pontos dentro das metas',rows),
                BENCH_COUNT=len(trials), EXCLUDED=sum(r['status']=='excluded' for r in trials),
                BENCH_CSV=download('bench','Dados dos limites')+download('time_steps','Passos de integração'))


def figures():
    bench=doc('campaign')
    models=[bench['models'][k] for k in VARIANTS]
    cases=[c['missions']['standard'] for c in models]
    loads=read('loads')
    forces=[r for r in loads if r['mission']=='standard']
    steady=[r for r in loads if r['mission']=='hover60']
    def metrics(source,names):
        return [[label,*[fmt(float(r[key])*scale,digits)+unit for r in source]] for label,key,scale,digits,unit in names]
    summary=metrics(cases,[
        ('Saída do chão','liftOff',1,2,' s'),('Asa em voo estacionário','holdSpin',1,0,' rpm'),
        ('Hélice em voo estacionário','holdProp',1,0,' rpm'),('Erro máximo de altura','moveDz',100,1,' cm'),
        ('Erro máximo de mira','moveMax',1,2,'°'),('Erro RMS de mira','moveCam',1,2,'°'),
        ('Aceleração horizontal','acc',1,2,' m/s²'),('Frenagem','brake',1,2,' m/s²'),
        ('Espaço para parar','dist',1,2,' m'),('Tempo para parar','stop',1,2,' s'),
        ('Folga mínima para o solo','floorMin',1000,1,' mm'),('Compressão máxima','maxCompression',1000,1,' mm')])
    summary+=metrics(steady,[('Pairado · 3S','hover_3s_W',1,1,' W'),('Pairado · 2S','hover_2s_W',1,1,' W'),
                             ('Tempo até a reserva¹','projected_minutes',1,2,' min')])
    summary.append(['Dentro das metas na série variável',*[f'{fmt(c["passed"],0)} / {fmt(c["varied"],0)}' for c in models]])
    stress=metrics(forces,[
        ('Ponta da asa','tip_mps',1,2,' m/s'),('Rotação da asa','wing_rpm',1,0,' rpm'),
        ('Rotação da hélice','prop_rpm',1,0,' rpm'),('Tração da hélice','thrust_N',1,2,' N'),
        ('Carga radial na raiz da asa','wing_pull_N',1,1,' N'),('Cisalhamento em um pino A08','A08_shear_MPa',1,1,' MPa'),
        ('Esmagamento da longarina em A08','A08_bearing_MPa',1,1,' MPa'),
        ('Nervuras retidas por A11²','ribs_N',1,1,' N'),('Cisalhamento em A11²','A11_shear_MPa',1,1,' MPa'),
        ('Flexão da longarina³','spar_bending_MPa',1,1,' MPa'),('Carga radial em P1','mount_radial_N',1,1,' N'),
        ('Esmagamento do braço em D03','D03_bearing_MPa',1,1,' MPa'),('Esmagamento do braço em um C02','C02_bearing_MPa',1,1,' MPa'),
        ('Esmagamento da lança em T09','T09_bearing_MPa',1,1,' MPa'),('Tensão combinada no braço D01','arm_MPa',1,1,' MPa'),
        ('Binário giroscópico','gyro_Nm',1,3,' N·m'),('Retenção da bateria 3S','pack_N',1,1,' N'),
        ('Retenção da bandeja da eletrônica','tray_N',1,1,' N'),
        ('Pico em um pé','peak_foot_N',1,2,' N'),('Flexão da aranha L1','L1_MPa',1,1,' MPa'),
        ('Flexão da haste L2','L2_MPa',1,1,' MPa'),
        ('Corrente no barramento 3S','upper_peak_A',1,2,' A'),('Dissipação em R1','upper_peak_shunt_W',1,2,' W')])
    power=[]
    labels={'rs':'RS','mt':'MT','fresh':'carregada','reference':'nominal','aged':'maior resistência',
            'low':'baixa tensão','rotor':'5 V rotor','module':'5 V módulo','nominal':'45 mΩ','resistive':'100 mΩ'}
    for r in read('power'):
        name=' · '.join(labels[x]for x in r['test'].split('_'))
        power.append([name,*[fmt(r[k])for k in ('source_V','pulse_A','R_loop_mohm','min_V','max_after_V')]])
    return dict(COUNT=fmt(bench['count']+len(read('bench')),0), RUNS=pair('Missão simulada',summary), VALIDATION=validation(),
                LOADS=pair('Picos na missão',stress),
                POWER=table(['Ensaio','Fonte (V)','Pulso (A)','Laço (mΩ)','Mín. (V)','Após (V)'],power,'leads'),
                LOAD_DOWNLOAD=download('loads','Esforços')+download('power','Alimentação'))


def worksheet():
    """Write one row per instance. Only the last three columns are for bench data."""
    dimensions=[doc(f'dimensions{s}')['values']for s in ('','-mt')]
    rows=[]
    def entry(group,code,description,unit,*values):
        rows.append([group,code,description,unit,*[str(v).replace('.',',') for v in values],'','',''])

    counts=defaultdict(int)
    assemblies = [read('mass'), read('mass-mt')]
    for code, name, match in [
        ('M1 + M1R', 'Motor completo sem porca nem hélice', lambda r: r['code'] in ('M1','M1R')),
        ('H1', 'Hélice S1-H1 sem porca', lambda r: r['code']=='H1'),
        ('Asa', 'Asa completa com eixo, ferragens, filme e cola', lambda r: r['frame']=='wing'),
        ('BT1', 'Bateria superior com conector', lambda r: r['code']=='BT1'),
        ('ESC', 'Controlador com cabos', lambda r: r['code']=='ESC'),
        ('S1', 'Servo de passo', lambda r: r['code']=='S1'),
    ]:
        weights=[sum(float(r['grams']) for r in parts if match(r)) for parts in assemblies]
        entry('Balança',code,name,'g',*[round(w,2) for w in weights])
    for a,b in zip(*assemblies,strict=True):
        code=a['code']
        assert code==b['code']
        counts[code]+=1
        label=a['part'] if a['part']==b['part'] else 'Estator do motor escolhido'
        entry(a['group'],f'{code}_{counts[code]:02}',label,'g',a['grams'],b['grams'])
    for name,key in [('Rotor montado','rotor'),('Módulo montado','lower'),('Trem de pouso','gear'),('Total com baterias','mass')]:
        entry('Conferência',key,name,'g',*[round(v[key]*1000,3)for v in dimensions])
    for name,key in [('Motor X','motorX'),('Estação da bateria 3S','packStation')]:
        entry('Equilíbrio',key,name,'mm',*[round(v[key]*1000,3)for v in dimensions])
    arms=[1000*hypot(v['motorX'],v['motorZ'])-9 for v in dimensions]
    entry('Furação','D01','D03 a partir da ponta do núcleo','mm',*[round(x,2) for x in arms])
    entry('Furação','D01','Corte da sobra a partir da ponta do núcleo','mm',*[round(x+13,2) for x in arms])
    entry('Furação','T01','T09 a partir da ponta do núcleo, na horizontal','mm',
          *[round(1000*v['packStation']-33,2) for v in dimensions])
    for a,b in zip(read('clearance-rs'),read('clearance-mt'),strict=True):
        assert a['test']==b['test']
        entry('Folga geométrica mínima',a['test'],a['a']+' / '+a['b'],'mm',a['gap_mm'],b['gap_mm'])
    for code,name,unit,ref in [
        ('Q1','Largura do rasgo M3','mm','3,45'),('M1','Furação menor','mm',16),('M1','Furação maior','mm',19),
        ('M1','Comprimento útil da rosca do eixo','mm',''),('M1','Profundidade útil das roscas da base','mm',''),
        ('H1','Diâmetro do disco nominal','mm',127),('H1','Espessura do cubo','mm','6,86'),
        ('M1','Rosca exposta após o cubo','mm','5,14'),
        ('J01','Diâmetro do eixo','mm',8),('A01','Diâmetro externo','mm',10),('D01','Diâmetro externo','mm',10),
        ('H1','Diâmetro do furo do cubo','mm','5,05'),('L2','Deslocamento vertical de um pé com 1 N','mm','1,43'),
        ('U8','Saída sob carga artificial','V',5),('U7','Saída sob carga artificial','V',5),
        ('U1','Barramento lógico superior','V','3,3'),('U5','Barramento lógico inferior','V','3,3'),
        ('U1','Latência de comando aplicada ao motor e ao passo','ms',4),
        ('U1','Variação de latência entre comandos','ms',''),
        ('S1','Tempo de resposta do passo sob carga','ms',14),
        ('S1','Torque equivalente no eixo da asa','mN·m',145),
        ('M2','Corrente no motor de guinada','mA',''),('M2','Velocidade livre a 5 V','rpm',830),
        ('M2','Torque no eixo da junta','mN·m',''),('E1','Erro angular','°',''),('E2','Erro de rotação','rpm',''),
        ('U3','Desvio da corrente de referência','mA',''),('U13','Altura mínima com referência válida','mm',80),
        ('U8','Pico térmico em carga artificial','°C',''),('U7','Pico térmico em carga artificial','°C','')]:
        entry('Bancada',code,name,unit,ref,ref)
    with (HERE/'bancada-s1.csv').open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out,delimiter=';',lineterminator='\n')
        writer.writerow(['Grupo','Identificação','Descrição','Unidade','Modelo RS','Modelo MT',
                         'Medido','Variante e data','Instrumento, incerteza e observações'])
        writer.writerows(rows)


def build():
    worksheet()
    data=theme()|printing()|purchasing()|costs()|wiring()|limits()|figures()|balance()|pcb()
    data['STYLE']+='\n'+(HERE/'manual.css').read_text()
    encoded=b64encode((HERE/'bancada-s1.csv').read_bytes()).decode('ascii')
    data['SCRIPT']=f'const offlineSheet="{encoded}"\n'+(HERE/'manual.js').read_text()+'\n'+(HERE/'cards.js').read_text()
    data['STYLE']+='\n'+(HERE/'cards.css').read_text()
    template=(HERE/'manual.html').read_text()
    html=re.sub(r'{{(\w+)}}',lambda m:str(data[m.group(1)]),template)
    assert '{{' not in html
    (HOME/'manual.html').write_text(html)
    print('manual.html',len(html),'chars')


if __name__=='__main__':
    build()
