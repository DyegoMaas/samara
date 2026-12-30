"""Reproduce the locked evaluation independently of the development grids."""
from study import *
from robust import jobs, test
from collections import Counter
import json
presets=json.loads((root/'presets.json').read_text())
weights=[150,209]
def base(w,profile='standard'):
 return dict(load=(w-100)*.001,angle=90,goal=2.5)|presets[profile].get(str(w),{})
def grids():
 """Return installed coordinates, not independent recommendations."""
 return dict(load=[g/1000 for g in range(0,241,5)],rotor=[g/1000 for g in range(80,145,5)],
             gap=[mm/1000 for mm in range(20,125,5)],radius=[mm/1000 for mm in range(260,501,5)],
             chord=[mm/1000 for mm in range(50,125,2)],flare=[v/10 for v in range(-10,14)],
             pitch=[v/2 for v in range(13,38)],twist=list(range(-8,15)),
             spread=[mm/1000 for mm in range(20,151,5)],arm=[n/100 for n in range(26,76,2)],
             yawTorque=[1,2,3,4,5,6,8,10,12,16,20,22,24,26,28,30,35,38,40],
             servoMs=list(range(3,28)),slew=list(range(150,851,25)),motorMs=list(range(10,91,5)),
             delay=list(range(0,11)),navDelay=list(range(0,71,2)),wind=[k/4 for k in range(25)],
             jointFriction=[0,1,2,3,4,6,8,10,15,20,30,50,80,120,160,200,300,500],
             yawRadius=[m/1000 for m in range(10,45,2)],watts=list(range(8,61)))
def scan():
 rows=[]
 for key,values in grids().items():
  for w in ([150] if key=='load' else weights):
   for val in values:
    for scenario in [2,3,9]:
     rows.append(base(w)|dict(scenario=scenario)|{key:val})
 return rows
def campaign():
 samples=jobs(11,73158161)
 yield 'core',[base(w)|dict(scenario=sc) for w in weights for sc in [1,2,3,4,5,6,7,8,9,10,12,13,14,15,16,17]]
 yield 'actuators',[base(w)|dict(scenario=sc,hingeTorque=h,freeRpm=r) for w in weights for sc in [3,9,15] for h in [5,8,12,16,20,25,30,40,60,90,120] for r in [550,700,800,950,1100,1400,1600,1900,2200]]
 yield 'wind',[base(w)|dict(scenario=14,wind=k*.5,angle=a) for w in weights for k in range(13) for a in [0,90,180,270]]
 yield 'long_camera',[base(w)|p|dict(scenario=15) for w in weights for p in samples[:256]]
 yield 'validation',[base(w)|p|dict(scenario=sc) for w in weights for sc in [2,3,9] for p in samples]
 yield 'geometry',scan()
 yield 'wing',[base(w)|dict(radius=r/1000,chord=c/1000,scenario=sc) for w in weights for r in range(300,461,10) for c in range(60,111,5) for sc in (2,3,9)]
 yield 'payload',[base(w)|p for w in range(120,291,5) for p in jobs(6,8921707)]
 yield 'propulsion',[base(w)|option|dict(prop=k,scenario=sc,watts=power) for w in weights for option in (presets['fixed'],dict(mode=1),dict(mode=2,rotor=.112)) for k in range(4) for sc in [2,3,9] for power in [12,18,24,30,42,52]]
 yield 'power',[base(w,profile)|dict(scenario=sc,watts=power,goal=3.5 if sc==6 or profile!='standard' else 2.5) for w in weights for profile in ['standard','rapid'] for sc in [3,6] for power in [8,12,14,18,20,24,28,30,32,36,38,42,48,52,65]]
 yield 'speed',[base(w,profile)|dict(scenario=3,goal=speed*.25,angle=angle,heading0=rot) for w in weights for profile in ['standard','rapid','edge'] for speed in range(4,29) for angle in (0,90,180,270) for rot in (0,45)]
 yield 'profiles',[base(w,profile)|dict(scenario=sc,goal=goal) for w in weights for profile in ['standard','rapid','edge'] for sc in [3,9] for goal in (2.5,3.5,4)]
 yield 'rapid',[base(w,profile)|p|dict(goal=3.5) for w in weights for profile in ['rapid','edge'] for p in samples[:512]]
 yield 'camera',[base(w)|dict(scenario=9,rollFirst=order,pan=rate,elevation=elev,yawTorque=torque) for w in weights for order in [0,1] for rate in [30,60,90,120,180,240,360] for elev in [15,30,45,60,75] for torque in [8,16,22,38]]
 yield 'checks',[base(w)|dict(scenario=sc,dt=dt,sections=sections) for w in weights for sc in [2,3,9] for dt in [.001,.0005,.00025] for sections in [12,24,48,64]]
 yield 'alternate',[base(w)|p|dict(scenario=sc) for w in weights for sc in [2,3,9] for p in (dict(),dict(shaftModel=0),dict(polar=1),dict(polar=1,mismatch=1),dict(mismatch=1,liftScale=.82,dragScale=1.2),dict(hand=1),dict(motorMs=50),dict(rollFirst=0),dict(assist=0),dict(lock=0),dict(noise=0))]
 yield 'relock',[base(w)|dict(scenario=12,heading0=azi,jointFriction=friction) for w in weights for azi in range(0,360,30) for friction in (1,3,8,20,50)]
 yield 'perimeter',[base(w)|p|dict(liftScale=.82,dragScale=1.2) for w in weights for p in samples[:256]]
 yield 'reversal',[base(w,pr)|p|dict(scenario=16,goal=goal) for w in weights for pr,goal in [('standard',2.5),('rapid',3.5),('edge',3.5)] for p in [{}]+samples[:128]]
 yield 'chase',[base(w)|p|dict(scenario=17,chaseAccel=cap) for w in weights for cap in [0,2.7] for p in samples[:256]]
 yield 'dual',[base(w)|p|option for w in weights for option in (presets['fixed'],dict(mode=1),dict(mode=2,rotor=.112)) for p in samples[:256]]
 corners=cross(rho=[1.14,1.24],liftScale=[.9,1.1],dragScale=[.85,1.15],bodyScale=[.75,1.25],propScale=[.90,1.1],propI=[.8,1.2],inertiaScale=[.9,1.1],bearingScale=[.8,1.2],efficiency=[.71,.82])
 yield 'corners',[base(w)|dict(scenario=9,watts=watts,mismatch=1)|p for w in weights for watts in [42,52] for p in corners]
 yield 'endurance',[base(w)|dict(scenario=10,duration=300) for w in weights]
if __name__=='__main__':
 for name,jobs_list in campaign():
  if len(sys.argv)>1 and name not in sys.argv[1:]: continue
  print('starting',name,len(jobs_list),flush=True)
  result=run('eval_'+name,jobs_list)
  print('finished',name,Counter(int(r.end) for r in result),flush=True)

