"""Sample the scale's allowed positions before redrilling the two through-holes."""

import json
from math import radians, sin, cos
import numpy as np
from balance import TRAY, AVIONICS, PACK, BANK
from meshes import read
from propulsion import swept_radius
from sweeps import closest, Group, turn
from kit import RECORDS, csv_file


def sample(tag):
    parts, meshes = read(tag)
    suffix = '-mt' if tag == 'mt' else ''
    d = json.loads((RECORDS/f'dimensions{suffix}.json').read_text())['values']
    carriage = {k for k, p in parts.items() if p['group'] in (TRAY, AVIONICS)
                and p['code'] not in ('F01', 'F02')}
    pack = {k for k, p in parts.items() if p['group'] == PACK}
    # The arm and the beam have to be drilled at the new positions of T08 and T09.
    fixed = {k for k, p in parts.items() if p['frame'] == 'rotor' and p['code'] != 'D01'} - carriage - pack
    tray = {k for k in carriage if parts[k]['code'] != 'T01'}

    def group(keys):
        return Group({k:meshes[k] for k in sorted(keys)})

    def shift(x, station=None):
        s = station - d['packStation']*1000 if station else 0
        t = np.eye(4)
        t[:3,3] = (x-d['trayX']*1000, s*cos(radians(BANK)), s*sin(radians(BANK)))
        return t

    beam, battery, structure = group(carriage), group(pack), group(fixed)
    x_steps = range(-72, -51)
    y_steps = range(67, 104)
    checks = [
        closest(beam, structure, ((x, shift(x)) for x in x_steps), 'crossbar-fixed'),
        closest(battery, structure, ((f'{x}/{s}', shift(x,s)) for x in x_steps for s in y_steps), 'pack-fixed'),
        closest(battery, group(tray), ((s, shift(d['trayX']*1000, s)) for s in y_steps), 'pack-carriage')
    ]
    for x in (-72, -52):
        beam.move(shift(x))
        for name in ['legs', 'yaw']:
            moving = group(k for k,p in parts.items() if p['frame'] == name)
            checks.append(closest(moving, beam, ((a, turn(a)) for a in range(0,360,2)), f'{name}-beam{x}'))
            for s in (67, 103):
                battery.move(shift(x, s))
                checks.append(closest(moving, battery, ((a, turn(a)) for a in range(0,360,2)), f'{name}-pack{x}/{s}'))
    # The leftmost translated point remains on the hub side of the full H1 swept disc.
    outside, key = min((parts[k]['bounds'][0][0]-d['trayX']*1000-72, k) for k in carriage | pack)
    radius, disc = swept_radius(meshes['H1_01'].vertices)
    gap = outside - (d['motorX']*1000+disc)
    checks.append(dict(test='H1-disc-X', positions=1, gap_mm=round(gap, 3), a='H1_01', b=key,
                       position_deg=-72, contact=gap<=0))
    assert all(not row['contact'] for row in checks)
    print('H1 mesh, disc and lower bound on X gap', round(radius, 3), disc, round(gap, 3))
    for check in checks:
        check['coordinate'] = check.pop('position_deg')
    csv_file(RECORDS/f'travel-{tag}.csv',checks)


if __name__ == '__main__':
    for variant in ['rs', 'mt']:
        sample(variant)
