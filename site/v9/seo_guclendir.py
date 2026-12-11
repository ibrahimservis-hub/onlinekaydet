# -*- coding: utf-8 -*-
"""Var olan sayfaları aranan kelimelere göre güçlendirir (yeni kopya sayfa açmadan).

Kelimeler ve aylık arama hacmi (Google Ads, Türkiye, Kasım 2025 - Ekim 2026): randevu sistemi 2.400, ön muhasebe programı 1.900,
stok takip programı 1.900, e-ticaret paketleri 1.600, crm programı 1.300, hazır web sitesi 1.300, site kurma 1.300,
restoran programı 390, oto servis programı 390, oto yıkama programı 320, beyaz eşya servis programı 40 (yükselişte).

Her sayfada: başlık, açıklama, og etiketleri, H1, işaretli bir içerik bölümü (<!--gk--> ... <!--/gk-->) ve ek SSS
(görünür liste + FAQPage verisi). İşaretler sayesinde tekrar çalıştırmak güvenlidir.
v9/seo_uret.py ile sektör sayfaları yeniden üretilirse bu betik ardından yeniden çalıştırılmalıdır.
"""
import html
import json
import os
import re

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
E = html.escape


def kart(baslik, liste):
    return '<div class="oz-k"><h3>%s</h3><p>%s</p></div>' % (E(baslik), E(liste))


def bolum(h2, p, kartlar=(), img=None, linkler=(), ek=''):
    g = ('<div class="oz-g">%s</div>' % ''.join(kart(a, b) for a, b in kartlar)) if kartlar else ''
    fig = ''
    if img:
        fig = '<figure style="margin:26px 0 0;max-width:1000px"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy" style="width:100%%;height:auto;border-radius:14px;border:1px solid #d9dce6"></figure>' % (img[0], E(img[1]), img[2], img[3])
    ln = ('<div class="oz-c">%s</div>' % ''.join('<a href="/%s">%s</a>' % (u, E(a)) for a, u in linkler)) if linkler else ''
    return '<section class="oz t"><div class="w"><h2>%s</h2><p>%s</p>%s%s%s%s</div></section>' % (E(h2), p, g, ek, fig, ln)


