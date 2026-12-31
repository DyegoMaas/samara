// All coordinates are millimetres on the flat faces. T08 stays vertical through the tilted T01.
function tubePattern(motor,bank,arm,station,digits,total,custom){
 const ink='#102f3b',teal='#00716b',hot='#aa441b',cool='#52717d',line='#adbec5'
 const label=(x,y,value,size=3,color=ink,anchor='start',weight=400)=>
  `<text x="${x}" y="${y}" font-size="${size}" font-weight="${weight}" text-anchor="${anchor}" fill="${color}">${value}</text>`
 const rule=(a,y,b,z,color=line,width=.2)=>`<path d="M${a} ${y}L${b} ${z}" fill="none" stroke="${color}" stroke-width="${width}"/>`
 function tube(x,y,length,height){
  return `<rect x="${x}" y="${y-height/2}" width="${length}" height="${height}" stroke="${ink}" stroke-width=".23" fill="none"/>
   <path d="M${x} ${y}h${length}" fill="none" stroke="${line}" stroke-width=".14" stroke-dasharray="1.5 1"/>`
 }
 function hole(x,y,diameter,tag,mark,tilt=0,adjustable=false){
  const c=adjustable?hot:teal
  return `<g transform="translate(${x.toFixed(4)} ${y})">
   <ellipse rx="${(diameter/2/Math.cos(tilt)).toFixed(4)}" ry="${diameter/2}" stroke="${c}" stroke-width=".2" fill="none"/>
   ${rule(-2.7,0,2.7,0,c,.14)}${rule(0,-2.7,0,2.7,c,.14)}
   ${label(0,-7,tag,2.9,c,'middle',700)}${label(0,10,mark,3.2,c,'middle',700)}
  </g>`
 }
 const plate=(y,side,face)=>{
  const angle=bank*rad
  const centre=22+side*4*Math.tan(angle)
  return tube(11.5,y,274,8)+label(11.5,y-7,face,3,ink,'start',700)+
   label(285.5,y-7,'+137   /   3S',3,teal,'end',700)+rule(148.5,y-5,148.5,y+5,cool)+
   label(148.5,y+10,'0',3,cool,'middle',700)+hole(64.5,y,2.25,'T09','−84')+
   hole(148.5+centre,y,3.3,'T08','+'+fmt(centre,2),angle)+
   hole(148.5+station,y,2.25,'T09','+'+fmt(station,2),0,true)
 }
 const masses=['Motor','Hélice','Asa','Bateria','ESC','Servo'].map((name,i)=>name+' '+fmt(digits[i]/100,2)+' g')
 const scale=Array.from({length:11},(_,i)=>rule(185.5+i*10,200,185.5+i*10,i%5?198.5:197,teal))
 return `<svg width="297mm" height="210mm" viewBox="0 0 297 210" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Gabarito do braço e das duas faces da travessa" font-family="Arial, Helvetica, sans-serif">
  <rect width="297" height="210" fill="white"/><rect x="11.5" y="9" width="3" height="12" fill="#f2732e"/>
  ${label(18,12,'SÂMARA   /   S1   +   '+motor,3.3,teal,'start',700)}
  ${label(18,20,'Braço de tração e travessa',6.5,ink,'start',700)}
  ${label(285.5,12,custom?'MASSAS AJUSTADAS':'MASSAS DE REFERÊNCIA',3,cool,'end',700)}
  ${label(285.5,20,fmt(total,2)+' g',5,ink,'end',700)}
  ${rule(11.5,25,285.5,25)}
  ${label(11.5,33,masses.join('    /    '),3.3,cool)}
  ${label(11.5,45,'D01   ·   Alumínio  10 × 10 × 1   /   188 mm',4.3,ink,'start',700)}
  ${label(11.5,51,'Vista de cima. Origem na ponta do motor. Marque T08 depois da prova de equilíbrio.',3.3,cool)}
  ${tube(18,67,188,10)}${label(16,68,'0',3,cool,'end')}${label(209,68,'188',3,cool)}
  ${hole(38,67,3.25,'D03','20')}${hole(18+arm,67,3.3,'T08',fmt(arm,2),0,true)}
  ${hole(183,67,3.25,'C02','165')}${hole(196,67,3.25,'C02','178')}
  ${label(224,46,'Furação',3.6,ink,'start',700)}
  ${label(224,53,'T08   /   Ø3,30   ·   vertical',3.3,cool)}
  ${label(224,59,'T09   /   Ø2,25   ·   normal à face',3.3,cool)}
  ${label(224,65,'D03 e C02   /   Ø3,25',3.3,cool)}
  ${label(224,76,'Laranja indica as marcas',3.2,hot)}
  ${label(224,81,'ajustadas pelo cálculo.',3.2,hot)}
  ${rule(11.5,86,285.5,86)}
  ${label(11.5,96,'T01   ·   Alumínio  8 × 8 × 1   /   274 mm',4.3,ink,'start',700)}
  ${label(11.5,103,'Meça a partir do meio do tubo. Vire em torno do eixo longo e mantenha a extremidade da bateria 3S à direita.',3.3,cool)}
  ${plate(119,1,'FACE SUPERIOR')}${plate(149,-1,'FACE INFERIOR')}
  ${label(11.5,172,'A travessa fica a '+fmt(bank,2)+'°. T08 cruza a linha central em +22 mm. Confira a posição nas duas faces com as cunhas T2 e T5.',3.4,ink,'start',700)}
  ${label(11.5,179,'Confira o equilíbrio da montagem a seco. Remova as baterias, os cabos e as placas antes de furar. As cotas prevalecem sobre o papel.',3.3,cool)}
  ${rule(11.5,188,285.5,188)}
  ${label(11.5,195,'ESCALA  1:1    /    mm    /    A4    /    IMPRIMIR A 100%',3.1,teal,'start',700)}
  ${label(11.5,201,'Desative o ajuste à página e meça a régua antes de transferir as marcas.',3.1,cool)}
  ${rule(185.5,200,285.5,200,teal)}${scale.join('')}${label(235.5,195,'CONTROLE   /   100 mm',3.1,teal,'middle',700)}
 </svg>`
}

function updatePattern(valid,arm,station,digits){
 const fold=$('pattern')
 fold.hidden=!valid
 if(!valid){
  $('tubeDrawing').replaceChildren()
  $('savePattern').removeAttribute('href')
  return
 }
 const {motor,values}=model()
 const source=tubePattern(motor,values.bank,arm,station,digits,layout.mass*1000,!!layout.query)
 $('tubeDrawing').innerHTML=source
 $('savePattern').href='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(source)
 $('savePattern').download='samara-'+motor+'-'+arm.toFixed(2)+'-'+station.toFixed(2)+'.svg'
 $('positions').textContent='D01 · T08 a '+fmt(arm,2)+' mm da ponta do motor. T01 · T09 da bateria a +'+fmt(station,2)+' mm do meio.'
}

function printPattern(){
 if($('pattern').hidden)return
 const copy=$('tubeDrawing').cloneNode(true)
 copy.id='patternPrint'
 const style=document.createElement('style')
 style.textContent='@page{size:A4 landscape;margin:0}'
 copy.append(style)
 document.body.append(copy)
 window.addEventListener('afterprint',()=>copy.remove(),{once:true})
 window.print()
}
