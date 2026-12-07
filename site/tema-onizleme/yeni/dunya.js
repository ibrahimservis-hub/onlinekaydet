/* Dünya teması davranışları: imza paneli, giriş, kaydırma hareketi. İçerik betiksiz de görünür. */
(function () {
  var d = document, R = d.documentElement;
  function $$(q, r) { return [].slice.call((r || d).querySelectorAll(q)); }
  var az = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function tl(n) { return Math.round(n).toLocaleString('tr-TR') + ' ₺'; }
  var hero = d.querySelector('.h');
  var hin = hero ? $$('form.fm input', hero) : [];
  function yaz(i, v) { var el = hin[i]; if (el) { el.value = v; el.dispatchEvent(new Event('input')); el.animate && !az && el.animate([{ boxShadow: '0 0 0 6px color-mix(in srgb,var(--ac) 35%,transparent)' }, { boxShadow: '0 0 0 0 transparent' }], { duration: 700 }); } }

  /* imza paneli: seçim düğmeleri */
  $$('[data-ch]').forEach(function (g) {
    g.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b || b.disabled || !g.contains(b)) return;
      $$('button', g).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      var into = g.getAttribute('data-into'); if (into !== null && into !== '') yaz(+into, b.getAttribute('data-v') || b.textContent.trim());
      var sh = g.getAttribute('data-show'); if (sh) { var o = d.getElementById(sh); if (o) o.innerHTML = b.getAttribute('data-d') || ''; }
      var wg = g.closest('.wg'); if (wg) { wg.setAttribute('data-' + (g.getAttribute('data-ch') || 'sec'), b.getAttribute('data-v') || ''); hesap(wg); }
    });
  });
  /* panel metin alanları formu doldurur */
  $$('.wg input[data-into]:not([type=range])').forEach(function (i) { i.addEventListener('input', function () { var el = hin[+i.getAttribute('data-into')]; if (el) el.value = i.value; }); });
  /* adımlayıcı */
  $$('.stp').forEach(function (s) {
    var sp = s.querySelector('span'), mn = +s.getAttribute('data-min') || 1, mx = +s.getAttribute('data-max') || 99;
    s.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      var v = Math.min(mx, Math.max(mn, (+sp.textContent) + (+b.getAttribute('data-s'))));
      sp.textContent = v; var into = s.getAttribute('data-into'); if (into) yaz(+into, v + (s.getAttribute('data-u') || ''));
      var wg = s.closest('.wg'); if (wg) hesap(wg);
    });
  });
  /* aralık */
  $$('.wg input[type=range]').forEach(function (r) {
    function f() { var o = r.parentNode.querySelector('[data-rv]'); if (o) o.textContent = (+r.value).toLocaleString('tr-TR') + (r.getAttribute('data-u') || ''); var into = r.getAttribute('data-into'); if (into) yaz(+into, r.value + (r.getAttribute('data-u') || '')); hesap(r.closest('.wg')); }
    r.addEventListener('input', f); f();
  });
  /* hesap: data-calc="taban,birim" ; çarpan seçili düğmenin data-f değeri */
  function hesap(wg) {
    if (!wg) return; var c = wg.querySelector('[data-calc]'); if (!c) return;
    var p = c.getAttribute('data-calc').split(','), taban = +p[0], birim = +p[1] || 0;
    var r = wg.querySelector('input[type=range]'), s = wg.querySelector('.stp span');
    var n = r ? +r.value : (s ? +s.textContent : 1), f = 1;
    $$('[data-ch] button[aria-pressed=true]', wg).forEach(function (b) { f *= (+b.getAttribute('data-f') || 1); });
    c.textContent = tl((taban + birim * n) * f);
  }
  /* fiyatlı gruplarda ilk seçenek seçili başlar */
  $$('.wg [data-ch]').forEach(function (g) { if (g.querySelector('button[data-f]') && !g.querySelector('[aria-pressed=true]')) { var b = g.querySelector('button:not([disabled])'); if (b) b.setAttribute('aria-pressed', 'true'); } });
  $$('.wg').forEach(hesap);
  /* sepete ekle */
  $$('[data-sepet]').forEach(function (b) {
    b.addEventListener('click', function () {
      var wg = b.closest('.wg'), sec = wg && wg.querySelector('[data-ch] button[aria-pressed=true]'), c = wg && wg.querySelector('[data-calc]');
      var ad = b.getAttribute('data-sepet') + (sec ? ' · ' + sec.textContent.trim() : '');
      var fiyat = c ? parseInt(c.textContent.replace(/\D/g, ''), 10) : 0;
      if (window.OK && OK.add) OK.add({ id: 'w-' + ad, n: ad, p: fiyat, img: '' });
    });
  });
  /* nefes çemberi */
  $$('[data-nefes]').forEach(function (e) {
    var t = e.querySelector('b'), adim = [['Nefes al', 4000], ['Tut', 4000], ['Ver', 6000]], i = 0;
    if (az) return;
    (function dongu() { t.textContent = adim[i][0]; e.setAttribute('data-f', i); var s = adim[i][1]; i = (i + 1) % 3; setTimeout(dongu, s); })();
  });
  /* menü gölgesi */
  var top = d.querySelector('.top');
  /* liste satırı: imleci izleyen görsel */
  $$('.k-ledger .card').forEach(function (c) {
    var im = c.querySelector('img'); if (!im) return;
    c.addEventListener('pointermove', function (e) { im.style.setProperty('--cx', (e.clientX + 24) + 'px'); im.style.setProperty('--cy', (e.clientY - 95) + 'px'); });
  });
  if (az) { hero && hero.classList.add('on'); return; }
  R.classList.add('dwjs');
  /* hero girişi */
  if (hero) {
    $$('h1,.lead,form.fm,.row,.wg,.bt', hero).forEach(function (e, i) { if (!e.closest('.wg') || e.classList.contains('wg')) { e.classList.add('ent'); e.style.setProperty('--d', (0.08 + i * 0.1) + 's'); } });
    requestAnimationFrame(function () { requestAnimationFrame(function () { hero.classList.add('on'); $$('.ent', hero).forEach(function (e) { e.classList.add('on'); }); }); });
  }
  /* bölüm belirmesi: başlık ve ilk içerik bloğu, bölüm başına tek hareket */
  var hedef = [];
  $$('main > section:not(.h)').forEach(function (s) {
    var hd = s.querySelector('.hd'); if (hd) hedef.push(hd);
    var blok = s.querySelector('.cards,.zn-g,.st,.gl,.rv,.prg,.cat,.pk,.tm,.zn-ab,.ba,.mp2,.tb');
    if (blok) { blok.style.setProperty('--d', '.12s'); hedef.push(blok); }
  });
  hedef.forEach(function (e) { e.classList.add('rvl'); });
  var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('on'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -10% 0px' });
  hedef.forEach(function (e) { io.observe(e); });
  /* sayaç */
  var sio = new IntersectionObserver(function (es) {
    es.forEach(function (x) {
      if (!x.isIntersecting) return; sio.unobserve(x.target);
      var el = x.target, t = (el.getAttribute('data-n') || el.textContent).trim(), m = /^([\d.]+)(.*)$/.exec(t);
      if (!m || /\//.test(t)) return; var h = parseInt(m[1].replace(/\./g, ''), 10), t0 = null;
      function ad(ts) { if (t0 === null) t0 = ts; var p = Math.min(1, (ts - t0) / 1500); el.textContent = Math.round(h * (1 - Math.pow(1 - p, 4))).toLocaleString('tr-TR') + m[2]; if (p < 1) requestAnimationFrame(ad); else el.textContent = t; }
      requestAnimationFrame(ad);
    });
  }, { threshold: .6 });
  $$('.nm b[data-n]').forEach(function (b) { sio.observe(b); });
  /* kaydırma: menü, hero görüntüsü, adım çizgisi */
  var sts = $$('.s-line .st'), raf = 0;
  function kay() {
    raf = 0; var y = window.pageYOffset, vh = window.innerHeight;
    if (top) top.classList.toggle('sc', y > 20);
    if (hero && y < vh * 1.2) hero.style.setProperty('--hs', (1.06 + y / vh * 0.08).toFixed(3));
    sts.forEach(function (s) { var r = s.getBoundingClientRect(); s.style.setProperty('--pg', Math.max(0, Math.min(1, (vh * .85 - r.top) / (r.height + vh * .35))).toFixed(3)); });
  }
  window.addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(kay); }, { passive: true });
  kay();
  $$('video').forEach(function (v) { var p = v.play && v.play(); if (p && p.catch) p.catch(function () { }); });
})();
