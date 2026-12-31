// Keep zero as the untouched CAD mass in kg. The portable link stores six centigram readings.
const scaleKeys=['massM1','massH1','massWing','massBT1','massESC','massS1']
function readScale(u,hardware,readings){
 const pointer=u.weigh(hardware,...readings)
 const data=new Float64Array(u.memory.buffer,pointer,12)
 return {nominal:Array.from(data.subarray(0,6),kg=>Math.round(kg*1e5)),mass:data[6],
  dx:data[7],dy:data[8],dz:data[9],station:data[10],fits:Boolean(data[11])}
}
function getScale(measure,hardware,query){
 const result=measure(hardware,scaleKeys.map(()=>0))
 if(!query)return {...result,changes:{},query:''}
 const values=query.split('-').map(Number)
 if(!/^\d{1,5}(-\d{1,5}){5}$/.test(query)||values.some(v=>v<=0||v>=50000))return null
 const quantities=values.map((v,i)=>v===result.nominal[i]?0:v*1e-5)
 if(!quantities.some(Boolean))return {...result,changes:{},query:''}
 const changes=Object.fromEntries(scaleKeys.map((key,i)=>[key,quantities[i]]))
 return {...measure(hardware,quantities),changes,query:values.join('-')}
}
function scaleMotion(part,layout){
 if(!layout?.fits)return [0,0,0]
 if(part.group==='Energia')return [layout.dx,layout.dy,layout.dz]
 if(part.group==='Travessa'||(part.group==='Aviônica'&&!['F01','F02'].includes(part.code)))return [layout.dx,0,0]
 return [0,0,0]
}
