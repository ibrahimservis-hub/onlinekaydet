# OnlineKaydet AI görünümü denetimi

Tarih: 2026-12-10
Kapsam: `/home/claude/onlinekaydet/site` (530 HTML sayfası). Bu denetimde 5 sayfa tarayıcıda incelendi: `index.html`, `paketler-ozellikler.html`, `fiyatlar.html`, `bilgi-baslangic.html`, `sektor-kombi.html`. Görsel tasarıma dokunulmadı; yalnızca okuma, ölçüm ve ekran görüntüsü alındı.

Kullanılan kurallar: `anti-generic-ui` ve `ui-ux-pro-max` kontrol listeleri.

Ekran görüntüleri (`/tmp/audit/`):
- `vp-index-1440.png`, `vp-index-390.png`: ana sayfa ilk ekran
- `vp-paketler-ozellikler-1440.png`: paketler ilk ekran
- `vp-fiyatlar-1440.png`: fiyatlar ilk ekran
- `vp-sektor-kombi-1440.png`: kombi sektör sayfası ilk ekran
- `vp-bilgi-baslangic-1440.png`: bilgi bankası ilk ekran
- `index-1440.png`, `index-390.png` vb.: tam sayfa görüntüler. Bunlarda `IntersectionObserver` ile açılan bölümler (`gor` sınıfı) yüklenmediği için boş görünüyor. Bu bir tarama artefaktı; kesin hata olarak sayılmamalı.

Not: 390 px genişlikte yalnızca ana sayfa ve sektör sayfası ilk ekranı okundu. Diğer sayfaların mobil tam görünümü okunmadı.

---

## 1. Bulgular (önem sırasına göre)

### K1. Çerez kutusu hero alanını kapatıyor (kritik, görünür)
- Dosya: `/v9/cerez.js` (sayfalara enjekte ediliyor)
- Kanıt: `/tmp/audit/vp-index-1440.png`. Kutu sol altta hero metninin ortasını ve ilk CTA düğmelerini örtüyor. "Paket fiyatlarını görün" ve "... ve sipariş" düğmelerinin yalnızca parçaları görünüyor.
- Kanıt: `/tmp/audit/vp-index-390.png`. 390 px'te kutu "Ücretsiz sitenizi açın" düğmesinin üstüne biniyor.
- Kutu, paketler, fiyatlar, bilgi ve kombi sayfalarında da aynı konumda çıkıyor; ilk ekranın sol yarısını kapatıyor.
- Kutunun bütün sayfalarda yüklenip yüklenmediği sayılmadı; sayım yapılmalı.

### K2. Üç ayrı görsel dil aynı sitede (yüksek)
- Ana sayfa: lacivert hero (`#0f1a2e` civarı), beyaz yazı, mavi vurgu cümlesi. Başlık fontu `Bricolage Grotesque` (computed style ile doğrulandı).
- İç sayfalar (paketler, fiyatlar, bilgi, kombi): lavanta zemin `rgb(244, 230, 250)`, başlık rengi `rgb(46, 0, 87)` (koyu mor), font `Jost`, Futura yedek.
- Üst bilgi çubuğu turuncu (`#f27a1a` civarı), CTA'lar mor/siyah/pembe karışık.
- Sonuç: aynı site iki farklı tasarım sistemi gibi okunuyor. Bu, "şablon karışık" hissinin ana sebebi olabilir.
- Dosyalar: `/home/claude/onlinekaydet/site/index.html`, `paketler-ozellikler.html`, `fiyatlar.html`, `bilgi-baslangic.html`, `sektor-kombi.html`; stil dosyaları `/v9/renk.css`, `/v9/tum.css`, `/v9/nx-ic.css`, `/v9/ana-*.css`.

