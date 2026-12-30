// Replay the native reference cases in the same WASM binary that ships in the browser.
const fs=require('node:fs')
const assert=require('node:assert/strict')
const {runInNewContext}=require('node:vm')
const schemas=JSON.parse(fs.readFileSync('fields.json'))
const bytes=fs.readFileSync('engine.wasm')
const {atan2,hypot,PI}=Math
const engine=runInNewContext(fs.readFileSync('engine.js','utf8')+'\nengine',{
 atob,binary:bytes.toString('base64'),schema:schemas,atan2,hypot,PI,rad:PI/180,
 clamp:(x,lo,hi)=>Math.min(hi,Math.max(lo,x))
})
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
for(const load of [.05,.109]){
 for(const scenario of [2,4,9,10,15,18])checkTakeover(load,scenario,4800)
 checkTakeover(load,10,14800)
}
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
