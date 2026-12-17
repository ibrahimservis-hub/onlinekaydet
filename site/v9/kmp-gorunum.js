/* Kampanya görünümleri: geri sayım, bugüne göre tarih, takvim ayları. İşaretleme sunucuda pişirilir;
   burası yalnızca zamana bağlı değerleri tarayıcıda tazeler. */
(function () {
  var AY = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık'];
  var KS = ['Oca', 'Şub', 'Mar', 'Nis', 'May', 'Haz', 'Tem', 'Ağu', 'Eyl', 'Eki', 'Kas', 'Ara'];
  function ekle(ay) { var b = new Date(), t = new Date(b); t.setMonth(t.getMonth() + ay); if (t.getDate() !== b.getDate()) t.setDate(0); return t; }
  function yaz(d) { return d.getDate() + ' ' + AY[d.getMonth()] + ' ' + d.getFullYear(); }
  function p2(n) { return (n < 10 ? '0' : '') + n; }
  var el = document.querySelectorAll('[data-kg-tur]'), saatler = [];
  el.forEach(function (k) {
    var ay = parseInt(k.getAttribute('data-kg-ay'), 10) || 0, bit = k.getAttribute('data-kg-bitis');
    if (ay > 0) {
      var t = ekle(ay), b0 = new Date();
      k.querySelectorAll('[data-kg-tarih]').forEach(function (e) { e.textContent = yaz(t); });
      k.querySelectorAll('[data-kmbit]').forEach(function (e) { e.textContent = yaz(t); });
      k.querySelectorAll('[data-kmgun]').forEach(function (e) { e.textContent = Math.round((t - b0) / 864e5); });
      var a = k.querySelector('[data-kg-ayad]'), g = k.querySelector('[data-kg-gun]'), y = k.querySelector('[data-kg-yil]');
      if (a) a.textContent = AY[t.getMonth()]; if (g) g.textContent = t.getDate(); if (y) y.textContent = t.getFullYear();
      var tk = k.querySelector('[data-kg-tk]');
      if (tk) tk.querySelectorAll('i').forEach(function (i, n) { var b = i.querySelector('b'); if (b) b.textContent = KS[(b0.getMonth() + n) % 12]; i.style.setProperty('--i', n); });
    }
    k.querySelectorAll('.kg-bar i').forEach(function (i, n) { i.style.setProperty('--i', n); });
    if (bit && k.querySelector('[data-kg-g]')) {
      var son = Date.parse(bit);
      if (!isNaN(son)) saatler.push({ k: k, son: son, g: k.querySelector('[data-kg-g]'), s: k.querySelector('[data-kg-s]'), d: k.querySelector('[data-kg-d]'), n: k.querySelector('[data-kg-n]') });
    }
  });
  if (!saatler.length) return;
  function tik() {
    var now = Date.now();
    saatler.forEach(function (x) {
      var f = Math.max(0, Math.floor((x.son - now) / 1000));
      if (!f) { var gr = x.k.querySelector('.kg-geri'); if (gr) gr.hidden = true; return; }
      x.g.textContent = p2(Math.floor(f / 86400)); x.s.textContent = p2(Math.floor(f % 86400 / 3600));
      x.d.textContent = p2(Math.floor(f % 3600 / 60)); x.n.textContent = p2(f % 60);
    });
  }
  tik(); setInterval(tik, 1000);
})();
