# -*- coding: utf-8 -*-
"""Özel projeler ve otomasyonlar: sayfa + ana sayfa bölümü. Çalıştırma: python3 gen_ozel_proje.py (tekrar çalıştırılabilir).
Menü ve alt bilgi bağlantıları v9/ust_w.py ve v9/footer_kol.py'de; site haritası tools/sitemap_uret.py ile üretilir."""
import html, pathlib, re
import gen_eticaret_ozellik as G

E = html.escape
KOK = pathlib.Path(__file__).parent
IM = "/v9/img/nx/"
VD = "/v9/img/vid/"

SEKTOR = [
 ("E-ticaret ve pazaryeri", "cart", [
   "Trendyol, Hepsiburada, n11, Çiçeksepeti, Etsy siparişlerinin tek listede toplanması, stok ve fiyatın bütün kanallara aynı anda gitmesi",
   "Kanal bazında kâr hesabı: komisyon, kargo, iade ve reklam düşüldükten sonra ürün başına gerçek kazanç",
   "Rakip fiyat takibi ve kurallı fiyat güncelleme (en düşük fiyatın altına inme, taban fiyat koruma)",
   "Toplu ürün yükleme: tedarikçi dosyasından kategori, özellik ve görsel eşleyerek pazaryerine ürün açma",
   "Terk edilen sepet, stoğa gelince haber ve iade talebi için otomatik e-posta, SMS ve WhatsApp akışları",
   "Kargo etiketi, takip numarası ve teslim durumunun müşteriye otomatik bildirilmesi"]),
 ("Teknik servis ve bakım", "tool", [
   "Müşteri arayınca cihazın geçmişini, garantisini ve son servis kaydını ekrana getiren kayıt akışı",
   "Usta ve araç için günlük rota, iş sırası ve konum bildirimi; iş bitince müşteriye otomatik anket",
   "Periyodik bakım hatırlatması: yıllık bakım tarihi yaklaşınca müşteriye mesaj ve randevu bağlantısı",
   "Yedek parça stoğu: kullanılan parçanın servis fişinden düşmesi, kritik stokta tedarikçiye sipariş taslağı",
   "Teklif, iş emri ve fatura zinciri: sahada imzalanan formun PDF olarak hemen müşteriye gitmesi",
   "Bayi ve alt servis ağı için iş dağıtım ve komisyon hesaplama paneli"]),
 ("Restoran, kafe, pastane", "cup", [
   "Yemeksepeti, Trendyol Yemek, Getir ve Migros siparişlerinin mutfak ekranına ve kasaya tek akışta düşmesi",
   "Reçete bazlı stok: satılan ürünün hammaddeyi düşmesi, bitmek üzere olan kalem için tedarikçiye uyarı",
   "Masa için QR menü, sipariş ve garson çağırma; ödemenin kasa sistemine yazılması",
   "Şube bazında günlük ciro, fire ve en çok satan ürün raporunun sabah yöneticiye gönderilmesi",
   "Sipariş için ön sipariş ve doğum günü pastası gibi özel talep takibi, kapora bağlantısı",
   "Sadakat kartı ve kampanyanın WhatsApp ile kişiye özel gönderilmesi"]),
 ("Güzellik, kuaför ve spa", "heart", [
   "Online randevu, uzman seçimi ve çakışma önleme; randevudan önce otomatik hatırlatma ve gelmeyen için tekrar teklif",
   "Paket seans takibi: kalan seans, süre bitişi ve yenileme hatırlatması",
   "Uzman prim ve komisyon hesabı; aylık hakediş raporu",
   "Ürün satışı ile kabin stoğunun birlikte takibi",
   "Müşteri geçmişi: kullanılan renk, işlem ve notların uzmanın ekranında görünmesi",
   "Doğum günü ve uzun süredir gelmeyen müşteriye kişiye özel mesaj"]),
 ("Klinik, diş, veteriner, laboratuvar", "plus", [
   "Randevu, hasta kaydı ve hatırlatma; mesajda yalnızca gereken bilginin gitmesi (KVKK uyumlu tasarım)",
   "Muayene sonrası tedavi planı ve ödeme planının hastaya belgeli gönderilmesi",
   "Aşı ve kontrol takvimi: veteriner ve çocuk takibinde tarih gelince otomatik hatırlatma",
   "Laboratuvar sonucunun hazır olduğunda kişiye bağlantıyla bildirilmesi",
   "Sarf malzeme ve ilaç stoğunda son kullanma tarihi uyarısı",
   "Sigorta ve kurum faturalama için dosya hazırlama ve kontrol listesi"]),
 ("Emlak ve gayrimenkul", "home", [
   "İlanların tek yerden girilip sahibinden, hepsiemlak ve kendi sitenize aktarılması için hazırlanan veri akışı",
   "Gelen talebin portföyle eşleşmesi: uygun ilan çıkınca müşteriye otomatik bildirim",
   "Kira takibi: vade günü hatırlatma, gecikme bildirimi ve tahsilat raporu",
   "Randevu ve gösterim planı; ziyaret sonrası geri bildirim toplama",
   "Sözleşme ve evrak şablonlarının bilgiyle otomatik doldurulup PDF üretilmesi",
   "Danışman performans ve komisyon paneli"]),
 ("Eğitim, kurs ve dershane", "book", [
   "Öğrenci kaydı, grup ve ders programı; devamsızlıkta veliye otomatik mesaj",
   "Taksit ve ödeme takvimi; vade yaklaşınca hatırlatma, ödeme gelince makbuz",
   "Ödev, sınav sonucu ve duyurunun öğrenci ve veliye ayrı ayrı iletilmesi",
   "Eğitmen ders ve ücret çizelgesi; ay sonu hakediş hesabı",
   "Deneme dersi talebinin takibi ve kayda dönüşüm raporu",
   "Sertifikanın kişiye özel PDF olarak üretilip doğrulama koduyla gönderilmesi"]),
 ("Oto servis, galeri ve kiralama", "car", [
   "Araç kabul formu, fotoğraf ve hasar notu; müşteriye işlem onayı için bağlantı gönderme",
   "Muayene, sigorta ve bakım tarihlerinin müşteriye otomatik hatırlatılması",
   "Parça siparişi: tedarikçiye otomatik talep, gelince servise bildirim",
   "Galeri için ilanların birden fazla siteye tek giriş, stok ve fiyat takibi",
   "Araç kiralamada rezervasyon takvimi, teslim ve iade formu, hasar karşılaştırma",
   "Usta ve tezgâh doluluk raporu"]),
 ("İnşaat, taahhüt ve tadilat", "build", [
   "Şantiye günlük raporu: telefondan fotoğraf, ilerleme ve malzeme kullanımının merkeze düşmesi",
   "Metraj ve keşiften otomatik teklif; revizyonların sürüm olarak saklanması",
   "Taşeron hakediş, avans ve kesinti hesabı; ay sonu ödeme listesi",
   "Malzeme talebi, onay ve sipariş akışı; stok ve şantiye bazlı maliyet raporu",
   "İş programı ve gecikme uyarısı; müşteriye haftalık ilerleme özeti",
   "Garanti ve tadilat sonrası takip hatırlatmaları"]),
 ("Toptan, üretim ve imalat", "factory", [
   "Bayi portalı: kendi fiyat listesi, cari bakiye, sipariş ve sevk durumu",
   "Siparişten üretim emrine, stoktan hammadde ihtiyacına dönüşen akış",
   "Üretim hattında barkod ya da QR ile aşama takibi ve fire raporu",
   "Tedarikçi fiyat listelerinin dosyadan okunup ürün kartlarına işlenmesi",
   "Sevkiyat ve irsaliyenin otomatik hazırlanması, e-irsaliye bağlantısı",
   "Minimum stok altına inen kalem için otomatik satın alma talebi"]),
 ("Lojistik, kargo ve kurye", "truck", [
   "Kurye için günlük teslimat listesi, rota sırası ve teslim fotoğrafı",
   "Birden fazla kargo firmasından fiyat karşılaştırıp en uygununu seçen gönderi oluşturma",
   "Teslim edilemeyen gönderi için müşteriye otomatik mesaj ve yeniden planlama",
   "Araç ve sürücü takibi, yakıt ve bakım hatırlatması",
   "Müşteri için marka adresinde takip sayfası",
   "Hasar ve iade süreci kayıt akışı"]),
 ("Otel, pansiyon ve turizm", "bed", [
   "Rezervasyon, oda doluluk takvimi ve kanal çakışmasını önleyen senkron",
   "Giriş öncesi misafire otomatik bilgi, kimlik formu ve varış saati sorusu",
   "Temizlik ve bakım görev listesi; oda hazır olunca resepsiyona bildirim",
   "Tur ve transfer rezervasyonu, kapora ve kalan ödeme hatırlatması",
   "Konaklama sonrası yorum isteği ve tekrar gelene özel teklif",
   "Sezonluk doluluk ve gelir raporu"]),
 ("Tarım, gıda ve üretici", "leaf", [
   "Üreticiden doğrudan satış için sipariş, hasat ve sevkiyat takvimi",
   "Parti ve lot izleme: son kullanma, soğuk zincir kaydı ve geri çağırma listesi",
   "Hal fiyatı ve piyasa takibine göre satış fiyatı önerisi",
   "Kooperatif için üye, ürün teslim ve ödeme takibi",
   "Abonelik kutusu: haftalık sepet, teslimat günü ve ödeme tahsilatı",
   "Sera ve depo sensör verisinin panelde izlenmesi, eşik aşılınca uyarı"]),
 ("Muhasebe, hukuk ve danışmanlık", "scale", [
   "Müşteriden evrak toplama: eksik belge için otomatik hatırlatma ve klasörleme",
   "Fatura ve makbuz fotoğrafından veri okuma, muhasebe programına aktarma",
   "Dosya ve dava takibi: duruşma, süre ve ödeme tarihleri için hatırlatma",
   "Saat bazlı çalışmada zaman kaydı ve müşteriye otomatik fatura taslağı",
   "Vergi ve beyanname takvimi, müşteriye kişiye özel hatırlatma",
   "Sözleşme şablonlarının bilgiyle doldurulup e-imzaya gönderilmesi"]),
 ("Spor salonu, stüdyo ve kulüp", "bolt", [
   "Üyelik, paket ve giriş kontrolü (QR ya da kart); süresi biten üyeye yenileme teklifi",
   "Ders programı, kontenjan ve bekleme listesi; yer açılınca otomatik haber",
   "Eğitmen ders sayısı ve prim hesabı",
   "Aidat tahsilatı ve borç hatırlatması",
   "Gelmeyen üyeyi geri kazanma mesajı",
   "Ürün satışı ve dolap yönetimi"]),
 ("Etkinlik, organizasyon ve dernek", "star", [
   "Kayıt, bilet ve QR giriş; katılımcıya otomatik bilgi ve hatırlatma",
   "Tedarikçi, sahne ve bütçe takibi tek panelde",
   "Dernek ve site yönetiminde aidat, borç ve duyuru takibi",
   "Gönüllü ve görev dağıtımı",
   "Etkinlik sonrası anket ve rapor",
   "Sponsor ve bağış takibi"]),
 ("Perakende ve çok şubeli mağaza", "store", [
   "Şube stoklarının tek havuzda görünmesi; bir şubede biten ürünün diğerinden talep edilmesi",
   "Kasa, e-ticaret ve pazaryeri satışının aynı stoktan düşmesi",
   "Etiket, barkod ve fiyat değişikliğinin tüm şubelere aynı anda yansıması",
   "Günlük kasa kapanışı, fark ve fire raporu",
   "Sadakat puanı ve kampanyanın şubeler arası ortak çalışması",
   "Personel vardiya ve prim hesabı"]),
]

