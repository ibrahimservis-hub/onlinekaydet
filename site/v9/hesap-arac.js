/* İskonto, yüzde ve kâr marjı hesaplayıcıları: tamamen tarayıcıda çalışır. */
(function () {
  var sayi = function (v) { var n = parseFloat(String(v == null ? '' : v).replace(/\s/g, '').replace(/\.(?=\d{3}(\D|$))/g, '').replace(',', '.')); return isFinite(n) ? n : 0; };
  var fmt = function (n, d) { return isFinite(n) ? n.toLocaleString('tr-TR', { minimumFractionDigits: d == null ? 2 : d, maximumFractionDigits: d == null ? 2 : d }) : '-'; };
  var tl = function (n) { return fmt(n) + ' ₺'; };
  var set = function (id, v) { var e = document.getElementById(id); if (e) e.textContent = v; };
  var bagla = function (f, fn) { if (!f) return; f.addEventListener('input', fn); f.addEventListener('change', fn); fn(); };

  // İskonto (tek ya da zincir iskonto)
  var fi = document.getElementById('isk-form');
  bagla(fi, function () {
    var fiyat = sayi(fi.fiyat.value), oranlar = [fi.o1.value, fi.o2.value, fi.o3.value].map(sayi).filter(function (x) { return x > 0; });
    var son = oranlar.reduce(function (t, o) { return t * (1 - o / 100); }, fiyat);
    var toplamOran = fiyat ? (1 - son / fiyat) * 100 : 0;
    set('isk-son', tl(son)); set('isk-tutar', tl(fiyat - son)); set('isk-oran', '%' + fmt(toplamOran));
  });

  // Yüzde: üç ayrı soru
  var fy = document.getElementById('yuz-form');
  bagla(fy, function () {
    var a = sayi(fy.a1.value), b = sayi(fy.b1.value); set('yuz-r1', fmt(b * a / 100));
    var c = sayi(fy.a2.value), d = sayi(fy.b2.value); set('yuz-r2', d ? '%' + fmt(c / d * 100) : '-');
    var e = sayi(fy.a3.value), f = sayi(fy.b3.value); set('yuz-r3', e ? '%' + fmt((f - e) / e * 100) : '-');
    var g = sayi(fy.a4.value), h = sayi(fy.b4.value); set('yuz-r4', fmt(g * (1 + h / 100))); set('yuz-r5', fmt(g * (1 - h / 100)));
  });

  // Kâr marjı ve kâr oranı
  var fk = document.getElementById('kar-form');
  bagla(fk, function () {
    var m = sayi(fk.maliyet.value), mod = fk.mod.value, v = sayi(fk.deger.value), s;
    if (mod === 'satis') s = v; else if (mod === 'marj') s = v < 100 ? m / (1 - v / 100) : NaN; else s = m * (1 + v / 100);
    var kar = s - m;
    set('kar-satis', tl(s)); set('kar-tutar', tl(kar));
    set('kar-marj', s ? '%' + fmt(kar / s * 100) : '-'); set('kar-oran', m ? '%' + fmt(kar / m * 100) : '-');
  });
})();
