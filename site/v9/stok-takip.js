/* Stok takip aracı: kayıtlar yalnız bu tarayıcıda (localStorage) tutulur, sunucuya gönderilmez. */
(function () {
  var K = 'ok_stok_v1', urunler = [], duzen = -1;
  var $ = function (s) { return document.querySelector(s); };
  var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var sayi = function (v) { var n = parseFloat(String(v || '').replace(',', '.')); return isFinite(n) ? n : 0; };
  var tl = function (n) { return n.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₺'; };
  var F = $('#st-form'); if (!F) return;

  function yukle() { try { urunler = JSON.parse(localStorage.getItem(K) || '[]'); } catch (e) { urunler = []; } }
  function kaydet() { try { localStorage.setItem(K, JSON.stringify(urunler)); } catch (e) {} }
  function formuTemizle() { F.reset(); duzen = -1; $('#st-kaydet').textContent = 'Ürün ekle'; $('#st-iptal').hidden = true; }

  function ciz() {
    var ara = ($('#st-ara').value || '').toLocaleLowerCase('tr-TR').trim();
    var liste = urunler.filter(function (u) {
      return !ara || (u.ad + ' ' + u.kod).toLocaleLowerCase('tr-TR').indexOf(ara) > -1;
    });
    var azStok = urunler.filter(function (u) { return u.min > 0 && u.adet <= u.min; }).length;
    var deger = urunler.reduce(function (t, u) { return t + u.adet * u.alis; }, 0);
    $('#st-ozet').innerHTML = '<div><span>Ürün</span><b>' + urunler.length + '</b></div>' +
      '<div><span>Azalan stok</span><b class="' + (azStok ? 'st-uyari' : '') + '">' + azStok + '</b></div>' +
      '<div><span>Stok değeri (alış)</span><b>' + tl(deger) + '</b></div>';
    var govde = liste.map(function (u) {
      var i = urunler.indexOf(u);
      var az = u.min > 0 && u.adet <= u.min;
      return '<tr' + (az ? ' class="st-az"' : '') + '><td>' + esc(u.ad) + '<small>' + esc(u.kod) + '</small></td><td class="sag">' + u.adet + (az ? ' <em>azaldı</em>' : '') + '</td>' +
        '<td class="sag">' + tl(u.alis) + '</td><td class="sag">' + tl(u.satis) + '</td>' +
        '<td class="islem"><button type="button" data-d="' + i + '">Düzenle</button><button type="button" data-s="' + i + '">Sil</button></td></tr>';
    }).join('');
    $('#st-govde').innerHTML = govde || '<tr><td colspan="5" class="bos">' + (urunler.length ? 'Aramanızla eşleşen ürün yok.' : 'Henüz ürün yok. Soldaki formdan ilk ürününüzü ekleyin.') + '</td></tr>';
  }

  F.addEventListener('submit', function (e) {
    e.preventDefault();
    var u = { ad: F.ad.value.trim(), kod: F.kod.value.trim(), adet: sayi(F.adet.value), min: sayi(F.min.value), alis: sayi(F.alis.value), satis: sayi(F.satis.value) };
    if (!u.ad) { F.ad.focus(); return; }
    if (duzen > -1) urunler[duzen] = u; else urunler.push(u);
    kaydet(); formuTemizle(); ciz();
  });
  $('#st-iptal').addEventListener('click', formuTemizle);
  $('#st-govde').addEventListener('click', function (e) {
    var d = e.target.getAttribute('data-d'), s = e.target.getAttribute('data-s');
    if (d !== null) { var u = urunler[+d]; F.ad.value = u.ad; F.kod.value = u.kod; F.adet.value = u.adet; F.min.value = u.min; F.alis.value = u.alis; F.satis.value = u.satis; duzen = +d; $('#st-kaydet').textContent = 'Değişikliği kaydet'; $('#st-iptal').hidden = false; F.ad.focus(); }
    if (s !== null && confirm('Bu ürün listeden silinsin mi?')) { urunler.splice(+s, 1); kaydet(); if (duzen === +s) formuTemizle(); ciz(); }
  });
  $('#st-ara').addEventListener('input', ciz);
  $('#st-csv').addEventListener('click', function () {
    var satirlar = [['Ürün', 'Kod', 'Adet', 'Min stok', 'Alış', 'Satış']].concat(urunler.map(function (u) { return [u.ad, u.kod, u.adet, u.min, u.alis, u.satis]; }));
    var csv = satirlar.map(function (r) { return r.map(function (c) { return '"' + String(c).replace(/"/g, '""') + '"'; }).join(';'); }).join('\r\n');
    var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8' }));
    a.download = 'stok-listesi.csv'; document.body.appendChild(a); a.click(); a.remove();
  });

  var xl = $('#st-xlsx');
  if (xl) xl.addEventListener('click', function () {
    var H = function (v) { return { v: v, s: 1 }; };
    var rows = [[H('Ürün'), H('Kod'), H('Adet'), H('Min stok'), H('Alış fiyatı'), H('Satış fiyatı'), H('Stok değeri'), H('Durum'), null, H('Toplam stok değeri'), { f: 'SUM(G2:G500)', s: 2 }]];
    var n = Math.max(urunler.length, 0);
    for (var i = 0; i < Math.max(n, 100); i++) {
      var u = urunler[i] || {}, r = i + 2;
      rows.push([u.ad != null ? { v: u.ad } : null, u.kod ? { v: u.kod } : null, u.ad != null ? { v: u.adet } : null, u.ad != null ? { v: u.min } : null,
        u.ad != null ? { v: u.alis, s: 2 } : null, u.ad != null ? { v: u.satis, s: 2 } : null,
        { f: 'IF(A' + r + '="","",C' + r + '*E' + r + ')', s: 2 }, { f: 'IF(AND(A' + r + '<>"",D' + r + '>0,C' + r + '<=D' + r + '),"Azaldı","")' }]);
    }
    rows[1] = rows[1] || [];
    rows[2] = rows[2] || [];
    window.xlsxYaz && window.xlsxYaz(urunler.length ? 'stok-listem.xlsx' : 'stok-takip-sablonu.xlsx', 'Stok', rows, [34, 14, 10, 10, 14, 14, 16, 10, 3, 22, 16]);
  });
  yukle(); ciz();
})();
