/* Dil: Türkçe / İngilizce. İngilizce, Google Translate ile tarayıcıda otomatik çevrilir.
   Çeviri yalnızca kullanıcı İngilizce'yi seçince yüklenir; Türkçe ziyaretçiye üçüncü taraf betik gitmez. */
(function(){
 var TEL='tel:+905444444004';
 var host=location.hostname;
 function gt(){var m=document.cookie.match(/(?:^|;\s*)googtrans=([^;]+)/);return m?decodeURIComponent(m[1]):'';}
 var en=/\/en$/.test(gt());
 function setDil(to){
  var exp='expires=Thu, 01 Jan 1970 00:00:00 GMT';
  var paths=['/'];
  ['',';domain=.'+host,';domain='+host].forEach(function(d){
   if(to==='en'){document.cookie='googtrans=/tr/en;path=/'+d;}
   else{document.cookie='googtrans=;'+exp+';path=/'+d;}
  });
  location.reload();
 }
 function ekle(){
  var bar=document.querySelector('.ust .bar,.nxh .bar');if(!bar){var ar=document.querySelector('.uw-ann-r');if(ar){var lb=en?'Türkçe':'English',mk=function(c){var b=document.createElement('button');b.type='button';b.className=c;b.textContent=lb;b.setAttribute('lang',en?'tr':'en');b.addEventListener('click',function(){setDil(en?'tr':'en')});return b};var sp=document.createElement('span');sp.className='uw-sep';sp.setAttribute('aria-hidden','true');ar.insertBefore(sp,ar.firstChild);ar.insertBefore(mk('uw-ann-cb uw-dl'),ar.firstChild);var sb=document.querySelector('.uw-sh-bt');if(sb)sb.appendChild(mk('uw-b uw-b-ln uw-dl'))}return}
  var hm=bar.querySelector('.hm');
  var box=document.createElement('div');box.className='dl-box';
  box.innerHTML='<button class="dl-lg" type="button" aria-label="'+(en?'Türkçeye geç':'Switch to English')+'">'+(en?'Aa<em>EN</em>':'Aa<em>TR</em>')+'</button>'+
   '<a class="dl-ph" href="'+TEL+'" aria-label="Hemen arayın"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg></a>';
  var ref=hm;while(ref&&ref.parentNode!==bar)ref=ref.parentNode;
  if(ref)bar.insertBefore(box,ref);else bar.appendChild(box);
  box.querySelector('.dl-lg').addEventListener('click',function(){setDil(en?'tr':'en')});
  [].forEach.call(document.querySelectorAll('[data-dil]'),function(b){var on=(b.getAttribute('data-dil')==='en')===en;b.setAttribute('aria-pressed',on?'true':'false');b.addEventListener('click',function(){var t=b.getAttribute('data-dil');if((t==='en')!==en)setDil(t)})});
 }
 if(document.readyState!=='loading')ekle();else document.addEventListener('DOMContentLoaded',ekle);
 /* menü açık mı: html.mnu-open (logo küçülür, dil düğmesi gizlenir) */
 function menuIzle(){
  var mm=document.querySelector('.mm');if(!mm)return;
  var sync=function(){document.documentElement.classList.toggle('mnu-open',mm.classList.contains('ac'))};
  new MutationObserver(sync).observe(mm,{attributes:true,attributeFilter:['class']});sync();
 }
 if(document.readyState!=='loading')menuIzle();else document.addEventListener('DOMContentLoaded',menuIzle);
 if(en){
  var st=document.createElement('style');
  st.textContent='.goog-te-banner-frame,.skiptranslate iframe{display:none!important}body{top:0!important;position:static!important}#gt-el{display:none}';
  document.head.appendChild(st);
  window.googleTranslateElementInit=function(){
   new google.translate.TranslateElement({pageLanguage:'tr',includedLanguages:'en,tr',autoDisplay:false},'gt-el');
  };
  var d=document.createElement('div');d.id='gt-el';document.body.appendChild(d);
  var s=document.createElement('script');s.src='https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit';s.async=true;document.body.appendChild(s);
  document.documentElement.setAttribute('lang','en');
 }
})();