### K3. Mor (violet) vurgu iç sayfalarda baskın (yüksek, sahibin şikayeti)
- Kanıt: `/tmp/audit/vp-fiyatlar-1440.png`. "6 ay ücretsiz başlayın" düğmesi ve 1–12 ay çubuğunun aktif kısmı mor. Başlık ve zemin de mor tonlarında.
- Kanıt: `/tmp/audit/vp-bilgi-baslangic-1440.png`. Arama düğmesi ve "Hemen arayın" bağlantısı mor.
- Sayım: başlık rengi `2e0057` veya `Jost` kullanan HTML sayısı inline grep ile 1 çıktı; asıl stil dosyalarında olduğu için grep sonucu yanıltıcı. Stil dosyası düzeyinde sayım gerekiyor.
- Not: Anti-generic kuralı "violet/lavanta kaçın" diyor; bu bulgu o kuralla doğrudan çelişiyor.

### K4. Düğme sistemi tutarsız (yüksek)
- Kanıt: `/tmp/audit/vp-sektor-kombi-1440.png`. "Ücretsiz Dene" gri-slate dolgu, "Örneği gör" çerçeveli. Aynı sayfanın üst kısmında iki farklı birincil dil.
- Kanıt: `/tmp/audit/vp-fiyatlar-1440.png`. Mor dolgu düğme.
- Kanıt: `/tmp/audit/vp-index-1440.png`. Siyah "Ücretsiz başlayın", pembe "Sitenizi taşıyın", açık mavi "Sitenizi açın".
- Anti-generic kuralı: "bir düğme çifti, bir kart stili".

### K5. Aynı eylem için birden fazla CTA ve farklı metin (yüksek)
- Ana sayfa ilk ekranda (1440): üst çubukta "Üye girişi", "WhatsApp", "Sizi arayalım"; header'da "Sitenizi taşıyın" ve "Ücretsiz başlayın"; hero'da "Paket fiyatlarını görün" ve "Ürünlerinizi ve adreslerinizi birlikte taşıyalım"; sağ altta "Sizi arayalım" kutusu.
- 390 px'te alt sabit çubukta "Hemen ara" ve "Ücretsiz deneyin" var; hero'da "Ücretsiz sitenizi açın" ile aynı anlamda üçüncü bir ifade var.
- Sitede "Ücretsiz başlayın" metni 431 HTML dosyasında geçiyor (grep sayımı). Bu, kopya ve tekrar hissi veren ana kalıp.
- Anti-generic kuralı: "aynı eylemi bir ekranda ikiden fazla tekrarlama".

### K6. Ücretsiz ay mesajı tutarlı, ama tekrar çok (orta)
- Kontrol edilen 5 sayfada "6 ay" tutarlı. Çelişki bulunmadı: ana sayfa, fiyatlar, paketler, bilgi ve kombi "ilk 6 ay ücretsiz" diyor.
- Site genelinde "6 ay ücret..." ifadesi 2.766 kez geçiyor (grep). Her sayfada aynı kampanya cümlesi tekrar ediyor.
- Yıllık ödemede "2 ay bizden" ifadesi `evo-bulut-alternatifi.html`, `mikro-alternatifi.html`, `opwire-alternatifi.html` sayfalarında geçiyor. Bu ayrı bir indirimdir; ama "2 ay" ifadesi ücretsiz ayla karışabilir. Metin netleştirilmeli.
- Ana sayfa rozeti animasyon sırasında "4" ve "3" gösterdi (tam sayfa ekran görüntülerinde). Bu, sayaç animasyonunun ortasında alınan kare; kesin çelişki sayılmıyor, ama animasyon bitince "6" kalmalı, bu kontrol edilmeli.
- Ana sayfa hesaplayıcısında "1–6. ay ücretsiz" ve ayrıca "7–12. ay paket fiyatı" var; 10 sayfada aynı ifade geçiyor. Tutarlı.

### K7. Stok görünümlü ana hero görseli (orta)
- Kanıt: `/tmp/audit/vp-index-1440.png`. Gülümseyen çift ve laptop sahnesi; telefon mockup'ları üstünde. Bu tipik stok fotoğraf görünümü.
- Sahibin kuralı gerçek fotoğrafa izin veriyor, ama bu görselin kaynağı ve lisansı doğrulanmadı. Gerçek ürün ekranı veya servis fişi görüntüsü daha güven verici olabilir. Karar sahibinde.

