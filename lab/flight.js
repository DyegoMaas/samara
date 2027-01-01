let p,s,playing=false,historyData=[],weight=150,profile='standard',params=preset(150,'standard'),options={goal:2.5,wind:2,pan:90,elevation:45,angle:90},trial
let scenario=0,airStart=false,external=true,custom=false,done=false,locked=true,assist=true,home=false,gustAt=-1,pausedByPage=false
let verticalSpeed=1,canvasDirty=true,currentTab='voo',eventName='',notices='',replayingGround=false
let calibrated=null
let ticks=0,lastTime=0,carry=0,lastHUD=0,nextSample=10,groundIdle=0
const reason={1:'Estrutura tocou o solo',2:'Inclinação fora do limite',3:'Fora do modelo',4:'Fim de curso do gimbal',5:'Rotação insuficiente',6:'Sem decolagem',7:'Curso do trem esgotado',8:'Dois pousos incompletos',9:'Pouso por reserva de energia',10:'Missão sem pouso válido',11:'Sem espaço para o contrapeso',12:'Hélice fora da asa',13:'Inércia incompatível',14:'Sem equilíbrio calculável',15:'Módulo sem folga para girar'}
const phaseName={parked:'No solo',starting:'Partida',flying:'Em voo',approach:'Pousando',braking:'Freando asa'}
const held=new Map()
const controls=[...document.querySelectorAll('[data-key]')]
const available=new Set(controls.map(b=>b.dataset.key))
const down=key=>+[...held.values()].includes(key)
const names=Object.fromEntries([...$('scenario').options].map(o=>[o.value,o.text]))
// The panel refreshes many times per second, so unchanged text and markup leave the DOM alone.
function showValue(id,value){
 const el=$(id),text=String(value)
 if(el.textContent!==text)el.textContent=text
}
const markup=new Map()
function showMarkup(id,html){
 if(markup.get(id)===html)return
 markup.set(id,html);$(id).innerHTML=html
}
const writeMetric=(id,value,unit,d=2)=>showMarkup(id,fmt(value,d)+' <small>'+unit+'</small>')
let preferredReference='camera'
function updateReference(hasCamera){
 const selector=$('reference')
 if(!selector.disabled)preferredReference=selector.value
 selector.value=hasCamera?preferredReference:'north'
 selector.disabled=!hasCamera
}
function setPerspective(outside){
 external=outside||!params.load
 $('outside').setAttribute('aria-pressed',external)
 $('onboard').setAttribute('aria-pressed',!external)
 $('onboard').disabled=!params.load
 $('fpv').setAttribute('aria-label',external?'Visão em terceira pessoa':'Imagem simulada da câmera no gimbal')
 canvasDirty=true
}
function selectedFlight(){
 return !scenario&&airStart?'air':String(scenario)
}
// Free flight needs a positive pan rate and a tilt limit, even after a replay that held the camera still.
function restoreAim(){
 trial.pan=Math.abs(trial.pan)||60
 if(trial.elevation===0)trial.elevation=40
}
function resetFlight(running=false){
 playing=false;releaseControls();lastTime=performance.now();carry=ticks=groundIdle=0;nextSample=10;home=false;gustAt=-1
 done=false;locked=true
 trial={...schema.Trial,...options,scenario,assist:+assist}
 if(scenario===21)Object.assign(trial,{start:6,span:3,burst:replayingGround?options.burst:0})
 if(params.hardware){
  trial.returnElevation=60
  if(!scenario||scenario===19)restoreAim()
 }
 engine.start(params,scenario===19?{...trial,scenario:0,duration:11.9}:trial,scenario?'reference':airStart?'air':'ground')
 s=engine.read()
 p={...params,R:params.radius,m:s.mass,upper:s.upper,lower:s.lower,payload:params.load}
 historyData=[sampleRow(s,trial)]
 playing=running&&!s.end
 $('scenario').value=selectedFlight()
 for(const b of document.querySelectorAll('[data-view=close]'))b.disabled=!params.load
 $('seek').max=s.duration
 $('timeline').hidden=!scenario
 $('scenarioInfo').hidden=!!scenario
 $('timeEnd').textContent=fmt(s.duration,0)+' s'
 setPerspective(external)
 $('lock').disabled=$('north').disabled=!params.load
 for(const option of $('quantity').options)option.disabled=!s.skid&&['support','gap','compression'].includes(option.value)
 if($('quantity').selectedOptions[0]?.disabled)$('quantity').value='alt'
 $('movePad').disabled=!assist||s.end>=11
 $('aimPad').disabled=!params.load||s.end>=11
 updateReference(params.load>0)
 for(const el of controls)el.disabled=el.dataset.key.startsWith('Arrow')?!params.load:!assist
 $('vehicle').value=String(weight)
 for(const link of document.querySelectorAll('[data-hardware]')){
  const query=calibrated?.query?'&balanca='+calibrated.query+'#calibrate':''
  link.setAttribute('href',link.getAttribute('href').split('?')[0]+(params.hardware?'?motor='+weight+query:''))
 }
 $('legacyProfile').hidden=!!params.hardware
 $('buildSummary').hidden=$('powerBus').hidden=!params.hardware
 document.body.classList.toggle('physical',!!params.hardware)
 showValue('buildMass',fmt(s.mass*1000,1)+' g')
 $('openScale').href='projeto.html?motor='+(params.hardware?weight:'rs')+(calibrated?.query?'&balanca='+calibrated.query:'')+'#calibrate'
 showValue('buildSpan',fmt(p.R*1000,0)+' mm')
 $('jumpResults').textContent=params.hardware?'Ensaios S1 ↗':'Ver ensaios ↗'
 for(const b of document.querySelectorAll('[data-profile]'))b.classList.toggle('on',profile===b.dataset.profile)
 $('design').querySelector('span').textContent=custom?fmt(1000*s.mass,0)+' g · Editar':'Ajustar projeto'
 $('design').setAttribute('aria-label','Ajustar projeto de '+fmt(1000*s.mass,0)+' g')
 if(!params.load&&focus)setView('orbit')
 let notes=[]
 if(scenario===19)notes.push('Sequência de WASD, I/K e setas com referência na câmera. Curso mecânico inferior de '+fmt(params.pitchDown,0)+'°. Cada comando manual assume o voo.')
 if(scenario===18)notes.push('Guinada a '+fmt(trial.pan,0)+'°/s. Elevação até '+(params.hardware?'+40° e −60°':'+55° e −78°')+', com rajada e frenagem.')
 if(scenario===17)notes.push('O piloto segue o azimute comandado durante 15 s, inverte a curva duas vezes e recebe vento lateral.')
 if(scenario===15)notes.push('Guinada livre de 1 a 4 s durante a arrancada. A câmera tenta retomar a mira na frenagem.')
 if(eventName)notes.push(eventName)
 if(params.load&&trial.pan>120&&scenario!==18)notes.push('Giro rápido. Acima de 120°/s, a mira pode exceder a tolerância na inversão de sentido.')
 if(profile==='edge')notes.push('Perfil limite. Pode perder o controle com pequenas variações dos atuadores.')
 if(profile==='rapid'&&s.mass>.215)notes.push('Ajuste rápido fora das massas de referência.')
 if(!params.shaftModel)notes.push('Atuadores simplificados, sem inércia de passo nem curva de torque da junta.')
 if(!assist)notes.push('Piloto automático desligado. Comandos de translação indisponíveis.')
 if(s.end)notes.push(reason[s.end]+'. Revise a massa, a posição dos motores e a geometria.')
 else if(s.share>.85)notes.push('Reserva de potência inferior a 15% no equilíbrio inicial.')
 if(params.mode===0)notes.push('Asa fixa. O motor tangencial faz todo o controle cíclico.')
 if(s.skid&&!params.load)notes.push('Sem o módulo, o centro de massa muda. Em 100 g, o ajuste padrão perdeu estabilidade no ensaio Dois pousos. Com aro de 22 cm e rampa de 3 s, o ensaio terminou.')
 if(calibrated?.query){
  const dim=builds[weight].values
  notes.push('Pesagens da bancada · Motor X '+fmt(1000*(dim.motorX+calibrated.dx),2)+' mm · 3S '+fmt(1000*(dim.packStation+calibrated.station),2)+' mm. Ensaios arquivados usam o projeto de referência.')
 }else if(custom&&!eventName)notes.push('Projeto modificado. Os resultados arquivados correspondem ao projeto de referência.')
 notices=notes.join(' ')
 const holder=$('notice');holder.hidden=!notices;holder.textContent=notices
 if(playing&&!scenario&&s.stage==='parked')startRotor()
 canvasDirty=true;refresh(true)
}
function setupFlight(w,mode,test,running=false,readings=null){
 weight=w;profile=mode;params=preset(w,mode);scenario=+test
 calibrated=readings?.query&&readings.fits?readings:null
 if(calibrated)Object.assign(params,calibrated.changes)
 custom=!!calibrated;assist=true;eventName='';replayingGround=false
 options={...schema.Trial,angle:90,goal:mode==='standard'?2.5:3.5}
 if(params.hardware)Object.assign(options,{goal:params.speed,wind:1,pan:60,elevation:40,skid:.110})
 verticalSpeed=params.hardware?.65:1
 resetFlight(running)
}
function takeControl(){
 if(!scenario)return
 airStart=scenario!==20&&scenario!==21
 if(params.hardware)restoreAim()
 locked=!!s.locked;scenario=0;trial.scenario=0;engine.manual()
 $('scenario').value=selectedFlight()
 $('timeline').hidden=true;$('scenarioInfo').hidden=false
 eventName='';done=false;$('notice').hidden=true
}
function sequenceKeys(){
 let t=ticks
 for(const [length,keys] of combination.steps){
  if(t<length)return new Set([...keys].map(c=>({'<':'ArrowLeft','>':'ArrowRight','^':'ArrowUp','v':'ArrowDown'})[c]||'Key'+c))
  t-=length
 }
 return new Set()
}
function applyInput(){
 if(scenario&&scenario!==19)return
 if(scenario===19&&ticks%10)return
 const input=scenario===19?sequenceKeys():null
 const value=key=>input?+input.has(key):down(key)
 let yawStick=value('ArrowLeft')-value('ArrowRight'),tiltStick=value('ArrowUp')-value('ArrowDown')
 if(!input){
  yawStick=clamp(yawStick-aimStick.x,-1,1)
  tiltStick=clamp(tiltStick+aimStick.y,-1,1)
 }
 let pan=yawStick*trial.pan,tilting=tiltStick*trial.elevation
 if(home){
  pan=clamp(-s.aim/rad*7,-trial.pan,trial.pan)
  tilting=clamp(-s.elevation/rad*7,-trial.elevation,trial.elevation)
  if(Math.abs(s.aim)+Math.abs(s.elevation)<.0002)home=false
 }
 let x=value('KeyD')-value('KeyA'),y=value('KeyW')-value('KeyS')
 if(!input){x+=moveStick.x;y+=moveStick.y}
 const scale=trial.goal/Math.max(1,hypot(x,y))
 const a=controlHeading()
 const vx=(x*cos(a)-y*sin(a))*scale,vy=(x*sin(a)+y*cos(a))*scale
 const z=(value('KeyI')-value('KeyK'))*verticalSpeed
 let elapsed=s.t-gustAt
 const wind=gustAt>=0?clamp(Math.min(elapsed,.8-elapsed)*10,0,1)*trial.wind:0
 engine.drive(vx,vy,z,pan,tilting,+locked,+assist,1,-wind,0,0,+((scenario===19||$('reference').value==='camera')&&params.load>0&&locked))
}
function controlHeading(){
 if(!params.load||(scenario!==19&&$('reference').value!=='camera'))return 0
 return (scenario?s.locked:locked)?s.aim:s.heading
}
function sample(){
 let row=sampleRow(s,trial,historyData.at(-25))
 historyData.push(row)
 if(historyData.length>18000)historyData.splice(0,3000)
}
function advance(n){
 if(s.end||done)return
 let limit=scenario?Math.round(s.duration*1e3):Infinity
 let finish=Math.min(ticks+n,limit)
 while(ticks<finish){
  const step=Math.min(finish,nextSample)-ticks
  applyInput()
  const braking=s.stage==='braking'
  engine.advance(step)
  ticks+=step
  s=engine.read()
  if(s.end||ticks>=nextSample){
   sample();nextSample+=10
  }
  if(s.end)break
  if(!scenario&&s.stage==='parked'){
   const busy=held.size||home||aimStick.x||aimStick.y||s.t-gustAt<.8
   groundIdle=busy?0:groundIdle+step
   if((braking||groundIdle>=400)&&(!params.hardware||s.rpm<1)){
    playing=false;groundIdle=0;releaseControls();break
   }
  }
 }
 if(s.end||ticks>=limit){playing=false;done=!s.end;releaseControls()}
 canvasDirty=true
}
function startRotor(){
 groundIdle=0;engine.takeoff();s=engine.read()
}
function landingAction(){
 if(!s.skid||s.end||done||!['flying','starting','approach'].includes(s.stage))return
 takeControl()
 if(s.stage==='approach')startRotor()
 else{engine.land();s=engine.read()}
 playing=true;lastTime=performance.now()
 refresh(true)
}
function playPause(){
 if(s.end>=11)return
 if(done||s.end)resetFlight(true)
 else if(!scenario&&s.stage==='parked'){startRotor();playing=true;lastTime=performance.now()}
 else{playing=!playing;lastTime=performance.now();if(!playing)releaseControls()}
 refresh(true)
}
function press(source,key){
 if(!available.has(key)||s.end>=11)return
 if(key.startsWith('Arrow')?!params.load:!assist)return
 if(s.end||done)resetFlight()
 takeControl()
 if(key==='KeyI'&&(s.stage==='parked'||s.stage==='approach'))startRotor()
 held.set(source,key)
 if(key.startsWith('Arrow')){home=false;locked=true}
 if(!playing){lastTime=performance.now();playing=true}
 refresh(true)
}
function beginManual(){
 if(s.end>=11)return false
 if(s.end||done)resetFlight()
 takeControl();if(!playing)lastTime=performance.now()
 playing=true
 return true
}
function reserve(){
 return params.hardware&&(s.upperWh>=.8*11.1*.65||s.lowerWh>=.8*7.4*.45)
}
function scenarioAction(){
 if(s.end)return reason[s.end]
 if(done)return 'Ensaio concluído'
 if(reserve())return 'Reserva · pouso automático'
 if(s.stage==='parked'&&params.hardware&&s.rpm>1)return 'Giro residual · '+fmt(s.rpm,0)+' rpm'
 if(s.stage==='parked')return s.stats.landings?fmt(s.stats.landings,0)+(s.stats.landings===1?' pouso':' pousos'):'Apoio '+fmt(s.support)+' N'
 if(s.stage==='starting'||s.stage==='braking')return fmt(s.rpm,0)+' rpm'
 if(s.stage==='approach')return s.xy>.35?'Freando':'Folga '+fmt(s.gap)+' m'
 if(s.stage==='flying'&&s.liftOff>=0&&s.t-s.liftOff<2.3&&s.gap<.86&&s.avg[2]>=0)return 'Subindo'
 if(scenario===21)return s.t<6?'Pairando':s.t<7?'Avançando':s.t<9?'Avanço e varredura':s.t<11?'Freada e varredura':'Aproximação'
 if(scenario===20)return Math.abs(s.pan)>.01?'Girando a câmera':'Mantendo posição'
 if(!scenario&&params.hardware&&s.stage==='flying'&&!s.flowReady)return 'Sem fluxo óptico'
 if(!scenario)return !assist?'Sem assistência':!playing?'':hypot(...s.wind)>.02?'Rajada lateral':hypot(...s.command)>.1?'Comando manual':s.xy>.16?'Freando':'Mantendo posição'
 if(s.guide)return 'Acelerando na guia'
 if(scenario===5||scenario===13)return s.t>0?'Subida assistida':'Partida'
 let elapsed=s.t-trial.start
 if(elapsed<0)return 'Pairado inicial'
 if(scenario===8)return 'Motor desligado'
 if(scenario===12||scenario===15)return elapsed<3?'Guinada livre':'Retomando a mira'
 if(hypot(...s.wind)>.01)return scenario===14?'Vento sustentado':'Rajada lateral'
 if(hypot(...s.push)>.001)return 'Impulso externo'
 if(scenario===19)return ticks<8700?'Comandos combinados':'Estabilização'
 if(scenario===18)return elapsed<1.6?'Olhando para cima':elapsed<2?'No limite superior':elapsed<5.6?'Olhando para baixo':elapsed<6?'No limite inferior':elapsed<6+trial.returnElevation/45?'Nivelando a câmera':'Mantendo posição'
 if(scenario===16)return elapsed<trial.span?'Avançando':elapsed<2*trial.span?'Comando invertido':'Frenagem'
 if(scenario===17)return elapsed<15?'Seguindo a mira':'Frenagem'
 if(scenario===7)return elapsed<12?'Trajetória em oito':'Frenagem'
 if([3,6,9].includes(scenario))return elapsed<trial.span?(scenario===6?'Subida':s.xy>.9*trial.goal?'Cruzeiro':'Arrancada'):hypot(...s.avg)>.15?'Frenagem':'Recuperação'
 if(Math.abs(s.pan)+Math.abs(s.tilting)>.01)return 'Varredura da câmera'
 return 'Mantendo posição'
}
function activeKeys(){
 if(scenario===19)return sequenceKeys()
 if(!scenario)return new Set(held.values())
 let keys=new Set(),x=s.command[0],y=s.command[1],z=s.command[2]
 if(scenario===17){y=hypot(x,y);x=0}
 if(Math.abs(x)>.1)keys.add(x>0?'KeyD':'KeyA')
 if(Math.abs(y)>.1)keys.add(y>0?'KeyW':'KeyS')
 if(Math.abs(z)>.1)keys.add(z>0?'KeyI':'KeyK')
 if(s.pan)keys.add(s.pan>0?'ArrowLeft':'ArrowRight')
 if(s.tilting)keys.add(s.tilting>0?'ArrowUp':'ArrowDown')
 return keys
}
function keyStatus(){
 const keys=activeKeys()
 for(const b of controls)b.classList.toggle('on',keys.has(b.dataset.key))
 $('gust').classList.toggle('on',hypot(...s.wind)>.01)
 const lock=scenario?!!s.locked:locked
 $('lock').classList.toggle('on',lock)
 showValue('lock',lock?'Liberar giro':'Estabilizar')
 showValue('camState',!params.load?'Sem módulo':lock?'Gimbal ativo':'Guinada livre')
 $('camState').style.color=lock?'':'#ffbf85'
}
function refresh(force=false){
 if(currentTab!=='voo'||!s)return
 if(force)forgetLayout()
 if(canvasDirty||force){
  if(!document.body.classList.contains('enlarged'))scene()
  chaseView()
  canvasDirty=false
 }
 const now=performance.now()
 if(!force&&playing&&now-lastHUD<65)return
 lastHUD=now
 $('play').disabled=$('step').disabled=s.end>=11
 const coasting=params.hardware&&['braking','parked'].includes(s.stage)&&s.rpm>1
 $('coast').hidden=!coasting
 if(coasting)showValue('coast','Asa girando · '+fmt(s.rpm,0)+' rpm')
 const ready=!scenario&&s.stage==='parked'
 showMarkup('play',s.end||done?'<span>↺</span>Repetir':ready?'<span>▲</span>Decolar':playing?'<span>Ⅱ</span>Pausar':s.t>0?'<span>▶</span>Retomar':'<span>▶</span>Iniciar')
 $('land').hidden=!!scenario||!s.skid
 $('land').disabled=!!s.end||reserve()||ready||s.stage==='braking'
 showValue('land',s.stage==='starting'?'Parar':s.stage==='approach'?'Arremeter':'Pousar')
 $('land').title=$('land').textContent+' (L)'
 showValue('scenarioInfo',s.skid?'I / K altura · L pouso · V câmera':'WASD para voar · setas para mirar')
 showValue('clock',fmt(s.t)+' s')
 if(scenario)$('seek').value=s.t
 $('badge').className=s.end||coasting?'alert':playing?'go':done?'done':''
 showValue('badge',s.end?'Interrompido':done?'Concluído':ready||playing?phaseName[s.stage]||'Em voo':'Pausado')
 showValue('liveHint',scenarioAction())
 keyStatus()
 showValue('fpvTilt',external?fmt(s.rpm,0)+' rpm':fmt(s.pitch,1)+'°')
 const clearance=s.gap<.1?fmt(s.gap*100,1)+' cm':fmt(s.gap)+' m'
 showValue('fpvAlt',external&&s.skid?(params.hardware?'Pés ':'Aro ')+clearance:fmt(s.pos[2])+' m')
 showValue('stickHeight',fmt(s.pos[2])+' m')
 showValue('stickSpeed',fmt(s.xy)+' m/s')
 showValue('aimError',params.load?fmt(s.error)+'°':'—')
 showValue('relative',params.load?fmt(s.relative,0)+' rpm':'—')
 showValue('joint',params.load?fmt(s.drive,1)+' mN·m':'—')
 showValue('roll',params.load?'Rolagem '+fmt(s.roll)+'°':'')
 writeMetric('height',s.pos[2],'m');writeMetric('speedXY',s.xy,'m/s');writeMetric('speedZ',s.avg[2],'m/s')
 writeMetric('rotor',s.rpm,'rpm',0);writeMetric('incline',s.incline,'°',1)
 writeMetric('power',s.total,'W',1)
 if(params.hardware){
  for(const [id,out,rem] of [['upperCell','batA',1-s.upperWh/(11.1*.65)],['lowerCell','batB',1-s.lowerWh/(7.4*.45)]]){
   $(id).value=100*clamp(rem,0,1)
   showValue(out,fmt($(id).value,1)+'%')
  }
  showValue('flowState',reserve()?'Reserva · pouso automático':s.flowReady?'Fluxo óptico ativo':s.stage==='parked'?'Apoio em quatro pés':'Sem fluxo óptico')
 }
 updateLog()
 if($('detail').open)updateReadings()
 drawHistory()
}
function animation(now){
 if(playing&&currentTab==='voo'){
  carry+=Math.min(100,Math.max(0,now-lastTime))*Number($('rate').value)
  let n=Math.floor(carry);carry-=n
  if(n)advance(n)
  refresh()
 }
 lastTime=now;requestAnimationFrame(animation)
}
