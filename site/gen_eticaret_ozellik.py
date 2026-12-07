# -*- coding: utf-8 -*-
"""E-ticaret özellik sayfaları: usta-uygulamasi.html kabuğunu (head, menü, alt bilgi) kullanır, yalnız <main> içini
ve başlık etiketlerini yazar. Metinler paneldeki gerçek ekranlara ve kodda doğrulanan özelliklere dayanır."""
import html, json, re, pathlib

KOK = pathlib.Path(__file__).parent
KABUK = (KOK / "usta-uygulamasi.html").read_text(encoding="utf-8")
E = html.escape

def blok(b, i):
    if b.get("html"):
        return '<section class="eo eo-tek%s"><div class="w eo-g"><div class="eo-m">%s</div></div></section>' % (" t" if i % 2 == 0 else "", b["html"])
    ters = " ters" if i % 2 else ""
    ps = "".join("<p>%s</p>" % p for p in b["p"])
    ul = "".join("<li>%s</li>" % x for x in b.get("l", []))
    ul = '<ul class="eo-l">%s</ul>' % ul if ul else ""
    img = ""
    if b.get("img"):
        src, alt, w, h = b["img"]
        img = ('<figure class="eo-f"><div class="eo-tb"><i></i><i></i><i></i><span>%s</span></div>'
               '<img src="%s" width="%d" height="%d" loading="lazy" decoding="async" alt="%s"></figure>') % (E(b.get("yol", "")), src, w, h, E(alt))
    cls = "eo" + (" eo-tek" if not img else "") + (" t" if i % 2 == 0 else "")
    return '<section class="%s"><div class="w eo-g%s"><div class="eo-m"><h2>%s</h2>%s%s</div>%s</div></section>' % (cls, ters, b["h"], ps, ul, img)

def sayfa(d):
    dosya, title, desc = d["dosya"], d["title"], d["desc"]
    s = KABUK
    s = re.sub(r"<title>.*?</title>", "<title>%s</title>" % E(title), s, count=1)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(desc), s, count=1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(desc), s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), s, count=1)
    s = s.replace("https://onlinekaydet.com/usta-uygulamasi.html", "https://onlinekaydet.com/" + dosya)
    s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>', "", s, flags=re.S)
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in d["sss"]]}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Ana sayfa", "item": "https://onlinekaydet.com/"},
        {"@type": "ListItem", "position": 2, "name": d.get("ust", ("E-ticaret", "/e-ticaret.html"))[0], "item": "https://onlinekaydet.com" + d.get("ust", ("E-ticaret", "/e-ticaret.html"))[1]},
        {"@type": "ListItem", "position": 3, "name": d["kisa"], "item": "https://onlinekaydet.com/" + dosya}]}
    ek = ('<script type="application/ld+json">%s</script><script type="application/ld+json">%s</script>'
          '<link rel="stylesheet" href="/v9/eticaret-ozellik.css?v=2">') % (json.dumps(faq, ensure_ascii=False), json.dumps(bc, ensure_ascii=False))
    s = s.replace("</head>", ek + "</head>", 1)
    i = s.find("<main"); j = s.find("</main>")
    m = s[i:j]
    a = m.find("</defs></svg>") + len("</defs></svg>")
    ust = ('<div class="pgh"><div class="w"><div><nav class="crumb" aria-label="Sayfa yolu"><a href="/">Ana sayfa</a> / '
           '<a href="%s">%s</a> / %s</nav><h1>%s</h1><p>%s</p><div class="acts"><a class="bt" href="%s">%s</a>'
           '<a class="bt l" href="%s">%s</a></div></div></div></div>') % (d.get("ust", ("E-ticaret", "/e-ticaret.html"))[1], d.get("ust", ("E-ticaret", "/e-ticaret.html"))[0], E(d["kisa"]), d["h1"], d["giris"],
           *d.get("act", ("/demo.html", "7 gün ücretsiz deneyin", "/fiyatlar.html", "Paketleri görün")))
    ozet = '<section class="eo-oz"><div class="w"><div class="eo-ozg">%s</div></div></section>' % "".join(
        "<div><b>%s</b><span>%s</span></div>" % x for x in d["ozet"])
    govde = "".join(blok(b, k) for k, b in enumerate(d["bloklar"]))
    sss = '<section id="sss" class="eo-sss"><div class="w"><h2>%s</h2>%s</div></section>' % (
        E(d.get("sss_h", "Sık sorulanlar")), "".join("<details%s><summary>%s</summary><p>%s</p></details>" % (" open" if n == 0 else "", E(q), a) for n, (q, a) in enumerate(d["sss"])))
    ilg = '<section class="eo-ilg"><div class="w"><h2>İlgili sayfalar</h2><div class="eo-ilgg">%s</div></div></section>' % "".join(
        '<a href="/%s"><b>%s</b><span>%s</span></a>' % (h, E(t), E(x)) for h, t, x in d["ilgili"])
    kayit = m[m.find('<section id="kayit"'):]
    kayit = kayit.replace("Servis işinizi bu hafta düzene sokalım", d.get("kayit_h", "Mağazanızı bu hafta açalım")).replace(
        "Formu doldurun, sektörünüze göre kurulumu birlikte planlayalım. 7 gün ücretsiz.",
        d.get("kayit_p", "Formu doldurun; ürün aktarımını, ödeme ve kargo bağlantılarını birlikte planlayalım. 7 gün ücretsiz.")).replace(
        "Formu doldurun, sektörünüze göre kurulumu birlikte planlayalım. İlk 6 ay ücretsiz.", d["kayit_p"] if d.get("kayit_p") else "Formu doldurun, sektörünüze göre kurulumu birlikte planlayalım. İlk 6 ay ücretsiz.")
    m2 = m[:a] + '<div class="eski"><div id="icerik">' + ust + ozet + govde + sss + ilg + kayit
    s = s[:i] + m2 + s[j:]
    (KOK / dosya).write_text(s, encoding="utf-8")
    return dosya

