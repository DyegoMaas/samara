"""Run native design batches, keep every row and parse results without rounding."""
from pathlib import Path
from types import SimpleNamespace
import csv,subprocess,os,sys,itertools,math,statistics
root=Path(__file__).resolve().parent
runs=root/'runs'
def run(name,jobs,threads=7):
    path=runs/(name+'.csv')
    with path.open('w') as out:
        text=''.join(' '.join(f'{k}={float(v):.10g}' for k,v in row.items())+'\n' for row in jobs)
        subprocess.run([str(root/'batch')],input=text,stdout=out,check=True,env=dict(os.environ,OMP_NUM_THREADS=str(threads)),text=True)
    return read(name)
def read(name):
    with (runs/(name+'.csv')).open() as src:
        return [SimpleNamespace(**{k:float(v) for k,v in d.items()}) for d in csv.DictReader(src)]
def show(rows,cols):
    columns=cols.split()
    print(' '.join(columns))
    for r in rows:print(' '.join(f'{getattr(r,k):.4g}' for k in columns))
def cross(**params):
    return [dict(zip(params,vals)) for vals in itertools.product(*params.values())]
def sobol(exp,space,seed=312):
    from scipy.stats import qmc
    for row in qmc.Sobol(len(space),scramble=True,seed=seed).random_base2(exp):
        yield {k:(v[0]+(v[1]-v[0])*x if type(v)==tuple else v[int(x*len(v))]) for (k,v),x in zip(space.items(),row)}
if __name__=='__main__':
    show(read(sys.argv[1]),' '.join(sys.argv[2:]) or 'id scenario end dr dz finalV worstLean camMax camRms rollRms sat flapSat vmax vExit acc brake stop dist cross')
