function main(){
 if(location.protocol==='file:'){
  for(const link of document.querySelectorAll('a[download]'))link.hidden=true
  if(location.pathname.endsWith('/lab/index.html')){
   for(const link of document.querySelectorAll('a[href="anterior.html"]'))link.href='original.html'
  }
 }
 initPlots();buildDrawer();bindInput();modelEvidence()
 $('startup').hidden=true
 $('voo').hidden=false
 setupFlight(209,'standard',0)
 tabChanged()
 requestAnimationFrame(animation)
}
main()
