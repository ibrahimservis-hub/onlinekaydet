# -*- coding: utf-8 -*-
"""Aranan kelimelere göre ikinci güçlendirme turu (Aralık 2026). Yeni kopya sayfa açmaz; var olan sayfaları büyütür.

Kelimeler ve aylık arama hacmi (Google Ads, Türkiye, Aralık 2026): muhasebe programı 8.100, web sitesi kurma 5.400,
internet sitesi kurmak 2.400, diyetisyen programı 2.900, web sitesi fiyatları 1.900, ön muhasebe programı 1.900,
veresiye defteri 1.000, emlak sitesi 1.000, stok takip programı ücretsiz 590, servis formu 480, barkod programı 390,
barkodlu satış 390, market programı 390, hızlı satış 320, sipariş takip programı 320, halı yıkama programı 260,
online muhasebe 210, emlak programı 210, cari takip 210, spor salonu programı 140, servis takip programı 110,
servis programı 110, veteriner programı 70, sürücü kursu programı 50.

seo_guclendir.py'nin <!--gk--> bloklarına dokunmaz; bu betiğin eklemeleri <!--gk2--> ... <!--/gk2--> ve <!--gks2--> ... <!--/gks2-->
işaretleri arasındadır, tekrar çalıştırmak güvenlidir. 'sitemap': True olan sayfalara <!--sitemap:dahil--> konur
(tools/sitemap_uret.py şablon varyant kuralına rağmen haritaya alır).
Sektör sayfaları ya da v9/seo_uret.py çıktıları yeniden üretilirse önce seo_guclendir.py, sonra bu betik çalıştırılmalıdır.
"""
import html
import json
import os
import re

from seo_guclendir import bolum

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
E = html.escape
CSS = '<link rel="stylesheet" href="/v9/ozellik.css?v=1g2">'
DAHIL = '<!--sitemap:dahil-->'


def liste(baslik, maddeler):
    return '<h3 style="margin-top:26px">%s</h3><ul class="oz-l">%s</ul>' % (E(baslik), ''.join('<li>%s</li>' % E(m) for m in maddeler))


