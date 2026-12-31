const codeBytes=Uint8Array.from(atob(binary),c=>c.charCodeAt(0))
const wasm=new WebAssembly.Module(codeBytes)
const metricKeys=Object.keys(schema.Metrics)
function createEngine(){
 const u=new WebAssembly.Instance(wasm,{env:Math}).exports
 u.__wasm_call_ctors()
 const array=(address,length)=>new Float64Array(u.memory.buffer,address,length)
 const par=array(u.paramsPtr(),Object.keys(schema.Params).length)
 const trial=array(u.trialPtr(),Object.keys(schema.Trial).length)
 const metrics=array(u.metricsPtr(),metricKeys.length),state=array(u.statePtr(),144)
 function start(options,mission,mode='reference'){
  par.set(Object.keys(schema.Params).map(k=>options[k]??schema.Params[k]))
  trial.set(Object.keys(schema.Trial).map(k=>mission[k]??schema.Trial[k]))
  u.restart(mode==='ground'?1:mode==='air'?2:0)
 }
 function read(){
  u.snapshot()
  let i=0
  const next=()=>state[i++],vector=()=>[next(),next(),next()],basis=()=>[vector(),vector(),vector()]
  const row={t:next(),end:next(),guide:next(),duration:next(),pos:vector(),vel:vector(),avg:vector(),B:basis(),lens:basis(),
   w:vector(),q:next(),phase:next(),tilt:next(),bank:next(),aim:next(),elevation:next(),error:next(),roll:next(),reaction:next(),joint:next(),relative:next(),
   propRpm:next(),propRpm2:next(),prop:[next(),next()],flap:next(),vi:next(),lift:next(),liftMoment:next(),thrust:next(),watts:next(),total:next(),wh:next(),
   axis:next(),incline:next(),az:next(),projected:next(),upper:next(),lower:next(),arm:next(),back:next(),battery:next(),wingMass:next(),hubMass:next(),
   motorMass:next(),area:next(),propD:next(),count:next(),axles:[next(),next()],mass:next(),hoverW:next(),rpm0:next(),cone:next(),prop0:next(),
   share:next(),stall:next(),reverse:next(),command:vector(),wind:vector(),push:vector(),locked:next(),pan:next(),tilting:next(),saturation:next(),
   drive:next(),ratio:next(),flapCmd:next(),normal:vector(),desired:vector(),omega:vector(),advance:next(),limit:next(),vertical:next(),clearance:next(),hingeTorque:next(),flapRate:next(),effectiveLead:next(),
   stage:['none','parked','starting','flying','approach','braking'][next()],skid:next(),skidHeight:next(),skidAngle:next(),
   gap:next(),support:next(),compression:next(),liftOff:next(),touch:next(),impact:next(),spinTorque:next(),
   amps:next(),upperW:next(),lowerW:next(),upperWh:next(),lowerWh:next(),flowReady:!!next(),range:next(),peakFoot:next(),landings:next()}
  row.heading=atan2(-row.lens[1][0],row.lens[1][1])
  row.pitch=Math.asin(clamp(row.lens[1][2],-1,1))/rad
  row.rpm=hypot(...row.w)*30/PI
  row.xy=hypot(row.avg[0],row.avg[1])
  row.stats=Object.fromEntries(metricKeys.map((k,j)=>[k,metrics[j]]))
  return row
 }
 return {read,start,weigh:(...args)=>readScale(u,...args),advance:u.advance,drive:u.manual,manual:u.flyFree,takeoff:()=>u.gearCommand(1),land:()=>u.gearCommand(0)}
}
const engine=createEngine()
function preset(weight,profile){
 if(weight==='rs'||weight==='mt')return {...schema.Params,...builds[weight].params}
 return {...schema.Params,load:(weight-100)/1000,...selected[profile][String(weight)]}
}
function peakVelocity(row,trial){
 let a=trial.angle*rad
 return trial.scenario===6?row.avg[2]:row.avg[0]*cos(a)+row.avg[1]*sin(a)
}
function sampleRow(row,trial,previous){
 let speed=peakVelocity(row,trial)
 return {t:row.t,pos:row.pos,vs:row.avg[2],xy:row.xy,along:speed,rpm:row.rpm,prop:row.propRpm,alt:row.pos[2],heading:((360-row.heading/rad)%360),
  mount:row.tilt/rad,elevation:row.pitch,command:row.aim/rad,actuator:row.flap,hinge:row.hingeTorque,slew:row.flapRate,lean:row.incline,error:row.error,roll:row.roll,spin:row.relative,
  torque:row.drive,motor:row.watts,total:row.total,lift:row.vertical,acc:previous?(speed-previous.along)/(row.t-previous.t):0,
  x:row.pos[0],y:row.pos[1],drift:hypot(row.pos[0],row.pos[1]),camRate:row.q*30/PI,force:row.reaction,
  upperWh:row.upperWh,lowerWh:row.lowerWh,phaseCurrent:row.amps,upperW:row.upperW,lowerW:row.lowerW,foot:row.peakFoot,flow:+row.flowReady,spinTorque:row.spinTorque,gap:row.gap,support:row.support,compression:row.compression*1000}
}
