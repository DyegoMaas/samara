const referenceMenus=[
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
const hardwareMenus=[
 ['Estrutura e carga',[
  ['ballast','Carga adicional no módulo',0,90,1,'g',1000],
  ['imbalance','Excentricidade radial',-1.5,1.5,.05,'mm',1000],
  ['ramp','Rampa de partida',1,3,.1,'s'],
  ['legDamping','Amortecimento total',1,8,.25,'N·s/m'],
  ['servoTrim','Passo de equilíbrio',-2,3,.05,'°']
 ],'Em Projeto, use a balança para alterar as massas do rotor e ensaiar outra montagem. Restaurar repõe as estimativas. A carga adicional fica junto ao centro do módulo, com raio de giração de 18 mm. O curso total das hastes é limitado a 18 mm no ensaio.'],
 ['Tração e asa',[
  ['watts','Teto no ESC',60,155,1,'W'],
  ['currentLimit','Corrente equivalente',7,16,.1,'A'],
  ['voltage','Tensão sob carga',9.9,12.6,.1,'V'],
  ['propCap','Limite de rotação',10000,16500,100,'rpm'],
  ['propScale','Fator de empuxo',.85,1.15,.01,'×'],
  ['rho','Densidade do ar',1,1.3,.005,'kg/m³'],
  ['liftScale','Fator de sustentação',.8,1.2,.01,'×'],
  ['dragScale','Fator de arrasto',.8,1.3,.01,'×'],
  ['motorMs','Resposta do motor',15,80,1,'ms'],
  ['servoMs','Resposta do passo',8,30,1,'ms'],
  ['hingeTorque','Torque do passo',80,175,1,'mN·m']
 ],'Tripá S1-H1 de projeto próprio, em PA12, com furo de 5 mm. Os coeficientes vêm do nosso modelo de elemento de pá, sem ensaio de bancada. Os limites elétricos são hipóteses do modelo. Alterá-los pode exceder a corrente ou a potência dos componentes.'],
 ['Gimbal e junta',[
  ['freeRpm','N20 em vazio',500,1100,10,'rpm'],['yawTorque','Torque de bloqueio',0,12,.5,'mN·m'],
  ['jointFriction','Arrasto da junta',0,30,.5,'µN·m·s'],['camTorque','Torque de câmera',5,100,1,'mN·m'],
  ['camMs','Resposta da câmera',8,35,.5,'ms'],['camBoost','Compensação do giro',1,1.6,.01,'×'],
  ['lookAhead','Antecipação dos servos',0,1.5,.01,'×'],['pan','Guinada',15,150,5,'°/s'],
  ['elevation','Elevação',10,70,5,'°/s']
 ],'Guinada contínua. Elevação comandada de −60° a +40°. Curso mecânico de ±82° em elevação e ±18° em rolagem. O controle recebe novos ângulos a 50 Hz.'],
 ['Piloto e sensores',[
  ['goal','Velocidade horizontal',.5,4,.1,'m/s'],['verticalSpeed','Subida e descida',.2,1.5,.05,'m/s'],
  ['wind','Rajada de lado',0,5,.25,'m/s'],['accel','Limite de aceleração',1,5,.1,'m/s²'],
  ['angle','Rumo do ensaio',{90:'Norte',0:'Leste',270:'Sul',180:'Oeste'}],
  ['light','Luz sobre o piso',20,1000,10,'lux'],['rangeBias','Erro de distância',-40,40,1,'mm',1000],
  ['rangeNoise','Ruído de distância',0,20,1,'mm',1000],
  ['navDelay','Atraso de posição',0,60,2,'ms'],['delay','Atraso dos comandos',0,24,1,'ms'],
  ['phaseBias','Erro de fase',-10,10,.5,'°'],['noise','Ruído dos sensores',0,3,.1,'×'],
  ['mismatch','Controlador sem recalibração','boolean'],['assist','Assistência de voo','boolean']
 ],'O piloto restringe o comando horizontal sem fluxo óptico. Sem recalibração, o controle continua esperando 4 ms de atraso e conserva as referências aerodinâmicas nominais. A posição horizontal é integrada pela velocidade estimada.']
]
let menus=referenceMenus
function buildDrawer(){
 $('design').onclick=()=>{
  playing=false;releaseControls();refresh(true)
  menus=params.hardware?hardwareMenus:referenceMenus
  createForm()
  fillDrawer();$('drawer').showModal();$('drawer').scrollTop=0
 }
}
function createForm(){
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
 $('dismiss').onclick=()=>$('drawer').close()
 $('factory').onclick=()=>{$('drawer').close();setupFlight(params.hardware?weight:209,'standard',scenario)}
 $('settings').onsubmit=e=>{
  e.preventDefault()
  const original=params.mode
  for(const [,items] of menus)for(const [k,,,,,,factor=1] of items){
   const el=$('opt-'+k)
   if(el.dataset.touched!=='1')continue
   const value=el.type==='checkbox'?+el.checked:Number(el.value)/factor
   if(k==='ballast')params.load=builds[weight].params.load+value
   else if(k==='assist')assist=!!value
   else if(k==='verticalSpeed')verticalSpeed=value
   else if(k in schema.Params)params[k]=value
   else options[k]=value
  }
  if(original!==params.mode){
   if(params.mode===0)Object.assign(params,selected.fixed)
   else if(original===0)params.ki=preset(weight,profile).ki
  }
  custom=Object.keys(params).some(k=>Math.abs(params[k]-preset(weight,profile)[k])>1e-9)||(!params.hardware&&options.skid!==schema.Trial.skid)||options.ramp!==schema.Trial.ramp||!assist||custom
  eventName='';replayingGround=false
  $('drawer').close();resetFlight()
 }
 for(const el of form.querySelectorAll('input,select'))el.addEventListener('input',()=>{el.dataset.touched='1'})
 if(params.hardware)return
 $('opt-mode').addEventListener('change',e=>{
  let base=+e.target.dataset.last,total=$('opt-rotor')
  total.value=Number(total.value)+12*((Number(e.target.value)===2)-(base===2))
  total.dispatchEvent(new Event('input'))
  e.target.dataset.last=e.target.value
 })
}
function fillDrawer(){
 const data={...options,...params,verticalSpeed,assist,ballast:params.hardware?params.load-builds[weight].params.load:0}
 for(const [,items] of menus)for(const [k,,,max,,,factor=1] of items){
  const el=$('opt-'+k)
  if(el.type==='checkbox')el.checked=!!data[k]
  else{
   el.value=Number(data[k])*factor
   if(el.type==='range')el.oninput()
  }
  el.dataset.touched='0'
 }
 if(!params.hardware)$('opt-mode').dataset.last=String(params.mode)
}
