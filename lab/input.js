function setView(id){
 field=id==='map';focus=id==='close'
 yaw=id==='top'||id==='side'?0:focus?2.73:.64
 elev=id==='top'?1.569:id==='side'?.03:focus?-.22:.57
 zoom=focus?4.35:1
 for(const b of document.querySelectorAll('[data-view]'))b.classList.toggle('on',b.dataset.view===id)
 $('viewTip').textContent=field?'Norte para cima · 28 m de altura':focus?'Módulo inferior':'Arraste para girar'
 for(const b of [$('forces'),$('minus'),$('plus')])b.disabled=field
 refresh(true)
}
function magnify(factor){
 if(!field)zoom=clamp(zoom*factor,.5,6)
 refresh(true)
}
function resize(){
 forgetLayout()
 canvasDirty=true
 if(currentTab==='voo')refresh(true)
 else if(currentTab==='ensaios')drawComparison()
}
function enlarge(value){
 releaseControls()
 document.body.classList.toggle('enlarged',value)
 $('expand').title=value?'Voltar ao modelo':'Ampliar câmera'
 $('expand').setAttribute('aria-label',$('expand').title)
 resize()
}
function tabChanged(){
 const tab=location.hash.slice(1)
 currentTab=['voo','ensaios','modelo'].includes(tab)?tab:'voo'
 for(let page of document.querySelectorAll('.page'))page.hidden=page.id!==currentTab
 for(let a of document.querySelectorAll('nav a')){
  a.classList.toggle('active',a.hash==='#'+currentTab)
  if(a.hash==='#'+currentTab)a.setAttribute('aria-current','page')
  else a.removeAttribute('aria-current')
 }
 if(currentTab!=='voo'){
  releaseControls();pausedByPage=pausedByPage||playing;playing=false
  enlarge(false)
  if(currentTab==='ensaios'){if(!studyReady)studyWeight=params.hardware?209:weight;loadStudy();centerS1()}
 }else{
  if(pausedByPage){playing=true;pausedByPage=false}
  refresh(true)
 }
 window.scrollTo(0,0)
}
function bindInput(){
 for(const button of controls){
  button.addEventListener('pointerdown',e=>{
   e.preventDefault()
   if(button.disabled)return
   button.setPointerCapture(e.pointerId)
   press(e.pointerId,button.dataset.key)
  })
  for(const type of ['pointerup','lostpointercapture','pointercancel'])button.addEventListener(type,e=>{held.delete(e.pointerId);keyStatus()})
  button.addEventListener('contextmenu',e=>e.preventDefault())
 }
 window.addEventListener('keydown',e=>{
  if(currentTab!=='voo'||document.querySelector('dialog[open]')||e.ctrlKey||e.altKey||e.metaKey)return
  if(e.code==='Escape'){enlarge(false);return}
  if(e.target.matches('select,input')&&e.code.startsWith('Arrow')&&e.target.matches(':focus-visible'))return
  if(available.has(e.code)||['Space','KeyR','KeyV','KeyL'].includes(e.code))e.preventDefault()
  if(e.repeat)return
  if(e.code==='Space')playPause()
  else if(e.code==='KeyR')resetFlight()
  else if(e.code==='KeyL')landingAction()
  else if(e.code==='KeyV'){setPerspective(!external);refresh(true)}
  else if(available.has(e.code))press(e.code,e.code)
 })
 window.addEventListener('keyup',e=>{held.delete(e.code);if(currentTab==='voo')keyStatus()})
 window.addEventListener('blur',()=>{releaseControls();if(s)keyStatus()})
 window.addEventListener('pagehide',releaseControls)
 document.addEventListener('visibilitychange',()=>{
  releaseControls()
  if(document.hidden&&playing){playing=false;refresh(true)}
 })
 for(const b of document.querySelectorAll('[data-view]'))b.onclick=()=>setView(b.dataset.view)
 $('forces').onclick=()=>{$('forces').classList.toggle('on',forces=!forces);refresh(true)}
 $('trace').onclick=()=>{$('trace').classList.toggle('on',trail=!trail);refresh(true)}
 $('minus').onclick=()=>magnify(1/1.22)
 $('plus').onclick=()=>magnify(1.22)
 $('expand').onclick=()=>enlarge(!document.body.classList.contains('enlarged'))
 $('outside').onclick=()=>{setPerspective(true);refresh(true)}
 $('onboard').onclick=()=>{setPerspective(false);refresh(true)}
 $('reference').onchange=()=>refresh(true)
 $('rate').onchange=()=>refresh(true)
 $('lock').onclick=()=>{
  releaseAim()
  const was=scenario?s.locked:locked
  if(beginManual()){locked=!was;home=false;refresh(true)}
 }
 $('north').onclick=()=>{releaseAim();if(beginManual()){home=true;locked=true;refresh(true)}}
 $('gust').onclick=()=>{if(beginManual()){gustAt=s.t;refresh(true)}}
 $('play').onclick=playPause
 $('land').onclick=landingAction
 $('reset').onclick=()=>resetFlight(false)
 $('step').onclick=()=>{
  playing=false;releaseControls()
  if(s.end||done)resetFlight()
  if(!scenario&&s.stage==='parked')startRotor()
  advance(10);refresh(true)
 }
 $('seek').oninput=e=>{
  const n=Math.round(Number(e.target.value)*1000)
  playing=false;releaseControls()
  if(ticks>n||s.end||done)resetFlight()
  advance(n-ticks);refresh(true)
 }
 $('jumpResults').onclick=()=>{studyWeight=params.hardware?209:weight;location.hash='ensaios'}
 $('vehicle').onchange=()=>{
  const id=$('vehicle').value
  const next=builds[id]?id:Number(id)
  setupFlight(next,'standard',scenario)
 }
 for(let b of document.querySelectorAll('[data-profile]'))b.onclick=()=>{
  if(custom){
   const newProfile=b.dataset.profile
   const reference=preset(weight,newProfile)
   for(const k of ['tiltMax','accel','kp','kAtt','anticipated','feed','cv','lead','cz','collectLimit','leanFF','perp','climb','spinGain','trackGain','ki','autoGains','holdKp','holdDamp','holdPosition','holdKi'])params[k]=reference[k]
   profile=newProfile;options.goal=profile==='standard'?2.5:3.5;eventName='';resetFlight()
  }else setupFlight(weight,b.dataset.profile,scenario)
 }
 $('scenario').onchange=e=>{
  airStart=e.target.value==='air'
  scenario=airStart?0:Number(e.target.value);e.target.blur()
  eventName=''
  $('quantity').value=({0:airStart?'alt':'rpm',2:'drift',3:'along',6:'vs',7:'xy',9:'along',12:'camRate',14:'drift',15:'error',16:'along',17:'xy',18:'elevation',19:'mount',20:'gap'})[scenario]||'alt'
  if(replayingGround)return setupFlight(weight,profile,scenario)
  resetFlight()
 }
 for(const sel of document.querySelectorAll('#voo select'))sel.addEventListener('change',e=>e.target.blur())
 $('help').onclick=()=>{releaseControls();playing=false;pausedByPage=false;refresh(true);$('guide').showModal()}
 $('detail').ontoggle=()=>{if($('detail').open)updateReadings()}
 document.querySelectorAll('dialog').forEach(el=>el.addEventListener('click',e=>{
  let b=el.getBoundingClientRect()
  if(e.target===el&&(e.clientX<b.x||e.clientX>b.right||e.clientY<b.y||e.clientY>b.bottom))el.close()
 }))
 let drag=null
 canvas.onpointerdown=e=>{
  if(field)return
  canvas.setPointerCapture(e.pointerId)
  drag=[e.clientX,e.clientY,yaw,elev,e.pointerId]
 }
 canvas.onpointermove=e=>{
  if(!drag||e.pointerId!==drag[4])return
  yaw=drag[2]+(e.clientX-drag[0])*.009
  elev=clamp(drag[3]+(e.clientY-drag[1])*.008,-1.48,1.57)
  canvasDirty=true;if(!playing)refresh()
 }
 canvas.onlostpointercapture=()=>drag=null
 canvas.onwheel=e=>{if(!field){e.preventDefault();magnify(Math.exp(-e.deltaY*.001))}}
 window.addEventListener('hashchange',tabChanged)
 window.addEventListener('resize',()=>{releaseControls();resize()})
 let settling=0
 const observer=new ResizeObserver(()=>{cancelAnimationFrame(settling);settling=requestAnimationFrame(resize)})
 for(const id of ['view','fpv','history','keys'])observer.observe($(id))
}
