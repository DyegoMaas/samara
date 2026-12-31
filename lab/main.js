function main(){
 if(location.protocol==='file:'){
  for(const link of document.querySelectorAll('a[download]'))link.hidden=true
  if(location.pathname.endsWith('/lab/index.html')){
   for(const link of document.querySelectorAll('a[href="anterior.html"]'))link.href='original.html'
   for(const link of document.querySelectorAll('a[href^="projeto.html"],a[href^="manual.html"]'))link.href='../'+link.getAttribute('href')
  }
 }
 s1Study();initPlots();buildDrawer();bindInput();modelEvidence()
 $('startup').hidden=true
 $('voo').hidden=false
 const url=new URLSearchParams(location.search)
 const mode=url.get('voo')
 const motor=url.get('motor')==='mt'?'mt':'rs'
 if(mode==='critico'&&s1Data.example)useS1Run(motor,'holdout',undefined,false)
 else if(mode==='atraso'||mode==='compensado')useS1Run(motor,mode==='atraso'?'unseen_ms':'known_ms',20,false)
 else{
  const query=url.get('balanca')
  const readings=query?getScale(engine.weigh,builds[motor].params.hardware,query):null
  setupFlight(motor,'standard',mode==='missao'?21:mode==='ciclos'?20:0,false,readings)
  if(query&&!readings?.fits){
   eventName='Pesagens inválidas ou fora do curso da travessa. Carregamos o projeto de referência. Confira os valores em Projeto.'
   resetFlight()
  }
 }
 if(url.has('balanca')&&['critico','atraso','compensado'].includes(mode)){
  eventName+=' As pesagens do endereço valem apenas para a missão e o voo livre.'
  resetFlight()
 }
 tabChanged()
 requestAnimationFrame(animation)
}
main()
