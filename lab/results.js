let studyWeight=209,compareGoal=3.5,motorProfile='standard',compareKey='along',compareHover=null,curves=[],studyReady=false,wingChoice,massChoice
const profileIds=['standard','rapid','edge'],profileNames=['Normal','Rápido','Limite']
const reasons={ok:'Dentro da faixa',power:'Sem reserva',dz:'Altura',lean:'Inclinação',cam:'Câmera',finalV:'Velocidade final',height:'Altura',position:'Posição',speed:'Velocidade',stop:'Frenagem',cross:'Desvio lateral'}
const integer=x=>x.toLocaleString('pt-BR')
function explain(k){return reasons[k]||reason[+k.slice(3)]||'Interrompido'}
function table(id,header,rows){
 $(id).innerHTML='<div class="scroll-table"><table><thead><tr>'+header.map(c=>'<th scope="col">'+c+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map((c,i)=>i?'<td>'+c+'</td>':'<th scope="row">'+c+'</th>').join('')+'</tr>').join('')+'</tbody></table></div>'
}
function replay(config,mission,description='',customized=true,mode='standard',metric='along'){
 verticalSpeed=1
 currentTab='voo';pausedByPage=false;location.hash='voo'
 $('voo').hidden=false;$('ensaios').hidden=true;$('modelo').hidden=true
 weight=1000*config.load>80?209:150
 calibrated=null
 profile=mode;scenario=mission.scenario||3;custom=customized;assist=mission.assist!==0
 replayingGround=scenario===20
 params={...schema.Params,...config}
 options={...schema.Trial,angle:90,...mission};eventName=description
 $('quantity').value=metric
 $('rate').value='1'
 resetFlight(true)
 setView('orbit');window.scrollTo(0,0)
}
function retryCase(idx){
 const d=report.falls[idx],config={},mission={}
 for(const k in schema.Params)config[k]=d[k]
 for(const k in schema.Trial)mission[k]=d[k]??schema.Trial[k]
 const labels=['Servo de passo limitado a 8 mN·m.','Motor da junta limitado a 700 rpm em vazio.','Maior desvio lateral do perfil limite a 209 g.']
 const data=report.failData[idx]
 const outcome=data.end?reason[data.end]+' aos '+fmt(data.time,3)+' s.':'Desvio de '+fmt(data.cross)+' m.'
 replay(config,mission,'Reprodução · '+labels[idx]+' '+outcome,true,idx===2?'edge':'standard',['alt','error','drift'][idx])
}
function studyPlot(){
 const engine=createEngine()
 const scenario={...schema.Trial,scenario:3,angle:90,goal:compareGoal}
 curves=profileIds.map((mode,i)=>{
  engine.start(preset(studyWeight,mode),scenario)
  let data=[sampleRow(engine.read(),scenario)]
  for(let j=1;j<=800;j++){
   engine.advance(10);let snap=engine.read()
   data.push(sampleRow(snap,scenario,data.at(-25)))
   if(snap.end)break
  }
  return {data,color:colors[i]}
 })
 drawComparison()
}
function drawComparison(){
 if(!curves.length||currentTab!=='ensaios')return
 $('compUnit').textContent=columns[compareKey][1]
 mapPlot($('comparePlot'),curves.map(item=>({...item,key:compareKey,width:2.2})),{start:0,end:8,zero:compareKey!=='alt',hover:compareHover,unit:columns[compareKey][1],phases:true})
}
function groundSummary(){
 const rows=groundRuns.filter(r=>r.weight===studyWeight&&r.dt===.001&&r.imbalance===0)
 const reference=rows.find(r=>r.skid===schema.Trial.skid&&r.ramp===schema.Trial.ramp)
 const radii=[...new Set(rows.map(r=>r.skid))],ramps=[...new Set(rows.map(r=>r.ramp))]
 const header=['Aro',...ramps.map(t=>fmt(t,1)+' s')]
 table('groundTable',header,radii.map(r=>[fmt(200*r,0)+' cm',...ramps.map(t=>{
  const row=rows.find(d=>d.skid===r&&d.ramp===t)
  const outcome=row.end===1?'Colisão':row.end?'Incompleto':fmt(row.worstLean,1)+'°'
  const label='Reproduzir aro de '+fmt(200*r,0)+' cm com rampa de '+fmt(t,1)+' s · '+outcome
  return '<button data-circuit="'+rows.indexOf(row)+'" aria-label="'+label+'" class="'+(row.end?'collision':row===reference?'reference-run':'')+'">'+outcome+'</button>'
 })]))
 showValue('groundSummary','Em '+studyWeight+' g, o aro de 17 cm com rampa de 1,8 s saiu do solo em '+fmt(reference.liftOff)+' s. O maior desvio horizontal foi de '+fmt(reference.dr*100,1)+' cm. No toque mais rápido, o centro de massa descia a '+fmt(reference.maxImpact,3)+' m/s.')
 for(const button of document.querySelectorAll('[data-circuit]'))button.onclick=()=>{
  const row=rows[+button.dataset.circuit]
  const description='Aro de '+fmt(200*row.skid,0)+' cm · rampa de '+fmt(row.ramp,1)+' s · '+studyWeight+' g.'
  setPerspective(true)
  replay(preset(studyWeight,'standard'),{scenario:20,skid:row.skid,ramp:row.ramp,seed:row.seed},description,row!==reference,'standard','lean')
 }
}
function flightSummary(){
 const offset=studyWeight===150?0:1
 const samples=report.profiles.filter(r=>r.weight===studyWeight&&r.scenario===3&&r.goal===compareGoal)
 table('motionTable',['Perfil','Ao frear<br>m/s','Aceleração<br>m/s²','Freada<br>m/s²','Parada<br>s','Deslocamento<br>m','Desvio vertical<br>cm'],samples.map((r,i)=>['<button class="text-btn" data-run="'+i+'">'+profileNames[i]+' ↗</button>',fmt(r.vExit),fmt(r.acc),fmt(r.brake),fmt(r.stop),fmt(r.dist),fmt(r.dz*100,1)]))
 for(const b of document.querySelectorAll('[data-run]'))b.onclick=()=>{
  let profile=profileIds[+b.dataset.run]
  replay(preset(studyWeight,profile),{scenario:3,angle:90,goal:compareGoal},'',false,profile)
 }
 const rows=report.v2.slice(offset*3,offset*3+3)
 table('validation',['Ensaio','Aprovados','Altura<br>P95','Mira RMS<br>P95'],rows.map((row,i)=>[['Rajada e câmera','Arrancada','Manobra completa'][i],integer(row.ok)+' / '+integer(row.n),fmt(row.p95.dz*100,1)+' cm',fmt(row.p95.camRms)+'°']))
 const stress=[rows[2],...report.sport.slice(offset*2,offset*2+2)]
 table('stress',['Perfil','Meta','Aprovados','Solo'],stress.map((row,i)=>[profileNames[i],i?'3,5 m/s':'2,5 m/s',integer(row.ok)+' / '+integer(row.n),row.landed]))
 const r=report.vMax[offset*3+2],loss=stress[2].lost-stress[2].landed
 showValue('stressNote','No limite, a varredura em ar calmo chegou a '+fmt(r.acc)+' m/s² na arrancada e '+fmt(r.brake)+' m/s² na freada. Extremos entre as metas aprovadas nos quatro rumos e duas fases iniciais, até '+fmt(r.speed)+' m/s. Os picos podem vir de voos distintos. '+(loss?loss+' interrupções adicionais por atitude ou fim de curso.':'A validação com perturbações avalia uma condição mais exigente.'))
}
function massPlot(){
 const bars=$('massBars')
 bars.innerHTML=report.payload.map(([w,n])=>'<button style="--height:'+n/64*100+'%;--color:'+(n===64?'#16847a':n>=48?'#ea9b52':'#c45e39')+'" data-load="'+w+'" title="'+w+' g · '+n+'/64" aria-label="'+w+' g, '+n+' aprovações"></button>').join('')
 function mark(w){
  massChoice=w
  for(const b of bars.children)b.classList.toggle('selected',+b.dataset.load===w)
  const n=report.payload.find(row=>row[0]===w)[1]
  $('massSummary').innerHTML='<b>'+w+' g totais</b> · '+(w-100)+' g no módulo · '+n+'/64 aprovados'
 }
 bars.querySelectorAll('button').forEach(b=>{b.onclick=()=>mark(+b.dataset.load);b.onpointerenter=e=>{if(e.pointerType==='mouse')mark(+b.dataset.load)}})
 $('tryMass').onclick=()=>replay({...preset(studyWeight,'standard'),load:(massChoice-100)/1000},{scenario:9},'Massa selecionada de '+massChoice+' g. Manobra nominal com o controle normal.',true,'standard','alt')
 mark(studyWeight===150?150:210)
}
function wingPlot(){
 const wing=report.wing.filter(a=>a[0]===studyWeight),radii=[...new Set(wing.map(x=>x[1]))],chords=[...new Set(wing.map(x=>x[2]))].reverse()
 const container=$('wingMap')
 let html='<div class="wing-label">Corda (mm)</div><div class="matrix">'
 for(let c of chords){
  html+='<span>'+c+'</span>'
  for(let r of radii){
   const data=wing.find(d=>d[1]===r&&d[2]===c)
   const verdict=data[3]
   let label=r+' × '+c+' mm · '+explain(verdict)
   html+='<button aria-label="'+label+'" title="'+label+'" data-radius="'+r+'" data-chord="'+c+'" class="'+(verdict==='ok'?'ok':verdict.startsWith('end')?'invalid':'outside')+'"></button>'
  }
 }
 html+='<span></span>'+radii.map((r,i)=>'<span>'+(i%4?'':r)+'</span>').join('')+'</div><div class="wing-label right">Raio (mm)</div>'
 container.innerHTML=html
 function mark(b){
  for(const other of container.querySelectorAll('button'))other.classList.toggle('selected',other===b)
  wingChoice={radius:+b.dataset.radius/1000,chord:+b.dataset.chord/1000}
  showValue('chosenWing',b.title)
 }
 for(const b of container.querySelectorAll('button'))b.onclick=()=>mark(b)
 mark(container.querySelector('[data-radius="400"][data-chord="80"]'))
 $('tryWing').onclick=()=>replay({...preset(studyWeight,'standard'),...wingChoice},{scenario:9},'Matriz de asa · '+Math.round(wingChoice.radius*1000)+' mm de raio e '+Math.round(wingChoice.chord*1000)+' mm de corda média.',true,'standard','alt')
}
function spanTable(){
 const definitions=[
  ['radius','Raio',1000,'mm'],['chord','Corda média',1000,'mm'],['pitch','Incidência',1,'°'],['twist','Torção',1,'°'],['flare','Abertura da ponta',1,''],['gap','Centro a centro',1000,'mm'],['spread','Afastamento lateral',1000,'mm'],
  ['arm','Posição do motor',100,'% do raio'],['watts','Teto elétrico',1,'W'],['servoMs','Resposta do passo',1,'ms'],['slew','Velocidade do passo',1,'°/s'],['motorMs','Resposta do motor',1,'ms'],['navDelay','Atraso de posição',1,'ms'],['delay','Atraso de atuação',1,'ms'],['wind','Rajada',1,'m/s'],['yawRadius','Raio de giração do módulo',1000,'mm']
 ]
 function format(x){return String(+x.toFixed(3)).replace('.',',')}
 table('axisTable',['Parâmetro','Pontos aprovados','Passo'],definitions.map(([key,label,factor,unit])=>{
  let full=report.grid[key][studyWeight]
  let groups=[],seq=[]
  for(let [v,reason] of full){
   if(reason==='ok')seq.push(v*factor)
   else if(seq.length){groups.push(seq);seq=[]}
  }
  if(seq.length)groups.push(seq)
  let intervals=groups.map(g=>format(g[0])+(g.length>1?'–'+format(g.at(-1)):'')).join(', ')
  return [label,intervals+' '+unit,format((full[1][0]-full[0][0])*factor)]
 }))
}
function powerTables(){
 let rows=report.power.filter(r=>r.weight===studyWeight&&(motorProfile==='standard'?r.tiltMax===26:r.tiltMax>26))
 table('powerTable',['Teto','Pico horizontal<br>W','Avanço<br>m/s²','Freada<br>m/s²','Subida<br>m/s²','V. vertical ao soltar<br>m/s','Avanço'],rows.filter(r=>r.scenario===3).map(r=>{
  const up=rows.find(u=>u.scenario===6&&u.watts===r.watts)
  return [r.watts+' W',fmt(r.peakW,1),r.end?'—':fmt(r.acc),r.end?'—':fmt(r.brake),up.end?'—':fmt(up.acc),'<button class="text-btn" data-climb="'+r.watts+'">'+(up.end?explain(up.verdict):fmt(up.vExit))+' ↗</button>','<button class="text-btn '+(r.verdict==='ok'?'':'failed')+'" data-watts="'+r.watts+'">'+(r.verdict==='ok'?'Reproduzir':explain(r.verdict))+' ↗</button>']
 }))
 for(let b of document.querySelectorAll('[data-watts]'))b.onclick=()=>replay({...preset(studyWeight,motorProfile),watts:+b.dataset.watts},{scenario:3,goal:motorProfile==='standard'?2.5:3.5},'Teto elétrico de '+b.dataset.watts+' W na propulsão.',true,motorProfile,'motor')
 for(const b of document.querySelectorAll('[data-climb]'))b.onclick=()=>replay({...preset(studyWeight,motorProfile),watts:+b.dataset.climb},{scenario:6,goal:3.5},'Subida · teto de '+b.dataset.climb+' W na propulsão.',true,motorProfile,'vs')
 const options=report.props.filter(r=>r.weight-(r.mode===2?12:0)===studyWeight)
 const propNames=['GWS DD 3×3','GWS DD 4×2,5','GWS DD 4×4','MI 3,2×2,2']
 table('propTable',['Configuração','Hélice','Total','Pairado<br>W','Avanço<br>m/s²','Parada<br>m','Desvio lateral<br>m','Ensaio'],options.map((r,i)=>[
  ['Asa fixa','Passo cíclico','Passo + 2 motores'][r.mode],propNames[r.prop],r.weight+' g',fmt(r.hoverW,1),fmt(r.acc),r.dist>=0?fmt(r.dist):'—',fmt(r.cross),'<button class="text-btn '+(r.verdict==='ok'?'':'failed')+'" data-prop="'+i+'">'+(r.verdict==='ok'?'Reproduzir':explain(r.verdict))+' ↗</button>']))
 for(let b of document.querySelectorAll('[data-prop]'))b.onclick=()=>{
  const row=options[+b.dataset.prop],config={...preset(studyWeight,'standard'),prop:row.prop,mode:row.mode,rotor:row.mode===2?.112:.1}
  if(row.mode===0)Object.assign(config,selected.fixed)
  replay(config,{scenario:3,goal:2.5},propNames[row.prop]+' · '+row.weight+' g no total.')
 }
}
function loadStudy(){
 if(!studyReady){
  summarizeStudy()
  $('speedReference').onchange=e=>{compareGoal=+e.target.value;flightSummary();studyPlot()}
  for(const b of document.querySelectorAll('[data-compare]'))b.onclick=()=>{studyWeight=+b.dataset.compare;loadStudy()}
  for(const b of document.querySelectorAll('[data-plot]'))b.onclick=()=>{
   compareKey=b.dataset.plot
   for(let other of document.querySelectorAll('[data-plot]'))other.classList.toggle('on',other===b)
   drawComparison()
  }
  for(let b of document.querySelectorAll('[data-motor]'))b.onclick=()=>{
   motorProfile=b.dataset.motor
   for(let other of document.querySelectorAll('[data-motor]'))other.classList.toggle('on',other===b)
   powerTables()
  }
  for(let b of document.querySelectorAll('[data-case]'))b.onclick=()=>retryCase(+b.dataset.case)
  $('comparePlot').onpointermove=e=>{compareHover=e.offsetX;drawComparison()}
  $('comparePlot').onpointerleave=()=>{compareHover=null;drawComparison()}
  studyReady=true
 }
 for(let b of document.querySelectorAll('[data-compare]'))b.classList.toggle('on',studyWeight===+b.dataset.compare)
 groundSummary();flightSummary();massPlot();wingPlot();spanTable();powerTables();extraComparisons();speedEnvelope();studyPlot()
}