SAYFA = {
    # ---------------------------------------------------------------- servis
    'servis-takip-programi.html': dict(
        title='Servis Takip Programı: Teknik Servis Kaydı, Servis Formu ve Garanti | OnlineKaydet',
        desc='Servis takip programı: cihaz ve arıza kaydı, imzalı servis formu, atölye teslim fişi, seri no ve garanti, yedek parça, bakım hatırlatma, usta ekranı ve kasa tek panelde. İlk 6 ay ücretsiz.',
        h1='Servis takip programı: teknik servis kaydından tahsilata',
        govde=bolum('Teknik servis kaydı panelde nasıl ilerler?',
                    'Müşteri arar ya da sitenizden talep bırakır; kayıt açılır ve usta atanır. Usta işi telefonundaki ekranda görür, yola çıkınca müşteriye “usta yolda” bilgisi gider. '
                    'Arıza tespiti, yapılan işlem, parça ve işçilik servis formuna yazılır, müşteri formu ekranda imzalar. Tahsilat kasaya, ödenmeyen tutar müşterinin cari hesabına geçer.',
                    [('Servis formu', 'Cihaz, marka, model, seri numarası, garanti durumu, müşteri şikâyeti, tespit edilen arıza ve yapılan işlem tek formda.'),
                     ('İmza ve servis fişi', 'Müşteri formu ekranda imzalar; servis fişi PDF olarak hazırlanır, önce ve sonra fotoğrafları küçük görsel olarak eklenir.'),
                     ('Atölyeye alma', 'Yerinde onarılamayan cihaz için fiş numarası, aksesuar ve dış durum, tahmini teslim tarihi ve imza; A4 ya da 80/58 mm termal yazıcıdan basılır.'),
                     ('Cihaz QR etiketi', 'Cihaza yapıştırılan etiket okutulunca servis geçmişi ve garanti durumu görünür.'),
                     ('Yedek parça ve işçilik', 'Parça stoktan seçilir ve stoktan düşer; stokta olmayan parça elle yazılır, toplam kendiliğinden hesaplanır.'),
                     ('Periyodik bakım hatırlatma', 'Kombi, klima ve kazan işlerinde bakım zamanı gelen müşteriye mesaj gider; müşteri tek dokunuşla servis talebi açar.'),
                     ('Usta ekranı', 'Usta yalnız kendi işlerini görür; isterseniz müşteri telefonu maskelenir, aramalar kayda geçer.'),
                     ('İş adımları', 'Kayıt açıldı, yolda, işlemde, parça bekliyor, tamamlandı: her işin hangi adımda olduğu listede görünür.')],
                    linkler=[('Kombi servis programı', 'kombi-servis-takip-programi.html'), ('Klima servis programı', 'klima-servis-takip-programi.html'),
                             ('Beyaz eşya servis programı', 'beyaz-esya-servis-takip-programi.html'), ('Oto servis programı', 'oto-servis-servis-takip-programi.html'),
                             ('Servis formu şablonu', 'servis-formu-sablonu.html'), ('Teklif hazırlama programı', 'teklif-hazirlama-programi.html')])
        + bolum('Servis programı seçerken nelere bakılır?',
                'Servis işinde program, telefonda verilen sözü kayda çevirmelidir: hangi cihaz geldi, ne yapıldı, ne parası alındı ve garanti ne zaman bitiyor. '
                'Karşılaştırırken aşağıdaki sorulara bakın.',
                ek=liste('Karşılaştırma listesi', [
                    'Cihaz geçmişi seri numarası ve müşteriyle birlikte tutuluyor mu?',
                    'Usta sahadan telefonla kayıt açıp kapatabiliyor, müşteriye imza attırabiliyor mu?',
                    'Kullanılan parça stoktan düşüyor ve fiyata ekleniyor mu?',
                    'Atölyeye alınan cihaz için teslim fişi basılıyor mu?',
                    'Bakım zamanı gelen müşteriye hatırlatma gidiyor mu?',
                    'Tahsil edilmeyen tutar cari hesapta görünüyor mu?',
                    'Web sitenizden gelen talep doğrudan kayda dönüşüyor mu?'])
                + liste('Henüz olmayanlar', [
                    'Canlı saha takibi ve otomatik iş atama yalnız Kurumsal pakettedir.',
                    'Yazarkasa ve e-irsaliye bağlantısı yoktur; fatura için e-arşiv entegratörü bağlantısı Kurumsal’dadır.'])),
        sss=[('Teknik servis programı ile servis takip programı aynı şey mi?', 'Evet, ikisi de servis kaydı, usta, parça ve tahsilatı tutan programı anlatır. OnlineKaydet’te buna müşteri geçmişi, kasa ve web sitesi de bağlıdır.'),
             ('Servis formunu müşteriye imzalatabilir miyim?', 'Evet. Müşteri formu usta ekranında parmağıyla imzalar; imzalı servis fişi PDF olarak saklanır.'),
             ('Atölyeye aldığım cihazı nasıl takip ederim?', 'Atölyeye Al düğmesiyle teslim alma formu oluşur; cihaz Atölye listesinde “Atölyede”, “Hazır” ve “Teslim edildi” durumlarıyla izlenir.'),
             ('Seri numarası ve garanti durumu tutulur mu?', 'Evet. Servis formunda seri numarası ve garanti durumu (garantili, garanti dışı) alanları vardır; cihazın QR etiketinden de görünür.'),
             ('Bakım zamanı gelen müşterilere hatırlatma gider mi?', 'Evet. Kombi, klima ve kazan işlerinde bakım zamanı gelen müşteriler listelenir; SMS ya da WhatsApp sağlayıcınız bağlıysa hatırlatma gönderilir.')]),
    # ---------------------------------------------------------------- barkod / hızlı satış
    'barkodlu-hizli-satis-programi.html': dict(
        title='Barkodlu Satış Programı ve Barkod Programı: Hızlı Satış Ekranı | OnlineKaydet',
        desc='Barkodlu satış programı: barkodu okutun, nakit, kart ya da havale seçin; stok düşer, satış kasaya yazılır. Market, mağaza ve tezgâh için hızlı satış. İlk 6 ay ücretsiz.',
        h1='Barkodlu satış programı: hızlı satış ekranı',
        govde=bolum('Market ve mağaza için barkod programında neler var?',
                    'Hızlı satış ekranı kasa başında kullanılır. Ürün, barkodu okutularak ya da stok kodu ve adıyla bulunur; satış tamamlanınca stok düşer ve tutar kasaya '
                    '“Perakende satış” geliri olarak yazılır. Barkodu olmayan ürünler için <a href="/barkod-olusturucu.html">barkod oluşturucuyla</a> etiket hazırlayabilirsiniz.',
                    [('Barkod okuyucu', 'USB ya da Bluetooth okuyucu klavye gibi çalışır; sürücü kurmanız gerekmez.'),
                     ('Stok kontrolü', 'Stokta olmayan ürün eklenirken uyarı verilir; yetersiz stokta satış tamamlanmaz.'),
                     ('Ödeme türü ve indirim', 'Nakit, kart ya da havale seçilir; sepete tutar olarak indirim yazılır.'),
                     ('Fiş numarası', 'Her satış fiş numarasıyla kaydedilir; son satışlar ve günün toplamı ekranda.'),
                     ('Tek stok', 'Tezgâhta satılan ürün online mağaza ve bağlı pazaryerlerinin stoğundan da düşer.'),
                     ('Raporlar', 'Günlük satış, kasa ve stok hareketleri aynı panelin raporlarında.')],
                    linkler=[('Barkod oluşturucu', 'barkod-olusturucu.html'), ('Stok takip programı', 'stok-siparis-programi.html'),
                             ('Ön muhasebe programı', 'muhasebe-ve-stok.html'), ('Market programı', 'sektor-market.html')],
                    ek=liste('Henüz olmayanlar', [
                        'Yazarkasa (ÖKC) bağlantısı yok; yasal fişi mevcut yazarkasanızdan kesmeye devam edersiniz.',
                        'İnternet olmadan (çevrimdışı) satış yok.',
                        'Hızlı satışta veresiye seçeneği yok; veresiye ve kısmi ödeme iş kayıtlarında tutulur.'])),
        sss=[('Barkod programı market ve bakkal için uygun mu?', 'Barkodla tezgâh satışı, stok ve kasa takibi için uygundur. Yazarkasa bağlantısı olmadığı için yasal fişi mevcut yazarkasanızdan kesmeye devam edersiniz.'),
             ('Hızlı satışta veresiye yazılır mı?', 'Hayır. Hızlı satış ekranında ödeme türü nakit, kart ya da havaledir. Veresiye ve kısmi ödeme iş kayıtlarında ve cari hesapta tutulur.'),
             ('Barkodu olmayan ürünleri nasıl satarım?', 'Ürünü stok kodu ya da adıyla bulabilirsiniz. İsterseniz barkod oluşturucuyla ürüne barkod üretip etiketini yazdırırsınız.')]),
    # ---------------------------------------------------------------- muhasebe
    'muhasebe-ve-stok.html': dict(
        title='Muhasebe Programı ve Ön Muhasebe: Kasa, Cari, Çek-Senet, Stok | OnlineKaydet',
        desc='Muhasebe programı: ön muhasebe, gelir-gider, kasa ve banka, cari ve veresiye, çek-senet, stok ve mali müşavir erişimi. Online çalışır, kurulum gerekmez. İlk 6 ay ücretsiz.',
        h1=None,
        govde=bolum('Online muhasebe programı ile gelir gider takibi',
                    'Panel tarayıcıda çalışır; bilgisayara kurulum gerekmez, telefondan ve tabletten de açılır. Gelir ve giderler kategoriyle girilir, kira ve abonelik gibi sabit giderler '
                    'her ay kendiliğinden yazılır. Bankadan indirdiğiniz ekstreyi CSV olarak yükleyip hareketleri içeri alırsınız.',
                    [('Gelir gider takibi', 'Her hareket kategori, hesap ve tarihle; aylık kâr-zarar ve nakit akışı raporu hazır.'),
                     ('Banka ekstresi', 'CSV ekstrede tarih, açıklama ve tutar sütunları tanınır.'),
                     ('Döviz kuru', 'Günlük TCMB kuru panelde; dövizli işlemler TL karşılığıyla görünür.'),
                     ('Dönem kilidi', 'Mali müşavirinizle kapattığınız dönemde tahsilat ve hareket değiştirilemez.')],
                    linkler=[('Ücretsiz muhasebe programı', 'ucretsiz-muhasebe-programi.html'), ('Veresiye ve cari takibi', 'cari-hesap-takip-programi.html'),
                             ('Barkodlu satış programı', 'barkodlu-hizli-satis-programi.html')]),
        sss=[('Online muhasebe programı bilgisayara kurulur mu?', 'Hayır. Panel tarayıcıda çalışır; bilgisayar, tablet ya da telefondan girersiniz. Veriler sunucuda yedeklenir.'),
             ('Gelir gider takibi için Excel yerine kullanılır mı?', 'Evet. Gelir ve giderler kategoriyle tutulur, aylık kâr-zarar raporu hazırlanır; istediğinizde Excel’e aktarırsınız.'),
             ('Ücretsiz muhasebe programı var mı?', 'Yeni hesaplarda ilk 6 ay ücretsizdir, kurulum ücreti alınmaz ve kart bilgisi istenmez. Sonra Profesyonel paketle devam edilir.')]),
    # ---------------------------------------------------------------- cari / veresiye
    'cari-hesap-takip-programi.html': dict(
        title='Cari Hesap Takip Programı ve Veresiye Defteri: Alacak, Çek-Senet | OnlineKaydet',
        desc='Cari hesap takip programı ve dijital veresiye defteri: müşteri borcu, parça parça tahsilat, ekstre, açılış bakiyesi, alacak yaşlandırma, çek-senet ve ödeme hatırlatma. İlk 6 ay ücretsiz.',
        h1='Cari hesap takip programı ve veresiye defteri',
        govde=bolum('Kâğıt veresiye defteri yerine dijital cari',
                    'Defterde borç sayfalara dağılır, kimin ne zaman ne ödediği silinip yeniden yazılır. Panelde her borç bir işe bağlıdır, her tahsilat tarihiyle ayrı satır olarak kalır; '
                    'müşterinin kalan borcu ve ekstresi tek tıkla açılır.',
                    [('Ekstre', 'Borç, tahsilat ve kalan bakiye tarih sırasıyla; tarih aralığı seçilir, CSV olarak indirilir.'),
                     ('Açılış bakiyesi', 'Defterdeki eski borçları açılış (devir) bakiyesi olarak girersiniz; yeni işler üstüne eklenir.'),
                     ('Parça parça tahsilat', 'Her tahsilat tarihiyle kaydedilir; kalan borç kendiliğinden düşer.'),
                     ('Dönem kilidi', 'Kapattığınız dönemde tahsilat değiştirilemez; geçmiş kayıtlar korunur.')],
                    ek=liste('Bilmeniz gerekenler', [
                        'Veresiye iş ve hizmet kayıtlarında tutulur; barkodlu hızlı satış ekranında veresiye seçeneği yoktur.',
                        'Müşteriye borç hatırlatması için SMS ya da WhatsApp sağlayıcınızın bağlı olması gerekir.'])),
        sss=[('Veresiye defteri programı olarak kullanılır mı?', 'Evet, iş ve hizmet kayıtlarında. İşi kapatırken veresiye ya da kısmi seçersiniz; müşterinin borcu, tahsilatları ve kalan bakiyesi ekstresiyle görünür. Barkodlu hızlı satış ekranında veresiye seçeneği yoktur.'),
             ('Defterimdeki eski borçları aktarabilir miyim?', 'Evet. Her müşteri için açılış (devir) bakiyesi ve tarihini girersiniz; ekstre bu bakiyeden başlar.'),
             ('Müşteriye borç ekstresi verebilir miyim?', 'Evet. Ekstreyi tarih aralığıyla CSV olarak indirip müşterinize gönderebilirsiniz.')]),
    # ---------------------------------------------------------------- web sitesi
    'web-sitesi.html': dict(
        title='Web Sitesi Kurma: Hazır Temayla İnternet Sitesi Kurmak | OnlineKaydet',
        desc='Web sitesi kurma: sektörünüze hazır temayı seçin, yazı ve resimleri panelden değiştirin, alan adınızı bağlayın; barındırma ve SSL dahil, kod gerekmez. İlk 6 ay ücretsiz.',
        h1='Web sitesi kurma: hazır temayla kendiniz düzenleyin',
        govde=bolum('İnternet sitesi kurmak için ne gerekir?',
                    'Bir işletme sitesi için üç şey gerekir: alan adı (firmaniz.com), sitenin yayında durduğu sunucu ve sayfaların kendisi. Panelde sunucu, SSL ve sayfalar hazırdır; '
                    'siz alan adını alan adı firmasından alıp DNS kayıtlarını girersiniz. Maliyeti merak ediyorsanız <a href="/web-sitesi-fiyatlari.html">web sitesi fiyatları</a> sayfasına bakın.',
                    [('Alan adı', 'Alan adı firmasından yıllık ücretle alınır; panele en fazla 5 alan adı bağlanır.'),
                     ('Barındırma ve SSL', 'Sunucu ve SSL sertifikası pakete dahildir; ayrıca hosting almanız gerekmez.'),
                     ('Hazır sayfalar', 'Hizmetler, hakkımızda, SSS ve iletişim bölümleri temayla gelir.'),
                     ('Google için ayarlar', 'Her sayfanın başlık ve açıklaması düzenlenir; site haritası kendiliğinden oluşur.')],
                    linkler=[('Web sitesi fiyatları', 'web-sitesi-fiyatlari.html'), ('Ücretsiz web sitesi', 'ucretsiz-web-sitesi.html'),
                             ('Alan adı bağlama rehberi', 'bilgi-alan-adi.html')]),
        sss=[('Web sitesi kurmak ne kadar sürer?', 'Tema seçip yazıları girdiğinizde site aynı gün yayına hazırdır. Alan adının yönlenmesi DNS değişikliğine göre birkaç saat sürebilir.'),
             ('Web sitesi yaptırmak mı, kendim kurmak mı?', 'Özel tasarım ya da yazılım gerekiyorsa bir ajans veya serbest çalışan gerekir. Hizmetlerinizi anlatan, form ve randevu alan bir işletme sitesi için hazır tema çoğu zaman yeterlidir; değişiklikleri kimseye bağlı kalmadan yaparsınız.'),
             ('Ayrıca hosting almam gerekir mi?', 'Hayır. Barındırma ve SSL pakete dahildir; yalnız alan adınızın yıllık ücretini alan adı firmasına ödersiniz.')]),
    # ---------------------------------------------------------------- ücretsiz sayfalar
    'ucretsiz-muhasebe-programi.html': dict(
        sitemap=True, title=None, desc=None, h1=None,
        govde=bolum('6 ay sonra ne kadar ödersiniz?',
                    'Muhasebe ve kasa ekranları Profesyonel paketten itibaren vardır: 1.990 ₺/ay, yıllık 23.880 ₺, KDV dahil. Online tahsilat bağlantısı ve e-arşiv entegratör bağlantısı Kurumsal’dadır. '
                    'Ücretsiz dönem bitmeden size hatırlatırız; paket seçmezseniz verileriniz silinmez, yalnız yeni işlem girilmez.',
                    ek=liste('Ücretsiz muhasebe programı seçerken sorulacaklar', [
                        'Ücretsiz sürümde kullanıcı, fatura ya da kayıt sayısı sınırı var mı?',
                        'Verilerimi Excel ya da CSV olarak dışarı alabiliyor muyum?',
                        'Mali müşavirim kayıtları görebiliyor mu, nasıl?',
                        'e-Fatura ve e-arşiv ayrıca ücretli mi?',
                        'Ücretsiz dönem bitince verilerime ne oluyor?'])),
        sss=[('6 ay sonra muhasebe programının ücreti ne kadar?', 'Muhasebe ve kasa Profesyonel paketten itibaren vardır: 1.990 ₺/ay, yıllık 23.880 ₺, KDV dahil. Sonraki 6 ay bugünkü fiyatla devam eder.'),
             ('Verilerimi dışarı alabilir miyim?', 'Evet. Kasa hareketleri, cari ekstre ve raporlar Excel ya da CSV olarak indirilir; mali müşavirinize de dosya verebilirsiniz.')]),
    'ucretsiz-web-sitesi.html': dict(
        sitemap=True, title=None, desc=None, h1=None,
        govde=bolum('Ücretsiz web sitesini ilk gün yayına almak',
                    'Ücretsiz dönemin ilk günü siteyi yayına almak için yeterlidir. Aşağıdaki adımları sırayla yapın; takıldığınız yerde kurulumda yardımcı oluyoruz.',
                    ek='<ol class="oz-a">%s</ol>' % ''.join('<li><b>%s</b>%s</li>' % (E(a), E(b)) for a, b in [
                        ('Alan adını alın', 'Firmanızın adına uygun bir alan adını alan adı firmasından alın; ücreti o firmaya ödenir.'),
                        ('Temayı seçin', 'Sektörünüze hazır temayı seçin; hizmetler ve iletişim bölümleri hazır gelir.'),
                        ('Yazı ve fotoğrafı değiştirin', 'Hizmetlerinizi, çalışma saatlerinizi ve kendi fotoğraflarınızı girin.'),
                        ('Alan adını bağlayın', 'Panelin verdiği DNS kayıtlarını alan adı firmasının ekranına girin; SSL kendiliğinden kurulur.'),
                        ('Formu deneyin', 'Siteden kendinize bir talep gönderin ve panele düştüğünü görün.')])
                    + '<p style="margin-top:18px">6 ay sonra web sitesi Tam Paket’le devam eder: 3.490 ₺/ay, yıllık 41.880 ₺, KDV dahil. Kalemlerin ayrıntısı <a href="/web-sitesi-fiyatlari.html">web sitesi fiyatları</a> sayfasında.</p>'),
        sss=[('Ücretsiz dönemde sitem Google’da görünür mü?', 'Evet. Site kendi alan adınızla yayında olduğu için Google tarafından taranabilir; site haritası kendiliğinden oluşur. Sıralama ise içeriğinize ve rekabete bağlıdır, garanti edilemez.'),
             ('6 ay sonra web sitesinin ücreti ne kadar?', 'Web sitesi Tam Paket ve Kurumsal’dadır. Tam Paket 3.490 ₺/ay, yıllık 41.880 ₺, KDV dahil; alan adı ücreti ayrıca alan adı firmasına ödenir.')]),
    'ucretsiz-randevu-programi.html': dict(
        sitemap=True, title=None, desc=None, h1=None,
        govde=bolum('Ücretsiz randevu uygulaması mı, randevu sistemi mi?',
                    'Telefona kurulan ücretsiz randevu uygulamaları çoğu zaman yalnız sizin takviminizi tutar. Randevu sistemi ise müşterinin sitenizden kendisinin randevu almasını, '
                    'ekibin takvimini ve ödemeyi birlikte tutar. Hangisine ihtiyacınız olduğunu şu sorularla ayırabilirsiniz.',
                    ek=liste('Kendinize sorun', [
                        'Birden fazla çalışan ya da oda için ayrı takvim gerekiyor mu?',
                        'Müşteri gece de randevu alabilsin mi?',
                        'Gelmeyen randevuları azaltmak için hatırlatma mesajı gerekiyor mu?',
                        'Randevu ödemesi ve çalışan primi aynı yerde mi tutulmalı?'])
                    + '<p style="margin-top:18px">Panel içindeki randevu takvimi tüm paketlerde vardır; Başlangıç paketi 990 ₺/ay. Müşterinin sitenizden kendisinin randevu aldığı online randevu Tam Paket’tedir: 3.490 ₺/ay. Tutarlar yıllık ödenir ve KDV dahildir.</p>'),
        sss=[('6 ay sonra randevu programının ücreti ne kadar?', 'Panel içi randevu takvimi Başlangıç paketinde 990 ₺/ay, sitenizden online randevu Tam Paket’te 3.490 ₺/ay; tutarlar yıllık ödenir ve KDV dahildir.'),
             ('Tek kişilik işletme için de uygun mu?', 'Evet. Tek takvimle başlarsınız; çalışan eklediğinizde her kişinin günü ayrı sütunda görünür.')]),
    'ucretsiz-stok-takip-programi.html': dict(
        title=None, desc=None, h1='Ücretsiz stok takip programı: ilk 6 ay bizden', govde='', sss=[]),
    # ---------------------------------------------------------------- sipariş
    'siparis-yonetimi.html': dict(
        title='Sipariş Takip Programı: Sipariş, Kargo ve Fatura Tek Listede | OnlineKaydet',
        desc=None, h1='Sipariş takip programı: bütün siparişler tek listede',
        govde='',
        sss=[('Sipariş takip programı hangi kanalları toplar?', 'Sitenizden, bağlı pazaryerlerinden, telefondan ve tezgâhtan gelen siparişler aynı listede görünür; her siparişin durumu ve kargosu takip edilir.'),
             ('Sipariş gelince stok düşer mi?', 'Evet. Sipariş stoktan düşer, iade olunca stoğa geri döner; pazaryeri stokları da güncellenir.')]),
    # ---------------------------------------------------------------- sektör sayfaları
    'sektor-diyetisyen.html': dict(
        title='Diyetisyen Programı: Danışan Takibi, Randevu ve Web Sitesi | OnlineKaydet',
        desc='Diyetisyen programı: danışan kartı ve notlar, kontrol randevusu hatırlatma, online randevu, paket seans takibi, kasa ve hazır web sitesi tek panelde. İlk 6 ay ücretsiz.',
        h1='Diyetisyen programı: danışan, randevu ve web sitesi', govde='',
        sss=[('Diyetisyen programında danışan ölçüleri tutulur mu?', 'Danışanın ölçülerini ve planını kartındaki notlara yazarsınız; geçmiş randevularla birlikte görünür. Ayrı bir kilo grafiği ya da diyet listesi hazırlama ekranı yoktur.'),
             ('Kontrol randevusu danışana hatırlatılır mı?', 'Evet. SMS ya da WhatsApp sağlayıcınız bağlıysa randevudan önce danışana hatırlatma mesajı gider.')]),
    'sektor-market.html': dict(
        title='Market Programı: Online Sipariş, Barkodlu Satış ve Stok | OnlineKaydet',
        desc='Market programı: siteden ve telefondan gelen sipariş, barkodlu hızlı satış, stok, kasa ve hazır web sitesi tek panelde. Bakkal ve market için. İlk 6 ay ücretsiz.',
        h1='Market programı: online sipariş, barkodlu satış ve stok', govde='',
        sss=[('Market programında barkodlu satış var mı?', 'Evet. Hızlı satış ekranında barkodu okutup nakit, kart ya da havaleyle satışı kapatırsınız; stok düşer, tutar kasaya yazılır.'),
             ('Yazarkasaya bağlanır mı?', 'Hayır. Yazarkasa (ÖKC) bağlantısı yoktur; yasal fişi mevcut yazarkasanızdan kesmeye devam edersiniz.')]),
    'sektor-hali-yikama.html': dict(
        title='Halı Yıkama Programı: Teslim Alma, Yıkama Takibi ve Kasa | OnlineKaydet',
        desc='Halı yıkama programı: teslim alınan halının kaydı, yıkamada, kurutma ve hazır adımları, teslim günü, müşteriye mesaj, kasa ve hazır web sitesi. İlk 6 ay ücretsiz.',
        h1='Halı yıkama programı: teslim almadan teslim etmeye', govde='',
        sss=[('Halı yıkama programında hangi halının nerede olduğu görünür mü?', 'Evet. Her kayıt teslim alındı, yıkamada, kurutma, hazır ve teslim edildi adımlarıyla ilerler; listede hangi adımda olduğu görünür.'),
             ('Halı hazır olunca müşteriye haber verilir mi?', 'Evet. SMS ya da WhatsApp sağlayıcınız bağlıysa panelden hazır metinle mesaj gönderirsiniz.')]),
    'sektor-emlakci.html': dict(
        title='Emlak Programı ve Emlak Sitesi: İlan, Müşteri ve Portföy Takibi | OnlineKaydet',
        desc='Emlak programı ve emlak sitesi: ilanlarınız sitenizde, müşteri talebi ve portföy kayıtları, yer gösterme takvimi, sözleşme adımları ve kasa tek panelde. İlk 6 ay ücretsiz.',
        h1='Emlak programı ve emlak sitesi', govde='',
        sss=[('Emlak sitesinde ilanlarımı kendim ekleyebilir miyim?', 'Evet. İlanları panelden fotoğraf ve bilgileriyle eklersiniz; sitenizde yayınlanır.'),
             ('Müşteri talebini portföyle eşleştirebilir miyim?', 'Müşterinin bütçe ve isteği dosyasında, portföy kayıtları panelde durur; yer gösterme günleri takvime yazılır.')]),
    'sektor-spor-salonu.html': dict(
        title='Spor Salonu Programı: Üye, Ders ve Randevu Takibi | OnlineKaydet',
        desc='Spor salonu programı: üye kartı, paket ve bitiş tarihi, ders ve randevular, hatırlatma mesajı, kasa ve hazır web sitesi tek panelde. İlk 6 ay ücretsiz.',
        h1='Spor salonu programı: üye, ders ve randevu', govde='',
        sss=[('Üyelik bitiş tarihleri takip edilir mi?', 'Evet. Üye kartında paket ve bitiş tarihi durur; yenileme zamanı gelen üyeyi bulup mesaj gönderebilirsiniz.'),
             ('Turnike ya da kart okuyucu bağlantısı var mı?', 'Hayır, giriş turnikesi ve kart okuyucu bağlantısı yoktur. Üye, ders ve ödeme kayıtları panelde tutulur.')]),
    'sektor-veteriner.html': dict(
        title='Veteriner Programı: Hasta Kartı, Aşı ve Randevu Takibi | OnlineKaydet',
        desc='Veteriner programı: hayvan bazında hasta kartı, aşı ve muayene geçmişi, randevu hatırlatma, kasa ve hazır web sitesi tek panelde. İlk 6 ay ücretsiz.',
        h1='Veteriner programı: hasta kartı, aşı ve randevu', govde='',
        sss=[('Aşı zamanı gelen hayvanın sahibine hatırlatma gider mi?', 'Aşı ve muayeneler hasta kartında durur. Sonraki aşı için randevu açtığınızda, SMS ya da WhatsApp sağlayıcınız bağlıysa randevudan önce hatırlatma gider.')]),
    'sektor-surucu-kursu.html': dict(
        title='Sürücü Kursu Programı: Kursiyer, Ders, Sınav ve Taksit Takibi | OnlineKaydet',
        desc='Sürücü kursu programı: kursiyer kaydı ve evrak listesi, teori ve direksiyon dersleri, sınav adımı, taksit takibi, kasa ve hazır web sitesi. İlk 6 ay ücretsiz.',
        h1='Sürücü kursu programı: kursiyer, ders ve sınav', govde='',
        sss=[('Kursiyerin eksik evrakı görünür mü?', 'Evet. Her kursiyerin evrak listesi işaretli tutulur; eksik olan madde kayıtta görünür.')]),
}


