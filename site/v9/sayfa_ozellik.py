# -*- coding: utf-8 -*-
"""Özellik sayfaları: personel takip, iş takip, cari hesap takip ve teklif hazırlama programı.

Yazılanların hepsi panelde çalışan özelliklerdir (panel/finance.py, crm360.py, ops2.py, ops3.py, growth.py, b2b.py,
muhasebe_ek.py, kurumsal.py, server.py teklif uçları, isakis.py). Olmayanlar "Henüz olmayanlar" başlığında açıkça yazılır.
Paket bilgisi panel/firms.py DEFAULT_PACKAGES ile aynıdır.
"""
from html import escape as E
from kabuk_sayfa import yaz, ld, sss_ld, yol_ld, sss_html, hero, URL

YOL = [('Tüm özellikler', 'ozellikler.html')]
TEL_TEKLIF = ('<div class="oz-tel" role="img" aria-label="Müşterinin telefonda gördüğü teklif onay ekranı"><div>'
              '<div class="u">Fiyat teklifi · TKL-000124</div><div class="n">Kombi bakım ve pompa değişimi</div>'
              '<div class="s"><span>İşçilik</span><span>1.200 ₺</span></div><div class="s"><span>Sirkülasyon pompası</span><span>2.650 ₺</span></div>'
              '<div class="s"><span>Conta takımı</span><span>350 ₺</span></div><div class="s g"><span>Toplam</span><span>4.200 ₺</span></div>'
              '<span class="b o">Teklifi onaylıyorum</span><span class="b r">Reddet</span></div></div>')

