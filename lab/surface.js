// Drawing surfaces for the flight deck and the parts inspector. Both take screen points in CSS pixels
// and paint in call order. makeSurface picks WebGL 2 on a real GPU and falls back to the software painter.
const gpuOptions={antialias:true,stencil:true,powerPreference:'high-performance',failIfMajorPerformanceCaveat:true}
let gpuWorks
// A canvas that returned a WebGL context can never draw in 2D, so the whole setup runs on a spare one first.
function gpuReady(jet){
 if(new URLSearchParams(location.search).has('cpu'))return false
 const canvas=document.createElement('canvas'),gl=canvas.getContext('webgl2',gpuOptions)
 if(!gl)return false
 const info=gl.getExtension('WEBGL_debug_renderer_info')
 const name=gl.getParameter(info?info.UNMASKED_RENDERER_WEBGL:gl.RENDERER)
 let ready=!/swiftshader|llvmpipe|softpipe|software|basic render/i.test(name)
 try{if(ready)gpuSurface(canvas,gl,jet,[])}
 catch(error){console.warn('WebGL 2 indisponível:',error);ready=false}
 gl.getExtension('WEBGL_lose_context')?.loseContext()
 return ready
}
function makeSurface(canvas,jet,world=[]){
 gpuWorks??=gpuReady(jet)
 const gl=gpuWorks?canvas.getContext('webgl2',gpuOptions):null
 return gl?gpuSurface(canvas,gl,jet,world):canvasSurface(canvas,jet,world)
}
const pixelRatio=()=>Math.min(devicePixelRatio||1,2)
function fitCanvas(canvas,w,h,ratio){
 const x=Math.round(w*ratio),y=Math.round(h*ratio)
 if(canvas.width!==x)canvas.width=x
 if(canvas.height!==y)canvas.height=y
}
// A text layer over a surface. It repaints only when the size or the key changes.
function makeInk(canvas){
 const g=canvas.getContext('2d')
 let last=''
 return (w,h,key,paint)=>{
  const ratio=pixelRatio(),id=[w,h,ratio,key].join()
  if(id===last)return
  last=id
  fitCanvas(canvas,w,h,ratio)
  g.setTransform(ratio,0,0,ratio,0,0)
  g.clearRect(0,0,w,h)
  paint(g)
 }
}
// Project a world polygon to the screen, clipped at the near plane. Returns null when nothing is visible.
function castPolygon(camera,points,near=.004){
 const {w,h,scale,origin,right,up,forward,flat}=camera
 let q=points.map(([x,y,z])=>{
  const a=x-origin[0],b=y-origin[1],c=z-origin[2]
  return [right,up,forward].map(v=>v[0]*a+v[1]*b+v[2]*c)
 })
 if(!flat&&q.some(v=>v[2]<=near)){
  const clipped=[]
  let prev=q.at(-1)
  for(const cur of q){
   if((prev[2]>near)!==(cur[2]>near)){
    const t=(near-prev[2])/(cur[2]-prev[2])
    clipped.push(prev.map((v,i)=>v+(cur[i]-v)*t))
   }
   if(cur[2]>near)clipped.push(cur)
   prev=cur
  }
  q=clipped
 }
 if(q.length<3)return null
 const screen=q.map(([x,y,z])=>{const k=flat?scale:scale/z;return [w/2+x*k,h/2-y*k]})
 if(screen.every(v=>v[0]<0)||screen.every(v=>v[0]>w)||screen.every(v=>v[1]<0)||screen.every(v=>v[1]>h))return null
 return {screen,depth:q.reduce((sum,v)=>sum+v[2],0)/q.length}
}
// Split the fixed scenery into road, painted ground marks and solid blocks, in drawing order.
function sortWorld(world){
 const height=face=>face.points[0][2],ground=world.filter(face=>face.points.every(v=>v[2]<=.005))
 const marks=ground.filter(height).sort((a,b)=>height(a)-height(b)),flat=new Set(ground)
 return {road:ground.filter(face=>!height(face)),marks,blocks:world.filter(face=>!flat.has(face))}
}
const skyTop=[85,156,204],skyBottom=[244,240,217],grass=[138,166,115]

