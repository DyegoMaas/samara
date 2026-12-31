"""Printable bench parts. All distances are in mm. The axis of the hub is vertical."""

from dataclasses import dataclass
from math import hypot
from hub import LOWER_DROP
import cadquery as cq
from kit import STEEL_BLUE, MINT, SLATE, COPPER, TEAL, ORIGIN, slab, zrod, on_bed, join
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient

HUB_TOP = 20.6
HUB_DEPTH = 8.4
RING_IN = 10.8
RING_OUT = 14.0
SEAT = 30.0
SHOULDER = 14.15
START = 14.4
KEY_X = 18.8
KEY_Z = 25.4
TOE = 110
BASE = 115.0
TONGUE = 6.4
SLOT_TOP = 22.2
ANGLE = 45
GAP = 0.40
THICKNESS = 2.8
HUB_WIDTH = 7.2
KEY_HOLE = (3.20, 2.80)


@dataclass(frozen=True)
class Leg:
    thickness: float = THICKNESS
    knee: float = 6.4
    tip: float = 3.5
    web: float = 1.38
    windows: bool = True
    pad: float = 11.0
    first: int = 0
    last: int = 7
    shoulder: float = 0



def fillet(p, r=0.40, q=5):
    return p.buffer(-r, quad_segs=q).buffer(r, quad_segs=q)


def fair(p, r=0.8, q=5):
    return p.buffer(r, quad_segs=q).buffer(-r, quad_segs=q)


def path(t):
    # Bezier knee with tangency to the straight lower segment.
    x0, y0 = SEAT, KEY_Z
    x1, y1 = 51.2, KEY_Z
    x3, y3 = 67, 44
    x4, y4 = TOE, BASE - 1.6
    x2, y2 = x3 - (x4 - x3) * 0.28, y3 - (y4 - y3) * 0.28
    if t > 1:
        return x3 + (x4 - x3) * (t - 1), y3 + (y4 - y3) * (t - 1), x4 - x3, y4 - y3

    def at(a, b, c, d):
        u = 1 - t
        return (
            a * u**3 + 3 * b * u * u * t + 3 * c * u * t * t + d * t**3,
            3 * ((b - a) * u * u + 2 * (c - b) * t * u + (d - c) * t * t),
        )

    x, dx = at(x0, x1, x2, x3)
    y, dy = at(y0, y1, y2, y3)
    return x, y, dx, dy


def frame(cfg, t):
    x, y, dx, dy = path(t)
    scale = hypot(dx, dy)
    smooth = lambda s: s * s * (3 - 2 * s)
    height = TONGUE + (cfg.knee - TONGUE) * smooth(t) if t <= 1 else cfg.knee + (cfg.tip - cfg.knee) * (t - 1)
    if t < 1 and cfg.shoulder:
        extra = cfg.shoulder * 16 * (t * (1 - t)) ** 2
        height += extra
        y += extra * 0.5
    return x, y, -dy / scale, dx / scale, height


def ribbon(cfg, start, end, inset=0):
    n = max(1, round((end - start) * 34)) if start < 1 else 1
    upper, lower = [], []
    times = [start + (end - start) * i / n for i in range(n + 1)]
    if start < 1 < end:
        times = sorted(set([min(1, u) for u in times] + [end]))
    for t in times:
        x, y, nx, ny, h = frame(cfg, t)
        d = h / 2 - inset
        upper.append((x - nx * d, y - ny * d))
        lower.append((x + nx * d, y + ny * d))
    return Polygon(upper + lower[::-1])


def key_hole():
    w, h = KEY_HOLE
    return fillet(box(KEY_X - w / 2, KEY_Z - h / 2, KEY_X + w / 2, KEY_Z + h / 2), 0.36)


