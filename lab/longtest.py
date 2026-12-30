"""Complementary tests on new samples, after tuning was frozen."""
from protocol import *
def extended():
 cases=jobs(8,86641122)
 view=jobs(7,58264120)
 yield 'view',[base(w)|p|dict(scenario=18,pan=rate,elevation=45) for w in weights for rate in [60,90,120,180,240,360] for p in [{}]+view]
 yield 'minutes',[base(w)|p|dict(scenario=10,duration=60) for w in weights for p in cases]
 yield 'depart',[base(w)|p|dict(scenario=sc,lean0=0,rpmBias=0,launchRamp=ramp) for w in weights for sc,ramp in [(5,0),(5,.12),(13,.12)] for p in cases]
 independent=jobs(9,109362)
 yield 'depart_valid',[base(w)|p|dict(scenario=5,lean0=0,rpmBias=0) for w in weights for p in independent]
 tolerances=dict(rotor=(.098,.102),gap=(.048,.052),radius=(.393,.397),chord=(.0805,.0835),pitch=(11,11.6),twist=(2.5,3.5),spread=(.088,.092),arm=(.52,.54),yawRadius=(.016,.018),extra=(-.003,.003))
 import robust
 sample=list(sobol(10,robust.space|tolerances,3940211))
 for c in sample:c['mismatch']=1
 yield 'build',[base(w)|{k:v for k,v in p.items() if k!='extra'}|dict(load=(w-100)*.001+p['extra'],scenario=9) for w in weights for p in sample]
if __name__=='__main__':
 for name,cases in extended():
  if len(sys.argv)>1 and name not in sys.argv[1:]:continue
  rows=run('eval_'+name,cases,threads=4)
  print(name,len(rows),Counter(x.end for x in rows),Counter(map(test,rows)) if name!='depart' else '',flush=True)
