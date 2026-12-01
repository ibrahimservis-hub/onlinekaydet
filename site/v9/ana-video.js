/* Ana sayfa: "Ücretsiz sitenizi açın" düğmesine tıklayınca küçük bir pencerede tanıtım videosu otomatik oynar.
   Video bitince ya da X'e basılınca pencere kapanır ve başvuru sayfasına geçilir. */
(function () {
  var HEDEF = '/demo.html';
  var CAGRI = 'Ücretsiz sitenizi açın';
  var acik = false;

  function bitir(href) {
    if (href) location.href = href;
  }

  function ac(href) {
    if (acik) return;
    acik = true;
    var kutu = document.createElement('div');
    kutu.className = 'va-wrap';
    kutu.setAttribute('role', 'dialog');
    kutu.setAttribute('aria-label', 'OnlineKaydet nasıl çalışır');
    kutu.innerHTML = '<button type="button" class="va-x" aria-label="Kapat">×</button><video playsinline preload="auto"></video>';
    document.body.appendChild(kutu);

    var v = kutu.querySelector('video');
    var x = kutu.querySelector('.va-x');
    var dikey = window.matchMedia && window.matchMedia('(max-width: 600px)').matches;
    v.src = dikey ? '/v9/img/vid/nasil-calisir-dikey.mp4' : '/v9/img/vid/nasil-calisir.mp4';
    v.poster = dikey ? '/v9/img/vid/nasil-calisir-dikey.webp' : '/v9/img/vid/nasil-calisir.webp';

    var kapandi = false;
    function kapat() {
      if (kapandi) return;
      kapandi = true;
      document.removeEventListener('keydown', esc);
      try { v.pause(); } catch (e) {}
      kutu.remove();
      acik = false;
      bitir(href);
    }
    function esc(e) { if (e.key === 'Escape') kapat(); }

    v.addEventListener('ended', kapat);
    v.addEventListener('error', kapat);
    x.addEventListener('click', kapat);
    document.addEventListener('keydown', esc);

    // Sesli oynatmayı dene; tarayıcı izin vermezse sessiz oynat.
    var p = v.play();
    if (p && typeof p.catch === 'function') {
      p.catch(function () { v.muted = true; v.play().catch(kapat); });
    }
    x.focus();
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    if (a.getAttribute('href') !== HEDEF) return;
    if ((a.textContent || '').trim() !== CAGRI) return;
    if (e.defaultPrevented || e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    ac(HEDEF);
  });
})();
