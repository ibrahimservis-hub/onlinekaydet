/* Bismillahirrahmanirrahim. Temalar sayfası: arama, sektör filtresi, sıralama ve canlı önizleme penceresi */
(function(){
'use strict';
var veriEl=document.getElementById('tg-veri');if(!veriEl)return;
var V;try{V=JSON.parse(veriEl.textContent)}catch(e){return}
var T=V.temalar,SEK=V.sektor,AILE=V.aile,YENI=V.yeni,ADIM=24;
var IKON={goz:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>',
 yeni:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 4h6v6"/><path d="M20 4l-9 9"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>'};
var aileOf={};AILE.forEach(function(a){a[2].forEach(function(k){aileOf[k]=a[0]})});
function aileAd(id){for(var i=0;i<AILE.length;i++)if(AILE[i][0]===id)return AILE[i][1];return''}
function sade(s){return(s||'').toLocaleLowerCase('tr').replace(/[çğıöşüâîû]/g,function(c){return{'ç':'c','ğ':'g','ı':'i','ö':'o','ş':'s','ü':'u','â':'a','î':'i','û':'u'}[c]})}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function hazirla(){T.forEach(function(t,i){t.i=i;t.f=aileOf[t.k]||'diger';t.y=t.t>=YENI;t.ara=sade(t.a+' '+(SEK[t.k]||t.k)+' '+aileAd(t.f)+' '+t.s.replace(/-/g,' '))})}
hazirla();

var $=function(s,r){return(r||document).querySelector(s)};
var izg=$('#tg-izg'),q=$('#tg-q2'),sekSec=$('#tg-sektor'),sira=$('#tg-sira'),aileK=$('#tg-aile'),sonuc=$('#tg-sonuc'),daha=$('#tg-daha'),dahaB=$('#tg-daha button'),dahaY=$('#tg-daha span');
if(!izg)return;
var S={q:'',f:'',k:'',o:'yeni',n:ADIM};

function sayac(){
 var c={'':T.length,yeni:0};T.forEach(function(t){c[t.f]=(c[t.f]||0)+1;if(t.y)c.yeni++});return c}
function aileCiz(){
 var c=sayac(),h='<button type="button" data-f="" aria-pressed="'+(S.f===''?'true':'false')+'">Tümü <small>'+c['']+'</small></button>';
 if(c.yeni)h+='<button type="button" class="yn" data-f="yeni" aria-pressed="'+(S.f==='yeni'?'true':'false')+'">Yeni eklenenler <small>'+c.yeni+'</small></button>';
 AILE.forEach(function(a){if(c[a[0]])h+='<button type="button" data-f="'+a[0]+'" aria-pressed="'+(S.f===a[0]?'true':'false')+'">'+esc(a[1])+' <small>'+c[a[0]]+'</small></button>'});
 aileK.innerHTML=h}
function sekCiz(){
 var ks={};T.forEach(function(t){if(!S.f||S.f==='yeni'?(!S.f||t.y):t.f===S.f)ks[t.k]=(ks[t.k]||0)+1});
 var l=Object.keys(ks).sort(function(a,b){return(SEK[a]||a).localeCompare(SEK[b]||b,'tr')});
 if(S.k&&!ks[S.k])S.k='';
 var h='<option value="">Bütün sektörler</option>';l.forEach(function(k){h+='<option value="'+k+'"'+(S.k===k?' selected':'')+'>'+esc(SEK[k]||k)+' ('+ks[k]+')</option>'});
 sekSec.innerHTML=h}
function suz(){
 var w=sade(S.q).split(/\s+/).filter(Boolean);
 var r=T.filter(function(t){
  if(S.f==='yeni'){if(!t.y)return false}else if(S.f&&t.f!==S.f)return false;
  if(S.k&&t.k!==S.k)return false;
  for(var i=0;i<w.length;i++)if(t.ara.indexOf(w[i])<0)return false;return true});
 r.sort(S.o==='ad'?function(a,b){return a.a.localeCompare(b.a,'tr')}:S.o==='sektor'?function(a,b){return(SEK[a.k]||a.k).localeCompare(SEK[b.k]||b.k,'tr')||a.i-b.i}:function(a,b){return a.t<b.t?1:a.t>b.t?-1:a.i-b.i});
 return r}
function kart(t){
 var u='/tema-onizleme/'+t.s+'.html',sk=esc(SEK[t.k]||t.k),ad=esc(t.a);
 return '<article class="tg-k"><a class="on" href="'+u+'" target="_blank" rel="noopener" data-onizle="'+t.s+'" aria-label="'+ad+' temasını önizle">'+
  '<img src="'+(t.x?'/api/public/tema-thumb/'+t.s:'/v9/tt/'+t.s+'.webp')+'" width="520" height="325" alt="'+ad+' teması, '+sk+'" loading="lazy" decoding="async"'+(t.x?'':' onerror="this.onerror=null;this.src=\'/api/public/tema-thumb/'+t.s+'\'"')+'>'+
  (t.y?'<span class="tg-roz">Yeni</span>':'')+'<span class="ust">'+IKON.goz+'Önizle</span></a>'+
  '<div class="yz"><div><h3>'+ad+'</h3><p>'+sk+'</p></div><a href="'+u+'" target="_blank" rel="noopener" aria-label="'+ad+' temasını yeni sekmede aç" title="Yeni sekmede aç">'+IKON.yeni+'</a></div></article>'}
var son=[];
function ciz(sifirla){
 if(sifirla)S.n=ADIM;
 son=suz();
 var g=son.slice(0,S.n);
 izg.innerHTML=g.length?g.map(kart).join(''):'<div class="tg-bos"><b>Bu aramaya uyan tema yok.</b>Başka bir kelime deneyin ya da bütün temalara dönün.</div>';
 var filtre=S.q||S.f||S.k;
 sonuc.innerHTML='<span><b>'+son.length+'</b> tema'+(filtre?' bulundu':'')+'</span>'+(filtre?'<button type="button" data-temizle>Filtreleri temizle</button>':'');
 daha.hidden=son.length<=S.n;
 if(!daha.hidden)dahaY.textContent=Math.min(S.n,son.length)+' / '+son.length+' tema gösteriliyor';
 adres()}
function adres(){
 try{var p=new URLSearchParams();if(S.q)p.set('q',S.q);if(S.f)p.set('grup',S.f);if(S.k)p.set('sektor',S.k);if(S.o!=='yeni')p.set('sira',S.o);
 var s=p.toString();history.replaceState(null,'',location.pathname+(s?'?'+s:'')+location.hash)}catch(e){}}
function oku(){
 try{var p=new URLSearchParams(location.search);S.q=p.get('q')||'';S.f=p.get('grup')||'';S.k=p.get('sektor')||'';S.o=p.get('sira')||'yeni'}catch(e){}
 if(S.f&&S.f!=='yeni'&&!aileAd(S.f))S.f='';if(['yeni','ad','sektor'].indexOf(S.o)<0)S.o='yeni';
 q.value=S.q;sira.value=S.o;var h1=$('#tg-q');if(h1)h1.value=S.q}
function hepsi(){aileCiz();sekCiz();ciz(true)}
function git(){var el=$('#temalar');if(el)el.scrollIntoView({behavior:'smooth',block:'start'})}

var zam;q.addEventListener('input',function(){clearTimeout(zam);zam=setTimeout(function(){S.q=q.value.trim();ciz(true)},160)});
$('#tg-ara2').addEventListener('submit',function(e){e.preventDefault();S.q=q.value.trim();ciz(true)});
var hf=$('#tg-ara1');if(hf)hf.addEventListener('submit',function(e){e.preventDefault();S.q=$('#tg-q').value.trim();q.value=S.q;S.f='';S.k='';hepsi();git()});
document.querySelectorAll('[data-q]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();S.q=a.getAttribute('data-q');q.value=S.q;var h1=$('#tg-q');if(h1)h1.value=S.q;S.f='';S.k='';hepsi();git()})});
document.querySelectorAll('[data-tg-yeni]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();S.f='yeni';S.k='';S.q='';q.value='';S.o='yeni';sira.value='yeni';hepsi();git()})});
aileK.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;S.f=b.getAttribute('data-f');S.k='';aileCiz();sekCiz();ciz(true)});
sekSec.addEventListener('change',function(){S.k=sekSec.value;ciz(true)});
sira.addEventListener('change',function(){S.o=sira.value;ciz(true)});
sonuc.addEventListener('click',function(e){if(e.target.closest('[data-temizle]')){S.q='';S.f='';S.k='';q.value='';hepsi()}});
dahaB.addEventListener('click',function(){var eski=S.n;S.n+=ADIM;var g=son.slice(eski,S.n);izg.insertAdjacentHTML('beforeend',g.map(kart).join(''));daha.hidden=son.length<=S.n;dahaY.textContent=Math.min(S.n,son.length)+' / '+son.length+' tema gösteriliyor'});

/* Yeni temalar: panelde eklenen ama bu sayfa üretildiğinde olmayan temalar kendiliğinden listeye girer */
function canliKatalog(){
 if(!window.fetch)return;
 fetch('/api/public/tema-katalog',{credentials:'omit'}).then(function(r){return r.ok?r.json():null}).then(function(d){
  if(!d||!d.temalar)return;var var_={};T.forEach(function(t){var_[t.s]=1});
  var bugun=new Date().toISOString().slice(0,10),ek=0;
  d.temalar.forEach(function(x){if(!x||!x.s||var_[x.s]||!/^[a-z0-9-]{3,60}$/.test(x.s))return;if(x.k&&!SEK[x.k]&&x.ka)SEK[x.k]=x.ka;T.push({s:x.s,a:String(x.a||x.s),k:x.k||'',t:x.t||bugun,x:1});ek++});
  if(ek){hazirla();hepsi()}
 }).catch(function(){})}

/* Önizleme penceresi */
var pen=$('#tg-pen'),pg=$('#tg-pg'),fr=null,mod='mas',akt=null,yuk=$('#tg-yuk');
function olcek(){if(!fr||mod!=='mas')return;var w=pg.clientWidth,h=pg.clientHeight,s=Math.min(1,w/1280);fr.style.transform='scale('+s+')';fr.style.height=Math.ceil(h/s)+'px';fr.style.left=Math.max(0,(w-1280*s)/2)+'px'}
function kur(){
 if(!akt)return;yuk.hidden=false;
 pg.className='tg-pg '+mod;pg.querySelectorAll('iframe,.cer').forEach(function(n){n.remove()});
 fr=document.createElement('iframe');fr.title=akt.a+' teması canlı önizleme';fr.loading='eager';fr.referrerPolicy='strict-origin-when-cross-origin';
 fr.addEventListener('load',function(){yuk.hidden=true});
 fr.src='/tema-onizleme/'+akt.s+'.html';
 if(mod==='tel'){var c=document.createElement('div');c.className='cer';c.appendChild(fr);pg.appendChild(c)}else{pg.appendChild(fr);olcek()}
 pen.querySelectorAll('.tg-cih button').forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-m')===mod?'true':'false')})}
function ac(slug,ad,sk){
 var t=null;for(var i=0;i<T.length;i++)if(T[i].s===slug){t=T[i];break}
 akt=t||{s:slug,a:ad||slug,k:''};
 $('#tg-pad').textContent=akt.a;$('#tg-psk').textContent=sk||SEK[akt.k]||'';
 $('#tg-pyeni').href='/tema-onizleme/'+akt.s+'.html';
 mod=window.innerWidth<700?'tel':'mas';
 if(pen.showModal){pen.showModal();document.documentElement.classList.add('tg-acik');kur()}else{window.open('/tema-onizleme/'+akt.s+'.html','_blank','noopener')}}
function kapat(){if(pen.open)pen.close()}
if(pen){
 pen.addEventListener('close',function(){document.documentElement.classList.remove('tg-acik');pg.querySelectorAll('iframe,.cer').forEach(function(n){n.remove()});fr=null;akt=null});
 pen.addEventListener('click',function(e){if(e.target===pen)kapat()});
 $('#tg-pkap').addEventListener('click',kapat);
 pen.querySelectorAll('.tg-cih button').forEach(function(b){b.addEventListener('click',function(){mod=b.getAttribute('data-m');kur()})});
 window.addEventListener('resize',olcek);
 document.addEventListener('click',function(e){
  var a=e.target.closest('[data-onizle]');if(!a||e.ctrlKey||e.metaKey||e.shiftKey||e.button)return;
  e.preventDefault();ac(a.getAttribute('data-onizle'),a.getAttribute('data-ad'),a.getAttribute('data-sk'))});
}
oku();hepsi();canliKatalog();
})();
