// Replay the native reference cases in the same WASM binary that ships in the browser.
const fs=require('node:fs')
const assert=require('node:assert/strict')
const {runInNewContext}=require('node:vm')
const schemas=JSON.parse(fs.readFileSync('fields.json'))
const bytes=fs.readFileSync('engine.wasm')
const {atan2,hypot,PI}=Math
const scripts=['weigh.js','engine.js'].map(file=>fs.readFileSync(file,'utf8')).join('\n')
const {engine,getScale}=runInNewContext(scripts+'\n({engine,getScale})',{
 atob,binary:bytes.toString('base64'),schema:schemas,atan2,hypot,PI,rad:PI/180,
 clamp:(x,lo,hi)=>Math.min(hi,Math.max(lo,x))
})
// The pages refuse to draw a CAD mesh larger than the painter's buffer.
const painter=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync('paint.wasm'))).exports
assert.ok(fs.statSync('parts.bin').size<=painter.modelSize(),'parts.bin exceeds the painter buffer')
assert.ok(Object.keys(JSON.parse(fs.readFileSync('parts.json'))).length<=256,'too many parts for one GPU draw in surface.js')
const files=['core','profiles','actuators','rapid','speed','power','chase','depart_valid','view']
const keys='end time acc brake camRms camMax cross dz dr stop dist finalV vExit worstLean maxHinge hoverW liftOff'.split(' ')
let peak=0,count=0,takeovers=0,diverged=[]
function check(file,r){
 engine.start(r,r)
 engine.advance(60001)
 const results=engine.read().stats
 for(let key of keys){
  const actual=results[key],target=r[key]
  const delta=Math.abs(actual-target)
  if(!Number.isFinite(delta)||delta>0.0001)diverged.push({file,id:r.id,key,actual,target})
  peak=Math.max(peak,delta)
 }
 count++
}
// Taking control cancels scripted forces without suppressing the pilot's commands.
function checkTakeover(load,scenario,ms){
 engine.start({load},{scenario,angle:90})
 engine.advance(ms)
 const before=engine.read()
 assert.equal(before.end,0)
 assert.ok(Math.abs(hypot(...before.push)-schemas.Trial.burst)<1e-9)
 engine.manual()
 engine.drive(0,1,0,0,0,1,1,1,-.5,0,0,0)
 engine.advance(1)
 const after=engine.read()
 assert.equal(after.end,0)
 assert.equal(hypot(...after.push),0,'Scripted impulse persisted after manual takeover')
 assert.equal(after.command[1],1)
 assert.equal(after.wind[0],-.5)
 engine.advance(500)
 assert.equal(hypot(...engine.read().push),0)
 takeovers++
}
function checkMovingDescent(load,speed,profile={}){
 engine.start({...profile,load},{scenario:0},'ground')
 engine.takeoff()
 engine.advance(5000)
 engine.drive(0,speed,0,0,0,1,1,1,0,0,0,1)
 engine.advance(1500)
 assert.ok(engine.read().xy>2)
 engine.drive(0,speed,-1,0,0,1,1,1,0,0,0,1)
 engine.advance(7500)
 const landing=engine.read()
 assert.equal(landing.end,0,'Descending while moving exceeded the landing envelope')
 assert.equal(landing.stage,'parked')
 assert.equal(landing.stats.landings,1)
}
function checkGround(load){
 engine.start({load},{scenario:0},'ground')
 const rest=engine.read()
 assert.equal(rest.stage,'parked')
 assert.equal(rest.rpm,0)
 assert.equal(rest.propRpm,0)
 assert.equal(rest.watts,0)
 assert.equal(rest.gap,0)
 assert.ok(Math.abs(rest.support-rest.mass*9.81)<1e-9)
 assert.ok(rest.clearance>0)
 engine.takeoff()
 engine.advance(500)
 const early=engine.read()
 assert.equal(early.stage,'starting')
 assert.ok(early.rpm>0&&early.rpm<10&&early.propRpm>1000)
 assert.ok(early.support>0&&early.gap===0)
 engine.land()
 engine.advance(3000)
 const aborted=engine.read()
 assert.equal(aborted.stage,'parked')
 assert.equal(aborted.stats.landings,0)
 engine.takeoff()
 engine.advance(4800)
 assert.equal(engine.read().stage,'flying')
 engine.drive(0,2.5,0,90,-30,1,1,1,0,0,0,0)
 engine.advance(1000)
 engine.drive(0,0,0,0,0,1,1,1,0,0,0,0)
 engine.land()
 engine.advance(6500)
 const parked=engine.read()
 assert.equal(parked.end,0)
 assert.equal(parked.stage,'parked')
 assert.equal(parked.stats.landings,1)
 assert.ok(parked.pos[1]>1&&parked.aim>1&&parked.rpm<.1)
 engine.takeoff()
 const next=engine.read()
 for(const key of ['pos','w','t','wh','aim','elevation'])assert.deepEqual(next[key],parked[key])
 engine.advance(5000)
 assert.ok(engine.read().gap>.75)
 engine.land()
 engine.advance(6000)
 assert.equal(engine.read().stats.landings,2)
 engine.start({load},{scenario:0},'air')
 engine.land()
 for(let i=0;i<600&&engine.read().stage!=='parked';i++)engine.advance(10)
 const landed=engine.read()
 assert.equal(landed.stats.landings,1)
 assert.ok(landed.rpm<.15&&landed.propRpm<.3&&Math.abs(landed.flap)<.01)
}
for(const load of [.05,.109]){
 checkGround(load)
 checkMovingDescent(load,2.5)
 for(const scenario of [2,4,9,10,15,18])checkTakeover(load,scenario,4800)
 checkTakeover(load,10,14800)
}
checkMovingDescent(.05,5,JSON.parse(fs.readFileSync('presets.json')).edge['150'])
for(const file of files){
 const lines=fs.readFileSync('runs/eval_'+file+'.csv','utf8').trimEnd().split('\n')
 const header=lines.shift().split(',')
 for(let i=0;i<lines.length;i++){
  if(!['core','profiles','power'].includes(file)&&i%Math.floor(lines.length/12)!==0)continue
  const values=lines[i].split(',')
  const row=Object.fromEntries(header.map((k,j)=>[k,+values[j]]))
  check(file,row)
 }
}
console.log({count,metrics:keys.length,peak,divergences:diverged.length,takeovers})
if(diverged.length){console.log(diverged.slice(0,8));process.exitCode=1}
const [groundFields,...groundCases]=fs.readFileSync('ground.csv','utf8').trimEnd().split('\n')
const groundKeys=groundFields.split(',')
for(const line of groundCases){
 const fields=line.split(',')
 const r=Object.fromEntries(groundKeys.map((key,i)=>[key,+fields[i]]))
 engine.start({load:(r.weight-100)/1000,imbalance:r.imbalance},{...r,scenario:20})
 engine.advance(Math.round(26/r.dt))
 const result=engine.read()
 for(const key of groundKeys.slice(groundKeys.indexOf('end'))){
  const delta=Math.abs(result.stats[key]-r[key])
  assert.ok(delta<.0001,'Circuit '+line+': '+key+' differed by '+delta)
 }
}
console.log({groundCases:groundCases.length,manualMasses:2,movingDescents:3})

