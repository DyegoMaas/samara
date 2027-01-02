const $=id=>document.getElementById(id),{sin,cos,hypot,PI,atan2,sqrt}=Math,rad=PI/180
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x))
const add=(a,b,k=1)=>[a[0]+k*b[0],a[1]+k*b[1],a[2]+k*b[2]]
const mul=(a,k)=>[a[0]*k,a[1]*k,a[2]*k]
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
const cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u]
const Z=[0,0,1],zero=[0,0,0]
function world(B,v){
 return [
  B[0][0]*v[0]+B[1][0]*v[1]+B[2][0]*v[2],
  B[0][1]*v[0]+B[1][1]*v[1]+B[2][1]*v[2],
  B[0][2]*v[0]+B[1][2]*v[1]+B[2][2]*v[2]
 ]
}
const fmt=(x,d=2)=>(Math.abs(x)<.5*10**-d?0:x).toFixed(d).replace('.',',')

function chord(p,x){return p.chord*(1+p.flare*(x-.5))}
let field=false,trail=true,forces=false,yaw=.64,elev=.57,zoom=1,focus=false
const canvas=$('view'),sizes=new Map()
let overlap=null
// Layout is read once and kept until something resizes, so a frame never forces a reflow.
function forgetLayout(){sizes.clear();overlap=null}
function extent(el){
 if(!sizes.has(el))sizes.set(el,[el.clientWidth,el.clientHeight])
 return sizes.get(el)
}
function size(el){
 const [w,h]=extent(el),ratio=pixelRatio(),c=el.getContext('2d')
 fitCanvas(el,w,h,ratio)
 c.setTransform(ratio,0,0,ratio,0,0);c.clearRect(0,0,w,h);return [w,h]
}
// Height of the camera picture hidden behind the touch controls.
function coveredHeight(){
 overlap??=document.body.classList.contains('enlarged')?Math.max(0,$('lensArea').getBoundingClientRect().bottom-$('keys').getBoundingClientRect().top):0
 return overlap
}
function scene(){
 const [W,H]=extent(canvas)
 if(!W||!H)return
 deck.begin(W,H)
 if(field)renderField(deck,deckInk,W,H,true)
 else renderModel(W,H)
 deck.end()
}
function renderModel(W,H){
 const inset=clamp((230-H)*.32,0,28)
 const scale=Math.min(W/2.05,(H-inset)/1.40)/p.R*zoom,C=[W*(focus?.5:.49),H*(focus?.58:.53)+inset*.48]
 const right=[cos(yaw),-sin(yaw),0],up=[sin(yaw)*sin(elev),cos(yaw)*sin(elev),cos(elev)],eye=cross(right,up)
 function proj(a){if(focus)a=add(a,s.B[2],p.hardware?.087-p.upper:p.lower);return [C[0]+scale*dot(a,right),C[1]-scale*dot(a,up),dot(a,eye)]}
 const hub=hubPosition()
 let z=-s.pos[2],[dx,dy]=s.pos
 for(let i=-24;i<=24;i++){
  let a=i*.05-dx%.05,b=i*.05-dy%.05
  deck.line([proj([a,-1.2,z]),proj([a,1.2,z])],'#56758116')
  deck.line([proj([-1.2,b,z]),proj([1.2,b,z])],'#56758116')
 }
 deck.line(circle.map(([x,y])=>proj([p.R*x,p.R*y,0])),'#5c838c90',1.3,[5,6])
 if(trail&&historyData.length>1)deck.line(historyData.slice(-220).map(d=>proj(add(d.pos,s.pos,-1))),'#7454bb',2.5)
 const [sx,sy]=proj([0,0,z]),r=scale*.148
 deck.glow(sx,sy,r,r*Math.max(.06,sin(elev)),'#10223130')
 if(p.hardware){
  drawSweep(deck,proj)
  const look=focus?add(hub,s.B[2],-.087):zero
  drawAssembly(deck,{w:W,h:H,centre:C,scale,camera:jet.camera(look,right,up,mul(eye,-1))})
 }else paintAirframe(deck,proj)
 deckInk(W,H,forces?'forces'+(++inkFrame):focus?'close':'compass'+yaw,g=>{
  if(forces)drawForces(g,W,H,proj,z)
  if(!focus)drawCompass(g,H)
 })
}
const circle=Array.from({length:121},(_,i)=>[cos(i*PI/60),sin(i*PI/60)])
let inkFrame=0
function drawForces(ctx,W,H,proj,z){
 const hub=hubPosition()
 function path(points,color,width=1,fill=false){
  ctx.beginPath();points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y))
  if(fill){ctx.closePath();ctx.fillStyle=color;ctx.fill()}
  ctx.lineWidth=width;ctx.strokeStyle=color;ctx.stroke()
 }
 function arrow(origin,v,label,color){
  let [x,y]=proj(origin),[u,b]=proj(add(origin,v)),angle=atan2(b-y,u-x)
  if(hypot(u-x,b-y)<5)return
  path([[x,y],[u,b]],color,2.5)
  path([[u,b],...[.46,-.46].map(t=>[u-10*cos(angle+t),b-10*sin(angle+t)])],color,1,true)
  ctx.font='600 12px sans-serif';let l=ctx.measureText(label).width
  let tx=clamp(u+7,5,W-l-6),ty=clamp(b+4,55,H-47)
  ctx.strokeStyle='#f5fafb';ctx.lineWidth=4;ctx.strokeText(label,tx,ty);ctx.fillStyle=color;ctx.fillText(label,tx,ty)
 }

 let L=s.lift,M=s.liftMoment,k=.125/(p.m*9.81)
 if(L>.001)arrow(add(hub,s.B[0],M/L),mul(s.B[2],k*L),'Sustentação','#007b72')
 arrow(zero,[0,0,-.125],'Peso','#ab4326')
 if(s.support>.001)arrow([0,0,z],mul(Z,s.support*k),'Apoio','#306d96')
 arrow(add(hub,world(s.B,[s.axles[0],p.hardware?builds[weight].values.propY:.06,p.hardware?builds[weight].values.motorZ:0])),mul(s.B[1],s.thrust*k*(p.hardware?-1:1)),'Empuxo','#3054ae')
 if(hypot(...s.wind)>.01)arrow(zero,mul(s.wind,.08),'Vento','#7555a0')
}
function drawCompass(ctx,H){
 const cx=37,cy=H-41
 ctx.save();ctx.translate(cx,cy)
 ctx.beginPath();ctx.arc(0,0,21,0,2*PI);ctx.strokeStyle='#93aab3';ctx.lineWidth=2;ctx.stroke()
 ctx.rotate(-yaw);ctx.beginPath();ctx.moveTo(0,-14);ctx.lineTo(5,6);ctx.lineTo(0,2);ctx.lineTo(-5,6);ctx.fillStyle='#0a6c67';ctx.fill()
 ctx.rotate(yaw);ctx.font='bold 10px monospace';ctx.fillStyle='#164a51';ctx.textAlign='center'
 ctx.fillText('N',-29*sin(yaw),-29*cos(yaw)+3)
 ctx.restore()
}
let cachedList
// Pose of every CAD part around the centre of mass. Both views share it within a state.
function assemblyList(){
 if(cachedList?.state===s)return cachedList.list
 const pose=jet.motion({phase:s.phase,roll:s.bank,pitch:s.tilt,flap:s.flap*rad,prop:-s.prop[0],gear:s.skidAngle,layout:calibrated},builds[weight].values)
 const hub=hubPosition(),root=jet.origin(s.B,hub),placed=new Map()
 const list=[]
 for(const part of jet.parts(params.hardware===2)){
  if(part.frame==='legs'&&!s.skid)continue
  const local=pose(part)
  if(!placed.has(local))placed.set(local,jet.combine(root,local))
  let matrix=placed.get(local)
  if((part.code==='L2'||part.code==='L3')&&s.compression>0){
   const a=(Number(part.key.slice(-2))-1)*PI/2+s.skidAngle
   const tip=add(hub,world(s.B,[s.skid*cos(a),s.skid*sin(a),-.12]))
   const dz=Math.max(0,-s.pos[2]-tip[2])
   if(dz){
    const amount=dz/.09
    matrix=[matrix[0],matrix[1],add(matrix[2],Z,-amount),add(matrix[3],Z,-.03*amount)]
   }
  }
  list.push({part,pose:matrix,opacity:part.film?.62:1})
 }
 cachedList={state:s,list}
 return list
}
function drawAssembly(surface,view,inside=false){
 const list=assemblyList()
 surface.assembly(view,inside?list.filter(({part})=>part.frame!=='camera'):list,jet.parts(params.hardware===2))
}
let cachedModel
function hubPosition(){return add(mul(s.B[2],p.upper),s.B[0],-p.imbalance)}
function aircraft(){
 if(cachedModel?.state===s)return cachedModel
 const hub=hubPosition(),obj=v=>add(hub,world(s.B,v)),faces=[]
 let cameraTransform=null
 function face(points,col){
  faces.push({points:points.map(cameraTransform||obj),color:col})
 }
 function lathe(x,y,z,profile,palette,alongY=false){
  const count=profile.length===2?6:profile.length<=3||alongY?10:16
  function point(i,j){let [h,r]=profile[i],u=2*PI*j/count;return alongY?[x+r*cos(u),y+h,z+r*sin(u)]:[x+r*cos(u),y+r*sin(u),z+h]}
  const rings=profile.map((v,i)=>Array.from({length:count},(_,j)=>(cameraTransform||obj)(point(i,j))))
  for(let i=1;i<profile.length;i++)for(let j=0;j<count;j++){
   const f=palette[i-1],light=.78+.21*cos(2*PI*j/count+1.9),next=(j+1)%count
   const color='rgb('+f.map(k=>Math.round(k*light)).join(',')+')'
   faces.push({points:[rings[i-1][j],rings[i-1][next],rings[i][next],rings[i][j]],color})
  }
 }
 let dark=[38,51,60],rim=[128,150,160],orange=[255,117,34],white=[228,235,236]
 function wing(t,u,side){
  let pitch=(p.pitch+p.twist*(.7-t)+s.flap)*rad,c=chord(p,t),y=(u-.5)*c,h=.057*c*sqrt(Math.max(0,1-(2*u-1)**2))*side
  return [.05+(p.R-.05)*t-.006*t**8*(2*u-1)**2,y*cos(pitch)-h*sin(pitch),y*sin(pitch)+h]
 }
 const span=[0,2,5,8,11,14,16,17,18,20,23,26,28,29,30,32,34,35,36]
 const chordwise=[0,.1,.28,.5,.8,.9,1]
 for(const k of [-1,1]){
  const skin=span.map(t=>chordwise.map(u=>obj(wing(t/36,u,k))))
  for(let i=1;i<skin.length;i++)for(let j=1;j<chordwise.length;j++){
   const t=span[i-1]
   const color=t<2||t>=35||j===6?'#293e49':t===28||t===30?'#fff7e5':k<0?'#bb4a11':j===1?'#da4b0d':j===5?'#ffad52':'hsl(22 98% '+(52+j*1.5)+'%)'
   faces.push({points:[skin[i-1][j-1],skin[i][j-1],skin[i][j],skin[i-1][j]],color})
  }
 }
 for(let j=0;j<10;j++)face([wing(1,j/10,1),wing(1,(j+1)/10,1),wing(1,(j+1)/10,-1),wing(1,j/10,-1)],'#22303a')
 lathe(-.010,0,0,[[-.019,0],[-.019,.032],[-.013,.053],[-.008,.061],[-.003,.062],[.005,.062],[.013,.060],[.017,.046],[.019,0]],[dark,rim,dark,orange,dark,rim,dark,dark])
 lathe(-.012,0,0,[[.018,.044],[.023,.044],[.026,.039],[.029,.027],[.03,0]],[orange,dark,rim,dark])
 lathe(-.012,0,0,[[.03,.017],[.034,.017],[.036,0]],[dark,orange])
 for(let i=0;i<8;i++){let t=i*PI/4;lathe(-.010+.054*cos(t),.054*sin(t),0,[[.018,.0025],[.021,0]],[white])}
 function box(center,dimension,palette,angle=0){
  let v=(i,j,k)=>[center[0]+(i*dimension[0]*cos(angle)-j*dimension[1]*sin(angle))/2,center[1]+(i*dimension[0]*sin(angle)+j*dimension[1]*cos(angle))/2,center[2]+k*dimension[2]/2]
  for(let t of [-1,1]){
   face([v(-1,-1,t),v(1,-1,t),v(1,1,t),v(-1,1,t)],palette[t===1?0:1])
   face([v(t,-1,-1),v(t,1,-1),v(t,1,1),v(t,-1,1)],palette[1])
   face([v(-1,t,-1),v(1,t,-1),v(1,t,1),v(-1,t,1)],palette[2])
  }
 }
 const graphite=['#455965','#152b38','#263e49'],aluminum=['#dae5e4','#819496','#536873'],copper=['#ffb269','#bf440d','#ec6821']
 for(let sign of [-1,1]){
  let x=-s.back,y=p.spread*sign,len=hypot(y,x),a=atan2(y,x)
  for(let i=0;i<4;i++){
   let t=.25+(i+.5)*.18
   box([x*t,y*t,0],[len*.181,.013,.011],graphite,a)
   box([x*t,y*t,.006],[len*.181,.003,.001],aluminum,a)
  }
  box([x,y,.001],[.057,.031,.027],graphite)
  box([x,y,.0145],[.053,.029,.002],aluminum)
  for(let side of [-1,1])box([x+side*.015,y,.002],[.006,.032,.03],side<0?copper:graphite)
  box([x,y,.016],[.011,.016,.002],graphite)
 }
 for(let i=0;i<s.count;i++){
  let a=s.axles[i],y=chord(p,(a-.05)/(p.R-.05))*.5
  let angle=s.prop[i],rp=s.propD/2
  box([a,y*.45,.001],[.018,y*1.55,.02],graphite)
  lathe(a,y,0,[[-.018,0],[-.014,.014],[.008,.014],[.011,.014],[.017,.01],[.024,.004],[.032,0]],[dark,dark,orange,rim,dark,orange],true)
  for(let sign of [-1,1]){
   let prop=(r,w)=>[a+sign*(r*cos(angle)-w*sin(angle)),y+.022,sign*(r*sin(angle)+w*cos(angle))]
   face([prop(0,-.003),prop(rp*.70,-.006),prop(rp,-.003),prop(rp,.001),prop(rp*.62,.005),prop(0,.003)],'#182932')
   face([prop(rp*.80,-.004),prop(rp*.93,-.003),prop(rp*.93,.0015),prop(rp*.80,.0025)],'#fb9e52')
  }
 }
 if(p.payload){
  lathe(0,0,0,[[-p.gap+.013,.007],[-.022,.007],[-.019,.013]],[rim,orange])
  let center=add(hub,s.B[2],-p.gap)
  cameraTransform=([u,v,h])=>add(center,world(s.B,[u*cos(s.phase)-v*sin(s.phase),u*sin(s.phase)+v*cos(s.phase),h]))
  lathe(0,0,0,[[.009,.015],[.014,.023],[.017,.023],[.019,.020],[.02,0]],[dark,orange,rim,dark])
  for(let sign of [-1,1]){
   box([sign*.020,0,.006],[.004,.012,.026],graphite)
   box([sign*.021,0,0],[.004,.008,.008],copper)
  }
  cameraTransform=v=>add(center,world(s.lens,v))
  lathe(0,0,0,[[-.018,0],[-.015,.012],[-.006,.017],[.007,.017],[.012,.014],[.016,.011],[.017,.01],[.018,.008],[.019,0]],[dark,dark,dark,dark,rim,orange,dark,[34,158,171]],true)
  lathe(-.002,.018,.002,[[.001,.004],[.002,0]],[[126,220,230]],true)
  cameraTransform=null
 }
 if(s.skid)lathe(0,0,0,[[-.029,.008],[-.027,.022],[-.023,.022],[-.021,.016],[-.019,.016]],[rim,dark,orange,rim])
 const gear=s.skid?landingGear(hub):[]
 cachedModel={state:s,faces:faces.concat(gear),gear}
 return cachedModel
}
// The collar counter-rotates in the wing frame. Only the compressed tread meets the ground.
function landingGear(hub){
 const faces=[],radius=s.skid,drop=s.skidHeight+p.upper
 const addFace=(points,color)=>faces.push({points,color})
 function point(a,r,z,side=0){
  a+=s.skidAngle
  return add(hub,world(s.B,[r*cos(a)-side*sin(a),r*sin(a)+side*cos(a),z]))
 }
 function foot(a,r,z,side=0){
  const pad=point(a,radius,-drop)
  return add(point(a,r,-drop+z,side),Z,Math.max(0,-s.pos[2]-pad[2]))
 }
 const section=[[.002,0],[.0035,.003],[.003,.008],[0,.010],[-.003,.008],[-.0035,.003],[-.002,0]]
 const rubber=['#12242d','#203842','#627882','#8aa0a6','#243943','#101f29','#223337']
 const rim=Array.from({length:32},(_,i)=>section.map(([r,z])=>foot(i*PI/16,radius+r,z)))
 for(let i=0;i<rim.length;i++){
  const next=(i+1)%rim.length
  for(let j=0;j<section.length;j++){
   const k=(j+1)%section.length
   const band=i%8===0&&j>=1&&j<=4
   addFace([rim[i][j],rim[next][j],rim[next][k],rim[i][k]],band?'#ff8037':rubber[j])
  }
 }
 for(let j=0;j<4;j++){
  const a=PI/4+j*PI/2
  function brace(t,k){
   const angle=k*PI/2+PI/4,u=cos(angle)*.005,v=sin(angle)*.006
   const start=point(a,.017+u,-.024,v),end=foot(a,radius+u,.007,v)
   return add(start,add(end,start,-1),t)
  }
  for(const [from,to,paint] of [[0,.78,['#233a47','#5f7880','#284452','#142938']],[.78,.9,['#da4e16','#ffa14c','#fb7023','#ad3d0f']],[.9,1,rubber]]){
   for(let i=0;i<4;i++)addFace([brace(from,i),brace(to,i),brace(to,i+1),brace(from,i+1)],paint[i])
  }
 }
 return faces
}
// Show the last few milliseconds of rotation in the wing plane, even when frames are sparse.
function drawSweep(surface,proj){
 const sweep=s.w[2]*.016*Math.min(1,Number($('rate').value))
 if(!trail||Math.abs(sweep)<.12)return
 const hub=hubPosition()
 const point=(angle,r)=>proj(add(hub,world(s.B,[r*cos(angle),r*sin(angle),0])))
 const outer=p.R*.995,inner=p.R*.87
 for(let i=0;i<16;i++){
  const a=-sweep*(1-i/16),b=-sweep*(1-(i+1)/16)
  surface.polygon([point(a,outer),point(b,outer),point(b,inner),point(a,inner)],'rgba(246,114,34,'+((i+1)*.019).toFixed(3)+')')
 }
}
function paintAirframe(surface,proj){
 drawSweep(surface,proj)
 const faces=aircraft().faces.map(({points,color})=>{
  const q=points.map(proj)
  let depth=0
  for(const point of q)depth+=point[2]
  return {depth:depth/q.length,q,color}
 })
 faces.sort((a,b)=>a.depth-b.depth)
 for(const {q,color} of faces)surface.polygon(q,color)
}
const terrain=[]
function polygon(color,...points){terrain.push({color,points})}
function block(x,y,z,w,d,h,paint){
 const ring=t=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([i,j])=>[x+i*w/2,y+j*d/2,t])
 let base=ring(z),roof=ring(z+h)
 for(let i=0;i<4;i++){
  let j=(i+1)%4
  polygon(paint[i%2],base[i],base[j],roof[j],roof[i])
 }
 polygon(paint[2],...roof)
}
const ivory=['#f4e8cf','#c6bfab','#fff6de'],red=['#d94628','#a32d21','#ff7740'],steel=['#365367','#24384a','#53738a']
function cone(x,y,z,r,h,colors,n=8){
 function point(i){return [x+r*cos(i*2*PI/n),y+r*sin(i*2*PI/n),z]}
 for(let i=0;i<n;i++)polygon(colors[i%colors.length],point(i),point(i+1),[x,y,z+h])
}
for(let i=0;i<32;i++){
 let a=i*2*PI/32
 cone(54*cos(a),54*sin(a),-1,13,6+7*sin(i*12)**2,['#829eab','#a7bdc4','#91adb7'])
 let x=(18+i%5)*cos(a),y=(18+i%5)*sin(a)
 if(Math.abs(x)<3.2)continue
 block(x,y,0,.28,.28,1,steel)
 for(let k=0;k<2;k++)cone(x,y,.55+k,1.25-k*.35,2+i%3*.45,['#286053','#387960','#4a8765'])
}
for(let i=-10;i<=10;i++){
 let y=i*2
 polygon('#52626a',[-2,y,0],[2,y,0],[2,y+2,0],[-2,y+2,0])
 for(let x of [-1.83,0,1.83]){
  let end=y+(x?2:1)
  if(x||y)polygon('#fff4d7',[x-.05,y,.003],[x+.05,y,.003],[x+.05,end,.003],[x-.05,end,.003])
 }
}
function padCircle(radius,height,steps=48){
 return Array.from({length:steps},(_,i)=>[radius*cos(2*PI*i/steps),radius*sin(2*PI*i/steps),height])
}
polygon('#374f5b',...padCircle(.53,.001))
polygon('#e8f3e9',...padCircle(.50,.002))
polygon('#294351',...padCircle(.483,.003))
for(let i=0;i<12;i++){
 const angle=i*PI/6
 const mark=(r,w)=>[r*cos(angle)-w*sin(angle),r*sin(angle)+w*cos(angle),.004]
 const width=i%3?.005:.013
 polygon(i%3?'#91adb1':'#ffac60',mark(.395,width),mark(.457,width),mark(.457,-width),mark(.395,-width))
}
polygon('#a9c3c4',...padCircle(.150,.004))
polygon('#36545e',...padCircle(.143,.005))
for(let [x,y] of [[-5,9],[6,-10]]){
 block(x,y,0,5,4,2.6,ivory)
 block(x,y,2.6,5.4,4.4,.24,red)
 for(let side of [-1,1]){
  block(x,y+side*2.02,0,3.5,.06,2,steel)
  for(let j=-1;j<=1;j++)block(x+j,y+side*2.07,1.45,.84,.05,.38,['#8ec6ce','#6e979a','#91bfca'])
 }
}
for(let i=0;i<6;i++)block(4,8,i*.82,1.2,1.2,.82,i%2?ivory:red)
block(4,8,4.92,2,2,1,steel)
block(4,8,5.92,2.3,2.3,.2,red)
block(4,8,6.12,.07,.07,1.1,steel)
for(let i=0;i<5;i++)block(-7,-4+i*1.55,0,2,1.4,1+i%2,[red,steel,ivory][i%3])
for(let i=0;i<8;i++){
 let a=(i+.5)*PI/4,x=7.2*cos(a),y=7.2*sin(a)
 block(x,y,0,.13,.13,1.45,ivory)
 block(x,y,1.45,.42,.42,.42,i%2?steel:red)
}
function fieldCamera(w,h,map,outside){
 const f=Math.max(w,h)*(outside?.70:.64)
 if(map)return {a:s.heading,origin:[s.pos[0],s.pos[1],30],right:[1,0,0],forward:[0,0,-1],f:Math.min(w,h)/28}
 if(!outside){
  const center=add(add(s.pos,hubPosition()),s.B[2],p.hardware?-.087:-p.gap)
  const origin=add(center,s.lens[1],p.hardware?.0075:.019)
  origin[2]=Math.max(.01,origin[2])
  return {a:s.heading,origin,right:s.lens[0],forward:s.lens[1],f}
 }
 const a=p.payload&&($('reference').value==='camera'||scenario===19)?s.aim:0
 const right=[cos(a),sin(a),0],front=[-sin(a),cos(a),0]
 const overlay=coveredHeight()
 const availableHeight=h-overlay
 const scale=Math.min(w*.35,availableHeight*.86)/p.R
 const down=Math.atan(((.21+.14*clamp(s.pos[2],0,1))*availableHeight+overlay*.5)/f)
 const forward=add(mul(front,cos(down)),Z,-sin(down))
 const origin=add(add(s.pos,forward,-f/scale),cross(right,forward),(availableHeight*.57-h*.5)/scale)
 return {a,origin,right,forward,f}
}
let cachedMarks
// Fixed ground features give a speed cue even with the camera aimed below the horizon.
function floorMarks(origin){
 const x0=Math.floor(origin[0]),y0=Math.floor(origin[1])
 if(cachedMarks?.x0===x0&&cachedMarks.y0===y0)return cachedMarks.faces
 const faces=[],mark=(color,points)=>faces.push({color,points})
 const sample=(u,v)=>{const x=Math.sin(u*92.014+v*328.236)*4271.4;return x-Math.floor(x)}
 for(let i=x0-6;i<=x0+6;i++)for(let j=y0-6;j<=y0+6;j++){
  if((i-x0)**2+(j-y0)**2>36)continue
  const gravel=sample(i,j)
  if(i>=-2&&i<2&&j>=-20&&j<22){
   if(!i&&!j||i===-1&&!j)continue
   const x=i+.18+.66*gravel,y=j+.08+.82*sample(j,i)
   if(x*x+y*y>.35)mark('#65737a',[[x,y,.001],[x+.075,y,.001],[x+.045,y+.02,.001],[x-.01,y+.025,.001]])
  }else{
   const x=i+.16+.62*gravel,y=j+.19+.6*sample(j,i)
   const a=.08+.12*sample(i+7,j-5),b=a*.46
   mark('#829e6c',[[x+.04,y+.14,0],[x+.18,y+.1,0],[x+.09,y+.19,0]])
   mark(gravel<.5?'#789765':'#99b27d',[[x-a,y,.001],[x-.4*a,y-b,.001],[x+a,y-.2*b,.001],[x+.7*a,y+b,.001]])
  }
 }
 cachedMarks={x0,y0,faces}
 return faces
}
const noMarks=[]
function renderField(surface,ink,w,h,map=false,outside=false){
 const {a,origin,right,forward,f}=fieldCamera(w,h,map,outside),up=cross(right,forward)
 const camera={w,h,origin,right,up,forward,scale:f,flat:map}
 surface.sky(camera)
 surface.ground(camera,!map&&p.hardware?floorMarks(origin):noMarks)
 if(outside){
  const ground=[s.pos[0],s.pos[1],.001],fade=clamp(1-s.pos[2]/1.8,0,1)
  const shadow=(strength,points)=>{
   const face=castPolygon(camera,points)
   if(face)surface.polygon(face.screen,'rgba(6,22,29,'+(strength*fade).toFixed(3)+')')
  }
  if(fade){
   shadow(.45,padCircle(.108,.001,20).map(v=>add(ground,v)))
   shadow(.31,[[0,-.029],[p.R,-chord(p,1)/2],[p.R,chord(p,1)/2],[0,.029]].map(([x,y])=>{
    const v=add(ground,world(s.B,[x,y,0]))
    return [v[0],v[1],0]
   }))
  }
 }
 surface.blocks(camera)
 if(!map&&p.hardware){
  drawAssembly(surface,{w,h,scale:f,near:.0025,camera:jet.camera(add(origin,s.pos,-1),right,up,forward)},!outside)
 }else if(outside)paintAirframe(surface,v=>{
  const d=add(add(s.pos,origin,-1),v),depth=dot(forward,d)
  return [w/2+dot(right,d)*f/depth,h/2-dot(up,d)*f/depth,-depth]
 })
 else if(!map&&s.skid){
  aircraft().gear.map(face=>({...castPolygon(camera,face.points.map(v=>add(s.pos,v)),.003),color:face.color}))
   .filter(face=>face.screen).sort((a,b)=>b.depth-a.depth).forEach(face=>surface.polygon(face.screen,face.color))
 }
 const degrees=Math.round((360-a/rad%360)%360)
 if(map)ink(w,h,'map'+(++inkFrame),g=>drawMap(g,w,h,a,f,origin))
 else ink(w,h,(outside?'chase':'lens')+degrees,g=>drawSight(g,w,h,degrees,!outside))
}
function drawMap(g,w,h,a,k,origin){
 g.save();g.translate(w/2,h/2)
 if(trail){
  let x=Infinity,y=Infinity
  g.lineWidth=2.6;g.strokeStyle='#ffbd6a';g.beginPath()
  for(const {pos} of historyData){
   const u=(pos[0]-origin[0])*k,v=-(pos[1]-origin[1])*k
   if(Math.abs(u-x)+Math.abs(v-y)<.5)continue
   g.lineTo(u,v);x=u;y=v
  }
  g.lineTo(0,0);g.stroke()
 }
 g.font='bold 11px monospace';g.fillStyle='white';g.textAlign='center';g.fillText('N ↑',0,71-h/2)
 if(p.payload){
  g.rotate(-a);g.beginPath();g.moveTo(0,0);g.arc(0,0,10*k,-PI/2-.663,-PI/2+.663);g.closePath()
  g.fillStyle='#fce59270';g.fill();g.strokeStyle='#fff1a9';g.stroke()
 }
 g.beginPath();g.arc(0,0,7,0,2*PI);g.fillStyle='#f65a17';g.fill();g.strokeStyle='white';g.lineWidth=2;g.stroke()
 g.restore()
}
function drawSight(g,w,h,degrees,crosshair){
 g.save();g.translate(w/2,h/2)
 g.shadowColor='#102935';g.shadowBlur=3;g.fillStyle='white'
 if(crosshair){g.fillRect(-11,-1,22,2);g.fillRect(-1,-11,2,22)}
 g.font='bold 12px monospace';g.textAlign='center'
 g.fillText(['N','NE','L','SE','S','SO','O','NO'][Math.round(degrees/45)%8]+'  '+degrees%360+'°',0,22-h/2)
 g.restore()
}
function chaseView(){
 const [w,h]=extent($('fpv'))
 if(!w||!h)return
 lens.begin(w,h);renderField(lens,lensInk,w,h,false,external);lens.end()
}
const deck=makeSurface(canvas,jet,terrain),lens=makeSurface($('fpv'),jet,terrain)
const deckInk=makeInk($('viewInk')),lensInk=makeInk($('fpvInk'))
deck.onrestore=lens.onrestore=()=>resize()