function canvasSurface(canvas,jet,world){
 const g=canvas.getContext('2d'),{road,marks,blocks}=sortWorld(world)
 let w=0,h=0
 const trace=points=>{g.beginPath();for(const p of points)g.lineTo(p[0],p[1])}
 function polygon(points,color){
  trace(points);g.closePath();g.fillStyle=color;g.fill()
  if(color.startsWith('rgba'))return
  g.strokeStyle=color;g.lineWidth=.7;g.stroke()
 }
 function paint(camera,faces){
  for(const {points,color} of faces){
   const face=castPolygon(camera,points)
   if(face)polygon(face.screen,color)
  }
 }
 return {
  begin(width,height){
   const ratio=pixelRatio()
   w=width;h=height
   fitCanvas(canvas,w,h,ratio)
   g.setTransform(ratio,0,0,ratio,0,0);g.clearRect(0,0,w,h)
  },
  polygon,
  line(points,color,width=1,dash=[]){
   g.setLineDash(dash);trace(points);g.lineWidth=width;g.strokeStyle=color;g.stroke();g.setLineDash([])
  },
  glow(x,y,rx,ry,color){
   const shade=g.createRadialGradient(0,0,0,0,0,rx)
   shade.addColorStop(0,color);shade.addColorStop(1,color.slice(0,7)+'00')
   g.save();g.translate(x,y);g.scale(1,ry/rx);g.fillStyle=shade;g.fillRect(-rx,-rx,2*rx,2*rx);g.restore()
  },
  sky({scale,right,up,forward,flat}){
   const css=c=>'rgb('+c+')',shade=g.createLinearGradient(0,0,0,h)
   shade.addColorStop(0,css(skyTop));shade.addColorStop(1,css(skyBottom))
   g.fillStyle=shade;g.fillRect(0,0,w,h);g.fillStyle=css(grass)
   if(flat){g.fillRect(0,0,w,h);return}
   const edge=([x,y])=>forward[2]*scale+right[2]*(x-w/2)-up[2]*(y-h/2)
   const corners=[[0,0],[w,0],[w,h],[0,h]],below=[]
   let prev=corners.at(-1)
   for(const cur of corners){
    const a=edge(prev),b=edge(cur)
    if((a<0)!==(b<0))below.push(prev.map((v,i)=>v+a/(a-b)*(cur[i]-v)))
    if(b<0)below.push(cur)
    prev=cur
   }
   trace(below);g.fill()
  },
  ground(camera,details){paint(camera,road);paint(camera,details);paint(camera,marks)},
  blocks(camera){
   const faces=[]
   for(const {points,color} of blocks){
    const face=castPolygon(camera,points)
    if(face)faces.push({...face,color})
   }
   faces.sort((a,b)=>b.depth-a.depth)
   for(const {screen,color} of faces)polygon(screen,color)
  },
  assembly(view,list){jet.draw(g,view,list)},
  end(){}
 }
}

