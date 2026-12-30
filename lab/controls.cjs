const fs=require('node:fs')
const read=path=>JSON.parse(fs.readFileSync(path))
const schema=read('fields.json'),selected=read('presets.json')
const binary=fs.readFileSync('engine.wasm').toString('base64')
const {sin,cos,hypot,PI,atan2}=Math,rad=PI/180,clamp=(x,a,b)=>Math.min(b,Math.max(a,x))
const source=fs.readFileSync('engine.js','utf8')
const {engine,preset,sampleRow}=Function('binary','schema','selected','sin','cos','hypot','PI','atan2','rad','clamp',source+';return {engine,preset,sampleRow}')(binary,schema,selected,sin,cos,hypot,PI,atan2,rad,clamp)
// Each row sets the active keys for a duration in milliseconds.
const steps=[[800,'WD<'],[1500,'Dv'],[1300,'AS>'],[1000,'IW^'],[400,'A^'],[700,'KS>'],[1600,'W<v'],[600,'AS'],[800,'D^'],[3200,'']]
const results=[]
function simulate(mass,mode,reference,pitchDown,sample={}){
 const goal=mode==='standard'?2.5:3.5
 engine.start({...preset(mass,mode),...sample,pitchDown},{...schema.Trial,angle:90,...sample,scenario:0,goal})
 let s=engine.read(),low=0,peak=0
 for(const [duration,keys] of steps){
  const axis=(a,b)=>Number(keys.includes(a))-Number(keys.includes(b))
  const x=axis('D','A'),y=axis('W','S'),scale=goal/Math.max(1,hypot(x,y))
  for(let i=0;i<duration&&!s.end;i+=10){
   const follow=reference==='camera',a=follow?s.aim:0
   engine.drive((x*cos(a)-y*sin(a))*scale,(x*sin(a)+y*cos(a))*scale,axis('I','K'),90*axis('<','>'),45*axis('^','v'),1,1,1,0,0,0,+follow)
   engine.advance(10);s=engine.read()
   low=Math.min(low,s.tilt/rad);peak=Math.max(peak,s.xy)
  }
 }
 return {mass,mode,reference,pitchDown,end:s.end,time:s.t,low,peak,tilt:s.stats.worstLean,finalSpeed:s.xy,maxPointing:s.stats.camMax,rmsPointing:s.stats.camRms}
}
for(const mass of [150,209])for(const mode of ['standard','rapid','edge'])for(const reference of ['camera','north'])for(const pitchDown of [110,130])
 results.push(simulate(mass,mode,reference,pitchDown))

// Keep the two stops paired on identical airframes, initial conditions and key presses.
const details=[],stress=[]
for(const mode of ['rapid','standard']){
const [header,...lines]=fs.readFileSync(mode==='rapid'?'runs/eval_rapid.csv':'runs/eval_validation.csv','utf8').trim().split('\n')
const columns=header.split(',')
for(const mass of [150,209])for(const pitchDown of (mode==='rapid'?[110,130]:[130])){
 const first=mode==='rapid'?(mass===150?0:1024):(mass===150?4096:10240)
 const group=lines.slice(first,first+128).map(line=>{
  const values=line.split(',').map(Number)
  const sample=Object.fromEntries(columns.map((key,i)=>[key,values[i]]))
  if(Math.abs(sample.load*1000+100-mass)>.01||sample.goal!==(mode==='rapid'?3.5:2.5)||sample.scenario!==9)throw new Error('Unexpected flight profile')
  return {source:sample.id,...simulate(mass,mode,'camera',pitchDown,sample)}
 })
 const completed=group.filter(r=>!r.end)
 const score={mass,mode,pitchDown,count:group.length,completed:completed.length,limit:group.filter(r=>r.end===4).length,
  stable:completed.filter(r=>r.maxPointing<=2&&r.rmsPointing<=.5&&r.finalSpeed<=.1).length,maxSpeed:Math.max(...completed.map(r=>r.finalSpeed)),
  aimed:completed.filter(r=>r.maxPointing<=2&&r.rmsPointing<=.5).length,lowest:Math.min(...group.map(r=>r.low))}
 console.log(score)
 stress.push(score)
 details.push(...group)
}
}
fs.writeFileSync('clearance.json',JSON.stringify(details,null,2))
fs.writeFileSync('controls.json',JSON.stringify({steps,results,stress},null,2))
for(const r of results)if(r.reference==='camera')console.log(r.mass,r.mode,r.pitchDown,r.end,r.low.toFixed(1),r.finalSpeed.toFixed(3),r.maxPointing.toFixed(2))
