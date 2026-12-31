// Replay the archived inputs. No trajectory samples are used to drive the simulation.
const wingGrams=Number((builds.rs.values.wing*1000).toFixed(2))
const seriesS1={
 load_g:['Carga adicional','g','Massa colocada no centro do módulo inferior.','alt',40],
 wing_g:['Massa da asa','g','Asa completa. O motor desliza no braço e a bateria na lança. A marca de '+fmt(wingGrams,2)+' g usa o valor do CAD sem arredondar.','rpm',wingGrams],
 pack_g:['Massa da bateria 3S','g','Mesma capacidade e volume. A bateria e o motor mudam de posição para recuperar o equilíbrio.','rpm',59],
 yaw_rpm:['N20 em vazio','rpm','Velocidade livre a 5 V. Torque de bloqueio mantido em 6 mN·m. O eixo precisa acompanhar o giro da asa durante a varredura.','error',550],
 hinge_mNm:['Torque do passo','mN·m','Teto no eixo da asa. Mantemos o tempo de resposta e a velocidade máxima do servo.','hinge',145],
 unseen_ms:['Atraso desconhecido','ms','O piloto compensa 4 ms. O atraso real do motor e do passo varia de 0 a 24 ms.','x',20],
 known_ms:['Atraso compensado','ms','Atraso fixo do motor e do passo, informado ao piloto. Compare com o mesmo valor em Atraso desconhecido.','x',20],
 terminal_V:['Tensão da 3S','V','Tensão constante nos terminais sob carga. Os limites de corrente e potência continuam ativos.','upperW',10.5],
 gust_ms:['Rajada lateral','m/s','Pulso de vento de 0,8 s, perpendicular à trajetória.','drift',1],
 camera_dps:['Giro de câmera','°/s','Comando de guinada contínua durante quatro segundos.','error',60],
 power_W:['Potência no ESC','W','Teto no ESC. Os limites de corrente e rotação continuam ativos.','motor',95],
 offset_mm:['Excentricidade','mm','Desvio radial do centro de massa no eixo da asa.','lean',0],
 range_mm:['Erro de distância','mm','Deslocamento constante na leitura de altura.','alt',0],
 drag_uNms:['Atrito da junta','µN·m·s','Resistência viscosa relativa entre a asa e o módulo.','spin',3],
 sprint:['Arrancada e freada','m/s','Ar calmo, sem mover a câmera. A barra separa o limite imposto em m/s² da meta em m/s.','along','4.5/3']
}
const motorIds=['rs','mt']
const trialLabel=v=>String(v).replaceAll('.',',')
const caseTitle=(k,v)=>seriesS1[k][0]+' · '+trialLabel(v)+' '+seriesS1[k][1]
const statusCode=r=>r.status==='pass'?0:r.status==='outside'?1:r.status==='excluded'?3:2
const targetsS1={aim:'mira',stroke:'curso do trem',clearance:'folga',height:'altura',drift:'desvio lateral',impact:'toque',lean:'inclinação',speed:'velocidade',brake:'parada',flow:'fluxo óptico'}
const statusName=['Dentro da meta','Fora da meta','Interrompido','Fora do curso']

function weighedSample(id,key,value){
 if(key!=='wing_g'&&key!=='pack_g')return null
 const type=builds[id].params.hardware
 const {nominal}=getScale(engine.weigh,type,'')
 nominal[key==='wing_g'?2:3]=Math.round(value*100)
 return getScale(engine.weigh,type,nominal.join('-'))
}

function useS1Run(id,k,v,running=true){
 const cycle=k==='cycles',sprint=k==='sprint'
 pausedByPage=false;airStart=false
 const weighing=weighedSample(id,k,v)
 if(weighing&&!weighing.fits)return
 setupFlight(id,'standard',cycle?20:21,false,weighing)
 if(k==='holdout'){
  custom=true
  replayingGround=true
  const {index,draw}=s1Data.example
  for(const [key,value] of Object.entries(draw)){
   if(key in schema.Params)params[key]=value
   else options[key]=value
  }
  eventName='Validação · caso '+index+'. Mesmas perturbações nos dois motores. Troque de missão para restaurar o projeto.'
 }
 if(k in seriesS1){
  custom=true
  if(k==='load_g')params.load+=v*.001
  if(k==='yaw_rpm')params.freeRpm=v
  if(k==='hinge_mNm')params.hingeTorque=v
  if(k==='terminal_V')params.voltage=v
  if(k==='unseen_ms'||k==='known_ms'){
   params.delay=v;params.mismatch=+(k==='unseen_ms')
  }
  if(k==='offset_mm')params.imbalance=v*.001
  if(k==='gust_ms')options.wind=v
  if(k==='range_mm')params.rangeBias=v*.001
  if(k==='camera_dps')options.pan=v
  if(k==='power_W')params.watts=v
  if(k==='drag_uNms')params.jointFriction=v
  if(sprint){
   const [limit,goal]=v.split('/').map(Number)
   params.accel=limit
   Object.assign(options,{goal,pan:0,elevation:0,wind:0,burst:0})
   replayingGround=true
  }
  eventName=caseTitle(k,v)+'. '+(sprint?'Ar calmo, câmera nivelada. Troque de missão para restaurar o projeto.':'')
 }
 $('quantity').value=cycle?'gap':k==='holdout'?'alt':seriesS1[k]?.[3]||'along'
 $('rate').value='1'
 setView('orbit')
 resetFlight(running)
 location.hash='voo'
}