### K8. Genel ikon ve işaret dili (orta)
- Kanıt: `/tmp/audit/vp-paketler-ozellikler-1440.png`. Hero'da dört beyaz kartta çizgi ikon (musluk, pano, kamera, monitör). Dekoratif kart kalıbı, gerçek ürün ekranı değil.
- Liste işaretleri "✓" metin karakteri: paketler 125 kez, fiyatlar 29 kez. Emoji değil ama genel bir ikon dili.
- Anti-generic ve ui-ux-pro-max: "gerçek ürün UI'ı", "emoji ikon yok, tutarlı SVG".

### K9. Sayfa içi boş ve yarım bloklar (orta)
- `/tmp/audit/vp-bilgi-baslangic-1440.png`. Sağ yarı tamamen boş; görsel yok. Liste maddeleri zayıf kontrastla soluk görünüyor.
- `/tmp/audit/vp-sektor-kombi-1440.png`. Hero'daki mock kartın üst bandı boş; "Müşteri" satırının üstünde beyaz bir alan var, yarım görünüyor.

### K10. Üst üste binen stil dosyaları (orta, bakım ve tutarsızlık riski)
- İç sayfalarda 12–17 CSS dosyası yükleniyor. Ana sayfada 18 `v9/*.css` dosyası.
- `eski-*.css` içeren 147 HTML dosyası var; `nx-*.css` ve `ana-*.css` ile birlikte yükleniyor. Çakışan kurallar tasarımın tutarsız görünmesinin teknik sebebi olabilir.
- Kanıt: `grep` ile `<link rel="stylesheet">` satırları (sayfa başına).

### K11. Kontrast (orta, kısmen doğrulandı)
- "KAYDET · TAKİP ET · BÜYÜ //" metni: 3.27:1 (paketler, fiyatlar, bilgi). WCAG AA için 4.5:1 gerekir. Ölçüm script ile yapıldı.
- Kombi sayfasında altı metin için 1.0–1.12 oranı çıktı. Bunlar büyük olasılıkla `gor` sınıfı geçişi sırasında ölçülen artefakt. Elle kontrol gerekiyor, kesin bulgu değil.

### K12. Dokunma hedefleri 44 px altı (orta)
- 390 px'te sayfa başına yaklaşık 60–70 bağlantı/düğme 44 px yüksekliğin altında. Ölçüm: `getBoundingClientRect` ile. Büyük kısmı menü ve alt bağlantılar.
- Yatay taşma yok: 390 ve 1440 px'te `scrollWidth` = `innerWidth` (5 sayfada da).

### K13. Sektör sayfaları aynı kalıptan (orta, tek sayfada doğrulandı)
- Sektör sayfası sayısı: 78. Kombi sayfası görüntüsünde hero + iki kolon + "1, 2" numaralı sorun kartları. Diğer 77 sayfa okunmadı; kalıp aynı mı diye grep yapılması gerekiyor.
- "Örneği gör" 8 sektör sayfasında geçiyor; `eski-sektor` stili 8 sektör sayfasında.
- Bilgi bankası sayfalarının 21'inde aynı "Bilgi bankasında ara" arama kutusu var.

### K14. İç sayfa içerik dili (düşük)
- `fiyatlar.html` hero'sunda "Ücretsiz başlamak isteyenler için:" altında 7 iç bağlantı tek paragrafta. Arama motoru için yapılmış, insana okunması zor.
- Hero'da "Dört paket, tek panel. Tutarlar KDV dahildir..." gibi kısa cümleler iyi; başlık "Servis takip programı paketleri ve fiyatları" düz ve tekrarlı.

### K15. Tarama artefaktı: reveal animasyonları (düşük, doğrulanmalı)
- Sayfalar `IntersectionObserver` ile `gor` sınıfını ekliyor; tam sayfa taramada bölümler boş çıkıyor. Ziyaretçi için sorun değil, ama JS kapalıysa içerik görünmez. Yaklaşık 4–10 öğe ilk yüklemede opacity ~0.

### Doğrulanamayanlar
- Mobil tam sayfa taraması (sadece ana sayfa ve kombi ilk ekranı okundu).
- 78 sektör sayfasının tamamı ve 21 bilgi sayfasının tamamı.
- Cookie banner'ın bütün sayfalarda çıkıp çıkmadığı.
- Gerçek logo ve marka sahiplik kontrolü; sadece görsel incelendi.

