function main(){
 initPlots();buildDrawer();bindInput();modelEvidence()
 $('startup').hidden=true
 $('voo').hidden=false
 setupFlight(209,'standard',0)
 tabChanged()
 requestAnimationFrame(animation)
}
main()