ORTAK = [
 ("Satış ve müşteri ilişkisi", [
   "Form, WhatsApp, telefon ve e-postadan gelen talebin tek listede toplanması ve kişiye atanması",
   "Teklif hazırlama, onay ve sürümleme; teklif açılınca satışçıya bildirim",
   "Satış hunisi, kayıp nedeni ve dönüşüm raporu",
   "Müşteriye zamanında takip mesajı: ilk görüşme, teklif sonrası, sözleşme öncesi",
   "Yinelenen müşteri kayıtlarının temizlenmesi ve birleştirilmesi"]),
 ("Finans, fatura ve muhasebe", [
   "e-Fatura, e-Arşiv ve e-İrsaliyenin siparişle otomatik kesilmesi",
   "Muhasebe programına (Paraşüt, Logo, Mikro, Netsis ve benzerleri) kayıt aktarımı; her biri için erişim yöntemi kapsam aşamasında doğrulanır",
   "Tahsilat takibi: vade yaklaşınca ve geçince kademeli hatırlatma",
   "Banka hareketlerinin faturayla eşleştirilmesi",
   "Gider fişi ve fatura fotoğrafından veri okuma",
   "Aylık finans özetinin yöneticiye otomatik gönderilmesi"]),
 ("Müşteri iletişimi", [
   "WhatsApp Business ile sipariş, randevu ve sık soruların kendi bilgi tabanınızdan yanıtlanması",
   "SMS, e-posta ve WhatsApp'ın tek şablon sisteminden, kişiye özel alanlarla gönderilmesi",
   "Çağrı merkezi ve telefon kaydıyla müşteri kartının eşleşmesi",
   "Memnuniyet anketi ve olumsuz yanıtta yöneticiye anında uyarı",
   "Yorum toplama ve yayın akışı"]),
 ("Belge, form ve e-imza", [
   "Bilgiyle otomatik dolan sözleşme, teklif ve form şablonları",
   "PDF ve fotoğraftan veri çıkarma (fatura, kimlik dışı evrak, irsaliye, form)",
   "Dosyaların kurala göre adlandırılıp klasörlenmesi, eksik belge kontrolü",
   "Online onay ve e-imza akışlarına bağlantı",
   "Arşiv ve belge saklama süresi takibi"]),
 ("Veri, rapor ve paneller", [
   "Birden fazla kaynaktan veri toplayıp tek ekranda gösteren yönetim paneli",
   "Kendi ölçütlerinizle günlük, haftalık, aylık raporun e-posta ya da WhatsApp ile gelmesi",
   "Excel ve Google E-Tablolar ile iki yönlü senkron",
   "Anormal durumda uyarı: ani düşüş, stok bitimi, çift kayıt",
   "Eski programdan veri taşıma ve temizleme"]),
 ("Entegrasyon ve API", [
   "Bağlantısı olmayan programlar arasında köprü: dosya, veritabanı ya da API üzerinden",
   "Webhook ile olay anında tetiklenen akışlar",
   "Kendi sisteminiz için herkese açık veya özel API yazılması",
   "Ödeme (iyzico, PayTR ve benzerleri), kargo ve SMS sağlayıcılarıyla bağlantı",
   "Hata olursa yeniden deneyen ve kayıt tutan sağlam akışlar"]),
 ("İnsan kaynakları ve ofis", [
   "Personel izin, mesai ve vardiya takibi; onay akışı",
   "İşe alım formu, aday takibi ve görüşme planı",
   "Zimmet, araç ve ekipman takibi",
   "Masraf formu ve onay; ay sonu ödeme listesi",
   "Yeni personel için görev listesi ve hesap açma adımları"]),
 ("Yapay zekâ destekli işler", [
   "Ürün açıklaması, kategori ve etiket önerisi; her çıktı yayından önce onayınızdan geçer",
   "Gelen mesaj ve e-postaların konusuna göre ayrılması ve ilgili kişiye yönlendirilmesi",
   "Uzun belge ve sözleşmelerin özetlenmesi, kritik madde kontrolü",
   "Kendi bilgi tabanınızdan yanıt veren müşteri destek asistanı; emin olmadığında insana devreder",
   "Görsel ve fotoğraflardan ürün bilgisi çıkarma"]),
 ("Web, mobil ve portal", [
   "Müşteri, bayi ya da çalışan için giriş yapılan özel portal",
   "Saha ekibi için çevrimdışı çalışabilen mobil uygulama",
   "Panelinize eklenecek özel sayfa, form ve ekran",
   "Mevcut siteye özel hesaplayıcı, teklif formu ve randevu modülü",
   "Çok dilli ve çok para birimli sayfa yapıları"]),
 ("Pazarlama ve SEO otomasyonu", [
   "Ürün ve sayfa verisinden Google Merchant ve Meta katalog akışı",
   "Search Console verisinden haftalık SEO raporu ve düşen sayfa uyarısı",
   "Kampanya için hedef listeyi kuralla ayırma ve gönderim zamanlama",
   "Sosyal medya içeriğinin takvimle hazırlanıp onaya sunulması",
   "Reklam harcaması ve satışın tek raporda birleşmesi"]),
 ("Altyapı, güvenlik ve yedek", [
   "Düzenli yedekleme ve geri yükleme denemesi",
   "Yetki ve rol yapısı: kim neyi görür ve değiştirir, kayıt altında",
   "İşlerin çalışıp çalışmadığını izleyen ve hata olunca haber veren kontrol",
   "KVKK'ya uygun saklama, silme ve erişim kayıtları",
   "Sunucu, alan adı ve sertifika bakımı"]),
]

