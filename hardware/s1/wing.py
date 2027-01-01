"""S1 wing stack. Positive rotation about the spar raises the leading edge."""

import math
from shapely.geometry import Point, Polygon, box as window
from shapely.geometry.polygon import orient
from kit import coned, AL, STEEL, CARBON, WOOD, TUBE, TUBE_BORE, X, Z, FOAM, TEAL, STEEL_BLUE, COPPER, BLACK, bar, rot, slab, xrod, yrod, cut, join, box
import cadquery as cq

ROOT, TIP, COUNT = 82, 514, 9
CHORD, DELTA, PITCH, TWIST, PIVOT = 130, 36, 11.3, 3.0, 0.29
GAUGE = 1.0
FILM = 25
STATIONS = [ROOT + j * (TIP - ROOT) / (COUNT - 1) for j in range(COUNT)]
STRINGERS = [0.065, 0.81]


def section(x):
    t = (x - ROOT) / (TIP - ROOT)
    return CHORD + DELTA * (t - .5), PITCH + TWIST * (.70 - t)


def thickness(u, chord):
    """NACA 0015 with a finite 1.4 mm trailing edge for a 0.4 mm nozzle."""
    return max(0.7 if u > .5 else 0, 0.75 * chord * (
        .2969 * math.sqrt(u) - .126 * u - .3516 * u**2 + .2843 * u**3 - .1015 * u**4))


def station(x, u, half=0):
    chord, angle = section(x)
    a = math.radians(angle)
    y = (PIVOT - u) * chord
    return x, y * math.cos(a) - half * math.sin(a), y * math.sin(a) + half * math.cos(a)


def centerline(u, x):
    """Stringers run straight between the two end ribs."""
    t = (x-ROOT)/(TIP-ROOT)
    return tuple(a + (b-a)*t for a,b in zip(station(ROOT,u), station(TIP,u)))


def rib(x):
    chord, angle = section(x)
    us = [.5 * (1 - math.cos(math.pi * i / 52)) for i in range(53)]
    hull = Polygon([(u*chord,thickness(u,chord)) for u in us] +
                   [(u*chord,-thickness(u,chord)) for u in us[:0:-1]])
    lite = hull.buffer(-1.25)
    for a,b in [(.085,.215),(.365,.53),(.545,.685),(.70,.785)]:
        hole = lite.intersection(window(chord*a,-20,chord*b,20)).buffer(-1.4).buffer(1.4,quad_segs=4)
        hull = hull.difference(hole)
    hull = hull.difference(Point(chord*PIVOT,0).buffer(5.14,quad_segs=24))
    for u in STRINGERS:
        _,y,z = centerline(u,x)
        a = math.radians(angle)
        across = chord * PIVOT - y * math.cos(a) - z * math.sin(a)
        up = z*math.cos(a)-y*math.sin(a)
        hull = hull.difference(Point(across,up).buffer(1.25, quad_segs=12))
    assert hull.is_valid and len(hull.interiors)==7
    shape = slab(orient(hull.simplify(.018)),GAUGE).translate((-chord*PIVOT,0,-GAUGE/2))
    shape = rot(rot(shape, X, 90), Z, -90)
    return rot(shape,X,angle).translate((x,0,0))


def skin(upper):
    """Ruled film surface, shown as a gauge just clear of the rib faces."""
    wires = []
    for x in STATIONS:
        chord, _ = section(x)
        us = [.002+.499*(1-math.cos(math.pi*i/34)) for i in range(35)]
        def side(offset):
            return [cq.Vector(*station(x,u,upper*(thickness(u,chord)+offset))) for u in us]
        a,b = side(.17), side(.21)
        wires.append(cq.Wire.assembleEdges([cq.Edge.makeSpline(a),cq.Edge.makeLine(a[-1],b[-1]),
                                           cq.Edge.makeSpline(b[::-1]),cq.Edge.makeLine(b[0],a[0])]))
    return cq.Solid.makeLoft(wires, ruled=True)


def wing(kit):
    first = len(kit.parts)
    for j,x in enumerate(STATIONS):
        chord, angle = section(x)
        kit.add(f'W{j+1}', f'Nervura {j+1} · {chord:g} mm', 'wing', 'Asa', TEAL if j in [0,8] else FOAM,
                rib(x),print_as=(-angle,-90,90))
    spar = xrod(18,518,TUBE,bore=TUBE_BORE)
    for x in (21,71):
        spar = cut(spar,yrod(-7,7,2.1,x))
    spar = cut(spar, yrod(-7,7,1.26,516))
    kit.add('A01','Longarina de carbono Ø10 × 9 × 500','wing','Asa',BLACK,spar,density=CARBON)
    for x in (21,71):
        plug = cut(xrod(x-3,x+5,TUBE_BORE-.1),yrod(-7,7,2.1,x))
        kit.add('A12','Bucha de madeira Ø8,9 × 8 · furo do pino','wing','Asa',COPPER,plug,density=WOOD)
    # A captive tip washer keeps the rib stack on the tube if the bond slips.
    washer = xrod(514.88,515.38,13,bore=10.2)
    rivet = join(yrod(-7,7,1.2,516),yrod(-7,-6.6,2.4,516),yrod(6.6,7,2.4,516))
    kit.add('A10','Arruela de ponta · 10,2 × 13 × 0,5','wing','Asa',STEEL_BLUE,washer,density=AL)
    kit.add('A11','Pino rebatido Ø1,2 · 14 após fechar','wing','Asa',BLACK,rivet,density=STEEL)
    for i,u in enumerate(STRINGERS):
        kit.add(f'A0{i+2}','Vareta de madeira Ø2 × 435','wing','Asa',COPPER,
                bar(centerline(u,ROOT-1),centerline(u,TIP+1),2),density=WOOD)
    for side, name in [(1,'Dorso'),(-1,'Ventre')]:
        surface = skin(side)
        kit.add('A04' if side==1 else 'A05', name+f' · filme {FILM} g/m²','wing','Asa',FOAM, surface,
                FILM*surface.Volume()/0.04e6,'área × gramatura')
    seal = bar(centerline(1.005,ROOT),centerline(1.005,TIP),.85)
    kit.add('A06','Fita de bordo, adesivo e emendas','wing','Asa',COPPER,seal,1.8)
    # The two positive stops retain the spar in its bearing pair.
    stop = cut(xrod(18,24,13,bore=10),yrod(-8,8,2.1,21))
    kit.add('A07','Anel de encosto 10 × 13 × 6','wing','Asa',BLACK,stop,density=AL)
    kit.add('A09','Arruela axial 10,1 × 13 × 0,6','wing','Asa',BLACK,xrod(68,68.6,13,bore=10.1),density=AL)
    horn = cut(join(xrod(68.7,74,14.6),box(5.3,6,10,71.35,0,10),xrod(68.7,74,6,0,15)),
               xrod(67,75,10.25), yrod(-10,10,2.15,71), xrod(67,75,1.7,0,15))
    kit.add('W10','Braço de passo 15 mm','wing','Asa',COPPER,horn,print_as=(0,-90,0))
    for x,r in [(21,6.5),(71,7.5)]:
        kit.add('A08',f'Retentor Ø2 × {2*r:g} · eixo da asa','wing','Asa',BLACK,
                yrod(-r,r,2,x),.42,'pino e retenção')
    for part in kit.parts[first:]:
        part.body = coned(part.body)