---

## 2. Düzeltme planı

### (a) Görünmeyen, güvenli düzeltmeler (sonra yapılabilir)
Bu maddeler görsel değişiklik getirmez, ama yine de ön izleme ile doğrulanmalı.
1. Ölçüm doğrulaması: kontrast (K11) ve 44 px hedefleri (K12) için elle kontrol ve düzeltme listesi.
2. Alt metin ve `aria-label` denetimi: ikon düğmeler ve görseller için sayım.
3. CTA metin envanteri: "Ücretsiz başlayın / Ücretsiz deneyin / Ücretsiz sitenizi açın" gibi farklı ifadeleri tek bir sözlükte topla. Metin değişikliği görsel onay gerektirmez, ama ürün karar verir.
4. "2 ay bizden" ve "6 ay ücretsiz" ifadelerini tek cümleye indirme önerisi (metin değişikliği).
5. Stil dosyası envanteri: `eski-*` ve `nx-*` dosyalarının hangi sayfalarda hangi kuralı verdiğini çıkar. Silme yok; önce haritalama.
6. Sayaç animasyonu bittiğinde rozetin "6" göstermesini doğrulama (K6).
7. Reveal için `<noscript>` veya CSS yedeği (K15).
8. Sektör ve bilgi sayfaları kalıp taraması (K13): tüm 78 + 21 sayfa için grep ile bölüm sayısı ve sınıf kalıbı.

### (b) Görsel değişiklikler (sahip onayı gerekli)
Her grup için önce görsel gösterilecek, onay alınacak.
1. Çerez kutusunu hero'nun üstünü kapatmayacak konuma almak (K1). En hızlı, en görünür kazanım.
2. Tek tasarım sistemi kararı (K2): lacivert ile lavanta/violet arasında seçim, tek yazı tipi ailesi, tek renk token seti.
3. Mor vurguyu kaldırma veya tek bir vurgu rengine indirme (K3). Kararla birlikte kart ve düğme renkleri değişir.
4. Düğme sistemi: iki birincil ve bir ikincil düğme tipi; her sayfada aynı (K4).
5. Ana sayfa ilk ekranda CTA'yı iki düğmeye indirme (K5). Üst çubuktaki "WhatsApp", "Üye girişi" ve sağ alttaki çağrı kutusunun birlikte görünürlüğünü gözden geçirme.
6. Hero görselini gerçek ürün ekranı veya gerçek fotoğrafa çevirme seçeneği (K7). Görsel kaynağının lisansı sahibinden alınmalı.
7. İkon dilini tek set ve tek kalınlık yapma; "✓" metin karakterini SVG onay işaretine çevirme (K8).
8. İç sayfalarda boş alanı (bilgi, sağ yarı) ve yarım mock kartı (kombi) tamamlama (K9).
9. Sektör sayfaları için iki üç farklı bölüm kalıbı; hepsi aynı skeleton olmasın (K13).
10. CSS birleştirme (K10): yalnızca görsel onay sonrası, çünkü her değişiklik görünümü etkiler.

Önerilen sıra: 1 (çerez) -> 2 ve 3 (sistem ve renk, tek karar) -> 4 (düğmeler) -> 5 (CTA) -> 6 ve 7 (görsel ve ikon) -> 8 ve 9 (iç sayfa yapısı) -> 10 (CSS temizliği).

---

## 3. Kısa özet

- Çerez kutusu ilk ekranda hero'yu kapatıyor (K1).
- Ana sayfa ile iç sayfalar iki ayrı tasarım dili kullanıyor (K2); iç sayfalarda mor vurgu baskın (K3).
- Düğme ve CTA sistemi tutarsız; "Ücretsiz başlayın" 431 sayfada geçiyor (K4, K5).
- Ücretsiz ay mesajı tutarlı (6 ay), ama tekrar yoğun ve "2 ay" ile karışabilir (K6).
- Stok görünümlü hero fotoğrafı, genel ikon kartları ve boş alanlar (K7, K8, K9).