SENARYO = [
 ("Pazaryerinde satan mağaza", "Her sabah üç pazaryerinden sipariş dosyası indirilip elle birleştiriliyor, stok Excel'de tutuluyor, fatura tek tek kesiliyor.",
  "Siparişler 5 dakikada bir tek listeye düşer, stok bütün kanallara yansır, fatura sipariş anında hazırlanır. Sabah yalnız istisnalara bakılır."),
 ("Servis firması", "Müşteri arayınca cihaz bilgisi defterden aranıyor, bakım tarihleri akılda tutuluyor, ustaya iş WhatsApp'tan yazılıyor.",
  "Cihaz geçmişi arama anında açılır, bakım tarihi gelen müşteriye mesaj gider, usta işi telefonundaki listeden görür ve kapatır."),
 ("Toptancı", "Bayiler fiyat listesini telefonla soruyor, sipariş mesajla geliyor, cari durum ay sonunda hesaplanıyor.",
  "Bayi kendi portalında kendi fiyatıyla sipariş verir, bakiyesini görür; sipariş stoğa ve sevk listesine otomatik yazılır."),
 ("Klinik", "Randevu defteri ve telefon trafiği; gelmeyen hasta için boş kalan saatler.",
  "Randevu bir gün önce hatırlatılır, iptalde yer bekleme listesine açılır, tedavi planı hastaya belgeli gider."),
]