SAYFA = {
    'randevu-programi.html': dict(
        title='Randevu Sistemi ve Online Randevu Programı | OnlineKaydet',
        desc='Randevu sistemi: müşteri sitenizden boş saati seçer, randevu ekip takvimine düşer, hatırlatma mesajı gider. Kuaför, klinik, güzellik ve danışmanlık için hazır. İlk 6 ay ücretsiz.',
        h1='Randevu sistemi ve randevu programı',
        govde=bolum('Online randevu sistemi nasıl çalışır?',
                    'Müşteri web sitenizdeki randevu bölümünden hizmeti ve boş saati seçer. Randevu, işi yapacak kişinin takvimine düşer; aynı saate ikinci randevu verilmez. '
                    'Telefonla gelen randevuyu da takvimde boş saate dokunarak eklersiniz. Randevu bittiğinde ödeme kasaya işlenir.',
                    [('Kişi bazında takvim', 'Her çalışanın günü ayrı sütunda; boş saate dokununca o kişiye randevu açılır.'),
                     ('Sitenizden randevu', 'Müşteri hizmeti ve saati kendisi seçer; talep panele düşer. Tam Paket ve Kurumsal’da.'),
                     ('Çakışma kontrolü', 'Aynı kişiye aynı saatte iki randevu verilmez.'),
                     ('Hatırlatma mesajı', 'Randevudan önce SMS ya da WhatsApp hatırlatması (sağlayıcı bağlıysa).'),
                     ('Müşteri geçmişi', 'Önceki randevular, notlar (renk formülü, alerji) ve ödemeler müşteri kartında.'),
                     ('Kasa ve prim', 'Randevu ödemesi kasaya, çalışanın primi ekip ekranına işlenir.')],
                    img=('/v9/img/panel-k-takvim.webp', 'OnlineKaydet panelinde randevu takvimi: iki çalışanın gün içindeki randevuları', 1400, 875),
                    linkler=[('Kuaför randevu programı', 'kuafor-randevu-programi.html'), ('Güzellik salonu randevu programı', 'guzellik-randevu-programi.html'),
                             ('Diş kliniği randevu programı', 'dis-klinigi-randevu-programi.html'), ('Personel takip programı', 'personel-takip-programi.html')]),
        sss=[('Online randevu sistemi hangi pakette?', 'Müşterinin sitenizden kendisi randevu aldığı online randevu Tam Paket ve Kurumsal’dadır. Panel içindeki randevu takvimi tüm paketlerde vardır. İlk 6 ay ücretsiz denenebilir.'),
             ('Aynı saate iki randevu verilir mi?', 'Hayır. Bir çalışanın dolu saatine ikinci randevu verilmez; başka bir çalışan boşsa ona verilebilir.'),
             ('Müşteriye randevu hatırlatması gider mi?', 'Evet. SMS ya da WhatsApp sağlayıcınızı bağladığınızda randevudan önce hazır metinle hatırlatma gönderilir; metni değiştirebilirsiniz.')]),
    'stok-siparis-programi.html': dict(
        title='Stok Takip Programı: Stok, Sipariş, Depo ve Barkod | OnlineKaydet',
        desc='Stok takip programı: barkodlu satış, çoklu depo, lot ve son kullanma tarihi, sayım, düşük stok uyarısı, tedarikçi XML aktarımı ve pazaryeri stok eşitleme. İlk 6 ay ücretsiz.',
        h1='Stok takip programı',
        govde=bolum('Stok takip programında neler var?',
                    'Ürünü bir kez girersiniz; satış, sipariş ve iade olunca stok kendiliğinden değişir. Pazaryerlerinde satıyorsanız stok ve fiyat oralara da gider, '
                    'böylece elinizde olmayan ürünü satmazsınız. Henüz programa geçmediyseniz <a href="/stok-takip-araci.html">ücretsiz stok takip aracıyla</a> listenizi Excel’e alabilirsiniz.',
                    [('Barkodlu hızlı satış', 'Barkodu okutun, sepeti kapatın; stok düşer, kasa güncellenir.'),
                     ('Çoklu depo', 'Depo bazında stok ve depolar arası aktarım.'),
                     ('Lot ve son kullanma tarihi', 'Lot numarası ve SKT takibi, tarihi yaklaşan ürün uyarısı.'),
                     ('Stok sayımı', 'Sayılan adetleri girin; farklar listelenir, stok sayıma göre düzeltilir.'),
                     ('Düşük stok uyarısı', 'Belirlediğiniz adedin altına inen ürün listelenir.'),
                     ('Tedarikçi XML ve Excel', 'Tedarikçi XML’inden ürün, fiyat ve stok aktarımı; 6, 12 ya da 24 saatte bir güncelleme.'),
                     ('Pazaryeri stoğu', 'Trendyol, Hepsiburada ve diğer bağlı kanallara stok ve fiyat gider.'),
                     ('Toplu fiyat', 'Kategori ya da markaya yüzde veya tutar zammı tek işlemde.')],
                    img=('/v9/img/panel-d-urun.webp', 'OnlineKaydet panelinde ürün ve stok ekranı', 1400, 875),
                    linkler=[('Ücretsiz stok takip aracı (Excel)', 'stok-takip-araci.html'), ('Ön muhasebe programı', 'muhasebe-ve-stok.html'),
                             ('Pazaryeri entegrasyonu', 'pazaryeri-entegrasyonu.html'), ('Barkod oluşturucu', 'barkod-olusturucu.html')]),
        sss=[('Stok takip programı ne işe yarar?', 'Hangi üründen kaç adet olduğunu, nerede durduğunu ve ne zaman biteceğini gösterir. Satış ve siparişle stok kendiliğinden düşer, azalan ürün için uyarı verir.'),
             ('Pazaryeri stoklarım eşitlenir mi?', 'Evet. Bağlı pazaryerlerine stok ve fiyat değişikliği panelden gönderilir; pazaryerinden gelen sipariş de stoktan düşer.'),
             ('Excel’deki ürünlerimi aktarabilir miyim?', 'Evet. Ürünleri Excel ya da tedarikçi XML’i ile toplu aktarabilirsiniz.')]),
    'musteri-takip-programi.html': dict(
        title='Müşteri Takip Programı (CRM): Müşteri Kartı, Geçmiş ve Hatırlatma | OnlineKaydet',
        desc='Müşteri takip programı ve CRM: müşteri kartı, iş ve ödeme geçmişi, müşterinin nereden geldiği, hatırlatma, kampanya ve sadakat puanı tek panelde. İlk 6 ay ücretsiz.',
        h1='Müşteri takip programı (CRM)',
        govde=bolum('CRM programında neler var?',
                    'Her müşterinin tek bir kartı var: telefon, notlar, yapılan işler, ödemeler ve borç. Müşterinin sizi nereden bulduğu (Google, reklam, tavsiye) da kayda geçer; '
                    'hangi kanalın gerçekten iş getirdiğini raporda görürsünüz.',
                    [('Müşteri kartı', 'İletişim bilgisi, not, etiket, iş ve ödeme geçmişi tek ekranda.'),
                     ('Müşteri 360', 'Kaynak, arama, talep, iş ve ciro sırasıyla: müşteri size nasıl ulaştı ve ne kazandırdı.'),
                     ('Filtreler', 'Yeni, düzenli, uzun süredir gelmeyen ve ödeme bekleyen müşteriler ayrı listede.'),
                     ('Satış sonrası hatırlatma', 'Bakım ve kontrol zamanı gelen müşteriye hazır metinle mesaj (sağlayıcı bağlıysa).'),
                     ('Kampanya ve kupon', 'Kupon, sadakat puanı ve toplu kampanya mesajı; yalnızca izin veren müşterilere.'),
                     ('Web formu talepleri', 'Sitenizden gelen talep müşteri kartına ve işe tek tıkla çevrilir.'),
                     ('Excel’e aktarma', 'Müşteri listesini filtreleriyle birlikte Excel dosyası olarak indirirsiniz.'),
                     ('Müşteri portalı', 'Kurumsal pakette müşteri kendi işlerini ve belgelerini bağlantıyla görür.')],
                    img=('/v9/img/bilgi/m_liste.webp', 'OnlineKaydet panelinde müşteri listesi ve filtreler', 1000, 602),
                    linkler=[('İş takip programı', 'is-takip-programi.html'), ('Cari hesap takip programı', 'cari-hesap-takip-programi.html'),
                             ('Teklif hazırlama programı', 'teklif-hazirlama-programi.html'), ('Randevu sistemi', 'randevu-programi.html')]),
        sss=[('CRM programı ile müşteri takip programı aynı şey mi?', 'Küçük işletmeler için büyük ölçüde evet. İkisi de müşteri bilgisini, geçmişini ve sonraki adımı tek yerde tutar. OnlineKaydet’te buna kasa, iş ve web sitesi de bağlıdır.'),
             ('Müşteri listemi Excel olarak alabilir miyim?', 'Evet. Müşteri listesi, seçtiğiniz filtreyle birlikte Excel dosyası olarak indirilir.'),
             ('Müşterinin nereden geldiğini görebilir miyim?', 'Evet. Talebin kaynağı (arama, reklam, tavsiye, site formu) kayda yazılır ve raporda kaynak bazında iş ve ciro görünür.')]),
    'muhasebe-ve-stok.html': dict(
        title='Ön Muhasebe Programı: Kasa, Cari, Çek-Senet ve Stok | OnlineKaydet',
        desc='Ön muhasebe programı: kasa, banka ve POS hesapları, gelir-gider, cari ve alacak takibi, çek-senet, personel ödemeleri, stok ve mali müşavir erişimi tek panelde. İlk 6 ay ücretsiz.',
        h1='Ön muhasebe ve stok programı',
        govde=bolum('Ön muhasebe programında neler var?',
                    'Ön muhasebe, işletmenin günlük para hareketini tutmaktır: ne girdi, ne çıktı, kim borçlu, ne zaman ödenecek. Panelde her tahsilat ilgili işe ya da satışa bağlıdır; '
                    'ay sonunda kâr-zarar ve nakit akışı hazırdır. Resmi defter ve beyanname için mali müşavirinizle çalışmaya devam edersiniz; ona salt okunur erişim verebilirsiniz.',
                    [('Kasa, banka, POS', 'Hesaplar ayrı tutulur, aralarında virman yapılır; gün sonunda kasa sayımı.'),
                     ('Gelir ve gider', 'Kira, fatura, malzeme gibi giderler kategoriyle; sabit giderler her ay kendiliğinden.'),
                     ('Cari ve alacak', 'Veresiye ve kısmi ödemeler, alacak yaşlandırma, ödeme hatırlatma.'),
                     ('Çek ve senet', 'Portföy, vade, ciro ve tahsil durumu; 7 gün içinde vadesi gelenler.'),
                     ('Personel ödemeleri', 'Maaş, avans ve prim kasadan düşer, kişi bazında toplam görünür.'),
                     ('Kâr-zarar ve nakit akışı', 'Gün, hafta, ay ve dönem karşılaştırmalı raporlar; Excel’e aktarma.'),
                     ('Fatura taslağı', 'Siparişlerden toplu fatura taslağı, KDV satır bazında ayrılır; e-arşiv bağlantısı Kurumsal’da.'),
                     ('Mali müşavir', 'Süreli, salt okunur bağlantı ya da CSV dosyası.')],
                    img=('/v9/img/bilgi/n_kasa.webp', 'OnlineKaydet panelinde kasa ekranı ve çek-senet sekmesi', 1280, 800),
                    linkler=[('Cari hesap takip programı', 'cari-hesap-takip-programi.html'), ('Personel takip programı', 'personel-takip-programi.html'),
                             ('Stok takip programı', 'stok-siparis-programi.html'), ('KDV hesaplama', 'kdv-hesaplama.html'), ('Tahsilat makbuzu', 'tahsilat-makbuzu.html')]),
        sss=[('Ön muhasebe programı nedir?', 'İşletmenin günlük gelir, gider, kasa, cari ve stok hareketlerini tutan programdır. Resmi muhasebe kayıtları ve beyannameler mali müşavir tarafından hazırlanır.'),
             ('Resmi muhasebe programının yerine geçer mi?', 'Hayır. Panel günlük takip içindir; resmi defter ve beyanname için mali müşavirinizle çalışırsınız. Müşavirinize salt okunur erişim ya da dosya verebilirsiniz.'),
             ('Ön muhasebe hangi pakette?', 'Muhasebe ve kasa Profesyonel paketten itibaren vardır; online tahsilat ve e-arşiv bağlantısı Kurumsal’dadır.')]),
    'web-sitesi.html': dict(
        title='Hazır Web Sitesi Kurma: Sektöre Hazır Tema, Kodsuz Editör | OnlineKaydet',
        desc='Hazır web sitesi: sektörünüze uygun temayı seçin, yazı ve resimleri panelden değiştirin, alan adınızı bağlayın. Site kurma için kod bilgisi gerekmez. İlk 6 ay ücretsiz.',
        h1='Hazır web sitesi: kendiniz düzenleyin',
        govde=bolum('Hazır web sitesi ile site kurma 4 adımda',
                    'Sıfırdan site yaptırmak haftalar sürer; hazır sitede iskelet, sayfalar ve telefon görünümü baştan hazırdır. Siz yazıyı, resmi ve iletişim bilgisini değiştirirsiniz. '
                    'Sitedeki formdan, randevudan ve siparişten gelen her şey aynı panele düşer.',
                    [('1. Temayı seçin', 'Sektörünüze göre hazırlanmış temalardan birini seçin; hizmetler, SSS ve iletişim bölümleri hazır gelir.'),
                     ('2. İçeriği girin', 'Her bölümün yazısını, yazı tipini ve resmini panelden değiştirin.'),
                     ('3. Alan adını bağlayın', 'Kendi alan adınızı bağlarız; SSL sertifikası dahil.'),
                     ('4. Yayına alın', 'Değişiklik anında yayına girer; Google için başlık ve açıklama alanları hazır.')],
                    linkler=[('Temaları görün', 'temalar.html'), ('E-ticaret sitesi kurmak', 'e-ticaret-sitesi-kurmak.html'), ('QR menü oluşturucu', 'qr-menu-olusturucu.html')]),
        sss=[('Hazır web sitesi ile kendi sitem arasında fark var mı?', 'Site sizin alan adınızla yayınlanır ve içeriği tamamen sizindir. Fark, tasarımın ve teknik altyapının hazır gelmesidir; kod yazmanız gerekmez.'),
             ('Site kurma için teknik bilgi gerekir mi?', 'Hayır. Yazı, resim ve bölüm değişikliklerini panelden yaparsınız; alan adı ve kurulumda destek veriyoruz.'),
             ('Web sitesi hangi pakette?', 'Web sitesi, temalar, editör ve alan adı Tam Paket ve Kurumsal’dadır.')]),
    'e-ticaret.html': dict(
        title='E-Ticaret Paketleri ve Altyapısı: Ürün, Sipariş, Pazaryeri | OnlineKaydet',
        desc='E-ticaret paketi ve altyapısı: ürün, stok, sipariş, kargo, kampanya, iade, pazaryeri ve bayi (B2B) tek panelde. Ek modül ücreti yok, 6 ay ücretsiz başlayın.',
        h1=None,
        govde=bolum('E-ticaret paketleri: hangi pakette ne var?',
                    'E-ticaret, OnlineKaydet’in <a href="/fiyatlar.html#paketler">Kurumsal paketinde</a> yer alır. Ürün, sipariş, kargo, iade, kampanya ve pazaryeri ekranlarının hepsi açıktır; '
                    'ayrıca modül ya da sipariş başına komisyon ücreti alınmaz. Sanal POS ve kargo firması sözleşmeleri sizin adınızadır.',
                    [('Ürün ve stok', 'Varyant, barkod, çoklu depo, lot ve SKT; XML ve Excel aktarımı.'),
                     ('Sipariş ve kargo', 'Sipariş durumları, kargo etiketi ve toplu işlemler.'),
                     ('Pazaryeri', 'Trendyol, Hepsiburada ve diğer bağlı kanallara ürün, stok ve fiyat.'),
                     ('Kampanya', 'X al Y öde, kademeli indirim, sepet indirimi, kupon ve bedava kargo.'),
                     ('Bayi (B2B)', 'Bayiye özel toptan fiyat, asgari sipariş ve cari defter.'),
                     ('E-arşiv bağlantısı', 'Siparişlerden toplu fatura taslağı ve entegratör bağlantısı.')],
                    linkler=[('Paketler ve fiyatlar', 'fiyatlar.html'), ('E-ticaret sitesi kurmak', 'e-ticaret-sitesi-kurmak.html'),
                             ('Pazaryeri entegrasyonu', 'pazaryeri-entegrasyonu.html'), ('Pazaryeri komisyon hesaplama', 'komisyon-hesaplama.html')]),
        sss=[('E-ticaret hangi pakette?', 'Kurumsal pakette. Ürün, sipariş, kargo, iade, kampanya ve pazaryeri ekranlarının hepsi açıktır; ek modül ücreti yoktur.'),
             ('Satış başına komisyon alıyor musunuz?', 'Hayır. Aylık paket ücreti dışında sipariş başına komisyon alınmaz. Sanal POS ve pazaryerlerinin kendi komisyonları ayrıdır.'),
             ('Başka bir altyapıdan geçebilir miyim?', 'Evet. Ürünlerinizi XML ya da Excel ile aktarabilirsiniz; geçiş adımları için E-ticaret altyapı geçişi sayfasına bakın.')]),
    'lokanta-siparis-rezervasyon-programi.html': dict(
        title='Restoran Programı: Sipariş, Rezervasyon ve QR Menü | Lokanta | OnlineKaydet',
        desc='Restoran ve lokanta programı: masa rezervasyonu, sipariş, QR menü ve masa kartı, Trendyol Yemek fiyat güncellemesi, kasa ve web sitesi tek panelde. İlk 6 ay ücretsiz.',
        h1='Restoran ve lokanta programı: sipariş ve rezervasyon',
        govde=bolum('QR menü ve masa kartı',
                    'Panelde QR menü sabit bir bağlantıya bağlıdır: fiyatı panelden değiştirdiğinizde masadaki kart aynı kalır. Masa sayısı kadar numaralı kart A4’e dörder dörder basılır; '
                    'kart tasarımında logonuz, renginiz ve yazı tipiniz kullanılır. Panelden önce denemek isterseniz <a href="/qr-menu-olusturucu.html">ücretsiz QR menü oluşturucuyla</a> menünüzü hemen hazırlayabilirsiniz.',
                    [('Menü panelden', 'Ürün, fiyat ve fotoğraf ürün kaydından gelir; değişiklik anında menüde.'),
                     ('Masa numaralı kart', 'Her masaya ayrı karekod; 5 hazır kart stili.'),
                     ('Sitede aynı menü', 'QR menüdeki ürünler web sitenizde de görünür.'),
                     ('Yemek platformları', 'Trendyol Yemek’e fiyat ve satış durumu; Yemeksepeti, Getir ve Migros için menü dosyası.')],
                    img=('/v9/img/panel-lokanta-etiket.webp', 'OnlineKaydet panelinde restoran QR masa kartı tasarım ekranı', 1200, 791),
                    linkler=[('Ücretsiz QR menü oluşturucu', 'qr-menu-olusturucu.html'), ('Lokanta web sitesi', 'lokanta-web-sitesi.html'), ('Lokanta muhasebe programı', 'lokanta-muhasebe-programi.html')]),
        sss=[('Restoran programında QR menü var mı?', 'Evet. Web sitesi olan paketlerde (Tam Paket ve Kurumsal) QR menü ve masa numaralı kart basımı vardır; menü panelden güncellenir, kart değişmez.'),
             ('QR menü tek başına yeterli mi?', 'Hayır. Fiyat Etiketi Yönetmeliği’ne göre tüketici isterse fiyat listesi fiziksel olarak da gösterilmelidir. Panelden menünüzü A4 olarak yazdırabilirsiniz.')]),
    'oto-servis-servis-takip-programi.html': dict(
        title='Oto Servis Programı: İş Emri, Servis Takibi ve Kasa | OnlineKaydet',
        desc='Oto servis programı: araç kabul ve iş emri, parça ve işçilik, servis takibi, müşteriye durum mesajı, kasa ve web sitesi tek panelde. 6 ay ücretsiz başlayın.',
        h1='Oto servis programı ve servis takibi', govde='', sss=[]),
    'oto-yikama-servis-takip-programi.html': dict(
        title='Oto Yıkama Programı: Araç Kaydı, Randevu ve Kasa | OnlineKaydet',
        desc='Oto yıkama programı: araç ve plaka kaydı, yıkama paketleri, randevu, kasa, personel primi ve web sitesi tek panelde. 6 ay ücretsiz başlayın.',
        h1='Oto yıkama programı', govde='', sss=[]),
    'beyaz-esya-servis-takip-programi.html': dict(
        title='Beyaz Eşya Servis Programı: Servis Takibi, Usta ve Kasa | OnlineKaydet',
        desc='Beyaz eşya servis programı: cihaz ve arıza kaydı, usta atama, parça ve garanti takibi, servis fişi, kasa ve web sitesi tek panelde. İlk 6 ay ücretsiz.',
        h1='Beyaz eşya servis programı', govde='', sss=[]),
}


