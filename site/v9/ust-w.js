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
  var gzm=f.closest('.uw-md.gz'),p={name:ad,phone:tel,form:gzm?'gezinti':'sizi-arayalim',website:f.website.value,extra:{konu:f.konu&&!gzm?f.konu.value:''}};if(gzm&&f.mesaj&&f.mesaj.value.trim())p.extra.mesaj=f.mesaj.value.trim();
  go.disabled=true;go.textContent='Gönderiliyor…';
  var gonder=window.OKLead?window.OKLead.send(p):fetch((window.OK_API||'')+'/api/public/lead',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.assign(p,{src:{page:location.pathname}}))}).then(function(x){return x.json().then(function(j){if(!x.ok)throw new Error(j.detail||'Gönderilemedi');return j})});
  gonder.then(function(){try{localStorage.setItem('ok_lead',Date.now())}catch(_){}bitti&&bitti();f.classList.add('bitti');r.className='uw-md-r ok';r.textContent='Teşekkürler '+ad.split(' ')[0]+', talebinizi aldık. Mesai saatlerinde sizi arayacağız.';try{(window.dataLayer=window.dataLayer||[]).push({event:'sizi_arayalim'})}catch(_){}})
   .catch(function(x){r.className='uw-md-r er';r.textContent=(x&&x.message)||'Gönderilemedi, lütfen tekrar deneyin.'})
   .then(function(){go.disabled=false;go.textContent=f.closest('.uw-md.gz')?'Gönder':'Beni arayın'});
 });
}
d.querySelectorAll('form[data-uw-lead]').forEach(function(f){baglaForm(f)});

// sizi arayalım
var md=d.getElementById('arayalim');
function mdAc(gz){if(!md)return;gzMod(gz===true);try{localStorage.setItem('ok_gz',Date.now())}catch(_){}shKapa();kapatHepsi();md.classList.remove('bitti');var r=md.querySelector('.uw-md-r');r.textContent='';r.className='uw-md-r';
 if(md.showModal){md.showModal()}else{md.setAttribute('open','')}
 var n=md.querySelector('[name=name]');if(gz===true&&matchMedia('(pointer:coarse)').matches)return;setTimeout(function(){n.focus()},30)}
function mdKapa(){if(!md)return;md.close?md.close():md.removeAttribute('open')}
d.addEventListener('click',function(e){var t=e.target.closest('[data-uw-ara],a[href="#arayalim"],a[href$="/#arayalim"]');if(t&&md){e.preventDefault();mdAc()}});
if(md){
 md.addEventListener('click',function(e){if(e.target===md||e.target.closest('[data-uw-mx]'))mdKapa()});
 var mf=md.querySelector('form');mf&&baglaForm(mf,function(){md.classList.add('bitti')});
 if(location.hash==='#arayalim')setTimeout(mdAc,300);
}

// gezinti: birkaç sayfa gezen ziyaretçiye bir kez, sakin bir soru penceresi
function gzMod(on){if(!md)return;var f=md.querySelector('form');
 if(!md._gz){var k=md.querySelector('.uw-md-k'),kt=null;if(k)for(var i=0;i<k.childNodes.length;i++)if(k.childNodes[i].nodeType===3&&k.childNodes[i].nodeValue.trim())kt=k.childNodes[i];
  var sel=f.querySelector('select[name=konu]');sel&&sel.closest('label').classList.add('uw-konu');
  var lb=d.createElement('label');lb.className='uw-fl uw-gz';lb.innerHTML='<span>Sorunuz <em class="uw-gz-o">(isteğe bağlı)</em></span><textarea name="mesaj" rows="2" maxlength="600" placeholder="Örn. Kendi alan adımla açabilir miyim?"></textarea>';
  var ref=f.querySelector('.uw-konu')||f.querySelector('.uw-ok');ref.parentNode.insertBefore(lb,ref);
  var hy=d.createElement('button');hy.type='button';hy.className='uw-gz uw-gz-hayir';hy.setAttribute('data-uw-mx','');hy.textContent='Şimdi değil, gezinmeye devam edeyim';
  var go=f.querySelector('.uw-md-go');go.parentNode.insertBefore(hy,go.nextSibling);
  var hh=md.querySelector('h2'),ss=md.querySelector('.uw-md-s');
  md._gz={kt:kt,h:hh,s:ss,go:go,o:[kt&&kt.nodeValue,hh.textContent,ss.textContent,go.textContent],y:[' Sorunuz mu var?','Sitede gezinirken aklınıza takılan oldu mu?','Adınızı ve numaranızı bırakın, sorunuzu mesai saatlerinde kısaca arayıp yanıtlayalım. İstemezseniz kapatın, bu pencere bir daha çıkmaz.','Gönder']}}
 var g=md._gz,t=on?g.y:g.o;md.classList.toggle('gz',on);if(g.kt)g.kt.nodeValue=t[0];g.h.textContent=t[1];g.s.textContent=t[2];g.go.textContent=t[3]}
(function(){
 if(!md||!md.showModal)return;
 var yol=location.pathname.replace(/\/+$/,'').split('/').pop().replace(/\.html$/,'');
 if(/^(demo|iletisim|salon|uye-girisi|kayit|odeme|kvkk|gizlilik|cerez-politikasi|kullanim-kosullari|mesafeli-satis-iade|sikayet-ve-oneri|bayilik|destek|404)$/.test(yol))return;
 var n;
 try{if(localStorage.getItem('ok_lead'))return;if(Date.now()-(+localStorage.getItem('ok_gz')||0)<14*864e5)return;
  n=(+sessionStorage.getItem('ok_gz_n')||0)+1;sessionStorage.setItem('ok_gz_n',n)}catch(e){return}
 var t0=Date.now(),derin=0,gorunur=0,son=Date.now();
 addEventListener('scroll',function(){var hh=d.documentElement.scrollHeight-innerHeight;if(hh>0)derin=Math.max(derin,scrollY/hh)},{passive:true});
 var zm=setInterval(function(){
  var simdi=Date.now();if(!d.hidden)gorunur+=simdi-son;son=simdi;var sn=gorunur/1000;
  if(!((n>=3&&sn>=12)||(n>=2&&sn>=40&&derin>=.4)||(sn>=75&&derin>=.5)))return;
  if(d.hidden||d.querySelector('dialog[open]')||(sh&&!sh.hidden)||d.querySelector('.uw-dd.op'))return;
  var ae=d.activeElement;if(ae&&/^(INPUT|TEXTAREA|SELECT)$/.test(ae.tagName))return;
  var cz=d.querySelector('.ckb,.cz,#cerez,[data-cerez]');if(cz&&cz.offsetParent!==null&&getComputedStyle(cz).position==='fixed')return;
  clearInterval(zm);mdAc(true);try{(window.dataLayer=window.dataLayer||[]).push({event:'gezinti_formu'})}catch(_){}
 },3000);
})();

// yüzen çağrı: alt çubuk ya da çerez bildirimi açıkken gizlen, en altta gizlen
var fab=d.getElementById('uwfab');
if(fab){var fk=function(){var dip=innerHeight+scrollY>d.documentElement.scrollHeight-120;var cz=d.querySelector('.ckb,.cz,#cerez,[data-cerez]');var czv=cz&&cz.offsetParent!==null&&getComputedStyle(cz).position==='fixed';fab.classList.toggle('gizli',dip||!!czv)};
 addEventListener('scroll',fk,{passive:true});setTimeout(fk,600);setInterval(fk,2500)}
})();