TEKNO = ["Trendyol", "Hepsiburada", "n11", "Çiçeksepeti", "Etsy", "Amazon", "Paraşüt", "Logo", "Mikro", "Netsis", "Nebim", "e-Fatura / e-Arşiv", "iyzico", "PayTR", "WhatsApp Business", "Google (Merchant, Search Console, Analytics)", "Meta (Facebook, Instagram)", "Yurtiçi, Aras, MNG, PTT, Sürat, UPS", "Excel ve Google E-Tablolar", "REST API ve webhook"]

SEKTOR_HTML = ''.join(
 '<article class="op-k" id="s%d" data-ara="%s"><h3>%s</h3><ul>%s</ul></article>' % (i, E((ad + " " + " ".join(l)).lower()), E(ad), "".join("<li>%s</li>" % E(x) for x in l))
 for i, (ad, _ic, l) in enumerate(SEKTOR))
ORTAK_HTML = ''.join(
 '<article class="op-k" id="o%d" data-ara="%s"><h3>%s</h3><ul>%s</ul></article>' % (i, E((ad + " " + " ".join(l)).lower()), E(ad), "".join("<li>%s</li>" % E(x) for x in l))
 for i, (ad, l) in enumerate(ORTAK))

SAYIM = sum(len(l) for _a, _i, l in SEKTOR) + sum(len(l) for _a, l in ORTAK)

ARA = ('<div class="op-ara"><label for="op-q">Sektörünüzü ya da işinizi yazın</label><input id="op-q" type="search" placeholder="örn. kargo, fatura, randevu, stok, WhatsApp" autocomplete="off">'
       '<p id="op-n" aria-live="polite"></p></div>')
ARAJS = ('<script>(function(){var q=document.getElementById("op-q");if(!q)return;var n=document.getElementById("op-n");'
 'function f(){var k=[].slice.call(document.querySelectorAll(".op-k")),t=q.value.trim().toLocaleLowerCase("tr"),c=0;k.forEach(function(e){var g=!t||e.getAttribute("data-ara").indexOf(t)>-1;e.hidden=!g;if(g)c++});'
 'n.textContent=t?(c?c+" başlık bulundu.":"Eşleşen başlık yok; işinizi yine de yazın, listede olmayan işleri de yaparız."):""}q.addEventListener("input",f)})();</script>')

