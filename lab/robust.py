from study import *
from collections import Counter
space=dict(rho=(1.14,1.24),liftScale=(.90,1.1),dragScale=(.85,1.15),bodyScale=(.75,1.25),propScale=(.90,1.10),propI=(.80,1.20),inertiaScale=(.9,1.1),bearingScale=(.8,1.2),efficiency=(.71,.82),motorMs=(16,50),servoMs=(7,13),slew=(420,750),delay=[1,2,3,4],phaseBias=(-5,5),noise=(.5,2.5),navDelay=(0,20),sensorBias=(-.01,.01),jointFriction=(1,8),imbalance=(-.0015,.0015),heading0=(-180,180),angle=(-180,180),lean0=(-5,5),rpmBias=(-.04,.04),elevation=(20,70),pan=(60,120),seed=(30,8000),hingeTorque=(68,110),freeRpm=(1580,2220),hingeMass=(.9,1.1),hingeOffset=(.015,.055))
def jobs(n,seed=3456):
 return [dict(mismatch=1,scenario=9,goal=2.5)|x for x in sobol(n,space,seed)]
def test(r):
 if r.end:return 'end'+str(int(r.end))
 if r.scenario in [5,13]:
  if r.liftOff<0:return 'end6'
  if r.finalZ>.1 or r.finalDr>.05 or r.finalV>.1:return 'position'
  return 'ok'
 if r.scenario not in [2,3,4,9,10,18]:return 'outside_protocol'
 if r.margin<.15:return 'power'
 if r.dz>.15:return 'dz'
 if r.worstLean>45:return 'lean'
 if r.camRms>.5 or r.camMax>2:return 'cam'
 if r.finalV>.1:return 'finalV'
 if r.scenario in [2,4,10]:
  if r.dz>.1:return 'height'
  if r.dr>.25 or r.finalDr>.05:return 'position'
 else:
  if abs(r.vExit-r.goal)>.1*r.goal or abs(r.vCruise-r.goal)>.1*r.goal:return 'speed'
  if r.stop<0 or r.stop>1.6:return 'stop'
  if r.cross>.25:return 'cross'
 return 'ok'
def stats(rows):
 from numpy import percentile
 print(len(rows),Counter(map(test,rows)).most_common())
 good=[r for r in rows if not r.end]
 if len(good):
  for k in 'dz cross vExit acc brake stop dist dr camRms camMax finalV worstLean'.split():
   print(k,percentile([getattr(r,k) for r in good],[5,50,95,100]).round(3))
