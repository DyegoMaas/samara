"""Fit the UIUC wind tunnel runs at the highest dynamic RPM for each propeller."""
from pathlib import Path
import numpy as np
import json

root = Path(__file__).parent
base = 'https://m-selig.ae.illinois.edu/props/volume-2/data/'
runs = [
    ('gwsdd_3x3', 'GWS DD 3×3', 3.2, 15060, 0.52),
    ('gwsdd_4x2.5', 'GWS DD 4×2,5', 4, 14071, 1.02),
    ('gwsdd_4x4', 'GWS DD 4×4', 4, 10068, 1.35),
    ('mi_3.2x2.2', 'Micro Invent 3,2×2,2', 3.2, 19981, 0.46),
]
data = []
with (root/'curves.h').open('w') as out:
    print('struct Prop {double d,rpm,inertia,limit,ct[4],cp[4];};\nconstexpr Prop props[] = {',file=out)
    for code, name, diameter, rpm, inertia in runs:
        files = sorted(p for p in (root/'refs').glob(code+'_*.txt') if p.stem.split('_')[-1].isdigit() and abs(int(p.stem.split('_')[-1])-rpm)<100)
        static, = (root/'refs').glob(code+'_static*.txt')
        curve=np.concatenate([np.loadtxt(f,skiprows=1)[:,:3] for f in files])
        curve=np.vstack(([0,*np.loadtxt(static,skiprows=1)[-1,1:]],curve))
        coeff=[]
        rms=[]
        for col in (1,2):
            fit=np.polynomial.polynomial.polyfit(curve[:,0],curve[:,col],3)
            rms.append(np.mean((np.polynomial.polynomial.polyval(curve[:,0],fit)-curve[:,col])**2)**.5)
            coeff.append('{'+','.join('%.9g'%v for v in fit)+'}')
        print(name,len(curve),rms,coeff)
        print('{%g,%g,%g,%g,%s,%s},'%(diameter*.0254,rpm,inertia*1e-6,curve[:,0].max(),*coeff),file=out)
        data.append(dict(name=name,d=diameter*.0254,rpm=rpm,ip=inertia,rms=rms,n=len(curve),urls=[base+p.name for p in [static,*files]]))
    print('};',file=out)
(root/'props.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
