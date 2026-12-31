"""Sample the allowed positions of the battery cradle and the motor mount before drilling their tubes."""

import json
import sys
from math import cos, sin, radians
import numpy as np
from balance import MOTOR_END, PACK
from meshes import read
from propulsion import SPARE
from sweeps import closest, Group, turn
from kit import DROOP, RECORDS, csv_file

# Pack stations in mm from the yaw axis, and travel of the mount on each side of the nominal hole.
STATIONS = range(86, 117)
TRAVEL = range(-SPARE, SPARE+1)


def sample(tag):
    parts, meshes = read(tag)
    suffix = '-mt' if tag == 'mt' else ''
    d = json.loads((RECORDS/f'dimensions{suffix}.json').read_text())['values']
    # Each slider touches its own tube and screw, and the motor drags its wires.
    own = {'T01', 'T09'}
    pack = {k for k, p in parts.items() if p['group'] == PACK and p['code'] != 'T09'}
    mount = {k for k, p in parts.items() if p['code'] in MOTOR_END and p['code'] not in ('F01', 'D03')}
    fixed = {k for k, p in parts.items() if p['frame'] in ('rotor', 'wing', 'prop')} - pack - mount

    def group(keys, *skip):
        return Group({k:meshes[k] for k in sorted(keys) if parts[k]['code'] not in skip})

    def along_boom(station):
        t = np.eye(4)
        t[1, 3] = station-d['packStation']*1000
        return t

    def along_arm(x):
        t = np.eye(4)
        t[0, 3], t[2, 3] = x*cos(radians(DROOP)), x*sin(radians(DROOP))
        return t

    battery, motor = group(pack), group(mount)
    checks = [
        closest(battery, group(fixed, *own), ((s, along_boom(s)) for s in STATIONS), 'pack-fixed'),
        closest(motor, group(fixed, 'D01', 'D03', 'F01'), ((x, along_arm(x)) for x in TRAVEL), 'mount-fixed')
    ]
    for name in ('legs', 'yaw'):
        moving = group(k for k, p in parts.items() if p['frame'] == name)
        for s in (STATIONS[0], STATIONS[-1]):
            battery.move(along_boom(s))
            checks.append(closest(moving, battery, ((a, turn(a)) for a in range(0,360,2)), f'{name}-pack{s}'))
        for x in (TRAVEL[0], TRAVEL[-1]):
            motor.move(along_arm(x))
            checks.append(closest(moving, motor, ((a, turn(a)) for a in range(0,360,2)), f'{name}-mount{x}'))
    assert all(not row['contact'] for row in checks)
    for check in checks:
        check['coordinate'] = check.pop('position_deg')
    csv_file(RECORDS/f'travel-{tag}.csv',checks)


if __name__ == '__main__':
    for variant in sys.argv[1:] or ['rs', 'mt']:
        sample(variant)
