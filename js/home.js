(function(){
'use strict';
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var nl=document.documentElement.lang==='nl',L=function(en,d){return nl?d:en};
/* hero film: only when motion and data allow it */
var v=$('#hero-video'),c=navigator.connection||{};
if(v){if(matchMedia('(prefers-reduced-motion: reduce)').matches||c.saveData||/2g/.test(c.effectiveType||''))v.remove();else{
 v.muted=true;v.src=innerHeight>innerWidth?'/assets/media/hero-4-9x16.mp4':(v.canPlayType('video/webm; codecs="vp9"')?'/assets/media/hero-4.webm':'/assets/media/hero-4.mp4');
 var b=$('.pause');v.addEventListener('playing',function(){v.classList.add('on');b.hidden=false},{once:true});
 b.addEventListener('click',function(){var p=v.paused;if(p)v.play();else v.pause();b.setAttribute('aria-pressed',String(!p));b.textContent=p?b.dataset.pause:b.dataset.play});
 var pr=v.play();if(pr&&pr.catch)pr.catch(function(){})}}
/* mobile menu closes after a choice */
var m=$('.mob');if(m){m.addEventListener('click',function(e){if(e.target.closest('a'))m.open=false});document.addEventListener('keydown',function(e){if(e.key==='Escape')m.open=false});document.addEventListener('click',function(e){if(!e.target.closest('.mob'))m.open=false})}
/* city list and map light up together */
$$('[data-city]').forEach(function(a){['mouseenter','focus','mouseleave','blur'].forEach(function(t){a.addEventListener(t,function(){var on=t==='mouseenter'||t==='focus';$$('[data-city="'+a.dataset.city+'"]').forEach(function(x){x.classList.toggle('hot',on)})})})});
var cl=$('#city-lead');if(cl)$$('[data-lead]').forEach(function(a){['mouseenter','focus'].forEach(function(t){a.addEventListener(t,function(){cl.textContent=a.dataset.lead})});['mouseleave','blur'].forEach(function(t){a.addEventListener(t,function(){cl.textContent=cl.dataset.base})})});
/* story: the picture follows the step in view */
var fr=$$('.frame picture');if(fr.length&&window.IntersectionObserver){var so=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){var i=$$('.story-t li').indexOf(x.target);fr.forEach(function(f,k){f.classList.toggle('on',k===i)})}})},{rootMargin:'-45% 0px -45% 0px'});$$('.story-t li').forEach(function(x){so.observe(x)})}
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
  ['naam','email','telefoon','wens','op_zoek_naar','regio','budget','prijsklasse','huurperiode','gewenste_ingangsdatum','aantal_personen','profiel'].forEach(function(k){var el=f.elements[k];if(el)d[k]=(el.value||'').trim()});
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
