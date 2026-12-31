"""Export the S1-H1 propeller: sections for CAD, coefficient table for the simulator, stress and STL files."""

import json
import numpy as np
from bemt import solve
from blade import Blade, Polars, BLADES, RADIUS, HUB, DENSITY, ENDURANCE, MODULUS
from kit import LAB, RECORDS

STATIONS = [5.0, 7, 9, 12, 16, 21, 27, 33, 39, 45, 51, 56, 59.5, 61.6, 62.8, 63.4]
RPM = range(2000, 18001, 2000)
J = np.linspace(0, .9, 19)
RHO = 1.2


def load():
    data = json.loads((RECORDS/'h1-design.json').read_text())
    return Blade(**data['knots']), data


def sections(blade):
    r = np.array(STATIONS)
    chord, twist, thick = blade.at(r)
    # Pitch axis at 38% chord, tip swept back along a parabola.
    sweep = .38*chord-blade.sweep*np.clip((r-30)/(RADIUS-30), 0, 1)**2
    rake = .38*chord*np.sin(np.radians(twist))
    return np.stack([r, chord, sweep*np.cos(np.radians(twist)), rake, twist, thick], 1).round(3)


def coefficients(blade, polars):
    e, d = blade.elements(), 2e-3*RADIUS
    for rpm in RPM:
        n = rpm/60
        o = solve(e, polars, rpm, np.maximum(J, 1e-4)*n*d)
        yield np.stack([o['thrust']/(RHO*n**2*d**4), 2*np.pi*o['torque']/(RHO*n**2*d**5)], 1)


def export():
    blade, design = load()
    polars = Polars()
    tables = np.array(list(coefficients(blade, polars)))
    mass, inertia = blade.inertia()
    record = dict(name='S1-H1', blades=BLADES, diameter_mm=2*RADIUS, hub_mm=2*HUB, mass_g=round(float(mass), 4),
                  inertia_kgm2=float(f'{inertia:.6g}'), material='PA12 SLS/MJF', density=DENSITY, modulus_MPa=MODULUS/1e6,
                  endurance_MPa=ENDURANCE, columns=['r', 'chord', 'sweep', 'rake', 'twist', 'thickness'],
                  sections=sections(blade).tolist(), predicted=design['predicted'])
    (RECORDS/'h1.json').write_text(json.dumps(record, indent=1)+'\n')
    with (LAB/'h1.h').open('w') as f:
        print('#pragma once\n// S1-H1 from hardware/s1/h1.py, blade-element prediction. Rows 2..18 krpm by 2, columns J 0..0.90 by 0.05.', file=f)
        print('struct PropPoint{double ct,cp;};\nconstexpr PropPoint h1Table[9][19]={', file=f)
        for values in tables:
            entries = ['{%.6f,%.6f}' % tuple(pair) for pair in values]
            print(' {'+',\n  '.join(','.join(entries[i:i+4]) for i in range(0, 19, 4))+'},', file=f)
        print('};', file=f)
    print(round(mass, 2), 'g', inertia, tables[4, ::3].round(3).tolist())


if __name__ == '__main__':
    export()
