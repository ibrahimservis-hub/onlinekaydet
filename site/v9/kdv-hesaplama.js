/* KDV hesaplayıcı: tamamen tarayıcıda çalışır, veri gönderilmez. */
(function () {
  var f = document.getElementById('kdv-form'); if (!f) return;
  var sayi = function (v) { var n = parseFloat(String(v || '').replace(/\./g, '').replace(',', '.')); return isFinite(n) ? n : 0; };
  var tl = function (n) { return n.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₺'; };
  function hesapla() {
    var t = sayi(f.tutar.value), oran = sayi(f.oran.value) / 100, yon = f.yon.value;
    var hariç, kdv, dahil;
    if (yon === 'haric') { hariç = t; kdv = t * oran; dahil = t + kdv; }
    else { dahil = t; hariç = t / (1 + oran); kdv = dahil - hariç; }
    document.getElementById('kdv-hariç').textContent = tl(hariç);
    document.getElementById('kdv-tutar').textContent = tl(kdv);
    document.getElementById('kdv-dahil').textContent = tl(dahil);
  }
  f.addEventListener('input', hesapla); f.addEventListener('change', hesapla); hesapla();
})();
