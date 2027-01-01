"""Recompute the bench sweeps independently of the controller selection and validation samples."""

from collections import Counter
import json
from s1_trials import LAB, DATA, METRICS, run, save, profile, flight

# The CAD wing in grams, kept unrounded by the zero reading.
WING = round(json.loads((DATA/'dimensions.json').read_text())['values']['wing']*1000, 2)


def sweeps():
    for value in sorted([*(24+i/2 for i in range(29)), WING]):
        yield 'wing_g', value, dict(massWing=0 if value == WING else value/1000)
    for value in range(33, 74):
        yield 'pack_g', value, dict(massBT1=0 if value == 59 else value/1000)
    for value in range(500, 951, 10):
        yield 'yaw_rpm', value, dict(freeRpm=value)
    for value in range(80, 176, 5):
        yield 'hinge_mNm', value, dict(hingeTorque=value)
    for value in range(0, 25):
        yield 'unseen_ms', value, dict(delay=value, mismatch=1)
        yield 'known_ms', value, dict(delay=value)
    for value in range(99, 127):
        yield 'terminal_V', value/10, dict(voltage=value/10)


def refinement(batch, rows):
    """Compare outcomes at three solver steps, preserving the physical command delay."""
    fine = []
    timing = [row for row in rows if row['series'] in ('unseen_ms', 'known_ms')]
    for row in timing:
        model = row['model']
        for dt in (.0005, .00025):
            p = profile(model) | flight() | dict(delay=row['delay'], mismatch=row['mismatch'], dt=dt)
            fine.append((model, row['series'], row['value'], p))
    results = sorted(timing + list(run(batch, fine)),
                     key=lambda x:(x['model'], x['series'], x['delay'], -x['dt']))
    save(DATA/'time_steps.csv', results, ['model','series','delay','dt','status','end','time','vCruise',
          'moveCross','moveDz','moveMax','maxCompression','maxImpact','dist','worstLean','landings'])


def compare():
    cases = [(name, kind, value, profile(name) | flight() | change)
             for name in ('rs', 'mt') for kind, value, change in sweeps()]
    rows = list(run(LAB/'batch', cases))
    for r in rows:
        if r['end'] == 11:
            assert r['time'] == 0 and r['series'] in ('wing_g', 'pack_g')
            r['status'] = 'excluded'
    columns = ['model','series','value','status','goal','armBack','massWing','massBT1','freeRpm',
               'hingeTorque','delay','mismatch','voltage',*METRICS]
    save(DATA/'bench.csv', rows, columns)
    refinement(LAB/'batch', rows)
    for kind in dict.fromkeys(r['series'] for r in rows):
        for name in ('rs', 'mt'):
            points = [r for r in rows if r['series'] == kind and r['model'] == name]
            accepted = [r['value'] for r in points if r['status'] == 'pass']
            print(kind, name, Counter(r['status'] for r in points), min(accepted), max(accepted))


if __name__ == '__main__':
    compare()
