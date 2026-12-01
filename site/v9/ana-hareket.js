/* Ana sayfa hareketi: kaydırmada bölüm belirmesi. Yalnızca ana sayfada, azaltılmış hareket tercihine saygı duyarak. */
(function () {
  var html = document.documentElement;
  var azalt = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (azalt || !('IntersectionObserver' in window)) return;
  html.classList.add('hz-js');
  var hedefler = document.querySelectorAll('main > .z-sec');
  var gozlem = new IntersectionObserver(function (girdiler) {
    girdiler.forEach(function (g) {
      if (g.isIntersecting) { g.target.classList.add('hz-gel'); gozlem.unobserve(g.target); }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  hedefler.forEach(function (el) { el.classList.add('hz-bekle'); gozlem.observe(el); });
})();

/* Dört adım kartı: sırayla vurgulanır, üzerine gelince durur. */
(function () {
  var azalt = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var kart = document.querySelectorAll('.z-ad > div');
  if (azalt || !kart.length) return;
  var i = 0, kutu = kart[0].parentNode, duraklat = false;
  kutu.addEventListener('mouseenter', function () { duraklat = true; });
  kutu.addEventListener('mouseleave', function () { duraklat = false; });
  kart[0].classList.add('ek-aktif');
  setInterval(function () {
    if (duraklat || document.hidden) return;
    kart[i].classList.remove('ek-aktif');
    i = (i + 1) % kart.length;
    kart[i].classList.add('ek-aktif');
  }, 2600);
})();