def temizle2(t):
    t = re.sub(r'<!--gk2-->.*?<!--/gk2-->', '', t, flags=re.S)
    t = re.sub(r'<!--gks2-->.*?<!--/gks2-->', '', t, flags=re.S)
    return t.replace(CSS, '')


def sss_yeri(t):
    """Görünür SSS başlığının (h2) yeri; büyük/küçük harf duyarsız, gk2 bloğunun içi sayılmaz."""
    d = re.sub(r'<!--gk2-->.*?<!--/gk2-->', lambda m: ' ' * len(m.group(0)), t, flags=re.S).lower()
    m = re.search(r'<h2[^>]*>[^<]*sık sorulan sorular[^<]*</h2>', d)
    return m.start() if m else -1


LD = re.compile(r'<script type="application/ld\+json"[^>]*>(\{[^<]*"FAQPage"[^<]*\})</script>')


def faq_birlestir(t):
    """Aynı sayfada birden fazla FAQPage varsa soruları ilkinde toplar, diğerlerini siler."""
    ms = list(LD.finditer(t))
    if len(ms) < 2:
        return t
    ilk = json.loads(ms[0].group(1))
    ad = {q['name'] for q in ilk['mainEntity']}
    for m in ms[1:]:
        for q in json.loads(m.group(1))['mainEntity']:
            if q['name'] not in ad:
                ilk['mainEntity'].append(q)
                ad.add(q['name'])
    for m in reversed(ms[1:]):
        t = t[:m.start()] + t[m.end():]
    return t[:ms[0].start(1)] + json.dumps(ilk, ensure_ascii=False) + t[ms[0].end(1):]