const s1=JSON.parse(fs.readFileSync('../hardware/s1/records/campaign.json'))
const fieldRun={scenario:21,start:6,span:3,goal:1.5,angle:90,wind:1,pan:60,elevation:40,burst:0,returnElevation:60,skid:.11}
const plans={standard:{},calm:{wind:0},touch:{scenario:20,start:1,burst:.12},camera:{scenario:18,start:1,burst:.12},
 dark:{light:40},free_yaw:{lock:0},hover60:{scenario:1,start:1,duration:60},recover:{scenario:15,start:1,burst:.12}}
let readings=0
function checkAircraft(model){
 const hardware=JSON.parse(fs.readFileSync(model==='rs'?'s1.json':'s1-mt.json'))
 for(const [id,change] of Object.entries(plans)){
  engine.start({...hardware,...change},{...fieldRun,...change})
  engine.advance(60001)
  const row=engine.read()
  for(const [key,target] of Object.entries(s1.models[model].missions[id])){
   if(key==='status')continue
   const value=row.stats[key]
   assert.ok(Math.abs(target-value)<.0001,model+' '+id+' '+key+' '+value+' vs '+target)
   readings++
  }
  assert.ok(Math.abs(row.wh-row.upperWh-row.lowerWh)<1e-8)
  if(id==='standard'){
   assert.equal(row.stage,'parked')
   assert.ok(row.stats.floorMin>0)
   assert.ok(row.stats.moveMax<10&&row.stats.moveBlind===0)
  }
  if(id==='free_yaw')assert.ok(row.stats.moveMax>90)
  if(id==='dark')assert.ok(row.stats.moveBlind>.9)
 }
 engine.start(hardware,{...fieldRun,scenario:0},'ground')
 const parked=engine.read()
 assert.equal(parked.stage,'parked')
 assert.equal(parked.rpm+parked.propRpm,0)
 assert.ok(Math.abs(parked.mass-hardware.rotor-hardware.load)<1e-9)
 assert.ok(Math.abs(parked.support-9.81*parked.mass)<1e-6)
 engine.takeoff()
 engine.advance(500)
 const start=engine.read()
 assert.ok(start.support>0&&start.propRpm>0&&start.rpm<100)
 engine.advance(5000)
 const hover=engine.read()
 assert.ok(hover.flowReady&&hover.stage==='flying'&&hover.gap>.7)
 engine.drive(0,1.5,0,60,-35,1,1,1,0,0,0,1)
 engine.advance(1200)
 const turn=engine.read()
 assert.ok(turn.heading>1&&turn.pitch<-30&&turn.xy>.2)
 engine.drive(0,0,0,0,0,1,1,1,0,0,0,0)
 engine.advance(3000)
 engine.land()
 engine.advance(8000)
 const landing=engine.read()
 assert.equal(landing.end,0)
 assert.equal(landing.stats.landings,1)
 assert.equal(landing.stage,'parked')
 engine.takeoff()
 engine.advance(900000)
 const empty=engine.read()
 assert.equal(empty.end,9)
 assert.equal(empty.stage,'parked')
 assert.equal(empty.stats.landings,2)
 assert.ok(empty.upperWh>=.8*11.1*.65&&empty.lowerWh<.8*7.4*.45)
}
// Both builds move the battery cradle and the motor mount when a measured mass replaces the estimate.
function checkScale(id,centigrams,expected){
 const part=JSON.parse(fs.readFileSync(id==='rs'?'s1.json':'s1-mt.json'))
 const measure=query=>getScale(engine.weigh,part.hardware,query)
 const reference=measure('')
 assert.equal(measure(reference.nominal.join('-')).query,'')
 assert.equal(measure('1-2-3'),null)
 assert.equal(measure('1-2-3-4-5-0'),null)
 const scale=measure(centigrams)
 assert.ok(scale.fits)
 engine.start({...part,...scale.changes},fieldRun)
 const parked=engine.read()
 assert.ok(Math.abs(parked.mass-scale.mass)<1e-9)
 const {values}=JSON.parse(fs.readFileSync('../hardware/s1/records/dimensions'+(id==='rs'?'':'-mt')+'.json'))
 assert.ok(Math.abs(parked.axles[0]-values.motorX-scale.dx)<1e-9)
 assert.ok(Math.abs(scale.dz-scale.dx*values.motorZ/values.motorX)<1e-9&&scale.dz!==0)
 assert.ok(Math.abs(parked.battery-.061)<1e-9)
 assert.ok(Math.abs(parked.wingMass-.0315)<1e-9)
 engine.advance(20001)
 const {stats}=engine.read()
 assert.equal(stats.end,0)
 for(const [key,value] of Object.entries(expected))assert.ok(Math.abs(stats[key]-value)<.0001,key)
 const oversized=measure(centigrams.replace('-3150-','-4000-'))
 assert.equal(oversized.fits,false)
 engine.start({...part,...oversized.changes},fieldRun)
 assert.equal(engine.read().end,11)
}
for(const id of ['rs','mt'])checkAircraft(id)
checkScale('rs','2900-370-3150-6100-2000-1400',{holdSpin:450.634302,liftOff:1.942,dist:.734991755})
checkScale('mt','2520-370-3150-6100-2000-1400',{holdSpin:436.411257,liftOff:1.918,dist:.730886498})
console.log({calibratedMissions:2,oversized:2})
console.log({s1Missions:Object.keys(plans).length*2,readings,reserveLandings:2})
