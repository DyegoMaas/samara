// All coordinates are millimetres. The arm is measured from its hub end, the pack from the yaw axis.
function tubePattern(motor,arm,station,digits,total,custom){
 const ink='#102f3b',teal='#00716b',hot='#aa441b',cool='#52717d',line='#adbec5'
 const label=(x,y,value,size=3,color=ink,anchor='start',weight=400)=>
  `<text x="${x}" y="${y}" font-size="${size}" font-weight="${weight}" text-anchor="${anchor}" fill="${color}">${value}</text>`
 const rule=(a,y,b,z,color=line,width=.2)=>`<path d="M${a} ${y}L${b} ${z}" fill="none" stroke="${color}" stroke-width="${width}"/>`
 function tube(x,y,length,height){
  return `<rect x="${x}" y="${y-height/2}" width="${length}" height="${height}" stroke="${ink}" stroke-width=".23" fill="none"/>
   <path d="M${x} ${y}h${length}" fill="none" stroke="${line}" stroke-width=".14" stroke-dasharray="1.5 1"/>`
 }
 function hole(x,y,diameter,tag,mark,adjustable=false,side=false){
  const c=adjustable?hot:teal
  const shape=side?`<path d="M0 -5.6V5.6" stroke="${c}" stroke-width=".25" stroke-dasharray="1.4 .9"/>`
   :`<circle r="${diameter/2}" stroke="${c}" stroke-width=".2" fill="none"/>${rule(-2.7,0,2.7,0,c,.14)}${rule(0,-2.7,0,2.7,c,.14)}`
  return `<g transform="translate(${x.toFixed(4)} ${y})">
   ${shape}
   ${label(0,-7,tag,2.9,c,'middle',700)}${label(0,10,mark,3.2,c,'middle',700)}
  </g>`
 }
 // The arm outgrows the sheet, so its motor strip starts at 80 mm and repeats the 90 to 110 marks.
 const start=80,cutting=arm+13,length=cutting+20
 const overlap=(x,y,from)=>[90,100,110].map(k=>rule(x+k-from,y-5,x+k-from,y+5)+label(x+k-from,y+9,k,2.6,cool,'middle')).join('')
 const screw=station-22
 const masses=['Motor','Hélice','Asa','Bateria','ESC','Servo'].map((name,i)=>name+' '+fmt(digits[i]/100,2)+' g')
 const scale=Array.from({length:11},(_,i)=>rule(185.5+i*10,200,185.5+i*10,i%5?198.5:197,teal))
 return `<svg width="297mm" height="210mm" viewBox="0 0 297 210" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Gabarito do braço de tração e da lança da bateria" font-family="Arial, Helvetica, sans-serif">
  <rect width="297" height="210" fill="white"/><rect x="11.5" y="9" width="3" height="12" fill="#f2732e"/>
  ${label(18,12,'SÂMARA   /   S1   +   '+motor,3.3,teal,'start',700)}
  ${label(18,20,'Braço de tração e lança da bateria',6.5,ink,'start',700)}
  ${label(285.5,12,custom?'MASSAS AJUSTADAS':'MASSAS DE REFERÊNCIA',3,cool,'end',700)}
  ${label(285.5,20,fmt(total,2)+' g',5,ink,'end',700)}
  ${rule(11.5,25,285.5,25)}
  ${label(11.5,33,masses.join('    /    '),3.3,cool)}
  ${label(11.5,44,'D01   ·   Carbono  Ø10 × 9   /   '+fmt(length,0)+' mm',4.3,ink,'start',700)}
  ${label(11.5,50,'Vista de cima. Origem na ponta do núcleo. Sobreponha as marcas 90, 100 e 110 das duas tiras.',3.3,cool)}
  ${tube(11.5,65,120,10)}${overlap(11.5,65,0)}
  ${hole(18.5,65,2.1,'C02','7')}${hole(33.5,65,2.1,'C02','22')}
  ${label(150,61,'C02 e D03   /   Ø2,1   ·   vertical, nas duas paredes',3.3,cool)}
  ${label(150,67,'P1 desliza sobre o tubo. Corte a sobra depois de fixar D03.',3.3,cool)}
  ${label(150,73,'Laranja indica as marcas ajustadas pelo cálculo.',3.2,hot)}
  ${tube(11.5,94,length-start,10)}${overlap(11.5,94,start)}
  ${hole(11.5+arm-start,94,2.1,'D03',fmt(arm,2),true)}
  ${rule(11.5+cutting-start,87.5,11.5+cutting-start,100.5,hot)}${label(13+cutting-start,104,'corte '+fmt(cutting,2),2.9,hot)}
  ${label(11.5+length-start,86,'PONTA DO MOTOR',2.9,teal,'end',700)}
  ${rule(11.5,113,285.5,113)}
  ${label(11.5,123,'T01   ·   Carbono  Ø10 × 9   /   135 mm',4.3,ink,'start',700)}
  ${label(11.5,129,'Origem na ponta do núcleo, a 11 mm do eixo de guinada.',3.3,cool)}
  ${tube(11.5,146,135,10)}${label(146.5,138,'BATERIA',2.9,teal,'end',700)}
  ${hole(24.5,146,2.1,'C02','13')}${hole(11.5+screw-11,146,2.1,'T09',fmt(screw-11,2),true,true)}
  ${label(165,142,'C02   /   Ø2,1   ·   vertical, nas duas paredes',3.3,cool)}
  ${label(165,148,'T09   /   Ø2,1   ·   tracejado, na horizontal, de lado a lado',3.3,cool)}
  ${label(11.5,171,'T09 fica 22 mm antes do centro da bateria. Nada deste conjunto foi ensaiado em bancada.',3.4,ink,'start',700)}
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
 const {motor}=model()
 const source=tubePattern(motor,arm,station,digits,layout.mass*1000,!!layout.query)
 $('tubeDrawing').innerHTML=source
 $('savePattern').href='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(source)
 $('savePattern').download='samara-'+motor+'-'+arm.toFixed(2)+'-'+station.toFixed(2)+'.svg'
 $('positions').textContent='D01 · D03 a '+fmt(arm,2)+' mm da ponta do núcleo. T01 · T09 a '+fmt(station-33,2)+' mm da ponta do núcleo.'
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
