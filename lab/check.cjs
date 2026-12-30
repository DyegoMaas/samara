// Replay the native reference cases in the same WASM binary that ships in the browser.
const fs=require('node:fs')
const schemas=JSON.parse(fs.readFileSync('fields.json'))
const bytes=fs.readFileSync('engine.wasm')
const u=new WebAssembly.Instance(new WebAssembly.Module(bytes),{env:Math}).exports
u.__wasm_call_ctors()
const params=Object.keys(schemas.Params)
const trials=Object.keys(schemas.Trial)
const metrics=Object.keys(schemas.Metrics)
const vector=(at,n)=>new Float64Array(u.memory.buffer,at,n)
const results=vector(u.metricsPtr(),metrics.length)
const files=['core','profiles','actuators','rapid','speed','power','chase','depart_valid','view']
const keys='end time acc brake camRms camMax cross dz dr stop dist finalV vExit worstLean maxHinge hoverW liftOff'.split(' ')
let peak=0,count=0,diverged=[]
function check(file,r){
 vector(u.paramsPtr(),params.length).set(params.map(k=>r[k]))
 vector(u.trialPtr(),trials.length).set(trials.map(k=>r[k]))
 u.restart()
 u.advance(60001)
 u.snapshot()
 for(let key of keys){
  const actual=results[metrics.indexOf(key)],target=r[key]
  const delta=Math.abs(actual-target)
  if(!Number.isFinite(delta)||delta>0.0001)diverged.push({file,id:r.id,key,actual,target})
  peak=Math.max(peak,delta)
 }
 count++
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
console.log({count,metrics:keys.length,peak,divergences:diverged.length})
if(diverged.length){console.log(diverged.slice(0,8));process.exitCode=1}
