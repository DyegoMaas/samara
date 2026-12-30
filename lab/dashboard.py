"""Extract the reproducible flight summaries served inside the local HTML."""
from protocol import grids,weights
from robust import test
from study import *
from collections import Counter
import json
from numpy import percentile

def compact(v):
 return round(float(v),6)
def fields(row,keys):
 return {k:compact(getattr(row,k)) for k in keys.split()}
def flight(r):
 return dict(**fields(r,'id scenario weight goal angle end time hoverW rpm cone meanW margin peakW dz dr cross finalDr finalV camRms camMax rollRms sat flapSat yawPeak vExit acc brake stop dist time90 maxVZ overshoot tip propMean rpmProp extrap recovery worstLean battery armBack maxHinge maxSlew minClearance steadyError steadyPeak spinMax revZero revDist rev90 revExit revBrake revStop rmsR rmsZ camTail rollTail camSpin rollMax camSat forceMax'),verdict=test(r))
def stats(rows):
 return dict(n=len(rows),ok=sum(test(x)=='ok' for x in rows),reject=Counter(test(x) for x in rows if test(x)!='ok'),p95={key:compact(percentile([getattr(x,key) for x in rows],95)) for key in ['dr','dz','cross','stop','dist','acc','brake','camRms','camMax']},landed=sum(x.end==1 for x in rows),lost=sum(bool(x.end) for x in rows))
def read_eval(name):
 return read('eval_'+name)
def group(rows,n):
 return [rows[i:i+n] for i in range(0,len(rows),n)]
def captures(row):
 known=json.loads((root/'fields.json').read_text())
 return {k:getattr(row,k) for k in list(known['Params'])+list(known['Trial']) if hasattr(row,k)}
def single_axis():
 records=iter(group(read_eval("geometry"),3));mapping={}
 for k,values in grids().items():
  report={}
  for w in ([150] if k=='load' else weights):
   result=[]
   for v in values:
    rows=next(records)
    reason=next((test(r) for r in rows if test(r)!='ok'),'ok')
    result.append([v,reason])
   report[w]=result
  mapping[k]=report
 return mapping