def leg_outline(cfg=Leg()):
    slot = box(START, SLOT_TOP, SEAT, SLOT_TOP + TONGUE)
    sole = fillet(box(TOE - cfg.pad / 2, BASE - 3.2, TOE + cfg.pad / 2, BASE), 1.06, 7)
    raw = unary_union([slot, ribbon(cfg, 0, 2), sole])
    raw = fillet(fair(raw, 1.05, 6), 0.42, 5)
    holes = [key_hole()]
    if cfg.windows:
        intervals = [
            (0.063, 0.32),
            (0.373, 0.69),
            (0.755, 0.986),
            (1.03, 1.21),
            (1.245, 1.425),
            (1.46, 1.63),
            (1.665, 1.815),
        ]
        for a, b in intervals[cfg.first : cfg.last]:
            width = frame(cfg, b)[-1] - cfg.web * 2
            if width < 1.1:
                continue
            opening = fillet(ribbon(cfg, a, b, cfg.web), min(1.25, width * 0.46), 6)
            if not opening.is_empty:
                holes.append(opening)
    arm = raw.difference(unary_union(holes)).simplify(0.018, preserve_topology=True)
    if arm.bounds[1] < SLOT_TOP - 1e-7:
        arm = arm.intersection(box(0, SLOT_TOP, TOE + cfg.pad, BASE + 1))
    if arm.minimum_clearance < 0.00001:
        arm = arm.simplify(0.00001, preserve_topology=True)
    assert arm.minimum_clearance > 0.00001
    assert arm.is_valid and arm.geom_type == "Polygon"
    assert len(arm.interiors) == len(holes)
    return orient(arm, sign=1)


def key_outline():
    tip = Polygon(
        [
            (KEY_X - 1.4, -3.85),
            (KEY_X + 1.4, -3.85),
            (KEY_X + 1.4, 6.0),
            (KEY_X + 0.95, 6.7),
            (KEY_X - 0.95, 6.7),
            (KEY_X - 1.4, 6.0),
        ]
    )
    head = box(KEY_X - 2.6, -5.95, KEY_X + 2.6, -3.75)
    return orient(fillet(fair(tip.union(head), 0.24), 0.26).simplify(0.015), sign=1)


BEVEL = 0.20


def shaft_section(height, bottom, bevel=BEVEL):
    """Cross section at the sliding portion of a horizontal key, in millimetres."""
    a, b = KEY_X - 1.4, KEY_X + 1.4
    lo, hi = bottom, bottom + height
    if not bevel:
        return box(a, lo, b, hi)
    return Polygon(
        [
            (a + bevel, lo),
            (b - bevel, lo),
            (b, lo + bevel),
            (b, hi - bevel),
            (b - bevel, hi),
            (a + bevel, hi),
            (a, hi - bevel),
            (a, lo + bevel),
        ]
    )


PIN = 2.6
SELECTED = Leg(3.2, 11, 2.8, 2.7, first=2, last=5, shoulder=2.5)
def rotate(s, a):
    return s.rotate((0, 0, 0), (0, 0, 1), a)


def shift(s, x=0, y=0, z=0):
    return s.translate((float(x), float(y), float(z)))


def solid(s):
    bodies = s.Solids()
    assert len(bodies) == 1 and s.isValid()
    return bodies[0]


def block(x1, x2, y1, y2, z1, z2):
    return shift(cq.Solid.makeBox(x2 - x1, y2 - y1, z2 - z1), x1, y1, z1)


def pocket(outer, gap, blade):
    half = (blade + gap) * 0.5
    opening = block(SHOULDER, SEAT + 0.5, -half, half, SLOT_TOP, HUB_TOP + HUB_DEPTH + 0.4)
    x, y = KEY_HOLE
    pin_cut = block(KEY_X - x / 2, KEY_X + x / 2, -HUB_WIDTH, HUB_WIDTH, KEY_Z - y / 2, KEY_Z + y / 2)
    return solid(outer.cut(opening).cut(pin_cut).clean())


def socket(gap=GAP, blade=SELECTED.thickness, n=0):
    start = 10.5 if n else 12.9
    w = HUB_WIDTH / 2
    planar = fillet(box(start, -w, SEAT, w), 0.44, 6)
    case = shift(slab(planar, HUB_DEPTH), z=HUB_TOP)
    if n:
        for i in range(n):
            cell = shift(
                cq.Solid.makeCylinder(0.59, HUB_DEPTH + 2),
                start + 0.06,
                (i - 0.5 * (n - 1)) * 1.9,
                HUB_TOP - 0.6,
            )
            case = case.cut(cell)
    return pocket(case, gap, blade)


