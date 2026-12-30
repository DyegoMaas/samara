const menus=[
 ['Veículo e módulo',[
  ['rotor','Rotor completo',80,155,1,'g',1000],
  ['load','Módulo com gimbal',0,240,1,'g',1000],
  ['gap','Separação dos centros',42,125,1,'mm',1000],
  ['spread','Baterias · distância lateral',20,155,1,'mm',1000],
  ['yawRadius','Raio de giração do módulo',10,45,1,'mm',1000],
  ['imbalance','Desalinhamento',-3,3,.1,'mm',1000]
 ],'A massa superior inclui asa, motores, eletrônica e duas baterias. Abaixo de 26 g disponíveis para as baterias, o modelo rejeita o equilíbrio. Módulo zero remove a câmera.'],
 ['Trem e partida',[
  ['skid','Diâmetro do aro',120,220,5,'mm',2000],
  ['ramp','Rampa da hélice',.8,3,.1,'s']
 ],'Voo livre e Dois pousos usam um aro com 18 mm de curso. Os 4 g do conjunto saem da massa do cubo. A rampa define o tempo para atingir o comando máximo de partida. A asa pode demorar mais para sair do solo.'],
 ['Asa única',[
  ['radius','Raio até a ponta',260,510,1,'mm',1000],
  ['chord','Corda média',45,125,1,'mm',1000],
  ['flare','Abertura da ponta',-1,1.3,.05,''],
  ['pitch','Incidência a 70%',6,20,.1,'°'],
  ['twist','Torção raiz–ponta',-8,14,.5,'°'],
  ['polar','Aerodinâmica',['Linear com estol','Cai et al. (2025)']],
  ['liftScale','Fator de sustentação',.7,1.3,.01,'×'],
  ['dragScale','Fator de arrasto',.7,1.6,.05,'×']
 ],'A asa começa a 50 mm do eixo. Abertura zero dá corda constante. Valores positivos alargam a ponta.'],
 ['Propulsão',[
  ['mode','Controle',['Só motor, asa fixa','Motor + passo cíclico','Dois motores + passo']],
  ['prop','Hélice',['GWS DD 3×3','GWS DD 4×2,5','GWS DD 4×4','Micro Invent 3,2×2,2']],
  ['hand','Sentido da hélice',{'-1':'Eixo −Y','1':'Eixo +Y'}],
  ['arm','Posição ao longo do raio',25,78,1,'%',100],
  ['watts','Teto elétrico total',6,85,1,'W'],
  ['shaftModel','Atuadores sob carga','boolean'],
  ['hingeTorque','Torque de passo',5,150,1,'mN·m'],
  ['hingeOffset','Braço aerodinâmico',-5,12,.5,'% corda',100],
  ['motorMs','Resposta do motor',8,100,1,'ms'],
  ['servoMs','Resposta do passo',3,30,1,'ms'],
  ['travel','Curso de passo ±',2,14,.5,'°'],
  ['slew','Velocidade do servo',100,900,10,'°/s']
 ],'Os dois motores giram em sentidos opostos em eixos paralelos. Ao alternar, a massa superior é ajustada em 12 g. A potência é dividida entre os dois. Sob carga, o torque disponível depende da velocidade e a asa reage ao movimento do servo.'],
 ['Junta e câmera',[
  ['pitchDown','Curso mecânico para baixo',80,145,1,'°'],
  ['rollFirst','Ordem dos eixos',['Guinada → elevação → rolagem','Guinada → rolagem → elevação']],
  ['freeRpm','Guinada em vazio',500,3000,50,'rpm'],
  ['yawTorque','Torque de guinada',0,55,.5,'mN·m'],
  ['camTorque','Torque dos outros eixos',.2,6,.1,'mN·m'],
  ['jointFriction','Atrito viscoso',0,80,1,'µN·m·s'],
  ['yawHz','Frequência da guinada',4,22,.5,'Hz'],
  ['camHz','Frequência da câmera',6,30,.5,'Hz'],
  ['pan','Velocidade de giro',15,360,5,'°/s'],
  ['elevation','Velocidade de elevação',10,75,5,'°/s']
 ],'A posição da lente acompanha os eixos físicos. A guinada é contínua. O curso mecânico é relativo ao suporte inclinado. A elevação comandada vai de −78° a +55°.'],
 ['Piloto e perturbações',[
  ['assist','Assistência de voo','boolean'],
  ['goal','Velocidade solicitada',.5,7,.1,'m/s'],
  ['verticalSpeed','Velocidade I/K',.25,3,.25,'m/s'],
  ['angle','Rumo do ensaio',{90:'Norte',0:'Leste',270:'Sul',180:'Oeste'}],
  ['wind','Rajada transversal',0,7,.25,'m/s'],
  ['burst','Impulso de 0,35 s',0,.6,.01,'N'],
  ['chaseAccel','Aceleração de curva',0,6,.1,'m/s²'],
  ['tiltMax','Inclinação solicitada máx.',8,48,.5,'°'],
  ['accel','Limite da referência',1,9,.1,'m/s²'],
  ['delay','Atraso dos atuadores',0,10,1,'ms'],
  ['navDelay','Atraso de posição',0,72,2,'ms'],
  ['noise','Ruído dos sensores',0,6,.25,'×'],
  ['phaseBias','Erro de fase',-20,20,1,'°'],
  ['mismatch','Controle usa planta nominal','boolean']
 ],'Sem assistência, a rotação comandada permanece no valor de equilíbrio e o gimbal segue independente. Ao seguir a mira, o limite de curva reduz a velocidade durante giros. Zero desativa essa proteção.']
]
function buildDrawer(){
 const form=$('adjust')
 form.innerHTML=menus.map(([group,items,help])=>'<fieldset><legend>'+group+'</legend>'+items.map(([k,title,min,max,step,unit])=>{
  let tag
  if(min==='boolean')tag='<input type="checkbox" id="opt-'+k+'">'
  else if(typeof min==='object')tag='<select id="opt-'+k+'">'+Object.entries(min).map(([value,text])=>'<option value="'+value+'">'+text+'</option>').join('')+'</select>'
  else tag='<input type="range" id="opt-'+k+'" min="'+min+'" max="'+max+'" step="'+step+'"><output id="value-'+k+'" for="opt-'+k+'"></output>'
  return '<div class="adjustment"><label for="opt-'+k+'">'+title+'</label>'+tag+'</div>'
 }).join('')+'<p class="small">'+help+'</p></fieldset>').join('')
 for(const [,items] of menus)for(const [k,,min,,step,unit] of items)if(typeof min==='number'){
  const el=$('opt-'+k)
  el.oninput=()=>{showValue('value-'+k,fmt(+el.value,(String(step).split('.')[1]||'').length)+' '+unit)}
 }
 $('design').onclick=()=>{
  playing=false;releaseControls();refresh(true)
  fillDrawer();$('drawer').showModal();$('drawer').scrollTop=0
 }
 $('dismiss').onclick=()=>$('drawer').close()
 $('factory').onclick=()=>{$('drawer').close();setupFlight(209,'standard',scenario)}
 $('settings').onsubmit=e=>{
  e.preventDefault()
  const original=params.mode
  for(const [,items] of menus)for(const [k,,,,,,factor=1] of items){
   const el=$('opt-'+k)
   if(el.dataset.touched!=='1')continue
   const value=el.type==='checkbox'?+el.checked:Number(el.value)/factor
   if(k==='assist')assist=!!value
   else if(k==='verticalSpeed')verticalSpeed=value
   else if(k in schema.Params)params[k]=value
   else options[k]=value
  }
  if(original!==params.mode){
   if(params.mode===0)Object.assign(params,selected.fixed)
   else if(original===0)params.ki=preset(weight,profile).ki
  }
  custom=Object.keys(params).some(k=>Math.abs(params[k]-preset(weight,profile)[k])>1e-9)||options.skid!==schema.Trial.skid||options.ramp!==schema.Trial.ramp||!assist||custom
  eventName='';replayingGround=false
  $('drawer').close();resetFlight()
 }
 for(const el of form.querySelectorAll('input,select'))el.addEventListener('input',()=>{el.dataset.touched='1'})
 $('opt-mode').addEventListener('change',e=>{
  let base=+e.target.dataset.last,total=$('opt-rotor')
  total.value=Number(total.value)+12*((Number(e.target.value)===2)-(base===2))
  total.dispatchEvent(new Event('input'))
  e.target.dataset.last=e.target.value
 })
}
function fillDrawer(){
 const data={...options,...params,verticalSpeed,assist}
 for(const [,items] of menus)for(const [k,,,max,,,factor=1] of items){
  const el=$('opt-'+k)
  if(el.type==='checkbox')el.checked=!!data[k]
  else{
   el.value=Number(data[k])*factor
   if(el.type==='range')el.oninput()
  }
  el.dataset.touched='0'
 }
 $('opt-mode').dataset.last=String(params.mode)
}
