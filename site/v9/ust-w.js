/* Ana site üst alanı: açılır menüler, sekmeler, mobil çekmece, sizi arayalım formu, yüzen çağrı. */
(function(){
var d=document,h=d.getElementById('uw');if(!h)return;
var masa=matchMedia('(min-width:1101px) and (hover:hover)');
// kaydırınca gölge
var kc=function(){h.classList.toggle('kc',scrollY>4)};addEventListener('scroll',kc,{passive:true});kc();
// bulunduğumuz sayfa
var yol=location.pathname.replace(/\/$/,'/index.html');
h.querySelectorAll('.uw-l').forEach(function(a){if(a.getAttribute('href')===yol)a.setAttribute('aria-current','page')});

// açılır menüler
var dds=[].slice.call(h.querySelectorAll('.uw-dd')),zam=null;
function kapatHepsi(hari){dds.forEach(function(x){if(x!==hari){x.classList.remove('op');x.querySelector('.uw-top').setAttribute('aria-expanded','false')}})}
function ac(x){kapatHepsi(x);x.classList.add('op');x.querySelector('.uw-top').setAttribute('aria-expanded','true')}
function kapa(x){x.classList.remove('op');x.querySelector('.uw-top').setAttribute('aria-expanded','false')}
dds.forEach(function(x){
 var b=x.querySelector('.uw-top');
 b.addEventListener('click',function(){x.classList.contains('op')?kapa(x):ac(x)});
 x.addEventListener('mouseenter',function(){if(!masa.matches)return;clearTimeout(zam);zam=setTimeout(function(){ac(x)},70)});
 x.addEventListener('mouseleave',function(){if(!masa.matches)return;clearTimeout(zam);zam=setTimeout(function(){kapa(x)},160)});
 x.addEventListener('focusout',function(e){if(!x.contains(e.relatedTarget))kapa(x)});
});
d.addEventListener('click',function(e){if(!h.contains(e.target))kapatHepsi()});

// sekmeler (üzerine gelince ya da tıklayınca)
h.querySelectorAll('.uw-side').forEach(function(sd){
 var tabs=[].slice.call(sd.querySelectorAll('.uw-tab'));
 function sec(t,odak){tabs.forEach(function(x){var s=x===t;x.setAttribute('aria-selected',s);x.tabIndex=s?0:-1;var p=d.getElementById(x.getAttribute('aria-controls'));if(p)p.hidden=!s});if(odak)t.focus()}
 tabs.forEach(function(t,k){
  t.addEventListener('click',function(){sec(t)});
  t.addEventListener('mouseenter',function(){if(masa.matches)sec(t)});
  t.addEventListener('keydown',function(e){var n=e.key==='ArrowDown'?1:e.key==='ArrowUp'?-1:0;if(n){e.preventDefault();sec(tabs[(k+n+tabs.length)%tabs.length],1)}});
 });
});

// mobil çekmece
var sh=d.getElementById('uwsh'),bur=h.querySelector('.uw-bur'),son=null;
function shAc(){if(!sh)return;son=d.activeElement;sh.hidden=false;d.documentElement.style.overflow='hidden';bur.setAttribute('aria-expanded','true');var k=sh.querySelector('[data-uw-kapat].uw-sq');k&&k.focus()}
function shKapa(){if(!sh||sh.hidden)return;sh.hidden=true;d.documentElement.style.overflow='';bur.setAttribute('aria-expanded','false');son&&son.focus&&son.focus()}
bur&&bur.addEventListener('click',shAc);
sh&&sh.addEventListener('click',function(e){if(e.target.closest('[data-uw-kapat]')||e.target.closest('a'))shKapa()});
addEventListener('resize',function(){if(innerWidth>1100)shKapa()});
d.addEventListener('keydown',function(e){if(e.key==='Escape'){kapatHepsi();shKapa()}});

// talep formu (pencere ve sayfa içi)
function baglaForm(f,bitti){
 var r=f.querySelector('.uw-md-r'),go=f.querySelector('.uw-md-go');
 f.addEventListener('submit',function(e){
  e.preventDefault();r.className='uw-md-r';
  var ad=f.name.value.trim(),tel=f.phone.value.replace(/\D/g,'');
  if(tel.length===12&&tel.indexOf('90')===0)tel=tel.slice(2);
  if(tel.length===10&&tel[0]==='5')tel='0'+tel;
  if(ad.length<2){r.className='uw-md-r er';r.textContent='Lütfen adınızı yazın.';f.name.focus();return}
  if(!/^05\d{9}$/.test(tel)){r.className='uw-md-r er';r.textContent='Telefon numarası 5xx xxx xx xx biçiminde olmalı.';f.phone.focus();return}
  if(!f.kvkk.checked){r.className='uw-md-r er';r.textContent='Aranmak için aydınlatma metnini onaylayın.';f.kvkk.focus();return}
  var p={name:ad,phone:tel,form:'sizi-arayalim',website:f.website.value,extra:{konu:f.konu?f.konu.value:''}};
  go.disabled=true;go.textContent='Gönderiliyor…';
  var gonder=window.OKLead?window.OKLead.send(p):fetch((window.OK_API||'')+'/api/public/lead',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.assign(p,{src:{page:location.pathname}}))}).then(function(x){return x.json().then(function(j){if(!x.ok)throw new Error(j.detail||'Gönderilemedi');return j})});
  gonder.then(function(){bitti&&bitti();f.classList.add('bitti');r.className='uw-md-r ok';r.textContent='Teşekkürler '+ad.split(' ')[0]+', talebinizi aldık. Mesai saatlerinde sizi arayacağız.';try{(window.dataLayer=window.dataLayer||[]).push({event:'sizi_arayalim'})}catch(_){}})
   .catch(function(x){r.className='uw-md-r er';r.textContent=(x&&x.message)||'Gönderilemedi, lütfen tekrar deneyin.'})
   .then(function(){go.disabled=false;go.textContent='Beni arayın'});
 });
}
d.querySelectorAll('form[data-uw-lead]').forEach(function(f){baglaForm(f)});

