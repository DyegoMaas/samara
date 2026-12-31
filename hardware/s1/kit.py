"""S1. Coordinates in mm, bench masses in g. X along the spar, Y leading, Z up."""

import csv
from dataclasses import dataclass
from pathlib import Path
from math import dist
import os
import cadquery as cq
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("S1_BOARD", HERE / "build"))
LAB = HERE.parent.parent / "lab"
RECORDS = HERE / "records"

AL = 0.0027
PETG = 0.00127
CARBON = 0.00155
PA12 = 0.00101
WOOD = 0.00060
STEEL = 0.00785
# The spar and the three booms share one tube size.
TUBE, TUBE_BORE = 10, 9
# Built-in coning in degrees. In hover the lift and the spin load balance with the yaw shaft upright.
CONE, DROOP = 9.0, 4.0
ORIGIN = (0, 0, 0)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)

# Distinct colours also identify the frames in the assembly viewer.
BLACK, STEEL_BLUE, FOAM, COPPER = "293c4b", "91a3ac", "f4e9cf", "ed7843"
TEAL, MINT, YELLOW, SLATE = "008b85", "74c4b4", "ffbe57", "4e6876"
GLASS, BOARD, PURPLE = "194b67", "29665c", "988bc8"


def box(x, y, z, a=0, b=0, c=0):
    """Centred cuboid, dimensions before position."""
    return cq.Solid.makeBox(x, y, z, (a - x / 2, b - y / 2, c - z / 2))


def bar(p, q, diameter, bore=0):
    """Cylinder or tube defined by the two end centres."""
    axis = (cq.Vector(*q) - cq.Vector(*p)).normalized()
    body = cq.Solid.makeCylinder(diameter / 2, dist(p, q), p, axis)
    if bore:
        body = body.cut(cq.Solid.makeCylinder(bore / 2, dist(p, q) + 2, cq.Vector(*p) - axis, axis))
    return body


def xrod(a, b, d, y=0, z=0, bore=0):
    return bar((a, y, z), (b, y, z), d, bore)


def yrod(a, b, d, x=0, z=0, bore=0):
    return bar((x, a, z), (x, b, z), d, bore)


def zrod(a, b, d, x=0, y=0, bore=0):
    return bar((x, y, a), (x, y, b), d, bore)


def slab(polygon, depth):
    w = cq.Workplane("XY")
    for loop in [polygon.exterior, *polygon.interiors]:
        w = w.polyline(list(loop.coords)[:-1]).close()
    return w.extrude(depth).val()


def join(base, *rest):
    shape = base
    for other in rest:
        shape = shape.fuse(other)
    return shape.clean()


def cut(shape, *tools):
    for tool in tools:
        shape = shape.cut(tool)
    return shape.clean()


def pack(*items):
    return cq.Compound.makeCompound(list(items))


def rot(body, axis, degrees, at=ORIGIN):
    return body.rotate(at, tuple(a + b for a, b in zip(at, axis)), degrees)


def plug(end, axis=X, hole=Z):
    """Wood bush that keeps a tube wall from collapsing under a cross bolt. end is the bolt centre."""
    half = [4*a for a in axis]
    body = bar(tuple(p-h for p, h in zip(end, half)), tuple(p+h for p, h in zip(end, half)), TUBE_BORE - .1)
    return cut(body, bar(tuple(p-6*h for p, h in zip(end, hole)), tuple(p+6*h for p, h in zip(end, hole)), 2.1))


def coned(body):
    return rot(body, Y, -CONE)


def drooped(body):
    return rot(body, Y, -DROOP)


def corners(body):
    bb = body.BoundingBox()
    return (bb.xmin, bb.ymin, bb.zmin), (bb.xmax, bb.ymax, bb.zmax)


def on_bed(shape, angles):
    for axis, angle in zip((X, Y, Z), angles):
        if angle:
            shape = rot(shape, axis, angle)
    low, _ = corners(shape)
    return shape.translate(tuple(-v for v in low))


def csv_file(path, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


@dataclass
class Item:
    code: str
    label: str
    node: str
    group: str
    color: str
    body: cq.Shape
    grams: float
    basis: str
    flat: cq.Shape | None = None
    support: bool = False

    @property
    def center(self):
        return np.array(self.body.Center().toTuple(), dtype=float)

    def tensor(self, origin=ORIGIN):
        """Inertia in g mm² about a world point, uniform inside each reference body."""
        r = self.center - np.array(origin)
        matrix = np.asarray(cq.Shape.matrixOfInertia(self.body)) / self.body.Volume()
        return self.grams * (matrix + np.eye(3) * (r @ r) - np.outer(r, r))


class Kit:
    def __init__(self, weights=None):
        self.parts = []
        self.weights = weights or {}
        self.spares = {}
        self.adjustment = {}

    def add(self, code, label, node, group, color, body, grams=None, basis="estimativa", *, density=None,
            print_as=None, support=False):
        flat = None
        if print_as is not None:
            if len(body.Solids()) != 1 or not body.isValid():
                raise ValueError(f"Check solid {code}: {len(body.Solids())}")
            flat = on_bed(body.Solids()[0], print_as)
            grams = self.weights.get(code, body.Volume() * PETG)
            basis = "fatiador" if code in self.weights else "volume PETG"
        elif density:
            grams, basis = body.Volume() * density, "volume × densidade"
        if grams is None or grams <= 0 or body.Volume() <= 0:
            raise ValueError(code)
        item = Item(code, label, node, group, color, body, float(grams), basis, flat, support)
        self.parts.append(item)
        return item

    def select(self, *nodes):
        return [item for item in self.parts if item.node in nodes]

    def select_group(self, *groups):
        return [item for item in self.parts if item.group in groups]

    def printed(self):
        return {p.code: p for p in self.parts if p.flat is not None}


def cg(parts):
    return sum(p.grams * p.center for p in parts) / mass(parts)


def mass(parts):
    return sum(p.grams for p in parts)


def inertia(parts, point):
    return sum(p.tensor(point) for p in parts)
