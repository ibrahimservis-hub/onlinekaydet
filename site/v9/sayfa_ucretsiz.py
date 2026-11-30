# -*- coding: utf-8 -*-
""""Ücretsiz ..." aramaları için sayfalar (Aralık 2026, "ilk 6 ay ücretsiz" kampanyası).

Aylık arama (Google Ads, Türkiye): ücretsiz muhasebe programı 880, ücretsiz/ücretsiz ön muhasebe 210+260+320,
ücretsiz web sitesi 880 + kurma 210, stok takip programı ücretsiz 590 + 170, ücretsiz e-ticaret sitesi 170 + 140 + 40,
randevu programı ücretsiz 90 + 30 + 20 + 50, oto servis programı ücretsiz 90 + 50 + 20.
Sayfalar "sonsuza kadar ücretsiz" demez: ilk 6 ay ücretsiz, sonra paket fiyatı; tamamen ücretsiz seçeneklerle farkı dürüstçe yazılır.
"""
from html import escape as E
from kabuk_sayfa import yaz, ld, sss_ld, yol_ld, sss_html, hero, URL

YOL = [('Paketler', 'fiyatlar.html')]
BAR = ''.join('<i%s>%d</i>' % (' class="on"' if i < 6 else '', i + 1) for i in range(12))
SAYAC = ('<section class="oz t"><div class="w"><div class="km-say km-fy" data-kmsay data-ay="6" aria-label="Ücretsiz kullanım sayacı"><div class="km-top">'
         '<span class="km-n"><b data-kmay>6</b><small>ay<br>ücretsiz</small></span><span class="km-d"><b data-kmgun>182</b><small>gün ücretsiz · kurulum ücreti yok</small></span>'
         '<a class="z-btn z-p km-bt" href="/demo.html">6 ay ücretsiz başlayın</a></div><div class="km-bar" aria-hidden="true">%s</div>'
         '<div class="km-lj"><span data-kmlj>1–6. ay ücretsiz</span><span data-kmlj2>7–12. ay paket fiyatı</span></div>'
         '<p class="km-bit">Bugün başlarsanız ücretsiz kullanımınız <b data-kmbit>6 ay sonra</b> tarihine kadar sürer. Kart bilgisi istenmez.</p></div></div></section>') % BAR

ORTAK_SSS = [
    ('Gerçekten ücretsiz mi, sonra ne olur?', 'İlk 6 ay ücretsizdir; kurulum ücreti alınmaz, kart bilgisi istenmez. Ücretsiz dönem bitmeden size hatırlatırız. Sonraki 6 ay seçtiğiniz paketin bugünkü fiyatıyla devam eder; paket seçmezseniz hesabınız silinmez, yalnız işlem yapılması durur.'),
    ('Ücretsiz dönemde hangi özellikler açık?', 'Ücretsiz dönemde panelin bütün ekranları açıktır. Dönem bitince ihtiyacınıza göre Başlangıç, Profesyonel, Tam Paket ya da Kurumsal paketi seçersiniz.'),
]

