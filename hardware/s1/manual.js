const $=id=>document.getElementById(id)
const pins=[...document.querySelectorAll('#terminals tbody tr')]
const normalize=term=>term.normalize('NFD').replace(/\p{Diacritic}/gu,'').toLowerCase().trim()

function findPins(){
 const query=normalize($('findPin').value)
 const byReference=query&&pins.some(row=>normalize(row.cells[1].textContent)===query)
 const byPad=/^(gp|d)\d+$/.test(query)
 let count=0
 for(const row of pins){
  const cells=[...row.cells]
  const matched=byReference?normalize(cells[1].textContent)===query:
               !query||cells.slice(0,3).some(cell=>normalize(cell.textContent).includes(query))
  let show=matched
  for(const p of cells[3].querySelectorAll('.pins span')){
   const pad=normalize(p.dataset.pad)
   const hit=!!query&&!byReference&&(byPad?pad===query:pad.includes(query)||
             normalize(p.dataset.net).includes(query)||normalize(p.dataset.pin)===query)
   p.hidden=!matched&&!hit
   p.classList.toggle('result',hit)
   show||=hit
  }
  row.hidden=!show
  if(!row.hidden)count++
 }
 $('matches').textContent=count+' de '+pins.length+' itens'
 if(query)$('terminals').open=true
}
$('findPin').addEventListener('input',findPins)
findPins()

const boardData=JSON.parse($('boardData').textContent)
const allBoards=Object.keys(boardData.cards)
for(const board of allBoards)$('supplyBoard').add(new Option(board,board))
const supplies=[...document.querySelectorAll('#lista tbody tr')].map(row=>({
 row,group:row.cells[0].textContent,refs:row.cells[1].textContent.split(' '),
 title:normalize(row.cells[3].textContent+' '+row.cells[4].textContent)
}))
const assemblyOf=ref=>allBoards.find(id=>Object.hasOwn(boardData.cards[id].parts,ref))

function findSupplies(printAll=false){
 const key=printAll?'':normalize($('findSupply').value)
 const named=allBoards.find(id=>id.includes('-')&&normalize(id)===key)
 const chosen=printAll?'':$('supplyBoard').value||named
 const exact=supplies.some(line=>line.refs.includes(key.toUpperCase()))
 let count=0,qty=0
 for(const {row,group,refs,title} of supplies){
  const matches=refs.filter(ref=>(!chosen||chosen===(assemblyOf(ref)||'external'))&&(!exact||normalize(ref)===key))
  const text=title+' '+normalize(group+' '+refs.join(' '))
  row.hidden=!matches.length||(!exact&&!text.includes(key))
  if(row.hidden)continue
  row.cells[0].textContent=chosen&&chosen!=='external'?chosen:exact?assemblyOf(matches[0])||group:group
  row.cells[1].textContent=matches.join(' ')
  row.cells[2].textContent=matches.length
  count++;qty+=matches.length
 }
 $('stockLines').textContent=count+' '+(count===1?'linha':'linhas')+' · '+qty+' '+(qty===1?'peça':'peças')
}
$('findSupply').addEventListener('input',()=>findSupplies())
$('supplyBoard').addEventListener('change',()=>findSupplies())
findSupplies()

const checks=[...document.querySelectorAll('#checks input')]
function progress(){
 $('done').textContent=checks.filter(el=>el.checked).length+' de '+checks.length+' verificações'
}
$('checks').addEventListener('change',progress)
function clearChecks(){
 for(const x of checks)x.checked=false
 progress()
}
$('restart').addEventListener('click',clearChecks)
// Browsers may restore old ticks on reload or back navigation. A new session always starts empty.
window.addEventListener('pageshow',clearChecks)

const sections=[...document.querySelectorAll('aside a')]
let mark
function updateMark(){
 const next=sections.filter(a=>$(a.hash.slice(1)).getBoundingClientRect().top<=125).at(-1)||sections[0]
 if(mark===next)return
 mark?.removeAttribute('aria-current')
 mark=next
 mark.setAttribute('aria-current','location')
}
window.addEventListener('scroll',updateMark,{passive:true})
function openTarget(){
 const target=$(location.hash.slice(1))
 if(target?.matches('details'))target.open=true
 if(target?.closest('details'))target.scrollIntoView()
 updateMark()
}
window.addEventListener('load',openTarget)
window.addEventListener('hashchange',openTarget)
if(location.protocol==='file:'){
 $('offlineNote').hidden=false
 for(const link of document.querySelectorAll('a[href="bancada-s1.csv"]')){
  link.href='data:text/csv;base64,'+offlineSheet
  link.download='bancada-s1.csv'
 }
 for(const link of document.querySelectorAll('[data-kit]'))link.hidden=true
}
let printState=[]
window.addEventListener('beforeprint',()=>{
 findSupplies(true)
 printState=[...document.querySelectorAll('details:not([open])')]
 for(const d of printState)d.open=true
 for(const element of document.querySelectorAll('#terminals tr, .pins span, #lista tbody tr'))element.hidden=false
})
window.addEventListener('afterprint',()=>{
 for(const d of printState)d.open=false
 findSupplies()
 findPins()
})
