/* QR menü oluşturucu: menü tarayıcıda hazırlanır, bağlantının # kısmına sıkıştırılarak yazılır, sunucuya gönderilmez. */
(function () {
  var F = document.getElementById('qm-form'); if (!F || !window.QRMenu || !window.qrcode) return;
  var Q = window.QRMenu, $ = function (s) { return document.querySelector(s); }, e = Q.e;
  var ANAHTAR = 'ok_qr_menu_v1', TABAN = /^(localhost|127\.0\.0\.1)$/.test(location.hostname) ? location.origin : 'https://onlinekaydet.com';
  var ORNEK = { ad: 'Lezzet Durağı', alt: 'Kahvaltı · ev yemekleri · tatlı', renk: 'bordo', bolumler: [
    { ad: 'Kahvaltı', urunler: [{ ad: 'Serpme kahvaltı (2 kişilik)', fiyat: '650', not: 'Peynir çeşitleri, zeytin, bal-kaymak, sınırsız çay' }, { ad: 'Menemen', fiyat: '180', not: '' }, { ad: 'Sucuklu yumurta', fiyat: '210', not: '' }] },
    { ad: 'Ana yemekler', urunler: [{ ad: 'Izgara köfte', fiyat: '320', not: 'Pilav ve közlenmiş biber ile' }, { ad: 'Tavuk şiş', fiyat: '290', not: '' }] },
    { ad: 'İçecekler', urunler: [{ ad: 'Çay', fiyat: '25', not: '' }, { ad: 'Türk kahvesi', fiyat: '70', not: '' }, { ad: 'Ayran', fiyat: '40', not: '' }] }] };
  var m; try { m = JSON.parse(localStorage.getItem(ANAHTAR) || 'null'); } catch (x) { m = null; }
  if (!m || !m.bolumler) m = JSON.parse(JSON.stringify(ORNEK));
  var B = document.createElement('div'); B.id = 'sf-baski'; document.body.appendChild(B);
  var baski = '', link = '', svgBuyuk = '', svgKucuk = '', zaman = 0;
  window.addEventListener('beforeprint', function () { B.innerHTML = baski || kartlar(); });

  function kaydet() { try { localStorage.setItem(ANAHTAR, JSON.stringify(m)); } catch (x) {} }
  function editor() {
    var h = '';
    m.bolumler.forEach(function (b, i) {
      h += '<div class="qmd-b"><div class="qmd-bh"><input aria-label="Bölüm adı" data-b="' + i + '" data-k="ad" value="' + e(b.ad) + '" placeholder="Bölüm adı, örn. Tatlılar" maxlength="40"><button type="button" class="sf-sil" data-sil-b="' + i + '" aria-label="Bölümü sil">×</button></div>';
      b.urunler.forEach(function (u, j) {
        h += '<div class="qmd-u"><input aria-label="Ürün adı" data-b="' + i + '" data-u="' + j + '" data-k="ad" value="' + e(u.ad) + '" placeholder="Ürün adı" maxlength="60"><input aria-label="Fiyat" data-b="' + i + '" data-u="' + j + '" data-k="fiyat" value="' + e(u.fiyat) + '" placeholder="Fiyat" inputmode="decimal" maxlength="12"><button type="button" class="sf-sil" data-sil-u="' + i + '.' + j + '" aria-label="Ürünü sil">×</button></div>' +
          '<div class="qmd-n"><input aria-label="Açıklama" data-b="' + i + '" data-u="' + j + '" data-k="not" value="' + e(u.not) + '" placeholder="Kısa açıklama (isteğe bağlı)" maxlength="90"></div>';
      });
      h += '<button type="button" class="sf-k" data-ekle-u="' + i + '">+ Ürün ekle</button></div>';
    });
    $('#qm-bolumler').innerHTML = h;
  }
  function genel() {
    m.ad = F.ad.value; m.alt = F.alt.value; m.renk = F.renk.value;
    var tur = F.tur.value;
    document.querySelectorAll('[data-qm]').forEach(function (x) { x.hidden = x.getAttribute('data-qm') !== tur; });
  }
  function qrSvg(veri) {
    qrcode.stringToBytes = qrcode.stringToBytesFuncs['UTF-8'];
    var q; try { q = qrcode(0, 'M'); q.addData(veri, 'Byte'); q.make(); } catch (x) { q = qrcode(0, 'L'); q.addData(veri, 'Byte'); q.make(); }
    return q;
  }
  function guncelle() {
    genel(); kaydet();
    var tur = F.tur.value, z = ++zaman;
    $('#qm-onizle').innerHTML = tur === 'olustur' ? Q.ciz(m) : '<div class="qm"><header class="qm-h" style="background:#111522"><h1>' + e(F.ad.value || 'Menü') + '</h1><p>Kare okutulunca menü bağlantınız açılır</p></header><p class="qm-bos">' + e(F.url.value || 'Menü bağlantınızı girin') + '</p></div>';
    var p = tur === 'olustur' ? Q.kodla(m).then(function (k) { return TABAN + '/m.html#' + k; }) : Promise.resolve(/^https?:\/\/\S+\.\S+/.test(F.url.value.trim()) ? F.url.value.trim() : '');
    p.then(function (l) {
      if (z !== zaman) return;
      link = l; var d = $('#qm-durum');
      if (!l) { $('#qm-kod').innerHTML = ''; $('#qm-bag').textContent = ''; d.className = 'qm-durum u'; d.textContent = tur === 'olustur' ? 'Menüye en az bir ürün ekleyin.' : 'Menü bağlantınızı http:// ya da https:// ile başlayarak yazın.'; svgBuyuk = svgKucuk = ''; return; }
      var q; try { q = qrSvg(l); } catch (x) { $('#qm-kod').innerHTML = ''; d.className = 'qm-durum u'; d.textContent = 'Menü bir karekoda sığmayacak kadar uzun. Açıklamaları kısaltın ya da bazı ürünleri çıkarın.'; svgBuyuk = svgKucuk = ''; return; }
      var n = q.getModuleCount(), surum = (n - 17) / 4;
      svgKucuk = q.createSvgTag({ cellSize: 4, margin: 4, scalable: true }).replace('<svg ', '<svg role="img" aria-label="Menü karekodu" ');
      svgBuyuk = q.createSvgTag({ cellSize: 12, margin: 4 });
      $('#qm-kod').innerHTML = svgKucuk; $('#qm-bag').textContent = l;
      var cm = Math.max(3, Math.ceil((n + 8) * 0.045));
      if (surum > 22) { d.className = 'qm-durum u'; d.textContent = 'Kod çok yoğun (' + l.length + ' karakter). En az ' + cm + ' cm basın; açıklamaları kısaltmak okumayı kolaylaştırır.'; }
      else { d.className = 'qm-durum i'; d.textContent = 'Kod hazır. Masada en az ' + cm + ' cm basın ve basmadan önce telefonla okutup deneyin.'; }
    });
  }
  F.addEventListener('input', function (ev) {
    var t = ev.target;
    if (t.hasAttribute('data-b')) { var b = m.bolumler[+t.getAttribute('data-b')]; if (t.hasAttribute('data-u')) b.urunler[+t.getAttribute('data-u')][t.getAttribute('data-k')] = t.value; else b.ad = t.value; }
    guncelle();
  });
  F.addEventListener('change', guncelle);
  F.addEventListener('click', function (ev) {
    var t = ev.target.closest('button'); if (!t) return;
    if (t.hasAttribute('data-ekle-u')) { m.bolumler[+t.getAttribute('data-ekle-u')].urunler.push({ ad: '', fiyat: '', not: '' }); editor(); guncelle(); var x = t.parentNode.querySelectorAll('.qmd-u input[data-k="ad"]'); if (x.length) x[x.length - 1].focus(); }
    else if (t.hasAttribute('data-sil-b')) { m.bolumler.splice(+t.getAttribute('data-sil-b'), 1); editor(); guncelle(); }
    else if (t.hasAttribute('data-sil-u')) { var a = t.getAttribute('data-sil-u').split('.'); m.bolumler[+a[0]].urunler.splice(+a[1], 1); editor(); guncelle(); }
    else if (t.id === 'qm-bolum-ekle') { m.bolumler.push({ ad: '', urunler: [{ ad: '', fiyat: '', not: '' }] }); editor(); guncelle(); }
    else if (t.id === 'qm-temizle') { m.bolumler = [{ ad: '', urunler: [{ ad: '', fiyat: '', not: '' }] }]; editor(); guncelle(); }
    else if (t.id === 'qm-yukle') {
      var v = F.yukle.value.trim(), i = v.indexOf('#'); var msj = $('#qm-yukle-not');
      if (i < 0) { msj.textContent = 'Bağlantıda menü bilgisi bulunamadı.'; return; }
      Q.coz(v.slice(i)).then(function (y) { m = { ad: y.ad, alt: y.alt, renk: y.renk, bolumler: y.bolumler.length ? y.bolumler : [{ ad: '', urunler: [] }] }; doldur(); editor(); guncelle(); msj.textContent = 'Menü yüklendi, düzenleyebilirsiniz.'; F.tur.value = 'olustur'; }, function () { msj.textContent = 'Bu bağlantı okunamadı.'; });
    }
  });
  function doldur() { F.ad.value = m.ad || ''; F.alt.value = m.alt || ''; F.renk.value = m.renk || 'bordo'; }
  function indir(veri, ad, tip) { var a = document.createElement('a'); a.href = typeof veri === 'string' && veri.indexOf('data:') === 0 ? veri : URL.createObjectURL(new Blob([veri], { type: tip })); a.download = ad; document.body.appendChild(a); a.click(); a.remove(); }
  $('#qm-svg').addEventListener('click', function () { if (svgBuyuk) indir(svgBuyuk, 'qr-menu.svg', 'image/svg+xml'); });
  $('#qm-png').addEventListener('click', function () {
    if (!svgBuyuk) return; var img = new Image();
    img.onload = function () { var c = document.createElement('canvas'); c.width = img.width; c.height = img.height; var x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(img, 0, 0); indir(c.toDataURL('image/png'), 'qr-menu.png'); };
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svgBuyuk);
  });
  $('#qm-kopya').addEventListener('click', function () {
    if (!link) return; var b = this, y = function () { b.textContent = 'Kopyalandı'; setTimeout(function () { b.textContent = 'Bağlantıyı kopyala'; }, 1600); };
    if (navigator.clipboard) navigator.clipboard.writeText(link).then(y, function () {}); else { var t = document.createElement('textarea'); t.value = link; document.body.appendChild(t); t.select(); document.execCommand('copy'); t.remove(); y(); }
  });
  $('#qm-ac').addEventListener('click', function () { if (link) window.open(link, '_blank', 'noopener'); });
  function kartlar() {
    var n = Math.max(0, Math.min(60, parseInt(F.masa.value, 10) || 0)), renk = Q.RENK[m.renk] || '#111', ad = F.ad.value || 'Menü', yazi = F.kart.value || 'Menü için kareyi okutun';
    var liste = [], i;
    if (F.tur.value !== 'olustur' || !n) { for (i = 0; i < 4; i++) liste.push({ no: '', url: link }); }
    else { var hs = link.split('#'); for (i = 1; i <= n; i++) liste.push({ no: i, url: hs[0] + '#t' + i + '.' + hs[1] }); }
    var h = '';
    for (i = 0; i < liste.length; i += 4) {
      h += '<div class="qk-say" style="--qm:' + renk + '">' + liste.slice(i, i + 4).map(function (k) {
        var s = ''; try { s = qrSvg(k.url).createSvgTag({ cellSize: 4, margin: 2, scalable: true }); } catch (x) {}
        return '<div class="qk"><b>' + e(ad) + '</b><strong>Menü</strong><span>' + e(yazi) + '</span>' + s + (k.no ? '<em>Masa ' + k.no + '</em>' : '') + '</div>';
      }).join('') + '</div>';
    }
    return h;
  }
  $('#qm-kart').addEventListener('click', function () { if (!link) return; baski = kartlar(); B.innerHTML = baski; window.print(); });
  $('#qm-a4').addEventListener('click', function () { if (F.tur.value !== 'olustur') return; baski = '<div class="qa4">' + Q.ciz(m) + '</div>'; B.innerHTML = baski; window.print(); });
  window.addEventListener('afterprint', function () { baski = ''; });
  var h0 = location.hash; if (h0.length > 3) { F.yukle.value = location.href; }
  doldur(); editor(); guncelle();
  if (h0.length > 3) $('#qm-yukle').click();
})();