SAYFALAR = [
    dict(
        slug='personel-takip-programi.html', ad='Personel takip programı',
        title='Personel Takip Programı: Maaş, Avans, Prim ve Saha Ekibi | OnlineKaydet',
        desc='Personel takip programı: çalışan kartı, maaş, avans ve prim ödemeleri, iş atama, usta uygulaması, canlı konum ve performans puanı tek panelde. 7 gün ücretsiz deneyin.',
        h1='Personel takip programı',
        lead='Kimin hangi işi yaptığını, bu ay kime ne ödediğinizi ve sahadaki ekibin nerede olduğunu tek panelden görün. Maaş, avans ve prim kasadan düşer; iş ustanın telefonuna gider.',
        img=('/v9/img/panel-d-ekip.webp', 'OnlineKaydet panelinde Ekip ekranı: kişi bazında tamamlanan iş, ciro, prim, maaş ve ödenecek tutar', 1400, 875),
        ne='Ne işe yarar?',
        ne_p='Küçük bir dükkânda da on kişilik saha ekibinde de aynı sorular sorulur: bu ay kime ne ödendi, kim kaç iş bitirdi, prim ne kadar tuttu? Panelde her çalışanın bir kartı var. Ödeme yaptığınızda tutar hem çalışanın kartına hem kasaya gider; ay sonunda ayrı bir defter tutmazsınız.',
        ne_l=['Çalışan kartı: görev, telefon, maaş, işe başlama tarihi, IBAN ve not',
              'Bu ay ödenen, yıl toplamı ve toplam avans kişi bazında görünür',
              '“Ödendi” dediğinizde tutar kasadan gider olarak düşer',
              'Tamamlanan işlerden prim kendiliğinden hesaplanır'],
        kartlar=[('Maaş, avans ve prim', 'Ödemeyi türüyle (maaş, avans, prim, yemek, SGK / vergi) girersiniz; bu ayın maaşının ödenip ödenmediği listede görünür.'),
                 ('İş atama', 'İşi bir çalışana atarsınız; kim hangi işte, kimin elinde kaç açık iş var, takvimde kişi kişi görünür.'),
                 ('Usta uygulaması', 'Saha ekibi işleri Android uygulamada görür: adres, cihaz, arıza, rota ve “Karnem” sayfası.'),
                 ('Canlı konum', 'Uygulama açıkken ustanın son konumu ve elindeki iş yönetici haritasında görünür. Yalnız son konum saklanır.'),
                 ('Puan ve karne', 'Her usta için 0-100 arası puan, seviye ve geçmiş; müşteri memnuniyeti ve iş sayısı raporu.'),
                 ('Telefon gizleme', 'Müşteri numarası ustanın ekranında maskelenir; arama kaydı tutulur, günlük sınır konabilir.'),
                 ('Yetki ve rol', 'Yönetici, usta ve diğer roller ayrı yetkiyle girer; çalışan yalnızca kendi işlerini görür.'),
                 ('Usta borç takibi', 'Ustada kalan tahsilat ya da parça borcunun vadesi ayrı listede izlenir.')],
        adim=[('Çalışanı ekleyin', 'Ad, görev, telefon ve maaşı girin.'), ('İşi atayın', 'Servis ya da randevuyu kişiye verin; bildirim gider.'),
              ('Ödemeyi girin', 'Maaş, avans ya da primi “Öde” ile kasaya işleyin.'), ('Ay sonuna bakın', 'Kişi bazında iş, ciro, prim ve ödenecek tutar hazır.')],
        yok=['Vardiya planı ve puantaj (giriş-çıkış saati) yok',
             'İzin ve rapor günü takibi yok',
             'Parmak izi ya da kart okuyuculu giriş sistemi (PDKS) bağlantısı yok',
             'Resmi bordro ve SGK bildirgesi hazırlanmaz; bunlar için mali müşavirinizle devam edin'],
        paket=[('Başlangıç', 'Çalışan ekleme, rol ve yetki, iş atama, iş yükü'), ('Profesyonel', 'Maaş, avans ve prim hesabı, kasa bağlantısı'),
               ('Kurumsal', 'Canlı usta takibi ve otomatik usta atama')],
        ilgili=[('Servis takip programı', 'servis-takip-programi.html'), ('İş takip programı', 'is-takip-programi.html'),
                ('Ön muhasebe programı', 'muhasebe-ve-stok.html'), ('Paketler ve fiyatlar', 'fiyatlar.html')],
        sss=[('Personel takip programı ne işe yarar?', 'Çalışanların kim olduğunu, hangi işi yaptığını, ne kadar ödeme aldığını ve sahadaki ekibin nerede olduğunu tek ekranda tutar. OnlineKaydet’te bu bilgiler kasa ve iş kayıtlarıyla bağlıdır.'),
             ('Maaş ve avans ödemeleri kasaya işlenir mi?', 'Evet. Ödemeyi çalışanın kartından girdiğinizde tutar kasadan gider olarak düşer ve çalışanın aylık ve yıllık toplamına eklenir.'),
             ('Prim nasıl hesaplanır?', 'Tamamlanan işlerden çalışanın prim oranına göre hesaplanır; Ekip ekranında kişi bazında prim, ödenen ve ödenecek tutar görünür.'),
             ('Çalışanların konumunu görebilir miyim?', 'Kurumsal pakette, usta uygulaması açıkken son konum yönetici haritasında görünür. Uygulama kapalıyken konum alınmaz ve geçmiş konum saklanmaz.'),
             ('Vardiya ve puantaj takibi var mı?', 'Hayır, şu an yok. Panel iş, ödeme ve saha takibine odaklanır.'),
             ('Deneme ücretli mi?', 'Hayır. Demo hesabı 7 gün ücretsizdir, kart bilgisi istenmez.')]),
    dict(
        slug='is-takip-programi.html', ad='İş takip programı',
        title='İş Takip Programı: İş Emri, Görev ve Ekip Takvimi | OnlineKaydet',
        desc='İş takip programı: her iş adım adım ilerler, ekibe atanır, müşteri takip bağlantısıyla durumu görür. İş emri, kontrol listesi, imza ve raporlar tek panelde.',
        h1='İş takip programı',
        lead='Gelen her iş bir kayıt olur, adım adım ilerler ve bir kişiye atanır. Hangi işin beklediğini, kimde olduğunu ve ne zaman biteceğini sormanıza gerek kalmaz.',
        img=('/v9/img/panel-k-takvim.webp', 'OnlineKaydet panelinde ekip takvimi: iki çalışanın gün içindeki işleri saat saat', 1400, 875),
        ne='Defter ve WhatsApp grubunun yerine',
        ne_p='İşler telefonla, WhatsApp’tan ve web sitesinden gelir; bir kısmı deftere, bir kısmı akla yazılır. Panelde her iş tek kayıttır: müşteri, adres, yapılacak iş, sorumlu kişi ve durum. Kayıt sizin sektörünüzün adımlarıyla ilerler; teknik serviste “Yolda, İşlemde”, avukatta “Dosya açıldı, Duruşma” gibi.',
        ne_l=['Sektöre göre hazır iş adımları ve alanlar', 'İş emri, servis formu, muayene ve dosya akışları',
              'Kişi bazında takvim ve açık iş sayısı', 'Bekleyen, geciken ve biten işler ayrı listede'],
        kartlar=[('İş adımları', 'Örnek: Yeni iş, Teknisyen atandı, Yolda, İşlemde, Tamamlandı. Her adım listede renkli görünür.'),
                 ('İş emri ve imza', 'Cihaz, seri no, yapılan işlem ve takılan parça işlenir; müşteri imzasıyla yazdırılır.'),
                 ('Kontrol listesi', 'Cihaz ya da iş türüne göre yapılacaklar listesi; atlanan adım kalmaz.'),
                 ('Müşteri takip bağlantısı', 'Müşteri işin hangi adımda olduğunu ve tahmini varış süresini bağlantıdan görür, bitince memnuniyet anketi gelir.'),
                 ('Durum mesajı', 'Adım değişince müşteriye hazır metinle SMS ya da WhatsApp mesajı gider (sağlayıcı bağlıysa).'),
                 ('Günün iş haritası', 'Günün işleri haritada; ustaya en uygun rota.'),
                 ('Fotoğraf ve not', 'İş öncesi ve sonrası fotoğraf, iç not ve müşteri notu kayıtta durur.'),
                 ('Raporlar', 'Tamamlanan, bekleyen ve iptal işler; kişi ve iş türü bazında süre ve ciro.')],
        adim=[('İşi kaydedin', 'Telefonla geleni elle, siteden geleni tek tıkla kayda çevirin.'), ('Kişiye atayın', 'Takvimden boş olan kişiyi seçin.'),
              ('Adımları ilerletin', 'Çalışan sahadan durumu değiştirir, müşteriye bilgi gider.'), ('Kapatın ve tahsil edin', 'İş biter, ödeme kasaya işlenir, rapor güncellenir.')],
        yok=['Gantt şeması, alt görev ve görevler arası bağımlılık yok; panel müşteri işi ve saha işi içindir',
             'Saat bazlı zaman sayacı (timesheet) yok',
             'Çevrimdışı çalışma yok; uygulama internet ister'],
        paket=[('Başlangıç', 'İş kayıtları, sektörel iş akışı, ekip ve iş yükü, imzalı belge'), ('Profesyonel', 'SMS ve mesaj şablonları, 17 hazır rapor'),
               ('Kurumsal', 'Otomatik usta atama, canlı saha takibi, müşteri portalı')],
        ilgili=[('Servis takip programı', 'servis-takip-programi.html'), ('Personel takip programı', 'personel-takip-programi.html'),
                ('Müşteri takip programı', 'musteri-takip-programi.html'), ('Randevu sistemi', 'randevu-programi.html')],
        sss=[('İş takip programı nedir?', 'Gelen işleri kayıt altına alan, kişilere atayan ve hangi adımda olduğunu gösteren programdır. OnlineKaydet’te bu kayıtlar müşteri, kasa ve ekip bilgisiyle bağlıdır.'),
             ('Çalışanlar işleri telefondan görebilir mi?', 'Evet. Saha ekibi usta uygulamasında kendine atanan işleri, adresi ve notları görür; durumu oradan değiştirir.'),
             ('Müşteri işin durumunu görebilir mi?', 'Evet. Müşteriye gönderilen takip bağlantısında işin adımı ve tahmini süre görünür.'),
             ('Sektörüme uygun mu?', 'Teknik servis, oto servis, temizlik, nakliye, avukat, mali müşavir ve diğer iş kolları için hazır adımlar ve alanlar var; adımları kendiniz de değiştirebilirsiniz.'),
             ('Proje yönetimi için uygun mu?', 'Gantt şeması ve alt görev bağımlılığı olmadığı için yazılım ya da inşaat projesi planlamaya uygun değildir. Müşteri işi ve saha işi takibi içindir.'),
             ('Deneme ücretli mi?', 'Hayır. Demo hesabı 7 gün ücretsizdir.')]),
    dict(
        slug='cari-hesap-takip-programi.html', ad='Cari hesap takip programı',
        title='Cari Hesap Takip Programı: Veresiye, Alacak, Çek-Senet | OnlineKaydet',
        desc='Cari hesap takip programı: müşteri borcu ve veresiye, alacak yaşlandırma, ödeme hatırlatma, çek-senet vadesi ve bayi cari defteri tek panelde. 7 gün ücretsiz.',
        h1='Cari hesap takip programı',
        lead='Kim ne kadar borçlu, hangi alacak kaç gündür bekliyor, bu hafta hangi çekin vadesi geliyor? Cari hesaplar iş ve satış kayıtlarından kendiliğinden oluşur; ayrı defter tutmazsınız.',
        img=('/v9/img/bilgi/n_kasa.webp', 'OnlineKaydet panelinde Kasa ekranı: giren, çıkan, eldeki para, tahsil edilmemiş tutar ve çek-senet sekmesi', 1280, 800),
        ne='Alacağınız kayda bağlı',
        ne_p='Bir iş ödenmeden kapanırsa “veresiye”, yarısı ödendiyse “kısmi” olarak işaretlenir. Müşterinin borcu o işin üstünde durur; tahsil ettiğinizde kasaya geçer. Böylece hem kimin borçlu olduğunu hem borcun hangi işten doğduğunu görürsünüz.',
        ne_l=['Müşteri bazında tahsil edilmemiş işler ve kalan tutar', 'Alacak yaşlandırma: 0-30, 31-60, 61-90 ve daha eski',
              'Vadesi gelen alacak için ödeme hatırlatması', 'Kasa, banka ve POS hesapları ayrı, aralarında virman'],
        kartlar=[('Veresiye ve kısmi ödeme', 'İş kapatılırken ödeme alınmadıysa veresiye, bir kısmı alındıysa kısmi işaretlenir; kalan tutar listeye düşer.'),
                 ('Ödeme hatırlatma', 'Ayar açık ve SMS sağlayıcısı bağlıysa müşteriye hatırlatma gider, işi yapan ustaya da bildirim düşer.'),
                 ('Online tahsilat', 'Kurumsal pakette müşteriye iyzico ödeme bağlantısı gönderilir; ödeme gelince kayıt kapanır.'),
                 ('Çek ve senet', 'Alınan ve verilen çek-senet portföyü: vade, durum (portföyde, tahsil, ciro, karşılıksız, iade) ve 7 gün içinde vadesi gelenler.'),
                 ('Bayi cari defteri', 'Bayilerinize toptan satış yapıyorsanız her bayinin borç-alacak defteri ayrı tutulur.'),
                 ('Banka ekstresi', 'Bankadan indirdiğiniz CSV ekstreyi yükleyin; tarih, açıklama ve tutar sütunları tanınır.'),
                 ('Döviz kuru', 'Günlük TCMB kuru panelde; dövizli işlemleri TL karşılığıyla görürsünüz.'),
                 ('Mali müşavir paneli', 'Müşavirinize süreli, salt okunur erişim ya da Excel / CSV dosyası verirsiniz.')],
        adim=[('İşi kapatın', 'Ödeme durumunu seçin: ödendi, veresiye ya da kısmi.'), ('Listeye bakın', 'Tahsil edilmemiş işler borçluya ve güne göre sıralanır.'),
              ('Hatırlatın', 'Tek tıkla mesaj ya da ödeme bağlantısı gönderin.'), ('Tahsil edin', 'Ödemeyi girin; kasa ve cari aynı anda güncellenir.')],
        yok=['Tedarikçiler için ayrı cari defter yok; tedarikçi ödemeleri gider ve çek-senet olarak izlenir',
             'Bankayla doğrudan bağlantı (otomatik ekstre) yok, ekstre CSV ile yüklenir',
             'e-İrsaliye ve e-SMM yok',
             'Resmi muhasebe defteri tutulmaz; panel ön muhasebe içindir'],
        paket=[('Profesyonel', 'Kasa, alacak takibi, çek-senet, ekstre, döviz kuru, raporlar'), ('Kurumsal', 'Online tahsilat bağlantısı, bayi (B2B) cari defteri, e-arşiv bağlantısı')],
        ilgili=[('Ön muhasebe programı', 'muhasebe-ve-stok.html'), ('Tahsilat makbuzu', 'tahsilat-makbuzu.html'),
                ('Personel takip programı', 'personel-takip-programi.html'), ('Paketler ve fiyatlar', 'fiyatlar.html')],
        sss=[('Cari hesap takip programı ne işe yarar?', 'Müşterilerinizin borcunu, alacaklarınızın vadesini ve tahsilatları tek yerde tutar. OnlineKaydet’te cari bilgisi iş ve satış kayıtlarından kendiliğinden oluşur.'),
             ('Veresiye nasıl takip edilir?', 'İşi kapatırken ödeme durumunu “veresiye” seçersiniz. Kalan tutar müşterinin borcu olarak listede görünür; tahsil ettiğinizde kasaya işlenir.'),
             ('Borçlu müşteriye hatırlatma gönderilir mi?', 'Evet, ayar açıksa ve SMS sağlayıcınız bağlıysa. Hatırlatma gönderilince işi yapan çalışana da bildirim gider.'),
             ('Tedarikçi carisi tutabilir miyim?', 'Şu an tedarikçiler için ayrı bir cari defter yok. Tedarikçi ödemelerini gider olarak, vadeli ödemeleri çek-senet bölümünde izleyebilirsiniz.'),
             ('Mali müşavirim verilere erişebilir mi?', 'Evet. Süreli, salt okunur bir bağlantı verebilir ya da Excel ve CSV dosyası indirebilirsiniz.'),
             ('Deneme ücretli mi?', 'Hayır. Demo hesabı 7 gün ücretsizdir.')]),
    dict(
        slug='teklif-hazirlama-programi.html', ad='Teklif hazırlama programı',
        title='Teklif Hazırlama Programı: Online Onaylı Fiyat Teklifi | OnlineKaydet',
        desc='Teklif hazırlama programı: numaralı fiyat teklifi hazırlayın, PDF ya da bağlantıyla gönderin, müşteri telefondan onaylasın; onaylanan teklif tek tıkla iş emrine dönsün.',
        h1='Teklif hazırlama programı',
        lead='Teklifi sahada ya da ofiste hazırlayın, müşteriye bağlantıyla gönderin. Müşteri telefonundan onaylar ya da reddeder; onaylanan teklif tek tıkla servis kaydına döner.',
        img=None,
        ne='Teklif, onay ve iş aynı kayıtta',
        ne_p='Word’de teklif yazıp WhatsApp’tan atmak kolaydır, ama hangi teklifin onaylandığını ve kaçının beklediğini takip etmek zordur. Panelde her teklifin bir numarası ve durumu var. Müşteri onayladığında size bildirim gelir; teklifteki parçalar ve işçilik iş emrine aktarılır, yeniden yazmazsınız.',
        ne_l=['Otomatik numara: TKL-000001, TKL-000002…', 'Müşteri, cihaz ve arıza bilgisi; işçilik ve parça kalemleri',
              'Toplam tutarı girin, kalan tutar parçalara dağıtılsın', 'Firma bilgisi ve alt notla PDF'],
        kartlar=[('Onay bağlantısı', 'Müşteriye SMS ile bağlantı gider; teklifi telefonda görür, onaylar ya da not yazıp reddeder.'),
                 ('Anında bildirim', 'Müşteri karar verdiğinde size “onaylandı” ya da “reddedildi” bildirimi düşer.'),
                 ('İş emrine çevirme', 'Onaylanan teklif tek tıkla servis kaydı olur; parçalar ve işçilik kayda aktarılır, usta atanır.'),
                 ('Sahadan teklif', 'Usta, uygulamadaki Teklif sekmesinden müşterinin yanında teklif hazırlar; bekleyen teklifler sekmede rakamla görünür.'),
                 ('Parça dağıtımı', 'Müşteriye söylediğiniz toplamı ve işçiliği yazın; kalan tutar parçalara ağırlığına göre bölünür.'),
                 ('Alt not ve KVKK metni', 'Teklif altına sabit notunuzu yazın; PDF ve onay ekranında görünür.')],
        adim=[('Teklifi yazın', 'Müşteri, iş ve tutarı girin.'), ('Gönderin', 'PDF indirin ya da onay bağlantısını SMS ile gönderin.'),
              ('Onayı bekleyin', 'Karar gelince bildirim alırsınız.'), ('İşe çevirin', 'Onaylanan teklif servis kaydı olur.')],
        yok=['Nitelikli elektronik imza (e-imza) yok; onay bağlantıyla alınır ve kaydı tutulur',
             'Teklifte satır satır KDV ayrımı yok; tutar KDV dahil toplamdır (faturada KDV ayrılır)',
             'Döviz cinsinden teklif yok; dövizli proforma yalnız e-ihracat bölümünde'],
        paket=[('Kurumsal', 'Teklif, müşteri onay bağlantısı, ödeme linki ve e-arşiv bağlantısı'), ('Ücretsiz', 'Tek seferlik teklif için ücretsiz fiyat teklifi oluşturucu (PDF)')],
        ilgili=[('Ücretsiz fiyat teklifi oluşturucu', 'fiyat-teklifi-sablonu.html'), ('Proforma fatura', 'proforma-fatura.html'),
                ('İş takip programı', 'is-takip-programi.html'), ('Servis takip programı', 'servis-takip-programi.html')],
        sss=[('Teklif hazırlama programı ne işe yarar?', 'Fiyat tekliflerini numaralı ve düzenli hazırlamanızı, müşteriye göndermenizi ve hangisinin onaylandığını takip etmenizi sağlar.'),
             ('Müşteri teklifi nasıl onaylar?', 'Gönderdiğiniz bağlantıyı telefonda açar, teklifi görür ve “Teklifi onaylıyorum” ya da “Reddet” düğmesine basar. İsterse not yazar.'),
             ('Onaylanan teklif ne olur?', 'Tek tıkla servis kaydına dönüşür; parçalar ve işçilik kayda aktarılır, istediğiniz çalışana atanır.'),
             ('Teklif PDF olarak indirilebilir mi?', 'Evet. Firma adı, telefon, adres ve alt notunuzla PDF olarak indirilir.'),
             ('Tek seferlik teklif için ücretsiz bir yol var mı?', 'Evet. Ücretsiz fiyat teklifi oluşturucumuzla kayıt olmadan teklif hazırlayıp PDF indirebilirsiniz; onay ve takip özellikleri panelde.'),
             ('Hangi pakette var?', 'Teklif ve müşteri onayı Kurumsal pakettedir. Demo hesabında 7 gün ücretsiz denenebilir.')]),
]


