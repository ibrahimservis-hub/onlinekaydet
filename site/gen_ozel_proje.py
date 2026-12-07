# -*- coding: utf-8 -*-
"""Özel projeler ve otomasyonlar: sayfa + ana sayfa bölümü. Çalıştırma: python3 gen_ozel_proje.py (tekrar çalıştırılabilir).
Menü ve alt bilgi bağlantıları v9/ust_w.py ve v9/footer_kol.py'de; site haritası tools/sitemap_uret.py ile üretilir."""
import html, pathlib, re
import gen_eticaret_ozellik as G

E = html.escape
KOK = pathlib.Path(__file__).parent
IM = "/v9/img/nx/"
VD = "/v9/img/vid/"

PROJE = [
 ("Pazaryeri ve ERP bağlantısı", "Trendyol, Hepsiburada, n11, Etsy veya kullandığınız ERP ile sipariş, stok ve fiyat akışı; hazır bağlantısı olmayan sistem için özel bağlayıcı."),
 ("e-Fatura ve muhasebe aktarımı", "Sipariş kesildiği anda faturanın oluşması, muhasebe programına satır satır aktarılması ve kargo etiketinin hazırlanması."),
 ("WhatsApp ile sipariş ve sorgu", "Müşterinin yazdığı soruyu kendi ürün ve fiyat listenizden yanıtlayan, sipariş ve randevu alan, size bildirim düşüren akış."),
 ("Özel rapor ve yönetim panelleri", "Birden çok kaynaktan gelen veriyi tek ekranda toplayan, kendi ölçütlerinize göre ciro, kâr ve stok raporu veren paneller."),
 ("Fiyat ve stok takibi", "Rakip ve tedarikçi sayfalarındaki fiyat ve stok değişimini düzenli okuyup size uyarı veya otomatik fiyat önerisi gönderen işler."),
 ("Bayi ve B2B portalı", "Bayilerinizin kendi fiyat listesiyle giriş yapıp sipariş verdiği, cari bakiyesini gördüğü ayrı bir portal."),
 ("Yapay zekâ destekli işler", "Ürün açıklaması yazımı, gelen e-posta ve formların sınıflandırılması, faturadan veri okuma gibi tekrar eden ofis işleri."),
 ("Mobil uygulama", "Saha ekibi, kurye veya müşteri için telefonda çalışan, panelinizle aynı veriyi kullanan özel uygulama."),
 ("Zamanlanmış ve tetiklenen işler", "Belirli saatte ya da bir olay olunca çalışan hatırlatma, yedekleme, rapor gönderme ve veri temizleme işleri."),
]

def kart(i, t, p):
    return '<li><span>%02d</span><h3>%s</h3><p>%s</p></li>' % (i, E(t), E(p))

LISTE = '<ol class="op-l">%s</ol>' % "".join(kart(i + 1, t, p) for i, (t, p) in enumerate(PROJE))

VIDEO = ('<h2>Bir akışın nasıl çalıştığını görün</h2><p>Sipariş, stok ve hatırlatma gibi işler elle değil, bir kez kurulan kurala göre çalışır. Aşağıdaki kayıtlar panelin kendi ekranlarından alınmıştır.</p>'
 '<div class="op-v"><div><video muted loop playsinline autoplay preload="metadata" poster="%snx/poster-otomasyon.jpg" aria-label="Otomasyon akışı"><source src="%snx-otomasyon.mp4" type="video/mp4"></video></div>'
 '<div><video muted loop playsinline autoplay preload="metadata" poster="%snx/poster-entegrasyon.jpg" aria-label="Pazaryeri ve ERP bağlantısı"><source src="%snx-entegrasyon.mp4" type="video/mp4"></video></div></div>') % ("/v9/img/", VD, "/v9/img/", VD)

def foto(src, alt):
    return '<img src="%s%s" width="1600" height="900" loading="lazy" decoding="async" alt="%s">' % (IM, src, E(alt))

GORSEL = ('<h2>Sunucu, akış ve panel: hepsi aynı çatı altında</h2><p>Özel iş, ayrı bir sistem olarak kalmaz. OnlineKaydet panelinin yanında çalışır; çıktısı ve hata kaydı panelinizde görünür.</p>'
 '<div class="op-g"><figure>%s</figure><figure>%s</figure><figure>%s</figure></div>') % (
 foto("akis-cekirdek.webp", "Veri akışlarının tek çekirdekte birleşmesi"), foto("panel-radar.webp", "Özel rapor ve yönetim paneli"), foto("ofis-gece.webp", "Ekip bir otomasyon raporunu inceliyor"))

