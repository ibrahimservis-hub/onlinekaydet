/* QR kod, barkod ve WhatsApp bağlantısı oluşturucu: tamamen tarayıcıda çalışır. */
(function () {
  var $ = function (s) { return document.querySelector(s); };
  function indirSvg(svg, ad) { var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([svg], { type: 'image/svg+xml' })); a.download = ad + '.svg'; document.body.appendChild(a); a.click(); a.remove(); }
  function indirPng(svg, ad, olcek) {
    var img = new Image(); img.onload = function () {
      var c = document.createElement('canvas'); c.width = img.width * olcek; c.height = img.height * olcek;
      var x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(img, 0, 0, c.width, c.height);
      var a = document.createElement('a'); a.href = c.toDataURL('image/png'); a.download = ad + '.png'; document.body.appendChild(a); a.click(); a.remove();
    }; img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
  }
  var waNo = function (t) { var d = String(t || '').replace(/\D/g, ''); if (d.indexOf('0') === 0) d = '9' + d; if (d.length === 10) d = '90' + d; return d; };

  // ---- QR ----
  var fq = $('#qr-form');
  if (fq && window.qrcode) {
    var son = '', disa = '';
    var veri = function () {
      var t = fq.tur.value;
      document.querySelectorAll('[data-qr]').forEach(function (e) { e.hidden = e.getAttribute('data-qr').split(' ').indexOf(t) < 0; });
      if (t === 'url' || t === 'metin') return fq.metin.value.trim();
      if (t === 'tel') return fq.tel.value.trim() ? 'tel:' + fq.tel.value.replace(/[^\d+]/g, '') : '';
      if (t === 'wa') return fq.tel.value.trim() ? 'https://wa.me/' + waNo(fq.tel.value) + (fq.mesaj.value ? '?text=' + encodeURIComponent(fq.mesaj.value) : '') : '';
      if (t === 'wifi') { var e = function (s) { return String(s).replace(/([\;,:"])/g, '\\$1'); }; return fq.ssid.value ? 'WIFI:T:' + fq.sifreleme.value + ';S:' + e(fq.ssid.value) + ';P:' + e(fq.sifre.value) + ';;' : ''; }
      if (t === 'eposta') return fq.metin.value.trim() ? 'mailto:' + fq.metin.value.trim() : '';
      return '';
    };
    var ciz = function () {
      var d = veri(), kutu = $('#qr-cikti');
      if (!d) { kutu.innerHTML = '<p class="qr-bos">Bilgiyi girin, kod burada oluşur.</p>'; son = ''; return; }
      qrcode.stringToBytes = qrcode.stringToBytesFuncs['UTF-8'];
      var q = qrcode(0, fq.hata.value); q.addData(d, 'Byte'); q.make();
      disa = q.createSvgTag({ cellSize: 16, margin: 4 }).replace(/fill="black"/g, 'fill="' + fq.renk.value + '"');
      son = q.createSvgTag({ cellSize: 8, margin: 4, scalable: true }).replace('<svg ', '<svg role="img" aria-label="QR kod" ').replace(/fill="black"/g, 'fill="' + fq.renk.value + '"');
      kutu.innerHTML = son;
    };
    fq.addEventListener('input', ciz); fq.addEventListener('change', ciz);
    $('#qr-png').addEventListener('click', function () { if (disa) indirPng(disa, 'qr-kod', 1); });
    $('#qr-svg').addEventListener('click', function () { if (disa) indirSvg(disa, 'qr-kod'); });
    ciz();
  }

  // ---- Barkod ----
  var fb = $('#bk-form');
  if (fb && window.JsBarcode) {
    var cizB = function () {
      var svg = $('#bk-svg'), hata = $('#bk-hata'), d = fb.veri.value.trim();
      hata.textContent = '';
      if (!d) { svg.innerHTML = ''; return; }
      try {
        JsBarcode(svg, d, { format: fb.format.value, displayValue: fb.yazi.checked, height: 90, margin: 12, background: '#ffffff', lineColor: '#000000', valid: function (ok) { if (!ok) hata.textContent = 'Bu değer seçilen barkod türüne uymuyor. ' + ({ EAN13: 'EAN-13 için 12 ya da 13 rakam girin.', EAN8: 'EAN-8 için 7 ya da 8 rakam girin.', UPC: 'UPC için 11 ya da 12 rakam girin.' }[fb.format.value] || ''); } });
      } catch (e) { hata.textContent = 'Bu değer seçilen barkod türüne uymuyor.'; svg.innerHTML = ''; }
    };
    fb.addEventListener('input', cizB); fb.addEventListener('change', cizB);
    var svgMetin = function () { var s = $('#bk-svg'); return s.innerHTML ? new XMLSerializer().serializeToString(s) : ''; };
    $('#bk-png').addEventListener('click', function () { var s = svgMetin(); if (s) indirPng(s, 'barkod-' + fb.veri.value.trim(), 3); });
    $('#bk-svgi').addEventListener('click', function () { var s = svgMetin(); if (s) indirSvg(s, 'barkod-' + fb.veri.value.trim()); });
    cizB();
  }

  // ---- WhatsApp bağlantısı ----
  var fw = $('#wa-form');
  if (fw) {
    var cizW = function () {
      var n = waNo(fw.tel.value), u = n ? 'https://wa.me/' + n + (fw.mesaj.value ? '?text=' + encodeURIComponent(fw.mesaj.value) : '') : '';
      $('#wa-link').value = u; $('#wa-ac').href = u || '#'; $('#wa-ac').toggleAttribute('aria-disabled', !u);
      var html = u ? '<a href="' + u + '" target="_blank" rel="noopener">WhatsApp\'tan yazın</a>' : '';
      $('#wa-html').value = html;
      var k = $('#wa-qr');
      if (u && window.qrcode) { var q = qrcode(0, 'M'); q.addData(u); q.make(); k.innerHTML = q.createSvgTag({ cellSize: 6, margin: 3, scalable: true }); } else k.innerHTML = '';
    };
    fw.addEventListener('input', cizW);
    document.querySelectorAll('[data-kopya]').forEach(function (b) {
      b.addEventListener('click', function () { var i = $('#' + b.getAttribute('data-kopya')); if (!i.value) return; (navigator.clipboard ? navigator.clipboard.writeText(i.value) : Promise.reject()).then(function () { b.textContent = 'Kopyalandı'; setTimeout(function () { b.textContent = 'Kopyala'; }, 1500); }, function () { i.select(); document.execCommand('copy'); }); });
    });
    cizW();
  }
})();
