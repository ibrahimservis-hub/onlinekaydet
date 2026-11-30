/* Garanti belgesi oluşturucu: veriler yalnız bu tarayıcıda (localStorage) tutulur, sunucuya gönderilmez. */
(function () {
  var F = document.getElementById('gb-form'), P = document.getElementById('gb-fis');
  if (!F || !P) return;
  var K = 'ok_garanti_v1', logo = '', bos = false;
  var B = document.createElement('div'); B.id = 'sf-baski'; document.body.appendChild(B);
  var bas = function () { B.innerHTML = P.innerHTML; window.print(); };
  window.addEventListener('beforeprint', function () { B.innerHTML = P.innerHTML; });
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var bugun = function () { var d = new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
  var trTarih = function (v) { if (!v) return ''; var p = v.split('-'); return p.length === 3 ? p[2] + '.' + p[1] + '.' + p[0] : v; };
  var belgeNo = function () { return 'GB-' + bugun().replace(/-/g, '') + '-' + Math.floor(100 + Math.random() * 900); };
  // Başlangıç tarihine ay ekler; sonuç yyyy-mm-dd. Geçersizse boş döner.
  var bitisHesapla = function (t, ay) {
    var n = parseInt(ay, 10); if (!t || !n || n < 1) return '';
    var p = t.split('-'); if (p.length !== 3) return '';
    var d = new Date(+p[0], +p[1] - 1 + n, +p[2]);
    return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
  };

  function oku() { var o = {}; F.querySelectorAll('[name]').forEach(function (e) { o[e.name] = e.value; }); o.logo = logo; return o; }
  function kaydet(o) { try { localStorage.setItem(K, JSON.stringify(o)); } catch (e) {} }
  function yukle() {
    var o = null; try { o = JSON.parse(localStorage.getItem(K) || 'null'); } catch (e) {}
    if (o) { F.querySelectorAll('[name]').forEach(function (e) { if (o[e.name] != null) e.value = o[e.name]; }); logo = o.logo || ''; }
    if (!F.belge.value) F.belge.value = belgeNo();
    if (!F.tarih.value) F.tarih.value = bugun();
    if (!F.islemtar.value) F.islemtar.value = F.tarih.value;
  }
  function alan(et, v, uzun) { return '<div class="fs-a' + (uzun ? ' u' : '') + '"><b>' + et + '</b><span>' + (bos ? '' : esc(v).replace(/\n/g, '<br>')) + '</span></div>'; }
  function ciz() {
    var o = oku(); if (!bos) kaydet(o);
    var bit = bitisHesapla(o.islemtar, o.sure);
    var sureYazi = o.sure ? o.sure + ' ay' : '';
    var ust = '<div class="fs-ust"><div class="fs-firma">' + (logo && !bos ? '<img src="' + logo + '" alt="">' : '') +
      '<div><strong>' + esc(o.firma || 'Firma adı') + '</strong><span>' + esc(o.firmaek).replace(/\n/g, '<br>') + '</span></div></div>' +
      '<div class="fs-no"><em>GARANTİ BELGESİ</em><span>No: ' + (bos ? '' : esc(o.belge)) + '</span><span>Tarih: ' + (bos ? '' : trTarih(o.tarih)) + '</span></div></div>';
    var govde = '<div class="fs-bl"><h4>Müşteri</h4><div class="fs-g">' + alan('Ad soyad', o.musteri) + alan('Telefon', o.mtel) + alan('Adres', o.madres, 1) + '</div></div>' +
      '<div class="fs-bl"><h4>Cihaz</h4><div class="fs-g">' + alan('Tür ve marka', o.cihaz) + alan('Model', o.model) + alan('Seri no', o.seri) + alan('Fatura / fiş no', o.fatura) + '</div></div>' +
      '<div class="fs-bl"><h4>Garanti kapsamı</h4><div class="fs-g">' + alan('Kapsam', o.kapsam) + alan('Süre', sureYazi) + alan('Başlangıç', trTarih(o.islemtar)) + alan('Bitiş', bit ? trTarih(bit) : '') + '</div></div>' +
      '<div class="fs-bl"><h4>Yapılan işlem</h4><div class="fs-g">' + alan('İşlem', o.islem, 1) + alan('Değiştirilen parçalar ve seri no', o.degisen, 1) + '</div></div>' +
      '<div class="fs-bl"><h4>Garanti dışı kalan durumlar</h4><p class="fs-k" style="margin:6px 0 0">' + (bos ? '&nbsp;' : esc(o.haric).replace(/\n/g, '<br>')) + '</p></div>' +
      (o.kosul ? '<p class="fs-k">' + esc(o.kosul).replace(/\n/g, '<br>') + '</p>' : '') +
      '<div class="fs-imza"><div>Müşteri imzası</div><div>Firma yetkilisi, kaşe ve imza</div></div>';
    var nusha = function (ad) { return '<div class="fs-sayfa">' + ust + govde + '<div class="fs-nu">' + ad + '</div></div>'; };
    P.innerHTML = nusha('Müşteri nüshası') + (o.nusha === '2' ? nusha('Firma nüshası') : '');
  }
  F.addEventListener('input', ciz);
  F.addEventListener('change', ciz);
  $('#gb-logo').addEventListener('change', function () {
    var f = this.files && this.files[0]; if (!f) return;
    if (f.size > 600000) { alert('Logo 600 KB\'tan küçük olmalı.'); this.value = ''; return; }
    var r = new FileReader(); r.onload = function () { logo = r.result; ciz(); }; r.readAsDataURL(f);
  });
  $('#gb-logosil').addEventListener('click', function () { logo = ''; $('#gb-logo').value = ''; ciz(); });
  $('#gb-yazdir').addEventListener('click', function () { bos = false; ciz(); bas(); });
  $('#gb-bos').addEventListener('click', function () { bos = true; ciz(); bas(); bos = false; ciz(); });
  $('#gb-yeni').addEventListener('click', function () {
    ['musteri', 'mtel', 'madres', 'cihaz', 'model', 'seri', 'fatura', 'sure', 'islem', 'degisen'].forEach(function (n) { if (F[n]) F[n].value = ''; });
    F.belge.value = belgeNo(); F.tarih.value = bugun(); F.islemtar.value = bugun(); ciz();
  });
  yukle(); ciz();
})();