def faq_ekle(t, sss):
    if not sss:
        return t
    # görünür SSS: ilk "Sık sorulan sorular" bölümünün son </details>'inden sonra
    i = t.find('Sık sorulan sorular')
    if i > 0:
        j = t.rfind('</details>', i, t.find('</section>', i))
        if j > 0:
            j += len('</details>')
            cls = re.search(r'<details( class="[^"]*")?', t[i:]).group(1) or ''
            t = t[:j] + '<!--gks-->' + ''.join('<details%s><summary>%s</summary><p>%s</p></details>' % (cls, E(s), E(c)) for s, c in sss) + '<!--/gks-->' + t[j:]
    else:
        # sayfada SSS yoksa görünür bölüm ekle
        t = t.replace('<!--/gk-->', '<section class="oz"><div class="w"><div class="yz"><h2 style="margin-top:0">Sık sorulan sorular</h2>%s</div></div></section><!--/gk-->'
                      % ''.join('<details class="sssd"><summary>%s</summary><p>%s</p></details>' % (E(s), E(c)) for s, c in sss), 1)
    m = re.search(r'<script type="application/ld\+json"[^>]*>(\{[^<]*"FAQPage"[^<]*\})</script>', t)
    yeni = [{"@type": "Question", "name": s, "acceptedAnswer": {"@type": "Answer", "text": c}} for s, c in sss]
    if m:
        d = json.loads(m.group(1))
        ad = {q['name'] for q in d['mainEntity']}
        d['mainEntity'] += [q for q in yeni if q['name'] not in ad]
        t = t[:m.start(1)] + json.dumps(d, ensure_ascii=False) + t[m.end(1):]
    else:
        t = t.replace('</head>', '<script type="application/ld+json">%s</script></head>' % json.dumps(
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": yeni}, ensure_ascii=False), 1)
    return t


def temizle(t):
    t = re.sub(r'<!--gk-->.*?<!--/gk-->', '', t, flags=re.S)
    t = re.sub(r'<!--gks-->.*?<!--/gks-->', '', t, flags=re.S)
    t = t.replace('<link rel="stylesheet" href="/v9/ozellik.css?v=1">', '')
    return t


def uygula(slug, s, ozgun_faq):
    p = os.path.join(SITE, slug)
    t = temizle(open(p, encoding='utf-8').read())
    # FAQPage verisinden daha önce eklediğimiz soruları çıkar
    m = re.search(r'<script type="application/ld\+json"[^>]*>(\{[^<]*"FAQPage"[^<]*\})</script>', t)
    if m:
        d = json.loads(m.group(1))
        d['mainEntity'] = [q for q in d['mainEntity'] if q['name'] not in ozgun_faq]
        t = t[:m.start(1)] + json.dumps(d, ensure_ascii=False) + t[m.end(1):]
    t = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(s['title'], False), t, count=1, flags=re.S)
    for k, v in (('name="description"', s['desc']), ('property="og:title"', s['title']), ('property="og:description"', s['desc'])):
        t = re.sub(r'<meta %s content="[^"]*">' % re.escape(k), '<meta %s content="%s">' % (k, E(v)), t, count=1)
    if s.get('h1'):
        t = re.sub(r'(<h1[^>]*>).*?(</h1>)', lambda m: m.group(1) + E(s['h1']) + m.group(2), t, count=1, flags=re.S)
    if s['govde']:
        t = t.replace('</head>', '<link rel="stylesheet" href="/v9/ozellik.css?v=1"></head>', 1)
        blok = '<!--gk-->' + s['govde'] + '<!--/gk-->'
        i = t.find('Sık sorulan sorular')
        if i > 0:
            k = t.rfind('<section', 0, i)
            t = t[:k] + blok + t[k:]
        else:
            k = t.find('</main>')
            # e-ticaret gibi SSS'siz sayfalarda: ana içeriğin sonuna, son CTA bölümünden önce
            t = t[:k] + blok + t[k:]
    t = faq_ekle(t, s['sss'])
    open(p, 'w', encoding='utf-8').write(t)
    return slug


def calistir():
    tum = {q for s in SAYFA.values() for q, _ in s['sss']}
    return [uygula(k, v, tum) for k, v in SAYFA.items()]


if __name__ == '__main__':
    print(calistir())
