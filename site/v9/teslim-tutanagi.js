/* Teslim tutanağı oluşturucu: veriler yalnız bu tarayıcıda tutulur. */
(function () {
  var F = document.getElementById('tt-form'), P = document.getElementById('tt-fis');
  if (!F || !P) return;
  var K = 'ok_tutanak_v1', logo = '';
  var B = document.createElement('div'); B.id = 'sf-baski'; document.body.appendChild(B);
  window.addEventListener('beforeprint', function () { B.innerHTML = P.innerHTML; });
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var bugun = function () { var d = new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
  var trTarih = function (v) { if (!v) return ''; var p = v.split('-'); return p.length === 3 ? p[2] + '.' + p[1] + '.' + p[0] : v; };
  function satir(d) {
    d = d || {}; var r = document.createElement('div'); r.className = 'sf-ps';
    r.innerHTML = '<input aria-label="Malzeme" placeholder="Malzeme / cihaz" data-k="ad"><input aria-label="Adet" inputmode="decimal" placeholder="Adet" data-k="adet"><input aria-label="Seri no veya açıklama" placeholder="Seri no / açıklama" data-k="ack"><button type="button" class="sf-sil" aria-label="Satırı sil">×</button>';
    ['ad', 'adet', 'ack'].forEach(function (k) { $('[data-k="' + k + '"]', r).value = d[k] || (k === 'adet' ? '1' : ''); });
    $('#tt-kalemler').appendChild(r);
  }
  function oku() {
    var o = {}; F.querySelectorAll('[name]').forEach(function (e) { o[e.name] = e.value; });
    o.k = [].map.call(document.querySelectorAll('#tt-kalemler .sf-ps'), function (r) { return { ad: $('[data-k=ad]', r).value, adet: $('[data-k=adet]', r).value, ack: $('[data-k=ack]', r).value }; });
    o.logo = logo; return o;
  }
  function yukle() {
    var o = null; try { o = JSON.parse(localStorage.getItem(K) || 'null'); } catch (e) {}
    if (o) { F.querySelectorAll('[name]').forEach(function (e) { if (o[e.name] != null) e.value = o[e.name]; }); logo = o.logo || ''; (o.k || []).forEach(satir); }
    if (!F.tarih.value) F.tarih.value = bugun(); if (!document.querySelector('#tt-kalemler .sf-ps')) satir();
  }
  function a(et, v, u) { return '<div class="fs-a' + (u ? ' u' : '') + '"><b>' + et + '</b><span>' + esc(v).replace(/\n/g, '<br>') + '</span></div>'; }
  function ciz() {
    var o = oku(); try { localStorage.setItem(K, JSON.stringify(o)); } catch (e) {}
    var rows = o.k.filter(function (x) { return x.ad; }).map(function (x, i) { return '<tr><td>' + (i + 1) + '</td><td>' + esc(x.ad) + '</td><td>' + esc(x.adet || 1) + '</td><td>' + esc(x.ack) + '</td></tr>'; }).join('');
    P.innerHTML = '<div class="fs-sayfa"><div class="fs-ust"><div class="fs-firma">' + (logo ? '<img src="' + logo + '" alt="">' : '') + '<div><strong>' + esc(o.firma || 'Firma adı') + '</strong><span>' + esc(o.firmaek).replace(/\n/g, '<br>') + '</span></div></div>' +
      '<div class="fs-no"><em>TESLİM TUTANAĞI</em><span>Tarih: ' + trTarih(o.tarih) + '</span><span>' + esc(o.yer) + '</span></div></div>' +
      '<div class="fs-bl"><h4>Taraflar</h4><div class="fs-g">' + a('Teslim eden', o.eden) + a('Teslim alan', o.alan) + a('Konu', o.konu, 1) + '</div></div>' +
      '<table class="fs-t"><thead><tr><th>#</th><th>Malzeme / cihaz</th><th>Adet</th><th>Seri no / açıklama</th></tr></thead><tbody>' + (rows || '<tr><td colspan="4" class="fs-yok">Kalem eklenmedi</td></tr>') + '</tbody></table>' +
      '<p class="fs-k">Yukarıda yazılı malzemeler eksiksiz ve çalışır durumda teslim edilmiş, teslim alınmıştır.' + (o.not ? '<br>' + esc(o.not).replace(/\n/g, '<br>') : '') + '</p>' +
      '<div class="fs-imza"><div>Teslim eden: ' + esc(o.eden) + '</div><div>Teslim alan: ' + esc(o.alan) + '</div></div></div>';
  }
  F.addEventListener('input', ciz); F.addEventListener('change', ciz);
  $('#tt-ekle').addEventListener('click', function () { satir(); ciz(); });
  $('#tt-kalemler').addEventListener('click', function (e) { if (e.target.classList.contains('sf-sil')) { e.target.parentNode.remove(); ciz(); } });
  $('#tt-logo').addEventListener('change', function () { var f = this.files && this.files[0]; if (!f) return; if (f.size > 600000) { alert('Logo 600 KB\'tan küçük olmalı.'); this.value = ''; return; } var r = new FileReader(); r.onload = function () { logo = r.result; ciz(); }; r.readAsDataURL(f); });
  $('#tt-yazdir').addEventListener('click', function () { ciz(); B.innerHTML = P.innerHTML; window.print(); });
  $('#tt-yeni').addEventListener('click', function () { ['eden', 'alan', 'konu', 'not'].forEach(function (n) { F[n].value = ''; }); $('#tt-kalemler').innerHTML = ''; satir(); F.tarih.value = bugun(); ciz(); });
  yukle(); ciz();
})();
