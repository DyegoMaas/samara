"""Audit populated adapter geometry and match every jumper to the electrical net list."""

from collections import Counter, defaultdict
import csv
from itertools import combinations
import json
from math import hypot, pi

from adapters import all_cards
from board import DATA, read, check

INDIVIDUAL={'R-B':{'U1'},'C-B':{'U5'},'C-A':{'D2','C25'}}
PURPOSE={'R-A':'Corrente e distribuição','R-B':'Sinais do rotor','R-C':'Motor da junta',
         'E1':'Ângulo da junta','E2':'Rotação da campana','C-A':'Servos e gravação','C-B':'Filtro e ADC'}


def write(name,rows):
    with (DATA/f'{name}.csv').open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def separation(a,b):
    dx=max(a[0]-b[2],b[0]-a[2])
    dy=max(a[1]-b[3],b[1]-a[3])
    return hypot(max(0,dx),max(0,dy)) if max(dx,dy)>=0 else max(dx,dy)


def physical(b):
    """Measure spaces between distinct bodies, lands and screw-head reservations."""
    cells=b.contact_areas
    gaps=[(separation(a,c),r,s)for r,s in combinations(cells,2) for a in cells[r] for c in cells[s]]
    for x,y,d in b.holes:
        assert d==2.2
        gaps+=[(separation((x,y,x,y),a)-2.2,r,'G10')for r in cells for a in cells[r]]
    gap,r,s=min(gaps)
    assert gap>=.19999,(b.name,gap,r,s)
    width,height=b.size
    area=width*height-sum(pi*d*d/4 for _,_,d in b.holes)
    core=area*(b.thickness-.07)*.00190
    return dict(board=b.name,purpose=PURPOSE[b.name],width_mm=width,height_mm=height,
                fr4_mm=b.thickness,components=len(b.parts)-len(b.wires),terminals=len(b.wires),
                pads=len(b.pads),vias=sum(p[2]=='via' for p in b.links),gap_mm=round(gap,3),closest=r+' / '+s,
                substrate_g=round(core,3),full_copper_g=round(core+area*.07*.00896,3))


def assign(cards):
    """Every schematic pad belongs to an adapter or to an explicitly separate device."""
    groups=defaultdict(set)
    for row in read('locations'):
        groups[row['point']].add(row['ref'])
    pads=defaultdict(lambda:defaultdict(list))
    for row in read('wires'):
        if row['net']!='-':
            pads[row['ref']][row['net']].append(row['ref']+'.'+row['pin'])
    lugs={}
    components=[]
    for b in cards:
        expected=groups[b.name]-INDIVIDUAL.get(b.name,set())
        onboard={r for r in b.parts if not r.startswith('WP')}
        assert expected==onboard,(b.name,expected^onboard)
        for r in sorted(onboard):
            components.append(dict(board=b.name,ref=r,**{k:v for k,v in b.parts[r].items()
                                                         if k in ('land','value','x','y','angle')}))
        for wire in b.wires:
            key=b.name,wire['destination'],wire['net']
            assert key not in lugs,key
            lugs[key]=b.name+'.'+wire['lug']
    return groups,pads,lugs,components


def schedule(cards):
    groups,pads,lugs,components=assign(cards)
    routes=[]
    def contacts(point,remote,net):
        key=(point,remote,net)
        if key in lugs:
            return lugs.pop(key)
        members=INDIVIDUAL.get(point,groups[point])
        contacts=sorted(k for member in members for k in pads[member].get(net,[]))
        if point=='ESC1' and net=='G_R':
            contacts=['ESC1.S-'] if remote=='R-B' else [c for c in contacts if c!='ESC1.S-']
        if point in ('U7','U8') and net in ('G_C','G_R'):
            if remote in ('BT2','R-A'):
                contacts=[c for c in contacts if c.endswith('.I-') or c=='C16.2']
            else:
                contacts=[c for c in contacts if not c.endswith('.I-') and c!='C16.2']
        assert contacts,(point,remote,net)
        return ' + '.join(contacts)
    for row in read('looms'):
        a,c,net=row['point_a'],row['point_b'],row['net']
        routes.append(dict(kind='chicote',net=net,source=contacts(a,c,net),target=contacts(c,a,net),
                           mm=row['mm'],awg=row['awg']))
    for (card,remote,net),lug in lugs.items():
        assert remote in INDIVIDUAL[card]
        [pad]=pads[remote][net]
        routes.append(dict(kind='local',net=net,source=lug,target=pad,mm=28 if remote!='D2' else 12,
                           awg=26 if net.startswith(('MCU','G_','5V')) else 28))
    routes.append(dict(kind='derivação',net='G_C',source='C-A.WP8',target='C25.2',mm=0,awg=''))
    return components,routes


def build():
    cards=all_cards()
    components,routes=schedule(cards)
    inventory=[physical(b) for b in cards]
    for b in cards:
        assert check(b),b.name
    wire_pads=[p for b in cards for p in b.wires]
    connected=Counter(word for row in routes for word in [row['source'],row['target']] if '.WP' in word)
    assert set(connected)=={r['board']+'.'+r['lug'] for r in wire_pads}
    assert {k:v for k,v in connected.items()if v>1}=={'C-A.WP8':2}
    maps={b.name:json.loads((b.dir/'map.json').read_text()) for b in cards}
    (DATA/'cards.json').write_text(json.dumps(maps,ensure_ascii=False,separators=(',',':'))+'\n')
    write('cards',inventory)
    write('mounts',components)
    write('contacts',wire_pads)
    write('solder',routes)
    print(len(components),'devices,',len(wire_pads),'wire pads,',Counter(row['kind'] for row in routes))


if __name__=='__main__':
    build()