function gpuSurface(canvas,gl,jet,world){
 const sorted=sortWorld(world),partLimit=256
 const partData=new Float32Array(partLimit*16)
 // Screen polygons share one growing batch: x, y and a packed colour per vertex.
 const batchLimit=3*16384,batch=new ArrayBuffer(batchLimit*12),batchXY=new Float32Array(batch),batchColor=new Uint32Array(batch)
 let used=0,w=0,h=0,res

 // Camera space is x right, y up, z forward, in metres. lens maps it to clip space.
 const projection=`
uniform vec4 lens;uniform vec3 range;
vec4 project(vec3 v){
 vec2 p=v.xy*lens.zw;float z=range.x*v.z+range.y;
 return range.z>.5?vec4(lens.xy*v.z+p,z,v.z):vec4(lens.xy+p,z,1);
}`
 const tinted=`in vec4 tone;out vec4 color;void main(){color=vec4(tone.rgb*tone.a,tone.a);}`
 const sources={
  flat:[`uniform vec2 size;layout(location=0)in vec2 at;layout(location=1)in vec4 paint;out vec4 tone;
void main(){tone=paint;gl_Position=vec4(at.x/size.x*2.-1.,1.-at.y/size.y*2.,0,1);}`,tinted],
  world:[projection+`uniform mat3 turn;uniform vec3 origin;layout(location=0)in vec3 at;layout(location=1)in vec4 paint;out vec4 tone;
void main(){tone=paint;gl_Position=project(turn*(at-origin));}`,tinted],
  sky:[`void main(){gl_Position=vec4(gl_VertexID==1?3:-1,gl_VertexID==2?3:-1,0,1);}`,
   `uniform vec3 horizon;uniform vec2 pixels;uniform vec3 top,bottom,grass;out vec4 color;
void main(){
 float edge=dot(horizon,vec3(gl_FragCoord.xy-pixels*.5,1)),soft=max(length(horizon.xy),1e-6);
 color=vec4(mix(mix(bottom,top,gl_FragCoord.y/pixels.y),grass,clamp(.5-edge/soft,0.,1.)),1);
}`],
  mesh:[projection+`
layout(std140)uniform Parts{vec4 part[${partLimit*4}];};
uniform mat3 turn;uniform vec3 shift;uniform bool skin;
layout(location=0)in vec4 at;layout(location=1)in uint id;
out vec3 view;out float span;flat out vec4 tone;
void main(){
 int k=int(id)*4;
 tone=part[k+3];span=at.w;
 vec4 p=vec4(at.xyz,1);
 view=turn*vec3(dot(part[k],p),dot(part[k+1],p),dot(part[k+2],p))+shift;
 gl_Position=tone.a>0.&&(tone.a<1.)==skin?project(view):vec4(2,2,2,1);
}`,`
uniform bool skin;in vec3 view;in float span;flat in vec4 tone;out vec4 color;
void main(){
 vec4 base=tone;
 if(skin){
  if(span>.185)base=vec4(5,110,106,255)/255.;
  else if(span>.164&&span<.177)base=vec4(254,107,32,255)/255.;
 }
 vec3 n=cross(dFdx(view),dFdy(view));float size=length(n);
 if(size>0.){
  n/=size;
  float gain=.58+.47*max(0.,dot(n,vec3(-.46,.73,.56)))+.16*n.z;
  base.rgb=min(base.rgb*gain+pow(max(0.,dot(n,vec3(-.31,.4,.85))),16.)*.1137,1.);
 }
 color=vec4(base.rgb*base.a,base.a);
}`]
 }
 function compile([vertex,fragment]){
  const program=gl.createProgram()
  for(const [type,body] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]){
   const shader=gl.createShader(type)
   gl.shaderSource(shader,'#version 300 es\nprecision highp float;precision highp int;\n'+body)
   gl.compileShader(shader);gl.attachShader(program,shader)
  }
  gl.linkProgram(program)
  if(!gl.getProgramParameter(program,gl.LINK_STATUS)&&!gl.isContextLost())throw Error(gl.getProgramInfoLog(program))
  const at={}
  for(let i=0;i<gl.getProgramParameter(program,gl.ACTIVE_UNIFORMS);i++){
   const {name}=gl.getActiveUniform(program,i)
   at[name]=gl.getUniformLocation(program,name)
  }
  return {program,at}
 }
 // One vertex array with a position of the given width followed by a packed RGBA colour.
 function colored(width){
  const vao=gl.createVertexArray(),buffer=gl.createBuffer(),stride=width*4+4
  gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buffer)
  gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,width,gl.FLOAT,false,stride,0)
  gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,4,gl.UNSIGNED_BYTE,true,stride,width*4)
  return {vao,buffer,count:0}
 }
 function packFaces(faces){
  const total=faces.reduce((n,f)=>n+3*(f.points.length-2),0)
  const data=new Float32Array(total*4),colors=new Uint32Array(data.buffer)
  let i=0
  for(const {points,color} of faces){
   const tone=packColor(color)
   for(let k=2;k<points.length;k++)for(const p of [points[0],points[k-1],points[k]]){data.set(p,i);colors[i+3]=tone;i+=4}
  }
  return {data,total}
 }
 function setup(){
  res={meshes:new Map(),detail:colored(3),scenery:colored(3),batch:colored(2)}
  for(const [name,source] of Object.entries(sources))res[name]=compile(source)
  gl.bindBuffer(gl.ARRAY_BUFFER,res.batch.buffer);gl.bufferData(gl.ARRAY_BUFFER,batch.byteLength,gl.DYNAMIC_DRAW)
  const {data}=packFaces([...sorted.road,...sorted.marks,...sorted.blocks])
  gl.bindBuffer(gl.ARRAY_BUFFER,res.scenery.buffer);gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW)
  const counts=[sorted.road,sorted.marks,sorted.blocks].map(list=>packFaces(list).total)
  res.ranges=[[0,counts[0]],[counts[0],counts[1]],[counts[0]+counts[1],counts[2]]]
  res.parts=gl.createBuffer()
  gl.bindBufferBase(gl.UNIFORM_BUFFER,0,res.parts);gl.bufferData(gl.UNIFORM_BUFFER,partData.byteLength,gl.DYNAMIC_DRAW)
  gl.uniformBlockBinding(res.mesh.program,gl.getUniformBlockIndex(res.mesh.program,'Parts'),0)
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA)
  gl.stencilFunc(gl.EQUAL,0,255);gl.stencilOp(gl.KEEP,gl.KEEP,gl.INCR)
 }
 // Every CAD part shares one buffer, translucent films last. The part number selects its pose and colour.
 function meshFor(parts){
  if(res.meshes.has(parts))return res.meshes.get(parts)
  const ordered=[...parts.filter(p=>!p.film),...parts.filter(p=>p.film)]
  const vertices=ordered.reduce((n,p)=>n+p.mesh.count,0),size=ordered.reduce((n,p)=>n+p.mesh.indices,0)
  const data=new Float32Array(vertices*5),ids=new Uint32Array(data.buffer),index=new Uint32Array(size)
  const slots=new Map()
  let v=0,i=0,solid=0
  for(const [slot,part] of ordered.entries()){
   const {points,triangles}=jet.geometry(part)
   slots.set(part,slot)
   for(let k=0;k<triangles.length;k++)index[i++]=v+triangles[k]
   for(let k=0;k<points.length;k+=3){
    for(let axis=0;axis<3;axis++)data[v*5+axis]=points[k+axis]*1e-5+part.base[axis]
    data[v*5+3]=points[k]*1e-5;ids[v*5+4]=slot;v++
   }
   if(!part.film)solid=i
  }
  const mesh={vao:gl.createVertexArray(),slots,solid,size}
  gl.bindVertexArray(mesh.vao)
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW)
  gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,20,0)
  gl.enableVertexAttribArray(1);gl.vertexAttribIPointer(1,1,gl.UNSIGNED_INT,20,16)
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,index,gl.STATIC_DRAW)
  res.meshes.set(parts,mesh)
  return mesh
 }
 const swatch=document.createElement('canvas').getContext('2d'),known=new Map()
 function packColor(css){
  let value=known.get(css)
  if(value===undefined){
   swatch.fillStyle=css
   const text=swatch.fillStyle
   const [r,g,b,a]=text[0]==='#'?[1,3,5].map(i=>parseInt(text.slice(i,i+2),16)):text.match(/[\d.]+/g).map(Number)
   value=(Math.round((a??1)*255)<<24|b<<16|g<<8|r)>>>0
   if(known.size>4096)known.clear()
   known.set(css,value)
  }
  return value
 }
 function vertex(x,y,color){
  const i=used++*3
  batchXY[i]=x;batchXY[i+1]=y;batchColor[i+2]=color
 }
 function room(count){if(used+count>batchLimit)flush()}
 function flush(){
  if(!used)return
  gl.useProgram(res.flat.program);gl.uniform2f(res.flat.at.size,w,h)
  gl.bindVertexArray(res.batch.vao);gl.bindBuffer(gl.ARRAY_BUFFER,res.batch.buffer)
  gl.bufferData(gl.ARRAY_BUFFER,new Uint8Array(batch,0,used*12),gl.DYNAMIC_DRAW)
  gl.drawArrays(gl.TRIANGLES,0,used)
  used=0
 }
 function polygon(points,color){
  const tone=packColor(color),[a]=points
  room(3*points.length)
  for(let i=2;i<points.length;i++){
   const b=points[i-1],c=points[i]
   vertex(a[0],a[1],tone);vertex(b[0],b[1],tone);vertex(c[0],c[1],tone)
  }
 }
 // A mitred strip. Each point gets one offset, so translucent joints do not overlap.
 function strip(points,color,width){
  const tone=packColor(color),n=points.length
  const side=(a,b)=>{const x=b[0]-a[0],y=b[1]-a[1],l=Math.hypot(x,y)||1;return [-y/l,x/l]}
  let left,right
  for(let i=0;i<n;i++){
   const before=side(points[Math.max(0,i-1)],points[Math.max(1,i)]),after=i<n-1?side(points[i],points[i+1]):before
   const x=before[0]+after[0],y=before[1]+after[1],k=width/Math.max(.6,x*x+y*y)
   const p=points[i],l=[p[0]+x*k,p[1]+y*k],r=[p[0]-x*k,p[1]-y*k]
   if(i){
    room(6)
    vertex(left[0],left[1],tone);vertex(right[0],right[1],tone);vertex(l[0],l[1],tone)
    vertex(l[0],l[1],tone);vertex(right[0],right[1],tone);vertex(r[0],r[1],tone)
   }
   left=l;right=r
  }
 }
 function line(points,color,width=1,dash){
  if(!dash){if(points.length>1)strip(points,color,width);return}
  let on=true,rest=dash[0],piece=[points[0]]
  for(let i=1;i<points.length;i++){
   let a=points[i-1]
   const b=points[i]
   let length=Math.hypot(b[0]-a[0],b[1]-a[1])
   while(length>rest){
    const t=rest/length,cut=[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]
    if(on)strip([...piece,cut],color,width)
    on=!on;length-=rest;rest=dash[on?0:1];a=cut;piece=[cut]
   }
   rest-=length;piece.push(b)
  }
  if(on&&piece.length>1)strip(piece,color,width)
 }
 function aim({at},{w,h,scale,near,centre},far){
  const [cx,cy]=centre||[w/2,h/2]
  gl.uniform4f(at.lens,2*cx/w-1,1-2*cy/h,2*scale/w,2*scale/h)
  if(near)gl.uniform3f(at.range,(far+near)/(far-near),-2*far*near/(far-near),1)
  else gl.uniform3f(at.range,1/far,0,0)
 }
 function enterWorld(camera){
  flush()
  const {origin,right,up,forward,flat}=camera
  gl.useProgram(res.world.program);aim(res.world,{...camera,near:flat?0:.01},1200)
  gl.uniform3fv(res.world.at.origin,origin)
  gl.uniformMatrix3fv(res.world.at.turn,true,[...right,...up,...forward])
 }
 function scenery(range){
  gl.bindVertexArray(res.scenery.vao);gl.drawArrays(gl.TRIANGLES,...res.ranges[range])
 }
 let detailSource=null
 const surface={
  gpu:true,
  begin(width,height){
   w=width;h=height
   fitCanvas(canvas,w,h,pixelRatio())
   gl.viewport(0,0,canvas.width,canvas.height)
   gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.disable(gl.STENCIL_TEST)
   gl.clear(gl.COLOR_BUFFER_BIT)
   used=0
  },
  polygon,line,
  glow(x,y,rx,ry,color){
   const inner=packColor(color),outer=inner&0xffffff
   room(96)
   for(let i=0;i<32;i++){
    vertex(x,y,inner)
    for(const a of [i,i+1])vertex(x+rx*Math.cos(a*Math.PI/16),y+ry*Math.sin(a*Math.PI/16),outer)
   }
  },
  sky({scale,right,up,forward,flat}){
   flush()
   const {at,program}=res.sky,k=w/canvas.width
   gl.useProgram(program)
   gl.uniform2f(at.pixels,canvas.width,canvas.height)
   gl.uniform3f(at.horizon,...(flat?[0,0,-1]:[right[2]*k,up[2]*k,forward[2]*scale]))
   for(const [name,rgb] of [['top',skyTop],['bottom',skyBottom],['grass',grass]])gl.uniform3fv(at[name],rgb.map(v=>v/255))
   gl.bindVertexArray(res.batch.vao);gl.drawArrays(gl.TRIANGLES,0,3)
  },
  ground(camera,details){
   enterWorld(camera);scenery(0)
   if(details.length){
    gl.bindVertexArray(res.detail.vao)
    if(details!==detailSource){
     const {data,total}=packFaces(details)
     gl.bindBuffer(gl.ARRAY_BUFFER,res.detail.buffer);gl.bufferData(gl.ARRAY_BUFFER,data,gl.DYNAMIC_DRAW)
     res.detail.count=total;detailSource=details
    }
    gl.drawArrays(gl.TRIANGLES,0,res.detail.count)
   }
   scenery(1)
  },
  blocks(camera){
   enterWorld(camera)
   gl.enable(gl.DEPTH_TEST);gl.clear(gl.DEPTH_BUFFER_BIT)
   scenery(2)
   gl.disable(gl.DEPTH_TEST)
  },
  assembly(view,list,parts){
   flush()
   const mesh=meshFor(parts),{at,program}=res.mesh,[x,y,z,shift]=view.camera
   partData.fill(0,0,parts.length*16)
   for(const {part,pose,opacity,highlight} of list){
    const i=mesh.slots.get(part)*16
    for(let row=0;row<3;row++)for(let col=0;col<4;col++)partData[i+row*4+col]=pose[col][row]
    partData.set(highlight?[1,.48,.1]:part.tint,i+12);partData[i+15]=opacity
   }
   gl.bindBuffer(gl.UNIFORM_BUFFER,res.parts);gl.bufferSubData(gl.UNIFORM_BUFFER,0,partData,0,parts.length*16)
   gl.useProgram(program);aim(res.mesh,view,view.near?20:4)
   gl.uniformMatrix3fv(at.turn,false,[...x,...y,...z]);gl.uniform3fv(at.shift,shift)
   gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);gl.clear(gl.DEPTH_BUFFER_BIT|gl.STENCIL_BUFFER_BIT)
   gl.bindVertexArray(mesh.vao)
   gl.uniform1i(at.skin,0);gl.drawElements(gl.TRIANGLES,mesh.size,gl.UNSIGNED_INT,0)
   if(mesh.size>mesh.solid){
    gl.enable(gl.STENCIL_TEST)
    gl.uniform1i(at.skin,1);gl.drawElements(gl.TRIANGLES,mesh.size-mesh.solid,gl.UNSIGNED_INT,mesh.solid*4)
    gl.disable(gl.STENCIL_TEST)
   }
   gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE)
  },
  end:flush,
  onrestore:null
 }
 canvas.addEventListener('webglcontextlost',e=>e.preventDefault())
 canvas.addEventListener('webglcontextrestored',()=>{detailSource=null;setup();surface.onrestore?.()})
 setup()
 return surface
}