def govde(s):
    sol = '<div><h2>%s</h2><p>%s</p><ul class="oz-l">%s</ul></div>' % (E(s['ne']), E(s['ne_p']), ''.join('<li>%s</li>' % E(x) for x in s['ne_l']))
    if s['img']:
        src, alt, w, h = s['img']
        sag = '<figure><img src="%s" alt="%s" width="%d" height="%d" loading="eager" fetchpriority="high"></figure>' % (src, E(alt), w, h)
    else:
        sag = TEL_TEKLIF
    b1 = '<section class="oz"><div class="w oz-i">%s%s</div></section>' % (sol, sag)
    b2 = ('<section class="oz t"><div class="w"><h2>Panelde neler var?</h2><div class="oz-g">%s</div></div></section>'
          % ''.join('<div class="oz-k"><span>%02d</span><h3>%s</h3><p>%s</p></div>' % (i + 1, E(a), E(b)) for i, (a, b) in enumerate(s['kartlar'])))
    b3 = ('<section class="oz"><div class="w"><h2>Nasıl çalışır?</h2><ol class="oz-a">%s</ol></div></section>'
          % ''.join('<li><b>%s</b>%s</li>' % (E(a), E(b)) for a, b in s['adim']))
    b4 = ('<section class="oz t"><div class="w oz-y"><div><h3>Hangi pakette?</h3><div class="oz-p">%s</div><p class="mini" style="font-size:14px;color:#5b6173">Fiyatlar ve paket karşılaştırması için <a href="/fiyatlar.html">Paketler</a> sayfasına bakın.</p></div>'
          '<div><h3>Henüz olmayanlar</h3><ul class="oz-l">%s</ul></div></div></section>'
          % (''.join('<div><b>%s</b><span>%s</span></div>' % (E(a), E(b)) for a, b in s['paket']), ''.join('<li>%s</li>' % E(x) for x in s['yok'])))
    b5 = ('<section class="oz"><div class="w"><h2>İlgili sayfalar</h2><div class="oz-c">%s</div></div></section>'
          % ''.join('<a href="/%s">%s</a>' % (u, E(a)) for a, u in s['ilgili']))
    son = ('<section class="oz t"><div class="w"><div class="oz-son"><div><h2>7 gün ücretsiz deneyin</h2><p>Kart bilgisi istenmez. Kurulumda yardımcı oluyoruz.</p></div>'
           '<a href="/demo.html">Demo hesabı açın</a></div></div></section>')
    return (hero(YOL, s['ad'], s['h1'], E(s['lead']), [('Ücretsiz deneyin', '/demo.html'), ('Paketleri görün', '/fiyatlar.html#paketler')])
            + b1 + b2 + b3 + b4 + b5 + sss_html(s['sss']) + son)


def uret():
    out = []
    for s in SAYFALAR:
        ldler = [ld({"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "OnlineKaydet " + s['h1'], "url": URL + '/' + s['slug'],
                     "applicationCategory": "BusinessApplication", "operatingSystem": "Web, Android", "inLanguage": "tr-TR",
                     "offers": {"@type": "Offer", "price": "990", "priceCurrency": "TRY", "description": "Aylık, Başlangıç paketinden itibaren; 7 gün ücretsiz deneme"}}),
                 sss_ld(s['sss']), yol_ld(YOL, s['slug'], s['ad'])]
        out.append(yaz(s['slug'], s['title'], s['desc'], govde(s), ldler, css=['/v9/ozellik.css?v=1']))
    return out


if __name__ == '__main__':
    print(uret())
