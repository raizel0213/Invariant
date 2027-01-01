const $=id=>document.getElementById(id)
const preference=matchMedia('(prefers-reduced-motion: reduce)')
function motion(on){
 document.body.classList.toggle('still',!on)
 $('motion').textContent=on?'Motion on':'Motion off'
 $('motion').setAttribute('aria-pressed',String(on))
 $('map').style.transform=''
}
motion(!preference.matches)
preference.addEventListener('change',()=>motion(!preference.matches))
$('motion').onclick=()=>motion(document.body.classList.contains('still'))
$('menu').onclick=()=>$('menu').setAttribute('aria-expanded',$('links').classList.toggle('open'))
$('links').onclick=()=>{if($('links').classList.contains('open'))$('menu').click()}
let angle=1,split=false
function project(delta){
 angle=(angle+delta+3)%3
 $('map').src=(split?'split-':'map-')+angle+'.svg'
 $('split').textContent=split?'Assemble':'Explode'
 $('split').setAttribute('aria-pressed',split)
}
$('left').onclick=()=>project(-1)
$('right').onclick=()=>project(1)
$('split').onclick=()=>{split=!split;project(0)}
$('stage').onpointermove=ev=>{
 if(document.body.classList.contains('still')||ev.pointerType!=='mouse')return
 const box=$('stage').getBoundingClientRect()
 $('map').style.transform='rotateY('+((ev.clientX-box.x)/box.width-.5)*10+'deg) rotateX('+(.5-(ev.clientY-box.y)/box.height)*7+'deg)'
}
$('stage').onpointerleave=()=>$('map').style.transform=''
const steps=document.querySelectorAll('.steps button')
const details=[$('detail').textContent,'Follow reverse imports from filters.py through inventory.py and summary.py to capture.py.','The recorded digest no longer matches the source. Recheck before trusting the result.','The fresh recheck failed. Restoring the condition brought the count back to three.']
steps.forEach((button,i)=>button.onclick=()=>{
 steps.forEach(b=>b.setAttribute('aria-pressed',b===button))
 $('detail').textContent=details[i]
 document.querySelector('.screen').src=['regression','impact','stale','recovery'][i]+'.png'
})
