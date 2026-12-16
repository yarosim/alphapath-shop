(function(){
document.querySelectorAll('form#buyform').forEach(function(f){f.addEventListener('submit',function(e){e.preventDefault();});});
var grid=document.getElementById('grid');
if(grid){var cards=[].slice.call(grid.children),cat='all',q=document.getElementById('q'),br=document.getElementById('brand'),so=document.getElementById('sort'),cnt=document.getElementById('count'),em=document.getElementById('empty');
 var orig=cards.slice();
 function apply(){var t=(q.value||'').toLowerCase().trim(),b=br.value,n=0;var list=orig.slice();
  if(so.value!=='featured'){list.sort(function(a,c){var d=parseFloat(a.dataset.price)-parseFloat(c.dataset.price);return so.value==='low'?d:-d});}
  list.forEach(function(c){grid.appendChild(c);var ok=(cat==='all'||c.dataset.cat===cat)&&(b==='all'||c.dataset.brand===b)&&(!t||c.dataset.title.indexOf(t)>-1);c.hidden=!ok;if(ok)n++;});
  cnt.textContent=n;em.hidden=n>0;}
 document.querySelectorAll('.f').forEach(function(f){f.addEventListener('click',function(){document.querySelectorAll('.f').forEach(function(x){x.classList.remove('on');x.setAttribute('aria-pressed','false')});f.classList.add('on');f.setAttribute('aria-pressed','true');cat=f.dataset.cat;apply();});});
 q.addEventListener('input',apply);br.addEventListener('change',apply);so.addEventListener('change',apply);
 document.querySelectorAll('[data-jump]').forEach(function(a){a.addEventListener('click',function(){var b=document.querySelector('.f[data-cat="'+a.dataset.jump+'"]');if(b)b.click();});});
 var h=location.hash.match(/^#shop-(.+)$/);if(h){var b2=document.querySelector('.f[data-cat="'+h[1]+'"]');if(b2)b2.click();}
}
var main=document.getElementById('mainimg');
document.querySelectorAll('.thumb').forEach(function(t){t.addEventListener('click',function(){main.src=t.dataset.src;document.querySelectorAll('.thumb').forEach(function(x){x.classList.remove('on')});t.classList.add('on');});});
var vEl=document.getElementById('variants'),V=vEl?JSON.parse(vEl.textContent):window.VARIANTS,form=document.getElementById('buyform');
if(V&&form){var buy=document.getElementById('buy'),price=document.getElementById('price'),note=document.getElementById('buynote'),fb=form.dataset.fallback;
 function money(x){return x===0?'Free':'$'+x.toFixed(2)}
 function sel(){var o={};form.querySelectorAll('input[type=radio]:checked').forEach(function(i){o[i.dataset.opt]=i.value});return o}
 function match(o){for(var i=0;i<V.length;i++){var v=V[i],ok=true;for(var k in o){if(v.o[k]!==o[k]){ok=false;break}}if(ok)return v}return null}
 function avail(){var cur=sel();form.querySelectorAll('input[type=radio]').forEach(function(i){var o={};for(var k in cur)o[k]=cur[k];o[i.dataset.opt]=i.value;i.disabled=!match(o);});}
 function fix(changed){var o=sel();if(match(o))return;var keep={};if(changed)keep[changed.dataset.opt]=changed.value;var v=match(keep);if(!v)return;form.querySelectorAll('input[type=radio]').forEach(function(i){if(v.o[i.dataset.opt]===i.value)i.checked=true;});}
 function upd(e){fix(e&&e.target);avail();var v=match(sel());
  if(!v){price.textContent='Unavailable';buy.setAttribute('aria-disabled','true');buy.removeAttribute('href');buy.textContent='Choose another option';note.textContent='';return}
  price.textContent=money(v.price);if(v.img&&main)main.src=v.img;buy.dataset.stripeLink=v.link||'';buy.dataset.variantId=v.id;
  if(v.link){buy.href=v.link;buy.removeAttribute('aria-disabled');buy.textContent=v.price===0?'Get it free':'Buy now · '+money(v.price);note.textContent='Secure checkout by Stripe.'}
  else if(fb){buy.href=fb;buy.removeAttribute('aria-disabled');buy.textContent=v.price===0?'Get it free':'Buy now · '+money(v.price);note.textContent='Checkout opens on our partner store.'}
  else{buy.removeAttribute('href');buy.setAttribute('aria-disabled','true');buy.textContent='Checkout opening soon';note.textContent='Stripe checkout for this item is being set up.'}}
 form.addEventListener('change',upd);upd();}
})();