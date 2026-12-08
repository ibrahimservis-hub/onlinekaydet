/* Ana sayfa hareket katmanı: GSAP (giriş, sayaç, kaydırma), Lenis (akıcı kaydırma), React Bits tarzı etkiler (kelime açılışı, mıknatıs düğme).
   Tasarımı değiştirmez; yalnızca mevcut öğelere hareket ekler. Hareketi azaltma tercihi açıksa hiçbir şey çalışmaz. */
(function () {
  var azalt = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (azalt) return;
  var B = '/v9/vendor/';
  function yukle(src, cb) { var s = document.createElement('script'); s.src = src; s.onload = cb; s.onerror = function () {}; document.head.appendChild(s); }
  var css = document.createElement('link'); css.rel = 'stylesheet'; css.href = B + 'lenis.css'; document.head.appendChild(css);
  yukle(B + 'gsap.min.js?v=1', function () { yukle(B + 'ScrollTrigger.min.js?v=1', function () { yukle(B + 'lenis.min.js?v=1', basla); }); });

  function kelimeBol(h) {
    function bol(n, renk) {
      Array.prototype.slice.call(n.childNodes).forEach(function (c) {
        if (c.nodeType === 3) {
          var f = document.createDocumentFragment();
          c.textContent.split(/(\s+)/).forEach(function (p) {
            if (!p.trim()) { f.appendChild(document.createTextNode(p)); return; }
            var w = document.createElement('span'); w.style.cssText = 'display:inline-block;overflow:hidden;vertical-align:bottom;padding-bottom:.08em';
            var s = document.createElement('span'); s.style.display = 'inline-block'; s.className = 'sk-k'; s.textContent = p; w.appendChild(s); f.appendChild(w);
          });
          n.replaceChild(f, c);
        } else if (c.nodeType === 1) { bol(c); }
      });
    }
    bol(h);
  }

  function basla() {
    if (!window.gsap || !window.ScrollTrigger || !window.Lenis) return;
    gsap.registerPlugin(ScrollTrigger);
    var lenis = new Lenis({ autoRaf: false, anchors: true });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
    gsap.ticker.lagSmoothing(0);

    var bar = document.createElement('div'); bar.className = 'sk-ilerleme'; document.body.appendChild(bar);
    gsap.to(bar, { scaleX: 1, ease: 'none', scrollTrigger: { start: 0, end: 'max', scrub: 0.3 } });
    var em = document.querySelector('.z-hero h1 em');
    if (em) em.style.setProperty('--skc', getComputedStyle(em).color);
    var h1 = document.querySelector('.z-hero h1');
    if (h1) { kelimeBol(h1); gsap.from('.z-hero h1 .sk-k', { yPercent: 110, duration: 0.9, ease: 'power4.out', stagger: 0.06, clearProps: 'transform' }); }
    gsap.from('.z-hero .z-l, .z-hero .z-row, .z-hero .z-chips, .z-hero .z-nt, .z-hero .uw-gec', { opacity: 0, y: 18, duration: 0.7, delay: 0.45, stagger: 0.1, ease: 'power2.out', clearProps: 'all' });

    var ft = document.querySelector('.z-hero .z-ft');
    if (ft) {
      gsap.from(ft, { scale: 1.08, duration: 1.4, ease: 'power3.out', clearProps: 'transform' });
      gsap.to(ft, { yPercent: -5, ease: 'none', scrollTrigger: { trigger: '.z-hero', start: 'top top', end: 'bottom top', scrub: true } });
    }
    var rz = document.querySelector('.z-hero .km-rz');
    if (rz) {
      gsap.from(rz, { scale: 0.4, opacity: 0, duration: 0.8, delay: 0.7, ease: 'back.out(1.8)', clearProps: 'transform,opacity' });
      var b = rz.querySelector('b');
      if (b && /^\d+$/.test(b.textContent.trim())) {
        var hedef = parseInt(b.textContent, 10), o = { v: 0 };
        b.textContent = '0';
        gsap.to(o, { v: hedef, duration: 1.2, delay: 0.8, ease: 'power2.out', onUpdate: function () { b.textContent = Math.round(o.v); }, onComplete: function () { b.textContent = hedef; } });
      }
    }

    var m = document.querySelector('.z-hero .z-p');
    if (m && window.matchMedia('(hover:hover)').matches) {
      m.addEventListener('pointermove', function (e) { var r = m.getBoundingClientRect(); gsap.to(m, { x: (e.clientX - r.left - r.width / 2) * 0.18, y: (e.clientY - r.top - r.height / 2) * 0.25, duration: 0.3 }); });
      m.addEventListener('pointerleave', function () { gsap.to(m, { x: 0, y: 0, duration: 0.5, ease: 'elastic.out(1,.5)' }); });
    }

    var fig = document.querySelector('.z-hero .z-pnl');
    var wrap = null;
    if (fig && window.matchMedia('(min-width:1101px)').matches) {
      [['kombi', 'Kombi servisi teması', 'sk-ph1'], ['kuafor', 'Kuaför teması', 'sk-ph2'], ['elektronik', 'Elektronik mağaza teması', 'sk-ph3']].forEach(function (d, i) {
        if (!wrap) { wrap = document.createElement('div'); wrap.className = 'sk-phs'; fig.appendChild(wrap); }
        var f = document.createElement('figure'); f.className = 'sk-ph ' + d[2];
        var im = document.createElement('img'); im.src = '/v9/img/tema-ekran-' + d[0] + '.webp'; im.alt = d[1]; im.width = 520; im.height = 1013; im.loading = 'lazy'; f.appendChild(im); wrap.appendChild(f);
        gsap.from(f, { y: 80, opacity: 0, duration: 1, delay: 0.9 + i * 0.15, ease: 'power3.out' });
        gsap.to(f, { y: '-=12', duration: 3 + i * 0.6, ease: 'sine.inOut', yoyo: true, repeat: -1, delay: 2 + i * 0.4 });
        gsap.to(f, { yPercent: -8 - i * 5, ease: 'none', scrollTrigger: { trigger: '.z-hero', start: 'top top', end: 'bottom top', scrub: true } });
      });
    }

    document.querySelectorAll('.z-h2').forEach(function (h) {
      if (h.querySelector('.sk-k2')) return;
      h.innerHTML = h.textContent.split(/(\s+)/).map(function (p) { return p.trim() ? '<span class="sk-k2">' + p + '</span>' : p; }).join('');
      gsap.from(h.querySelectorAll('.sk-k2'), { opacity: 0, y: 14, filter: 'blur(10px)', duration: 0.8, stagger: 0.05, ease: 'power2.out', scrollTrigger: { trigger: h, start: 'top 88%', once: true }, clearProps: 'filter,transform' });
    });

    if (window.matchMedia('(hover:hover)').matches) {
      document.querySelectorAll('.z-mini a, .z-mini > div, .op-3 > *, .z-etg > *').forEach(function (c) {
        c.classList.add('sk-spot');
        c.addEventListener('pointermove', function (e) { var r = c.getBoundingClientRect(); c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px'); });
      });
    }

    ScrollTrigger.batch('.z-mini > *, .op-3 > *, .z-sq details', {
      start: 'top 90%', once: true,
      onEnter: function (els) { gsap.from(els, { opacity: 0, y: 28, duration: 0.7, stagger: 0.08, ease: 'power2.out', clearProps: 'all' }); }
    });
    window.addEventListener('load', function () { ScrollTrigger.refresh(); });
  }
})();