IMG = "/v9/img/bilgi/"
SAYFALAR = [
# ---------------------------------------------------------------- ÜRÜN
dict(dosya="urun-yonetimi.html", kisa="Ürün yönetimi",
 title="E-ticaret Ürün Yönetimi: Ürün Kartı, Varyant, Stok | OnlineKaydet",
 desc="Ürünü tek kartta girin; fiyat, kâr, varyant, stok, kargo desisi ve SEO aynı ekranda. Toplu fiyat ve stok güncelleme, Excel ve XML aktarımı, pazaryerine gönderim.",
 h1="Ürünü bir kez girin, her kanalda aynı kalsın",
 giris="Ürün kartı; fiyatı, stoku, seçenekleri, kargo desisini ve arama motoru bilgisini tek ekranda toplar. Sitenizde, pazaryerlerinde ve tezgâhta aynı ürün ve aynı stok kullanılır.",
 ozet=[("Tek ürün kartı","Fiyat, kâr, stok, varyant, kargo ve SEO aynı ekranda"),("Toplu işlem","Seçtiğiniz ürünlere fiyat, indirim ve stok tek seferde"),("4 ekleme yolu","Elle, Excel/CSV, tedarikçi XML, bağlantıdan"),("Ortak stok","Bir kanalda satılan ürün diğerlerinde de düşer")],
 bloklar=[
  dict(h="Ürün kartı: bir ürünün bütün bilgisi tek pencerede", yol="Satış › Ürünler › Yeni ürün", img=(IMG+"f_kanal.webp","Yeni ürün ekranı: genel bilgiler ve ürün kartı doluluk listesi",1000,602),
   p=["Yeni ürün ekranı sekmelere ayrılır: genel bilgiler, görseller ve video, fiyat ve kâr, satış kanalları ve pazaryeri fiyatları, seçenekler (renk, beden), stok ve kodlar, kategori, marka ve etiket, ürün özellikleri, kargo ve desi, arama motoru. Hepsi aynı kayıttadır; bir sekmede yaptığınız değişiklik diğer kanallara da yansır.",
      "Sağdaki <b>ürün kartı listesi</b> eksik alanları sayar: ürün adı, satış ve alış fiyatı, en az üç görsel, 150 karakterden uzun açıklama, stok kodu, geçerli barkod, kategori, marka, en az iki özellik, desi ve meta açıklama. Liste yüzde yüze yaklaştıkça ürün hem sitenizde hem pazaryerinde daha eksiksiz görünür.",
      "Ürünü hemen yayına almak zorunda değilsiniz. <b>Taslak olarak kaydet</b> ile bilgileri tamamlar, hazır olunca yayına alırsınız."],
   l=["Ürün rozeti: Yeni, Çok satan gibi etiketler","Vitrinde öne çıkar seçeneği","Kısa açıklama listelerde, uzun açıklama ürün sayfasında","Açıklama için yazı önerisi: ürün bilgilerinden taslak hazırlanır, siz onaylamadan hiçbir şey değişmez"]),
  dict(h="Fiyat, alış fiyatı ve kâr aynı satırda", yol="Satış › Ürünler",  img=(IMG+"u_liste.webp","Ürün listesi: fiyat, stok çubuğu ve kâr oranı",1000,602),
   p=["Alış fiyatını girdiğinizde panel kâr oranını kendisi hesaplar ve ürün listesinde her satırın yanında gösterir. Listenin altında toplam stok değeri ve ortalama kâr görünür; hangi ürünün sizi taşıdığını, hangisinin zarar ettirdiğini ayrı bir rapor açmadan görürsünüz.",
      "Satış kanalları sekmesinde aynı ürüne pazaryeri için farklı fiyat verebilirsiniz. Pazaryeri komisyonunu fiyatınıza eklemek istiyorsanız komisyon hesaplama aracıyla önce tutarı bulun, sonra kanal fiyatını yazın."],
   l=["Hazır süzgeçler: yayında, az stok, tükendi, indirimli, kanala gönderilmemiş, kârı düşük","Ürün adı, stok kodu, barkod ya da marka ile arama","Kategori ve marka süzgeci, en yeni ya da en çok satana göre sıralama"]),
  dict(h="Toplu işlem: yüz ürünün fiyatını tek seferde değiştirin", yol="Satış › Ürünler › seçili ürünler", img=(IMG+"u_secim.webp","Seçili ürünler için toplu işlem çubuğu",1000,602),
   p=["Listeden ürünleri işaretlediğinizde altta bir işlem çubuğu açılır. Fiyatı yüzde ya da tutar olarak güncelleyebilir, indirim uygulayabilir, stok girebilir, kategori ve marka atayabilirsiniz. Sezon değişiminde ya da tedarikçi zammında yüzlerce ürüne tek tek girmeniz gerekmez.",
      "Aynı çubuktan seçili ürünleri pazaryerlerine gönderir, satışa kapatır ya da açar, yalnız bir kanalda yayından kaldırırsınız. Bir ürünü sitenizde satıp pazaryerinde vermemek, ya da tersini yapmak tek tıktır."],
   l=["Fiyat güncelle, indirim uygula, stok güncelle","Kategori ve marka ata","Pazaryerlerine gönder","Satışa kapat veya aç; tek kanalda aç veya kapat","Yayına al veya gizle, Excel'e aktar, sil"]),
  dict(h="Seçenekler, stok ve kodlar", yol="Satış › Ürünler › Seçenekler",
   p=["Renk ve beden gibi seçenekler ürünün altında ayrı satırlar olarak tutulur. Her seçeneğin kendi stoku, stok kodu ve barkodu olur; kırmızı M beden bittiğinde mavi L satışta kalır. Pazaryerleri her seçenek için ayrı barkod ister; seçenek barkodlarını birbirinden farklı girin.",
      "Stok bütün kanallarda ortaktır. Siteden, pazaryerinden, telefonla ya da tezgâhtan satılan ürün aynı stoktan düşer; iptal ve iade onayında geri döner. Az stok ve tükendi süzgeçleri yeniden sipariş vermeniz gereken ürünleri listeler. Müşteri tükenen bir ürün için \"stoğa gelince haber ver\" dediyse, ürün stoğa girdiğinde ona mesaj gider."],
   l=["Seçenek başına stok, stok kodu ve barkod","Stok sayımı ve stok hareket kaydı","Lot ve son kullanma tarihi takibi (ilgili sektörlerde)"]),
  dict(h="Kargo bilgisi ürün kartında", yol="Satış › Ürünler › Kargo ve desi", img=(IMG+"f_kargo.webp","Ürün kartında kargo, desi ve arama motoru alanları",1000,602),
   p=["Ağırlık, en, boy ve yükseklik girildiğinde desi (en × boy × yükseklik ÷ 3000) hesaplanır. Kargoya veriliş süresi, yurt dışı gönderiler için GTİP kodu ve \"bu üründe kargo ücretsiz\" seçeneği aynı bölümdedir. Ücretsiz kargo seçili ürünün sayfasında bu bilgi müşteriye yazar.",
      "Ürün özellikleri (renk, güç, garanti süresi gibi) ürün sayfasındaki özellikler sekmesinde görünür ve pazaryerine gönderilirken nitelik olarak kullanılır. Google ürün kategorisi alanı, ürün beslemelerinde doğru kategoride listelenmeniz içindir."]),
 ],
 sss=[("Kaç ürün ekleyebilirim?","Excel veya CSV ile tek seferde 5.000 satıra kadar yükleme yapılır; paketlere göre sınırlar için <a href=\"/fiyatlar.html\">paketler</a> sayfasına bakın."),
      ("Ürünlerim başka bir altyapıda; taşıyabilir miyim?","Evet. Excel/CSV dosyası, tedarikçi XML adresi ya da ürün sayfası bağlantısıyla aktarabilirsiniz. Ayrıntılar <a href=\"/e-ticaret-altyapi-gecisi.html\">altyapı geçişi</a> sayfasında."),
      ("Pazaryerindeki fiyat sitemdekinden farklı olabilir mi?","Evet. Satış kanalları sekmesinde her kanal için ayrı fiyat girilebilir; stok ise ortaktır."),
      ("Barkodu olmayan ürünü pazaryerine gönderebilir miyim?","Pazaryerleri geçerli barkod ister. Barkodsuz ürünler sitenizde satılabilir; pazaryerine göndermeden önce barkod alanını doldurmanız gerekir.")],
 ilgili=[("siparis-yonetimi.html","Sipariş yönetimi","Tek listede sipariş, kargo ve fatura"),("e-ticaret-altyapi-gecisi.html","Altyapı geçişi","Excel, XML ve bağlantıdan ürün aktarma"),("e-ticaret-seo.html","E-ticaret SEO","Ürün sayfası, Google ve fiyat karşılaştırma"),("pazaryeri-entegrasyonu.html","Pazaryeri entegrasyonu","Trendyol, Hepsiburada, N11"),("urun-aciklamasi-nasil-yazilir.html","Ürün açıklaması rehberi","Satan açıklama nasıl yazılır"),("komisyon-hesaplama.html","Komisyon hesaplama","Pazaryeri fiyatını doğru belirleyin")]),
# ---------------------------------------------------------------- SİPARİŞ
dict(dosya="siparis-yonetimi.html", kisa="Sipariş yönetimi",
 title="Sipariş Yönetimi: Tek Listede Sipariş, Kargo, Fatura | OnlineKaydet",
 desc="Siteden, pazaryerinden, telefondan ve tezgâhtan gelen siparişler tek listede. Toplu kargo etiketi, sipariş fişi, fatura oluşturma; stok anında düşer, iadede geri döner.",
 h1="Bütün siparişler tek listede, tek tıkla kargoda",
 giris="Siteden, pazaryerinden, telefondan ya da tezgâhtan gelen her sipariş aynı listeye düşer. Durumunu değiştirir, kargo etiketini basar, faturasını kesersiniz; stok kendiliğinden düşer.",
 ozet=[("Tek liste","Site, pazaryeri, telefon ve tezgâh siparişleri bir arada"),("Net kâr","Komisyon ve kargo düşülmüş kâr listenin üstünde"),("Toplu işlem","Etiket, fiş, fatura ve durum tek seferde"),("Müşteriye mesaj","Sipariş adımlarında otomatik bilgilendirme")],
 bloklar=[
  dict(h="Siparişlerin tamamı, özetiyle birlikte", yol="Satış › Siparişler", img=(IMG+"n_siparis_toplu.webp","Sipariş listesi, özet kutuları ve toplu işlem çubuğu",1280,800),
   p=["Listenin üstünde sipariş sayısı, ciro, sepet ortalaması, net kâr ve iade tutarı görünür. Net kâr; pazaryeri komisyonu ve kargo düşüldükten sonra kalan tutardır, yani gerçekten kazandığınız para. Bunu görmek için ayrı bir tabloya ya da Excel'e ihtiyacınız olmaz.",
      "Siparişler durumlarına göre ayrılır: açık, yeni, hazırlanıyor, kargoda, teslim, iptal. Sipariş numarası, müşteri adı, telefon ya da kargo takip koduyla arar; kanala ve kargo firmasına göre süzersiniz. Hangi siparişin hangi kanaldan geldiği her satırda yazar."],
   l=["Sipariş kaydedildiğinde stok anında düşer","İptal ve iade onayında stok geri döner","Telefonla ya da tezgâhta alınan sipariş elle eklenir","Liste Excel'e aktarılır"]),
  dict(h="Toplu işlem: yirmi siparişi bir seferde hazırlayın", yol="Satış › Siparişler › seçili siparişler",
   p=["Siparişleri işaretlediğinizde alttaki çubuktan durumu topluca değiştirir, kargo firmasını atar, kargo etiketi ve kargo fişi yazdırırsınız. Sipariş fişi paketin içine konacak ürün listesidir; ödendi işareti havale ile gelen ödemeleri kapatmak içindir.",
      "Aynı çubuktaki <b>Fatura oluştur</b> düğmesi seçili siparişlerin faturasını keser. e-Fatura ve e-Arşiv bağlantınız tanımlıysa belgeler GİB'e gider; faturalar ekranında hangi faturanın gönderildiği, hangisinin beklediği görünür."],
   l=["Durumu değiştir","Kargo firmasını değiştir","Kargo etiketi ve kargo fişi yazdır","Sipariş fişi yazdır","Ödendi işaretle","Fatura oluştur, Excel'e aktar"]),
  dict(h="Fatura ve e-Arşiv aynı ekrandan", yol="Satış › Siparişler › Faturalar", img=(IMG+"n_faturalar.webp","Faturalar penceresi: fatura numarası, sipariş ve durum",1280,800),
   p=["Faturalar penceresi kesilen belgeleri sipariş numarasıyla eşleşmiş olarak listeler. Toplam ve içindeki KDV üstte görünür; tümünü seçip dosya olarak aktarabilir ya da kesildi işaretini kaldırabilirsiniz.",
      "e-Fatura ve e-Arşiv için bir özel entegratör hesabı gerekir. Hesap bilgilerini bağlantılar ekranına siz girersiniz; kurulumda yardımcı oluruz. Hangi sağlayıcıların bağlanabildiği <a href=\"/e-fatura-e-arsiv-entegrasyonu.html\">e-Fatura entegrasyonu</a> sayfasında yazar."]),
  dict(h="Müşteri her adımda haberdar", yol="Ayarlar › Bildirimler",
   p=["Sipariş alındığında, kargoya verildiğinde, iptal edildiğinde ve iade onaylandığında müşteriye otomatik mesaj gider. Havale seçen müşteriye ödeme beklendiği hatırlatılır. Hangi adımda mesaj gideceğini ve metnini bildirim ayarlarından siz belirlersiniz.",
      "Mesajlar SMS, WhatsApp ya da e-posta bağlantınız üzerinden gönderilir. Bağlantı tanımlı değilse sipariş yine işlenir, yalnız mesaj gitmez."],
   l=["Sipariş alındı, hazırlanıyor, kargoya verildi, teslim edildi","Sipariş iptal edildi, iade onaylandı","Ödeme bekliyor, ödeme alındı"]),
  dict(h="İade: talep, onay ve stok", yol="Satış › İadeler", img=("/v9/img/panel-d-iade.webp","İade talepleri ekranı",1400,875),
   p=["İade talebi siparişin üzerinden, kalem ve adet bazında açılır. Onay, ret ve tamamlandı adımlarından geçer. Onaylanan iadede stok kendiliğinden geri döner, iade tutarı ciro özetinden düşer.",
      "Bayi siparişi cari hesapla ödendiyse iade onayında bayinin carisine alacak satırı yazılır; borç ikinci kez kapanmaz."]),
 ],
 sss=[("Pazaryeri siparişleri panele kendiliğinden mi düşer?","Evet. Pazaryeri bağlantınız tanımlıysa siparişler listeye gelir ve stok kanallar arasında eşitlenir. Şu an Trendyol, Hepsiburada ve N11 bağlantıları doğrulanmıştır."),
      ("Kargo etiketini kendi yazıcımdan basabilir miyim?","Evet. Etiket ve fişler tarayıcıdan yazdırılır; etiket düzeni etiket tasarımı ekranından değiştirilir."),
      ("Telefonla gelen siparişi nasıl girerim?","Sipariş ekle düğmesiyle müşteriyi ve ürünleri seçersiniz; stok yine düşer, sipariş diğerleriyle aynı listede görünür."),
      ("Net kâr nasıl hesaplanıyor?","Satış tutarından ürünlerin alış fiyatı, pazaryeri komisyonu ve kargo düşülür. Alış fiyatı girilmemiş üründe kâr eksik görünür.")],
 ilgili=[("urun-yonetimi.html","Ürün yönetimi","Ürün kartı, varyant ve toplu işlem"),("kargo-entegrasyonu.html","Kargo entegrasyonu","Aras, Yurtiçi, MNG ve diğerleri"),("e-fatura-e-arsiv-entegrasyonu.html","e-Fatura ve e-Arşiv","Faturayı siparişten kesin"),("mesafeli-satis-iade.html","Mesafeli satış ve iade","Yasal metinler ve süreç"),("desi-hesaplama.html","Desi hesaplama","Kargo ücretini önceden bilin"),("e-ticaret-pazarlama-araclari.html","Pazarlama araçları","Müşteriyi geri getiren mesajlar")]),
# ---------------------------------------------------------------- KAMPANYA
dict(dosya="kampanya-ve-kupon.html", kisa="Kampanya ve kupon",
 title="E-ticaret Kampanya ve Kupon: X Al Y Öde, Sepet İndirimi | OnlineKaydet",
 desc="Yedi kampanya türü: X al Y öde, kademeli indirim, sepet tutarına indirim, ürün ve kategori indirimi, bedava kargo, kupon kodu, hediye ürün. Tarih, ödeme türü ve öncelik sizde.",
 h1="Yedi kampanya türü, kuralları sizin",
 giris="X al Y öde, sepet indirimi, bedava kargo ya da kupon kodu. Kampanyanın ne zaman başlayıp biteceğini, hangi ödeme türünde geçerli olduğunu ve iki kampanya çakışınca hangisinin uygulanacağını siz belirlersiniz.",
 ozet=[("7 tür","X al Y öde'den hediye ürüne"),("Tarih aralığı","Başlangıç ve bitiş saatiyle kendiliğinden açılır"),("Ödeme koşulu","Kart, havale, kapıda ödeme ya da taksite özel"),("Sepette görünür","Müşteri indirimi sepette satır satır görür")],
 bloklar=[
  dict(h="Hangi kampanya ne işe yarar", yol="Satış › Kampanyalar", img=("/v9/img/panel-d-kampanya.webp","Kampanyalar ekranı",1400,875),
   p=["<b>X al Y öde</b> stok eritmek için, <b>kademeli indirim</b> (X alana Y ürün indirimli) sepet adedini artırmak için, <b>sepet tutarına indirim</b> ortalama sepeti yükseltmek için kullanılır. <b>Ürün ya da kategori indirimi</b> sezon sonu ve belirli markalar içindir.",
      "<b>Bedava kargo</b> belirli bir sepet tutarının üstünde kargo ücretini kaldırır; müşterinin sepete birkaç ürün daha eklemesi için en etkili teşviktir. <b>Kupon kodu</b> sosyal medya ve SMS kampanyalarında kimin hangi kodla geldiğini ölçmenizi sağlar. <b>Hediye ürün</b> yeni bir ürünü tanıtmak ya da elde kalan ürünü değerlendirmek için uygundur."],
   l=["X al Y öde","X alana Y ürün indirimli","Sepet tutarına indirim","Ürün veya kategori indirimi","Bedava kargo","Kupon kodu","Hediye ürün"]),
  dict(h="Koşullar ve öncelik",
   p=["Her kampanyaya başlangıç ve bitiş tarihi verirsiniz; kampanya o saatte kendiliğinden açılır ve kapanır. Kampanyayı yalnız kart, havale, kapıda ödeme ya da taksitli ödemede geçerli yapabilirsiniz. Örneğin havale ile ödeyene yüzde beş indirim, kart komisyonunu müşteriyle paylaşmanın yaygın yoludur.",
      "İki kampanya aynı sepete uyduğunda hangisinin önce uygulanacağını öncelik sırası belirler. Kupon kodları ilk siparişe ya da yeni üyeye özel tanımlanabilir. Kampanyayı yayına almadan önce örnek bir sepette deneyip indirimin beklediğiniz gibi hesaplandığını görürsünüz."],
   l=["Başlangıç ve bitiş saati","Ödeme türüne göre geçerlilik","Öncelik sırası","İlk siparişe ya da yeni üyeye özel kupon","Örnek sepette deneme"]),
  dict(h="Kampanyanın etkisini ölçün",
   p=["Raporlar ekranındaki kampanya etkisi raporu her kampanyanın kaç siparişe uygulandığını ve ne kadar indirim verildiğini gösterir. İndirim tutarını, aynı dönemdeki ciro ve net kârla birlikte okuyun: çok sipariş getirip kâr bırakmayan kampanyayı erkenden kapatabilirsiniz.",
      "Kampanyayı duyurmak için müşteri listenize SMS ya da e-posta ile kampanya duyurusu gönderebilir, sitenizde açılır pencere ya da üst bant gösterebilirsiniz. Bunlar <a href=\"/e-ticaret-pazarlama-araclari.html\">pazarlama araçları</a> sayfasında anlatılıyor."]),
 ],
 sss=[("Kampanya pazaryerlerinde de geçerli olur mu?","Hayır. Bu kampanyalar kendi sitenizin sepetinde çalışır. Pazaryeri kampanyaları her pazaryerinin kendi satıcı panelinden yönetilir."),
      ("Aynı sepete iki kampanya uygulanabilir mi?","Öncelik sırasına göre uygulanır. Hangi kampanyanın önce geleceğini siz belirlersiniz."),
      ("Kupon kodunu kaç kez kullanılabilir yapabilirim?","Kupon kodu ilk siparişe ya da yeni üyeye özel tanımlanabilir; diğer kuponlar kampanya süresince geçerlidir.")],
 ilgili=[("e-ticaret-pazarlama-araclari.html","Pazarlama araçları","Açılır pencere, bülten, otomatik mesaj"),("siparis-yonetimi.html","Sipariş yönetimi","Kampanyalı siparişler tek listede"),("urun-yonetimi.html","Ürün yönetimi","Toplu indirim uygulama"),("sanal-pos-entegrasyonu.html","Sanal POS","Kart ve taksitli ödeme")]),
# ---------------------------------------------------------------- PAZARLAMA
dict(dosya="e-ticaret-pazarlama-araclari.html", kisa="Pazarlama araçları",
 title="E-ticaret Pazarlama Araçları: Sepet Hatırlatma, Bülten, Açılır Pencere | OnlineKaydet",
 desc="Sepette ürün bırakana hatırlatma, stoğa gelince haber ver, fiyat düştü, doğum günü ve uzun süredir gelmeyen müşteriye mesaj. Açılır pencere, bülten kaydı, satış ortaklığı.",
 h1="Gelen ziyaretçiyi müşteriye, müşteriyi tekrar gelene çevirin",
 giris="Sepetini bırakana hatırlatma, tükenen ürünü bekleyene haber, doğum gününde kutlama mesajı. Kurallar bir kez kurulur, mesajlar kendiliğinden gider.",
 ozet=[("Otomatik mesaj","Sepet, stok, fiyat ve doğum günü tetikleyicileri"),("Bülten ve açılır pencere","Sitenizden izinli kayıt toplayın"),("Müşteri grupları","Yeni, sadık, VIP ve pasif müşteriler ayrılır"),("Satış ortaklığı","Ortağa özel link ve komisyon")],
 bloklar=[
  dict(h="Kendiliğinden giden mesajlar",
   p=["Sepetine ürün ekleyip ödemeye geçmeyen müşteriye hatırlatma gider. Raporlar ekranındaki sepet terki raporu hangi sepetlerin bırakıldığını ve bekleyen tutarı gösterir; hatırlatılan sepetler ayrıca işaretlenir.",
      "Tükenen bir ürün için \"stoğa gelince haber ver\" diyen müşteriye ürün stoğa girince mesaj gider. Takip ettiği ürünün fiyatı düşerse yine haber alır. Doğum gününde kutlama, belirlediğiniz süredir alışveriş yapmayan müşteriye geri çağırma mesajı da aynı ekrandan kurulur. Ticari mesajlar yalnız izin veren müşterilere gönderilir."],
   l=["Sepet hatırlatma","Stoğa gelince haber ver","Fiyat düştü","Doğum günü","Uzun süredir gelmeyen müşteri","Kampanya duyurusu (elle gönderilir)","Yeni üyeye hoş geldin mesajı"]),
  dict(h="Sitenizden izinli kayıt toplayın", yol="Web Sitem › Bölümler", img=("/v9/img/panel-d-site.webp","Web sitesi bölüm düzenleyicisi",1400,875),
   p=["Site düzenleyicisinden sayfanıza bülten ve SMS kayıt kutusu eklersiniz. Kutuda KVKK onay seçeneği hazır gelir; onay vermeyen ziyaretçiye ticari mesaj gönderilmez.",
      "Açılır pencere ya da üst duyuru bandı yeni kampanyayı, kargo süresini ya da kupon kodunu siteye giren herkese gösterir. Metni, görseli ve düğmesi panelden değiştirilir; kod yazmanız gerekmez."],
   l=["Bülten ve SMS kayıt kutusu, KVKK onayıyla","Açılır pencere ve duyuru bandı","Metin, görsel ve düğme panelden"]),
  dict(h="Müşterileri gruplara ayırın",
   p=["Müşteri listesi alışveriş geçmişine göre kendiliğinden gruplanır: henüz alışveriş yapmamış aday, yeni, iki ve daha fazla kez alan sadık, harcaması yüksek VIP ve bir yıldır alışveriş yapmayan pasif müşteri. Kampanya duyurusunu herkese değil, ilgili gruba gönderirsiniz.",
      "Servis ve randevu kayıtları da aynı müşteri geçmişindedir. Kombisine bakım yaptıran müşteriye yedek parça kampanyası, saç boyatan müşteriye bakım ürünü önerisi göndermek bu sayede mümkün olur."]),
  dict(h="Satış ortaklığı (affiliate)", yol="Satış › Ortaklar", img=("/v9/img/panel-d-ortak.webp","Satış ortakları ekranı",1400,875),
   p=["Blog yazarlarına, sosyal medya hesaplarına ya da memnun müşterilerinize özel bir kod ve referans linki verirsiniz. Bu linkten gelen ziyaretçinin siparişi ortağa yazılır, komisyonu panel hesaplar.",
      "Tıklama sayısı ve siparişe dönen tıklamalar ortak bazında görünür. Sipariş teslim edildiğinde komisyon onaylanır, ödeme yaptığınızda kaydı kapatırsınız."],
   l=["Ortağa özel kod ve link","Tıklama ve sipariş sayısı","Teslimde onay, ödeme kaydı"]),
  dict(h="Reklam ve ölçüm bağlantıları",
   p=["Google Analytics ve Meta ölçüm kodlarını panelden bağlarsınız. Sitenizde çerez bandını açtığınızda ziyaretçi tercihini oradan seçer ve değiştirir. Meta katalog akışı ürünlerinizi Facebook ve Instagram mağazasına, Akakçe ve Cimri beslemeleri fiyat karşılaştırma sitelerine taşır.",
      "Hangi bağlantıların hazır olduğu <a href=\"/olcum-reklam-entegrasyonu.html\">ölçüm ve reklam entegrasyonu</a> sayfasında yazar."]),
 ],
 sss=[("Mesajlar hangi kanaldan gider?","SMS, WhatsApp ya da e-posta bağlantınız üzerinden. Sağlayıcı hesabını bağlantılar ekranına siz girersiniz; mesaj ücretini sağlayıcı alır."),
      ("İzin vermeyen müşteriye kampanya mesajı gider mi?","Hayır. Ticari mesajlar yalnız izin veren müşterilere gönderilir. Sipariş ve kargo bilgilendirmeleri ticari mesaj sayılmaz."),
      ("Sepet hatırlatma ne zaman gider?","Sepete ürün eklenip ödemeye geçilmediğinde. Sepet terki raporu bekleyen sepetleri ve tutarı gösterir.")],
 ilgili=[("kampanya-ve-kupon.html","Kampanya ve kupon","Yedi kampanya türü"),("sms-whatsapp-eposta-entegrasyonu.html","SMS, WhatsApp, e-posta","Mesaj sağlayıcıları"),("olcum-reklam-entegrasyonu.html","Ölçüm ve reklam","Analytics ve Meta"),("e-ticaret-seo.html","E-ticaret SEO","Google'da ürünlerinizi bulun")]),
# ---------------------------------------------------------------- SEO
dict(dosya="e-ticaret-seo.html", kisa="E-ticaret SEO",
 title="E-ticaret SEO: Ürün Sayfası, Google ve Fiyat Karşılaştırma | OnlineKaydet",
 desc="Her ürün için başlık, meta açıklama ve adres; Google'da nasıl görüneceğinin önizlemesi. Ürün sayfalarında yapısal veri, site haritası, Akakçe, Cimri ve Meta ürün beslemesi.",
 h1="Ürünleriniz Google'da ve fiyat sitelerinde bulunsun",
 giris="Ürün kartındaki arama motoru bölümü Google'da nasıl görüneceğinizi önceden gösterir. Ürün sayfaları yapısal veriyle yayınlanır; Akakçe, Cimri ve Meta beslemeleri ürünlerinizi başka kanallara taşır.",
 ozet=[("Google önizlemesi","Başlık ve açıklama yazarken sonucu görün"),("Kendiliğinden dolan alanlar","Boş bıraktığınız SEO alanları üründen doldurulur"),("Yapısal veri","Ürün sayfalarında fiyat, stok ve görsel bilgisi"),("Ürün beslemesi","Akakçe, Cimri ve Meta katalog")],
 bloklar=[
  dict(h="Her ürün için arama motoru bilgisi", yol="Satış › Ürünler › Arama motoru (SEO)", img=(IMG+"f_seo.webp","Ürün kartında kategori, özellikler, kargo ve arama motoru bölümleri",1000,602),
   p=["Ürün kartının arama motoru bölümünde sayfa başlığı, meta açıklama ve sayfa adresi yazılır; yazarken ürünün Google sonucunda nasıl görüneceği hemen altında önizlenir. Boş bıraktığınız alanlar ürün adı ve açıklamasından kendiliğinden doldurulur, böylece hiçbir ürün başlıksız yayınlanmaz.",
      "Ürün kartı doluluk listesi meta açıklamanın, 150 karakterden uzun açıklamanın ve en az üç görselin girilip girilmediğini kontrol eder. Bunlar arama motorunun ürünü anlaması ve tıklanma oranı için en çok işe yarayan alanlardır."],
   l=["Sayfa başlığı, meta açıklama ve adres","Google sonucu önizlemesi","Boş alanlar üründen kendiliğinden dolar","Etiketler site içi arama ve süzgeçlerde kullanılır"]),
  dict(h="Ürün sayfası arama motoruna hazır yayınlanır",
   p=["Mağaza ürün sayfaları; ürün adı, görsel, açıklama, fiyat ve stok durumunu yapısal veri (schema.org Product) olarak taşır. Google bu bilgiyi okuyarak ürününüzü fiyat ve stok bilgisiyle gösterebilir. Kategori ve hizmet sayfalarında sayfa yolu (breadcrumb) verisi de bulunur.",
      "Site haritası panel tarafından oluşturulur. Kendi alan adınızı bağladığınızda Search Console doğrulamasını yapıp site haritasını Google'a bildirmeniz yeterlidir."]),
  dict(h="Fiyat karşılaştırma ve sosyal medya beslemeleri",
   p=["Akakçe ve Cimri için XML ürün beslemesi panelden açılır. Yalnız stoktaki ürünleri göndermeyi, kargo ücretini ve teslim süresini aynı ekrandan belirlersiniz. Besleme adresini ilgili sitenin mağaza paneline bir kez yazmanız yeterlidir; fiyat ve stok değiştikçe besleme de değişir.",
      "Meta katalog akışı ürünlerinizi Facebook ve Instagram mağazasına taşır. Ürün kartındaki Google ürün kategorisi alanı bu beslemelerde ürününüzün doğru kategoride listelenmesini sağlar."],
   l=["Akakçe ve Cimri XML beslemesi","Yalnız stoktaki ürünler seçeneği","Kargo ücreti ve teslim süresi","Meta (Facebook, Instagram) katalog akışı"]),
 ],
 sss=[("SEO alanlarını doldurmazsam ne olur?","Boş alanlar ürün adı ve açıklamasından kendiliğinden doldurulur. Elle yazdığınız başlık ve açıklama genellikle daha iyi tıklanır."),
      ("Google'da ilk sıraya çıkmayı garanti ediyor musunuz?","Hayır. Sıralamayı Google belirler. Biz sayfaların teknik olarak doğru, hızlı ve okunabilir yayınlanmasını sağlarız; içerik ve rekabet sonucu etkiler."),
      ("Akakçe'de listelenmek için ne gerekir?","Akakçe ve Cimri'de satıcı hesabı açmanız, ardından panelde oluşan besleme adresini o hesaba eklemeniz gerekir.")],
 ilgili=[("urun-aciklamasi-nasil-yazilir.html","Ürün açıklaması rehberi","Hem müşteriye hem Google'a yazın"),("urun-yonetimi.html","Ürün yönetimi","Ürün kartı ve doluluk listesi"),("olcum-reklam-entegrasyonu.html","Ölçüm ve reklam","Analytics ve Meta"),("e-ticaret-pazarlama-araclari.html","Pazarlama araçları","Müşteriyi geri getirin")]),
# ---------------------------------------------------------------- GEÇİŞ
dict(dosya="e-ticaret-altyapi-gecisi.html", kisa="Altyapı geçişi",
 title="E-ticaret Altyapı Geçişi: Ürünlerinizi Taşıyın | OnlineKaydet",
 desc="Başka bir e-ticaret altyapısından ya da tedarikçinizden ürünlerinizi taşıyın: Excel/CSV ile 5.000 satır, tedarikçi XML adresi, ürün sayfası bağlantısından ekleme. Alan adı ve pazaryeri bağlantısı adım adım.",
 h1="Ürünlerinizi taşıyın, satışı durdurmadan geçin",
 giris="Ürün listenizi Excel ile yükleyin, tedarikçi XML adresinizi bağlayın ya da tek bir ürünü sayfa bağlantısından ekleyin. Alan adınızı ve pazaryeri hesaplarınızı bağlarken yanınızdayız.",
 ozet=[("Excel / CSV","Tek seferde 5.000 satır"),("Tedarikçi XML","Fiyat ve stok kendiliğinden güncellenir"),("Bağlantıdan ekle","Ürün sayfası adresinden ad, açıklama, görsel"),("Kurulum desteği","Alan adı ve pazaryeri bağlantısında yardım")],
 bloklar=[
  dict(h="Excel veya CSV ile toplu yükleme", yol="Satış › Ürünler › Excel'den yükle", img=(IMG+"u_excel.webp","Excel ve CSV ile ürün yükleme penceresi",720,247),
   p=["Önce şablonu indirip doldurabilir ya da kendi dosyanızı seçebilirsiniz. Sütunlar bir sonraki adımda eşleştirilir; eski altyapınızdan aldığınız dosyanın sütun adları bizimkilerle aynı olmak zorunda değildir. Aynı ana stok kodunu taşıyan satırlar tek ürünün renk ve beden seçenekleri olarak birleşir.",
      "Bir dosyada en çok 5.000 satır yüklenir; daha büyük kataloglar birkaç dosyaya bölünür. Yüklemeden sonra ürün listesindeki \"kanala gönderilmemiş\" ve ürün kartı doluluk listesi eksik bilgileri gösterir."],
   l=[".xlsx ve .csv dosyası","Sütun eşleştirme","Seçenekler ana stok koduyla birleşir","Ürün listesi Excel'e de aktarılır"]),
  dict(h="Tedarikçi XML adresiyle sürekli güncel katalog",
   p=["Tedarikçiniz ya da toptancınız ürünlerini XML adresiyle paylaşıyorsa bu adresi panele bağlarsınız. Ürün, fiyat, stok, açıklama ve görseller içeri alınır; tedarikçide değişen fiyat ve stok sizin mağazanızda da güncellenir.",
      "Adım adım anlatım <a href=\"/bilgi-xml-ile-urun-aktarma.html\">XML ile ürün aktarma</a> rehberinde."]),
  dict(h="Bağlantıdan ürün ekleme", yol="Satış › Ürünler › Bağlantıdan ürün ekle", img=(IMG+"u_hizli.webp","Bağlantıdan ürün ekle penceresi",520,229),
   p=["Tek bir ürünü hızlıca eklemek için ürün sayfasının bağlantısını yapıştırırsınız; ad, açıklama, görsel ve fiyat sayfadan okunup yeni ürün kartına doldurulur. Kartı gözden geçirip kaydedersiniz.",
      "Bu yöntem kendi eski sitenizdeki ya da satış izniniz olan tedarikçinin sayfasındaki ürünler içindir. Başka bir satıcının görsel ve metinlerini izinsiz kullanmak telif hakkı sorunu doğurur; kendi fotoğraflarınızı ve açıklamanızı kullanmanız hem güvenli hem de arama motoru için daha değerlidir."]),
  dict(h="Geçiş sırası",
   p=["Önce ürünleri yükleyin ve sitenizi alan adınızı bağlamadan önizleyin. Ardından ödeme ve kargo bağlantılarını yapıp bir deneme siparişi verin. Her şey çalışıyorsa alan adınızın DNS kaydını değiştirin; panel gereken adımları ekranda gösterir. Pazaryeri hesaplarınızı en son bağlayın, böylece stok tek yerden yönetilmeye başlar.",
      "Eski müşteri ve servis kayıtlarınız için dosyanızı kurulum görüşmesinde birlikte değerlendiririz. Deneme süresi bitince paket seçmezseniz hesabınız silinmez; verileriniz size aittir."],
   l=["1. Ürünleri yükleyin, siteyi önizleyin","2. Ödeme ve kargoyu bağlayın, deneme siparişi verin","3. Alan adınızı bağlayın","4. Pazaryeri hesaplarınızı bağlayın"]),
 ],
 sss=[("Eski sitemdeki ürün adresleri değişirse Google sıralamam düşer mi?","Adres yapısı değişen sayfalar için eski adresleri yenilerine yönlendirmek gerekir. Geçiş görüşmesinde eski adres listenizi birlikte inceleriz."),
      ("Ürün görsellerim de taşınır mı?","Excel dosyasındaki görsel bağlantıları ve XML beslemesindeki görseller içeri alınır. Görseller erişilebilir bir adreste olmalıdır."),
      ("Geçiş ücretli mi?","Ürün aktarma araçları pakete dahildir; kurulum sırasında yardımcı oluruz.")],
 ilgili=[("urun-yonetimi.html","Ürün yönetimi","Aktarılan ürünleri düzenleyin"),("bilgi-xml-ile-urun-aktarma.html","XML ile ürün aktarma","Adım adım rehber"),("bilgi-urun-ekleme.html","Ürün ekleme rehberi","İlk ürününüzü girin"),("pazaryeri-entegrasyonu.html","Pazaryeri entegrasyonu","Hesaplarınızı bağlayın")]),
# ---------------------------------------------------------------- B2B
dict(dosya="b2b-bayi-siparis-sistemi.html", kisa="Bayi (B2B) sipariş",
 title="B2B Bayi Sipariş Sistemi: Toptan Fiyat, Cari Limit | OnlineKaydet",
 desc="Bayileriniz kendi mağazanızdan toptan fiyatla sipariş verir. Bayi grupları, iskonto, asgari sipariş tutarı, bayiye özel fiyat listesi, cari ve vadeli ödeme limiti.",
 h1="Bayiniz kendi fiyatını görür, carisinden sipariş verir",
 giris="Perakende müşteriniz ve bayiniz aynı mağazada alışveriş yapar; bayi giriş yaptığında kendi toptan fiyatını görür. Cari limitini aşan sipariş kendiliğinden durdurulur.",
 ozet=[("Bayi grupları","İskonto ve asgari sipariş tutarı"),("Özel fiyat listesi","Toptan fiyat yalnız bayiye görünür"),("Cari ve vade","Kredi limitine kadar vadeli alışveriş"),("Başvuru ve onay","Bayi mağazadan başvurur, siz onaylarsınız")],
 bloklar=[
  dict(h="Gruplar, iskonto ve asgari sipariş",
   p=["Bayilerinizi gruplara ayırırsınız: örneğin bölge bayisi, alt bayi, kurumsal müşteri. Her grubun kendi iskonto oranı ve asgari sipariş tutarı olur. Asgari tutarın altındaki bayi sepeti ödemeye geçemez ve bayiye kalan tutar söylenir.",
      "Grup iskontosu yetmediği ürünlerde gruba özel toptan fiyat listesi girersiniz. Bu fiyatlar yalnız sipariş anında, giriş yapmış bayi için hesaplanır; ürün sayfasına, pazaryeri gönderimine ya da herkese açık beslemelere yazılmaz. Toptan fiyatınızın pazaryerine ya da rakibe sızma ihtimali yoktur."],
   l=["Grup başına iskonto oranı","Grup başına asgari sipariş tutarı","Gruba özel toptan fiyat listesi","Toptan fiyat yalnız giriş yapmış bayiye"]),
  dict(h="Cari hesap ve vadeli alışveriş",
   p=["Bayiye kredi limiti tanımladığınızda ödeme adımında cari (vadeli) seçeneği açılır. Sipariş verildiğinde tutar bayinin carisine borç olarak yazılır. Güncel borç ile yeni siparişin toplamı limiti aşıyorsa sipariş alınmaz ve bayiye kullanılabilir limiti gösterilir.",
      "Bayiden gelen ödemeleri cari hareketlerine alacak olarak işlersiniz. Cari ödemeli bir sipariş iptal ya da iade edildiğinde alacak satırı kendiliğinden yazılır; borç bir kez kapanır, ikinci kez düşmez."],
   l=["Bayi başına kredi limiti","Siparişte otomatik borç kaydı","Limit aşımında sipariş durur","İptal ve iadede otomatik alacak","Cari hareket ve bakiye"]),
  dict(h="Başvuru, onay ve engelleme",
   p=["Bayi olmak isteyen firma mağazanızdaki başvuru formunu doldurur. Başvuru panelde beklemede görünür; onayladığınızda firmanın mağaza hesabı bayi hesabına dönüşür ve grubunu siz seçersiniz. Ödemesini aksatan ya da çalışmayı bıraktığınız bayiyi engelleyebilirsiniz.",
      "Bayi siparişleri diğer siparişlerle aynı listede, bayi adıyla görünür; kargo, fatura ve iade işlemleri aynıdır."]),
 ],
 sss=[("Bayi ile perakende müşteri aynı siteyi mi kullanır?","Evet. Bayi giriş yaptığında toptan fiyatları görür; giriş yapmamış ziyaretçi perakende fiyatı görür."),
      ("B2B hangi pakette?","Bayi (B2B) özellikleri e-ticaretle birlikte Kurumsal pakettedir."),
      ("Bayim kart ile de ödeyebilir mi?","Evet. Cari ödeme ek bir seçenektir; kart, havale ve kapıda ödeme bayi için de açıktır.")],
 ilgili=[("siparis-yonetimi.html","Sipariş yönetimi","Bayi siparişleri aynı listede"),("muhasebe-ve-stok.html","Muhasebe ve stok","Cari ve kasa"),("bayilik.html","OnlineKaydet bayiliği","Bizim bayimiz olun"),("muhasebe-erp-entegrasyonu.html","ERP entegrasyonu","Logo, Mikro ve diğerleri")]),
]