SAY = dict(dosya="ozel-projeler-ve-otomasyon.html", kisa="Özel projeler ve otomasyon",
 title="Özel Projeler ve Otomasyon: Entegrasyon, Rapor, Bot, Portal | OnlineKaydet",
 desc="Pazaryeri ve ERP bağlantısı, e-fatura aktarımı, WhatsApp botu, özel rapor paneli, bayi portalı ve zamanlanmış işler. İhtiyacınızı yazın, kapsamı birlikte belirleyelim.",
 h1="Özel projeler ve otomasyonlar",
 giris="Hazır panelin karşılamadığı bir işiniz mi var? Bağlantı, rapor, bot, portal ya da zamanlanmış iş: ihtiyacı dinler, kapsamı yazılı çıkarır, panelinizin yanında çalışacak şekilde kurarız.",
 ust=("Çözümler", "/cozumler.html"), act=("#kayit", "İhtiyacınızı yazın", "/fiyatlar.html", "Hazır paketler"),
 kayit_h="İhtiyacınızı yazın, kapsamı birlikte çıkaralım", kayit_p="Formda işinizi kısaca anlatın. Size dönüp kapsamı, süreyi ve fiyatı yazılı olarak bildirelim.",
 ozet=[("Önce kapsam","Fiyat ve süre, iş yazılı tanımlandıktan sonra"),("Panelle uyumlu","Çıktı ve hata kaydı panelinizde"),("Kaynak kodu sizin","Teslimde belge ve devir"),("Küçük başlangıç","Tek bir akışla başlayıp büyütebilirsiniz")],
 bloklar=[dict(html='<h2>Neler yapabiliriz?</h2><p>Aşağıdakiler en sık gelen işlerdir. Listede olmayan bir ihtiyacınız varsa da yazın; çoğu iş bu parçaların birleşimidir.</p>' + LISTE),
  dict(html=VIDEO),
  dict(h="Nasıl çalışırız?", p=["İşi üç adımda ilerletiriz; her adımın çıktısını sizinle paylaşırız, belirsiz bir şey üzerinde kod yazmayız."],
       l=["Dinleriz: elle yaptığınız işi, kullandığınız programları ve beklediğiniz sonucu yazıya döker, size onaylatırız.",
          "Küçük bir sürümle başlarız: en değerli akışı önce kurar, gerçek verinizle denetir, sonra genişletiriz.",
          "Teslim ve izleme: akış çalışırken hata ve sonuçlar panelinizde görünür; değişiklik istediğinizde aynı yerden devam ederiz."]),
  dict(html=GORSEL),
  dict(h="Kimler için uygun?", p=["Aynı işi her gün elle tekrar eden, ama bunun için bir yazılım ekibi tutmak istemeyen işletmeler için. Örneğin pazaryerinden siparişi tek tek muhasebeye giren bir mağaza, bayilerine telefonla fiyat listesi gönderen bir toptancı ya da sahadaki ekibini kâğıtla yöneten bir servis firması."],
       l=["Mağaza ve pazaryeri satıcıları","Toptancı ve üreticiler","Servis, bakım ve saha ekipleri","Birden çok şubesi olan işletmeler"])],
 sss=[("Özel proje ne kadar sürer ve ne kadara mal olur?","İşin kapsamına bağlıdır; bu yüzden önce ihtiyacı yazılı tanımlarız. Tek bir bağlantı ya da rapor gibi küçük işler kısa sürer. Kapsam netleşince süre ve fiyatı yazılı veririz; bu sayfada rakam vermiyoruz."),
      ("Hazır panelle birlikte mi çalışır?","Evet. Özel akış OnlineKaydet panelinizin yanında çalışır; sipariş, stok ve müşteri verisini oradan okur ya da oraya yazar. Sonuçlar ve hatalar panelde görünür."),
      ("Kaynak kod bana mı ait olur?","Teslimde kapsamda yazılan özel kod ve belge size devredilir; devir koşullarını sözleşmede netleştiririz. Kendi panelimizin ve ortak bileşenlerin kodu bu devrin dışındadır."),
      ("Kullandığım programın bağlantısı (API) yoksa ne olur?","Önce yetkili yolları ararız: dosya dışa aktarma, veri tabanı erişimi veya programın kendi bağlantı seçenekleri. Hiçbiri yoksa bunu baştan açıkça söyler, işin yapılabilirliğini kapsam aşamasında yazarız."),
      ("Yapay zekâ kullanımı zorunlu mu?","Hayır. Çoğu iş kural tabanlıdır. Yapay zekâyı yalnız metin yazımı ve belge okuma gibi gerçekten işe yaradığı yerde öneririz.")],
 ilgili=[("cozumler.html","Tüm çözümler","İşinize göre hazır çözümler"),("pazaryeri-entegrasyonu.html","Pazaryeri entegrasyonu","Siparişler tek panelde"),("altyapi-ve-teknoloji.html","Altyapı ve teknoloji","Sunucu, yedek, güvenlik"),("fiyatlar.html","Paketler ve fiyatlar","İlk 6 ay ücretsiz")])

