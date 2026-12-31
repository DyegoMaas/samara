"""Replay both control laws on a tuning set and a separate stratified sample."""

from collections import Counter
from hashlib import sha256
import json
from s1_trials import DATA, LAB, SEED, SIZE, failures, flight, percentile, profile, run, save, spread

HOLDOUT = 105809
METRICS = ['moveCross', 'moveDz', 'moveMax', 'maxImpact', 'maxCompression', 'worstLean', 'dist']


def compare():
    reference = json.loads((LAB/'s1-baseline.json').read_text())
    current = json.loads((DATA/'campaign.json').read_text())
    rows = []
    study = dict(samples=SIZE, hash=sha256((LAB/'s1-tuning.json').read_bytes()).hexdigest(), sets={})
    for family, seed in [('selection', SEED), ('holdout', HOLDOUT)]:
        cohort = spread(seed, SIZE)
        models = {}
        for model in ['rs','mt']:
            arms = {}
            for arm in ['baseline','selected']:
                p = profile(model)
                if arm == 'baseline':
                    p.update(reference[model])
                trials = [(model, family, i, p|flight()|draw) for i,draw in enumerate(cohort)]
                result = list(run(LAB/'batch', trials))
                for row in result:
                    row['controller'] = arm
                    row['missed'] = '|'.join(failures(row)) if row['status']=='outside' else ''
                rows.extend(result)
                completed = [r for r in result if r['status'] in ('pass','outside')]
                passed = sum(r['status']=='pass' for r in result)
                arms[arm] = dict(passed=passed, completed=len(completed),
                     codes=dict(Counter(int(r['end'])for r in result)),
                     missed=dict(Counter(k for r in completed for k in failures(r))),
                     p95={k:percentile(completed,k,.95) for k in METRICS})
                if family=='selection' and arm=='selected':
                    saved = current['models'][model]
                    assert passed==saved['passed'] and len(completed)==saved['completed']
                    assert all(saved['p95'][k]==arms[arm]['p95'][k] for k in METRICS)
                print(family, model, arm, passed, len(completed), flush=True)
            models[model] = arms
        study['sets'][family] = dict(seed=seed, models=models)
    save(DATA/'qualification.csv',rows,['series','value','model','controller','seed','status','end','missed',
         'vCruise','liftOff','touchAt','stop','landings','moveBlind',*METRICS])
    (DATA/'qualification.json').write_text(json.dumps(study,indent=2)+'\n')


if __name__=='__main__':
    compare()
