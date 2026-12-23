/* Canlı demo formu: sektör seç, (SMS açıksa) telefon kodunu doğrula, örnek verili demo hesabını aç. */
(function(){
var box=document.querySelector('.dform .frm');if(!box)return;
var btn0=box.querySelector('a.bt'),btn=btn0.cloneNode(true);btn0.parentNode.replaceChild(btn,btn0);var $=function(i){return document.getElementById(i)};
var msg=document.createElement('div');msg.setAttribute('role','status');msg.style.cssText='grid-column:1/-1;font-weight:600;font-size:14px;margin-top:8px';box.appendChild(msg);
var hp=document.createElement('input');hp.name='website';hp.tabIndex=-1;hp.autocomplete='off';hp.setAttribute('aria-hidden','true');hp.style.cssText='position:absolute;left:-9999px;width:1px;height:1px;opacity:0';box.appendChild(hp);
var sel=document.createElement('div');sel.innerHTML='<label for="d4">Sektör</label><select id="d4"><option value="">Seçiniz</option></select>';box.insertBefore(sel,btn);
var kod=document.createElement('div');kod.hidden=true;kod.innerHTML='<label for="d5">SMS doğrulama kodu</label><input id="d5" inputmode="numeric" autocomplete="one-time-code" maxlength="6" placeholder="6 haneli kod">';box.insertBefore(kod,btn);
var need=false,sent=false;
function api(path,opt){return fetch('/api/public/'+path,opt).then(function(r){return r.json().catch(function(){return {}}).then(function(j){if(!r.ok){var er=new Error(typeof j.detail==='string'?j.detail:'İşlem yapılamadı, lütfen tekrar deneyin.');er.var=!!j.var;er.neden=j.neden||"";throw er}return j})})}
function post(path,b){b.website=hp.value;return api(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})}
api('demo/ayar').then(function(a){need=!!a.kod;var s=$('d4');(a.sektorler||[]).forEach(function(x){var o=document.createElement('option');o.value=x.k;o.textContent=x.ad;s.appendChild(o)})}).catch(function(){});
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function hatirla(p,neden){
 var f=document.querySelector('.dform');
 if(!need){ /* SMS kapalı: kod gönderilemez, müşteri çıkışı olmayan ekranda kalmasın */
  var wa=document.querySelector('a[href*="wa.me"],a[href*="whatsapp.com"]');
  f.innerHTML='<h2>'+(neden==='ip'?'Bugünlük sınıra ulaşıldı':'Zaten bir hesabınız var')+'</h2><p>'+(neden==='ip'?'Bu internet bağlantısından bugün çok sayıda hesap açıldı. Yarın yeniden deneyin ya da bize yazın, hesabınızı biz açalım.':'Bu telefon numarasıyla daha önce hesap açılmış. Size verilen kullanıcı adı ve şifreyle giriş yapın. Hatırlamıyorsanız bize yazın, bilgilerinizi yenileyelim.')+'</p><div class="frm"><a class="bt" href="/uye-girisi">Giriş yap</a>'+(wa?'<p style="margin-top:12px"><a href="'+esc(wa.href)+'" target="_blank" rel="noopener">WhatsApp’tan yazın</a></p>':'')+'</div>';
  return}
 f.innerHTML='<h2>Daha önce örnek açtınız</h2><p>Bu bağlantıdan zaten bir örnek hesabı açılmış. Kullanıcı adınızı ve şifrenizi telefonunuza gelen kodla hatırlayabilirsiniz.</p><div class="frm"><div><label for="r1">Telefon</label><input id="r1" type="tel" inputmode="tel" autocomplete="tel" value="'+esc(p||'')+'"></div><div id="r2w" hidden><label for="r2">SMS kodu</label><input id="r2" inputmode="numeric" autocomplete="one-time-code" maxlength="6" placeholder="6 haneli kod"></div><div id="r3w" hidden><label for="r3">Yeni şifre (en az 8 karakter)</label><input id="r3" type="password" autocomplete="new-password" minlength="8"></div><a class="bt" id="rbt" href="#">Kod gönder</a><div id="rms" role="status" style="font-weight:600;font-size:14px;margin-top:8px"></div></div>';
 var b=$('rbt'),m=$('rms'),gonder=false;
 function hata(x){m.style.color='#b42318';m.textContent=x}
 b.addEventListener('click',function(e){e.preventDefault();if(b.dataset.busy)return;var ph=$('r1').value.trim();if(ph.replace(/\D/g,'').length<10){hata('Telefon numarasını 05xx xxx xx xx biçiminde yazın.');return}
  b.dataset.busy=1;
  if(!gonder){post('demo/kod',{phone:ph}).then(function(){gonder=true;$('r2w').hidden=false;$('r3w').hidden=false;$('r2').focus();m.style.color='#0f9d58';m.textContent='Telefonunuza 6 haneli kod gönderdik. Kodu ve yeni şifrenizi yazın.';b.textContent='Bilgilerimi göster';delete b.dataset.busy}).catch(function(x){hata(x.message);delete b.dataset.busy});return}
  post('hesap/kurtar',{phone:ph,code:$('r2').value.trim(),password:$('r3').value}).then(function(r){
   f.innerHTML='<h2>Bilgileriniz</h2><p>Şifreniz güncellendi. Kullanıcı adınız aşağıda.</p><div class="dcred"><div class="dsat"><b>Panel adresi</b><div class="dsv"><code>'+esc(location.origin+(r.panel||'/salon'))+'</code></div></div><div class="dsat"><b>Kullanıcı adı</b><div class="dsv"><code>'+esc(r.email)+'</code></div></div></div><a class="bt" href="'+esc(r.panel||'/salon')+'">Panele gir</a>'
  }).catch(function(x){hata(x.message);delete b.dataset.busy})})
}
function done(d){
 fetch('/api/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:d.email,password:d.password})}).then(function(r){return r.json()}).catch(function(){return {}}).then(function(l){
  var tok=l&&l.token,pn=d.panel||'/salon',f=document.querySelector('.dform'),fam=d.family||'servis',usta=fam==='servis',ornek=fam==='siparis'?'Örnek ürün, müşteri ve siparişler yüklendi.':fam==='randevu'?'Örnek müşteri, personel ve randevular yüklendi.':fam==='servis'?'Örnek müşteri, usta ve kayıtlar yüklendi.':'Örnek müşteri ve kayıtlar yüklendi.';
  var url=location.origin+pn;
  function row(t,v){return '<div class="dsat"><b>'+t+'</b><div class="dsv"><code>'+esc(v)+'</code><button type="button" class="dkop" data-v="'+esc(v)+'">Kopyala</button></div></div>'}
  f.innerHTML='<h2>Hesabınız hazır</h2><p>'+(d.ucretsiz_ay>0?'İlk '+d.ucretsiz_ay+' ay ücretsiz ('+d.days+' gün), kurulum ücreti yok. ':d.days+' gün boyunca açık. ')+ornek+'</p><div class="dcred">'+row('Panel adresi',url)+row('Kullanıcı adı',d.email)+row('Şifre',d.password)+(usta?row('Usta uygulaması kullanıcı adı (aynı şifre)',d.tech_email):'')+'</div><button type="button" class="dkop dhep" data-v="Panel: '+esc(url)+'\nKullanıcı adı: '+esc(d.email)+'\nŞifre: '+esc(d.password)+(usta?'\nUsta kullanıcı adı: '+esc(d.tech_email):'')+'">Tüm bilgileri kopyala</button><p style="margin:12px 0 0;font-size:13px">Örnekte tüm özellikler açıktır. Örnek verilerinizi isterseniz koruyabilirsiniz.</p><a class="bt" id="dgopanel" href="'+pn+'">Panele gir</a>';
  f.addEventListener('click',function(ev){var k=ev.target.closest&&ev.target.closest('.dkop');if(!k)return;var v=k.getAttribute('data-v'),old=k.textContent;
   function ok(){k.textContent='Kopyalandı';k.classList.add('ok');setTimeout(function(){k.textContent=old;k.classList.remove('ok')},1600)}
   function fb(){var t=document.createElement('textarea');t.value=v;t.style.cssText='position:fixed;left:-9999px';document.body.appendChild(t);t.select();try{document.execCommand('copy');ok()}catch(e){}document.body.removeChild(t)}
   if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(v).then(ok,fb);else fb()});
  try{localStorage.setItem('ok-demo',JSON.stringify({b:Date.now()+(d.days||7)*864e5}));localStorage.removeItem('ok-demo-ilk');localStorage.removeItem('ok-demo-g')}catch(e){}
  try{window.OKTrack&&OKTrack.event('form_submit')}catch(e){}
  if(tok)$('dgopanel').addEventListener('click',function(ev){ev.preventDefault();try{localStorage.setItem('token',tok);localStorage.removeItem('spx_firm');if(pn==='/salon')localStorage.setItem('ypt',tok)}catch(x){}location.href=pn+(pn==='/salon'?'#bugun':'')})
 })}
