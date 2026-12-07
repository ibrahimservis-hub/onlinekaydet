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
  var SEKTORLER = [
    { s: "aile-danisman", ad: "Aile Danışmanlığı", n: "12", k: "aile danismani yasam kocu koc evlilik" },
    { s: "anaokulu", ad: "Anaokulu", n: "20", k: "anaokulu kres cocuk okul oncesi" },
    { s: "arac-kiralama", ad: "Araç Kiralama", n: "04", k: "rent a car arac kiralama oto kiralama" },
    { s: "asansor", ad: "Asansör Bakım", n: "06", k: "asansor bakim revizyon" },
    { s: "avukat", ad: "Avukatlık Bürosu", n: "19", k: "avukat hukuk dava vekil" },
    { s: "ayakkabi-tamir", ad: "Ayakkabı Tamiri", n: "17", k: "ayakkabi tamir boya cilalama" },
    { s: "beyaz-esya", ad: "Beyaz Eşya Servisi", n: "02", k: "" },
    { s: "bilgisayar-kursu", ad: "Kodlama Kursu", n: "20", k: "bilgisayar kursu kodlama yazilim egitim" },
    { s: "bilgisayar", ad: "Bilgisayar Servisi", n: "17", k: "bilgisayar laptop notebook servis" },
    { s: "bocek-ilaclama", ad: "Böcek İlaçlama", n: "05", k: "bocek ilaclama haşere hasere fare zararli" },
    { s: "cam-dograma", ad: "Cam ve Doğrama", n: "03", k: "cam dograma pvc pencere alüminyum aluminyum" },
    { s: "catering", ad: "Catering", n: "16", k: "catering organizasyon yemek ikram" },
    { s: "cicekci", ad: "Çiçekçilik", n: "15", k: "" },
    { s: "cilingir", ad: "Çilingir", n: "03", k: "cilingir anahtar kapi acma kilit" },
    { s: "dil-okulu", ad: "Dil Okulu", n: "20", k: "dil okulu ingilizce almanca yabanci dil kurs" },
    { s: "dis-klinigi", ad: "Diş Kliniği", n: "09", k: "" },
    { s: "diyetisyen", ad: "Diyetisyen", n: "11", k: "" },
    { s: "dj-muzik", ad: "DJ ve Sahne", n: "18", k: "dj sahne muzik ses isik ekipman" },
    { s: "dovme-studyo", ad: "Dövme Stüdyosu", n: "08", k: "dovme piercing studyo" },
    { s: "dugun-salonu", ad: "Düğün Salonu", n: "18", k: "dugun salonu nikah salon davet" },
    { s: "elektrik", ad: "Elektrik Servisi", n: "03", k: "" },
    { s: "elektronik", ad: "Elektronik Servisi", n: "17", k: "elektronik tv televizyon tamir" },
    { s: "emlakci", ad: "Emlak Ofisi", n: "19", k: "" },
    { s: "estetik-merkezi", ad: "Estetik Merkezi", n: "08", k: "estetik lazer botoks dolgu" },
    { s: "eticaret", ad: "E-Ticaret", n: "14", k: "e ticaret eticaret online magaza" },
    { s: "etut-merkezi", ad: "Etüt Merkezi", n: "20", k: "etut dershane kurs lgs yks" },
    { s: "evcil-hayvan", ad: "Pet Kuaför ve Pansiyon", n: "10", k: "evcil hayvan pet kuafor pansiyon kopek kedi" },
    { s: "fizyoterapi", ad: "Fizyoterapi", n: "12", k: "fizyoterapi fizik tedavi rehabilitasyon" },
    { s: "fotografci", ad: "Fotoğrafçı", n: "14", k: "fotografci fotograf cekim stüdyo studyo video" },
    { s: "gunes-enerjisi", ad: "Güneş Enerjisi", n: "03", k: "gunes enerjisi solar panel ges" },
    { s: "guvenlik", ad: "Güvenlik ve Kamera", n: "03", k: "guvenlik kamera alarm cctv" },
    { s: "guzellik", ad: "Güzellik Salonu", n: "08", k: "" },
    { s: "hali-yikama", ad: "Halı Yıkama", n: "05", k: "" },
    { s: "havuz-bakim", ad: "Havuz Bakımı", n: "05", k: "havuz bakim havuz temizlik" },
    { s: "jenerator", ad: "Jeneratör Servisi", n: "03", k: "jenerator ups servis" },
    { s: "klima", ad: "Klima Servisi", n: "01", k: "" },
    { s: "kombi", ad: "Kombi Servisi", n: "01", k: "" },
    { s: "kuafor", ad: "Kuaför", n: "07", k: "" },
    { s: "kuru-temizleme", ad: "Kuru Temizleme", n: "05", k: "kuru temizleme camasirhane utu" },
    { s: "kurye", ad: "Kurye", n: "06", k: "kurye teslimat moto kurye" },
    { s: "kuyumcu-saat", ad: "Kuyumcu ve Saatçi", n: "14", k: "kuyumcu saat tamir altin takı taki" },
    { s: "lastikci", ad: "Lastikçi", n: "04", k: "" },
    { s: "lokanta", ad: "Lokanta", n: "18", k: "" },
    { s: "market", ad: "Market", n: "14", k: "market bakkal manav sanal market" },
    { s: "matbaa", ad: "Matbaa", n: "14", k: "matbaa reklam baski tabela" },
    { s: "mimar", ad: "Mimarlık Ofisi", n: "19", k: "mimar ic mimar mimarlik dekorasyon" },
    { s: "mobilya", ad: "Mobilya ve Marangoz", n: "14", k: "mobilya marangoz dolap mutfak" },
    { s: "muhasebe", ad: "Mali Müşavirlik", n: "19", k: "muhasebe mali musavir smmm vergi" },
    { s: "muzik-kursu", ad: "Müzik Kursu", n: "20", k: "muzik kursu gitar piyano resim sanat kurs" },
    { s: "nakliye", ad: "Nakliyat", n: "06", k: "" },
    { s: "optik", ad: "Optik", n: "14", k: "optik gozluk lens" },
    { s: "oto-cekici", ad: "Oto Çekici", n: "04", k: "cekici oto kurtarma yol yardim" },
    { s: "oto-kaplama", ad: "Oto Kaplama", n: "04", k: "oto kaplama seramik pasta cila oto kuafor" },
    { s: "oto-servis", ad: "Oto Servis", n: "04", k: "" },
    { s: "oto-yikama", ad: "Oto Yıkama", n: "04", k: "" },
    { s: "ozel-ders", ad: "Özel Ders", n: "20", k: "ozel ders mentor ogretmen" },
    { s: "pastane", ad: "Pastane", n: "16", k: "" },
    { s: "peyzaj", ad: "Peyzaj", n: "15", k: "peyzaj bahce cim agac" },
    { s: "psikolog", ad: "Psikolog", n: "12", k: "" },
    { s: "spa-hamam", ad: "Spa ve Hamam", n: "08", k: "spa hamam masaj sauna" },
    { s: "spor-salonu", ad: "Spor Salonu", n: "13", k: "" },
    { s: "src-kursu", ad: "SRC Kursu", n: "20", k: "src belgesi kurs" },
    { s: "su-aritma", ad: "Su Arıtma", n: "03", k: "su aritma filtre aritma servisi" },
    { s: "surucu-kursu", ad: "Sürücü Kursu", n: "20", k: "" },
    { s: "tadilat", ad: "Tadilat ve Boya", n: "03", k: "tadilat boya badana tamirat renovasyon" },
    { s: "tekstil", ad: "Tekstil", n: "14", k: "tekstil kumas konfeksiyon" },
    { s: "telefon-tamir", ad: "Telefon Tamiri", n: "17", k: "" },
    { s: "temizlik", ad: "Temizlik Şirketi", n: "05", k: "" },
    { s: "tercume", ad: "Tercüme Bürosu", n: "19", k: "tercume ceviri yeminli" },
    { s: "terzi", ad: "Terzi", n: "14", k: "terzi tadilat dikis" },
    { s: "tesisat", ad: "Tesisat Servisi", n: "03", k: "" },
    { s: "tirnak-studyo", ad: "Tırnak Stüdyosu", n: "08", k: "tirnak kirpik kas studyo manikur" },
    { s: "transfer", ad: "Transfer", n: "06", k: "transfer vip tasimacilik havalimani" },
    { s: "tur-organizasyon", ad: "Tur ve Organizasyon", n: "18", k: "tur organizasyon etkinlik gezi" },
    { s: "veteriner", ad: "Veteriner", n: "10", k: "" },
    { s: "yazici-servis", ad: "Yazıcı Servisi", n: "17", k: "yazici fotokopi toner servis" },
    { s: "yoga-dans", ad: "Yoga ve Dans", n: "13", k: "yoga dans okulu pilates" },
    { s: "yuzme-kursu", ad: "Yüzme Kursu", n: "13", k: "yuzme kursu havuz yuzme" }
  ];
  var ILCE = { 'çankaya': 'Ankara', 'keçiören': 'Ankara', 'yenimahalle': 'Ankara', 'mamak': 'Ankara', 'etimesgut': 'Ankara', 'sincan': 'Ankara', 'altındağ': 'Ankara', 'pursaklar': 'Ankara', 'gölbaşı': 'Ankara', 'polatlı': 'Ankara', 'kadıköy': 'İstanbul', 'beşiktaş': 'İstanbul', 'üsküdar': 'İstanbul', 'şişli': 'İstanbul', 'ataşehir': 'İstanbul', 'maltepe': 'İstanbul', 'kartal': 'İstanbul', 'pendik': 'İstanbul', 'bakırköy': 'İstanbul', 'beylikdüzü': 'İstanbul', 'esenyurt': 'İstanbul', 'sarıyer': 'İstanbul', 'fatih': 'İstanbul', 'bağcılar': 'İstanbul', 'başakşehir': 'İstanbul', 'bornova': 'İzmir', 'karşıyaka': 'İzmir', 'konak': 'İzmir', 'buca': 'İzmir', 'bayraklı': 'İzmir', 'çiğli': 'İzmir', 'gaziemir': 'İzmir', 'nilüfer': 'Bursa', 'osmangazi': 'Bursa', 'yıldırım': 'Bursa', 'muratpaşa': 'Antalya', 'konyaaltı': 'Antalya', 'kepez': 'Antalya', 'seyhan': 'Adana', 'çukurova': 'Adana', 'selçuklu': 'Konya', 'meram': 'Konya', 'karatay': 'Konya', 'şahinbey': 'Gaziantep', 'şehitkamil': 'Gaziantep' };
  var IZMIR = ['Bornova', 'Konak', 'Karşıyaka', 'Buca', 'Bayraklı', 'Çiğli'];
  var ILCELER = { 'Ankara': ['Çankaya', 'Keçiören', 'Yenimahalle', 'Mamak', 'Etimesgut', 'Sincan'], 'İstanbul': ['Kadıköy', 'Beşiktaş', 'Üsküdar', 'Şişli', 'Ataşehir', 'Bakırköy'], 'İzmir': IZMIR, 'Bursa': ['Nilüfer', 'Osmangazi', 'Yıldırım', 'Mudanya', 'Gemlik', 'İnegöl'], 'Antalya': ['Muratpaşa', 'Konyaaltı', 'Kepez', 'Lara', 'Alanya', 'Manavgat'], 'Adana': ['Seyhan', 'Çukurova', 'Yüreğir', 'Sarıçam', 'Ceyhan', 'Kozan'], 'Konya': ['Selçuklu', 'Meram', 'Karatay', 'Ereğli', 'Akşehir', 'Beyşehir'], 'Gaziantep': ['Şahinbey', 'Şehitkamil', 'Nizip', 'İslahiye', 'Oğuzeli', 'Araban'] };
  var PALET = [
    { k: 'tema', ad: 'Temanın kendi rengi' },
    { k: 'kirmizi', ad: 'Kırmızı', ac: '#c0392b', dk: '#2a1210', sf: '#f8eeec', ad2: '#e8604f' },
    { k: 'turuncu', ad: 'Turuncu', ac: '#c2410c', dk: '#2a170c', sf: '#f9f0e8', ad2: '#f0803c' },
    { k: 'altin', ad: 'Altın', ac: '#9a6b12', dk: '#241c0c', sf: '#f8f3e6', ad2: '#d9a441' },
    { k: 'yesil', ad: 'Yeşil', ac: '#1b7a4b', dk: '#0f2a1d', sf: '#ebf5ef', ad2: '#4cc08a' },
    { k: 'petrol', ad: 'Petrol', ac: '#0f766e', dk: '#0c2a29', sf: '#e9f4f3', ad2: '#3cc4b8' },
    { k: 'mavi', ad: 'Mavi', ac: '#1d5fd0', dk: '#0e1f3d', sf: '#eaf0fb', ad2: '#5b97f2' },
    { k: 'mor', ad: 'Mor', ac: '#7d3c98', dk: '#23102d', sf: '#f4ecf8', ad2: '#b779d4' },
    { k: 'bordo', ad: 'Bordo', ac: '#8e2438', dk: '#2a0f16', sf: '#f8ecee', ad2: '#d25a72' },
    { k: 'antrasit', ad: 'Antrasit', ac: '#2b3440', dk: '#12161b', sf: '#eef0f3', ad2: '#8a99ad' }
  ];
  var OZEL = [
    { k: 'randevu', ad: 'Online randevu', ac: 'Müşteri tarih ve saat seçip randevu alır, size bildirim düşer.', a: 'randevu rezervasyon' },
    { k: 'siparis', ad: 'Online sipariş ve ödeme', ac: 'Ürün veya hizmet sepete eklenir, kartla ödenir.', a: 'siparis odeme sepet satis e-ticaret eticaret kredi karti' },
    { k: 'fiyat', ad: 'Fiyat listesi', ac: 'Hizmet ve ürün fiyatları düzenlenebilir bir listede durur.', a: 'fiyat liste ucret tarife' },
    { k: 'galeri', ad: 'Fotoğraf galerisi', ac: 'Yaptığınız işlerin fotoğrafları albümlerde gösterilir.', a: 'galeri foto resim portfolyo calisma' },
    { k: 'whatsapp', ad: 'WhatsApp hattı', ac: 'Ziyaretçi tek dokunuşla size WhatsApp’tan yazar.', a: 'whatsapp watsap mesaj' },
    { k: 'blog', ad: 'Blog ve SEO yazıları', ac: 'Google’da bulunmanızı sağlayan bilgi yazıları eklenir.', a: 'blog yazi makale seo google' },
    { k: 'yorum', ad: 'Müşteri yorumları', ac: 'Memnun müşterilerin gerçek yorumları sitede yer alır.', a: 'yorum degerlendirme referans' },
    { k: 'harita', ad: 'Harita ve yol tarifi', ac: 'Adresiniz haritada gösterilir, yol tarifi tek dokunuşla açılır.', a: 'harita adres konum yol tarifi' }
  ];
  var HEP = ['Telefonda ve bilgisayarda düzgün açılır', 'Ücretsiz güvenli bağlantı (https)', 'Google’a uygun yapı (SEO)', 'Kendi yönetim paneliniz'];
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

  var GENEL = /^(salon|salonu|servis|servisi|kurs|kursu|okul|okulu|studyo|merkezi|merkez|ofisi|ofis|buro|burosu|bakim|ve|ile|icin|site|sitesi|organizasyon|temizlik|tamir|tamiri|sahne|ekipman|yikama|kaplama|musteri|market)$/;
  function sektorBul(metin) {
    var t = ' ' + dz(metin) + ' ', en = null, skor = 0;
    SEKTORLER.forEach(function (x) {
      var p = 0;
      (x.k + ' ' + x.ad).split(' ').forEach(function (w) { w = dz(w); if (w.length > 2 && !GENEL.test(w) && t.indexOf(w) > -1) p += w.length > 4 ? 2 : 1; });
      if (t.indexOf(dz(x.ad)) > -1) p += 3;
      if (p > skor) { skor = p; en = x; }
    });
    return en;
  }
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
  function ozelBul(metin) {
    var t = ' ' + dz(metin) + ' ';
    return OZEL.filter(function (o) { return o.a.split(' ').some(function (w) { return w.length > 3 && t.indexOf(w) > -1; }); }).map(function (o) { return o.k; });
  }
  function coz(metin, firmaAlan, sec) {
    var sk = sektorBul(metin), th = sk ? TEMALAR.filter(function (x) { return x.n === sk.n; })[0] : temaBul(metin), yer = yerBul(metin), firma = (firmaAlan || '').trim() || firmaBul(metin);
    sec = sec || {};
    var o = (sec.o && sec.o.length) ? sec.o : ozelBul(metin);
    return { tema: th ? th.n : '', sek: sk ? sk.s : '', firma: firma.slice(0, 40), ilce: yer.ilce, il: yer.il, o: o, r: sec.r || '', rSecildi: !!sec.r, s: sec.s || '', y: sec.y || '', g: sec.g || gBul(metin), v: sec.v || '' };
  }
  function sekt(c) { return c && c.sek ? SEKTORLER.filter(function (x) { return x.s === c.sek; })[0] : null; }
  function ad(c) { // firma yazılmadıysa yer + sektör kısaltmasından ad türet
    var th = TEMALAR.filter(function (x) { return x.n === c.tema; })[0];
    if (c.firma) return c.firma;
    if (!th) return '';
    var sx = sekt(c);
    return c.ilce ? c.ilce + ' ' + (sx ? sx.ad : th.ek) : (sx ? sx.ad : th.marka);
  }
  var G_ANAHTAR = [['minimalizm', /minimal/], ['maksimalizm', /maksimal/], ['futuristik', /f[uü]t[uü]ristik|gelecek/], ['vektor', /vekt[oö]r/], ['kolaj', /kolaj/], ['retro', /retro|nostalji/], ['siberpunk', /siberpunk|cyberpunk/], ['popart', /pop\s?art/], ['cam', /cam efekt|glass/], ['kil', /\bkil\b|clay/], ['piksel', /piksel|pixel/], ['editoryal', /editoryal|dergi/], ['y2k', /y2k/], ['isvicre', /isvi[cç]re|swiss/], ['surreal', /s[uü]rreal/], ['bohem', /bohem/], ['viktoryen', /viktoryen|victorian/], ['grafiti', /grafiti|graffiti/], ['aurora', /aurora/], ['elyazisi', /el yaz[iı]s[iı]|elyaz[iı]s[iı]/]];
  function gBul(m) { var t = String(m || '').toLocaleLowerCase('tr'); for (var i = 0; i < G_ANAHTAR.length; i++) if (G_ANAHTAR[i][1].test(t)) return G_ANAHTAR[i][0]; return ''; }
  function url(c, metin) {
    var q = ['t=' + encodeURIComponent(c.tema || ''), 'k=' + encodeURIComponent(c.sek || ''), 'f=' + encodeURIComponent(c.firma || ''), 'i=' + encodeURIComponent(c.ilce || ''), 'l=' + encodeURIComponent(c.il || ''), 'm=' + encodeURIComponent(String(metin || '').slice(0, 400)), 'o=' + encodeURIComponent((c.o || []).join(',')), 'r=' + encodeURIComponent(c.r || ''), 's=' + encodeURIComponent(c.s || ''), 'y=' + encodeURIComponent(c.y || ''), 'g=' + encodeURIComponent(c.g || ''), 'rs=' + (c.rSecildi ? 1 : ''), 'v=' + encodeURIComponent(c.v || '')];
    return '/site-onizleme.html?' + q.join('&');
  }

  /* Önizleme sayfasındaki iframe'e uygula: adı, yeri ve örnek telefonu kişiselleştir */
  function bolgeler(c) { // kullanıcının ilinden altı ilçe/semt; yazdığı ilçe başa gelir
    var il = c.il || (c.ilce && ILCE[c.ilce.toLocaleLowerCase('tr')]) || '';
    var l = (ILCELER[il] || ['Merkez', 'Çarşı', 'Yeni Mahalle', 'Cumhuriyet Mah.', 'Atatürk Mah.', 'Sanayi']).slice();
    if (c.ilce) { l = l.filter(function (x) { return dz(x) !== dz(c.ilce); }); l.unshift(c.ilce); }
    return l.slice(0, 6);
  }
  function renkUygula(doc, key) {
    if (!doc || !doc.head) return;
    var e = doc.getElementById('sk-renk'); if (e) e.remove();
    var p = PALET.filter(function (x) { return x.k === key; })[0];
    if (!p || !p.ac) return;
    var koyu = false;
    try { var m = (doc.defaultView.getComputedStyle(doc.body).backgroundColor || '').match(/\d+/g) || [255, 255, 255]; koyu = (0.299 * m[0] + 0.587 * m[1] + 0.114 * m[2]) < 110; } catch (x) { }
    var ac = koyu ? p.ad2 : p.ac;
    var css = ':root{--ac:' + ac + '!important;--act:' + ac + '!important;' + (koyu ? '' : '--dk:' + p.dk + '!important;--sf:' + p.sf + '!important;') + '}';
    var st = doc.createElement('style'); st.id = 'sk-renk'; st.textContent = css; doc.head.appendChild(st);
  }

  /* Stil: animasyon paketi + yazı tipi çifti. Her önizleme farklı açılsın diye tohumdan seçilir. */
  var STILLER = [
    { k: 'sakin', ad: 'Sakin' },
    { k: 'canli', ad: 'Canlı' },
    { k: 'dinamik', ad: 'Dinamik' },
    { k: 'sinema', ad: 'Sinema' }
  ];
  var FONTLAR = [
    { k: 'tema', ad: 'Temanın yazısı' },
    { k: 'serif', ad: 'Klasik', h: '"Playfair Display",Georgia,serif', b: 'Inter,system-ui,sans-serif', g: 'Playfair+Display:wght@600;700;800&family=Inter:wght@400;500;600' },
    { k: 'modern', ad: 'Modern', h: '"Space Grotesk",system-ui,sans-serif', b: 'Inter,system-ui,sans-serif', g: 'Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600' },
    { k: 'zarif', ad: 'Zarif', h: '"DM Serif Display",Georgia,serif', b: '"DM Sans",system-ui,sans-serif', g: 'DM+Serif+Display&family=DM+Sans:wght@400;500;700' },
    { k: 'yuvarlak', ad: 'Yumuşak', h: '"Fraunces",Georgia,serif', b: 'Manrope,system-ui,sans-serif', g: 'Fraunces:wght@600;800&family=Manrope:wght@400;500;700' },
    { k: 'guclu', ad: 'Güçlü', h: '"Sora",system-ui,sans-serif', b: 'Inter,system-ui,sans-serif', g: 'Sora:wght@600;800&family=Inter:wght@400;500;600' }
  ];
  function rast(a) { return a[Math.floor(Math.random() * a.length)]; }
  function varsayStil(c) { // hiçbir şey seçilmediyse her seferinde farklı bir kombinasyon
    if (!c.s) c.s = rast(STILLER.slice(1)).k;
    if (!c.y) c.y = Math.random() < .6 ? rast(FONTLAR.slice(1)).k : '';
    if (c.r === undefined || c.r === null || c.r === '' ) { if (!c.rSecildi && Math.random() < .7) c.r = rast(PALET.slice(1)).k; }
    return c;
  }
  var STIL_CSS = {
    ortak: '.sk-rv{opacity:0;transform:translateY(26px);transition:opacity .7s cubic-bezier(.2,.7,.2,1),transform .7s cubic-bezier(.2,.7,.2,1);transition-delay:var(--skd,0s)}.sk-rv.sk-in{opacity:1;transform:none}.sk-pb{position:fixed;left:0;top:0;height:3px;width:100%;transform-origin:0 50%;transform:scaleX(0);background:var(--ac,#e8502b);z-index:99}',
    canli: '.b,.btn,button,a[class*=b]{transition:transform .2s,box-shadow .2s,background-color .2s}.b:hover,.btn:hover{transform:translateY(-2px);box-shadow:0 8px 20px -8px rgba(0,0,0,.4)}.zn-c,blockquote,.st li,.tm>div,.gl img{transition:transform .35s,box-shadow .35s}.zn-c:hover,blockquote:hover,.tm>div:hover{transform:translateY(-5px);box-shadow:0 18px 36px -18px rgba(0,0,0,.35)}.gl img:hover{transform:scale(1.04)}.hd h2{position:relative}.hd h2:after{content:"";display:block;width:0;height:3px;background:var(--ac,#e8502b);margin-top:12px;transition:width .8s .2s}.sk-in .hd h2:after,.hd.sk-in h2:after{width:56px}',
    dinamik: '.sk-kb{animation:skkb 16s ease-in-out infinite alternate}@keyframes skkb{from{transform:scale(1)}to{transform:scale(1.09)}}.gl,.zn-ab>img{overflow:hidden}.sk-tk{overflow:hidden;white-space:nowrap;background:var(--dk,#111);color:#fff;padding:14px 0;font-weight:700;letter-spacing:.02em}.sk-tk div{display:inline-block;animation:sktk 38s linear infinite}.sk-tk span{margin:0 26px}.sk-tk span:after{content:"\\2726";margin-left:52px;color:var(--ac,#e8502b)}@keyframes sktk{to{transform:translateX(-50%)}}.zn-c svg{transition:transform .5s}.zn-c:hover svg{transform:rotate(-8deg) scale(1.15)}',
    sinema: '.sk-kb{animation:skkb 22s ease-in-out infinite alternate}@keyframes skkb{from{transform:scale(1.02)}to{transform:scale(1.14)}}.gl,.zn-ab>img{overflow:hidden}.sk-w{display:inline-block;opacity:0;transform:translateY(.6em);animation:skw .8s cubic-bezier(.2,.7,.2,1) forwards;animation-delay:calc(var(--i)*70ms+200ms)}@keyframes skw{to{opacity:1;transform:none}}.sec{position:relative}.sk-rv{transform:translateY(46px) scale(.98);transition-duration:1s}.sk-rv.sk-in{transform:none}.zn-c,blockquote,.tm>div{transition:transform .4s,box-shadow .4s}.zn-c:hover,blockquote:hover,.tm>div:hover{transform:translateY(-6px)}'
  };
  function stilUygula(doc, c) {
    if (!doc || !doc.head || !doc.body) return;
    var win = doc.defaultView, st = c.s || 'sakin';
    if (window.TasarimDil) window.TasarimDil.uygula(doc, c.g || '');
    if (win.__skm) { win.__skm.forEach(function (f) { try { f(); } catch (e) { } }); }
    win.__skm = [];
    ['sk-stil', 'sk-yazi', 'sk-yaziL'].forEach(function (i) { var e = doc.getElementById(i); if (e) e.remove(); });
    [].forEach.call(doc.querySelectorAll('.sk-tk,.sk-pb'), function (e) { e.remove(); });
    [].forEach.call(doc.querySelectorAll('.sk-rv,.sk-in,.sk-kb'), function (e) { e.classList.remove('sk-rv', 'sk-in', 'sk-kb'); });
    // yazı tipi
    var f = FONTLAR.filter(function (x) { return x.k === c.y; })[0];
    if (f && f.h) {
      var l = doc.createElement('link'); l.id = 'sk-yaziL'; l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis.com/css2?family=' + f.g + '&display=swap'; doc.head.appendChild(l);
      var y = doc.createElement('style'); y.id = 'sk-yazi'; y.textContent = 'h1,h2,h3,h4,.hd h2{font-family:' + f.h + '!important}body,p,li,input,button,summary{font-family:' + f.b + '}'; doc.head.appendChild(y);
    }
    if (st === 'sakin') return;
    var azalt = win.matchMedia && win.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (azalt) return;
    var cs = doc.createElement('style'); cs.id = 'sk-stil'; cs.textContent = STIL_CSS.ortak + (STIL_CSS[st] || ''); doc.head.appendChild(cs);
    // ilerleme çubuğu
    var pb = doc.createElement('div'); pb.className = 'sk-pb'; doc.body.appendChild(pb);
    var rafP = 0;
    function kaydir() { if (rafP) return; rafP = win.requestAnimationFrame(function () { rafP = 0; var h = doc.documentElement.scrollHeight - win.innerHeight; pb.style.transform = 'scaleX(' + (h > 0 ? Math.min(1, win.scrollY / h) : 0) + ')'; var im = doc.querySelector('.h img,.h picture img'); if (im && st !== 'canli') im.style.translate = '0 ' + Math.round(Math.min(win.scrollY, 600) * .12) + 'px'; }); }
    win.addEventListener('scroll', kaydir, { passive: true }); kaydir();
    win.__skm.push(function () { win.removeEventListener('scroll', kaydir); });
    // görünürken belirme
    var hedef = doc.querySelectorAll('main .sec .hd,main .sec .w>*:not(.hd),.zn-c,.st li,.gl img,blockquote,details,.tm>div,.cta .w>*,footer .fg>div');
    var io = new win.IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('sk-in'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -8% 0px', threshold: .08 });
    [].forEach.call(hedef, function (e, i) { e.classList.add('sk-rv'); e.style.setProperty('--skd', ((i % 4) * .08) + 's'); io.observe(e); });
    win.__skm.push(function () { io.disconnect(); });
    // Ken Burns
    if (st === 'dinamik' || st === 'sinema') { [].forEach.call(doc.querySelectorAll('.h img,.h picture img,.gl img,.zn-ab>img'), function (e) { e.classList.add('sk-kb'); }); }
    // kayan şerit: hizmet adları
    if (st === 'dinamik') {
      var ad = {}, liste = []; [].forEach.call(doc.querySelectorAll('main .sec h3'), function (h) { var t = (h.textContent || '').trim(); if (t.length > 2 && t.length < 34 && !ad[t]) { ad[t] = 1; liste.push(t); } });
      var hero = doc.querySelector('main > .h,main > header,.h');
      if (liste.length > 3 && hero && hero.parentNode) {
        var tk = doc.createElement('div'); tk.className = 'sk-tk'; tk.setAttribute('aria-hidden', 'true');
        var in1 = liste.slice(0, 8).map(function (t) { return '<span></span>'; }).join(''), d = doc.createElement('div');
        liste.slice(0, 8).concat(liste.slice(0, 8)).forEach(function (t) { var sp = doc.createElement('span'); sp.textContent = t; d.appendChild(sp); });
        tk.appendChild(d); hero.parentNode.insertBefore(tk, hero.nextSibling);
      }
    }
    // sinema: ilk başlık kelime kelime
    if (st === 'sinema') {
      var h1 = doc.querySelector('h1');
      if (h1 && !h1.children.length) { var w = h1.textContent.trim().split(/\s+/); h1.textContent = ''; w.forEach(function (k, i) { var sp = doc.createElement('span'); sp.className = 'sk-w'; sp.style.setProperty('--i', i); sp.textContent = k + (i < w.length - 1 ? ' ' : ''); h1.appendChild(sp); }); }
    }
  }

  /* Versiyon 1-2-3: aynı temanın hero yerleşimi, yazı çifti ve köşe yuvarlaklığı değişir (Wesiva V1/V2/V3 gibi) */
  var VARYANT = { // tema hero sınıfı → alternatif yerleşimler
    giant: ['split', 'poster'], over: ['split', 'poster'], split: ['giant', 'poster'], poster: ['giant', 'split'],
    arch: ['giant', 'split'], tall: ['giant', 'split'], frame: ['giant', 'split'], bento: ['giant', 'split']
  };
  var VAR_AD = { 'giant': 'Tam ekran', 'split': 'Bölünmüş', 'poster': 'Afiş' };
  var VAR_FONT = { '2': 'serif', '3': 'modern' };
  var VAR_R = { '1': '', '2': '4px', '3': '22px' };
  function dongu(a, cur, adim) { var i = a.indexOf(cur); return a[((i < 0 ? 0 : i) + adim) % a.length]; }
  function sayfaVaryant(doc, v) { // üst menü, başlık düzeni, kart biçimi, alt bilgi: sayfanın geri kalanı da versiyona göre değişir
    var adim = v === '2' ? 1 : 2, i;
    var hd = doc.querySelector('header.top');
    if (hd) { var nv = ['nv-pill', 'nv-centered']; var cur = nv.filter(function (k) { return hd.classList.contains(k); })[0];
      if (cur) { hd.classList.remove(cur); hd.classList.add(v === '2' ? dongu(nv, cur, 1) : cur); } }
    var K = ['k-tiles', 'k-rows', 'k-nums'];
    doc.querySelectorAll('.cards').forEach(function (e) {
      var cur = K.filter(function (k) { return e.classList.contains(k); })[0];
      if (cur) { e.classList.remove(cur); e.classList.add(dongu(K, cur, adim)); } });
    var HD = ['', 'center', 'split', 'num'];
    doc.querySelectorAll('.sec .hd').forEach(function (e, n) {
      HD.forEach(function (k) { if (k) e.classList.remove(k); });
      var k = v === '2' ? (n % 2 ? 'num' : 'center') : (n % 2 ? 'center' : 'split'); e.classList.add(k); });
    if (v === '2') doc.querySelectorAll('.sec').forEach(function (e, n) { e.classList.toggle('sf', n % 2 === 1); });
    var ft = doc.querySelector('footer');
    if (ft) { if (ft.classList.contains('f-light')) { ft.classList.remove('f-light'); ft.classList.add('f-big'); } else if (ft.classList.contains('f-big')) { ft.classList.remove('f-big'); ft.classList.add('f-light'); } }
  }
  /* Dünya temaları: 1/2/3 versiyon heroyu başka kompozisyona taşır (öğeler taşınır, olay bağları korunur) */
  function dunyaVaryant(doc, h, v) {
    var L = ['A', 'B', 'C', 'D', 'E', 'F'], m = (h.className.match(/\bh([A-F])\b/) || [])[1];
    if (!m) return false;
    var t = L[(L.indexOf(m) + (v === '2' ? 2 : 4)) % 6];
    var h1 = h.querySelector('h1'), lead = h.querySelector('.lead'), act = h.querySelector('form.fm') || h.querySelector('.row'), vid = h.querySelector('video'), wg = h.querySelector('.wg');
    function el(tag, cls, kids) { var e = doc.createElement(tag); if (cls) e.className = cls; (kids || []).forEach(function (k) { if (k) e.appendChild(k); }); return e; }
    var w, tx;
    h.innerHTML = '';
    if (t === 'A') { h.appendChild(el('div', 'tx', [h1, lead, act])); h.appendChild(el('div', 'md', [vid])); if (wg) h.appendChild(wg); }
    else if (t === 'B') { if (vid) h.appendChild(vid); h.appendChild(el('div', 'w', [h1, el('div', 'bt', [el('div', '', [lead, act]), wg])])); }
    else if (t === 'C') { h.appendChild(el('div', 'w', [el('div', 'tx', [h1, lead, act]), el('div', 'ob', [wg, el('div', 'ph', [vid])])])); }
    else if (t === 'D') { h.appendChild(el('div', 'w', [el('div', 'tx', [h1, lead, wg, act]), el('div', 'fr', [vid])])); }
    else if (t === 'E') { h.appendChild(el('div', 'w g', [el('div', 'tx', [h1, lead, act]), wg])); h.appendChild(el('div', 'strip', [vid])); }
    else { h.appendChild(el('div', 'w', [h1, el('div', 'g', [el('div', 'ins', [vid]), el('div', '', [lead, act]), wg])])); }
    h.className = 'h h' + t + ' on'; h.setAttribute('data-sk-v', v);
    if (vid) { try { vid.muted = true; vid.play(); } catch (x) { } }
    return true;
  }
  function varyantUygula(doc, c) {
    var v = String(c && c.v || '1');
    if (v === '1' || !doc || !doc.body) return;
    if (!doc.body.getAttribute('data-sk-pv')) { doc.body.setAttribute('data-sk-pv', v); try { sayfaVaryant(doc, v); } catch (x) { } }
    var h = doc.querySelector('section.h'); if (!h || h.getAttribute('data-sk-v')) return;
    if (dunyaVaryant(doc, h, v)) return;
    var m = (h.className.match(/h-([a-z]+)/) || [])[1], alt = VARYANT[m]; if (!alt) return;
    var yer = alt[v === '2' ? 0 : 1];
    var h1 = h.querySelector('h1'), lead = h.querySelector('.lead'), form = h.querySelector('form.fm'), row = h.querySelector('.row');
    var vid = h.querySelector('video.bgv'), img = h.querySelector('img');
    if (!h1) return;
    var medya = vid ? vid.outerHTML : (img ? img.outerHTML : '');
    var act = form ? form.outerHTML : (row ? row.outerHTML : '');
    if (form && yer === 'giant') act = act.replace('class="fm"', 'class="fm dk"');
    var t = '<h1>' + h1.innerHTML + '</h1>' + (lead ? '<p class="lead">' + lead.innerHTML + '</p>' : '');
    var html;
    if (yer === 'giant') html = medya + '<div class="shade b"></div><div class="w in">' + t + act + '</div>';
    else if (yer === 'split') html = '<div class="w g2"><div class="htx in">' + t + act + '</div><div class="hpic">' + medya + '</div></div>';
    else html = '<div class="pt"><div class="pi in">' + t + act + '</div></div><div class="pv">' + medya + '</div>';
    h.className = 'h h-' + yer; h.setAttribute('data-sk-v', v); h.innerHTML = html;
    h.querySelectorAll('.in').forEach(function (e) { e.classList.add('go'); });
    h.querySelectorAll('video').forEach(function (e) { try { e.muted = true; e.play(); } catch (x) { } });
    var st = doc.getElementById('sk-var') || doc.createElement('style'); st.id = 'sk-var';
    st.textContent = ':root{--r:' + (VAR_R[v] || '12px') + '!important}.h[data-sk-v] .pi,.h-giant[data-sk-v]>.w.in,.h-split[data-sk-v] .htx{padding-top:clamp(84px,9vw,112px)}';
    doc.head.appendChild(st);
    var f = FONTLAR.filter(function (x) { return x.k === VAR_FONT[v]; })[0];
    if (f && (!c.y || c.y === 'tema')) { c.y = f.k; }
  }

  /* Sektör kaplaması: temanın kendi sektörü değilse, sektöre özel fotoğraf ve metni yerleştirir */
  function foto(id, w, h) { return 'https://images.pexels.com/photos/' + id + '/pexels-photo-' + id + '.jpeg?auto=compress&cs=tinysrgb&w=' + w + '&h=' + h + '&fit=crop'; }
  function sektorKapla(doc, sx, th) {
    var V = window.SektorVeri && sx && window.SektorVeri[sx.s];
    if (!V || sx.ad === th.ek || doc.body.getAttribute('data-sk-sek')) return;
    doc.body.setAttribute('data-sk-sek', sx.s);
    var F = V.f, fi = 0;
    function sonraki() { return F[(fi++) % F.length]; }
    // hero: video yerine sektör fotoğrafı, başlık ve giriş
    var hero = doc.querySelector('section.h, .h');
    if (hero) {
      var hf = F[0];
      hero.querySelectorAll('video').forEach(function (v) {
        v.pause && v.pause();
        [].slice.call(v.querySelectorAll('source')).forEach(function (so) { so.remove(); });
        v.removeAttribute('src'); v.setAttribute('poster', foto(hf, 1600, 900));
        v.style.objectFit = 'cover';
      });
      hero.querySelectorAll('img').forEach(function (im, i) {
        if (/pexels/.test(im.getAttribute('src') || '')) { var id = F[i % 3]; im.setAttribute('src', foto(id, 1000, 1000)); im.removeAttribute('srcset'); }
      });
      hero.querySelectorAll('[style*="images.pexels.com"]').forEach(function (e) {
        e.style.backgroundImage = e.style.backgroundImage.replace(/url\([^)]*pexels[^)]*\)/, 'url(' + foto(hf, 1600, 900) + ')');
      });
      var h1 = hero.querySelector('h1'); if (h1) { h1.textContent = V.h; }
      var lead = hero.querySelector('.lead, p'); if (lead) lead.textContent = V.g;
    }
    // hizmet kartları: .cards > .card, .prg > .pc, .cat > a
    var kartlar = [].slice.call(doc.querySelectorAll('.cards > *, .prg > .pc, .cat > a')).filter(function (e) { return !hero || !hero.contains(e); });
    var ilk = kartlar.filter(function (e) { return e.parentNode === (kartlar[0] && kartlar[0].parentNode); });
    ilk.forEach(function (k, i) {
      var d = V.k[i % V.k.length], id = F[(i + 1) % F.length];
      var im = k.querySelector('img');
      if (im) { im.setAttribute('src', foto(id, 700, 500)); im.setAttribute('alt', d[0]); }
      else if (k.style && /pexels/.test(k.getAttribute('style') || '')) k.style.backgroundImage = k.style.backgroundImage.replace(/url\([^)]*\)(?!.*url)/, 'url(' + foto(id, 600, 700) + ')');
      var h3 = k.querySelector('h3, b'); if (h3) h3.textContent = d[0];
      var p = k.querySelector('p'); if (p) p.textContent = d[1];
      var fb = k.querySelector('.pr b, div > b'); if (fb) fb.textContent = d[2];
      if (k.getAttribute('data-n')) { k.setAttribute('data-n', d[0]); k.setAttribute('data-p', d[2]); k.setAttribute('data-img', foto(id, 300, 360)); }
    });
    // "neden biz" kutuları
    doc.querySelectorAll('.zn-g').forEach(function (g) {
      [].slice.call(g.querySelectorAll('.zn-c')).forEach(function (c, i) {
        var d = V.n[i % V.n.length], h = c.querySelector('h3'), p = c.querySelector('p');
        if (h) h.textContent = d[0]; if (p) p.textContent = d[1];
      });
    });
    // temanın kendi sektörüne ait kalıntılar: marka şeridi, arıza/servis dili
    doc.querySelectorAll('section.br, .br').forEach(function (e) { e.remove(); });
    var MAP = [[/Marka seçin/g, 'Adınız'], [/Arıza nedir\?/g, 'Ne istiyorsunuz?'], [/Arıza bildir/g, 'Randevu al'], [/Servis iste/g, 'Randevu al'], [/Servis talebi/g, 'Randevu'], [/Servis takip/g, 'Hizmetler'], [/Servis iste →/g, 'Randevu al →'], [/Arıza kaydı/g, 'Talep'], [/Servis çağır/g, 'Randevu al']];
    var tw = doc.createTreeWalker(doc.body, NodeFilter.SHOW_TEXT), tn, tl = [];
    while ((tn = tw.nextNode())) { if (tn.parentNode && !/^(SCRIPT|STYLE)$/.test(tn.parentNode.nodeName)) tl.push(tn); }
    tl.forEach(function (x) { var v = x.nodeValue; MAP.forEach(function (m) { v = v.replace(m[0], m[1]); }); if (v !== x.nodeValue) x.nodeValue = v; });
    doc.querySelectorAll('[placeholder],[aria-label],[alt],[title]').forEach(function (e) {
      ['placeholder', 'aria-label', 'alt', 'title'].forEach(function (a) { var v = e.getAttribute(a); if (!v) return; var o = v; MAP.forEach(function (m) { v = v.replace(m[0], m[1]); }); if (v !== o) e.setAttribute(a, v); });
    });
    // kalan Pexels görselleri (galeri vb.) sektör fotoğraflarıyla dönsün
    var kalan = [].slice.call(doc.querySelectorAll('img[src*="images.pexels.com"]')).filter(function (im) { return !(hero && hero.contains(im)) && !ilk.some(function (k) { return k.contains(im); }); });
    kalan.forEach(function (im, i) {
      var m = (im.getAttribute('src') || '').match(/w=(\d+)&h=(\d+)/);
      im.setAttribute('src', foto(F[(i + 2) % F.length], m ? m[1] : 700, m ? m[2] : 500));
    });
  }

  function uyarla(doc, c) {
    var th = TEMALAR.filter(function (x) { return x.n === c.tema; })[0];
    if (!th || !doc || !doc.body) return;
    var yeni = ad(c), yer = c.ilce && c.il ? c.ilce + ' / ' + c.il : (c.ilce || c.il || '');
    var sx = sekt(c), esk = th.marka, escHtml = esk.replace(/&/g, '&amp;');
    var bol = bolgeler(c), nere = c.il || c.ilce || '', harita = {};
    IZMIR.forEach(function (x, i) { harita[x] = bol[i % bol.length]; });
    var izRe = new RegExp('\\b(' + IZMIR.join('|') + ')\\b', 'g');
    function degis(s) {
      s = s.split(esk).join(yeni).split(escHtml).join(yeni);
      s = s.replace(/Atatürk Cad\. No:12,\s*/g, '').replace(/Bornova \/ İzmir/g, yer || 'Şehrinizde');
      s = s.replace(/0532 000 00 00/g, 'Hemen arayın');
      if (sx && sx.ad !== th.ek) { s = s.split(th.sektor).join(sx.ad).split(th.ek).join(sx.ad); }
      if (yer) { s = s.replace(izRe, function (x) { return harita[x]; }); s = s.replace(/İzmir genelinde/g, (nere || 'Şehir') + ' genelinde').replace(/İzmir/g, nere); }
      return s;
    }
    var w = doc.createTreeWalker(doc.body, NodeFilter.SHOW_TEXT), n, liste = [];
    while ((n = w.nextNode())) { if (n.parentNode && !/^(SCRIPT|STYLE)$/.test(n.parentNode.nodeName)) liste.push(n); }
    liste.forEach(function (x) { var v = degis(x.nodeValue); if (v !== x.nodeValue) x.nodeValue = v; });
    doc.querySelectorAll('[aria-label],[alt],[title],[placeholder],[data-ilce],option[value]').forEach(function (e) {
      ['aria-label', 'alt', 'title', 'placeholder', 'data-ilce', 'value'].forEach(function (a) { var v = e.getAttribute(a); if (v && degis(v) !== v) e.setAttribute(a, degis(v)); });
    });
    doc.title = degis(doc.title);
    varyantUygula(doc, c);
    renkUygula(doc, c.r);
    stilUygula(doc, c);
    sektorKapla(doc, sx, th);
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

  window.SiteKur = { VAR_AD: VAR_AD, varyantUygula: varyantUygula, SEKTORLER: SEKTORLER, sekt: sekt, STILLER: STILLER, FONTLAR: FONTLAR, varsayStil: varsayStil, stilUygula: stilUygula, TEMALAR: TEMALAR, PALET: PALET, OZEL: OZEL, HEP: HEP, coz: coz, ad: ad, url: url, uyarla: uyarla, renkUygula: renkUygula, baslik: baslik };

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
      var sec = { o: [].slice.call(f.querySelectorAll('[name=ozel]:checked')).map(function (x) { return x.value; }), r: (f.querySelector('[name=renk]:checked') || {}).value === 'surpriz' ? '' : ((f.querySelector('[name=renk]:checked') || {}).value || ''), s: (f.querySelector('[name=stil]:checked') || {}).value || '', g: (f.querySelector('[name=tasarim]:checked') || {}).value || '' };
      location.href = url(coz(m, fa.value, sec), m);
    });
  }
})();