S = [
    dict(slug='ucretsiz-muhasebe-programi.html', ad='Ücretsiz muhasebe programı',
         title='Ücretsiz Ön Muhasebe Programı: İlk 6 Ay Ücretsiz | OnlineKaydet',
         desc='Ücretsiz ön muhasebe programı arayanlara: kasa, banka, gelir-gider, cari ve alacak, çek-senet ve stok ilk 6 ay ücretsiz. Kurulum ücreti yok, kart bilgisi istenmez.',
         h1='Ücretsiz ön muhasebe programı: ilk 6 ay bizden',
         lead='Kasa, banka, gelir-gider, cari ve alacak, çek-senet ve stok tek panelde. İlk 6 ay ücret ödemezsiniz, kurulum ücreti yok. Resmi defter ve beyanname için mali müşavirinizle çalışmaya devam edersiniz.',
         kart=[('Kasa, banka, POS', 'Hesaplar ayrı, aralarında virman; gün sonunda kasa sayımı.'),
               ('Gelir ve gider', 'Kira, fatura, malzeme kategoriyle; sabit giderler her ay kendiliğinden.'),
               ('Cari ve alacak', 'Veresiye, kısmi ödeme, alacak yaşlandırma ve ödeme hatırlatma.'),
               ('Çek ve senet', 'Portföy, vade, ciro ve tahsil; 7 gün içinde vadesi gelenler.'),
               ('Stok ve satış', 'Barkodlu satış, çoklu depo, düşük stok uyarısı.'),
               ('Mali müşavir', 'Süreli, salt okunur erişim ya da Excel / CSV dosyası.')],
         fark=['Excel ücretsizdir ama kasa, cari ve stok birbirine bağlı değildir; her hareketi iki üç yere yazarsınız.',
               'Bazı programların ücretsiz sürümü kullanıcı ya da kayıt sayısıyla sınırlıdır. Burada 6 ay boyunca sınır yoktur.',
               'Masaüstü programlarda veri tek bilgisayardadır. Panel internetten açılır; yedek bizdedir, veriniz size aittir.'],
         ilgili=[('Ön muhasebe programı', 'muhasebe-ve-stok.html'), ('Cari hesap takip programı', 'cari-hesap-takip-programi.html'), ('KDV hesaplama', 'kdv-hesaplama.html'), ('Tahsilat makbuzu', 'tahsilat-makbuzu.html')],
         sss=[('Ücretsiz muhasebe programı resmi muhasebe yerine geçer mi?', 'Hayır. Panel ön muhasebe içindir: günlük gelir, gider, kasa, cari ve stok. Resmi defter ve beyannameler mali müşaviriniz tarafından hazırlanır.'),
              ('Cari hesap takibi de ücretsiz mi?', 'Evet. İlk 6 ay cari ve alacak takibi, çek-senet ve ödeme hatırlatma dahil her ekran ücretsiz açıktır.')]),
    dict(slug='ucretsiz-stok-takip-programi.html', ad='Ücretsiz stok takip programı',
         title='Stok Takip Programı Ücretsiz: İlk 6 Ay Ücretsiz Kullanın | OnlineKaydet',
         desc='Ücretsiz stok takip programı: barkodlu satış, çoklu depo, lot ve son kullanma tarihi, sayım ve pazaryeri stok eşitleme ilk 6 ay ücretsiz. Kurulum ücreti yok.',
         h1='Stok takip programı, ilk 6 ay ücretsiz',
         lead='Ürünü bir kez girin; satış, sipariş ve iade olunca stok kendiliğinden düşsün. Pazaryerinde satıyorsanız stok oralara da gitsin. İlk 6 ay ücretsiz, kurulum ücreti yok.',
         kart=[('Barkodlu hızlı satış', 'Barkodu okutun, stok düşsün, kasa güncellensin.'),
               ('Çoklu depo', 'Depo bazında stok ve depolar arası aktarım.'),
               ('Lot ve son kullanma', 'Lot numarası ve tarih; yaklaşan ürün uyarısı.'),
               ('Sayım', 'Sayılan adetleri girin; farklar listelenir, stok düzeltilir.'),
               ('Düşük stok uyarısı', 'Belirlediğiniz adedin altına inen ürünler ayrı listede.'),
               ('Pazaryeri stoğu', 'Trendyol, Hepsiburada ve N11’e stok ve fiyat gider.')],
         fark=['Ücretsiz Excel şablonu tek kişi ve az ürün için yeter; satışla stok kendiliğinden düşmez. İsterseniz <a href="/stok-takip-araci.html">ücretsiz stok takip aracımızla</a> başlayın.',
               'Ücretsiz sürümler çoğu zaman ürün ya da depo sayısıyla sınırlıdır. Burada ilk 6 ay sınır yoktur.',
               'Stok, kasa ve siparişle aynı yerde: ayrıca muhasebe programına aktarım gerekmez.'],
         ilgili=[('Stok takip programı', 'stok-siparis-programi.html'), ('Ücretsiz stok takip aracı (Excel)', 'stok-takip-araci.html'), ('Barkod oluşturucu', 'barkod-olusturucu.html'), ('Pazaryeri entegrasyonu', 'pazaryeri-entegrasyonu.html')],
         sss=[('Excel’deki ürünlerimi aktarabilir miyim?', 'Evet. Ürünleri Excel ya da tedarikçi XML’i ile toplu aktarabilirsiniz; ilk aktarımda yardımcı oluyoruz.'),
              ('Pazaryeri stok eşitleme de ücretsiz dönemde açık mı?', 'Evet. Pazaryeri hesaplarınızı bağladığınızda stok ve fiyat eşitleme ücretsiz dönemde de çalışır.')]),
    dict(slug='ucretsiz-web-sitesi.html', ad='Ücretsiz web sitesi',
         title='Ücretsiz Web Sitesi Kurma: İlk 6 Ay Ücretsiz, Hazır Tema | OnlineKaydet',
         desc='Ücretsiz web sitesi kurma: işinize hazır temayı seçin, yazı ve resimleri panelden değiştirin, kendi alan adınızı bağlayın. İlk 6 ay ücretsiz, kurulum ücreti yok.',
         h1='Ücretsiz web sitesi: ilk 6 ay ücretsiz kurun',
         lead='Sektörünüze hazır temayı seçin, yazı ve resimleri panelden değiştirin, kendi alan adınızı bağlayın. Siteden gelen form, randevu ve sipariş aynı panele düşer. İlk 6 ay ücretsiz.',
         kart=[('Hazır tema', 'Sektörünüze göre hazırlanmış temalar; telefon görünümü hazır.'),
               ('Kodsuz düzenleme', 'Her bölümün yazısı, yazı tipi ve resmi panelden değişir.'),
               ('Kendi alan adınız', 'Alan adınızı bağlarız; SSL sertifikası kendiliğinden kurulur.'),
               ('Google için hazır', 'Başlık, açıklama ve site haritası; hızlı açılan sayfalar.'),
               ('Randevu ve sipariş', 'Siteden gelen talep, randevu ve sipariş panele düşer.'),
               ('Reklam yok', 'Sitenizde reklam gösterilmez; altta yalnız küçük bir “OnlineKaydet ile yayınlanır” bağlantısı olur.')],
         fark=['Tamamen ücretsiz site kurucularda çoğu zaman alt alan adı (siteniz.ornek.com) ve sayfada reklam olur. Burada kendi alan adınız ve reklamsız bir site olur.',
               'Alan adı ücreti alan adı firmasına ödenir; panel ücretsiz döneminde bağlantı ve SSL için ek ücret almayız.',
               'Site tek başına değil: form, randevu ve sipariş aynı paneldeki kayıtlara bağlanır.'],
         ilgili=[('Hazır web sitesi', 'web-sitesi.html'), ('Temalar', 'temalar.html'), ('Ücretsiz e-ticaret sitesi', 'ucretsiz-e-ticaret-sitesi.html'), ('QR kod oluşturucu', 'qr-kod-olusturucu.html')],
         sss=[('Alan adı da ücretsiz mi?', 'Hayır. Alan adı (örneğin firmaniz.com) alan adı firmasından alınır ve onun ücreti size aittir. Bağlama ve SSL için biz ayrıca ücret almayız.'),
              ('6 ay sonra sitem kapanır mı?', 'Ücretsiz dönem bitmeden hatırlatırız. Web sitesi Tam Paket ve Kurumsal’dadır; paket seçerseniz kesintisiz devam eder.')]),
    dict(slug='ucretsiz-e-ticaret-sitesi.html', ad='Ücretsiz e-ticaret sitesi',
         title='Ücretsiz E-Ticaret Sitesi Kurmak: İlk 6 Ay Ücretsiz Paket | OnlineKaydet',
         desc='Ücretsiz e-ticaret sitesi ve paketi: ürün, sipariş, kargo, kampanya ve Trendyol, Hepsiburada, N11 bağlantısı ilk 6 ay ücretsiz. Kurulum ücreti ve satış komisyonu yok.',
         h1='Ücretsiz e-ticaret sitesi: ilk 6 ay ücretsiz paket',
         lead='Ürün, sipariş, kargo, kampanya ve pazaryeri bağlantısı tek panelde. İlk 6 ay ücret ödemezsiniz; kurulum ücreti yok, satış başına komisyon almayız.',
         kart=[('Ürün ve varyant', 'Beden, renk, barkod; Excel ve XML ile toplu aktarım.'),
               ('Sepet ve ödeme', 'Sanal POS ve havale; sözleşmeler sizin adınıza.'),
               ('Sipariş ve kargo', 'Sipariş durumları, kargo etiketi, müşteriye e-posta.'),
               ('Kampanya ve kupon', 'X al Y öde, kademeli indirim, kupon, bedava kargo.'),
               ('Pazaryerleri', 'Trendyol, Hepsiburada ve N11 siparişleri aynı listede.'),
               ('Google ve fiyat siteleri', 'Google Merchant beslemesi, Akakçe ve Cimri XML’i.')],
         fark=['Satış başına komisyon almayız; sanal POS ve pazaryerinin kendi komisyonları ayrıdır.',
               'Tamamen ücretsiz altyapılarda ürün sayısı, tema ya da ödeme yöntemi sınırlı olabilir. Burada ilk 6 ay bütün ekranlar açık.',
               'Ücretsiz dönemden sonra e-ticaret Kurumsal pakette devam eder; fiyat bugünkü fiyattır.'],
         ilgili=[('E-ticaret paketleri', 'e-ticaret.html'), ('E-ticaret sitesi kurmak', 'e-ticaret-sitesi-kurmak.html'), ('Pazaryeri entegrasyonu', 'pazaryeri-entegrasyonu.html'), ('Pazaryeri komisyon hesaplama', 'komisyon-hesaplama.html')],
         sss=[('Ücretsiz e-ticaret paketinde sanal POS var mı?', 'Panel sanal POS bağlantısını destekler; sanal POS sözleşmesini bankanızla ya da ödeme kuruluşuyla siz yaparsınız ve onların komisyonu ayrıdır.'),
              ('6 ay sonra hangi paket gerekir?', 'E-ticaret ve pazaryerleri Kurumsal pakettedir. Ücretsiz dönem bitmeden hatırlatırız; sonraki 6 ay Kurumsal paketin bugünkü fiyatıyla devam eder.')]),
    dict(slug='ucretsiz-randevu-programi.html', ad='Ücretsiz randevu programı',
         title='Ücretsiz Randevu Programı: İlk 6 Ay Ücretsiz Randevu Sistemi | OnlineKaydet',
         desc='Ücretsiz randevu programı: kişi bazında takvim, sitenizden online randevu, hatırlatma mesajı, müşteri geçmişi ve kasa ilk 6 ay ücretsiz. Kuaför, güzellik, klinik için.',
         h1='Ücretsiz randevu programı, ilk 6 ay',
         lead='Kuaför, güzellik salonu, klinik ve danışmanlık için kişi bazında takvim, sitenizden online randevu ve hatırlatma mesajı. İlk 6 ay ücretsiz, kurulum ücreti yok.',
         kart=[('Kişi bazında takvim', 'Her çalışanın günü ayrı sütunda; boş saate dokunun.'),
               ('Sitenizden randevu', 'Müşteri hizmeti ve saati kendisi seçer.'),
               ('Çakışma kontrolü', 'Aynı kişiye aynı saatte iki randevu verilmez.'),
               ('Hatırlatma mesajı', 'SMS ya da WhatsApp ile hatırlatma (sağlayıcı bağlıysa).'),
               ('Müşteri geçmişi', 'Önceki randevular, notlar ve ödemeler müşteri kartında.'),
               ('Kasa ve prim', 'Randevu ödemesi kasaya, çalışan primi ekip ekranına.')],
         fark=['Ücretsiz randevu uygulamalarının çoğu yalnız takvim tutar; kasa, prim ve müşteri geçmişi ayrı kalır.',
               'Bazı uygulamalar randevu sayfasında kendi markasını gösterir. Burada randevu sizin sitenizde, sizin adınızla.',
               'SMS gönderimi için SMS firmasıyla anlaşma gerekir; mesaj ücreti o firmaya ödenir.'],
         ilgili=[('Randevu sistemi', 'randevu-programi.html'), ('Kuaför randevu programı', 'kuafor-randevu-programi.html'), ('Güzellik salonu randevu programı', 'guzellik-randevu-programi.html'), ('Personel takip programı', 'personel-takip-programi.html')],
         sss=[('Güzellik salonu randevu programı da ücretsiz mi?', 'Evet. Güzellik salonu, kuaför, klinik ve diğer randevulu işler için ilk 6 ay ücretsizdir.'),
              ('SMS hatırlatma ücretsiz mi?', 'Hatırlatma özelliği ücretsiz dönemde açıktır; SMS’in kendi ücreti anlaştığınız SMS firmasına ödenir.')]),
    dict(slug='ucretsiz-oto-servis-programi.html', ad='Ücretsiz oto servis programı',
         title='Oto Servis Programı Ücretsiz: İlk 6 Ay Ücretsiz Servis Takip | OnlineKaydet',
         desc='Ücretsiz oto servis programı: araç kabul, iş emri, parça ve işçilik, müşteriye durum mesajı, kasa ve web sitesi ilk 6 ay ücretsiz. Kurulum ücreti yok.',
         h1='Oto servis programı, ilk 6 ay ücretsiz',
         lead='Araç kabul, iş emri, parça ve işçilik, müşteriye durum mesajı ve kasa tek panelde. Full ya da kırık program aramayın: ilk 6 ay yasal ve ücretsiz kullanın.',
         kart=[('Araç kabul', 'Plaka, kilometre ve müşteri şikâyeti; fotoğrafla.'),
               ('İş emri', 'Yapılacak işler, parça ve işçilik; ustaya atama.'),
               ('Durum mesajı', 'Araç hazır olunca müşteriye mesaj (sağlayıcı bağlıysa).'),
               ('Teklif ve onay', 'Müşteri teklifi telefonundan onaylar.'),
               ('Kasa ve cari', 'Tahsilat, veresiye ve gün sonu.'),
               ('Araç geçmişi', 'Plaka ile önceki bakım ve onarımlar.')],
         fark=['“Full” ya da kırık programlar lisans ihlalidir, virüs ve veri kaybı riski taşır; müşteri bilgileri için KVKK sorumluluğu size kalır.',
               'Ücretsiz masaüstü sürümler tek bilgisayarda çalışır; panel telefon ve tablette de açılır.',
               'Excel ile iş emri tutulabilir ama kasa ve araç geçmişi kendiliğinden birleşmez.'],
         ilgili=[('Oto servis programı', 'oto-servis-servis-takip-programi.html'), ('Servis takip programı', 'servis-takip-programi.html'), ('Teklif hazırlama programı', 'teklif-hazirlama-programi.html'), ('Ücretsiz servis takip programı', 'ucretsiz-servis-takip-programi.html')],
         sss=[('Full oto servis programı yerine bunu neden kullanayım?', 'Kırık programlar yasal değildir ve verinizi riske atar. Burada ilk 6 ay yasal olarak ücretsizdir; verileriniz yedeklenir ve size aittir.'),
              ('Usta uygulaması da ücretsiz mi?', 'Evet. Ücretsiz dönemde usta uygulaması dahil bütün ekranlar açıktır.')]),
]


