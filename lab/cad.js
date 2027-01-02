// Use the indexed CAD meshes in metres in both the flight view and the assembly inspector.
function makeCad(catalog,encoded,painter){
 const decode=text=>Uint8Array.from(atob(text),c=>c.charCodeAt(0))
 const raster=new WebAssembly.Instance(new WebAssembly.Module(decode(painter))).exports
 const bytes=decode(encoded)
 if(bytes.length>raster.modelSize())throw Error('Malha maior que a área de desenho.')
 const memory=raster.memory.buffer
 new Uint8Array(memory,raster.modelPtr(),bytes.length).set(bytes)
 const matrix=new Float32Array(memory,raster.posePtr(),12)
 const X=[1,0,0],Y=[0,1,0],Z=[0,0,1],O=[0,0,0]
 const add=(a,b,s=1)=>[a[0]+s*b[0],a[1]+s*b[1],a[2]+s*b[2]]
 const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
 const mm=v=>v.map(x=>x/1000)
 const color=hex=>[0,2,4].map(i=>parseInt(hex.slice(i,i+2),16)/255)
 const translate=(v=O)=>[X,Y,Z,v]
 const linear=(m,p)=>add(add(add(O,m[0],p[0]),m[1],p[1]),m[2],p[2])
 const apply=(m,p)=>add(linear(m,p),m[3])
 const combine=(a,b)=>[linear(a,b[0]),linear(a,b[1]),linear(a,b[2]),apply(a,b[3])]
 const origin=(basis,v)=>[...basis,v]
 function rotation(i,t,center=O){
  const c=Math.cos(t),s=Math.sin(t)
  const basis=i===0?[X,[0,c,s],[0,-s,c]]:i===1?[[c,0,-s],Y,[s,0,c]]:[[c,s,0],[-s,c,0],Z]
  return origin(basis,add(center,linear(basis,center),-1))
 }
 function camera(position,right,up,forward){
  const matrix=[0,1,2].map(i=>[right[i],up[i],forward[i]])
  return origin(matrix,[right,up,forward].map(v=>-dot(position,v)))
 }
 function prepare(mt){
  return Object.entries(catalog).map(([key,raw])=>{
   const item=mt?{...raw,...raw.mt}:raw
   const film=/^A0[45]$/.test(item.code)
   const tint=film?'f9e5b3':item.code==='H1'?'22405a':item.color
   return {...item,key,film,tint:color(tint),base:mm(item.shape.origin),mesh:item.shape}
  }).sort((a,b)=>Number(a.film)-Number(b.film))
 }
 const sets=[prepare(false),prepare(true)]
 const parts=mt=>sets[+!!mt]
 const clamp=(x,a,b)=>Math.min(b,Math.max(a,x))
 const surface=document.createElement('canvas')
 const context=surface.getContext('2d')
 // Paint the list into the software frame. Returns its size and address, or null when it does not fit.
 function rasterize(view,list,ratio,keyed=false){
  const w=Math.max(1,Math.floor(view.w*ratio)),h=Math.max(1,Math.floor(view.h*ratio))
  const [cx,cy]=view.centre||[view.w/2,view.h/2]
  const ptr=raster.beginFrame(w,h,cx*ratio,cy*ratio,view.scale*ratio,view.near||0)
  if(!ptr)return null
  for(const [i,{part,pose,opacity,highlight}] of list.entries()){
   const transform=combine(view.camera,pose)
   const {offset,count,indices}=part.mesh
   for(let axis=0;axis<3;axis++)matrix.set(transform[axis],3*axis)
   matrix.set(apply(transform,part.base),9)
   raster.part(offset,count,indices,...(highlight?[1,.48,.1]:part.tint),opacity,part.film&&!highlight?1:0,keyed?i+1:0)
  }
  return {w,h,ptr}
 }
 // Frame pixels per CSS pixel. Small parts need the extra detail to be seen and to be picked.
 const density=view=>Math.min(clamp(window.devicePixelRatio||1,1.6,2),Math.sqrt(raster.capacity()/(view.w*view.h)))
 // Software drawing for browsers without WebGL 2.
 function draw(ctx,view,list){
  if(!view.w||!view.h||!list.length)return
  const frame=rasterize(view,list,density(view))
  if(!frame)return
  const {w,h,ptr}=frame
  if(surface.width!==w)surface.width=w
  if(surface.height!==h)surface.height=h
  context.putImageData(new ImageData(new Uint8ClampedArray(memory,ptr,w*h*4),w,h),0,0)
  ctx.drawImage(surface,0,0,view.w,view.h)
 }
 // The part under a point, in the CSS pixels of the view.
 function pick(view,list,x,y){
  const ratio=density(view)
  if(!rasterize(view,list,ratio,true))return
  return list[raster.pick(Math.floor(x*ratio),Math.floor(y*ratio))-1]?.part
 }
 // Packed part coordinates in steps of 0.01 mm from part.base, and the triangle indices.
 function geometry({mesh:{offset,count,indices}}){
  const start=raster.modelPtr()+offset
  return {points:new Int16Array(memory,start,count*3),triangles:new Uint16Array(memory,start+count*6,indices)}
 }
 // Pose every part for one state. The values come from the selected build's dimensions.
 function motion(state,values){
  const {phase,roll,pitch,flap,prop,gear,layout}=state
  const yaw=rotation(2,phase),pivot=[0,0,-.087]
  const coned=level=>combine(rotation(1,-values.cone),combine(level,rotation(1,values.cone)))
  const fork=combine(yaw,rotation(1,roll,pivot))
  const cradle=combine(fork,rotation(0,pitch,pivot))
  const frames={rotor:translate(),yaw,roll:fork,camera:cradle,legs:rotation(2,gear-Math.PI/4),
   prop:rotation(1,prop,[values.motorX,0,values.motorZ]),wing:coned(rotation(0,flap))}
  const lever=Math.asin(Math.sin(flap)*1.25)
  const crank=coned(rotation(0,lever,[.0705,-.038,.003]))
  const pushrod=coned(translate([0,-.015*Math.sin(flap),.015*(Math.cos(flap)-1)]))
  const pinion=rotation(2,-phase,[0,-.0362,0])
  return part=>{
   if(part.code==='C03')return crank
   if(part.code==='C04')return pushrod
   if(part.code==='J2'||part.code==='J07')return pinion
   if(layout?.query&&/^(rotor|prop)$/.test(part.frame))return combine(translate(scaleMotion(part,layout,values)),frames[part.frame])
   return frames[part.frame]
  }
 }
 return {parts,draw,pick,geometry,origin,combine,translate,rotation,apply,camera,motion,mm}
}
