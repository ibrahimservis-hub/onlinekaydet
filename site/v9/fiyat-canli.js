(function(){var cards=document.querySelectorAll('.pks .pk');if(!cards.length)return;
function f(n){n=Math.round(n*100)/100;return n.toLocaleString('tr-TR',{minimumFractionDigits:n%1?2:0,maximumFractionDigits:2})}
fetch('/api/public/satin-al/paketler',{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(d){
 var map={};d.paketler.forEach(function(p){map[p.name]=p});
 cards.forEach(function(c){var h=c.querySelector('h3'),p=h&&map[h.textContent.trim()];if(!p)return;
  var fy=c.querySelector('.fy'),yl=c.querySelector('.yil');
  if(fy){fy.querySelector('b').textContent=f(p.yillik.toplam);fy.querySelector('span').textContent='₺ / yıl · KDV dahil'}
  if(yl){yl.textContent='Aylık '+f(p.yillik.toplam/12)+' ₺\'ye denk gelir. '+(d.hediye&&d.hediye.sure==='yillik'?'Yıllık alımda +'+Math.round(d.hediye.gun/365)+' yıl hediye.':'2 yıllık alımda '+f(p.iki_yil.toplam)+' ₺'+(d.hediye?' ve +'+Math.round((d.hediye.gun||365)/365)+' yıl hediye.':'.'))}
  c.classList.add('canli')});
 document.documentElement.setAttribute('data-fiyat','1')}).catch(function(){
 cards.forEach(function(c){var fy=c.querySelector('.fy'),yl=c.querySelector('.yil');if(fy)fy.innerHTML='<b style="font-size:22px">Güncel fiyat</b><span>için paketlere bakın</span>';if(yl)yl.textContent='En az 1 yıllık paket, KDV dahil.'})})
})();