def govde(s):
    k = ('<section class="oz"><div class="w"><h2>Ücretsiz dönemde neler açık?</h2><div class="oz-g">%s</div></div></section>'
         % ''.join('<div class="oz-k"><span>%02d</span><h3>%s</h3><p>%s</p></div>' % (i + 1, E(a), E(b)) for i, (a, b) in enumerate(s['kart'])))
    f = ('<section class="oz t"><div class="w"><h2>Tamamen ücretsiz seçeneklerden farkı</h2><ul class="oz-l">%s</ul></div></section>'
         % ''.join('<li>%s</li>' % x for x in s['fark']))
    a = ('<section class="oz"><div class="w"><h2>Nasıl başlarım?</h2><ol class="oz-a">'
         '<li><b>Hesabınızı açın</b>Ad, telefon ve sektörünüzü yazın; hesap anında hazır.</li>'
         '<li><b>Kayıtlarınızı girin</b>Excel’deki listelerinizi aktarmanıza yardım ediyoruz.</li>'
         '<li><b>6 ay ücretsiz kullanın</b>Bütün ekranlar açık, kurulum ücreti yok.</li>'
         '<li><b>Paketinizi seçin</b>Bitmeden hatırlatırız; sonraki 6 ay bugünkü fiyatla.</li></ol></div></section>')
    il = ('<section class="oz t"><div class="w"><h2>İlgili sayfalar</h2><div class="oz-c">%s</div></div></section>'
          % ''.join('<a href="/%s">%s</a>' % (u, E(x)) for x, u in s['ilgili']))
    son = ('<section class="oz"><div class="w"><div class="oz-son"><div><h2>İlk 6 ay ücretsiz</h2><p>Kurulum ücreti yok, kart bilgisi istenmez.</p></div>'
           '<a href="/demo.html">Hesabınızı açın</a></div></div></section>')
    return (hero(YOL, s['ad'], s['h1'], E(s['lead']), [('6 ay ücretsiz başlayın', '/demo.html'), ('Paketleri görün', '/fiyatlar.html#paketler')])
            + SAYAC + k + f + a + il + sss_html(s['sss'] + ORTAK_SSS) + son)


def uret():
    out = []
    for s in S:
        ldler = [ld({"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "OnlineKaydet", "url": URL + '/' + s['slug'],
                     "applicationCategory": "BusinessApplication", "operatingSystem": "Web, Android", "inLanguage": "tr-TR",
                     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "TRY", "description": "İlk 6 ay ücretsiz, kurulum ücreti yok; sonraki 6 ay paket fiyatıyla"}}),
                 sss_ld(s['sss'] + ORTAK_SSS), yol_ld(YOL, s['slug'], s['ad'])]
        out.append(yaz(s['slug'], s['title'], s['desc'], govde(s), ldler, css=['/v9/ozellik.css?v=1', '/v9/ana-kamp.css?v=3'], js=['/v9/ana-kamp.js?v=1']))
    return out


if __name__ == '__main__':
    print(uret())
