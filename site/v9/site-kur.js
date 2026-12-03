/* Site önizleme: ziyaretçinin yazdığı isteği sektör, yer ve firma adına çözer; hazır temayı buna göre uyarlar. */
(function () {
  'use strict';
  var TEMALAR = [
    { n: '01', ad: 'Isı Usta', marka: 'Isı Usta', ek: 'Isı Servis', sektor: 'Kombi ve klima servisi', k: 'kombi klima kalorifer petek isitma servis iklimlendirme' },
    { n: '02', ad: 'Beyaz Servis', marka: 'Beyaz Servis', ek: 'Beyaz Eşya Servisi', sektor: 'Beyaz eşya servisi', k: 'beyaz esya camasir makinesi buzdolabi bulasik firin teknik servis' },
    { n: '03', ad: 'Volt & Su', marka: 'Volt & Su', ek: 'Tesisat ve Elektrik', sektor: 'Elektrik ve tesisat', k: 'elektrik elektrikci tesisat tesisatci su kacagi musluk' },
    { n: '04', ad: 'Motor Atölye', marka: 'Motor Atölye', ek: 'Oto Servis', sektor: 'Oto servis', k: 'oto servis tamirci araba arac lastik mekanik oto yikama oto bakim' },
    { n: '05', ad: 'Pırıl Temizlik', marka: 'Pırıl Temizlik', ek: 'Temizlik', sektor: 'Temizlik şirketi', k: 'temizlik temizlikci ev temizligi ofis temizligi cam silme hali yikama' },
    { n: '06', ad: 'Yük Nakliyat', marka: 'Yük Nakliyat', ek: 'Nakliyat', sektor: 'Evden eve nakliyat', k: 'nakliyat nakliye tasima evden eve asansor kamyon' },
    { n: '07', ad: 'Makas', marka: 'Makas', ek: 'Kuaför', sektor: 'Kuaför ve berber', k: 'kuafor berber sac makas fon erkek kuaforu bayan kuaforu' },
    { n: '08', ad: 'Lumi Estetik', marka: 'Lumi Estetik', ek: 'Güzellik Merkezi', sektor: 'Güzellik ve estetik merkezi', k: 'guzellik estetik cilt bakimi lazer epilasyon spa guzellik salonu' },
    { n: '09', ad: 'Gülüş Diş', marka: 'Gülüş Diş', ek: 'Diş Kliniği', sektor: 'Diş kliniği', k: 'dis dis hekimi dentist agiz ortodonti implant klinik dis klinigi' },
    { n: '10', ad: 'Pati Vet', marka: 'Pati Vet', ek: 'Veteriner', sektor: 'Veteriner kliniği', k: 'veteriner vet kedi kopek evcil hayvan pet' },
    { n: '11', ad: 'Denge Diyet', marka: 'Denge Diyet', ek: 'Diyetisyen', sektor: 'Diyetisyen', k: 'diyet diyetisyen beslenme kilo' },
    { n: '12', ad: 'İç Ses', marka: 'İç Ses', ek: 'Danışmanlık', sektor: 'Psikolog ve danışmanlık', k: 'psikolog psikolojik danismanlik terapi terapist danisman psikiyatri' },
    { n: '13', ad: 'Form Stüdyo', marka: 'Form Stüdyo', ek: 'Spor Stüdyosu', sektor: 'Spor salonu ve pilates', k: 'spor salonu pilates fitness yoga gym antrenor' },
    { n: '14', ad: 'Atlas Butik', marka: 'Atlas Butik', ek: 'Butik', sektor: 'Butik ve giyim', k: 'butik giyim moda elbise kiyafet tekstil magaza online magaza e-ticaret eticaret' },
    { n: '15', ad: 'Bahar Çiçek', marka: 'Bahar Çiçek', ek: 'Çiçekçilik', sektor: 'Çiçekçi', k: 'cicek cicekci buket gul orkide aranjman' },
    { n: '16', ad: 'Fırın 1923', marka: 'Fırın 1923', ek: 'Pastane', sektor: 'Pastane ve fırın', k: 'pasta pastane firin ekmek kurabiye tatli baklava' },
    { n: '17', ad: 'Teknofix', marka: 'Teknofix', ek: 'Telefon Tamiri', sektor: 'Telefon tamiri ve aksesuar', k: 'telefon tamir tamiri ekran degisimi aksesuar cep telefonu bilgisayar tamiri' },
    { n: '18', ad: 'Sofra', marka: 'Sofra', ek: 'Lokanta', sektor: 'Restoran ve lokanta', k: 'restoran lokanta cafe kafe kebap yemek meze kahvalti bistro' },
    { n: '19', ad: 'Anahtar Emlak', marka: 'Anahtar Emlak', ek: 'Emlak', sektor: 'Emlak ofisi', k: 'emlak emlakci gayrimenkul daire konut satilik kiralik' },
    { n: '20', ad: 'Direksiyon', marka: 'Direksiyon', ek: 'Sürücü Kursu', sektor: 'Sürücü kursu', k: 'surucu kursu direksiyon ehliyet kurs' }
  ];
  var ILCE = { 'çankaya': 'Ankara', 'keçiören': 'Ankara', 'yenimahalle': 'Ankara', 'mamak': 'Ankara', 'etimesgut': 'Ankara', 'sincan': 'Ankara', 'altındağ': 'Ankara', 'pursaklar': 'Ankara', 'gölbaşı': 'Ankara', 'polatlı': 'Ankara', 'kadıköy': 'İstanbul', 'beşiktaş': 'İstanbul', 'üsküdar': 'İstanbul', 'şişli': 'İstanbul', 'ataşehir': 'İstanbul', 'maltepe': 'İstanbul', 'kartal': 'İstanbul', 'pendik': 'İstanbul', 'bakırköy': 'İstanbul', 'beylikdüzü': 'İstanbul', 'esenyurt': 'İstanbul', 'sarıyer': 'İstanbul', 'fatih': 'İstanbul', 'bağcılar': 'İstanbul', 'başakşehir': 'İstanbul', 'bornova': 'İzmir', 'karşıyaka': 'İzmir', 'konak': 'İzmir', 'buca': 'İzmir', 'bayraklı': 'İzmir', 'çiğli': 'İzmir', 'gaziemir': 'İzmir', 'nilüfer': 'Bursa', 'osmangazi': 'Bursa', 'yıldırım': 'Bursa', 'muratpaşa': 'Antalya', 'konyaaltı': 'Antalya', 'kepez': 'Antalya', 'seyhan': 'Adana', 'çukurova': 'Adana', 'selçuklu': 'Konya', 'meram': 'Konya', 'karatay': 'Konya', 'şahinbey': 'Gaziantep', 'şehitkamil': 'Gaziantep' };
  var ILLER = ['Adana', 'Adıyaman', 'Afyonkarahisar', 'Ağrı', 'Aksaray', 'Amasya', 'Ankara', 'Antalya', 'Ardahan', 'Artvin', 'Aydın', 'Balıkesir', 'Bartın', 'Batman', 'Bayburt', 'Bilecik', 'Bingöl', 'Bitlis', 'Bolu', 'Burdur', 'Bursa', 'Çanakkale', 'Çankırı', 'Çorum', 'Denizli', 'Diyarbakır', 'Düzce', 'Edirne', 'Elazığ', 'Erzincan', 'Erzurum', 'Eskişehir', 'Gaziantep', 'Giresun', 'Gümüşhane', 'Hakkari', 'Hatay', 'Iğdır', 'Isparta', 'İstanbul', 'İzmir', 'Kahramanmaraş', 'Karabük', 'Karaman', 'Kars', 'Kastamonu', 'Kayseri', 'Kırıkkale', 'Kırklareli', 'Kırşehir', 'Kilis', 'Kocaeli', 'Konya', 'Kütahya', 'Malatya', 'Manisa', 'Mardin', 'Mersin', 'Muğla', 'Muş', 'Nevşehir', 'Niğde', 'Ordu', 'Osmaniye', 'Rize', 'Sakarya', 'Samsun', 'Siirt', 'Sinop', 'Sivas', 'Şanlıurfa', 'Şırnak', 'Tekirdağ', 'Tokat', 'Trabzon', 'Tunceli', 'Uşak', 'Van', 'Yalova', 'Yozgat', 'Zonguldak'];

  function dz(s) { // arama için sadeleştir: küçük harf, Türkçe karakterleri ASCII'ye
    return String(s || '').replace(/İ/g, 'i').replace(/I/g, 'ı').toLowerCase()
      .replace(/ç/g, 'c').replace(/ğ/g, 'g').replace(/ı/g, 'i').replace(/ö/g, 'o').replace(/ş/g, 's').replace(/ü/g, 'u');
  }
  function bas(s) { // ilk harfi büyüt (Türkçe)
    s = String(s || '').trim();
    return s ? s.charAt(0).toLocaleUpperCase('tr') + s.slice(1) : s;
  }
  function baslik(s) { return String(s || '').split(' ').map(function (k) { return bas(k.toLocaleLowerCase('tr')); }).join(' '); }

  function temaBul(metin) {
    var t = ' ' + dz(metin) + ' ', en = null, skor = 0;
    TEMALAR.forEach(function (th) {
      var p = 0;
      th.k.split(' ').forEach(function (w) { if (w.length > 2 && t.indexOf(w) > -1) p += w.length > 4 ? 2 : 1; });
      if (dz(th.ad) && t.indexOf(dz(th.ad)) > -1) p += 1;
      if (p > skor) { skor = p; en = th; }
    });
    return en;
  }
  function yerBul(metin) {
    var d = dz(metin), ilce = '', il = '';
    Object.keys(ILCE).forEach(function (k) { if (!ilce && new RegExp('(^|[^a-z])' + dz(k) + '(?![a-z]{4,})').test(d)) { ilce = bas(k); il = ILCE[k]; } });
    if (ilce) { ilce = Object.keys(ILCE).filter(function (k) { return dz(k) === dz(ilce); })[0]; ilce = bas(ilce); }
    ILLER.forEach(function (k) { if (!il && new RegExp('(^|[^a-z])' + dz(k) + '(?![a-z]{4,})').test(d)) il = k; });
    if (!ilce && !il) { // bilinmeyen yer: "Xxx'da", "Xxx'de" biçimi
      var m = String(metin).match(/([A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,})\s*['’]\s*(?:da|de|ta|te|daki|deki|taki|teki)\b/);
      if (m) ilce = m[1];
    }
    return { ilce: ilce, il: il };
  }
  function firmaBul(metin) {
    var m = String(metin).match(/["“”«]([^"“”»]{2,40})["“”»]/) ||
      String(metin).match(/(?:firma|işletme|dükkan|mağaza|salon)\s*ad[ıi]\s*[:\-]?\s*([A-Za-zÇĞİÖŞÜçğıöşü0-9&' .]{2,40}?)(?=[,.;\n]|$| olsun| olacak| ve )/i) ||
      String(metin).match(/([A-ZÇĞİÖŞÜ][\wçğıöşüÇĞİÖŞÜ&']+(?:\s+[A-ZÇĞİÖŞÜ][\wçğıöşüÇĞİÖŞÜ&']+){0,3})\s+(?:adında|isimli|adlı|isminde)/);
    return m ? m[1].trim() : '';
  }
  function coz(metin, firmaAlan) {
    var th = temaBul(metin), yer = yerBul(metin), firma = (firmaAlan || '').trim() || firmaBul(metin);
    return { tema: th ? th.n : '', firma: firma.slice(0, 40), ilce: yer.ilce, il: yer.il };
  }
  function ad(c) { // firma yazılmadıysa yer + sektör kısaltmasından ad türet
    var th = TEMALAR.filter(function (x) { return x.n === c.tema; })[0];
    if (c.firma) return c.firma;
    if (!th) return '';
    return c.ilce ? c.ilce + ' ' + th.ek : th.marka;
  }
  function url(c, metin) {
    var q = ['t=' + encodeURIComponent(c.tema || ''), 'f=' + encodeURIComponent(c.firma || ''), 'i=' + encodeURIComponent(c.ilce || ''), 'l=' + encodeURIComponent(c.il || ''), 'm=' + encodeURIComponent(String(metin || '').slice(0, 400))];
    return '/site-onizleme.html?' + q.join('&');
  }

  /* Önizleme sayfasındaki iframe'e uygula: adı, yeri ve örnek telefonu kişiselleştir */
  function uyarla(doc, c) {
    var th = TEMALAR.filter(function (x) { return x.n === c.tema; })[0];
    if (!th || !doc || !doc.body) return;
    var yeni = ad(c), yer = c.ilce && c.il ? c.ilce + ' / ' + c.il : (c.ilce || c.il || '');
    var esk = th.marka, escHtml = esk.replace(/&/g, '&amp;');
    function degis(s) {
      s = s.split(esk).join(yeni).split(escHtml).join(yeni);
      s = s.replace(/Atatürk Cad\. No:12,\s*/g, '').replace(/Bornova \/ İzmir/g, yer || 'Şehrinizde');
      s = s.replace(/0532 000 00 00/g, 'Hemen arayın');
      return s;
    }
    var w = doc.createTreeWalker(doc.body, NodeFilter.SHOW_TEXT), n, liste = [];
    while ((n = w.nextNode())) { if (n.parentNode && !/^(SCRIPT|STYLE)$/.test(n.parentNode.nodeName)) liste.push(n); }
    liste.forEach(function (x) { var v = degis(x.nodeValue); if (v !== x.nodeValue) x.nodeValue = v; });
    doc.querySelectorAll('[aria-label],[alt],[title],[placeholder]').forEach(function (e) {
      ['aria-label', 'alt', 'title', 'placeholder'].forEach(function (a) { var v = e.getAttribute(a); if (v && degis(v) !== v) e.setAttribute(a, degis(v)); });
    });
    doc.title = degis(doc.title);
    // logo: simgeyi koru, harfleri firma adıyla yaz
    doc.querySelectorAll('svg.lgo').forEach(function (svg) {
      var gs = svg.querySelectorAll(':scope > g'), harf = gs[gs.length - 1];
      if (!harf || harf.getAttribute('data-sk')) return;
      var p = harf.querySelector('path'), dolgu = (p && p.getAttribute('fill')) || '#111';
      var t = doc.createElementNS('http://www.w3.org/2000/svg', 'text');
      t.setAttribute('x', '82'); t.setAttribute('y', '50'); t.setAttribute('font-size', '34'); t.setAttribute('font-weight', '700');
      t.setAttribute('fill', dolgu); t.setAttribute('font-family', 'Inter,system-ui,Arial,sans-serif'); t.textContent = yeni;
      harf.parentNode.replaceChild(t, harf); t.setAttribute('data-sk', '1');
      svg.setAttribute('viewBox', '0 0 ' + Math.max(220, 90 + yeni.length * 21) + ' 72');
      svg.setAttribute('aria-label', yeni);
    });
  }

  window.SiteKur = { TEMALAR: TEMALAR, coz: coz, ad: ad, url: url, uyarla: uyarla, baslik: baslik };

  /* Ana sayfadaki form */
  var f = document.getElementById('sk-form');
  if (f) {
    var ta = f.querySelector('textarea'), fa = f.querySelector('[name=firma]'), er = f.querySelector('.sk-er');
    f.querySelectorAll('[data-orn]').forEach(function (b) { b.addEventListener('click', function () { ta.value = b.getAttribute('data-orn'); ta.focus(); }); });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var m = ta.value.trim();
      if (m.length < 6) { er.textContent = 'Nasıl bir site istediğinizi bir cümleyle yazın.'; ta.focus(); return; }
      er.textContent = '';
      location.href = url(coz(m, fa.value), m);
    });
  }
})();