def make():
 report={'core':[flight(r) for r in read_eval('core')]}
 report['grid']=single_axis()
 report['payload']=[[int(a[0].weight),sum(test(r)=='ok' for r in a)] for a in group(read_eval('payload'),64)]
 report['props']=[flight(r)|fields(r,'mode prop watts') for r in read_eval('propulsion') if r.scenario==3 and r.watts==52 and (r.mode==1 or r.prop==0)]
 report['endur']=[flight(r) for r in read_eval('endurance')]
 report['camera']=[flight(r)|fields(r,'rollFirst pan elevation yawTorque') for r in read_eval('camera') if r.yawTorque in [22,38] and r.elevation in (45,75) and r.pan in (90,180)]
 report['profiles']=[flight(r)|fields(r,'tiltMax') for r in read_eval('profiles')]
 report['vMax']=[]
 report['speedGrid']=[]
 for batch in group(read_eval('speed'),200):
  targets=group(batch,8)
  samples=[]
  for rows in targets:
   failed=[r for r in rows if test(r)!='ok']
   example=failed[0] if failed else max(rows,key=lambda r:r.stop)
   samples.append(fields(example,'angle heading0 goal vExit stop cross dz acc brake dist')|dict(reason=test(example),ok=len(rows)-len(failed)))
  report['speedGrid'].append(samples)
  good=[rows for rows in targets if all(test(r)=='ok' for r in rows)]
  pool=[r for items in good for r in items]
  report['vMax'].append({'speed':max(r.goal for r in pool),'acc':compact(max(r.acc for r in pool)),'brake':compact(max(r.brake for r in pool)),'passed':len(good)})
 report['power']=[flight(r)|fields(r,'watts tiltMax') for r in read_eval('power') if r.watts in [8,12,18,24,30,36,42,52,65]]
 report['wing']=[[a[0].weight,round(a[0].radius*1000),round(a[0].chord*1000),next((test(r) for r in a if test(r)!='ok'),'ok')] for a in group(read_eval('wing'),3)]
 valid=read_eval('validation')
 rapid=read_eval('rapid')
 report['v2']=[stats(a) for a in group(valid,len(valid)//6)]
 report['sport']=[stats(a) for a in group(rapid,len(rapid)//4)]
 report['perimeter']=[stats(a) for a in group(read_eval('perimeter'),256)]
 hardware=read_eval('actuators')
 def actuator(hinge,rpm):
  return next(x for x in hardware if x.scenario==9 and x.weight==209 and x.hingeTorque==hinge and x.freeRpm==rpm)
 failures=[actuator(8,1900),actuator(90,700),max((r for r in rapid if r.weight==209 and r.tiltMax>35),key=lambda r:r.cross)]
 report['falls']=[captures(r) for r in failures]
 report['failData']=[flight(r) for r in failures]
 report['corners']=[dict(stats(a),minMargin=min(x.margin for x in a),maxHover=max(x.hoverW for x in a)) for a in group(read_eval('corners'),512)]
 report['dual']=[stats(a) for a in group(read_eval('dual'),256)]
 report['chase']=[dict(n=len(a),lost=sum(bool(r.end) for r in a),ok=sum(not r.end and r.camMax<=2 and r.camRms<=.5 and r.dz<=.15 and r.finalV<=.1 for r in a),maxCam=max(x.camMax for x in a),maxHeight=max(x.dz for x in a)) for a in group(read_eval('chase'),256)]
 report['free']=[dict(n=len(a),recovered=sum(x.recovery>=0 and not x.end for x in a),slowest=max(x.recovery for x in a),p95=compact(percentile([x.recovery for x in a],95)),maxHeight=max(x.dz for x in a)) for a in group(read_eval('long_camera'),256)]
 report['reversal']=[flight(a[0]) for a in group(read_eval('reversal'),129)]
 report['worst']=[{k:compact(max(getattr(x,k) for x in a)) for k in ['dr','dz','finalV','camRms','camMax','stop','spinMax','yawPeak','maxHinge','maxSlew','cross','rpmProp','hoverW']} for a in group(valid,2048)]
 report['minutes']=[stats(a) for a in group(read_eval('minutes'),256)]
 report['built']=[stats(a) for a in group(read_eval('build'),1024)]
 report['departures']=[]
 for name,n in [('depart',256),('depart_valid',512)]:
  for rows in group(read_eval(name),n):
   report['departures'].append(dict(n=len(rows),release=sum(x.liftOff>0 for x in rows),ok=sum(x.liftOff>0 and not x.end and x.finalZ<=.1 and x.finalDr<=.05 and x.finalV<=.1 for x in rows),maxTime=max(x.liftOff for x in rows),maxCam=max(x.camMax for x in rows)))
 report['sweeps']=[dict(nominal=flight(a[0]),pan=a[0].pan,data=stats(a[1:]),maxCam=max(x.camMax for x in a[1:])) for a in group(read_eval('view'),129)]
 report['verify']=[]
 for subset in group(read_eval('checks'),12):
  def point(time,n):return next(x for x in subset if x.dt==time and x.sections==n)
  a,b=point(.001,24),point(.00025,64)
  report['verify'].append({k:compact(abs(getattr(a,k)-getattr(b,k))) for k in ['acc','brake','stop','dist','camRms','camMax','dz','dr']})
 report['relock']=[flight(r) for r in read_eval('relock') if r.heading0==0 and r.jointFriction==3]
 count={}
 for file in sorted(runs.glob('eval_*.csv')):
  with file.open() as f: count[file.stem[5:]]=sum(1 for line in f)-1
 report['counts']=count
 (root/'report.json').write_text(json.dumps(report,separators=(',',':'),ensure_ascii=False))
 print('points',sum(count.values()),'bytes',len((root/'report.json').read_bytes()))
if __name__=='__main__': make()
