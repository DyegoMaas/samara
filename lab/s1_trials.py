"""Reproduce the S1 missions with the same 1 ms controller and command generator as the browser."""

import argparse
import csv
import io
import json
import math
import os
from pathlib import Path
from random import Random
import subprocess

LAB = Path(__file__).resolve().parent
DATA = LAB.parent / 'hardware/s1/records'
SEED = 391617
SIZE = 1024
LIMITS = dict(rho=(1.14, 1.23), liftScale=(.92, 1.08), dragScale=(.88, 1.12), bodyScale=(.80, 1.2),
              propScale=(.92, 1.08), propI=(.94, 1.06), inertiaScale=(.94, 1.06), bearingScale=(.9, 1.1),
              servoMs=(12, 18), phaseBias=(-4, 4), noise=(.7, 1.6), navDelay=(4, 20),
              rangeBias=(-.012, .012), legDamping=(2, 6), jointFriction=(1, 6),
              imbalance=(-.00055, .00055), hingeTorque=(120, 167), slew=(390, 480), voltage=(10.1, 11.8),
              motorMs=(27, 47), delay=(3, 7), freeRpm=(770, 870), angle=(0, 360), wind=(-1, 1),
              pan=(40, 75), burst=(-.14, .14), deltaYZ=(-7, 7), camMs=(12, 19))
METRICS = ('end time weight liftOff touchAt landings holdSpin holdProp holdThrust holdMain holdLower '
           'moveDz moveRms moveMax moveCam moveCross moveBlind moveLimited moveMain moveLower '
           'acc brake vCruise vExit vmax time90 stop dist maxCompression maxImpact floorMin peakFoot '
           'worstLean camMax camRms rollRms rmsZ finalDr peakW meanW motorPeak busPeak mainPeak tip '
           'lowerPeak upperWh lowerWh maxHinge maxSlew rpmProp spinMax margin stall sat '
           'wingRpmMax sparMoment maxThrust peakLift gyroMax yawDriveMax forceMax camSat flapSat maxVZ climbPeak').split()


def profile(model):
    return json.loads((LAB / ('s1.json' if model == 'rs' else 's1-mt.json')).read_text())


def flight():
    return dict(scenario=21, start=6, span=3, goal=1.5, angle=90, wind=1, pan=60, elevation=40,
                burst=0, returnElevation=60, skid=.11, seed=31, dt=.001)


def spread(seed=SEED, count=SIZE):
    """Stratified independent inputs. The two builds share exactly the same draws."""
    rng = Random(seed)
    cases = [dict(seed=rng.randrange(1, 2**30), mismatch=1) for _ in range(count)]
    for name, (low, high) in LIMITS.items():
        points = [round(low+(i+rng.random())*(high-low)/count, 9) for i in range(count)]
        rng.shuffle(points)
        for item, value in zip(cases, points):
            item[name] = value
    for i, case in enumerate(cases):
        if i % 2:
            case['pan'] *= -1
    return cases


def sweeps(p):
    yield 'mission', 'standard', {}
    yield 'mission', 'calm', dict(wind=0)
    yield 'mission', 'touch', dict(scenario=20, start=1, burst=.12)
    yield 'mission', 'hover60', dict(scenario=1, start=1, duration=60)
    yield 'mission', 'camera', dict(scenario=18, start=1, burst=.12)
    yield 'mission', 'dark', dict(light=40)
    yield 'mission', 'free_yaw', dict(lock=0)
    yield 'mission', 'recover', dict(scenario=15, start=1, burst=.12)
    for ms in [.5, .25]:
        yield 'step_ms', ms, dict(dt=.001*ms)
    for grams in range(0, 101, 5):
        yield 'load_g', grams, dict(load=p['load']+.001*grams)
    for i in range(17):
        yield 'gust_ms', i/4, dict(wind=i/4)
    for pan in range(0, 151, 15):
        yield 'camera_dps', pan, dict(pan=pan)
    for friction in [1, 3, 5, 8, 12, 17, 22, 30, 45]:
        yield 'drag_uNms', friction, dict(jointFriction=friction)
    for i in range(-10, 11):
        yield 'offset_mm', i/10, dict(imbalance=i*.0001)
    for i in range(0, 16):
        yield 'power_W', 70+i*5, dict(watts=70+i*5)
    for bias in [-.04, -.02, -.01, 0, .01, .02, .04]:
        yield 'range_mm', round(bias*1000), dict(rangeBias=bias)
    for a in [1, 1.8, 2.5, 3.5, 4.5]:
        for v in [1, 1.5, 2, 2.5, 3, 3.5, 4]:
            yield 'sprint', f'{a}/{v}', dict(accel=a, goal=v, wind=0, pan=0, elevation=0)
    for v in [.3, .5, .65, .8, 1, 1.2, 1.4, 1.6]:
        yield 'climb_ms', v, dict(scenario=6, start=1, goal=v, wind=0, pan=0)


