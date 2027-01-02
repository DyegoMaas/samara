const $=id=>document.getElementById(id)
const fmt=(x,d=1)=>Number(x).toLocaleString('pt-BR',{minimumFractionDigits:d,maximumFractionDigits:d})
const money=x=>Number(x).toLocaleString('pt-BR',{style:'currency',currency:'BRL'})
const rad=Math.PI/180
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x))
const allParts=()=>jet.parts($('variant').value==='mt')
const model=()=>builds[$('variant').value]
const partFor=code=>allParts().find(p=>p.code===code)
const axisNames=['yaw','elev','roll','flap']
const drawing=$('drawing')
const surface=makeSurface(drawing,jet),ink=makeInk($('ink'))
const pointer=new Map()
const matrix=jet.combine
const named={iso:[-31,22],top:[0,90],front:[180,0],side:[-90,0]}
const frames={rotor:'Rotor',wing:'Passo da asa',legs:'Apoio livre',yaw:'Guinada',roll:'Rolagem',camera:'Elevação',prop:'Hélice'}
const instructions={
 P1:'Face de 3 mm. Quatro rasgos M3 em raios de 8 a 9,5 mm. Confira o comprimento dos parafusos sem tocar nas bobinas. D03 trava o suporte no braço D01.',
 H1:'Projeto próprio em PA12, SLS ou MJF, a partir do sólido do STEP. Não imprima em PETG. Faça o ensaio de giro com proteção antes de voar.',
 D01:'Tubo de carbono Ø10 × 9. O suporte P1 desliza até 20 mm para cada lado da referência. Fure e corte a sobra depois da prova de equilíbrio.',
 T01:'Tubo de carbono Ø10 × 9 preso ao núcleo por C02. O berço T3 desliza sobre ele.',
 T10:'Tubo de carbono Ø10 × 9 preso ao núcleo por C02. Sustenta a bandeja T4, travada por T09.',
 L1:'Aloja o rolamento B01 e recebe as quatro hastes L2. Dois ressaltos levam os parafusos da tampa L5. As hastes entram 14 mm nos soquetes.',
 M1:'Desenho de envelope. Confira rosca, sentido, furação e avanço do eixo na unidade comprada.',
 M2:'O pinhão J2 recebe o eixo D de 3 mm. Ajuste o engrenamento antes de apertar.',
 S1:'O braço C03 de 12 mm move o W10 de 15 mm. A biela trabalha entre os dois pontos a 38 mm.',
 W10:'Posicione a arruela A09 entre o braço e o rolamento. Confira se o conjunto gira sem raspar na carcaça.',
 J1:'A relação de 1 para 1 usa 36 dentes por roda. Meça a folga em uma volta inteira.',
 J2:'O eixo D transmite o torque. Confira o ajuste e o furo radial de J07 antes da montagem.',
 J06:'Par de parafusos M1,6 × 4. A cabeça deve ficar dentro do rebaixo, livre do pinhão.',
 J07:'M2 × 4 de ponta plana. Encosta no plano do eixo D. A rosca está representada pelo diâmetro de núcleo.',
 E02:'A leitura do ângulo relativo usa o ímã diametral E01. O vão nominal até o encapsulamento é 1 mm.',
 L5:'Tampa parafusada sobre a aranha L1. Encosta na pista externa de B01. Confira se a junta gira livre.',
 L06:'Par de M2 × 5 para plástico, um de cada lado do eixo. Aperte só até encostar. Não esmagar o PETG.',
 L2:'Quatro tubos de carbono Ø3 × 2, encaixados em L1 e nas sapatas L3. Confirme o apoio dos quatro pés com lastro.',
 G4:'Passe primeiro os parafusos pelo lado interno. Depois prenda o módulo de câmera com retenção flexível.',
 T3:'O berço desliza na lança T01 entre as estações 86 e 116 mm. Use a manta de isolamento. T09 atravessa a luva, a lança e a bucha T11, de lado a lado.',
 A10:'Apoio de alumínio de 0,5 mm logo após W9. Verifique se a face encosta na região maciça da nervura.',
 A11:'Trava positiva da ponta. O furo transversal de 1,26 mm fica a 2 mm do fim de A01. Verifique as bordas e a retenção.',
 A01:'Tubo de carbono Ø10 × 9 × 500 mm. As buchas A12 reforçam os furos dos pinos A08, que impedem o deslocamento axial.',
 FLOW:'Sensor de fluxo óptico e distância voltado para o piso. Mantenha o cone de visão livre.',
 CAM:'A lente do simulador segue o berço. A montagem física prevê gravação em microSD.',
 J01:'Os circuitos se comunicam por rádio. Nenhum fio cruza o eixo de guinada contínua.'
}
let azimuth=named.iso[0],height=named.iso[1],magnification=1
let highlighted='',solo=false,focused=false,shown=null,frameId=0
const URLopts=new URLSearchParams(location.search)
$('variant').value=URLopts.get('motor')==='mt'?'mt':'rs'

