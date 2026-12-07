/* Canlılık katmanı (20 tema ortak). Hareketi azaltma tercihi açıksa hiçbir şey eklemez. */
(function () {
  var d = document, R = d.documentElement;
  if (R.classList.contains('cj')) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var m = (location.pathname.match(/\/yeni\/(\d\d)\//) || [])[1], i;
  if (m) i = Math.max(0, parseInt(m, 10) - 1); else { i = 0; (location.pathname.split('/').pop() || '').split('').forEach(function (ch) { i = (i * 31 + ch.charCodeAt(0)) >>> 0; }); i = i % 20; }
  var ESKI = !!d.querySelector('.hr') && !d.querySelector('.h');
  R.setAttribute('data-ent', ['rise', 'wipe', 'blur', 'slide', 'scale'][i % 5]);
  R.setAttribute('data-mom', ['wordhl', 'bigmarq', 'spot', 'count'][Math.floor(i / 5) % 4]);
  if (reduce) return;
  var mom = R.getAttribute('data-mom');
  function $$(q, r) { return [].slice.call((r || d).querySelectorAll(q)); }
  function basla() {
    R.classList.add('cj');
    /* hero girişi */
    var hero = d.querySelector(ESKI ? '.hr' : '.h');
    if (hero) {
      var set = [];
      $$(ESKI ? '.hr .eyebrow,.hr h1,.hr .lead,.hr .cta,.hr .trust' : '.h .pi > *,.h .hc > *,.h h1,.h .lead,.h form,.h .fcard,.h .ey', d).forEach(function (e) { if (set.indexOf(e) < 0 && !e.closest('video')) set.push(e); });
      set.forEach(function (e, k) { e.classList.add('cj-e'); e.style.setProperty('--i', Math.min(k, 7)); });
      $$('.h .pv,.h .hpic', d).forEach(function (e) { e.classList.add('cj-m'); });
      requestAnimationFrame(function () { requestAnimationFrame(function () { $$('.cj-e,.cj-m', d).forEach(function (e) { e.classList.add('cj-on'); }); }); });
      $$('.h video', d).forEach(function (v) { try { var pr = v.play(); if (pr && pr.catch) pr.catch(function () { }); } catch (e) { } });
    }
    /* ilerleme çubuğu + hero paralaksı */
    var pb = d.createElement('div'); pb.className = 'cj-pb'; d.body.appendChild(pb);
    var raf = 0;
    function kaydir() {
      if (raf) return;
      raf = requestAnimationFrame(function () {
        raf = 0; var y = window.pageYOffset, h = R.scrollHeight - window.innerHeight;
        pb.style.transform = 'scaleX(' + (h > 0 ? Math.min(1, y / h) : 0) + ')';
        if (y < window.innerHeight * 1.3) R.style.setProperty('--py', Math.round(y * .1) + 'px');
        wordhl();
      });
    }
    window.addEventListener('scroll', kaydir, { passive: true }); window.addEventListener('resize', kaydir);
    /* kart ışığı + mıknatıslı düğme (yalnız fare) */
    if (window.matchMedia('(hover:hover)').matches) {
      d.addEventListener('pointermove', function (e) {
        var c = e.target.closest && e.target.closest('.card,.pc,.zn-c,.sv2 a');
        if (c) { var r = c.getBoundingClientRect(); c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px'); }
        var b = e.target.closest && e.target.closest('.b.p,.cta .btn:not(.o)');
        $$('.b.p,.cta .btn', d).forEach(function (x) { if (x !== b) x.style.translate = ''; });
        if (b) { var q = b.getBoundingClientRect(); b.style.translate = ((e.clientX - q.left - q.width / 2) * .12).toFixed(1) + 'px ' + ((e.clientY - q.top - q.height / 2) * .18).toFixed(1) + 'px'; }
        if (mom === 'spot' && hero) { var hr = hero.getBoundingClientRect(); hero.style.setProperty('--sx', (e.clientX - hr.left) + 'px'); hero.style.setProperty('--sy', (e.clientY - hr.top) + 'px'); }
      }, { passive: true });
      d.addEventListener('pointerleave', function () { $$('.b.p', d).forEach(function (x) { x.style.translate = ''; }); });
    }
    /* sayaçlar: .nm b[data-n] */
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return; io.unobserve(en.target);
        var el = en.target, t = el.getAttribute('data-n') || el.textContent, mm = /^([\d.,]+)(.*)$/.exec(t.trim());
        if (!mm || /\//.test(t)) return;
        var raw = mm[1], suf = mm[2], onda = 0, hedef;
        if (/^\d{1,3}(\.\d{3})+$/.test(raw)) hedef = parseInt(raw.replace(/\./g, ''), 10);
        else if (/^\d+[.,]\d{1,2}$/.test(raw)) { onda = raw.split(/[.,]/)[1].length; hedef = parseFloat(raw.replace(',', '.')); }
        else hedef = parseInt(raw, 10);
        var t0 = null, sure = 1400;
        function ad(ts) { if (!t0) t0 = ts; var p = Math.min(1, (ts - t0) / sure), e = 1 - Math.pow(1 - p, 3), v = hedef * e; el.textContent = v.toLocaleString('tr-TR', { minimumFractionDigits: onda, maximumFractionDigits: onda }) + suf; if (p < 1) requestAnimationFrame(ad); else el.textContent = t.trim(); }
        el.textContent = (0).toLocaleString('tr-TR', { minimumFractionDigits: onda }) + suf; requestAnimationFrame(ad);
      });
    }, { threshold: .6 });
    $$('.nm b[data-n]', d).forEach(function (b) { io.observe(b); });
    /* ANLAR (her temaya bir tanesi) */
    var ilkSec = $$('main > .sec, .sec', d)[0]; if (ESKI) { var s2 = $$('.sec', d); ilkSec = s2[0]; }
    if (mom === 'bigmarq' && ilkSec && ilkSec.parentNode) {
      var ad = []; $$('.sec h3,.sv2 h3', d).forEach(function (h) { var t = (h.textContent || '').trim(); if (t.length > 2 && t.length < 28 && ad.indexOf(t) < 0) ad.push(t); });
      if (ad.length > 2) {
        var band = d.createElement('div'); band.className = 'cj-bm'; band.setAttribute('aria-hidden', 'true');
        var in1 = d.createElement('div'); ad.slice(0, 7).concat(ad.slice(0, 7)).forEach(function (t) { var s = d.createElement('span'); s.textContent = t + ' ·'; in1.appendChild(s); });
        band.appendChild(in1); ilkSec.parentNode.insertBefore(band, ilkSec.nextSibling);
      }
    }
    var wp = [];
    if (mom === 'wordhl') {
      $$('.sec .hd p,.sec .sh p', d).slice(0, 2).forEach(function (p) {
        var t = (p.textContent || '').trim(); if (t.split(/\s+/).length < 5) return;
        p.classList.add('cj-wp'); p.textContent = '';
        t.split(/\s+/).forEach(function (w, k) { var s = d.createElement('span'); s.textContent = (k ? ' ' : '') + w; p.appendChild(s); });
        wp.push(p);
      });
    }
    if (mom === 'count') { $$('.sec .card img,.sec .pc img', d).forEach(function (im) { var f = im.parentNode; if (f) { f.classList.add('cj-w'); } }); }
    var wio = new IntersectionObserver(function (es) { es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('cj-on'); wio.unobserve(en.target); } }); }, { threshold: .15 });
    $$('.cj-w', d).forEach(function (e) { wio.observe(e); });
    function wordhl() {
      wp.forEach(function (p) {
        var r = p.getBoundingClientRect(), vh = window.innerHeight, pr = Math.max(0, Math.min(1, (vh * .85 - r.top) / (vh * .55)));
        var sp = p.children, n = Math.round(pr * sp.length);
        for (var k = 0; k < sp.length; k++) sp[k].classList.toggle('on', k < n);
      });
    }
    kaydir();
  }
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', basla); else basla();
})();
