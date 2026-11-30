/* Fiyat teklifi oluşturucu: veriler yalnız bu tarayıcıda (localStorage) tutulur, sunucuya gönderilmez. */
(function () {
  var F = document.getElementById('ft-form'), P = document.getElementById('ft-fis');
  if (!F || !P) return;
  var D = F.dataset, K = D.anahtar || 'ok_teklif_v1', BAS = D.baslik || 'FİYAT TEKLİFİ', ONEK = D.onek || 'TK', logo = '', bos = false;
  var B = document.createElement('div'); B.id = 'sf-baski'; document.body.appendChild(B);
  var bas = function () { B.innerHTML = P.innerHTML; window.print(); };
  window.addEventListener('beforeprint', function () { B.innerHTML = P.innerHTML; });
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var sayi = function (v) { var n = parseFloat(String(v || '').replace(/\./g, '').replace(',', '.')); return isFinite(n) ? n : 0; };
  var tl = function (n) { return n.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₺'; };
  var bugun = function () { var d = new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
  var trTarih = function (v) { if (!v) return ''; var p = v.split('-'); return p.length === 3 ? p[2] + '.' + p[1] + '.' + p[0] : v; };
  var teklifNo = function () { return ONEK + '-' + bugun().replace(/-/g, '') + '-' + Math.floor(100 + Math.random() * 900); };

  function satirEkle(d) {
    d = d || {};
    var tr = document.createElement('div'); tr.className = 'sf-ps';
    tr.innerHTML = '<input aria-label="Kalem" placeholder="Ürün veya hizmet" data-k="ad">' +
      '<input aria-label="Adet" inputmode="decimal" placeholder="Adet" data-k="adet">' +
      '<input aria-label="Birim fiyat" inputmode="decimal" placeholder="Birim fiyat" data-k="fiyat">' +
      '<button type="button" class="sf-sil" aria-label="Satırı sil">×</button>';
    ['ad', 'adet', 'fiyat'].forEach(function (k) { $('[data-k="' + k + '"]', tr).value = d[k] || (k === 'adet' ? '1' : ''); });
    $('#ft-kalemler').appendChild(tr);
  }
  function oku() {
    var o = {};
    F.querySelectorAll('[name]').forEach(function (e) { o[e.name] = e.value; });
    o.kalemler = [].map.call(document.querySelectorAll('#ft-kalemler .sf-ps'), function (r) {
      return { ad: $('[data-k=ad]', r).value, adet: $('[data-k=adet]', r).value, fiyat: $('[data-k=fiyat]', r).value };
    });
    o.logo = logo; return o;
  }
  function kaydet(o) { try { localStorage.setItem(K, JSON.stringify(o)); } catch (e) {} }
  function yukle() {
    var o = null; try { o = JSON.parse(localStorage.getItem(K) || 'null'); } catch (e) {}
    if (o) {
      F.querySelectorAll('[name]').forEach(function (e) { if (o[e.name] != null) e.value = o[e.name]; });
      logo = o.logo || ''; (o.kalemler || []).forEach(satirEkle);
    }
    if (!F.teklifno.value) F.teklifno.value = teklifNo();
    if (!F.tarih.value) F.tarih.value = bugun();
    if (!document.querySelector('#ft-kalemler .sf-ps')) satirEkle();
  }
  function alan(et, v, uzun) { return '<div class="fs-a' + (uzun ? ' u' : '') + '"><b>' + et + '</b><span>' + (bos ? '' : esc(v).replace(/\n/g, '<br>')) + '</span></div>'; }
  function ciz() {
    var o = oku(); if (!bos) kaydet(o);
    var ara = 0, satir = '';
    o.kalemler.forEach(function (p) {
      if (!p.ad && !p.fiyat) return;
      var t = sayi(p.adet || 1) * sayi(p.fiyat); ara += t;
      satir += '<tr><td>' + esc(p.ad) + '</td><td>' + esc(p.adet || 1) + '</td><td>' + tl(sayi(p.fiyat)) + '</td><td>' + tl(t) + '</td></tr>';
    });
    var isk = ara * Math.min(sayi(o.iskonto), 100) / 100; var net = ara - isk;
    var kdvO = sayi(o.kdv), kdv = o.kdvdahil === 'dahil' ? net - net / (1 + kdvO / 100) : net * kdvO / 100;
    var mat = o.kdvdahil === 'dahil' ? net - kdv : net, top = mat + kdv;
    if (bos) satir = '<tr><td>&nbsp;</td><td></td><td></td><td></td></tr>'.repeat(6);
    var ust = '<div class="fs-ust"><div class="fs-firma">' + (logo && !bos ? '<img src="' + logo + '" alt="">' : '') +
      '<div><strong>' + esc(o.firma || 'Firma adı') + '</strong><span>' + esc(o.firmaek).replace(/\n/g, '<br>') + '</span></div></div>' +
      '<div class="fs-no"><em>' + BAS + '</em><span>No: ' + (bos ? '' : esc(o.teklifno)) + '</span><span>Tarih: ' + (bos ? '' : trTarih(o.tarih)) + '</span></div></div>';
    var gecerli = o.gecerlilik ? o.gecerlilik + ' gün' : '';
    var govde = '<div class="fs-bl"><h4>Müşteri</h4><div class="fs-g">' + alan('Ad soyad / firma', o.musteri) + alan('Telefon', o.mtel) + alan('Adres', o.madres, 1) + '</div></div>' +
      '<div class="fs-bl"><h4>İş</h4><div class="fs-g">' + alan('Konu', o.konu, 1) + alan('Geçerlilik', gecerli) + '</div></div>' +
      '<table class="fs-t"><thead><tr><th>Ürün / hizmet</th><th>Adet</th><th>Birim</th><th>Tutar</th></tr></thead><tbody>' + (satir || '<tr><td colspan="4" class="fs-yok">Kalem eklenmedi</td></tr>') + '</tbody></table>' +
      '<div class="fs-alt"><div class="fs-tes">' + alan('Not', o.not, 1) + '</div><div class="fs-top">' +
      '<div><span>Ara toplam</span><b>' + (bos ? '' : tl(ara)) + '</b></div>' +
      (isk ? '<div><span>İskonto %' + esc(o.iskonto) + '</span><b>- ' + tl(isk) + '</b></div>' : '') +
      '<div><span>Ara toplam (KDV hariç)</span><b>' + (bos ? '' : tl(mat)) + '</b></div><div><span>KDV %' + (bos ? '' : esc(o.kdv || 0)) + '</span><b>' + (bos ? '' : tl(kdv)) + '</b></div>' +
      '<div class="g"><span>Genel toplam</span><b>' + (bos ? '' : tl(top)) + '</b></div></div></div>' +
      (o.kosul ? '<p class="fs-k">' + esc(o.kosul).replace(/\n/g, '<br>') + '</p>' : '') +
      '<div class="fs-imza"><div>' + (D.imza1 || 'Müşteri onayı (kaşe / imza)') + '</div><div>' + (D.imza2 || 'Firma yetkilisi') + '</div></div>';
    var nusha = function (ad) { return '<div class="fs-sayfa">' + ust + govde + '<div class="fs-nu">' + ad + '</div></div>'; };
    P.innerHTML = nusha('Müşteri nüshası') + (o.nusha === '2' ? nusha('Firma nüshası') : '');
  }
  F.addEventListener('input', ciz);
  F.addEventListener('change', ciz);
  $('#ft-ekle').addEventListener('click', function () { satirEkle(); ciz(); });
  $('#ft-kalemler').addEventListener('click', function (e) { if (e.target.classList.contains('sf-sil')) { e.target.parentNode.remove(); ciz(); } });
  $('#ft-logo').addEventListener('change', function () {
    var f = this.files && this.files[0]; if (!f) return;
    if (f.size > 600000) { alert('Logo 600 KB\'tan küçük olmalı.'); this.value = ''; return; }
    var r = new FileReader(); r.onload = function () { logo = r.result; ciz(); }; r.readAsDataURL(f);
  });
  $('#ft-logosil').addEventListener('click', function () { logo = ''; $('#ft-logo').value = ''; ciz(); });
  $('#ft-yazdir').addEventListener('click', function () { bos = false; ciz(); bas(); });
  $('#ft-bos').addEventListener('click', function () { bos = true; ciz(); bas(); bos = false; ciz(); });
  $('#ft-yeni').addEventListener('click', function () {
    ['musteri', 'mtel', 'madres', 'konu', 'not', 'iskonto'].forEach(function (n) { if (F[n]) F[n].value = ''; });
    $('#ft-kalemler').innerHTML = ''; satirEkle(); F.teklifno.value = teklifNo(); F.tarih.value = bugun(); ciz();
  });
  yukle(); ciz();
})();