// sizi arayalım
var md=d.getElementById('arayalim');
function mdAc(){if(!md)return;shKapa();kapatHepsi();md.classList.remove('bitti');var r=md.querySelector('.uw-md-r');r.textContent='';r.className='uw-md-r';
 if(md.showModal){md.showModal()}else{md.setAttribute('open','')}
 var n=md.querySelector('[name=name]');setTimeout(function(){n.focus()},30)}
function mdKapa(){if(!md)return;md.close?md.close():md.removeAttribute('open')}
d.addEventListener('click',function(e){var t=e.target.closest('[data-uw-ara],a[href="#arayalim"],a[href$="/#arayalim"]');if(t&&md){e.preventDefault();mdAc()}});
if(md){
 md.addEventListener('click',function(e){if(e.target===md||e.target.closest('[data-uw-mx]'))mdKapa()});
 var mf=md.querySelector('form');mf&&baglaForm(mf,function(){md.classList.add('bitti')});
 if(location.hash==='#arayalim')setTimeout(mdAc,300);
}

// yüzen çağrı: alt çubuk ya da çerez bildirimi açıkken gizlen, en altta gizlen
var fab=d.getElementById('uwfab');
if(fab){var fk=function(){var dip=innerHeight+scrollY>d.documentElement.scrollHeight-120;var cz=d.querySelector('.ckb,.cz,#cerez,[data-cerez]');var czv=cz&&cz.offsetParent!==null&&getComputedStyle(cz).position==='fixed';fab.classList.toggle('gizli',dip||!!czv)};
 addEventListener('scroll',fk,{passive:true});setTimeout(fk,600);setInterval(fk,2500)}
})();
