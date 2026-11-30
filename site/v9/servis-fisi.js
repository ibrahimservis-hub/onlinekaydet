/* Servis fişi oluşturucu: veriler yalnız bu tarayıcıda (localStorage) tutulur, sunucuya gönderilmez. */
(function () {
  var F = document.getElementById('sf-form'), P = document.getElementById('sf-fis');
  if (!F || !P) return;
  var K = 'ok_servis_fisi_v1', logo = '', bos = false;
  var B = document.createElement('div'); B.id = 'sf-baski'; document.body.appendChild(B);
  var bas = function () { B.innerHTML = P.innerHTML; window.print(); };
  window.addEventListener('beforeprint', function () { B.innerHTML = P.innerHTML; });
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var sayi = function (v) { var n = parseFloat(String(v || '').replace(/\./g, '').replace(',', '.')); return isFinite(n) ? n : 0; };
  var tl = function (n) { return n.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₺'; };
  var bugun = function () { var d = new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
  var trTarih = function (v) { if (!v) return ''; var p = v.split('-'); return p.length === 3 ? p[2] + '.' + p[1] + '.' + p[0] : v; };
  var takipNo = function () { return 'SF-' + bugun().replace(/-/g, '') + '-' + Math.floor(100 + Math.random() * 900); };

  function satirEkle(d) {
    d = d || {};
    var tr = document.createElement('div'); tr.className = 'sf-ps';
    tr.innerHTML = '<input aria-label="Parça veya hizmet" placeholder="Parça veya hizmet" data-k="ad">' +
      '<input aria-label="Adet" inputmode="decimal" placeholder="Adet" data-k="adet">' +
      '<input aria-label="Birim fiyat" inputmode="decimal" placeholder="Birim fiyat" data-k="fiyat">' +
      '<button type="button" class="sf-sil" aria-label="Satırı sil">×</button>';
    ['ad', 'adet', 'fiyat'].forEach(function (k) { $('[data-k="' + k + '"]', tr).value = d[k] || (k === 'adet' ? '1' : ''); });
    $('#sf-parcalar').appendChild(tr);
  }
  function oku() {
    var o = {};
    F.querySelectorAll('[name]').forEach(function (e) { o[e.name] = e.value; });
    o.parcalar = [].map.call(document.querySelectorAll('#sf-parcalar .sf-ps'), function (r) {
      return { ad: $('[data-k=ad]', r).value, adet: $('[data-k=adet]', r).value, fiyat: $('[data-k=fiyat]', r).value };
    });
    o.logo = logo; return o;
  }
  function kaydet(o) { try { localStorage.setItem(K, JSON.stringify(o)); } catch (e) {} }
  function yukle() {
    var o = null; try { o = JSON.parse(localStorage.getItem(K) || 'null'); } catch (e) {}
    if (o) {
      F.querySelectorAll('[name]').forEach(function (e) { if (o[e.name] != null) e.value = o[e.name]; });
      logo = o.logo || ''; (o.parcalar || []).forEach(satirEkle);
    }
    if (!F.takip.value) F.takip.value = takipNo();
    if (!F.tarih.value) F.tarih.value = bugun();
    if (!document.querySelector('#sf-parcalar .sf-ps')) satirEkle();
  }
  function alan(et, v, uzun) { return '<div class="fs-a' + (uzun ? ' u' : '') + '"><b>' + et + '</b><span>' + (bos ? '' : esc(v).replace(/\n/g, '<br>')) + '</span></div>'; }
  function ciz() {
    var o = oku(); if (!bos) kaydet(o);
    var ara = 0, satir = '';
    o.parcalar.forEach(function (p) {
      if (!p.ad && !p.fiyat) return;
      var t = sayi(p.adet || 1) * sayi(p.fiyat); ara += t;
      satir += '<tr><td>' + esc(p.ad) + '</td><td>' + esc(p.adet || 1) + '</td><td>' + tl(sayi(p.fiyat)) + '</td><td>' + tl(t) + '</td></tr>';
    });
    var isc = sayi(o.iscilik); if (isc) { ara += isc; satir += '<tr><td>İşçilik</td><td>1</td><td>' + tl(isc) + '</td><td>' + tl(isc) + '</td></tr>'; }
    var kdvO = sayi(o.kdv), kdv = o.kdvdahil === 'dahil' ? ara - ara / (1 + kdvO / 100) : ara * kdvO / 100;
    var mat = o.kdvdahil === 'dahil' ? ara - kdv : ara, top = mat + kdv;
    if (bos) satir = '<tr><td>&nbsp;</td><td></td><td></td><td></td></tr>'.repeat(4);
    var ust = '<div class="fs-ust"><div class="fs-firma">' + (logo && !bos ? '<img src="' + logo + '" alt="">' : '') +
      '<div><strong>' + esc(o.firma || 'Firma adı') + '</strong><span>' + esc(o.firmaek).replace(/\n/g, '<br>') + '</span></div></div>' +
      '<div class="fs-no"><em>SERVİS FİŞİ</em><span>No: ' + (bos ? '' : esc(o.takip)) + '</span><span>Tarih: ' + (bos ? '' : trTarih(o.tarih)) + '</span></div></div>';
    var govde = '<div class="fs-bl"><h4>Müşteri</h4><div class="fs-g">' + alan('Ad soyad', o.musteri) + alan('Telefon', o.mtel) + alan('Adres', o.madres, 1) + '</div></div>' +
      '<div class="fs-bl"><h4>Cihaz</h4><div class="fs-g">' + alan('Tür ve marka', o.cihaz) + alan('Model / seri no', o.model) + alan('Teslim alınan aksesuar', o.aksesuar) + alan('Dış görünüm', o.durum) + '</div></div>' +
      '<div class="fs-bl"><h4>Arıza ve işlem</h4><div class="fs-g">' + alan('Bildirilen arıza', o.ariza, 1) + alan('Yapılan işlem', o.islem, 1) + '</div></div>' +
      '<table class="fs-t"><thead><tr><th>Parça / hizmet</th><th>Adet</th><th>Birim</th><th>Tutar</th></tr></thead><tbody>' + (satir || '<tr><td colspan="4" class="fs-yok">Parça veya hizmet eklenmedi</td></tr>') + '</tbody></table>' +
      '<div class="fs-alt"><div class="fs-tes">' + alan('Tahmini teslim', trTarih(o.teslim)) + alan('Ödeme', o.odeme) + '</div><div class="fs-top">' +
      '<div><span>Ara toplam</span><b>' + (bos ? '' : tl(mat)) + '</b></div><div><span>KDV %' + (bos ? '' : esc(o.kdv || 0)) + '</span><b>' + (bos ? '' : tl(kdv)) + '</b></div>' +
      '<div class="g"><span>Genel toplam</span><b>' + (bos ? '' : tl(top)) + '</b></div></div></div>' +
      (o.kosul ? '<p class="fs-k">' + esc(o.kosul).replace(/\n/g, '<br>') + '</p>' : '') +
      '<div class="fs-imza"><div>Müşteri imzası</div><div>Teknisyen imzası</div></div>';
    var nusha = function (ad) { return '<div class="fs-sayfa">' + ust + govde + '<div class="fs-nu">' + ad + '</div></div>'; };
    P.innerHTML = nusha('Müşteri nüshası') + (o.nusha === '2' ? nusha('Servis nüshası') : '');
  }
  F.addEventListener('input', ciz);
  F.addEventListener('change', ciz);
  $('#sf-ekle').addEventListener('click', function () { satirEkle(); ciz(); });
  $('#sf-parcalar').addEventListener('click', function (e) { if (e.target.classList.contains('sf-sil')) { e.target.parentNode.remove(); ciz(); } });
  $('#sf-logo').addEventListener('change', function () {
    var f = this.files && this.files[0]; if (!f) return;
    if (f.size > 600000) { alert('Logo 600 KB\'tan küçük olmalı.'); this.value = ''; return; }
    var r = new FileReader(); r.onload = function () { logo = r.result; ciz(); }; r.readAsDataURL(f);
  });
  $('#sf-logosil').addEventListener('click', function () { logo = ''; $('#sf-logo').value = ''; ciz(); });
  $('#sf-yazdir').addEventListener('click', function () { bos = false; ciz(); bas(); });
  $('#sf-bos').addEventListener('click', function () { bos = true; ciz(); bas(); bos = false; ciz(); });
  $('#sf-yeni').addEventListener('click', function () {
    ['musteri', 'mtel', 'madres', 'cihaz', 'model', 'aksesuar', 'durum', 'ariza', 'islem', 'iscilik', 'teslim'].forEach(function (n) { if (F[n]) F[n].value = ''; });
    $('#sf-parcalar').innerHTML = ''; satirEkle(); F.takip.value = takipNo(); F.tarih.value = bugun(); ciz();
  });
  yukle(); ciz();
})();