CSS = """.op-l{list-style:none;margin:28px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;border-top:1px solid #dfe3ec;border-left:1px solid #dfe3ec}
.op-l li{padding:26px 24px 28px;border-right:1px solid #dfe3ec;border-bottom:1px solid #dfe3ec;background:#fff}
.op-l span{font:600 13px/1 var(--fd,inherit);color:var(--p-7d4a78,#7d4a78)}.op-l h3{margin:14px 0 8px;font-size:19px;line-height:1.25}.op-l p{margin:0;color:#4a5160;font-size:15.5px;line-height:1.55}
.op-v{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:24px}.op-v>div{border:1px solid #dfe3ec;overflow:hidden;background:#101c33}.op-v video{display:block;width:100%;aspect-ratio:736/400;object-fit:cover}
.op-g{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:16px;margin-top:24px}.op-g figure{margin:0;overflow:hidden;background:#101c33}.op-g img{display:block;width:100%;height:100%;object-fit:cover;aspect-ratio:4/3;transition:transform .5s}.op-g figure:hover img{transform:scale(1.03)}
.op-sec{background:#f6f7fb}.op-top{display:grid;grid-template-columns:1.15fr 1fr;gap:40px;align-items:center}.op-top video{display:block;width:100%;aspect-ratio:736/400;object-fit:cover;background:#101c33}
.op-top ul{list-style:none;margin:18px 0 22px;padding:0}.op-top li{padding:12px 0;border-top:1px solid #dfe3ec;font-size:16px}.op-top li b{display:block}.op-top li span{color:#4a5160;font-size:14.5px}
.op-bt{display:inline-block;padding:13px 22px;background:var(--p-7d4a78,#7d4a78);color:#fff;font-weight:600;text-decoration:none;border-radius:6px}.op-bt:hover{filter:brightness(1.08)}
.op-3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:34px}.op-3 a{display:block;background:#fff;border:1px solid #dfe3ec;color:inherit;text-decoration:none;transition:transform .2s}.op-3 a:hover{transform:translateY(-2px)}
.op-3 img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover}.op-3 b{display:block;padding:16px 18px 4px;font-size:17px}.op-3 span{display:block;padding:0 18px 18px;color:#4a5160;font-size:14.5px}
@media(max-width:900px){.op-l{grid-template-columns:1fr}.op-v,.op-g,.op-top,.op-3{grid-template-columns:1fr}.op-top{gap:24px}}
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
        s = s.replace("</head>", '<link rel="stylesheet" href="/v9/ozel-proje.css?v=2"></head>', 1)
    p.write_text(s, encoding="utf-8")
    ip = KOK / "index.html"; t = ip.read_text(encoding="utf-8")
    t = re.sub(r'<section class="z-sec op-sec" id="ozel-projeler" data-ozel>.*?</section>', "", t, flags=re.S)
    anchor = '<section class="z-sec"><div class="z-o"><h2 class="z-h2">Dört paket'
    assert anchor in t
    t = t.replace(anchor, HOME + anchor, 1)
    if "ozel-proje.css" not in t:
        t = t.replace("</head>", '<link rel="stylesheet" href="/v9/ozel-proje.css?v=2"></head>', 1)
    ip.write_text(t, encoding="utf-8")

if __name__ == "__main__":
    uygula(); print("tamam")
