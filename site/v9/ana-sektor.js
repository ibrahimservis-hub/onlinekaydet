/* Ana sayfa: sektör seçilince panel önizlemesi ve telefona düşen SMS'ler o sektörün diliyle değişir.
   SMS metinleri paneldeki hazır bildirim şablonlarından (panel/bildirim.py) alınmıştır. */
(function () {
  var L = '/v9/img/logo/';
  var D = {
    servis: {
      bas: 'Bugünkü servis kayıtları', yeni: 'Yeni servis kaydı',
      st: [['Açık kayıt', '7'], ['Yoldaki usta', '3'], ['Bugün tahsilat', '4.850 ₺']],
      ls: [['09:30', 'Kombi bakımı', 'Usta: Mehmet · Çankaya', 'Tamamlandı', 'g'],
           ['11:00', 'Klima montajı', 'Usta: Ali · Yenimahalle', 'Yolda', 'b'],
           ['14:00', 'Petek temizliği', 'Usta: Hasan · Keçiören', 'Bekliyor', 'y']],
      sms: [['Servis kaydınız oluşturuldu. 3 Aralık 14:00 için bekliyoruz.', 'Dün 18:02'],
            ['Yarın 14:00 servis randevunuzu hatırlatırız.', 'Bugün 10:00'],
            ['1.250 TL ödemeniz alındı. Teşekkür ederiz.', 'Bugün 15:40']]
    },
    kuafor: {
      bas: 'Bugünkü randevular', yeni: 'Yeni randevu',
      st: [['Randevu', '12'], ['Gelen müşteri', '5'], ['Bugün kasa', '3.400 ₺']],
      ls: [['10:00', 'Saç kesimi', 'Uzman: Elif', 'Geldi', 'g'],
           ['11:30', 'Fön ve bakım', 'Uzman: Selin', 'Sırada', 'b'],
           ['13:00', 'Sakal tıraşı', 'Uzman: Can', 'Onaylı', 'y']],
      sms: [['Randevunuz 5 Aralık 13:00 için alındı. İyi günler dileriz.', 'Dün 20:15'],
            ['Yarın 13:00 randevunuzu hatırlatırız. Gelemezseniz lütfen bildirin.', 'Bugün 10:00'],
            ['Sizi özledik. Bu ay randevularda size özel indirim var.', '2 ay sonra']]
    },
    klinik: {
      bas: 'Bugünkü muayeneler', yeni: 'Yeni muayene',
      st: [['Muayene', '9'], ['Bekleyen hasta', '2'], ['Bugün tahsilat', '6.200 ₺']],
      ls: [['09:00', 'Kontrol muayenesi', 'Hekim: Dt. Ayşe', 'Tamamlandı', 'g'],
           ['10:30', 'Dolgu', 'Hekim: Dt. Murat', 'İçeride', 'b'],
           ['11:15', 'Diş taşı temizliği', 'Hekim: Dt. Ayşe', 'Bekliyor', 'y']],
      sms: [['Randevunuz 4 Aralık 11:15 için alındı. İyi günler dileriz.', 'Pzt 09:41'],
            ['4 Aralık 11:15 randevunuz onaylandı. Görüşmek üzere.', 'Pzt 09:55'],
            ['Yarın 11:15 randevunuzu hatırlatırız. Gelemezseniz lütfen bildirin.', 'Dün 10:00']]
    },
    oto: {
      bas: 'Bugünkü iş emirleri', yeni: 'Yeni iş emri',
      st: [['Açık iş emri', '6'], ['Teslime hazır', '2'], ['Bugün tahsilat', '9.700 ₺']],
      ls: [['08:45', 'Periyodik bakım', 'Usta: Kemal · Beyaz sedan', 'Teslime hazır', 'g'],
           ['10:00', 'Fren balatası değişimi', 'Usta: Serkan', 'Serviste', 'b'],
           ['13:30', 'Lastik değişimi', 'Usta: Kemal', 'Bekliyor', 'y']],
      sms: [['Servis kaydınız oluşturuldu. 2 Aralık 08:45 için bekliyoruz.', 'Dün 17:30'],
            ['2 Aralık 08:45 servis randevunuz onaylandı.', 'Dün 17:32'],
            ['3.450 TL ödemeniz alındı. Teşekkür ederiz.', 'Bugün 16:05']]
    },
    restoran: {
      bas: 'Bugünkü siparişler', yeni: 'Yeni sipariş',
      st: [['Sipariş', '46'], ['Mutfakta', '6'], ['Bugün ciro', '18.300 ₺']],
      ls: [['12:10', 'Sipariş #1042', 'Masa 4 · 3 ürün', 'Hazırlanıyor', 'y'],
           ['12:18', 'Sipariş #1043', 'Paket servis · kurye', 'Yolda', 'b'],
           ['12:25', 'Sipariş #1044', 'Gel-al', 'Hazır', 'g']],
      sms: [['Siparişiniz alındı, hazırlamaya başlıyoruz.', 'Bugün 12:18'],
            ['Siparişiniz hazır, yola çıkıyor.', 'Bugün 12:41']]
    },
    eticaret: {
      bas: 'Bugünkü siparişler', yeni: 'Yeni sipariş',
      st: [['Sipariş', '28'], ['Kargoya hazır', '9'], ['Bugün ciro', '21.640 ₺']],
      ls: [['09:12', 'Sipariş #2087', ['trendyol', 'Trendyol · 2 ürün'], 'Kargoda', 'b'],
           ['10:40', 'Sipariş #2088', ['hepsiburada', 'Hepsiburada · 1 ürün'], 'Hazırlanıyor', 'y'],
           ['11:05', 'Sipariş #2089', ['aras', 'Web sitesi · Aras Kargo'], 'Teslim edildi', 'g']],
      sms: [['2089 numaralı siparişiniz alındı. Tutar: 1.480 TL. Teşekkürler.', 'Pzt 11:05'],
            ['2089 siparişiniz Aras Kargo ile yola çıktı. Takip no: 4815162342', 'Sal 14:20'],
            ['Siparişiniz teslim edildi. Beğendiyseniz yorumunuzu bekleriz.', 'Çar 16:48']]
    }
  };

  var e = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  function alt(a) { return Array.isArray(a) ? '<img src="' + L + a[0] + '.png" alt="" width="40" height="14">' + e(a[1]) : e(a); }
  function panel(d) {
    return '<div class="sx-ph"><div><b>' + e(d.bas) + '</b><br><small>Bugün</small></div><span class="sx-yeni">+ ' + e(d.yeni) + '</span></div>'
      + '<div class="sx-st">' + d.st.map(function (x) { return '<div><small>' + e(x[0]) + '</small><b>' + e(x[1]) + '</b></div>'; }).join('') + '</div>'
      + '<ul class="sx-ls">' + d.ls.map(function (x) { return '<li><time>' + e(x[0]) + '</time><div><b>' + e(x[1]) + '</b><span>' + alt(x[2]) + '</span></div><em class="sx-dr ' + x[4] + '">' + e(x[3]) + '</em></li>'; }).join('') + '</ul>'
      + '<div class="sx-bar" aria-hidden="true"><i></i><span>Otomatik SMS açık</span></div>';
  }
  function mesaj(d) {
    return d.sms.map(function (x) {
      return '<div class="sx-bd"><div class="sx-bh"><i>F</i><span>Mesajlar</span><time>' + e(x[1]) + '</time></div><b>Firmanız</b><p>' + e(x[0]) + '</p></div>';
    }).join('');
  }
  // Sunucu tarafı ön çizim için (node ile çağrılır).
  if (typeof module !== 'undefined' && module.exports) { module.exports = { D: D, panel: panel, mesaj: mesaj }; return; }

  var kok = document.querySelector('[data-sx]');
  if (!kok) return;
  var pn = kok.querySelector('.sx-pn'), ms = kok.querySelector('.sx-ms'), tl = kok.querySelector('.sx-tl');
  var tabs = Array.prototype.slice.call(kok.querySelectorAll('[role="tab"]'));
  var az = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var gorunur = false, dur = false, zaman = [], aktif = 'servis', tur = 0;
  kok.classList.add('sx-js');
  (function saat() {
    var z = kok.querySelector('.sx-saat'); if (!z) return;
    var n = new Date(), g = ['Pazar', 'Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi'][n.getDay()],
      a = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık'][n.getMonth()];
    z.innerHTML = '<small>' + g + ', ' + n.getDate() + ' ' + a + '</small><b>' + ('0' + n.getHours()).slice(-2) + ':' + ('0' + n.getMinutes()).slice(-2) + '</b>';
    setTimeout(saat, 60000 - n.getSeconds() * 1000);
  })();
  if (az) kok.classList.add('sx-az');

  function sonra(ms_, f) { zaman.push(setTimeout(f, ms_)); }
  function temizle() { zaman.forEach(clearTimeout); zaman = []; }
  function kartlar() { return Array.prototype.slice.call(ms.querySelectorAll('.sx-bd')); }

  /* Yığın: en yeni önde, eskiler arkada küçülerek alttan 13 px görünür. Açık: alt alta liste. */
  function diz(gelen, acik) {
    var k = gelen.slice().reverse(), onH = k.length ? k[0].offsetHeight : 0, y = 0;
    k.forEach(function (c, i) {
      var h = c.offsetHeight, s, ty;
      if (acik) { s = 1; ty = y; y += h + 8; c.style.opacity = 1; c.classList.remove('sx-arka'); }
      else {
        s = i === 0 ? 1 : (i === 1 ? .95 : .9);
        ty = i === 0 ? 0 : onH + 13 * i - h * s;
        c.style.opacity = i > 2 ? 0 : (i === 0 ? 1 : (i === 1 ? .82 : .55));
        c.classList.toggle('sx-arka', i > 0);
      }
      c.style.zIndex = 10 - i;
      var z = c.querySelector('.sx-bh time'); if (z) z.textContent = i === 0 ? 'şimdi' : (i * 2) + ' dk önce';
      c.style.transform = 'translateY(' + ty.toFixed(1) + 'px) scale(' + s + ')';
    });
    ms.classList.toggle('sx-acik', !!acik);
  }
  function satir(i, durum) {
    var li = pn.querySelectorAll('.sx-ls li')[i], bar = pn.querySelector('.sx-bar');
    pn.querySelectorAll('.sx-ls li').forEach(function (x) { x.classList.remove('sx-yan'); });
    if (li) li.classList.add('sx-yan');
    if (!bar) return;
    bar.className = 'sx-bar ' + durum;
    bar.querySelector('span').textContent = durum === 'sx-gid' ? 'SMS gönderiliyor…' : (durum === 'sx-ok' ? 'SMS müşteriye ulaştı' : 'Otomatik SMS açık');
  }
  function oynat() {
    temizle();
    var c = kartlar();
    if (az) { c.forEach(function (x) { x.classList.add('sx-on'); }); diz(c, true); return; }
    c.forEach(function (x) { x.classList.remove('sx-on', 'sx-cik'); x.style.transform = 'translateY(-120%) scale(.9)'; x.style.opacity = 0; });
    ms.classList.remove('sx-acik'); tl.classList.remove('sx-gen');
    if (!gorunur) return;
    var t = 600, gelen = [];
    c.forEach(function (x, i) {
      sonra(t, function () { satir(i, 'sx-gid'); });
      sonra(t + 700, function () {
        gelen.push(x); x.classList.add('sx-on'); diz(gelen, false);
        tl.classList.remove('sx-tit'); void tl.offsetWidth; tl.classList.add('sx-tit');
        satir(i, 'sx-ok');
      });
      t += 2100;
    });
    // Hepsi geldi: yığın açılır, okunur, sonra sağa kayarak silinir ve baştan başlar.
    sonra(t + 200, function () { tl.classList.add('sx-gen'); diz(gelen, true); satir(-1, ''); });
    sonra(t + 4600, function bekle() {
      if (dur) { sonra(700, bekle); return; }
      gelen.forEach(function (x, i) { setTimeout(function () { x.classList.add('sx-cik'); }, i * 90); });
      sonra(700, oynat);
    });
  }
  function sec(k, odak) {
    if (!D[k]) return;
    aktif = k;
    tabs.forEach(function (t) { var on = t.dataset.k === k; t.setAttribute('aria-selected', on ? 'true' : 'false'); t.tabIndex = on ? 0 : -1; if (on && odak) t.focus(); });
    var bitir = function () { pn.innerHTML = panel(D[k]); ms.innerHTML = mesaj(D[k]); pn.classList.remove('sx-deg'); oynat(); };
    temizle();
    if (az) { bitir(); return; }
    pn.classList.add('sx-deg'); setTimeout(bitir, 220);
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { if (t.dataset.k !== aktif) sec(t.dataset.k); });
    t.addEventListener('keydown', function (ev) {
      var j = ev.key === 'ArrowRight' ? i + 1 : ev.key === 'ArrowLeft' ? i - 1 : ev.key === 'Home' ? 0 : ev.key === 'End' ? tabs.length - 1 : null;
      if (j === null) return;
      ev.preventDefault(); j = (j + tabs.length) % tabs.length; sec(tabs[j].dataset.k, true);
    });
  });
  ['mouseenter', 'focusin'].forEach(function (n) { tl.addEventListener(n, function () { dur = true; }); });
  ['mouseleave', 'focusout'].forEach(function (n) { tl.addEventListener(n, function () { dur = false; }); });
  window.addEventListener('resize', function () { var c = kartlar().filter(function (x) { return x.classList.contains('sx-on'); }); if (c.length) diz(c, ms.classList.contains('sx-acik')); });
  if (az) { oynat(); return; }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (g) {
      var v = g[0].isIntersecting;
      if (v && !gorunur) { gorunur = true; oynat(); } else if (!v && gorunur) { gorunur = false; temizle(); }
    }, { threshold: .2 }).observe(tl);
  } else { gorunur = true; oynat(); }
})();