REHBER = dict(dosya="urun-aciklamasi-nasil-yazilir.html", kisa="Ürün açıklaması nasıl yazılır",
 title="Ürün Açıklaması Nasıl Yazılır? Satan Açıklama Rehberi | OnlineKaydet",
 desc="Ürün açıklaması nasıl yazılır: ürün adı, kısa açıklama, uzun açıklama, özellikler ve SEO için örnek yapı. Pazaryeri kurallarına uygun, müşteriyi ikna eden açıklama.",
 h1="Ürün açıklaması nasıl yazılır?",
 giris="İyi bir ürün açıklaması müşterinin sorusunu sormadan cevaplar ve Google'ın ürünü anlamasını sağlar. Ürün adından özelliklere kadar her alanı nasıl dolduracağınızı örnekle anlatıyoruz.",
 ozet=[("Ürün adı","Marka, model, ayırt edici özellik; 100 karakteri geçmeyin"),("Kısa açıklama","Tek cümlede en önemli fayda"),("Uzun açıklama","150 karakterden uzun; kullanım, ölçü, içerik, garanti"),("Özellikler","Renk, ölçü, güç gibi bilgileri ayrı alanlara")],
 bloklar=[
  dict(h="1. Ürün adı: aranan kelimeyle başlayın",
   p=["Müşteri ürünü nasıl arıyorsa ad da öyle başlamalı: marka, model, ürün türü ve ayırt edici özellik. \"Vaillant ecoTEC Pure 24 kW kombi sirkülasyon pompası\" hem aramada bulunur hem de müşteriye ne aldığını söyler. \"Pompa\" ya da \"Süper fırsat ürünü\" ise ikisini de yapmaz.",
      "Büyük harfle yazılmış adlar, ünlemler ve \"en ucuz\", \"orijinal\" gibi ifadeler pazaryerlerinde reddedilebilir. Ürün adını 100 karakterin altında tutun; panel karakter sayısını yazarken gösterir."],
   l=["Marka + model + ürün türü + ayırt edici özellik","Büyük harf ve ünlemden kaçının","100 karakterin altında"]),
  dict(h="2. Kısa açıklama: tek cümle, tek fayda",
   p=["Kısa açıklama ürün adının altında ve listelerde görünür. Ürünün en önemli faydasını tek cümlede söyleyin: \"Sessiz çalışan, A sınıfı enerji verimliliğine sahip yedek pompa; montaj sonrası 2 yıl garantili.\" Özellik listesini buraya değil, aşağıya yazın."]),
  dict(h="3. Uzun açıklama: müşterinin soracağı her şey", yol="Satış › Ürünler › Genel bilgiler", img=(IMG+"f_kanal.webp","Ürün kartı: ürün adı, kısa açıklama ve ürün açıklaması alanları",1000,602),
   p=["Uzun açıklamada şu sırayı izleyin: ne işe yarar, kimin için uygundur, ölçüler ve teknik bilgiler, kutu içeriği, kullanım ve bakım, garanti ve iade koşulu. Her birini kısa paragraflar ya da maddelerle yazın; telefon ekranında uzun bir metin bloğu okunmaz.",
      "Panel 150 karakterden kısa açıklamayı eksik sayar. Bu bir alt sınırdır; satan açıklamalar çoğunlukla birkaç yüz kelimedir. <b>Açıklama için yazı öner</b> düğmesi ürün bilgilerinden bir taslak hazırlar; taslağı kendi bilginizle düzeltip onaylarsınız, siz onaylamadan hiçbir şey değişmez.",
      "Başka bir satıcının açıklamasını kopyalamayın. Kopya metin hem telif hakkı sorunu doğurur hem de Google aynı metni taşıyan sayfalardan yalnız birini öne çıkarır. Kendi deneyiminizi, montaj ya da kullanım ipuçlarınızı eklemek sizi rakipten ayırır."],
   l=["Ne işe yarar, kimin için","Ölçü ve teknik bilgi","Kutu içeriği","Kullanım ve bakım","Garanti ve iade koşulu"]),
  dict(h="4. Özellikler ve görseller",
   p=["Renk, ölçü, güç, malzeme, garanti süresi gibi bilgileri açıklamanın içine gömmek yerine ürün özellikleri alanına tek tek girin. Bu bilgiler ürün sayfasındaki özellikler sekmesinde tablo olarak görünür, süzgeçlerde kullanılır ve pazaryerine nitelik olarak gider.",
      "En az üç görsel kullanın: ürünün önden görünüşü, ayrıntı ya da etiket, kullanımda ya da ölçü veren bir fotoğraf. Görseller sizin çektiğiniz ya da marka tarafından kullanım izni verilmiş fotoğraflar olmalıdır."]),
  dict(h="5. Arama motoru alanları",
   p=["Sayfa başlığını ürün adına yakın tutun, sonuna markanızı ekleyin. Meta açıklamada kısa açıklamayı ve bir güven unsurunu (aynı gün kargo, 2 yıl garanti gibi) yazın; 150-160 karakteri geçmeyin. Panel yazdığınız metnin Google'da nasıl görüneceğini önizler.",
      "Ayrıntılar <a href=\"/e-ticaret-seo.html\">e-ticaret SEO</a> sayfasında."]),
 ],
 sss_h="Ürün açıklaması hakkında sık sorulanlar",
 sss=[("Ürün açıklaması kaç kelime olmalı?","Kesin bir sayı yok. Panel 150 karakteri alt sınır sayar; müşterinin soracağı soruları cevaplayan, birkaç paragraflık açıklamalar genellikle daha iyi sonuç verir."),
      ("Üreticinin açıklamasını kullanabilir miyim?","Üretici size kullanım izni verdiyse kullanabilirsiniz; yine de kendi bilginizi eklemeniz, aynı metni kullanan diğer satıcılardan ayrışmanızı sağlar."),
      ("Pazaryeri için ayrı açıklama yazmalı mıyım?","Gerekmez. Ürün kartındaki açıklama pazaryerine de gider; pazaryerinin yasak kelime ve görsel kurallarına uymanız yeterlidir.")],
 ilgili=[("urun-yonetimi.html","Ürün yönetimi","Ürün kartı ve doluluk listesi"),("e-ticaret-seo.html","E-ticaret SEO","Google önizlemesi ve beslemeler"),("bilgi-urun-ekleme.html","Ürün ekleme rehberi","İlk ürününüzü girin"),("trendyolda-satis-yapmak.html","Trendyol'da satış","Pazaryerine başlarken")])

if __name__ == "__main__":
    for d in SAYFALAR + [REHBER]:
        print(sayfa(d))