def faq_ekle2(t, sss):
    if not sss:
        return t
    i = sss_yeri(t)
    blok = None
    if i > 0:
        son = t.find('</section>', i)
        j = t.rfind('</details>', i, son)
        if j > 0:
            j += len('</details>')
            m = re.search(r'<details( class="[^"]*")?', t[i:])
            cls = (m.group(1) or '') if m else ''
            blok = '<!--gks2-->' + ''.join('<details%s><summary>%s</summary><p>%s</p></details>' % (cls, E(s), E(c)) for s, c in sss) + '<!--/gks2-->'
            t = t[:j] + blok + t[j:]
    if blok is None:
        k = t.find('<!--/gk2-->')
        sec = '<section class="oz"><div class="w"><div class="yz"><h2 style="margin-top:0">Sık sorulan sorular</h2>%s</div></div></section>' % ''.join(
            '<details class="sssd"><summary>%s</summary><p>%s</p></details>' % (E(s), E(c)) for s, c in sss)
        if k > 0:
            t = t[:k] + sec + t[k:]
        else:
            k = t.find('</main>')
            t = t[:k] + '<!--gk2-->' + sec + '<!--/gk2-->' + t[k:]
    yeni = [{"@type": "Question", "name": s, "acceptedAnswer": {"@type": "Answer", "text": c}} for s, c in sss]
    m = re.search(r'<script type="application/ld\+json"[^>]*>(\{[^<]*"FAQPage"[^<]*\})</script>', t)
    if m:
        d = json.loads(m.group(1))
        ad = {q['name'] for q in d['mainEntity']}
        d['mainEntity'] += [q for q in yeni if q['name'] not in ad]
        t = t[:m.start(1)] + json.dumps(d, ensure_ascii=False) + t[m.end(1):]
    else:
        t = t.replace('</head>', '<script type="application/ld+json">%s</script></head>' % json.dumps(
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": yeni}, ensure_ascii=False), 1)
    return t


def uygula(slug, s, ozgun_faq):
    p = os.path.join(SITE, slug)
    t = faq_birlestir(temizle2(open(p, encoding='utf-8').read()))
    m = re.search(r'<script type="application/ld\+json"[^>]*>(\{[^<]*"FAQPage"[^<]*\})</script>', t)
    if m:
        d = json.loads(m.group(1))
        d['mainEntity'] = [q for q in d['mainEntity'] if q['name'] not in ozgun_faq]
        t = t[:m.start(1)] + json.dumps(d, ensure_ascii=False) + t[m.end(1):]
    if s.get('title'):
        t = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(s['title'], False), t, count=1, flags=re.S)
        t = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % E(s['title']), t, count=1)
    if s.get('desc'):
        for k in ('name="description"', 'property="og:description"'):
            t = re.sub(r'<meta %s content="[^"]*">' % re.escape(k), '<meta %s content="%s">' % (k, E(s['desc'])), t, count=1)
    if s.get('h1'):
        t = re.sub(r'(<h1[^>]*>).*?(</h1>)', lambda m: m.group(1) + E(s['h1']) + m.group(2), t, count=1, flags=re.S)
    if s.get('govde'):
        if 'ozellik.css' not in t:
            t = t.replace('</head>', CSS + '</head>', 1)
        blok = '<!--gk2-->' + s['govde'] + '<!--/gk2-->'
        i = sss_yeri(t)
        if i > 0:
            k = t.rfind('<section', 0, i)
            t = t[:k] + blok + t[k:]
        else:
            k = t.find('</main>')
            t = t[:k] + blok + t[k:]
    t = faq_ekle2(t, s.get('sss'))
    if s.get('sitemap') and DAHIL not in t:
        t = t.replace('<main>', '<main>' + DAHIL, 1)
    open(p, 'w', encoding='utf-8').write(t)
    return slug


def calistir():
    tum = {q for s in SAYFA.values() for q, _ in s.get('sss') or []}
    out = [uygula(k, v, tum) for k, v in SAYFA.items()]
    # yinelenen FAQPage verisi olan diğer sayfaları da düzelt
    for ad in sorted(os.listdir(SITE)):
        if ad.endswith('.html') and ad not in SAYFA:
            p = os.path.join(SITE, ad)
            t = open(p, encoding='utf-8').read()
            y = faq_birlestir(t)
            if y != t:
                open(p, 'w', encoding='utf-8').write(y)
                out.append(ad)
    return out


if __name__ == '__main__':
    print(calistir())