NAV = ('<nav class="op-nav" aria-label="Sayfa bölümleri"><a href="#sektorler">Sektöre göre projeler</a><a href="#ortak">Her sektörde ortak işler</a>'
       '<a href="#senaryo">Örnek senaryolar</a><a href="#baglanti">Bağlanabilen sistemler</a><a href="#surec">Nasıl çalışırız</a><a href="#sss">Sık sorulanlar</a></nav>')

B_SEKTOR = ('<h2 id="sektorler">Sektöre göre neler yapabiliriz?</h2><p>%d alanda sık gelen işleri topladık. Sektörünüz listede yoksa sorun değil: işin yapısı genelde ortak parçalardan oluşur, aşağıdaki "her sektörde ortak işler" bölümüne bakın.</p>' % len(SEKTOR) + ARA + '<div class="op-kg">' + SEKTOR_HTML + '</div>')
B_ORTAK = ('<h2 id="ortak">Her sektörde işe yarayan ortak işler</h2><p>Sektör ne olursa olsun tekrar eden ihtiyaçlar vardır: müşteriyi bilgilendirmek, faturayı kesmek, raporu görmek, iki programı konuşturmak.</p><div class="op-kg">' + ORTAK_HTML + '</div>')
B_SENARYO = ('<h2 id="senaryo">Örnek senaryolar</h2><p>Aşağıdakiler gerçek müşteri değil, tipik durumların örnekleridir; sizin işinizde ayrıntılar farklı olacaktır.</p><div class="op-sn">' +
  "".join('<div><h3>%s</h3><p><b>Bugün:</b> %s</p><p><b>Kurulunca:</b> %s</p></div>' % (E(a), E(b), E(c)) for a, b, c in SENARYO) + '</div>')
B_TEKNO = ('<h2 id="baglanti">Bağlantısı kurulabilen sistemler</h2><p>Aşağıdakiler en sık karşılaştığımız sistemlerdir. Her biri için erişim izni ve sağlayıcının sunduğu yöntem gerekir; yapılabilirliği kapsam aşamasında yazılı doğrularız. Listede olmayan sistem için de dosya, veritabanı ya da API yolunu araştırırız.</p>'
  '<ul class="op-t">' + "".join("<li>%s</li>" % E(x) for x in TEKNO) + '</ul>')

VIDEO = ('<h2>Bir akışın nasıl çalıştığını görün</h2><p>Sipariş, stok ve hatırlatma gibi işler elle değil, bir kez kurulan kurala göre çalışır.</p>'
 '<div class="op-v"><div><video muted loop playsinline autoplay preload="metadata" poster="/v9/img/nx/poster-otomasyon.jpg" aria-label="Otomasyon akışı"><source src="/v9/img/vid/nx-otomasyon.mp4" type="video/mp4"></video></div>'
 '<div><video muted loop playsinline autoplay preload="metadata" poster="/v9/img/nx/poster-entegrasyon.jpg" aria-label="Pazaryeri ve ERP bağlantısı"><source src="/v9/img/vid/nx-entegrasyon.mp4" type="video/mp4"></video></div></div>')

def foto(src, alt):
    return '<img src="%s%s" width="1600" height="900" loading="lazy" decoding="async" alt="%s">' % (IM, src, E(alt))

GORSEL = ('<h2>Özel iş, panelinizin yanında çalışır</h2><p>Ayrı bir sistem olarak kalmaz; çıktısı ve hata kaydı OnlineKaydet panelinizde görünür.</p>'
 '<div class="op-g"><figure>%s</figure><figure>%s</figure><figure>%s</figure></div>') % (
 foto("akis-cekirdek.webp", "Veri akışlarının tek çekirdekte birleşmesi"), foto("panel-radar.webp", "Özel rapor ve yönetim paneli"), foto("ofis-gece.webp", "Ekip bir otomasyon raporunu inceliyor"))