def valid(row):
    if row['end']:
        return 'interrupted'
    if row['scenario'] != 21:
        return 'completed'
    if row['landings'] != 1 or row['touchAt'] < 12 or row['liftOff'] < 0:
        return 'incomplete'
    return 'outside' if failures(row) else 'pass'


def failures(row):
    targets = {
        'aim': row['moveMax'] < 10,
        'stroke': row['maxCompression'] < .016,
        'clearance': row['floorMin'] > .003,
        'height': row['moveDz'] < .20,
        'drift': row['moveCross'] < .25,
        'impact': row['maxImpact'] < .35,
        'lean': row['worstLean'] < 22,
        'speed': .88*row['goal'] <= row['vCruise'] <= 1.12*row['goal'],
        'brake': row['stop'] >= 0,
        'flow': row['moveBlind'] <= 0
    }
    return [name for name, ok in targets.items() if not ok]


def run(batch, jobs):
    spec = ''.join(' '.join(f'{k}={v}' for k, v in options.items())+'\n' for _, _, _, options in jobs)
    env = os.environ.copy()
    env.setdefault('OMP_NUM_THREADS', str(min(os.cpu_count() or 1, 8)))
    data = subprocess.run([str(batch)], input=spec, text=True, stdout=subprocess.PIPE, check=True, env=env)
    reader = csv.DictReader(io.StringIO(data.stdout))
    for row, (model, test, value, _) in zip(reader, jobs, strict=True):
        numbers = {key: float(x) for key, x in row.items()}
        assert all(math.isfinite(x) for x in numbers.values())
        yield dict(model=model, series=test, value=value, status=valid(numbers), **numbers)


def save(path, rows, columns):
    with path.open('w', encoding='utf-8', newline='') as out:
        writer = csv.DictWriter(out, columns, extrasaction='ignore', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def percentile(rows, key, fraction):
    return sorted(r[key] for r in rows)[math.ceil(len(rows)*fraction)-1] if rows else None


def summary(rows):
    missions = {r['value']: {k:r[k] for k in METRICS+['status']} for r in rows if r['series']=='mission'}
    varied = [r for r in rows if r['series']=='spread']
    complete = [r for r in varied if r['status'] in ('pass', 'outside')]
    reason = {str(int(code)): sum(r['end']==code for r in varied) for code in sorted({r['end'] for r in varied})}
    p95 = {k:percentile(complete, k, .95) for k in ['moveDz','moveMax','moveCam','moveCross','maxImpact','maxCompression','worstLean','stop','dist']}
    missed = [name for row in complete for name in failures(row)]
    edges = {}
    for test in ['load_g','gust_ms','camera_dps','drag_uNms','offset_mm','power_W','range_mm','sprint','climb_ms','step_ms']:
        edges[test] = [dict(value=r['value'], missed=failures(r) if r['status']=='outside' else [],
                            **{k:r[k] for k in ['status','end','time','vCruise','acc','brake','moveDz','maxImpact',
                                                 'stop','dist','moveMax','moveLimited','mainPeak','sat']})
                       for r in rows if r['series']==test]
    return dict(missions=missions, varied=len(varied), completed=len(complete), passed=sum(r['status']=='pass' for r in complete),
                codes=reason, p95=p95, sweep=edges, outside={k:missed.count(k) for k in sorted(set(missed))})


def campaign(batch):
    jobs = []
    for model in ['rs', 'mt']:
        p = profile(model)
        for test, value, change in sweeps(p):
            jobs.append((model, test, value, p|flight()|change))
        for i, change in enumerate(spread()):
            jobs.append((model, 'spread', i, p|flight()|change))
    rows = list(run(batch, jobs))
    header = ['model','series','value','status']
    fixed = [r for r in rows if r['series']!='spread']
    varied = [r for r in rows if r['series']=='spread']
    save(DATA/'trials.csv', fixed, header+list(dict.fromkeys(['scenario','dt','goal','accel','load','wind','pan','watts','rangeBias',*METRICS])))
    save(DATA/'spread.csv', varied, header+['seed']+list(LIMITS)+METRICS)
    result = {m:summary([r for r in rows if r['model']==m]) for m in ['rs','mt']}
    data = dict(seed=SEED, count=len(rows), bounds=LIMITS, models=result)
    (DATA/'campaign.json').write_text(json.dumps(data, indent=2)+'\n')
    for model, r in result.items():
        print(model, r['passed'], r['completed'], r['varied'], r['codes'], r['p95'])
        assert r['missions']['standard']['status']=='pass'
        assert r['missions']['touch']['landings']==2


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--batch', type=Path, default=LAB/'batch')
    campaign(parser.parse_args().batch.resolve())
