const columns={
 alt:['Altura do centro de massa','m',3],gap:['Folga do trem','m',3],support:['Reação do solo','N'],compression:['Compressão do trem','mm'],spinTorque:['Torque resultante da asa','mN·m'],
 xy:['Velocidade horizontal','m/s'],vs:['Velocidade vertical','m/s'],along:['Velocidade no rumo','m/s'],acc:['Aceleração no rumo','m/s²'],
 drift:['Distância à origem','m'],x:['Posição leste','m'],y:['Posição norte','m'],rpm:['Rotação da asa','rpm',0],prop:['Rotação da hélice','rpm',0],
 actuator:['Passo adicional','°'],hinge:['Torque de passo','mN·m'],slew:['Velocidade do passo','°/s'],lean:['Inclinação do eixo','°'],lift:['Força vertical','N'],motor:['Potência de propulsão','W'],total:['Potência total','W'],heading:['Azimute da lente','°'],elevation:['Elevação da lente','°'],
 mount:['Elevação mecânica','°'],error:['Erro de mira','°',3],roll:['Rolagem da câmera','°',3],camRate:['Giro axial do módulo','rpm'],torque:['Torque do motor da junta','mN·m'],
 spin:['Rotação relativa','rpm',0],force:['Força na junta','N'],upperW:['Potência · 3S','W'],lowerW:['Potência · 2S','W'],upperWh:['Energia · 3S','Wh',4],lowerWh:['Energia · 2S','Wh',4],phaseCurrent:['Corrente equivalente do motor','A'],foot:['Pé mais carregado','N'],flow:['Fluxo óptico ativo','0 ou 1',0]
}
const colors=['#006f68','#e86821','#6061ae','#237baa']
let pointX=null
function mapPlot(el,series,options={}){
 const [w,h]=size(el)
 if(!w||!h)return
 const g=el.getContext('2d'),gap=options.gap??46,bottom=h-24,right=w-15,top=14
 let lo=Infinity,hi=-Infinity
 for(const item of series)for(const d of item.data){lo=Math.min(lo,d[item.key]);hi=Math.max(hi,d[item.key])}
 if(!Number.isFinite(lo)||!Number.isFinite(hi)){lo=0;hi=1}
 if(options.zero){lo=Math.min(0,lo);hi=Math.max(hi,0)}
 const range=Math.max(hi-lo,options.minSpan??.1),center=(hi+lo)*.5
 let upper=center+.58*range,lower=center-.58*range
 if(lo>=0&&options.zero)lower=0
 const duration=Math.max(.5,options.end-options.start),mapX=t=>gap+(t-options.start)/duration*(right-gap),mapY=v=>bottom-(v-lower)/(upper-lower)*(bottom-top)
 g.font='10px Consolas, monospace'
 if(options.phases){
  let a=clamp(mapX(1),gap,right),b=clamp(mapX(4),gap,right)
  g.fillStyle='#e6f4f0';g.fillRect(a,top,b-a,bottom-top)
  g.fillStyle='#fff0e5';g.fillRect(b,top,right-b,bottom-top)
 }
 const line=(x1,y1,x2,y2,col,width=1)=>{
  g.strokeStyle=col;g.lineWidth=width;g.beginPath();g.moveTo(x1,y1);g.lineTo(x2,y2);g.stroke()
 }
 g.fillStyle='#526d76';g.textAlign='right'
 const ticks=h<180?3:4
 for(let i=0;i<=ticks;i++){
  let val=lower+(upper-lower)*i/ticks,y=mapY(val)
  line(gap,y,right,y,'#dce5e7');g.fillText(fmt(val,range>=80?0:range>=1?1:range>=.1?2:3),gap-7,y+3)
 }
 if(lower<0&&upper>0)line(gap,mapY(0),right,mapY(0),'#a9bdbf')
 g.textAlign='center'
 const count=w<440?4:6
 for(let i=0;i<=count;i++){
  let t=options.start+duration*i/count,x=mapX(t)
  g.fillText(fmt(t,duration%count===0?0:1)+'s',x,bottom+16)
 }
 g.save();g.beginPath();g.rect(gap-1,top-1,right-gap+3,bottom-top+2);g.clip()
 for(const item of series){
  g.strokeStyle=item.color;g.lineWidth=item.width||1.9;g.beginPath()
  let last
  for(let d of item.data){
   if(d.t<options.start||d.t>options.end)continue
   g.lineTo(mapX(d.t),mapY(d[item.key]));last=d
  }
  g.stroke()
  if(last){g.fillStyle=item.color;g.beginPath();g.arc(mapX(last.t),mapY(last[item.key]),2.8,0,2*PI);g.fill()}
 }
 g.restore()
 if(options.hover!=null&&series[0].data.length){
  let at=options.start+clamp((options.hover-gap)/(right-gap),0,1)*duration
  const findPoint=item=>{
   let data=item.data,lo=0,hi=data.length-1
   while(lo<hi){let k=(lo+hi)>>1;if(data[k].t<at)lo=k+1;else hi=k}
   return data[lo]
  }
  let focus=findPoint(series[0]),x=mapX(focus.t)
  line(x,top,x,bottom,'#648b8b')
  let tip=fmt(focus.t)+'s   '+series.map(item=>fmt(findPoint(item)[item.key],options.digits??2)).join(' · ')+' '+options.unit
  let length=g.measureText(tip).width+20,x0=clamp(x-length/2,0,w-length)
  g.fillStyle='#163540';g.fillRect(x0,0,length,21);g.fillStyle='white';g.fillText(tip,x0+length*.5,14)
 }
}
function drawHistory(){
 if(!historyData.length)return
 const key=$('quantity').value||'alt',info=columns[key]
 const end=Math.max(scenario?s.duration:10,s.t),start=scenario?0:Math.max(0,end-16)
 const data=historyData.slice(-Math.ceil((end-start)*100+2))
 const zero=['xy','error','acc','along','motor','drift','rpm','prop','gap','support','compression'].includes(key)
 const minSpan=key==='rpm'||key==='prop'?50:['alt','drift','roll','error'].includes(key)?.02:.12
 mapPlot($('history'),[{data,key,color:key==='acc'?'#b54c10':colors[0]}],{start,end,hover:pointX,digits:info[2],unit:info[1],zero,minSpan,phases:[3,6,9].includes(scenario)})
 const value=historyData.at(-1)[key]
 let hint=key==='acc'?'Δv em 250 ms, após média de 100 ms.':key==='along'?'Componente no rumo de referência.':key==='error'?'Ângulo entre a mira solicitada e a lente.':key==='alt'?'Altura do centro de massa.':''
 if(key==='rpm'&&s.skid)hint='Asa · hélice a '+fmt(s.propRpm,0)+' rpm.'
 if(key==='gap')hint='Distância mínima entre o aro e o solo.'
 if(key==='support')hint='Apoio total nos 16 pontos do aro.'
 showValue('chartHint',fmt(value,info[2]??2)+' '+info[1]+' · '+(hint||'Mova o cursor para ler um instante.'))
}
const indicator=(key,val)=>'<div class="indicator">'+key+'<b>'+val+'</b></div>'
const entry=(name,x,unit,d=2)=>indicator(name,Number.isFinite(x)?fmt(x,d)+' '+unit:'—')
function updateLog(){
 let d=s.stats,body=[],tip=''
 const dash=[3,9,6].includes(scenario)
 if(scenario===21){
  body=[entry('Saída do solo',d.liftOff>=0?d.liftOff:null,'s'),entry('Freada',d.stop>=0?d.dist:null,'m'),entry('Mira em movimento',params.hardware&&s.t>=6?d.moveCam:null,'° RMS'),entry('Toque',s.touch>=0?s.impact:null,'m/s')]
  tip='Partida do solo, avanço aos 6 s, varredura da câmera com vento, freada aos 9 s e comando de pouso aos 12 s.'
 }else if(s.skid&&(!scenario||scenario===20)){
  body=[entry('Folga do trem',s.gap*100,'cm',1),entry('Reação do solo',s.support,'N'),
   entry('Último toque',s.touch>=0?s.impact:null,'m/s'),indicator('Pousos',fmt(d.landings,0))]
  if(scenario===20)tip=params.hardware?'Dois ciclos de decolagem e pouso. A segunda partida conserva o giro residual da asa.':'Duas partidas do repouso e dois pousos. A câmera gira 90° em cada voo com o ajuste padrão.'
  else if(s.stage==='parked'&&params.hardware)tip='Quatro pés a 110 mm do eixo · compressão máxima atual de '+fmt(1000*s.compression,1)+' mm. Decole com I ou Decolar.'
  else if(s.stage==='parked')tip='Aro de '+fmt(s.skid*200,1)+' cm · compressão de '+fmt(s.compression*1e3,1)+' mm. Decole com I ou Decolar.'
  else if(s.stage==='starting')tip='Rampa da hélice de '+fmt(trial.ramp,1)+' s. À medida que a asa ganha sustentação, o solo sustenta uma parte menor do peso.'
  else if(s.stage==='braking'&&params.hardware)tip='Tração desligada. Quatro hastes sustentam o módulo enquanto a asa perde rotação.'
  else if(s.stage==='braking')tip='A propulsão foi desligada. O freio do aro desacelera a asa até o repouso.'
  else if(s.stage==='approach')tip='O piloto freia antes de descer. Use Arremeter ou I para voltar a subir.'
  else tip='WASD ou controle esquerdo para voar. Use Pousar ou L para descer até o solo.'
 }else if(scenario===19){
  body=[entry('Curso relativo',params.load?s.tilt/rad:null,'°',1),entry('Elevação da lente',params.load?s.pitch:null,'°',1),entry('Pico de mira',params.load?d.camMax:null,'°'),entry('Altura',s.pos[2],'m')]
  tip='Posição mecânica da lente relativa ao suporte. O comando de mira usa o horizonte como referência.'
 }else if(scenario===18){
  body=[entry('Mira RMS',params.load?d.camRms:null,'°',3),entry('Pico de mira',params.load?d.camMax:null,'°'),entry('Rolagem RMS',params.load?d.rollRms:null,'°',3),entry('Torque máx. da junta',params.load?d.yawPeak:null,'mN·m',1)]
  tip='Inversão da guinada aos 5 s. A mira passa pelos dois limites de elevação e retorna ao horizonte.'
 }else if(scenario===16){
  body=[entry('Freada de pico',d.revBrake||null,'m/s²'),entry('Até inverter',d.revZero>=0?d.revZero:null,'s'),
    entry('Avanço até inverter',d.revDist>=0?d.revDist:null,'m'),entry('Até 90% na volta',d.rev90>=0?d.rev90:null,'s')]
  tip='Inverte aos 4 s e solta aos 7 s. A passagem por zero considera só a velocidade no rumo. O drone já acelera de volta.'
 }else if(scenario===17){
  body=[entry('Velocidade atual',s.xy,'m/s'),entry('Desvio de altura',d.dz*100,'cm'),entry('Erro RMS da lente',params.load?d.camRms:null,'°',3),entry('Maior erro de mira',params.load?d.camMax:null,'°')]
  tip='O rumo acompanha a mira de 1 a 16 s. Vento de '+fmt(trial.wind,1)+' m/s entre 4 e 11 s.'
 }else if(dash){
  const released=s.t>=trial.start+trial.span-1e-8
  body=[entry('Aceleração de pico',d.acc,'m/s²'),entry('Frenagem de pico',released?d.brake:null,'m/s²'),
    entry('Até parar',d.stop>=0?d.stop:null,'s'),entry('Deslocamento até parar',d.dist>=0?d.dist:null,'m')]
  tip='Comando de '+fmt(trial.goal,1)+' m/s por 3 s. '
  if(released)tip+='Soltou a '+fmt(d.vExit)+' m/s. '
  if(scenario!==6)tip+='Variação de altura até '+fmt(d.dz*100,1)+' cm.'
  else tip+='Deriva lateral até '+fmt(d.dr*100,1)+' cm.'
 }else if([12,15].includes(scenario)){
  body=[entry('Altura · desvio máx.',d.dz*100,'cm'),entry('Maior desvio de mira',d.camMax,'°',1),entry('Giro máx. do módulo',d.camSpin*30/PI,'rpm',1),entry('Recuperar ±1°',d.recovery>=0?d.recovery:null,'s',3)]
  tip='A guinada fica livre de 1 a 4 s. A recuperação exige 0,5 s consecutivos dentro da tolerância.'
 }else if(scenario===5||scenario===13){
  body=[entry('Liberação',d.liftOff>=0?d.liftOff:null,'s',3),entry('Folga mínima',s.t>.2?d.minClearance*100:null,'cm'),entry('Acima do alvo',d.dz*100,'cm'),entry('Mira RMS',params.load?d.camRms:null,'°',3)]
  tip='Apoio a 18 cm. A potência sobe progressivamente após 1,5 s na guia. A liberação exige 105% do peso.'
 }else if(scenario===0){
  body=[entry('Massa total',s.mass*1000,'g',0),entry('Módulo inferior',params.load*1000,'g',0),entry('Raio da asa',params.radius*100,'cm',1),entry('Motor no pairado',s.hoverW,'W',1)]
  tip='Você assumiu um ensaio sem trem de pouso. Reinicie o voo livre para carregar o modelo com trem de pouso.'
 }else{
  body=[entry('Distância à origem · máx.',d.dr,'m',3),entry(scenario===5||scenario===13?'Acima do alvo':'Desvio de altura',d.dz*100,'cm',1),entry('Erro RMS da lente',params.load?d.camRms:null,'°',3),entry('Inclinação máxima',d.worstLean,'°',1)]
  tip=scenario===14?'Vento de '+fmt(trial.wind,1)+' m/s entre 1 e 18 s, com rampas de 1 s.':scenario===2||scenario===10?'Vento de '+fmt(trial.wind,1)+' m/s e impulso de '+fmt(trial.burst)+' N durante a varredura.':scenario===5||scenario===13?'Apoio a 18 cm. Liberação com 105% do peso.':scenario===8?'A propulsão desliga após 1 s.':scenario===7?'A curva em oito usa dois comandos senoidais.':'O controle tenta manter a posição inicial.'
 }
 $('logBody').innerHTML=body.join('')
 showValue('windowTitle',names[selectedFlight()])
 showValue('logHint',s.end?reason[s.end]+' em '+fmt(s.t,3)+' s.':tip)
}
function updateReadings(){
 const r=s.stats
 $('readings').innerHTML=[
 entry('Posição leste',s.pos[0],'m',3),entry('Posição norte',s.pos[1],'m',3),entry('Folga da estrutura',s.clearance*100,'cm',1),entry('Incidência adicional',s.flap,'°'),
 ...(s.skid?[entry('Primeira decolagem',r.liftOff>=0?r.liftOff:null,'s',3),entry('Compressão do trem',s.compression*1000,'mm',1),entry('Pico de apoio',r.peakLoad,'N'),entry('Toque mais rápido',s.touch>=0||r.landings?r.maxImpact:null,'m/s')]:[]),
 ...(params.hardware?[entry('Massa total',s.mass*1000,'g',1),entry('Massa do módulo',params.load*1000,'g',1),entry('Carga por pé · máx. atual',s.peakFoot,'N'),entry('RPM da tripá',s.propRpm,'rpm',0),
 entry('Corrente equivalente',s.amps,'A'),entry('3S · potência',s.upperW,'W',1),entry('2S · potência',s.lowerW,'W',1),entry('3S · energia',s.upperWh,'Wh',4),entry('2S · energia',s.lowerWh,'Wh',4),entry('Distância do sensor',s.t?s.range*100:null,'cm',1)]:[]),
 entry('Torque resultante da asa',s.spinTorque,'mN·m',1),
 entry('Pico de torque do passo',r.maxHinge,'mN·m',1),entry('Pico de velocidade do passo',r.maxSlew,'°/s',0),
 entry('Maior giro na junta',r.spinMax,'rpm',0),entry('Menor altura livre',s.t>.2?r.minClearance*100:null,'cm',1),
 entry('Peso',s.mass*9.81,'N'),entry('Força vertical',s.vertical,'N'),entry('Empuxo tangencial',s.thrust,'N'),entry('Reação da junta',s.reaction,'N'),
 entry('Potência do motor',s.watts,'W'),entry('Consumo acumulado',s.wh,'Wh',4),entry('Pico elétrico do motor',r.peakW,'W'),entry('Rotação da hélice',s.propRpm,'rpm',0),
 entry('Hélice · avanço J',s.advance,''),entry(params.hardware?'Fora da faixa da hélice':'Fora do ajuste UIUC',100*r.extrap,'%',1),entry('Área em ângulo alto',s.stall*100,'%',1),entry('Saturação do passo',r.flapSat*100,'%',1),
 entry('Elevação mecânica',params.load?s.tilt/rad:null,'°',1),entry('Erro de mira RMS',params.load?r.camRms:null,'°',3),entry('Rolagem RMS',params.load?r.rollRms:null,'°',3),entry('Erro máximo da lente',params.load?r.camMax:null,'°'),
 entry('Giro axial do módulo',params.load?s.q*30/PI:null,'rpm'),entry('Torque total na junta',s.joint,'mN·m'),entry('Saturação do gimbal',r.camSat*100,'%',1),
 entry(params.hardware?'Posição X do motor':'Braço das baterias',(params.hardware?s.axles[0]:s.back)*1000,'mm',1),entry(params.hardware?'Bateria 3S · Y':'Distância lateral ±',(params.spread+(calibrated?.dy||0))*1000,'mm',1),entry(params.hardware?'Massa da 3S':'Massa das baterias',s.battery*1000,'g',1),entry('Área da asa',s.area*1e4,'cm²',1),entry('Massa da asa',s.wingMass*1000,'g',1),
 entry('Reserva no equilíbrio',100*(1-s.share),'%',1),entry('Rotação de equilíbrio',s.rpm0,'rpm',1),entry('Cone de equilíbrio',s.cone,'°'),entry('Inércia axial',r.Iz*1e3,'g·m²',3),
 entry('Velocidade da ponta',s.w[2]*params.radius,'m/s',1)
 ].join('')
}
function initPlots(){
 $('quantity').innerHTML=Object.entries(columns).map(([k,[display,unit]])=>'<option value="'+k+'">'+display+' ('+unit+')</option>').join('')
 $('quantity').value='rpm'
 $('quantity').onchange=drawHistory
 $('history').onpointermove=e=>{pointX=e.offsetX;drawHistory()}
 $('history').onpointerleave=()=>{pointX=null;drawHistory()}
 $('csv').onclick=()=>{
  const keys=Object.keys(columns).filter(k=>!$('quantity').querySelector('option[value="'+k+'"]').disabled)
  let csv=['time_s;'+keys.map(k=>k+' ['+columns[k][1]+']').join(';'),...historyData.map(d=>[d.t,...keys.map(k=>d[k])].map(v=>fmt(v,6)).join(';'))].join('\n')
  const url=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv;charset=utf-8'}))
  let a=document.createElement('a');a.href=url;a.download='samara-'+Math.round(s.mass*1000)+'g-'+scenario+'.csv';a.click()
  setTimeout(()=>URL.revokeObjectURL(url),1000)
 }
}
