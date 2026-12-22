(function(){
'use strict';
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var nl=document.documentElement.lang==='nl',L=function(en,d){return nl?d:en};
/* homepage film and the changing word: start after the page has loaded, one button stops both */
var still=matchMedia('(prefers-reduced-motion: reduce)').matches,fm=$('#film'),rt=$('.rot');
if(fm&&!still)addEventListener('load',function(){var play=true,b=$('#film-b'),v=null,ws=rt.dataset.words.split('|'),k=0;
 ws.slice(1).forEach(function(w){var e=document.createElement('b');e.textContent=w;e.setAttribute('aria-hidden','true');rt.append(' ',e)});var bs=$$('b',rt);
 setInterval(function(){if(!play||document.hidden)return;var o=bs[k];k=(k+1)%bs.length;bs.forEach(function(e){e.classList.remove('off')});o.classList.remove('on');o.classList.add('off');bs[k].classList.add('on')},2300);
 if(!(navigator.connection&&navigator.connection.saveData)){v=document.createElement('video');v.muted=true;v.loop=true;v.playsInline=true;v.setAttribute('muted','');v.setAttribute('playsinline','');v.setAttribute('aria-hidden','true');v.tabIndex=-1;v.src=innerWidth<innerHeight?fm.dataset.tall:fm.dataset.wide;
  v.addEventListener('playing',function(){v.classList.add('on')});v.addEventListener('error',function(){v.remove();v=null});fm.appendChild(v);var pr=v.play();if(pr)pr.catch(function(){});
  if(window.IntersectionObserver)new IntersectionObserver(function(e){if(!v)return;if(e[0].isIntersecting&&play){var q=v.play();if(q)q.catch(function(){})}else v.pause()}).observe(fm)}
 b.hidden=false;b.addEventListener('click',function(){play=!play;if(v){if(play)v.play();else v.pause()}b.textContent=play?b.dataset.on:b.dataset.off})});
/* figures count up once */
var fg=$('#figures');if(fg&&!still&&window.IntersectionObserver){var fo=new IntersectionObserver(function(es){if(!es[0].isIntersecting)return;fo.disconnect();$$('[data-n]',fg).forEach(function(x){var N=+x.dataset.n,tail=x.textContent.replace(/^[^0-9]*[0-9]+/,''),pre=(x.textContent.match(/^[^0-9]*/)||[''])[0],t0=performance.now();(function f(t){var q=Math.min(1,(t-t0)/1100),v=Math.round(N*(1-Math.pow(1-q,3)));x.textContent=pre+v+tail;if(q<1)requestAnimationFrame(f)})(t0)})},{threshold:.5});fo.observe(fg)}
/* one button always within reach on small screens; away while a form or the hero is in view */
var dk=$('#dock');if(dk){var W=(window.PD_CONFIG||{}).WHATSAPP;if(W){[dk,document.body].forEach(function(p,i){var a=document.createElement('a');a.href='https://wa.me/'+W;a.target='_blank';a.rel='noopener';a.className=i?'wa':'btn wa-b';a.textContent=i?L('WhatsApp Jalal','App Jalal'):'WhatsApp';p.appendChild(a)})}
 if(window.IntersectionObserver){var seen=new Set(),dob=new IntersectionObserver(function(es){es.forEach(function(x){x.isIntersecting?seen.add(x.target):seen.delete(x.target)});dk.classList.toggle('show',!seen.size);document.body.classList.toggle('at-hero',[].concat(Array.from(seen)).some(function(x){return x.classList.contains('hero')}))});$$('.hero,.shero,.form').forEach(function(x){dob.observe(x)})}else dk.classList.add('show')}
/* mobile menu closes after a choice */
var m=$('.mob');if(m){m.addEventListener('click',function(e){if(e.target.closest('a'))m.open=false});document.addEventListener('keydown',function(e){if(e.key==='Escape')m.open=false});document.addEventListener('click',function(e){if(!e.target.closest('.mob'))m.open=false})}
/* city list and map light up together */
$$('[data-city]').forEach(function(a){['mouseenter','focus','mouseleave','blur'].forEach(function(t){a.addEventListener(t,function(){var on=t==='mouseenter'||t==='focus';$$('[data-city="'+a.dataset.city+'"]').forEach(function(x){x.classList.toggle('hot',on)})})})});
var cl=$('#city-lead');if(cl)$$('[data-lead]').forEach(function(a){['mouseenter','focus'].forEach(function(t){a.addEventListener(t,function(){cl.textContent=a.dataset.lead})});['mouseleave','blur'].forEach(function(t){a.addEventListener(t,function(){cl.textContent=cl.dataset.base})})});
/* forms */
var ERR={email:L('Check your email address.','Controleer je e-mailadres.'),radio:L('Choose an option.','Kies een optie.'),regio:L('Tell us which city or region.','Vul een stad of regio in.'),budget:L('Tell us your budget, a rough figure is fine.','Vul je budget in, ongeveer is genoeg.'),naam:L('Enter your name.','Vul je naam in.'),consent:L('Tick the box so we may contact you.','Vink het vakje aan, dan mogen we contact opnemen.'),send:L('Your request was not sent. Check your connection and try again.','Je aanvraag is niet verstuurd. Controleer je verbinding en probeer het opnieuw.')};
$$('.form').forEach(function(f){
 var panes=$$('.pane',f),n=1,N=panes.length,next=$('[data-next]',f),prev=$('[data-prev]',f),send=$('[data-send]',f),last=$('.last',f),busy=false;
 function show(i,focus){n=i;panes.forEach(function(p,k){p.hidden=k!==i-1});$$('.prog i',f).forEach(function(b,k){b.classList.toggle('on',k<i)});$('.prog',f).setAttribute('aria-valuenow',i);prev.hidden=i===1;next.hidden=i===N;send.hidden=i!==N;last.hidden=i!==N;if(focus){$('h3',panes[i-1]).focus({preventScroll:true});var y=f.getBoundingClientRect().top;if(y<90)scrollTo({top:scrollY+y-110})}}
 function valid(box){var i=$('input',box),name=box.dataset.field,msg='';if(i.type==='radio'){if(!$('input:checked',box))msg=ERR.radio}else if(i.required&&!i.value.trim())msg=ERR[name]||ERR.radio;else if(i.type==='email'&&!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(i.value.trim()))msg=ERR.email;$('.msg',box).textContent=msg;box.classList.toggle('bad',!!msg);i.setAttribute('aria-invalid',String(!!msg));return !msg}
 function check(){var bad=$$('[data-field]',panes[n-1]).filter(function(b){return !valid(b)});if(bad.length)$('input',bad[0]).focus();return !bad.length}
 ['input','change'].forEach(function(ev){f.addEventListener(ev,function(e){var b=e.target.closest('[data-field]');if(b&&b.classList.contains('bad'))valid(b)})});
 next.addEventListener('click',function(){if(check())show(n+1,true)});prev.addEventListener('click',function(){show(n-1,true)});
 f.addEventListener('submit',function(e){e.preventDefault();if(n<N){if(check())show(n+1,true);return}if(busy||!check())return;
  var ok=f.elements.akkoord.checked;$('[data-consent]',f).textContent=ok?'':ERR.consent;if(!ok){f.elements.akkoord.focus();return}
  var C=window.PD_CONFIG||{},d={access_key:C.FORM_ACCESS_KEY,subject:f.dataset.subject,from_name:'Property Direct website',aanvraag:f.dataset.kind};
  ['naam','email','telefoon','wens','op_zoek_naar','regio','budget','prijsklasse','huurperiode','gewenste_ingangsdatum','aantal_woningen','bericht'].forEach(function(k){var el=f.elements[k];if(el)d[k]=(el.value||'').trim()});
  d.toestemming='Ja';d.taal=f.dataset.lang;
  function done(){[$('.prog',f),last,$('.acts',f)].concat(panes).forEach(function(x){x.hidden=true});var q=$('.done',f);q.hidden=false;q.focus({preventScroll:true});f.scrollIntoView({block:'center'})}
  if(f.elements.botcheck.checked){done();return}
  busy=true;var t=send.textContent;send.textContent=L('Sending…','Versturen…');$('.err',f).textContent='';
  var ac=window.AbortController?new AbortController():null,tm=setTimeout(function(){if(ac)ac.abort()},15000);
  fetch(C.FORM_ENDPOINT,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(d),signal:ac?ac.signal:undefined}).then(function(x){return x.json()}).then(function(j){if(!j||j.success!==true)throw 0;done()}).catch(function(){$('.err',f).textContent=ERR.send}).then(function(){clearTimeout(tm);busy=false;send.textContent=t})});
 show(1);
});
var rf=$('.form[data-kind=huren]');function pick(name,val){if(!rf||!val)return;var r=$$('input[name="'+name+'"]',rf);r.forEach(function(i){if(i.type==='radio')i.checked=i.value===val;else i.value=val})}
var fi=$('#finder');if(fi)fi.addEventListener('submit',function(e){e.preventDefault();['op_zoek_naar','regio'].forEach(function(k){pick(k,fi.elements[k].value)});if(!fi.elements.regio.value)$('#f-regio').value='';$('#register').scrollIntoView();$('.pane h3',rf).focus({preventScroll:true})});
try{var q=new URLSearchParams(location.search);pick('regio',q.get('city')||q.get('stad'))}catch(e){}
})();
