// Each stick owns a single pointer and outputs a unit vector with positive Y up.
function createStick(id,aim){
 const pad=$(id)
 const knob=pad.querySelector('.knob')
 let owner=null,centerX=0,centerY=0,radius=0
 const stick={x:0,y:0,reset}
 function reset(){
  if(owner===null)return
  const pointer=owner
  owner=null
  stick.x=stick.y=0
  pad.classList.remove('engaged')
  knob.style.transform=''
  if(pad.hasPointerCapture(pointer))pad.releasePointerCapture(pointer)
 }
 function move(e){
  if(e.pointerId!==owner)return
  const x=(e.clientX-centerX)/radius,y=(centerY-e.clientY)/radius
  const length=hypot(x,y)
  const scale=clamp((length-.10)/.9,0,1)/(length||1)
  stick.x=x*scale;stick.y=y*scale
  knob.style.transform='translate('+stick.x*radius+'px,'+(-stick.y*radius)+'px)'
 }
 pad.addEventListener('pointerdown',e=>{
  if(owner!==null||e.button!==0||pad.disabled||s.end>=10)return
  e.preventDefault()
  const box=pad.getBoundingClientRect()
  if(!box.width||!beginManual())return
  if(aim){locked=true;home=false}
  owner=e.pointerId
  centerX=box.left+box.width/2
  centerY=box.top+box.height/2
  radius=box.width*.31
  pad.setPointerCapture(owner)
  pad.classList.add('engaged')
  move(e)
  refresh(true)
 })
 pad.addEventListener('pointermove',move)
 for(const event of ['pointerup','pointercancel','lostpointercapture']){
  pad.addEventListener(event,e=>{if(e.pointerId===owner)reset()})
 }
 pad.addEventListener('contextmenu',e=>e.preventDefault())
 return stick
}
const moveStick=createStick('movePad',false)
const aimStick=createStick('aimPad',true)

function releaseAim(){
 for(const [source,key] of held)if(key.startsWith('Arrow'))held.delete(source)
 aimStick.reset()
}

function releaseControls(){
 held.clear()
 moveStick.reset()
 aimStick.reset()
}