function flash(){
 if(!frameId)frameId=requestAnimationFrame(()=>{frameId=0;draw()})
}
function active(el,value){
 el.setAttribute('aria-pressed',value)
}
const pressed=el=>el.getAttribute('aria-pressed')==='true'
const visible=p=>!p.film||!pressed($('skin'))
function exploded(p,k){
 if(!k)return [0,0,0]
 const [x,y,z]=p.centre
 const o={
  'Asa':[97+(x-80)*.18,0,p.code==='A04'?102:p.code==='A05'?-100:p.code==='A01'?50:0],
  'Núcleo':[0,0,p.code==='C2'?125:p.code==='S1'?-42:0],
  'Tração':[-94,p.code==='H1'?-98:p.code==='D02'?-138:p.code.startsWith('M1')?-41:0,p.code==='RPM'?57:0],
  'Junta':[p.code==='J07'?30:0,-(['J2','M2','J06','J07'].includes(p.code)?52:0),p.code==='J01'?0:z<0?-44+z*1.55:32+z*2.15],
  'Energia':[-22,90,2.5*z+70],
  'Aviônica':[-30,-133,2.5*z+64],
  'Lanças':[0,y>0?34:-34,0],
  'Trem':[x*1.28,y*1.28,({L3:-140,L5:-68,L06:-50,B01:-84})[p.code]??-102],
  'Módulo':[x*.8,y*.8,-116+1.45*z],
  'Gimbal':[x*.65,y*.65,-200+1.2*z]
 }[p.group]
 if(['CAM','G4','G07','G08','G09'].includes(p.code))o[1]+=72
 if(p.code==='G2')o[2]+=38
 return o.map(v=>v*k*.001)
}
function poseList(){
 const joint=jet.motion({phase:+$('yaw').value*rad,roll:+$('roll').value*rad,pitch:+$('elev').value*rad,
  flap:+$('flap').value*rad,prop:-.42,gear:Math.PI/4,layout},model().values)
 const k=+$('explode').value/100
 return allParts().filter(p=>visible(p)&&(!solo||p.code===highlighted)).map(part=>{
  const offset=jet.translate(exploded(part,k))
  const pose=matrix(joint(part),offset)
  const highlight=part.code===highlighted
  return {part,pose,opacity:part.film&&!highlight?.52:1,highlight}
 })
}
function limits(camera,items){
 const lo=[Infinity,Infinity],hi=[-Infinity,-Infinity]
 for(const {part,pose} of items){
  const [a,b]=part.bounds.map(jet.mm)
  const T=matrix(camera,pose)
  for(let i=0;i<8;i++){
   const p=jet.apply(T,[i&1?a[0]:b[0],i&2?a[1]:b[1],i&4?a[2]:b[2]])
   for(let k=0;k<2;k++){lo[k]=Math.min(lo[k],p[k]);hi[k]=Math.max(hi[k],p[k])}
  }
 }
 return {dx:Math.max(.022,hi[0]-lo[0]),dy:Math.max(.022,hi[1]-lo[1]),
  mid:[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2]}
}
function labelPins(items,project,w,h){
 const small=w<630
 const tags=small?[
 ['P1','Motor',.17,.31],['W6','Asa',.81,.26],['G4','Câmera',.51,.83]
 ]:[
 ['M1','Tração',.12,.30],['BT1','3S',.37,.19],['W6','Asa',.79,.17],
 ['L2','Trem',.13,.82],['G4','Câmera',.54,.85],['J1','Junta',.61,.67]
 ]
 const node=$('pins')
 const show=pressed($('tag'))&&!highlighted&&magnification<1.55
 if(!show){node.hidden=true;return []}
 node.hidden=false
 if(node.childElementCount!==tags.length){
  node.innerHTML=tags.map(([code,name])=>'<button data-select="'+code+'"><b>'+code+'</b>'+name+'</button>').join('')
 }
 const boxes=[...node.children].map(el=>[el.offsetWidth,el.offsetHeight])
 const leaders=[]
 for(const [i,[code,label,lx,ly]] of tags.entries()){
  const el=node.children[i],[bw,bh]=boxes[i]
  const item=items.find(({part})=>part.code===code)
  if(!item){el.hidden=true;continue}
  const [x,y]=project(item)
  const left=clamp(w*lx-bw/2,9,w-bw-9)
  const top=clamp(h*ly-bh/2,54,h-bh-49)
  el.style.left=left+'px';el.style.top=top+'px'
  el.hidden=x<0||x>w||y<0||y>h
  leaders.push([x,y,left+bw/2,top+bh/2])
 }
 return leaders
}
function drawLeaders(ctx,leaders){
 for(const [x,y,dx,dy] of leaders){
  ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(dx,dy)
  ctx.strokeStyle='#426870c2';ctx.lineWidth=1;ctx.stroke()
  ctx.beginPath();ctx.arc(x,y,3.3,0,2*Math.PI);ctx.fillStyle='#086f68';ctx.fill();ctx.strokeStyle='white';ctx.stroke()
 }
}
function draw(){
 const w=drawing.clientWidth,h=drawing.clientHeight
 if(w<1||h<1)return
 surface.begin(w,h)
 const a=azimuth*rad,b=height*rad
 const c=Math.cos(a),s=Math.sin(a),d=Math.cos(b),q=Math.sin(b)
 const camera=jet.camera([0,0,0],[c,s,0],[-s*q,c*q,d],[-s*d,c*d,-q])
 const items=poseList()
 const fit=limits(camera,focused?items.filter(o=>o.highlight):items)
 const scale=Math.min((w-16)/fit.dx,(h-91)/fit.dy)*(w<600?.94:.91)*magnification
 const centre=[w*.5-fit.mid[0]*scale,h*.52+fit.mid[1]*scale]
 const view={camera,centre,w,h,scale}
 let step=100
 while(scale*step/1000>Math.min(115,w*.28))step/=2
 while(scale*step/1000<42)step*=2
 $('rule').style.width=scale*step/1000+'px'
 $('rule').textContent=fmt(step,step%1===0?0:step%0.5===0?1:2)+' mm'
 const grid=step*scale/2000
 for(let x=centre[0]%grid;x<w;x+=grid)surface.line([[x,0],[x,h]],'#aac3c646',.8)
 for(let y=centre[1]%grid;y<h;y+=grid)surface.line([[0,y],[w,y]],'#aac3c646',.8)
 const project=({pose,part})=>{
  const [x,y]=jet.apply(camera,jet.apply(pose,jet.mm(part.centre)))
  return [centre[0]+x*scale,centre[1]-y*scale]
 }
 surface.assembly(view,items,allParts())
 surface.end()
 shown={view,items}
 const leaders=labelPins(items,project,w,h)
 ink(w,h,leaders.flat().join(),g=>drawLeaders(g,leaders))
}
const cardFor={U1:'R-B',U2:'R-C',U3:'R-A',U4:'R-B',U5:'C-B',U6:'C-B',G02:'C-A',E02:'E1',RPM:'E2'}
function showPart(){
 const p=partFor(highlighted)
 const {values,motor}=model()
 if(p){
  const matching=allParts().filter(q=>q.code===highlighted)
  const mass=matching.reduce((s,r)=>s+gramsFor(r),0)
  const dim=p.bounds[1].map((x,i)=>fmt(x-p.bounds[0][i],1)).join(' × ')
  const desc=highlighted==='A08'?'Um pino de 13 mm a 21 mm do eixo de guinada e um de 15 mm a 71 mm, medidos ao longo da longarina.':highlighted==='J02'?'Distanciadores de Ø9,6 × 8 mm, comprimentos de 10 mm e 1 mm (2×).':instructions[highlighted]||(p.printed?'Peça em PETG, bico de 0,4 mm. ':'Volume de referência. ')+'Caixa no conjunto '+dim+' mm.'
  $('summary').innerHTML='<div class="row"><span class="intro">'+p.code+' · '+frames[p.frame]+'</span><strong>'+fmt(mass,2)+' g</strong></div><h2>'+(p.code==='A08'?'Retentores do eixo da asa':p.name)+'</h2><p>'+desc+'</p><p>'+matching.length+' un. · '+(p.printed?'STL · ':'')+(adjusted.has(p)?'pesagem do grupo':p.basis)+'</p>'
  const card=cardFor[p.code]
  if(card)$('summary').insertAdjacentHTML('beforeend','<a href="manual.html?placa='+card+'#placas">Ver placa '+card+' ↗</a>')
 }else{
  $('summary').innerHTML='<div class="intro">Conjunto completo · '+motor+'</div><h2>'+fmt(layout.mass*1000)+(layout.query?' g com pesagens':' g estimados')+'</h2><p>Uma asa de passo variável, tripá tangencial e câmera com três eixos. Selecione uma peça para ver seu peso e encaixe.</p><p>'+allParts().length+' itens · '+allParts().filter(p=>p.printed).length+' peças impressas</p>'
 }
 $('focus').disabled=$('isolate').disabled=!p
 active($('focus'),focused)
 active($('isolate'),solo)
 active($('all'),!p)
 for(const el of $('parts').children)if(el.dataset.select)active(el,el.dataset.select===highlighted)
 flash()
}
function select(code,zoom=false){
 highlighted=code
 focused=zoom&&!!code
 solo=false
 magnification=1
 if(partFor(code)?.film)active($('skin'),false)
 showPart()
}
const simplified=s=>s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase()
function list(){
 const filter=$('group').value,query=simplified($('search').value.trim())
 const codes=new Map()
 for(const p of allParts()){
  if(filter&&!(filter==='petg'?p.printed:p.group===filter))continue
  if(!simplified([p.code,p.name,p.group].join(' ')).includes(query))continue
  const entry=codes.get(p.code)||{p,n:0,m:0}
  entry.n++;entry.m+=gramsFor(p);codes.set(p.code,entry)
 }
 $('parts').innerHTML=[...codes.values()].map(({p,n,m})=>'<button data-select="'+p.code+'" aria-pressed="'+(p.code===highlighted)+'"><i class="swatch" style="background:#'+p.color+'"></i><code>'+p.code+'</code><span>'+(n===1?'':n+'× ')+(p.code==='A08'?'Retentores Ø2 · 13 e 15 mm':p.name)+'</span><span class="amount">'+fmt(m,2)+' g</span></button>').join('')||'<p style="padding:14px">Nenhuma peça encontrada.</p>'
 $('parts').scrollTop=0
 $('counter').textContent=[...codes.values()].reduce((sum,x)=>x.n+sum,0)+' itens'
}
const scaleModule=new WebAssembly.Module(Uint8Array.from(atob(scaleBinary),c=>c.charCodeAt(0)))
const scales=new WebAssembly.Instance(scaleModule,{env:Math}).exports
const measure=(...args)=>readScale(scales,...args)
const inputs=[
  ['Motor M1',p=>p.code==='M1'||p.code==='M1R'],
  ['Tripá H1',p=>p.code==='H1'],
  ['Asa completa',p=>p.frame==='wing'],
  ['Bateria BT1',p=>p.code==='BT1'],
  ['ESC com cabos',p=>p.code==='ESC'],
  ['Servo S1',p=>p.code==='S1']
 ]
