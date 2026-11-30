/* Tahsilat makbuzu oluşturucu: veriler yalnız bu tarayıcıda tutulur. */
(function () {
  var F = document.getElementById('tm-form'), P = document.getElementById('tm-fis');
  if (!F || !P) return;
  var K = 'ok_makbuz_v1', logo = '';
  var B = document.createElement('div'); B.id = 'sf-baski'; document.body.appendChild(B);
  window.addEventListener('beforeprint', function () { B.innerHTML = P.innerHTML; });
  var $ = function (s) { return document.querySelector(s); };
  var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var sayi = function (v) { var n = parseFloat(String(v || '').replace(/\./g, '').replace(',', '.')); return isFinite(n) ? n : 0; };
  var tl = function (n) { return n.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₺'; };
  var bugun = function () { var d = new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
  var trTarih = function (v) { if (!v) return ''; var p = v.split('-'); return p.length === 3 ? p[2] + '.' + p[1] + '.' + p[0] : v; };
  var no = function () { return 'TM-' + bugun().replace(/-/g, '') + '-' + Math.floor(100 + Math.random() * 900); };
  // Sayıyı Türkçe yazıya çevirir (0 - 999.999.999.999)
  var B1 = ['', 'bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz', 'dokuz'], O = ['', 'on', 'yirmi', 'otuz', 'kırk', 'elli', 'altmış', 'yetmiş', 'seksen', 'doksan'];
  function uc(n) { var y = Math.floor(n / 100), o = Math.floor(n % 100 / 10), b = n % 10; return [y ? (y > 1 ? B1[y] + ' ' : '') + 'yüz' : '', O[o], B1[b]].filter(Boolean).join(' '); }
  function yazi(n) {
    n = Math.floor(n); if (!n) return 'sıfır';
    var grp = ['', 'bin', 'milyon', 'milyar'], s = '', i = 0;
    while (n > 0 && i < 4) { var g = n % 1000; if (g) s = [i === 1 && g === 1 ? '' : uc(g), grp[i]].filter(Boolean).join(' ') + (s ? ' ' + s : ''); n = Math.floor(n / 1000); i++; }
    return s;
  }
  function yaziTL(t) { var tam = Math.floor(t + 1e-9), kr = Math.round((t - tam) * 100); return yazi(tam) + ' Türk lirası' + (kr ? ' ' + yazi(kr) + ' kuruş' : ''); }
  function oku() { var o = {}; F.querySelectorAll('[name]').forEach(function (e) { o[e.name] = e.value; }); o.logo = logo; return o; }
  function yukle() {
    var o = null; try { o = JSON.parse(localStorage.getItem(K) || 'null'); } catch (e) {}
    if (o) { F.querySelectorAll('[name]').forEach(function (e) { if (o[e.name] != null) e.value = o[e.name]; }); logo = o.logo || ''; }
    if (!F.makbuz.value) F.makbuz.value = no(); if (!F.tarih.value) F.tarih.value = bugun();
  }
  function a(et, v) { return '<div class="fs-a"><b>' + et + '</b><span>' + esc(v).replace(/\n/g, '<br>') + '</span></div>'; }
  function ciz() {
    var o = oku(); try { localStorage.setItem(K, JSON.stringify(o)); } catch (e) {}
    var t = sayi(o.tutar);
    var ust = '<div class="fs-ust"><div class="fs-firma">' + (logo ? '<img src="' + logo + '" alt="">' : '') + '<div><strong>' + esc(o.firma || 'Firma adı') + '</strong><span>' + esc(o.firmaek).replace(/\n/g, '<br>') + '</span></div></div>' +
      '<div class="fs-no"><em>TAHSİLAT MAKBUZU</em><span>No: ' + esc(o.makbuz) + '</span><span>Tarih: ' + trTarih(o.tarih) + '</span></div></div>';
    var g = '<div class="fs-bl"><h4>Ödeme</h4><div class="fs-g">' + a('Ödeyen', o.odeyen) + a('Ödeme şekli', o.sekil) + a('Tutar', t ? tl(t) : '') + a('Yazıyla', t ? yaziTL(t) : '') + '</div></div>' +
      '<div class="fs-bl"><h4>Açıklama</h4><p class="fs-k" style="margin:6px 0 0">' + esc(o.aciklama).replace(/\n/g, '<br>') + '&nbsp;</p></div>' +
      '<p class="fs-k">Yukarıda yazılı tutar ' + esc(o.odeyen || '……………') + ' tarafından ' + esc((o.sekil || '').toLocaleLowerCase('tr-TR')) + ' olarak tahsil edilmiştir.</p>' +
      '<div class="fs-imza"><div>Ödeyen</div><div>Tahsil eden (kaşe / imza)</div></div>';
    var nu = function (ad) { return '<div class="fs-sayfa">' + ust + g + '<div class="fs-nu">' + ad + '</div></div>'; };
    P.innerHTML = nu('Müşteri nüshası') + (o.nusha === '2' ? nu('Firma nüshası') : '');
  }
  F.addEventListener('input', ciz); F.addEventListener('change', ciz);
  $('#tm-logo').addEventListener('change', function () { var f = this.files && this.files[0]; if (!f) return; if (f.size > 600000) { alert('Logo 600 KB\'tan küçük olmalı.'); this.value = ''; return; } var r = new FileReader(); r.onload = function () { logo = r.result; ciz(); }; r.readAsDataURL(f); });
  $('#tm-logosil').addEventListener('click', function () { logo = ''; $('#tm-logo').value = ''; ciz(); });
  $('#tm-yazdir').addEventListener('click', function () { ciz(); B.innerHTML = P.innerHTML; window.print(); });
  $('#tm-yeni').addEventListener('click', function () { ['odeyen', 'tutar', 'aciklama'].forEach(function (n) { F[n].value = ''; }); F.makbuz.value = no(); F.tarih.value = bugun(); ciz(); });
  window.__yaziTL = yaziTL;
  yukle(); ciz();
})();
