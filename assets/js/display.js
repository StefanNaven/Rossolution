// Solar altitude and hour angle using the equation of time and solar declination.
function solar(time,lat,lon){
 const r=Math.PI/180, sin=x=>Math.sin(x*r),cos=x=>Math.cos(x*r)
 const t=(time/86400000-10957.5)/36525
 const L=(280.46646+t*(36000.76983+0.0003032*t))%360
 const M=357.52911+t*(35999.05029-.0001537*t)
 const e=.016708634-t*(.000042037+.0000001267*t)
 const C=sin(M)*(1.914602-t*(.004817+.000014*t))+sin(2*M)*(.019993-.000101*t)+sin(3*M)*.000289
 const w=125.04-1934.136*t
 const ob=23.439291-.0130042*t+.00256*cos(w)
 const dec=Math.asin(sin(ob)*sin(L+C-.00569-.00478*sin(w)))/r
 const y=Math.tan(ob*r/2)**2
 const eq=4/r*(y*sin(2*L)-2*e*sin(M)+4*e*y*sin(M)*cos(2*L)-.5*y*y*sin(4*L)-1.25*e*e*sin(2*M))
 const hour=((time/60000+eq+4*lon)%1440)/4-180
 const elevation=Math.asin(Math.min(1,Math.max(-1,sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(hour))))/r
 return {elevation,morning:hour<0}
}
function daylight(time,coords){
 const {elevation,morning}=solar(time,...coords)
 return elevation>=3?'day':elevation<=-6?'night':morning?'dawn':'dusk'
}
function sunTimes(now,coords){
 const d=new Date(now)
 d.setHours(0,0,0,0)
 const start=+d, end=+d.setDate(d.getDate()+1)
 const above=t=>solar(t,...coords).elevation>=-.833
 const events=[]
 let prev=above(start)
 for(let t=start+600000;t<=end;t+=600000){
  const next=above(t)
  if(next===prev)continue
  let a=t-600000,b=t
  while(b-a>1000){const mid=(a+b)/2;if(above(mid)===prev)a=mid;else b=mid}
  events.push((next?'Soluppgång ':'Solnedgång ')+new Date(b+30000).toLocaleTimeString('sv-SE',{hour:'2-digit',minute:'2-digit'}))
  prev=next
 }
 return events.join(' · ') || (prev?'Solen är uppe hela dygnet':'Solen går inte upp i dag')
}
// Approximate illuminated part of the Moon from the solar and lunar longitudes.
function elongation(time){
 const days=time/86400000-10957.5, rad=Math.PI/180,s=x=>Math.sin(x*rad)
 const D=297.8502+12.190749*days,M=357.529+.98560028*days,P=134.963+13.064993*days
 return (D+6.289*s(P)+1.274*s(2*D-P)+.658*s(2*D)+.214*s(2*P)-1.915*s(M))*rad
}
function lunar(time){
 const angle=elongation(time)
 const lit=Math.sin(angle)>=0?1:0,c=Math.cos(angle)
 return 'M0 -53 A53 53 0 0 '+lit+' 0 53 A'+Math.abs(53*c)+' 53 0 0 '+(c>=0?1-lit:lit)+' 0 -53Z'
}
function illustrationUrl(src,origin,phase,moonIndex){
 const url=new URL(src,origin)
 if(url.origin!==origin || !/^\/assets\/images\/(architecture|compass|news-(architecture|default|security))\.svg$/.test(url.pathname)) return src
 const hasMoon=!url.pathname.endsWith('/news-architecture.svg')
 const variant=phase==='night'&&hasMoon?'night-'+moonIndex:phase
 // WebKit can reuse the previous SVG rendering when only the fragment changes.
 // The query separates cached renderings; the fragment selects the SVG's :target.
 url.searchParams.set('sky',variant)
 url.hash=phase==='day'?'':variant
 return url.href
}
if(typeof document==='undefined')module.exports={solar,daylight,sunTimes,lunar,illustrationUrl}
else {
 const $=id=>document.getElementById(id),root=document.documentElement
 const dark=matchMedia('(prefers-color-scheme: dark)'), reduced=matchMedia('(prefers-reduced-motion: reduce)')
 const get=k=>{try{return localStorage.getItem('rossolution-'+k)}catch{return null}}
 const save=(k,v)=>{try{localStorage.setItem('rossolution-'+k,v)}catch{}}
 // Preview only in this tab, including when opening an article or using Back.
 function readPreview(){
  try{
   const value=sessionStorage.getItem('rossolution-preview')
   return Object.hasOwn(names,value)?value:null
  }catch{return null}
 }
 function setPreview(value){
  preview=value
  try{
   if(value) sessionStorage.setItem('rossolution-preview',value)
   else sessionStorage.removeItem('rossolution-preview')
  }catch{}
 }
 const names={dawn:'Gryning',day:'Dag',dusk:'Skymning',night:'Natt'}
 const modes={light:'Ljust',dark:'Mörkt',system:'System',auto:'Dynamiskt'}
 let mode=Object.hasOwn(modes,get('mode'))?get('mode'):'auto', preview=readPreview(), exact=null, note='',pending=false
 function fallback(){
  const zone=Intl.DateTimeFormat().resolvedOptions().timeZone
  const p=zones[zone] || Object.entries(zones).find(([key])=>{try{return new Intl.DateTimeFormat('en',{timeZone:key}).resolvedOptions().timeZone===zone}catch{return false}})?.[1]
  return p?[p,'Tidszon · '+zone.replaceAll('_',' ')]:[[0,-new Date().getTimezoneOffset()/4],'Grov uppskattning från UTC-offset vid ekvatorn']
 }
 let estimate=fallback()
 function render(){
  const now=Date.now(),coords=exact||estimate[0]
  const phase=preview||({light:'day',dark:'night',system:dark.matches?'night':'day',auto:daylight(now,coords)})[mode]
  root.dataset.sky=phase
  const angle=elongation(now)*(coords[0]<0?-1:1)
  const moonIndex=(Math.round(angle*16/Math.PI)%32+32)%32
  for(const img of document.querySelectorAll('.perspective-art img,.news-image img,.article-image img,.tool-illustration')){
   const src=illustrationUrl(img.src,location.origin,phase,moonIndex)
   if(img.src!==src) img.src=src
  }
  $('phase')?.setAttribute('d',lunar(now))
  $('moon')?.setAttribute('transform','translate(1215 285) rotate('+(coords[0]<0?180:0)+')')
  $('info').textContent=preview?'Förhandsvisning · '+names[phase]:modes[mode]+' · '+names[phase]
  $('local').hidden=mode!=='auto'
  $('where').textContent=(exact?'Din position':estimate[1])+' · '+sunTimes(now,coords)+(note?' · '+note:'')
  $('locate').textContent=pending?'Hämtar position…':exact?'Använd tidszonen i stället':'Använd enhetens position'
  $('locate').disabled=pending
  $('restore').hidden=!preview
  $('restore').textContent=names[phase]+' · Tillbaka till '+modes[mode].toLowerCase()+' ×'
  $('display').title=$('info').textContent
  for(const btn of $('modes').children)btn.setAttribute('aria-pressed',mode===btn.value&&!preview)
  for(const btn of $('phases').children)btn.setAttribute('aria-pressed',preview===btn.value)
 }
 function motion(){
  const stored=get('motion')
  $('motion').checked=stored===null?!reduced.matches:stored==='true'
  root.classList.toggle('still',!$('motion').checked)
 }
 $('motion').onchange=()=>{save('motion',$('motion').checked);root.classList.toggle('still',!$('motion').checked)}
 reduced.onchange=motion
 dark.onchange=render
 function panel(show){
  $('panel').hidden=!show
  $('display').setAttribute('aria-expanded',show)
  if(show){menu(false);$('close').focus({preventScroll:true})}
 }
 function menu(show){
  $('links').classList.toggle('open',show)
  $('menu').setAttribute('aria-expanded',show)
 }
 $('menu').onclick=()=>menu(!$('links').classList.contains('open'))
 $('display').onclick=()=>panel($('panel').hidden)
 $('close').onclick=()=>{panel(false);$('display').focus()}
 document.addEventListener('click',e=>{
  if(!e.target.closest('#panel,#display'))panel(false)
  if(!e.target.closest('#menu'))menu(false)
 })
 document.addEventListener('keydown',e=>{if(e.key==='Escape'){
  if(!$('panel').hidden){panel(false);$('display').focus()}
  else if(preview){setPreview(null);render()}
  menu(false)
 }})
 for(const btn of $('modes').children)btn.onclick=()=>{
  mode=btn.value;setPreview(null);save('mode',mode);render()
  if(mode!=='auto')panel(false)
 }
 for(const btn of $('phases').children)btn.onclick=()=>{
  setPreview(btn.value);render();panel(false);$('restore').focus({preventScroll:true})
 }
 $('restore').onclick=()=>{setPreview(null);render();$('display').focus({preventScroll:true})}
 $('locate').onclick=()=>{
  setPreview(null);note=''
  if(exact){exact=null;render();return}
  function fail(){pending=false;note='Plats saknas. Tidszonen används.';render()}
  if(!navigator.geolocation)return fail()
  pending=true;render()
  try{navigator.geolocation.getCurrentPosition(({coords})=>{
   exact=[coords.latitude,coords.longitude];pending=false;render()
  },fail,{timeout:10000,maximumAge:600000,enableHighAccuracy:false})}catch{fail()}
 }
 function refresh(){estimate=fallback();render()}
 window.addEventListener('pageshow',e=>{
  if(!e.persisted)return
  preview=readPreview()
  if(Object.hasOwn(modes,get('mode')))mode=get('mode')
  motion();refresh()
 })
 motion();render()
 requestAnimationFrame(()=>requestAnimationFrame(()=>root.classList.add('ready')))
 setInterval(refresh,60000)
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()})
}