let layout,adjusted=new Map()
const motorTravel=20
// Distance in mm from the hub end of D01 to the D03 hole, along the drooped arm.
const armStation=(values,{dx})=>Math.hypot(1,values.motorZ/values.motorX)*Math.abs(values.motorX+dx)*1000-9
const gramsFor=part=>adjusted.get(part)??part.mass
function armLinks(code,suffix,available){
 const flight='index.html?motor='+code+suffix
 $('fly').href=$('pilotWeights').href=flight
 $('mission').href=$('testWeights').href=flight+'&voo=missao'
 $('testWeights').hidden=$('pilotWeights').hidden=!available
}
function applyReading(record){
 const {groups,values,motor}=model()
 const code=$('variant').value
 const byGroup={}
 layout=record
 adjusted.clear()
 for(const [i,key] of scaleKeys.entries()){
  if(!layout.changes[key])continue
  const members=allParts().filter(inputs[i][1])
  const total=members.reduce((n,p)=>n+p.mass,0)
  const ratio=layout.changes[key]*1000/total
  for(const p of members){
   adjusted.set(p,p.mass*ratio)
   byGroup[p.group]=(byGroup[p.group]||0)+p.mass*(ratio-1)
  }
 }
 const mass=layout.mass*1000
 $('massLabel').textContent=layout.query?'Com pesagens':'Massa estimada'
 $('mass').textContent=fmt(mass)+' g'
 $('wheelValue').textContent=fmt(mass)
 const labels=['Rotor e asa','Módulo','Trem']
 const colors=['#086f69','#f08040','#7394ae']
 const items=[layout.mass-values.lower-values.gear,values.lower,values.gear]
 let share=0
 $('wheel').style.background='conic-gradient('+items.map((x,i)=>{
  const start=share
  share+=x*100000/mass
  return colors[i]+' '+start+'% '+share+'%'
 }).join(',')+')'
 $('census').innerHTML=items.map((x,i)=>'<p><i class="swatch" style="background:'+colors[i]+'"></i> '+labels[i]+'<b>'+fmt(x*1000,2)+' g</b></p>').join('')
 const sorted=groups.map(g=>({...g,grams:g.grams+(byGroup[g.group]||0)})).sort((a,b)=>b.grams-a.grams)
 $('fractions').innerHTML=sorted.map(({group,grams})=>'<button class="rowline" data-group="'+group+'"><span>'+group+'</span><span class="track"><i style="width:'+(100*grams/sorted[0].grams)+'%"></i></span><span class="amount">'+fmt(grams)+' g</span></button>').join('')
 const printed=allParts().reduce((s,p)=>s+(p.printed?p.mass:0),0)
 $('massNote').textContent=layout.query?'As pesagens foram distribuídas proporcionalmente entre os itens de cada grupo. O STEP corresponde à montagem de referência.':
  'PETG fatiado sem suportes · '+fmt(printed,2)+' g. Os demais '+fmt(mass-printed,2)+' g combinam fichas técnicas, volume e estimativas.'
 $('balance').textContent='Com o '+motor+', o eixo do motor fica em X = '+fmt((values.motorX+layout.dx)*1000,2)+' mm. O berço da 3S fica na estação '+fmt((values.packStation+layout.station)*1000,2)+' mm. Confira as marcas na montagem.'
 list();showPart()
}
function massForm(query=''){
 const {values,params}=model()
 const code=$('variant').value
 const baseline=getScale(measure,params.hardware,'')
 const initial=getScale(measure,params.hardware,query)
 const numbers=initial?.query?initial.query.split('-'):baseline.nominal
 $('weights').innerHTML=inputs.map(([label],i)=>'<label>'+label+' (g)<input id="weight-'+i+'" inputmode="decimal" value="'+fmt(numbers[i]/100,2)+'" autocomplete="off" spellcheck="false"></label>').join('')
 function resolve(){
  let invalid=''
  const digits=inputs.map(([label],i)=>{
   const field=$('weight-'+i)
   const value=field.value.trim().replace(',','.')
   const n=Math.round(Number(value)*100)
   const valid=/^(?:\d{1,3}(?:\.\d{0,2})?|\.\d{1,2})$/.test(value)&&n>0&&n<50000
   if(!valid&&!invalid)invalid=label
   field.setAttribute('aria-invalid',String(!valid))
   field.classList.toggle('changed',valid&&n!==baseline.nominal[i])
   return n
  })
  const reading=invalid?null:getScale(measure,params.hardware,digits.join('-'))
  const ok=!!reading?.fits
  const suffix=ok&&reading.query?'&balanca='+reading.query:''
  armLinks(code,suffix,ok)
  applyReading(ok?reading:baseline)
  updatePattern(ok,armStation(values,layout),(values.packStation+layout.station)*1000,digits)
  if(!reading){
   $('resolved').textContent='Confira '+invalid+'. Use de 0,01 a 499,99 g, com até duas casas decimais. Vista em referência.'
   return
  }
  const mount=(values.motorX+reading.dx)*1000
  const slot=(values.packStation+reading.station)*1000
  $('resolved').innerHTML='<span>Massa <b>'+fmt(reading.mass*1000,2)+' g</b></span><span>Motor X <b>'+fmt(mount,2)+' mm</b></span><span>Estação 3S <b>'+fmt(slot,2)+' mm</b></span>'+
   (ok?'':'<strong>Fora do curso verificado. Use o motor entre X = '+fmt(values.motorX*1000-motorTravel)+' e '+fmt(values.motorX*1000+motorTravel)+' mm e a estação 3S entre 86 e 116 mm. A vista voltou à referência.</strong>')
 }
 $('weights').oninput=resolve
 $('restoreMass').onclick=()=>massForm()
 resolve()
 if(query&&!initial)$('resolved').textContent='Link de pesagem incompleto. Carregamos as estimativas de referência.'
}
function update(query=''){
 const {motor}=model()
 const code=$('variant').value
 $('step').href='samara-s1-'+code+'.step'
 const cart=supply.filter(i=>!i.variant||i.variant===code)
 const subtotal=cart.reduce((sum,r)=>sum+(r.price||0)*r.qty,0)
 $('shopLead').innerHTML='<b>'+money(subtotal)+'</b> nos itens com preço em reais para o '+motor+'. Faltam cotações, frete, ferragens, matéria-prima e acessórios.'
 $('prices').innerHTML=cart.map(item=>'<div class="line-price"><b>'+item.qty+' × '+item.item+'</b><span>'+item.note+'</span><span class="amount">'+(item.price?money(item.price*item.qty):'A cotar')+'</span><div class="stores">'+(item.link?'<a href="'+item.link+'" target="_blank" rel="noopener noreferrer">'+item.shop+' ↗</a>':item.shop)+(item.alternative?'<a href="'+item.alternative+'" target="_blank" rel="noopener noreferrer">DigiKey ↗</a>':'')+'</div></div>').join('')
 massForm(query)
}
function angle(name){
 ;[azimuth,height]=named[name]
 for(const b of $('views').children)active(b,b.dataset.angle===name)
 flash()
}
function orbit(dx,dy){
 azimuth-=dx*.48
 height=clamp(height+dy*.42,-90,90)
 for(const b of $('views').children)active(b,false)
 flash()
}
function zoom(k){
 magnification=clamp(magnification*k,.42,8)
 flash()
}
function change(){
 for(const id of axisNames)document.querySelector('output[for="'+id+'"]').textContent=fmt(+$(id).value,id==='flap'?1:0)+'°'
 $('separation').textContent=$('explode').value+'%'
 active($('split'),+$('explode').value>0)
 $('split').querySelector('span').textContent=+$('explode').value?'Reunir':'Explodir'
 flash()
}
function bind(){
 $('variant').onchange=()=>update()
 $('views').onclick=e=>{if(e.target.dataset.angle)angle(e.target.dataset.angle)}
 $('reset').onclick=()=>{
  for(const id of [...axisNames,'explode'])$(id).value=0
  active($('skin'),false);active($('tag'),true)
  select('');angle('iso');change()
 }
 $('fit').onclick=()=>select('')
 $('all').onclick=()=>select('')
 $('focus').onclick=()=>{focused=!focused;solo=false;magnification=1;showPart()}
 $('isolate').onclick=()=>{solo=!solo;focused=solo;magnification=1;showPart()}
 for(const id of ['skin','tag'])$(id).onclick=()=>{
  if(id==='skin'&&partFor(highlighted)?.film)select('')
  active($(id),!pressed($(id)));flash()
 }
 $('split').onclick=()=>{$('explode').value=+$('explode').value?0:80;change()}
 $('smaller').onclick=()=>zoom(1/1.27);$('larger').onclick=()=>zoom(1.27)
 for(const id of [...axisNames,'explode'])$(id).oninput=change
 $('search').oninput=list;$('group').onchange=list
 $('clear').onclick=()=>{$('search').value='';$('group').value='';list();select('')}
 for(const parent of ['parts','pins'])$(parent).onclick=e=>{
  const btn=e.target.closest('button')
  if(!btn)return
  const key=btn.dataset.select
  select(key,parent==='parts'&&key===highlighted)
  if(parent==='pins'){
   $('search').value='';$('group').value='';list()
   const row=$('parts').querySelector('[data-select="'+key+'"]')
   if(row)$('parts').scrollTop=row.offsetTop-$('parts').firstChild.offsetTop
  }
 }
 $('fractions').onclick=e=>{
  const button=e.target.closest('[data-group]')
  if(button){
   $('search').value='';$('group').value=button.dataset.group
   list();select('');$('montagem').scrollIntoView()
  }
 }
 drawing.onwheel=e=>{e.preventDefault();zoom(Math.exp(-clamp(e.deltaY,-90,90)*.003))}
 drawing.onkeydown=e=>{
  if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','+','-','=','0'].includes(e.key))return
  e.preventDefault()
  if(e.key==='0')select('')
  else if(e.key.length===1)zoom(e.key==='-'?1/1.2:1.2)
  else orbit(e.key==='ArrowLeft'?-18:e.key==='ArrowRight'?18:0,e.key==='ArrowUp'?18:e.key==='ArrowDown'?-18:0)
 }
 const distance=([a,b])=>Math.hypot(a.x-b.x,a.y-b.y)
 drawing.onpointerdown=e=>{
  drawing.setPointerCapture(e.pointerId)
  pointer.set(e.pointerId,{x:e.clientX,y:e.clientY,travel:0})
  if(pointer.size>1)for(const p of pointer.values())p.travel=100
 }
 drawing.onpointermove=e=>{
  const p=pointer.get(e.pointerId)
  if(!p)return
  const gap=pointer.size===2?distance([...pointer.values()]):0
  const dx=e.clientX-p.x,dy=e.clientY-p.y
  p.x=e.clientX;p.y=e.clientY;p.travel+=Math.hypot(dx,dy)
  if(gap>2)zoom(distance([...pointer.values()])/gap)
  else if(pointer.size===1&&p.travel>4)orbit(dx,dy)
 }
 drawing.onpointerup=e=>{
  const pos=pointer.get(e.pointerId)
  pointer.delete(e.pointerId)
  if(pos&&pos.travel<5){
   const r=drawing.getBoundingClientRect()
   const chosen=shown&&jet.pick(shown.view,shown.items,e.clientX-r.left,e.clientY-r.top)
   select(chosen?.code||'',chosen&&chosen.code===highlighted)
  }
 }
 drawing.onlostpointercapture=drawing.onpointercancel=e=>pointer.delete(e.pointerId)
}
function init(){
 const names=['', 'petg', ...new Set(allParts().map(p=>p.group))]
 $('group').innerHTML=names.map(key=>'<option value="'+key+'">'+(key==='petg'?'Impressas':key||'Todos')+'</option>').join('')
 if(location.protocol==='file:'){
  const sheet=$('calibrate').querySelector('a[download][href="bancada-s1.csv"]')
  sheet.removeAttribute('download')
  sheet.href='manual.html#bancada'
  $('kit').removeAttribute('download')
  $('kit').href='manual.html#arquivos'
  $('kit').querySelector('span').textContent='Guia'
 }
 const query=URLopts.get('balanca')||''
 if(query||location.hash==='#calibrate')$('calibrate').open=true
 $('printPattern').onclick=printPattern
 bind();update(query);change()
 new ResizeObserver(flash).observe(drawing)
 surface.onrestore=flash
 const code=URLopts.get('peca')
 if(partFor(code))select(code,true)
}
init()