SAY = dict(dosya="ozel-projeler-ve-otomasyon.html", kisa="Özel projeler ve otomasyon",
 title="Özel Yazılım ve Otomasyon Projeleri: %d+ İş, %d Sektör | OnlineKaydet" % (SAYIM // 10 * 10, len(SEKTOR)),
 desc="E-ticaret, servis, restoran, klinik, emlak, inşaat, toptan, lojistik ve daha fazlası için entegrasyon, otomasyon, bot, portal ve rapor projeleri. İşinizi yazın, kapsamı birlikte çıkaralım.",
 h1="Özel projeler ve otomasyonlar",
 giris="Hazır panelin karşılamadığı işiniz mi var? %d iş örneği, %d sektör ve her sektörde ortak işler aşağıda. Listede olmayanı da yazın; kapsamı, süreyi ve fiyatı yazılı çıkarıp panelinizin yanında çalışacak şekilde kurarız." % (SAYIM, len(SEKTOR)),
 ust=("Çözümler", "/cozumler.html"), act=("#kayit", "İhtiyacınızı yazın", "#sektorler", "Neler yapabiliriz?"),
 kayit_h="İhtiyacınızı yazın, kapsamı birlikte çıkaralım", kayit_p="Formda işinizi kısaca anlatın. Size dönüp kapsamı, süreyi ve fiyatı yazılı olarak bildirelim.",
 ozet=[("%d iş örneği" % SAYIM, "%d sektör, %d ortak başlık" % (len(SEKTOR), len(ORTAK))), ("Önce kapsam", "Fiyat ve süre, iş yazılı tanımlandıktan sonra"), ("Panelle uyumlu", "Çıktı ve hata kaydı panelinizde"), ("Küçük başlangıç", "Tek bir akışla başlayıp büyütebilirsiniz")],
 bloklar=[dict(html=NAV + '<h2>Nasıl bir iş bu?</h2><p>Bir iş genellikle şu üç şeyden biridir: iki sistemi birbirine bağlamak, tekrar eden elle işi kurala bağlamak ya da dağınık veriyi tek ekranda göstermek. Hangisi olduğunu birlikte netleştirir, en küçük işe yarar sürümle başlarız.</p>'),
  dict(html=B_SEKTOR + ARAJS), dict(html=B_ORTAK), dict(html=VIDEO), dict(html=B_SENARYO),
  dict(html=B_TEKNO), dict(html=GORSEL),
  dict(html='<h2 id="surec">Nasıl çalışırız?</h2><ol class="op-st"><li><b>Dinleriz.</b> Elle yaptığınız işi, kullandığınız programları ve beklediğiniz sonucu yazıya döker, size onaylatırız.</li>'
   '<li><b>Kapsamı yazarız.</b> Ne yapılacak, ne yapılmayacak, hangi erişimler gerekli, ne kadar sürer, ne kadar tutar: yazılı ve onayınızla.</li>'
   '<li><b>Küçük sürümle başlarız.</b> En değerli akışı önce kurar, gerçek verinizle denetir, sonra genişletiriz.</li>'
   '<li><b>Teslim ederiz.</b> Çalışan akışı, belgesini ve kaynak kodu (kapsamdaki özel kısım) teslim eder, nasıl kullanılacağını gösteririz.</li>'
   '<li><b>İzleriz.</b> Akış çalışırken hata ve sonuçlar panelinizde görünür; değişiklik istediğinizde aynı yerden devam ederiz.</li></ol>'),
  dict(html='<h2>Neye söz verir, neye vermeyiz?</h2><div class="op-sv"><div><h3>Söz verdiklerimiz</h3><ul><li>Yapılabilirliği, kapsamı ve fiyatı işe başlamadan yazılı bildirmek</li><li>Verinizi yalnız işin gerektirdiği yerde kullanmak, erişimleri sınırlı tutmak</li><li>Hatayı panelde görünür kılmak, sessizce başarısız olan iş bırakmamak</li><li>Eksik bilgi ya da imkânsız bir bağlantı varsa bunu baştan söylemek</li></ul></div>'
   '<div><h3>Vermediklerimiz</h3><ul><li>Kapsam netleşmeden kesin süre ve fiyat</li><li>Erişim izni vermeyen bir sistemin içine girmek</li><li>Bir pazaryerinin ya da kurumun kurallarını değiştirmek</li><li>Hukuki, mali ya da tıbbi karar yerine geçmek; bu alanlarda çıktı yalnız hazırlık yapar, karar sizdedir</li></ul></div></div>')],
 sss=[("Özel proje ne kadar sürer ve ne kadara mal olur?","İşin kapsamına bağlıdır; bu yüzden önce ihtiyacı yazılı tanımlarız. Tek bir bağlantı ya da rapor gibi küçük işler kısa sürer. Kapsam netleşince süre ve fiyatı yazılı veririz; bu sayfada rakam vermiyoruz."),
      ("Sektörüm listede yok, yine de yapılır mı?","Çoğu iş ortak parçalardan oluşur: bildirim, form, rapor, bağlantı, zamanlanmış iş. Sektörünüzü ve işinizi yazın; benzer bir akıştan yola çıkarak kapsamı çıkarırız."),
      ("Hazır panelle birlikte mi çalışır?","Evet. Özel akış OnlineKaydet panelinizin yanında çalışır; sipariş, stok ve müşteri verisini oradan okur ya da oraya yazar. Sonuçlar ve hatalar panelde görünür."),
      ("Kaynak kod bana mı ait olur?","Teslimde kapsamda yazılan özel kod ve belge size devredilir; devir koşullarını sözleşmede netleştiririz. Kendi panelimizin ve ortak bileşenlerin kodu bu devrin dışındadır."),
      ("Kullandığım programın bağlantısı (API) yoksa ne olur?","Önce yetkili yolları ararız: dosya dışa aktarma, veri tabanı erişimi veya programın kendi bağlantı seçenekleri. Hiçbiri yoksa bunu baştan açıkça söyler, işin yapılabilirliğini kapsam aşamasında yazarız."),
      ("Pazaryeri ve kargo bağlantıları her zaman çalışır mı?","Bu bağlantılar sağlayıcının sunduğu erişime bağlıdır; sağlayıcı kuralı değiştirirse akış güncellenmelidir. Bu yüzden hata izleme kurar, bağlantıyı gerçek hesabınızla denemeden canlıya almayız."),
      ("Yapay zekâ kullanımı zorunlu mu?","Hayır. Çoğu iş kural tabanlıdır. Yapay zekâyı yalnız metin yazımı ve belge okuma gibi gerçekten işe yaradığı yerde öneririz ve çıktıyı yayından önce onayınıza sunarız."),
      ("Verilerim güvende mi, KVKK'ya uyar mı?","Erişimleri işin gerektirdiği kadarıyla sınırlar, yetki ve kayıt tutarız. Kişisel veri içeren işlerde saklama ve silme kurallarını kapsamda yazarız. Hukuki uyum değerlendirmesi için kendi danışmanınıza da danışmanızı öneririz."),
      ("Küçük bir işle başlayıp büyütebilir miyim?","Evet, önerdiğimiz yol da budur. Tek bir akışı kurar, işe yaradığını gördükten sonra yenisini ekleriz."),
      ("Projeden sonra bakım ve destek var mı?","Teslimde bakım ve değişiklik koşulunu da yazılı belirleriz. Panelde çalışan akışlar için hata izleme açık kalır.")],
 ilgili=[("cozumler.html","Tüm çözümler","İşinize göre hazır çözümler"),("pazaryeri-entegrasyonu.html","Pazaryeri entegrasyonu","Siparişler tek panelde"),("altyapi-ve-teknoloji.html","Altyapı ve teknoloji","Sunucu, yedek, güvenlik"),("fiyatlar.html","Paketler ve fiyatlar","İlk 6 ay ücretsiz")])

CSS = """.eo-tek .eo-m{max-width:none}
.op-l{list-style:none;margin:28px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;border-top:1px solid #dfe3ec;border-left:1px solid #dfe3ec}
.op-l li{padding:26px 24px 28px;border-right:1px solid #dfe3ec;border-bottom:1px solid #dfe3ec;background:#fff}
.op-l span{font:600 13px/1 var(--fd,inherit);color:var(--p-7d4a78,#7d4a78)}.op-l h3{margin:14px 0 8px;font-size:19px;line-height:1.25}.op-l p{margin:0;color:#4a5160;font-size:15.5px;line-height:1.55}
.op-v{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:24px}.op-v>div{border:1px solid #dfe3ec;overflow:hidden;background:#101c33}.op-v video{display:block;width:100%;aspect-ratio:736/400;object-fit:cover}
.op-g{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:16px;margin-top:24px}.op-g figure{margin:0;overflow:hidden;background:#101c33}.op-g img{display:block;width:100%;height:100%;object-fit:cover;aspect-ratio:4/3;transition:transform .5s}.op-g figure:hover img{transform:scale(1.03)}
.op-sec{background:#f6f7fb}.op-top{display:grid;grid-template-columns:1.15fr 1fr;gap:40px;align-items:center}.op-top video{display:block;width:100%;aspect-ratio:736/400;object-fit:cover;background:#101c33}
.op-top ul{list-style:none;margin:18px 0 22px;padding:0}.op-top li{padding:12px 0;border-top:1px solid #dfe3ec;font-size:16px}.op-top li b{display:block}.op-top li span{color:#4a5160;font-size:14.5px}
.op-bt{display:inline-block;padding:13px 22px;background:var(--p-7d4a78,#7d4a78);color:#fff;font-weight:600;text-decoration:none;border-radius:6px}.op-bt:hover{filter:brightness(1.08)}
.op-3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:34px}.op-3 a{display:block;background:#fff;border:1px solid #dfe3ec;color:inherit;text-decoration:none;transition:transform .2s}.op-3 a:hover{transform:translateY(-2px)}
.op-3 img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover}.op-3 b{display:block;padding:16px 18px 4px;font-size:17px}.op-3 span{display:block;padding:0 18px 18px;color:#4a5160;font-size:14.5px}
.op-nav{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 28px}.op-nav a{padding:9px 14px;border:1px solid #dfe3ec;background:#fff;color:inherit;text-decoration:none;font-size:14.5px;font-weight:600}.op-nav a:hover{border-color:var(--p-7d4a78,#7d4a78);color:var(--p-7d4a78,#7d4a78)}
.op-ara{margin:22px 0 4px}.op-ara label{display:block;font-weight:600;margin-bottom:8px}.op-ara input{width:100%;max-width:560px;padding:14px 16px;border:1px solid #c9cfdc;font:inherit;background:#fff;border-radius:0}.op-ara input:focus-visible{outline:2px solid var(--p-7d4a78,#7d4a78);outline-offset:1px}.op-ara p{margin:8px 0 0;color:#4a5160;font-size:14.5px;min-height:1.2em}
.op-kg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0;margin-top:24px;border-top:1px solid #dfe3ec;border-left:1px solid #dfe3ec}.op-k{padding:24px 26px 26px;border-right:1px solid #dfe3ec;border-bottom:1px solid #dfe3ec;background:#fff}.op-k[hidden]{display:none}
.op-k h3{margin:0 0 12px;font-size:19px}.op-k ul{margin:0;padding:0 0 0 18px;list-style:disc}.op-sv ul{list-style:disc}.op-k li{margin:0 0 9px;font-size:15.5px;line-height:1.5;color:#2c3340}
.op-sn{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin-top:22px}.op-sn>div{border:1px solid #dfe3ec;background:#fff;padding:22px 24px}.op-sn h3{margin:0 0 10px;font-size:18px}.op-sn p{margin:0 0 8px;font-size:15.5px;line-height:1.5}
.op-t{list-style:none;margin:22px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px}.op-t li{padding:9px 14px;border:1px solid #dfe3ec;background:#fff;font-size:14.5px}
.op-st{margin:20px 0 0;padding:0;list-style:none;counter-reset:s}.op-st li{counter-increment:s;position:relative;padding:16px 0 16px 56px;border-top:1px solid #dfe3ec;font-size:16px;line-height:1.55}.op-st li:before{content:counter(s);position:absolute;left:0;top:14px;width:36px;height:36px;display:grid;place-items:center;border:1px solid var(--p-7d4a78,#7d4a78);color:var(--p-7d4a78,#7d4a78);font-weight:700}
.op-sv{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:20px}.op-sv>div{border:1px solid #dfe3ec;background:#fff;padding:22px 24px}.op-sv h3{margin:0 0 10px;font-size:18px}.op-sv ul{margin:0;padding-left:18px}.op-sv li{margin-bottom:8px;line-height:1.5}
@media(max-width:900px){.op-kg,.op-sn,.op-sv{grid-template-columns:1fr}.op-nav{overflow-x:auto;flex-wrap:nowrap;padding-bottom:4px}.op-nav a{white-space:nowrap}.op-l{grid-template-columns:1fr}.op-v,.op-g,.op-top,.op-3{grid-template-columns:1fr}.op-top{gap:24px}}
"""

HOME = ('<section class="z-sec op-sec" id="ozel-projeler" data-ozel><div class="z-o"><div class="op-top"><div><h2 class="z-h2">Özel projeler ve otomasyonlar</h2>'
 '<p class="z-lead">Hazır panelin karşılamadığı işi sizin için yazarız: bağlantı, rapor, bot, portal ya da zamanlanmış iş.</p>'
 '<ul><li><b>Pazaryeri, ERP ve e-fatura bağlantıları</b><span>Sipariş ve stok elle değil, kuralla akar.</span></li>'
 '<li><b>WhatsApp botu ve bayi portalı</b><span>Müşteri ve bayi kendi başına sipariş verir.</span></li>'
 '<li><b>Özel rapor ve yönetim panelleri</b><span>Birden çok kaynak, tek ekran.</span></li></ul>'
 '<a class="op-bt" href="/ozel-projeler-ve-otomasyon.html">Neler yapabiliriz?</a></div>'
 '<div><video muted loop playsinline autoplay preload="metadata" poster="/v9/img/nx/poster-otomasyon.jpg" aria-label="Otomasyon akışı"><source src="/v9/img/vid/nx-otomasyon.mp4" type="video/mp4"></video></div></div>'
 '<div class="op-3"><a href="/ozel-projeler-ve-otomasyon.html"><img src="/v9/img/nx/akis-cekirdek.webp" width="1600" height="900" loading="lazy" decoding="async" alt="Veri akışlarının birleşmesi"><b>Entegrasyonlar</b><span>Sistemleriniz birbiriyle konuşsun.</span></a>'
 '<a href="/ozel-projeler-ve-otomasyon.html"><img src="/v9/img/nx/ofis-gece.webp" width="1600" height="900" loading="lazy" decoding="async" alt="Ekip özel yazılım üzerinde çalışıyor"><b>Özel yazılım</b><span>Panelinizin yanında çalışan ek modüller.</span></a>'
 '<a href="/ozel-projeler-ve-otomasyon.html"><img src="/v9/img/nx/panel-radar.webp" width="1600" height="900" loading="lazy" decoding="async" alt="Özel rapor paneli"><b>Raporlama</b><span>Kendi ölçütlerinizle ciro, kâr ve stok.</span></a></div></div></section>')

def uygula():
    (KOK / "v9" / "ozel-proje.css").write_text(CSS, encoding="utf-8")
    d = dict(SAY); d.setdefault("sss_h", "Sık sorulanlar")
    G.sayfa(d)
    p = KOK / "ozel-projeler-ve-otomasyon.html"; s = p.read_text(encoding="utf-8")
    if "ozel-proje.css" not in s:
        s = s.replace("</head>", '<link rel="stylesheet" href="/v9/ozel-proje.css?v=6"></head>', 1)
    p.write_text(s, encoding="utf-8")
    ip = KOK / "index.html"; t = ip.read_text(encoding="utf-8")
    t = re.sub(r'<section class="z-sec op-sec" id="ozel-projeler" data-ozel>.*?</section>', "", t, flags=re.S)
    anchor = '<section class="z-sec"><div class="z-o"><h2 class="z-h2">Dört paket'
    assert anchor in t
    t = t.replace(anchor, HOME + anchor, 1)
    if "ozel-proje.css" not in t:
        t = t.replace("</head>", '<link rel="stylesheet" href="/v9/ozel-proje.css?v=6"></head>', 1)
    ip.write_text(t, encoding="utf-8")

if __name__ == "__main__":
    uygula(); print("tamam")