def center(gap=GAP, blade=SELECTED.thickness):
    ring = shift(cq.Workplane("XY").circle(RING_OUT).circle(RING_IN).extrude(HUB_DEPTH).val(), z=HUB_TOP)
    seat = socket(gap, blade)
    for i in range(4):
        ring = ring.fuse(rotate(seat, 90 * i))
    return solid(ring.clean())


def key(height=PIN, bevel=BEVEL):
    """Keep the head full size. Trim only the longitudinal edges of the shaft."""
    raw = slab(key_outline(), height)
    if not bevel:
        return solid(raw)
    mask = slab(shaft_section(height, 0, bevel), 11.65)
    mask = shift(mask.rotate((0, 0, 0), (1, 0, 0), 90), y=8)
    head = block(KEY_X - 4, KEY_X + 4, -7, -3.65, -1, height + 1)
    return solid(raw.intersect(mask.fuse(head)).cut(zrod(-1,4,1.2,KEY_X,5.2)).clean())


def world_parts(cfg=SELECTED, gap=GAP, pin=PIN):
    core = rotate(center(gap, cfg.thickness).rotate((0, 0, 0), (1, 0, 0), 180), ANGLE)
    arm = solid(slab(leg_outline(cfg), cfg.thickness))
    arm = shift(arm.rotate((0, 0, 0), (1, 0, 0), -90), y=-cfg.thickness / 2)
    bolt = shift(key(pin), z=-KEY_Z - pin / 2)
    out = {"center": core}
    for j in range(4):
        out["leg" + str(j + 1)] = rotate(arm, ANGLE + 90 * j)
        out["pin" + str(j + 1)] = rotate(bolt, ANGLE + 90 * j)
    return out


def collar(kit):
    """Trap the L1 ring and the outer race of B01. The inner race stays on the J02 spacers."""
    ears=[(17,0),(-17,0),(0,17),(0,-17)]
    def flange(low,high):
        rim=zrod(low,high,27,bore=13.8)
        for x,y in ears:
            width,depth=(6,5.4) if x else (5.4,6)
            tab=block(x*14/17-width/2,x*14/17+width/2,
                      y*14/17-depth/2,y*14/17+depth/2,low,high)
            rim=join(rim,tab,zrod(low,high,5.4,x,y))
        return rim
    sleeve=join(flange(-20.6,-19),zrod(-29,-20.6,21.35,bore=13.8))
    sleeve=sleeve.cut(zrod(-30,-22.15,16.2))
    cover=join(flange(-30.6,-29),zrod(-29,-27.3,15.9,bore=13.8))
    for x,y in ears:
        hole=zrod(-32,-18,2.3,x,y)
        sleeve=join(sleeve,zrod(-29,-20.6,5.4,x,y)).cut(hole)
        cover=cover.cut(hole)
        bolt=join(zrod(-35,-19,2,x,y),zrod(-19,-17.6,3.8,x,y),
                  zrod(-33.6,-30.6,4.65,x,y))
        kit.add('L06','M2 × 16 e trava · colar','legs','Trem',STEEL_BLUE,bolt,.68)
    kit.add('L4','Luva do colar','legs','Trem',TEAL,sleeve.clean(),print_as=(180,0,0))
    kit.add('L5','Tampa de retenção','legs','Trem',TEAL,cover.clean(),print_as=ORIGIN)
    kit.add('B01','Rolamento 688 ZZ · colar','legs','Trem',STEEL_BLUE,zrod(-27.3,-22.3,16,bore=8),4.0)


def landing(kit):
    items = world_parts()
    for code, shape in items.items():
        index = int(code[-1]) - 1 if code != 'center' else 0
        if code == 'center':
            name, label, color, part, orientation = 'L1', 'Coroa D11', SLATE, shape, (180,0,45)
        elif code.startswith('leg'):
            name, label, color = 'L2', 'Haste D11', MINT
            part = rotate(shape, -ANGLE-90*index)
            orientation = (90,0,-42.5)
        else:
            name, label, color = 'L3', 'Chaveta D11 2,6 · com trava', COPPER
            part = rotate(shape, -ANGLE-90*index)
            orientation = ORIGIN
        item = kit.add(name, label, 'legs', 'Trem', color, shape, print_as=orientation)
        if code != 'center':
            item.flat = on_bed(part, orientation)
    collar(kit)
    for part in kit.select('legs'):
        part.body=part.body.translate((0,0,-LOWER_DROP))
