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