btn.removeAttribute('href');btn.style.cursor='pointer';
btn.addEventListener('click',function(e){e.preventDefault();if(btn.dataset.busy)return;
 var n=$('d1').value.trim(),p=$('d2').value.trim(),s=$('d4').value;
 msg.style.color='#b42318';
 if(n.length<2){msg.textContent='Lütfen adınızı yazın.';return}
 if(p.replace(/\D/g,'').length<10){msg.textContent='Telefon numarasını 05xx xxx xx xx biçiminde yazın.';return}
 if(!s){msg.textContent='Lütfen sektörünüzü seçin.';return}
 var old=btn.textContent;btn.dataset.busy=1;msg.textContent='';
 function fin(){delete btn.dataset.busy}
 if(need&&!sent){btn.textContent='Kod gönderiliyor…';
  post('demo/kod',{phone:p,yeni:1}).then(function(){sent=true;kod.hidden=false;$('d5').focus();msg.style.color='#0f9d58';msg.textContent='Telefonunuza 6 haneli kod gönderdik. Kodu girip örneği açın.';btn.textContent='Kodu doğrula ve örneği aç';fin()}).catch(function(x){if(x.var){hatirla(p,x.neden);return}msg.textContent=x.message;btn.textContent=old;fin()});return}
 btn.textContent='Hesabınız açılıyor…';msg.style.color='#1a4fb8';msg.textContent='Lütfen bekleyin, örnek hesabınız açılıyor. Bu işlem birkaç saniye sürer, sayfayı kapatmayın.';
 post('demo',{name:n,phone:p,sector:s,firm:$('d3').value.trim(),code:need?$('d5').value.trim():''}).then(done).catch(function(x){if(x.var){hatirla(p,x.neden);return}msg.textContent=x.message;btn.textContent=need?'Kodu doğrula ve örneği aç':old;fin()})
})})();