function centerS1(){
 const group=$('s1Strip'),point=group.querySelector('[aria-pressed="true"]')
 if(point)group.scrollLeft=point.offsetLeft-(group.clientWidth-74-point.offsetWidth)/2
}

function s1Study(){
 const models=s1Data.models
 const values=(m,unit='',precision=1)=>fmt(m,precision)+unit
 const item=(title,value)=>'<div><span>'+title+'</span><b>'+value+'</b></div>'
 const action=(id,which,label)=>'<button data-airframe="'+id+'" data-flightplan="'+which+'">'+label+'</button>'
 $('s1Count').textContent=integer(s1Data.count+s1Data.bench)
 $('s1Seed').textContent=integer(s1Data.seed)
 $('s1Compare').innerHTML=motorIds.map(id=>{
  const {standard:r,hover60:quiet}=models[id].missions
  const minutes=Math.min(.8*11.1*.65/quiet.upperWh,.8*7.4*.45/quiet.lowerWh)
  return '<article class="card"><div class="study-title"><h2>EMAX '+builds[id].motor+'</h2><b>'+values(r.weight,' g')+'</b></div>'+
   '<div class="sample-grid">'+item('Sai do chão',values(r.liftOff,' s',2))+item('Asa no pairado',values(r.holdSpin,' rpm',0))+
   item('Hélice no pairado',integer(Math.round(r.holdProp))+' rpm')+item('Até a reserva¹',values(minutes,' min'))+
   item('Pico no 3S',values(r.busPeak,' A'))+item('Freada · distância',values(r.dist,' m',2))+
   item('Altura · erro máx.',values(r.moveDz*100,' cm'))+item('Mira · erro máx.',values(r.moveMax,'°'))+'</div>'+
   '<div class="study-buttons">'+action(id,'standard','▶ Missão de 20 s')+action(id,'cycles','Dois pousos')+'</div></article>'
 }).join('')
 $('s1Variation').innerHTML=motorIds.map(id=>{
  const m=models[id],pct=n=>(n*100/m.varied).toFixed(3)+'%'
  return '<div class="sample-share"><b>'+builds[id].motor+'</b><span class="split-bar" aria-hidden="true"><i style="width:'+pct(m.passed)+'"></i><i style="width:'+pct(m.completed-m.passed)+'"></i></span>'+
   '<div>'+integer(m.passed)+' aprovadas · '+integer(m.completed)+' concluídas de '+integer(m.varied)+'</div></div>'
 }).join('')
 const holdout=s1Data.holdout
 $('holdoutSeed').textContent=integer(holdout.seed)
 $('holdoutReport').innerHTML=motorIds.map(id=>{
  const {baseline:a,selected:b}=holdout.models[id]
  return '<div class="study-row"><b>'+builds[id].motor+'</b><div class="sample-grid">'+
   item('Aprovadas antes',integer(a.passed))+item('Aprovadas agora',integer(b.passed))+
   item('Interrupções antes',models[id].varied-a.completed)+item('Interrupções agora',models[id].varied-b.completed)+
   item('Desvio P95 antes',values(a.p95.moveCross*100,' cm'))+item('Desvio P95 agora',values(b.p95.moveCross*100,' cm'))+'</div></div>'
 }).join('')+'<p class="small">Em 95% dos voos concluídos, o desvio lateral máximo ficou até o valor P95 indicado. O manual traz as demais métricas e as ressalvas.</p>'
 if(s1Data.example){
  const r=s1Data.example
  $('holdoutReplay').innerHTML='<h3>Investigue o caso '+r.index+'</h3><p>O '+builds[r.model].motor+
   ' tocou o piso a '+values(r.impact,' m/s',2)+'. A compressão chegou a '+values(1000*r.stroke,' mm',2)+
   '. '+reason[r.end]+'. Reproduza com os dois motores para comparar.</p><div class="study-buttons">'+
   motorIds.map(id=>action(id,'holdout','▶ '+builds[id].motor)).join('')+'</div>'
 }
 const s=$('s1Series')
 s.innerHTML=Object.entries(seriesS1).map(([key,v])=>'<option value="'+key+'">'+v[0]+' ('+v[1]+')</option>').join('')
 let chosen
 function inspect(i){
  const key=s.value
  const value=models.rs.sweep[key][i].value
  chosen=value
  for(const b of $('s1Strip').querySelectorAll('button'))b.setAttribute('aria-pressed',+b.dataset.sample===i)
  $('s1Read').innerHTML='<h3>'+caseTitle(key,value)+'</h3>'+motorIds.map(id=>{
   const r=models[id].sweep[key][i]
   const c=statusCode(r)
   const scale=weighedSample(id,key,value)
   const mount=scale?1000*(builds[id].values.motorX+scale.dx):0
   const pack=scale?1000*(builds[id].values.packStation+scale.station):0
   const warning=r.refinement==='outside'?'Passos menores saem da meta.':r.refinement?'O motivo da interrupção varia com o passo.':''
   const label=c===3?'Fora do curso verificado':r.end?(reason[r.end]||statusName[c])+' · '+fmt(r.time)+' s':r.missed.length?'Rever '+r.missed.map(k=>targetsS1[k]).join(', '):statusName[c]
   const motion=item('Cruzeiro',fmt(r.vCruise)+' m/s')+item('Até parar',r.stop<0?'Sem parada':fmt(r.dist)+' m')
   const error=item('Erro de altura',fmt(r.moveDz*100,1)+' cm')+item('Erro de mira',fmt(r.moveMax,1)+'°')
   const side=item('Desvio lateral',fmt((r.moveCross||0)*100,1)+' cm')
   const dynamic=key==='known_ms'||key==='unseen_ms'?side+item('Duração',fmt(r.time,2)+' s'):
    item('Aceleração',fmt(r.acc)+' m/s²')+item('Frenagem',fmt(r.brake)+' m/s²')
   const dimensions=scale?item('Massa total',fmt(r.weight,2)+' g')+item('Motor X',fmt(mount,2)+' mm')+
    item('Estação 3S',fmt(pack,2)+' mm'):''
   const data=scale?dimensions+(r.end?'':motion+side):r.end?(r.moveCross?side:''):dynamic+motion+error
   const detail=c===3?'<div class="weigh-link"><a href="projeto.html?motor='+id+'&balanca='+scale.query+'#calibrate">Rever pesos ↗</a></div>':action(id,'sample','▶ Reproduzir')
   return '<div class="study-row"><div><b>'+builds[id].motor+'</b><div class="s1-label shade'+c+'">'+label+'</div>'+(warning?'<small class="step-warning">'+warning+'</small>':'')+'</div>'+
    '<div class="sample-grid">'+data+'</div>'+detail+'</div>'
  }).join('')
 }
 function changeSeries(){
  const key=s.value,[,unit,hint,,initial]=seriesS1[key]
  const rows=models.rs.sweep[key]
  $('clearanceLabel').hidden=!['wing_g','pack_g'].includes(key)
  $('s1Axis').textContent=hint+' Selecione um ponto para comparar os motores.'
  $('s1Strip').innerHTML=motorIds.map(id=>{
   const points=models[id].sweep[key].map((r,i)=>{
    const c=statusCode(r),v=trialLabel(r.value)
    const label=builds[id].motor+' · '+v+' '+unit+' · '+statusName[c]
    return '<button data-sample="'+i+'" class="shade'+c+'" aria-label="'+label+'" title="'+label+'"><span>'+['✓','△','×','—'][c]+'</span>'+v+'</button>'
   }).join('')
   return '<div class="sample-track"><b>'+builds[id].motor+'</b>'+points+'</div>'
  }).join('')
  const start=Math.max(0,rows.findIndex(r=>r.value===initial))
  inspect(start)
  centerS1()
 }
 $('s1Strip').onclick=e=>{
  const b=e.target.closest('[data-sample]')
  if(b)inspect(+b.dataset.sample)
 }
 s.onchange=changeSeries
 $('s1Results').onclick=e=>{
  const b=e.target.closest('[data-flightplan]')
  if(b)useS1Run(b.dataset.airframe,b.dataset.flightplan==='sample'?s.value:b.dataset.flightplan,chosen)
 }
 const query=new URLSearchParams(location.search)
 const series=query.get('serie')
 if(Object.hasOwn(seriesS1,series))s.value=series
 changeSeries()
}
