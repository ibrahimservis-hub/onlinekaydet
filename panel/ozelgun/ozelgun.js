/* OnlineKaydet özel günler: bayramda logonun yanında dalgalanan bayrak, 10 Kasım / millî yasta gri logo + siyah fular.
   Kullanım: <script src="/api/public/ozelgun.js" data-k="site|panel|musteri" data-logo="css seçici" data-yer="rozet yeri" defer></script>
   Önizleme: sayfa adresine ?ozelgun=29ekim (23nisan, 19mayis, 15temmuz, 30agustos, 10kasim, yas) ekleyin. */
(function () {
  if (window.__ozelgun) return; window.__ozelgun = 1;
  var S = document.currentScript || {}, D = S.dataset || {}, K = D.k || 'site';
  var B = (S.src || '/api/public/ozelgun.js').replace(/ozelgun\.js.*$/, '');
  var q = ''; try { q = new URLSearchParams(location.search).get('ozelgun') || '' } catch (e) {}
  var AZ = false; try { AZ = matchMedia('(prefers-reduced-motion: reduce)').matches } catch (e) {}
  function hazir(f) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', f); else f() }
  window.okEfekt = efekt;
  (window.__okEfektQ || []).forEach(function (x) { hazir(function () { efekt(x) }) }); window.__okEfektQ = [];
  if (!window.fetch) return;
  fetch(B + 'ozel-gun?k=' + K + (q ? '&onizle=' + encodeURIComponent(q) : ''), { credentials: 'omit' })
    .then(function (r) { return r.ok ? r.json() : null })
    .then(function (j) { if (j && j.aktif) hazir(function () { try { kur(j.aktif) } catch (e) {} }) })
    .catch(function () {});

  // sayfa efekti: kar (yavaş yağış, 25 sn), konfeti (bir kez), kalp (uçuşan kalpler, 12 sn). Hareket azaltma açıksa çalışmaz.
  var fxOn = 0;
  function efekt(ad) {
    if (AZ || fxOn || ['kar', 'konfeti', 'kalp'].indexOf(ad) < 0 || !document.body) return; fxOn = 1; css();
    var c = document.createElement('canvas'); c.className = 'og-fx'; c.setAttribute('aria-hidden', 'true'); document.body.appendChild(c);
    var g = c.getContext('2d'), dpr = Math.min(window.devicePixelRatio || 1, 2), W, H, P = [], t0 = performance.now(), son = 0;
    var SURE = ad === 'kar' ? 25000 : ad === 'kalp' ? 12000 : 6000, RENK = ['#f27a1a', '#00265b', '#d60a17', '#ffc83d', '#2bb673', '#6c5ce7'];
    function boy() { W = innerWidth; H = innerHeight; c.width = W * dpr; c.height = H * dpr; c.style.width = W + 'px'; c.style.height = H + 'px' }
    boy(); addEventListener('resize', boy);
    function yeni(ilk) {
      var r = Math.random;
      if (ad === 'kar') return { x: r() * W, y: ilk ? r() * H : -10, r: 1.2 + r() * 2.6, vy: 0.35 + r() * 0.8, vx: 0, f: r() * 6.28, a: 0.55 + r() * 0.4 };
      if (ad === 'kalp') return { x: r() * W, y: H + 20 + (ilk ? r() * H * 0.5 : 0), r: 7 + r() * 9, vy: -(0.6 + r() * 0.9), vx: 0, f: r() * 6.28, a: 0.5 + r() * 0.35 };
      var aci = -Math.PI / 2 + (r() - 0.5) * 1.6, hiz = 7 + r() * 8, sol = r() < 0.5;
      return { x: sol ? W * 0.15 : W * 0.85, y: H * 0.95, vx: Math.cos(aci) * hiz + (sol ? 2 : -2), vy: Math.sin(aci) * hiz, w: 5 + r() * 6, h: 3 + r() * 4, d: r() * 6.28, dv: (r() - 0.5) * 0.3, k: RENK[(r() * RENK.length) | 0], a: 1 };
    }
    var N = ad === 'kar' ? Math.min(120, Math.round(W / 12)) : ad === 'kalp' ? Math.min(26, Math.round(W / 50)) : Math.min(160, Math.round(W / 8));
    for (var i = 0; i < N; i++) P.push(yeni(true));
    function kalp(x, y, r) { g.beginPath(); g.moveTo(x, y + r * 0.3); g.bezierCurveTo(x, y - r * 0.3, x - r, y - r * 0.3, x - r, y + r * 0.25); g.bezierCurveTo(x - r, y + r * 0.75, x, y + r, x, y + r * 1.25); g.bezierCurveTo(x, y + r, x + r, y + r * 0.75, x + r, y + r * 0.25); g.bezierCurveTo(x + r, y - r * 0.3, x, y - r * 0.3, x, y + r * 0.3); g.fill() }
    function kare(now) {
      var gecen = now - t0, sn = gecen > SURE ? Math.max(0, 1 - (gecen - SURE) / 2500) : 1;
      if (sn <= 0 || !c.isConnected) { c.remove(); removeEventListener('resize', boy); return }
      requestAnimationFrame(kare); if (document.hidden || now - son < 30) return; son = now;
      g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
      for (var i = 0; i < P.length; i++) {
        var p = P[i];
        if (ad === 'kar') { p.f += 0.02; p.x += Math.sin(p.f) * 0.4; p.y += p.vy; if (p.y > H + 10) { if (gecen < SURE) P[i] = yeni(false); continue }
          g.globalAlpha = p.a * sn; g.fillStyle = '#fff'; g.shadowColor = 'rgba(0,38,91,.35)'; g.shadowBlur = 2; g.beginPath(); g.arc(p.x, p.y, p.r, 0, 6.29); g.fill() }
        else if (ad === 'kalp') { p.f += 0.025; p.x += Math.sin(p.f) * 0.6; p.y += p.vy; if (p.y < -30) { if (gecen < SURE) P[i] = yeni(false); continue }
          g.globalAlpha = p.a * sn; g.shadowBlur = 0; g.fillStyle = i % 3 ? '#e8435a' : '#f27a1a'; kalp(p.x, p.y, p.r) }
        else { p.vy += 0.22; p.vx *= 0.985; p.vy *= 0.985; p.x += p.vx; p.y += p.vy; p.d += p.dv; if (p.y > H + 20) continue;
          g.globalAlpha = sn; g.shadowBlur = 0; g.save(); g.translate(p.x, p.y); g.rotate(p.d); g.fillStyle = p.k; g.fillRect(-p.w / 2, -p.h / 2 * Math.abs(Math.cos(p.d * 2)), p.w, p.h * Math.abs(Math.cos(p.d * 2)) + 0.5); g.restore() }
      }
      g.globalAlpha = 1;
    }
    requestAnimationFrame(kare);
  }

  function css() {
    if (document.getElementById('og-css')) return;
    var s = document.createElement('style'); s.id = 'og-css';
    s.textContent =
      '.og-w{position:relative;display:inline-block;vertical-align:middle;max-width:100%}.og-w.og-i{line-height:0}.og-w{flex:none}.og-sk .og-a{display:none}@media (min-width:1500px){.og-sk .og-a{display:block}}' +
      '.og-y{filter:grayscale(1) contrast(1.05)!important}' +
      '.og-f{position:absolute;pointer-events:none;z-index:3;background:linear-gradient(to bottom right,transparent 39.5%,#a3a3aa 39.5%,#a3a3aa 40.6%,#0e0e10 40.6%,#0e0e10 47.5%,#55555c 47.5%,#55555c 49%,#0e0e10 49%,#0e0e10 58%,#a3a3aa 58%,#a3a3aa 59.1%,transparent 59.1%)}' +
      '.og-b{display:inline-flex;align-items:center;gap:9px;margin-left:14px;padding-left:14px;border-left:1px solid rgba(128,128,128,.28);vertical-align:middle;line-height:1.15;white-space:nowrap;flex:none;text-decoration:none}' +
      '.og-b canvas{display:block;flex:none}.og-k{height:26px;width:auto;display:block;flex:none}' +
      '.og-bl{position:relative;width:0;height:30px;flex:none}.og-bl img{position:absolute;left:-14px;top:-14px;width:22px;height:22px;animation:og-fl 3s ease-in-out infinite}' +
      '.og-t{display:flex;flex-direction:column;gap:2px;font-family:inherit}.og-u{font-weight:800;font-size:15px;color:#d60a17;letter-spacing:-.01em}.og-yas .og-u{color:inherit}' +
      '.og-a{font-size:12px;font-weight:500;opacity:.68;color:inherit}' +
      '.og-s{position:absolute;left:0;right:0;bottom:0;height:3px;pointer-events:none;z-index:6}' +
      '.og-s.bay{background:linear-gradient(90deg,#d60a17 0,#d60a17 42%,#ffd4d7 50%,#d60a17 58%,#d60a17 100%);background-size:300% 100%;animation:og-sh 3.4s linear infinite}' +
      '.og-s.yas{background:#141416}' +
      '@keyframes og-sh{from{background-position:150% 0}to{background-position:-50% 0}}' +
      '@keyframes og-fl{0%,100%{transform:translateY(0) rotate(-4deg)}50%{transform:translateY(-4px) rotate(5deg)}}' +
      '.og-dk .og-a{color:rgba(255,255,255,.78)}.og-dk.og-yas .og-u{color:#fff}.og-dk .og-k{filter:invert(1) brightness(.9)}.og-dk{border-left-color:rgba(255,255,255,.22)}' +
      '@media (max-width:1100px){.og-a{display:none}}' +
      '@media (max-width:600px){.og-t{display:none}.og-b{margin-left:8px;padding-left:8px;gap:6px}}' +
      '.og-dar .og-t{display:none}.og-b.og-dar:not(.og-an){margin-left:8px;padding-left:8px}.og-b.og-yok{display:none}' +
      '.og-b.og-an{margin:0 2px 0 0;padding:0 12px 0 0;border-left:0;border-right:1px solid rgba(255,255,255,.22);gap:7px}.og-an .og-u{font-size:13.5px}.og-an .og-a{display:none!important}.og-dk:not(.og-yas):not(.og-oz) .og-u{color:#ff7a7a}' +
      '.og-e{height:30px;width:30px;display:block;flex:none;animation:og-fl 3.2s ease-in-out infinite}.og-oz .og-u{color:inherit}.og-dk.og-oz .og-u{color:#fff}' +
      '.og-s.oz{background:linear-gradient(90deg,transparent,currentColor,transparent);opacity:.25}' +
      '.og-fx{position:fixed;inset:0;pointer-events:none;z-index:2147483000}' +
      '@media (max-width:600px){.og-e{height:24px;width:24px}}' +
      '@media (prefers-reduced-motion:reduce){.og-s.bay,.og-bl img,.og-e{animation:none}}';
    document.head.appendChild(s);
  }

  function gorunur(el) { var r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 }
  function logolar() {
    if (D.logo) { var dl = Array.prototype.slice.call(document.querySelectorAll(D.logo)); if (dl.length) return dl }
    var sec = ['.uw-logo img', 'header .logo img', 'header [class*="logo"] img', 'nav [class*="logo"] img', '.navbar-brand img', '[class*="logo"] img',
      'header a.lg', 'header a[class*="brand"]', 'header a[href="#top"]', 'header a[href="/"]', 'header a[href="./"]', 'header a[href="index.html"]', 'header img', 'header .logo', 'header [class*="logo"]', '.navbar-brand', '[class*="brand"]'];
    for (var i = 0; i < sec.length; i++) {
      var l = document.querySelectorAll(sec[i]);
      for (var j = 0; j < l.length; j++) { var r = l[j].getBoundingClientRect(); if (r.width > 8 && r.height > 8 && r.top < 220) return [l[j]] }
    }
    return [];
  }

  function bayrakCiz(yas, boy) {
    var dpr = Math.min(window.devicePixelRatio || 1, 2.5), fh = yas ? Math.round(boy * 0.62) : boy;
    var fw = Math.round(fh * 256 / 190), direk = yas ? 4 : 0, pad = Math.round(fh * 0.12);
    var W = direk + fw + 2, H = yas ? Math.round(boy * 1.25) : fh + 2 * pad, top = yas ? Math.round(H * 0.42) : pad;
    var c = document.createElement('canvas'); c.width = W * dpr; c.height = H * dpr; c.style.width = W + 'px'; c.style.height = H + 'px';
    c.setAttribute('aria-hidden', 'true');
    var g = c.getContext('2d'), im = new Image(), t0 = performance.now(), son = 0, per = yas ? 4200 : 2200;
    im.src = B + 'ozelgun/bayrak.webp';
    function ciz(now) {
      var ph = AZ ? 0.6 : ((now - t0) % per) / per * Math.PI * 2;
      g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
      if (yas) { g.fillStyle = '#7c8088'; g.fillRect(0, 1, 2.5, H - 1); g.beginPath(); g.arc(1.25, 2, 2.2, 0, 7); g.fill() }
      var n = Math.max(24, Math.round(fw * dpr / 2)), sw = im.naturalWidth, sh = im.naturalHeight, prev = null;
      for (var i = 0; i < n; i++) {
        var u = i / n, dx = direk + u * fw, dw = fw / n + 0.6, amp = (0.02 + 0.06 * u) * fh * (yas ? 0.7 : 1);
        var y = amp * (Math.sin(2 * Math.PI * 1.2 * u - ph) + 0.3 * Math.sin(2 * Math.PI * 2.4 * u - 2 * ph));
        g.drawImage(im, u * sw, 0, sw / n + 0.5, sh, dx, top + y, dw, fh);
        if (prev !== null) {
          var sl = (y - prev) * n / fw, a = Math.max(-1, Math.min(1, -sl * 6)) * 0.14;
          g.save(); g.globalCompositeOperation = 'source-atop'; g.fillStyle = a > 0 ? 'rgba(255,255,255,' + a + ')' : 'rgba(0,0,0,' + (-a) + ')';
          g.fillRect(dx, top + y, dw, fh); g.restore();
        }
        prev = y;
      }
    }
    function dongu(now) {
      if (!document.hidden && now - son > 33) { son = now; ciz(now) }
      if (!AZ) requestAnimationFrame(dongu);
    }
    im.onload = function () { ciz(performance.now()); if (!AZ) requestAnimationFrame(dongu) };
    return c;
  }

  function koyu(el) {
    for (var n = el; n && n.nodeType === 1; n = n.parentElement) {
      var c = getComputedStyle(n).backgroundColor, m = c && c.match(/rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?/);
      if (m && (m[4] === undefined || +m[4] > 0.5)) return (0.299 * m[1] + 0.587 * m[2] + 0.114 * m[3]) < 120;
      var bi = getComputedStyle(n).backgroundImage; if (bi && bi !== 'none' && /gradient/.test(bi)) { var r = bi.match(/rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)/); if (r) return (0.299 * r[1] + 0.587 * r[2] + 0.114 * r[3]) < 120 }
    }
    return false;
  }
  function kur(a) {
    css();
    var yas = a.tip === 'yas', L = logolar();
    if (!L.length) return;
    // logolar: yas günlerinde gri + fular
    L.forEach(function (el) {
      if (el.closest && el.closest('.og-w')) return;
      if (!yas) return;
      var w = document.createElement('span'); w.className = 'og-w' + (el.tagName === 'IMG' ? ' og-i' : '');
      el.parentNode.insertBefore(w, el); w.appendChild(el); el.classList.add('og-y');
      var f = document.createElement('span'); f.className = 'og-f'; f.setAttribute('aria-hidden', 'true'); w.appendChild(f);
      function boyut() { if (!el.offsetWidth) { f.style.display = 'none'; return } f.style.display = ''; var h = el.getBoundingClientRect().height || el.offsetHeight || 30, s = Math.round(h * 0.62);
        f.style.width = s + 'px'; f.style.height = s + 'px'; f.style.left = Math.round(-h * 0.08) + 'px'; f.style.top = Math.round(-h * 0.12) + 'px' }
      boyut(); if (el.tagName === 'IMG' && !el.complete) el.addEventListener('load', boyut); window.addEventListener('resize', boyut);
    });
    // rozet: bayrak (+ balon / kurdele) ve yazı
    var ilk = L.filter(gorunur)[0] || L[0], mob = window.innerWidth < 600;
    var b = document.createElement('span'); b.className = 'og-b' + (yas ? ' og-yas' : '') + (K === 'site' ? ' og-sk' : '');
    b.setAttribute('role', 'img'); b.setAttribute('aria-label', (a.ust || '') + (a.alt ? ' — ' + a.alt : ''));
    var oz = a.tip === 'ozel';
    if (oz) b.classList.add('og-oz');
    if (!oz || a.ek === 'bayrak') b.appendChild(bayrakCiz(yas, mob ? 22 : 28));
    if (oz && a.ek && a.ek !== 'bayrak') { var ei = document.createElement('img'); ei.className = 'og-e'; ei.alt = ''; ei.src = B + 'ozelgun/' + a.ek + '.webp'; b.appendChild(ei) }
    if (a.ek === 'balon' && !oz) { var bl = document.createElement('span'); bl.className = 'og-bl'; bl.innerHTML = '<img alt="" src="' + B + 'ozelgun/balon.webp">'; b.appendChild(bl) }
    if (yas) { var k = document.createElement('img'); k.className = 'og-k'; k.alt = ''; k.src = B + 'ozelgun/kurdele.webp'; b.appendChild(k) }
    var t = document.createElement('span'); t.className = 'og-t';
    if (a.ust) { var u = document.createElement('span'); u.className = 'og-u'; u.textContent = a.ust; t.appendChild(u) }
    if (a.alt) { var al = document.createElement('span'); al.className = 'og-a'; al.textContent = a.alt; t.appendChild(al) }
    if (a.ust || a.alt) b.appendChild(t);
    var yer = D.yer && document.querySelector(D.yer);
    if (yer) {
      var ic = L.filter(function (x) { return yer.contains(x) })[0];
      var ref = ic ? (ic.closest('.og-w') || ic) : null;
      if (ref && ref.parentNode === yer) yer.insertBefore(b, ref.nextSibling); else yer.insertBefore(b, yer.firstChild);
    } else {
      var hedef = ilk.closest('.og-w') || ilk, ap = hedef.closest('a');
      if (ap && ap !== hedef && ap.contains(hedef)) hedef = ap;
      hedef.style.flexShrink = '0'; if (ilk.tagName === 'IMG') ilk.style.flexShrink = '0';
      hedef.parentNode.insertBefore(b, hedef.nextSibling);
      // logo sağ boşluğu "auto" ise (telefon menüsü) boşluk rozete geçer, rozet logonun yanında kalır
      var kay = function () { hedef.style.marginRight = ''; b.style.marginRight = ''; if (parseFloat(getComputedStyle(hedef).marginRight) > 30) { hedef.style.marginRight = '0'; b.style.marginRight = 'auto' } };
      kay(); window.addEventListener('resize', kay);
    }
    if (koyu(b.parentNode)) b.classList.add('og-dk');
    // üst menü taşarsa önce yazı gizlenir, yine taşarsa yalnız ince şerit kalır
    // üst menüde yer yoksa önce yazı gizlenir; yine sığmazsa rozet üstteki duyuru şeridine
    // (sağdaki bağlantıların başına) taşınır; o da yoksa yalnız ince şerit kalır.
    var evP = b.parentNode, evS = b.nextSibling;
    var yedek = document.querySelector(D.yedek || '.uw-ann-r');
    var tasar = function (p) {
      // açılır menüler gibi konumlandırılmış öğeler sayılmaz; satırdaki öğeler alanın sağına ya da ekran dışına taşıyor mu
      var pr = p.getBoundingClientRect(), lim = Math.min(pr.right - (parseFloat(getComputedStyle(p).paddingRight) || 0), document.documentElement.clientWidth);
      var en = 0;
      for (var i = 0; i < p.children.length; i++) {
        var c = p.children[i], cs = getComputedStyle(c);
        if (c === b || cs.position === 'absolute' || cs.position === 'fixed' || cs.display === 'none') continue;
        en = Math.max(en, c.getBoundingClientRect().right);
      }
      return { en: en, lim: lim };
    };
    var taban = null;
    var sig = function () {
      b.classList.remove('og-dar', 'og-yok', 'og-an');
      if (b.parentNode !== evP) evP.insertBefore(b, evS && evS.parentNode === evP ? evS : null);
      b.classList.toggle('og-dk', koyu(evP));
      // rozet yokken satırın sağ kenarı (menü zaten iç boşluğa taşıyorsa onu esas al)
      b.style.display = 'none'; var t0 = tasar(evP); b.style.display = '';
      var izin = Math.max(t0.lim, t0.en) + 1;
      var tas = function () { return tasar(evP).en > izin };
      if (!tas()) return;
      b.classList.add('og-dar'); if (!tas()) return;
      if (yedek && yedek.offsetWidth > 0) {
        // şeritteki diğer öğelerin genişliği; rozet onları sıkıştırırsa yazı gizlenir, yalnız bayrak kalır
        // şeritteki diğer grupların iç öğeleri daralıyor ya da alt satıra kayıyorsa sıkışmış sayılır
        var kom = function () { var o = [], k = yedek.parentNode.children; for (var i = 0; i < k.length; i++) { if (k[i] === yedek) continue; o.push(-k[i].getBoundingClientRect().height); for (var j = 0; j < k[i].children.length; j++) { var r = k[i].children[j].getBoundingClientRect(); o.push(r.width, -r.height) } } return o };
        var w0 = kom(), sik = function () { var w = kom(); for (var i = 0; i < w0.length; i++) if (w[i] < w0[i] - 1) return true; return false };
        b.classList.remove('og-dar'); b.classList.add('og-an');
        yedek.insertBefore(b, yedek.firstChild);
        b.classList.toggle('og-dk', koyu(yedek));
        if (sik()) { b.classList.add('og-dar'); if (sik()) b.classList.add('og-yok') }
        return;
      }
      b.classList.add('og-yok');
    };
    sig(); window.addEventListener('resize', sig); if (document.fonts && document.fonts.ready) document.fonts.ready.then(sig);
    if (a.efekt) efekt(a.efekt);
    // üst menünün altında ince şerit (kırmızı + kayan ışık / siyah)
    var hs = (D.serit && document.querySelector(D.serit)) || (yer && yer.closest('header')) || ilk.closest('header') || ilk.closest('nav');
    if (hs && hs.getBoundingClientRect().height < 170 && !hs.querySelector('.og-s')) {
      if (getComputedStyle(hs).position === 'static') hs.style.position = 'relative';
      var s = document.createElement('div'); s.className = 'og-s ' + (yas ? 'yas' : (oz && a.ek !== 'bayrak') ? 'oz' : 'bay'); s.setAttribute('aria-hidden', 'true'); hs.appendChild(s);
    }
  }
})();
