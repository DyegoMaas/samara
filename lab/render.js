const $=id=>document.getElementById(id),{sin,cos,hypot,PI,atan2,sqrt}=Math,rad=PI/180
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),add=(a,b,k=1)=>a.map((x,i)=>x+k*b[i]),mul=(a,k)=>a.map(x=>x*k),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),unit=a=>mul(a,1/(hypot(...a)||1)),cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u]
const Z=[0,0,1],zero=[0,0,0],world=(B,v)=>B.reduce((s,b,i)=>add(s,b,v[i]),zero)
const fmt=(x,d=2)=>(Math.abs(x)<.5*10**-d?0:x).toFixed(d).replace('.',',')

function chord(p,x){return p.chord*(1+p.flare*(x-.5))}
let field=false,trail=true,forces=false,yaw=.64,elev=.57,zoom=1,focus=false
const canvas=$('view'),ctx=canvas.getContext('2d')
function size(el){
 let w=el.clientWidth,h=el.clientHeight,d=Math.min(devicePixelRatio,2)
 if(el.width!==Math.round(w*d)||el.height!==Math.round(h*d)){el.width=Math.round(w*d);el.height=Math.round(h*d)}
 let c=el.getContext('2d');c.setTransform(d,0,0,d,0,0);c.clearRect(0,0,w,h);return [w,h]
}
function scene(){
 const [W,H]=size(canvas),inset=clamp((230-H)*.32,0,28)
 const scale=Math.min(W/2.05,(H-inset)/1.40)/p.R*zoom,C=[W*(focus?.5:.49),H*(focus?.58:.53)+inset*.48]

 if(field){renderField(ctx,W,H,true);return}
 const right=[cos(yaw),-sin(yaw),0],up=[sin(yaw)*sin(elev),cos(yaw)*sin(elev),cos(elev)],eye=cross(right,up)
 function proj(a){if(focus)a=add(a,s.B[2],p.lower);return [C[0]+scale*dot(a,right),C[1]-scale*dot(a,up),dot(a,eye)]}
 const hub=mul(s.B[2],p.upper),obj=a=>proj(add(hub,world(s.B,a)))
 function path(points,color,width=1,fill=false){
  ctx.beginPath();points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y))
  if(fill){ctx.closePath();ctx.fillStyle=color;ctx.fill()}
  ctx.lineWidth=width;ctx.strokeStyle=color;ctx.stroke()
 }
 const series=(n,f)=>Array.from({length:n+1},(_,i)=>f(i/n))
 let z=-Math.min(.103,s.pos[2]),[dx,dy]=s.pos
 for(let i=-24;i<=24;i++){
  let a=i*.05-dx%.05,b=i*.05-dy%.05
  path([proj([a,-1.2,z]),proj([a,1.2,z])],'#56758116')
  path([proj([-1.2,b,z]),proj([1.2,b,z])],'#56758116')
 }
 ctx.setLineDash([5,6]);path(series(120,t=>proj([p.R*cos(2*PI*t),p.R*sin(2*PI*t),0])),'#5c838c90',1.3);ctx.setLineDash([])
 if(trail&&historyData.length>1)path(historyData.slice(-220).map(d=>proj(add(d.pos,s.pos,-1))),'#7454bb',2.5)
 let shadow=proj([0,0,z]);ctx.save();ctx.translate(...shadow.slice(0,2));ctx.scale(1,Math.max(.06,sin(elev)));let r=scale*.148
 let shade=ctx.createRadialGradient(0,0,0,0,0,r);shade.addColorStop(0,'#10223130');shade.addColorStop(1,'#10223100');ctx.fillStyle=shade;ctx.fillRect(-r,-r,r*2,r*2);ctx.restore()
 let faces=[],cameraTransform=null
 function face(points,col){
  let q=points.map(cameraTransform||obj)
  faces.push([q.reduce((a,b)=>a+b[2],0)/q.length,q,col])
 }
 function lathe(x,y,z,profile,palette,alongY=false){
  function point(i,j){let [h,r]=profile[i],u=2*PI*j/20;return alongY?[x+r*cos(u),y+h,z+r*sin(u)]:[x+r*cos(u),y+r*sin(u),z+h]}
  for(let i=1;i<profile.length;i++)for(let j=0;j<20;j++){
   let f=palette[i-1],light=.78+.21*cos(2*PI*j/20+1.9)
   face([point(i-1,j),point(i-1,j+1),point(i,j+1),point(i,j)],'rgb('+f.map(k=>Math.round(k*light)).join(',')+')')
  }
 }
 let dark=[38,51,60],rim=[128,150,160],orange=[255,117,34],white=[228,235,236]
 function wing(t,u,side){
  let pitch=(p.pitch+p.twist*(.7-t)+s.flap)*rad,c=chord(p,t),y=(u-.5)*c,h=.057*c*sqrt(Math.max(0,1-(2*u-1)**2))*side
  return [.05+(p.R-.05)*t-.006*t**8*(2*u-1)**2,y*cos(pitch)-h*sin(pitch),y*sin(pitch)+h]
 }
 for(let i=0;i<36;i++)for(let j=0;j<10;j++)for(let k of [-1,1]){
  let color=i<2||i>=35||j===9?'#293e49':i===28||i===30||i===31?'#fff7e5':k<0?'#bb4a11':j===0?'#da4b0d':j===8?'#ffad52':'hsl(22 98% '+(54+j*.9)+'%)'
  face([[i,j],[i+1,j],[i+1,j+1],[i,j+1]].map(([a,b])=>wing(a/36,b/10,k)),color)
  if(j===0||j===9){let u=j?1:0;face([wing(i/36,u,1),wing((i+1)/36,u,1),wing((i+1)/36,u,-1),wing(i/36,u,-1)],'#273846')}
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
  for(let i=2;i<11;i++){
   let t=i/11
   box([x*t,y*t,0],[len*.093,.013,.011],graphite,a)
   box([x*t,y*t,.006],[len*.093,.003,.001],aluminum,a)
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
  let center=mul(s.B[2],-p.lower)
  cameraTransform=([u,v,h])=>proj(add(center,world(s.B,[u*cos(s.phase)-v*sin(s.phase),u*sin(s.phase)+v*cos(s.phase),h])))
  lathe(0,0,0,[[.009,.015],[.014,.023],[.017,.023],[.019,.020],[.02,0]],[dark,orange,rim,dark])
  for(let sign of [-1,1]){
   box([sign*.020,0,.006],[.004,.012,.026],graphite)
   box([sign*.021,0,0],[.004,.008,.008],copper)
  }
  cameraTransform=v=>proj(add(center,world(s.lens,v)))
  lathe(0,0,0,[[-.018,0],[-.015,.012],[-.006,.017],[.007,.017],[.012,.014],[.016,.011],[.017,.01],[.018,.008],[.019,0]],[dark,dark,dark,dark,rim,orange,dark,[34,158,171]],true)
  lathe(-.002,.018,.002,[[.001,.004],[.002,0]],[[126,220,230]],true)
  cameraTransform=null
 }
 faces.sort((a,b)=>a[0]-b[0]);for(let [,q,f] of faces)path(q,f,.8,true)
 function arrow(origin,v,label,color){
  let [x,y]=proj(origin),[u,b]=proj(add(origin,v)),angle=atan2(b-y,u-x)
  if(hypot(u-x,b-y)<5)return
  path([[x,y],[u,b]],color,2.5)
  path([[u,b],...[.46,-.46].map(t=>[u-10*cos(angle+t),b-10*sin(angle+t)])],color,1,true)
  ctx.font='600 12px sans-serif';let l=ctx.measureText(label).width
  let tx=clamp(u+7,5,W-l-6),ty=clamp(b+4,55,H-47)
  ctx.strokeStyle='#f5fafb';ctx.lineWidth=4;ctx.strokeText(label,tx,ty);ctx.fillStyle=color;ctx.fillText(label,tx,ty)
 }

 if(forces){
  let L=s.lift,M=s.liftMoment,k=.125/(p.m*9.81)
  if(L>.001)arrow(add(hub,s.B[0],M/L),mul(s.B[2],k*L),'Sustentação','#007b72')
  arrow(zero,[0,0,-.125],'Peso','#ab4326')
  arrow(add(hub,world(s.B,[s.arm,.06,0])),mul(s.B[1],s.thrust*k),'Empuxo','#3054ae')
  if(hypot(...s.wind)>.01)arrow(zero,mul(s.wind,.08),'Vento','#7555a0')
 }
 if(!focus){
  const cx=37,cy=H-41
  ctx.save();ctx.translate(cx,cy)
  ctx.beginPath();ctx.arc(0,0,21,0,2*PI);ctx.strokeStyle='#93aab3';ctx.stroke()
  ctx.rotate(-yaw);ctx.beginPath();ctx.moveTo(0,-14);ctx.lineTo(5,6);ctx.lineTo(0,2);ctx.lineTo(-5,6);ctx.fillStyle='#0a6c67';ctx.fill()
  ctx.rotate(yaw);ctx.font='bold 10px monospace';ctx.fillStyle='#164a51';ctx.textAlign='center'
  ctx.fillText('N',-29*sin(yaw),-29*cos(yaw)+3)
  ctx.restore()
 }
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
  polygon('#fff4d7',[x-.05,y,.005],[x+.05,y,.005],[x+.05,end,.005],[x-.05,end,.005])
 }
}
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
function renderField(g,w,h,map=false){
 const a=s.heading,origin=map?[s.pos[0],s.pos[1],30]:add(add(s.pos,s.B[2],-p.lower),s.lens[1],.017)
 origin[2]=Math.max(.01,origin[2])
 const right=map?[1,0,0]:s.lens[0]
 const forward=map?[0,0,-1]:s.lens[1]
 const up=cross(right,forward),f=Math.max(w*.64,h*.64),k=Math.min(w,h)/28
 const sky=g.createLinearGradient(0,0,0,h)
 sky.addColorStop(0,'#559ccc');sky.addColorStop(1,'#f4f0d9')
 g.fillStyle=sky;g.fillRect(0,0,w,h)
 g.fillStyle='#8aa673'
 if(map)g.fillRect(0,0,w,h)
 else{
  const edge=([x,y])=>forward[2]*f+right[2]*(x-w/2)-up[2]*(y-h/2)
  let corners=[[0,0],[w,0],[w,h],[0,h]],prev=corners.at(-1)
  g.beginPath()
  for(const current of corners){
   if((edge(prev)<0)!==(edge(current)<0))g.lineTo(...add(prev,add(current,prev,-1),edge(prev)/(edge(prev)-edge(current))))
   if(edge(current)<0)g.lineTo(...current)
   prev=current
  }
  g.closePath();g.fill()
 }
 const view=pt=>{
  let d=add(pt,origin,-1)
  return [dot(right,d),dot(up,d),dot(forward,d)]
 }
 const project=([x,y,z])=>[w/2+x*(map?k:f/z),h/2-y*(map?k:f/z)]
 const faces=[]
 for(let {color,points} of terrain){
  let q=points.map(view)
  if(!map){
   let clipped=[],prev=q.at(-1)
   for(let cur of q){
    if((prev[2]>.04)!==(cur[2]>.04))clipped.push(add(prev,add(cur,prev,-1),(.04-prev[2])/(cur[2]-prev[2])))
    if(cur[2]>.04)clipped.push(cur)
    prev=cur
   }
   q=clipped
  }
  if(q.length<3)continue
  let screen=q.map(project)
  if(screen.every(v=>v[0]<0)||screen.every(v=>v[0]>w)||screen.every(v=>v[1]<0)||screen.every(v=>v[1]>h))continue
  let depth=q.reduce((sum,v)=>sum+v[2],0)/q.length
  if(points.every(v=>v[2]<=.005))depth=200-points[0][2]
  faces.push({depth,screen,color})
 }
 faces.sort((a,b)=>b.depth-a.depth)
 for(let {screen,color} of faces){
  g.beginPath();for(let v of screen)g.lineTo(...v)
  g.closePath();g.fillStyle=g.strokeStyle=color;g.fill();g.lineWidth=.65;g.stroke()
 }
 g.save();g.translate(w/2,h/2)
 if(map){
  if(trail){
   g.lineWidth=2.6;g.strokeStyle='#ffbd6a';g.beginPath()
   for(const d of historyData)g.lineTo((d.pos[0]-origin[0])*k,-(d.pos[1]-origin[1])*k)
   g.stroke()
  }
  g.font='bold 11px monospace';g.fillStyle='white';g.textAlign='center';g.fillText('N ↑',0,71-h/2)
  if(p.payload){
   g.rotate(-a);g.beginPath();g.moveTo(0,0);g.arc(0,0,10*k,-PI/2-.663,-PI/2+.663);g.closePath()
   g.fillStyle='#fce59270';g.fill();g.strokeStyle='#fff1a9';g.stroke()
  }
  g.beginPath();g.arc(0,0,7,0,2*PI);g.fillStyle='#f65a17';g.fill();g.strokeStyle='white';g.lineWidth=2;g.stroke()
 }else{
  g.shadowColor='#102935';g.shadowBlur=3;g.fillStyle='white'
  g.fillRect(-11,-1,22,2);g.fillRect(-1,-11,2,22)
  g.font='bold 12px monospace';g.textAlign='center'
  let deg=(360-a/rad%360)%360
  g.fillText(['N','NE','L','SE','S','SO','O','NO'][Math.round(deg/45)%8]+'  '+Math.round(deg)%360+'°',0,22-h/2)
 }
 g.restore()
}
