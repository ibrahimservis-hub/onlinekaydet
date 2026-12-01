/* Ücretsiz hesap sayfası (demo.html): ana sayfadaki "Ücretsiz sitenizi açın" düğmesinden ?tanit=1 ile gelinince
   tanıtım videosu büyük bir katmanda otomatik oynar. Video bitince, X'e basınca, Esc'e ya da dışarı tıklanınca kapanır. */
(function () {
  var url = new URL(location.href);
  if (url.searchParams.get('tanit') !== '1') return;
  url.searchParams.delete('tanit');
  history.replaceState(null, '', url.pathname + (url.search || '') + url.hash);

  var dikey = window.matchMedia && window.matchMedia('(max-width: 600px)').matches;
  var kutu = document.createElement('div');
  kutu.className = 'va-kap';
  kutu.setAttribute('role', 'dialog');
  kutu.setAttribute('aria-modal', 'true');
  kutu.setAttribute('aria-label', 'OnlineKaydet nasıl çalışır');
  kutu.innerHTML = '<div class="va-kutu"><button type="button" class="va-x" aria-label="Kapat">×</button>' +
    '<video playsinline preload="auto" poster="' + (dikey ? '/v9/img/vid/nasil-calisir-dikey.webp' : '/v9/img/vid/nasil-calisir.webp') + '"' + (dikey ? ' class="va-dik"' : '') + '></video></div>';
  document.body.appendChild(kutu);
  document.documentElement.style.overflow = 'hidden';

  var v = kutu.querySelector('video');
  v.src = dikey ? '/v9/img/vid/nasil-calisir-dikey.mp4' : '/v9/img/vid/nasil-calisir.mp4';
  var kapandi = false;
  function kapat() {
    if (kapandi) return;
    kapandi = true;
    document.removeEventListener('keydown', esc);
    try { v.pause(); } catch (e) {}
    kutu.remove();
    document.documentElement.style.overflow = '';
  }
  function esc(e) { if (e.key === 'Escape') kapat(); }
  v.addEventListener('ended', kapat);
  v.addEventListener('error', kapat);
  kutu.querySelector('.va-x').addEventListener('click', kapat);
  kutu.addEventListener('click', function (e) { if (e.target === kutu) kapat(); });
  document.addEventListener('keydown', esc);

  var p = v.play();
  if (p && typeof p.catch === 'function') {
    p.catch(function () { v.muted = true; v.play().catch(kapat); });
  }
  kutu.querySelector('.va-x').focus();
})();
