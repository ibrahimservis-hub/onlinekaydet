/* Kampanya sayacı: "ilk N ay ücretsiz" bölümü. Ay sayısı kampanya ayarından gelir (sahip paneli), yoksa sayfadaki değer kalır. */
(function () {
  var K = document.querySelector('[data-kmsay]'); if (!K) return;
  function hesap(ay) {
    var b0 = new Date(), bt = new Date(b0); bt.setMonth(bt.getMonth() + ay); if (bt.getDate() !== b0.getDate()) bt.setDate(0);
    var gun = Math.round((bt - b0) / 864e5);
    K.querySelectorAll('[data-kmay]').forEach(function (e) { e.textContent = ay; });
    var g = K.querySelector('[data-kmgun]'); g.setAttribute('data-n', gun); g.textContent = gun;
    var bit = K.querySelector('[data-kmbit]'); if (bit) bit.textContent = bt.toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', year: 'numeric' });
    K.querySelectorAll('.km-bar i').forEach(function (x, i) { x.className = i < ay ? 'on' : ''; x.style.setProperty('--i', i); });
    var lj = K.querySelector('[data-kmlj]'); if (lj) lj.textContent = '1–' + ay + '. ay ücretsiz';
    var lj2 = K.querySelector('[data-kmlj2]'); if (lj2) lj2.textContent = (ay + 1) + '–12. ay paket fiyatı';
  }
  var ay = parseInt(K.getAttribute('data-ay'), 10) || 6;
  hesap(ay);
  try { var cc = JSON.parse(localStorage.getItem('kamp-c') || 'null'); if (cc && cc.ucretsiz_ay > 0) hesap(ay = cc.ucretsiz_ay); } catch (e) {}
  fetch('/api/public/campaign', { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (c) {
    if (c && c.ucretsiz_ay > 0 && c.ucretsiz_ay !== ay) hesap(ay = c.ucretsiz_ay);
  }).catch(function () {});
  var rm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (rm || !('IntersectionObserver' in window)) return;
  var o = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return; o.disconnect(); K.classList.add('km-on');
      var g = K.querySelector('[data-kmgun]'), n = +g.getAttribute('data-n') || 0, t0 = 0;
      requestAnimationFrame(function ad(ts) { if (!t0) t0 = ts; var k = Math.min(1, (ts - t0) / 1200); g.textContent = Math.round(n * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(ad); });
    });
  }, { threshold: .35 });
  o.observe(K);
})();
