(function(){if(document.querySelector('script[src*="ozelgun.js"]'))return;var s=document.createElement('script');s.src='/api/public/ozelgun.js';s.defer=true;
s.setAttribute('data-k','site');s.setAttribute('data-logo','header a.logo img, a.logo img');document.head.appendChild(s)})();
(function(){
var els=document.querySelectorAll('[data-kamp]');if(!els.length)return;
var off=0,end=0,tm=0,tries=0;
function set(k,v){document.querySelectorAll('[data-k="'+k+'"]').forEach(function(e){if(v!=null&&v!=='')e.textContent=v})}
var KEYS=['strip','l1','l2','em','lead','bt','bb','bs','cta'],MAP={bt:'badge_top',bb:'badge_big',bs:'badge_sub'};
function ready(){document.documentElement.setAttribute('data-kok','1');kisisel()}
/* Demo başvurusu yapmış ziyaretçi: genel kampanya şeridi yerine kısa bir "örnek bitiş" şeridi. Son 30 günden önce yalnız ilk açılışta,
   son 30 günde günde bir kez görünür; sonra kapanır. */
function kisisel(){var st,b;try{st=JSON.parse(localStorage.getItem('ok-demo')||'null')}catch(e){st=null}
 if(!st||!st.b)return;b=+st.b;var left=Math.ceil((b-Date.now())/864e5);
 if(left<=0){try{localStorage.removeItem('ok-demo')}catch(e){}return}
 var strips=document.querySelectorAll('.kst,.kst2');if(!strips.length)return;
 if(window.__okDemoGor===undefined){var gor=false,bug=new Date().toISOString().slice(0,10);
  try{if(left>30){gor=!localStorage.getItem('ok-demo-ilk');if(gor)localStorage.setItem('ok-demo-ilk','1')}
   else{gor=localStorage.getItem('ok-demo-g')!==bug;if(gor)localStorage.setItem('ok-demo-g',bug)}}catch(e){gor=true}
  window.__okDemoGor=gor}
 if(!window.__okDemoGor){strips.forEach(function(x){x.remove()});document.documentElement.removeAttribute('data-kon');return}
 var tar=new Date(b).toLocaleDateString('tr-TR',{day:'numeric',month:'long',year:'numeric'});
 strips.forEach(function(x){if(x.getAttribute('data-kisisel'))return;x.setAttribute('data-kisisel','1');x.classList.add('kb');
  x.innerHTML='<div class="kb-in" style="min-height:44px;justify-content:center;gap:14px"><span class="kb-x" style="flex:0 1 auto"><span><b>Örnek hesabınız açık</b> '+tar+' tarihine kadar, '+left+' gün kaldı.</span></span><a href="/salon" style="color:#fff;font-weight:700;text-decoration:underline;white-space:nowrap">Panele gir</a></div><button type="button" aria-label="Şeridi kapat" style="position:absolute;right:8px;top:8px;width:28px;height:28px;background:transparent;border:0;color:#ffffffb3;font-size:20px;cursor:pointer">×</button>';
  x.querySelector('button').onclick=function(){x.remove();document.documentElement.removeAttribute('data-kon')}})}
function paint(c){KEYS.forEach(function(k){set(k,c[MAP[k]||k])});if(c.accent)document.documentElement.style.setProperty('--ka',c.accent)}
function kv(c){return c&&(!c.always||c.ucretsiz_ay>0)}
try{var cc=JSON.parse(localStorage.getItem('kamp-c')||'null');if(cc&&cc.strip&&kv(cc)){end=cc.end_ms||0;off=0;paint(cc);build(cc);ready();document.documentElement.setAttribute('data-kon','1');tick();if(end)tm=setInterval(tick,1000)}}catch(e){}
setTimeout(ready,1200);
var st=document.createElement('style');st.id='kb-css';st.textContent='.kst.kb,.kst2.kb{display:block;background:linear-gradient(90deg,var(--ka,#A56B9F) 0%,#2E1A2E 58%,#000 100%);color:#fff;border:0;padding:0;position:relative;z-index:51}\n.kb .kb-in{display:flex!important;max-width:1240px;margin:0 auto;padding:9px 46px 9px 18px;min-height:64px;box-sizing:border-box;display:flex;align-items:center;justify-content:space-between;gap:14px;color:#fff;text-decoration:none}\n.kb .kb-x{display:flex;flex-direction:column;gap:5px;min-width:0;font:500 12.5px/1.25 var(--fb,system-ui);text-align:left}\n.kb .kb-x b{font:700 12.5px/1.2 var(--fb,system-ui);background:none;border:0;padding:0;color:#fff}\n.kb .kb-x span{font-weight:500;color:#fff}\n.kb .kb-t{flex:none;display:flex;gap:16px;align-items:flex-end}\n.kb .kb-t[hidden]{display:none}\n.kb .kb-t div{display:flex;flex-direction:column;align-items:center;gap:1px;min-width:34px}\n.kb .kb-t b{font:700 22px/1 var(--fb,system-ui);font-variant-numeric:tabular-nums;color:#fff;background:none;border:0;padding:0;letter-spacing:-.01em}\n.kb .kb-t small{font:500 10px/1.1 var(--fb,system-ui);text-transform:uppercase;letter-spacing:.02em;color:#fff;opacity:.92}\n.kb .kb-in:focus-visible{outline:2px solid #fff;outline-offset:-4px}\n.kst2.kb button{position:absolute;right:8px;top:8px;translate:none;width:28px;height:28px;background:transparent;color:#ffffffb3}\n@media(min-width:900px){.kb .kb-in{justify-content:center;gap:44px;min-height:72px}.kb .kb-x{flex-direction:row;align-items:baseline;gap:12px;font-size:16px}.kb .kb-x b{font-size:18px}.kb .kb-t b{font-size:26px}.kb .kb-t small{font-size:11px}.kb .kb-t{gap:20px}.kb .kb-t div{min-width:44px}}\n.kb .kb-x{flex:1 1 0;min-width:0}.kb .kb-x span{white-space:normal;overflow-wrap:anywhere}.kst.kb .kb-in{padding-right:14px}@media(max-width:480px){.kb .kb-in{gap:8px;padding-left:12px}.kb .kb-t{gap:9px}.kb .kb-t div{min-width:27px}.kb .kb-t b{font-size:19px}.kb .kb-t small{font-size:9px;letter-spacing:0}.kb .kb-x,.kb .kb-x b{font-size:12px}}@media(max-width:390px){.kb .kb-in{padding-left:12px;gap:8px}.kb .kb-t{gap:10px}.kb .kb-t div{min-width:30px}.kb .kb-t b{font-size:19px}.kb .kb-x,.kb .kb-x b{font-size:12px}}\n@media(prefers-reduced-motion:no-preference){.kb .kb-t b{transition:opacity .15s}}\n\n.kb .kb-f{flex:none;display:flex;align-items:center;gap:14px}\n.kb .kb-6{display:flex;align-items:center;gap:6px;background:#fff;color:#2E1A2E;border-radius:10px;padding:5px 10px 5px 8px}\n.kb .kb-6 b{font:800 28px/1 var(--fb,system-ui);color:var(--ka,#7D4A78);background:none;border:0;padding:0}\n.kb .kb-6 small{font:700 9.5px/1.05 var(--fb,system-ui);letter-spacing:.04em;color:#2E1A2E}\n.kb .kb-bar{display:grid;grid-template-columns:repeat(12,9px);gap:3px}\n.kb .kb-bar i{height:20px;border-radius:3px;background:#ffffff2e}\n.kb .kb-bar i.on{background:#D2A7C8}\n.kb.kb .kb-f.kb-an .kb-bar i.on{animation:kbdol .5s calc(var(--i)*90ms) both}\n@keyframes kbdol{from{transform:scaleY(.2);opacity:.2}to{transform:none;opacity:1}}\n.kb .kb-g{display:flex;flex-direction:column;gap:2px;min-width:0}\n.kb .kb-g b{font:700 22px/1 var(--fb,system-ui);font-variant-numeric:tabular-nums;color:#fff;background:none;border:0;padding:0}\n.kb .kb-g small{font:500 10.5px/1.15 var(--fb,system-ui);color:#fff;opacity:.9;white-space:nowrap}\n@media(max-width:899px){.kb .kb-bar{display:none}.kb .kb-6 b{font-size:22px}.kb .kb-g b{font-size:18px}.kb .kb-g small{font-size:10px}.kb .kb-f{gap:8px}}\n@media(max-width:520px){.kb .kb-g small{white-space:normal;max-width:96px}}\n';document.head.appendChild(st);
function build(c){if(!kv(c))return;var pp=String(c.strip||'').split(/:\s+/),a=pp.length>1?pp.shift():'',b=pp.join(': ')||String(c.strip||'');
 document.querySelectorAll('.kst,.kst2').forEach(function(s){var in2=s.classList.contains('kst2')?s.querySelector('.in'):s,eski=s.querySelector('.kb-in');if(eski)in2=eski.parentNode;if(!in2)return;
  var h=document.createElement('a');h.className='kb-in';h.href='/fiyatlar.html';
  var x=document.createElement('span');x.className='kb-x';if(a){var b1=document.createElement('b');b1.textContent=a;x.appendChild(b1)}var s2=document.createElement('span');s2.textContent=b;x.appendChild(s2);h.appendChild(x);
  var t=document.createElement('span');t.className='kb-t';t.setAttribute('data-kt','');t.hidden=!end;['gün','saat','dakika','saniye'].forEach(function(l){var d=document.createElement('div'),n=document.createElement('b'),m=document.createElement('small');n.textContent='0';m.textContent=l;d.appendChild(n);d.appendChild(m);t.appendChild(d)});h.appendChild(t);if(c.ucretsiz_ay>0&&!end)h.appendChild(serbest(c));
  while(in2.firstChild)in2.removeChild(in2.firstChild);in2.appendChild(h);s.classList.add('kb');if(in2!==s){in2.style.cssText='padding:0;min-height:0;display:block;max-width:none'}
  var bt=s.querySelector('button');if(bt&&s.classList.contains('kst2')&&bt.parentNode!==s)s.appendChild(bt)})}
function serbest(c){var ay=c.ucretsiz_ay,b0=new Date(Date.now()+off),bt=new Date(b0);bt.setMonth(bt.getMonth()+ay);if(bt.getDate()!==b0.getDate())bt.setDate(0);
 var gun=Math.round((bt-b0)/864e5),f=document.createElement('span');f.className='kb-f';f.setAttribute('aria-label',ay+' ay ücretsiz kullanım, bugün başlayana '+bt.toLocaleDateString('tr-TR')+' tarihine kadar');
 var a=document.createElement('span');a.className='kb-6';a.innerHTML='<b>'+ay+'</b><small>AY<br>ÜCRETSİZ</small>';f.appendChild(a);
 var bar=document.createElement('span');bar.className='kb-bar';bar.setAttribute('aria-hidden','true');for(var i=0;i<12;i++){var s=document.createElement('i');if(i<ay)s.className='on';s.style.setProperty('--i',i);bar.appendChild(s)}f.appendChild(bar);
 var g=document.createElement('span');g.className='kb-g';var gb=document.createElement('b'),gs=document.createElement('small');gb.textContent=gun;gs.textContent='gün ücretsiz · bitiş '+bt.toLocaleDateString('tr-TR',{day:'numeric',month:'short',year:'numeric'});g.appendChild(gb);g.appendChild(gs);f.appendChild(g);
 var rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
 if(!rm&&!window.__kbsay){window.__kbsay=1;var t0=0,d=1100;gb.textContent='0';requestAnimationFrame(function st(ts){if(!t0)t0=ts;var k=Math.min(1,(ts-t0)/d);gb.textContent=Math.round(gun*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(st)});f.classList.add('kb-an')}
 return f}
function p2(n){return n<10?'0'+n:''+n}
function tick(){document.documentElement.toggleAttribute('data-kend',!!end);var left=end?end-(Date.now()+off):0;
 var strip=document.querySelectorAll('[data-kc]'),box=document.querySelectorAll('[data-kt]');
 if(!end){strip.forEach(function(e){e.textContent=''});box.forEach(function(e){e.hidden=true});return}
 if(left<=0){clearInterval(tm);setTimeout(load,1500);return}
 var s=Math.floor(left/1e3),d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60),c=s%60;
 strip.forEach(function(e){e.textContent=(d?d+' gün ':'')+p2(h)+':'+p2(m)+':'+p2(c)});
 box.forEach(function(e){e.hidden=false;var v=[d,h,m,c];e.querySelectorAll('b').forEach(function(b,i){b.textContent=i?p2(v[i]):v[i]})})}
function load(){fetch('/api/public/campaign',{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(c){
 tries=0;off=c.now_ms-Date.now();end=c.end_ms||0;try{localStorage.setItem('kamp-c',JSON.stringify(c))}catch(e){}
 paint(c);build(c);ready();
 if(!kv(c)){document.documentElement.removeAttribute('data-kon');document.querySelectorAll('.kst,.kst2').forEach(function(s){s.remove()})}else document.documentElement.setAttribute('data-kon','1');
 document.querySelectorAll('.kst2').forEach(function(s){var x;try{x=sessionStorage.getItem('kst-x')}catch(e){}if(x===String(c.id)){s.remove();return}s.querySelectorAll('a').forEach(function(a){a.href=c.always?'/demo.html':'/fiyatlar.html'});var b=s.querySelector('button');if(b)b.onclick=function(){try{sessionStorage.setItem('kst-x',String(c.id))}catch(e){}s.remove()}});
 clearInterval(tm);tick();if(end)tm=setInterval(tick,1000)}).catch(function(){if(++tries<4)setTimeout(load,5000*tries);else ready()})}
function hh(){var u=document.getElementById('ust'),k=document.querySelector('.kh');if(u&&k)k.style.setProperty('--hh',u.getBoundingClientRect().height+'px')}hh();addEventListener('resize',hh);addEventListener('load',hh);if(window.ResizeObserver){var u0=document.getElementById('ust');if(u0)new ResizeObserver(hh).observe(u0)}if(document.fonts&&document.fonts.ready)document.fonts.ready.then(hh);
load();
document.addEventListener('visibilitychange',function(){if(!document.hidden&&end&&end-(Date.now()+off)<=0)load()});
})();
