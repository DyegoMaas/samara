function summarizeStudy(){
 const all=report.v2.reduce((s,r)=>({lost:s.lost+r.lost,ok:s.ok+r.ok,n:s.n+r.n}),{lost:0,ok:0,n:0})
 const prefix='No perfil normal a 2,5 m/s, '+integer(all.ok)+' de '+integer(all.n)+' ensaios atenderam aos critérios.'
 const intro=all.lost?integer(all.lost)+' voos foram interrompidos.':'Todos terminaram sem queda.'
 showValue('headline',prefix+' '+intro)
 const ranges=[]
 for(const [w,n] of report.payload){
  if(n!==64)continue
  if(ranges.length&&ranges.at(-1)[1]===w-5)ranges.at(-1)[1]=w
  else ranges.push([w,w])
 }
 const intervals=ranges.map(([a,b])=>a===b?a+' g':a+' a '+b+' g')
 showValue('massEvidence','Todos os 64 casos passaram nos pontos de '+intervals.join(' e ')+', em passos de 5 g.')
}
function extraComparisons(){
 const i=studyWeight===150?0:1
 const nominal=preset(studyWeight,'standard')
 const rev=report.reversal.slice(3*i,3*i+3)
 table('reverseTable',['Perfil','Entrada<br>m/s','Até zero<br>s','Avanço<br>m','Até 90%<br>s'],rev.map((r,j)=>[profileNames[j],fmt(r.vExit),fmt(r.revZero),fmt(r.revDist),fmt(r.rev90)]))
 $('tryReverse').onclick=()=>replay(nominal,{scenario:16},'',false,'standard','along')
 const chase=report.chase.slice(2*i,2*i+2)
 showValue('followNote','Ao seguir a câmera, o piloto limita a velocidade de acordo com o giro. A 90°/s, a meta passa de 2,50 para 1,72 m/s. As duas linhas usam as mesmas 256 combinações de perturbações.')
 table('followTable',['Proteção','Aprovados','Pior mira','Pior altura'],chase.map((r,j)=>[j?'Ativa':'Desligada',r.ok+' / '+r.n,fmt(r.maxCam)+'°',fmt(r.maxHeight*100,1)+' cm']))
 $('tryChase').onclick=()=>{replay(nominal,{scenario:17},'',false,'standard','xy');setView('map')}
 const a=report.camera.filter(r=>r.weight===studyWeight&&r.yawTorque===38&&r.pan===90&&r.elevation===45)
 table('cameraTable',['Sequência','Mira RMS','Pico','Rolagem RMS'],a.map(r=>[r.rollFirst?'Rolagem → Elevação':'Elevação → Rolagem',fmt(r.camRms,3)+'°',fmt(r.camMax)+'°',fmt(r.rollRms,3)+'°']))
 const combined=combination.results.filter(r=>r.mass===studyWeight&&r.reference==='camera')
 table('yokeTable',['Perfil','Batente −110°','Batente −130°','Curso inferior usado','Pico de mira'],profileIds.map((mode,i)=>{
  const pair=combined.filter(r=>r.mode===mode)
  const pairButtons=pair.map(r=>'<button class="text-btn '+(r.end?'failed':'')+'" data-yoke="'+i+'" data-depth="'+r.pitchDown+'">'+(r.end?'Batente em '+fmt(r.time)+' s':'Concluído')+' ↗</button>')
  return [profileNames[i],...pairButtons,fmt(pair[1].low,1)+'°',fmt(pair[1].maxPointing)+'°']
 }))
 for(const b of document.querySelectorAll('[data-yoke]'))b.onclick=()=>{
  const tier=profileIds[+b.dataset.yoke]
  replay({...preset(studyWeight,tier),pitchDown:+b.dataset.depth},{scenario:19,goal:tier==='standard'?2.5:3.5},'',+b.dataset.depth!==130,tier,'mount')
 }
 const [shortMount,openMount,normalMount]=combination.stress.filter(r=>r.mass===studyWeight)
 showValue('manualEvidence','Repeti a sequência no perfil Rápido com '+openMount.count+' variações por suporte. O batente de −110° interrompeu '+shortMount.limit+' voos. Com −130°, '+openMount.completed+' terminaram e '+openMount.aimed+' também mantiveram a mira dentro das tolerâncias. O maior curso inferior foi '+fmt(Math.abs(openMount.lowest),1)+'°.')
 $('manualEvidence').textContent+=' Com o suporte aberto, a mira e a velocidade horizontal final de até 0,10 m/s ficaram dentro da tolerância em '+normalMount.stable+' casos no Normal e '+openMount.stable+' no Rápido.'
 $('manualCase').hidden=studyWeight!==209
 for(const button of document.querySelectorAll('[data-manual]'))button.onclick=()=>{
  const fast=button.dataset.manual==='delay',mode=fast?'rapid':button.dataset.manual,d=combination.exception,config={},mission={}
  for(const k in schema.Params)config[k]=d[k]
  for(const k in schema.Trial)mission[k]=d[k]
  if(mode==='standard')for(const key in selected.rapid['209'])config[key]=schema.Params[key]
  if(fast)config.delay=2
  replay(config,{...mission,scenario:19,goal:mode==='standard'?2.5:3.5,pan:90,elevation:45},'Comandos combinados · configuração 1107.',true,mode,'xy')
 }
 const sweeps=report.sweeps.filter(item=>item.nominal.weight===studyWeight)
 table('sweepRates',['Guinada','RMS nominal','Pico nominal','Pior pico perturbado','Aprovados'],sweeps.map(({pan,nominal:r,data:d,maxCam})=>[
  '<button class="text-btn" data-pan="'+pan+'">'+pan+'°/s ↗</button>',fmt(r.camRms,3)+'°',fmt(r.camMax)+'°',fmt(maxCam)+'°',d.ok+' / '+d.n
 ]))
 for(const b of document.querySelectorAll('[data-pan]'))b.onclick=()=>replay(nominal,{scenario:18,pan:+b.dataset.pan},'',false,'standard','error')
 const c=report.core.find(r=>r.weight===studyWeight&&r.scenario===12),free=report.free[i]
 showValue('releaseEvidence','Ao desligar a guinada por 3 s no pairado nominal, a altura variou até '+fmt(c.dz*100,2)+' cm. Após religar, a mira e o horizonte voltaram à faixa de 1° em '+fmt(c.recovery,3)+' s.')
 showValue('recapCamera','Com avanço, rajada e guinada livre, '+integer(free.recovered)+' de '+integer(free.n)+' voos recuperaram a mira. Em 95% dos casos, a recuperação levou até '+fmt(free.p95,3)+' s. A medição exige 0,5 s seguidos dentro da faixa.')
 $('tryRelease').onclick=()=>replay(nominal,{scenario:15},'',false,'standard','error')
 const two=report.corners.slice(2*i,2*i+2)
 showValue('cornerEvidence','Ao combinar os extremos de nove parâmetros, o maior consumo de pairado foi '+fmt(two[1].maxHover,1)+' W. Reserva mínima de '+fmt(two[0].minMargin*100,1)+'% com o teto de 42 W e '+fmt(two[1].minMargin*100,1)+'% com 52 W. Cada teto foi testado em 512 condições.')
 const dual=report.dual.slice(i*3,i*3+3)
 showValue('propEvidence','Na manobra com perturbações e hélice 3×3, a asa fixa passou em '+dual[0].ok+' de 256 casos. Com passo variável, passaram '+dual[1].ok+' de 256 com um motor e '+dual[2].ok+' de 256 com dois. Os dois motores recebem o mesmo comando de rotação.')
}
function modelEvidence(){
 const total=Object.values(report.counts).reduce((x,y)=>x+y,0)
 showValue('methodCases','A campanha reúne '+integer(total)+' casos, incluindo varreduras, configurações inviáveis e repetições numéricas. O navegador executa o mesmo núcleo em WebAssembly. O arquivo para download traz os parâmetros e a saída de cada caso.')
 showValue('marathon','Em 5 minutos de pairado simulado, a aeronave recebeu 30 sequências de vento e força externa enquanto movia a câmera. A tabela mostra o maior afastamento da origem e os erros médios quadráticos de posição e mira.')
 table('enduranceTable',['Massa','Pico XY','RMS XY','RMS altura','RMS mira'],report.endur.map(x=>[x.weight+' g',fmt(x.dr*100,1)+' cm',fmt(x.rmsR*100,1)+' cm',fmt(x.rmsZ*100,1)+' cm',fmt(x.camRms,2)+'°']))
 const top=k=>Math.max(...report.verify.map(r=>r[k]))
 showValue('numerics','Ao repetir seis voos com 64 faixas e passos de 0,25 ms, a diferença máxima foi de '+fmt(top('stop')*1000,1)+' ms na frenagem, '+fmt(top('dist')*1000,1)+' mm na distância e '+fmt(top('camMax'),3)+'° no pico de mira.')
 const pair=(name,series,n)=>[name,...[0,1].map(i=>integer(series[i].ok)+' / '+integer(n||series[i].n))]
 const d=report.departures
 table('moreChecks',['Verificação','150 g','209 g'],[
  pair('Rajadas durante um minuto',report.minutes),
  pair('Tolerâncias de montagem',report.built),
  pair('Sustentação −18% e arrasto da asa +20%',report.perimeter),
  pair('Partida com rotação fixa',[d[0],d[3]]),
  pair('Partida com rampa nos mesmos casos',[d[1],d[4]]),
  pair('Partida com rampa em novas condições',[d[6],d[7]])
 ])
}
function speedEnvelope(){
 const box=$('speedGrid'),base=studyWeight===150?0:3
 const data=report.speedGrid.slice(base,base+3)
 const heading=angle=>['leste','norte','oeste','sul'][angle/90]
 let html='<span>m/s</span>'+data[0].map((v,i)=>'<span>'+(i%4?'':v.goal)+'</span>').join('')
 for(let i=0;i<3;i++){
  html+='<span class="speed-name">'+profileNames[i]+'</span>'
  for(let [j,v] of data[i].entries()){
   const name=profileNames[i]+', '+fmt(v.goal)+' m/s, '+v.ok+' de 8 aprovados'
   html+='<button class="'+(v.ok===8?'ok':v.ok?'some':'none')+'" data-tier="'+i+'" data-speed="'+j+'" aria-label="'+name+'" title="'+name+'"></button>'
  }
 }
 box.innerHTML=html
 const mark=b=>{
  for(let el of box.querySelectorAll('button'))el.classList.toggle('selected',el===b)
  const i=+b.dataset.tier,r=data[i][+b.dataset.speed]
  const summary=profileNames[i]+' · '+fmt(r.goal)+' m/s · '+r.ok+'/8 aprovados'
  const details='Entrada a '+fmt(r.vExit)+' m/s para '+heading(r.angle)+'. '+(r.stop<0?'Sem parada estável.':'Parada em '+fmt(r.stop)+' s e '+fmt(r.dist)+' m.')+(r.ok===8?'':' Fora da faixa em '+explain(r.reason).toLowerCase()+'.')
  $('speedCaption').innerHTML='<b>'+summary+'</b><br>'+details
  $('trySpeed').onclick=()=>replay(preset(studyWeight,profileIds[i]),{scenario:3,goal:r.goal,angle:r.angle,heading0:r.heading0},summary+'. '+details,false,profileIds[i],'along')
 }
 for(const b of box.querySelectorAll('button'))b.onclick=()=>mark(b)
 let top=report.vMax.slice(base,base+3)
 mark(box.querySelector('[data-tier="1"][data-speed="'+Math.round((top[1].speed-1)*4)+'"]'))
 table('speedLimits',['Perfil','Meta<br>8 de 8','Aceleração<br>máxima','Freada<br>máxima'],top.map((r,i)=>[profileNames[i],fmt(r.speed)+' m/s',fmt(r.acc)+' m/s²',fmt(r.brake)+' m/s²']))
}
