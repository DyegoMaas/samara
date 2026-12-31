// Render adapter coordinates from the same footprints, pads and routes written to KiCad.
function wireViewer({cards,labels,links}){
 const select=$('boardSelect'),line=$('netSelect'),pin=$('contactSelect')
 const figure=$('pcbView'),caption=$('pcbDetails'),about=$('pcbStatus')
 const query=new URLSearchParams(location.search)
 const number=x=>x.toLocaleString('pt-BR',{maximumFractionDigits:3})
 const nameOf=key=>key.split('.')[0]
 const tag=(text,css='')=>'<span class="'+css+'">'+text+'</span>'
 const choose=(node,rows)=>node.replaceChildren(...rows.map(([value,label])=>new Option(label,value)))
 const box=(x,y,w,h,attr='')=>'<rect x="'+(x-w/2)+'" y="'+(y-h/2)+'" width="'+w+'" height="'+h+'" '+attr+'/>'
 const text=(x,y,r,size)=>'<text x="'+x+'" y="'+y+'" font-size="'+size+'">'+r+'</text>'
 const circle=(x,y,r,style)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" class="'+style+'"/>'
 function details(board,net,picked){
  const ref=pin.value,name=select.value
  if(ref){
   const part=board.parts[ref]
   const v=ref.startsWith('WP')?'Ilha de solda':part.value+' · '+part.land
   about.textContent=ref+' · '+v+' · X '+number(part.x)+' mm · Y '+number(part.y)+' mm'
  }else about.textContent=net?'Rede '+net+' · '+picked.length+' contatos na placa.':'Toque em um componente ou trilha para consultar as ligações.'
  const touching=links.filter(r=>{
   if(![r.source,r.target].some(v=>v.startsWith(name+'.WP')))return false
   if(ref.startsWith('WP'))return [r.source,r.target].includes(name+'.'+ref)
   if(ref)return picked.some(([,p])=>p[0]===r.net)
   return !net||r.net===net
  })
  const wires=touching.map(r=>{
   const direct=r.source.startsWith(name+'.')
   const here=direct?r.source:r.target,away=direct?r.target:r.source
   const [other,target]=away.split('.')
   const cross=other in cards&&target.startsWith('WP')
   const dest=cross?'<button data-jump="'+other+'" data-lug="'+target+'">'+away+' ↗</button>':away
   const cut=r.awg? r.mm+' mm · AWG '+r.awg:'Derivação'
   return '<div>'+tag(here)+'<b>'+r.net+'</b>'+tag(dest)+tag(cut)+'</div>'
  })
  const contacts=picked.map(([key,[n]])=>'<button data-net="'+n+'" data-pad="'+nameOf(key)+'">'+
      key.replace(/^(WP\d+)\.1$/,'$1')+' · '+(n==='-'?'NC':n)+'</button>')
  caption.innerHTML=(contacts.length?'<div class="pads">'+contacts.join('')+'</div>':'')+
    (wires.length?'<div class="solder">'+wires.join('')+'</div>':'')
 }
 function render(){
  const name=select.value,b=cards[name],net=line.value,ref=pin.value
  const [w,h]=b.size,entries=Object.entries(b.pads)
  const picked=entries.filter(([key,[n]])=>ref?nameOf(key)===ref:n===net)
  const related=new Set(ref?picked.map(([,p])=>p[0]).filter(n=>n!=='-'):[net])
  const style=n=>net||ref?related.has(n)?' lit':' off':''
  const parts=Object.entries(b.parts)
  const path=([n,diam,layer,points])=>{
   const mark='data-net="'+n+'" class="trace '+(layer==='B.Cu'?'bottom':'')+style(n)+'"'
   if(layer==='via')return '<g '+mark+'>'+circle(...points[0],diam/2,'via')+circle(...points[0],.13,'hole')+'</g>'
   const list=points.map(point=>point.join(',')).join(' ')
   return '<polyline '+mark+' stroke-width="'+diam+'" points="'+list+'"/>'
  }
  const outline=parts.map(([key,p])=>key.startsWith('WP')?'':box(p.x,p.y,...p.body,'class="silhouette"')).join('')
  const pad=([key,[n,[x,y],a,c]])=>{
   const lit=ref===nameOf(key)||related.has(n)&&n!=='-'
   return box(x,y,a,c,'data-pad="'+nameOf(key)+'" class="land '+(lit?'lit':style(n))+'"')
  }
  const label=([key,p])=>{
   const active=ref===key||picked.some(([k])=>nameOf(k)===key)
   const wp=key.startsWith('WP')
   const title=wp?key.slice(2):key
   const size=wp?.74:Math.min(p.body[0]*.73/title.length*1.65,.78)
   const marker=p.mark?circle(...b.pads[key+'.1'][1],.13,'index'):''
   const turn=!wp&&p.body[0]<p.body[1]&&!p.mark
   const labelSize=turn?.6:Math.max(size,.5)
   const turnText=turn?'transform="rotate(-90 '+p.x+' '+p.y+')"':''
   return '<g data-pad="'+key+'" class="'+(wp?'terminal':'part')+(active?' selected':(ref||net?' dim':''))+'">'+
    (wp?'':box(p.x,p.y,...p.body,'fill="transparent" style="cursor:pointer"'))+marker+'<g '+turnText+'>'+text(p.x,p.y,title,labelSize)+'</g></g>'
  }
  const holes=b.holes.map(([x,y,d])=>circle(x,y,2.2,'washer')+circle(x,y,d/2,'hole')).join('')
  $('pcbSize').textContent=number(w)+' × '+number(h)+' × '+number(b.thickness)+' mm'
  figure.innerHTML='<svg viewBox="-.35 -.35 '+(w+.7)+' '+(h+.7)+'" aria-label="Trilhas de '+name+'">'+
   box(w/2,h/2,w,h,'class="board"')+holes+outline+b.traces.map(path).join('')+
   entries.map(pad).join('')+parts.map(label).join('')+'</svg>'
  details(b,net,picked)
 }
 function change(){
  const b=cards[select.value]
  const signals=[...new Set(Object.values(b.pads).map(p=>p[0]))].filter(n=>n!=='-').sort()
  choose(line,[['','Todas as redes'],...signals.map(v=>[v,v])])
  choose(pin,[['','Toda a placa'],...Object.entries(b.parts).map(([k,p])=>[k,k+' · '+p.value])])
  $('boardMap').scrollTo(0,0)
  render()
 }
 choose(select,Object.keys(cards).map(k=>[k,k+' · '+labels[k]]))
 const chosen=query.get('placa')
 if(chosen&&Object.hasOwn(cards,chosen))select.value=chosen
 select.onchange=change
 line.onchange=()=>{pin.value='';render()}
 pin.onchange=()=>{line.value='';render()}
 $('mapClear').onclick=()=>{change();$('magnify').checked=false}
 $('magnify').onchange=()=>{$('boardMap').scrollTo(0,0)}
 $('boardInspector').addEventListener('click',e=>{
  const el=e.target.closest('[data-pad],[data-net],[data-jump]')
  if(!el)return
  const {jump,lug,pad,net}=el.dataset
  if(jump){
   select.value=jump;change()
   pin.value=lug;line.value=''
   select.scrollIntoView({block:'center'})
  }else if(net&&net!=='-'){
   line.value=net;pin.value=''
  }else if(pad){
   pin.value=pad;line.value=''
  }
  render()
 })
 change()
}
wireViewer(boardData)
