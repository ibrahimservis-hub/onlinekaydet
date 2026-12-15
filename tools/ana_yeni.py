#!/usr/bin/env python3
"""Ana sayfayı (site/index.html) yeni düzende yeniden kurar.

Başlık, meta, SSS ld+json, üst menü, tema vitrini bloğu
(<!--tema-vitrin--> ... <!--/tema-vitrin-->, build_anasayfa_temalar.py üretir)
ve </main> sonrasındaki alt bilgi ile mobil alt çubuk olduğu gibi korunur.
Görünüş: site/v9/ana-yeni.css. Tekrar çalıştırmak güvenlidir.
"""
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ana_canli as C  # noqa: E402
INDEX = KOK / "site" / "index.html"
CSS_V = "13"

def px(i, w=1000):
    return "https://images.pexels.com/photos/%s/pexels-photo-%s.jpeg?auto=compress&cs=tinysrgb&w=%d" % (i, i, w)

OK = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h9M8.5 4.5 12 8l-3.5 3.5" fill="none" stroke="currentColor" stroke-width="1.7"/></svg>'

SAHNE = [
    # anahtar, sekme, foto id, foto alt, panel, panel etiketi, panel alt, tema, tema adı, alt yazı
    ("kuafor", "Kuaför", 5368632, "Kuaförde saç kesimi yapan usta",
     "panel-k-takvim", "randevu takvimi", "Panelde iki uzmanın günlük randevu takvimi",
     "n13-lux-kuafor", "Makas Kuaför",
     "Uzmanların günü yan yana. Sitedeki randevu formu aynı takvime yazar."),
    ("klima", "Klima servisi", 7347538, "Klima bakımı yapan servis ustası",
     "panel-k-kasa", "kasa", "Panelde kasa ekranı: giren, çıkan ve elde kalan tutar",
     "10-klima-buz", "Buz Klima",
     "Servis fişinden alınan ödeme kasaya ayrı satır olarak yazılır."),
    ("eticaret", "E-ticaret", 7857532, "Sipariş paketini hazırlayan e-ticaret çalışanı",
     "panel-d-siparis", "siparişler", "Panelde sipariş listesi",
     "n31-neon-eticaret", "Sinyal Teknoloji",
     "Siteden ve pazaryerinden gelen siparişler tek listede."),
    ("dis", "Diş kliniği", 6627325, "Diş kliniğinde muayene",
     "panel-k-takvim", "hasta randevuları", "Panelde hekimlerin günlük randevu takvimi",
     "n79-lux-dis-klinigi", "Beyaz Gülüş Diş",
     "Hekim takvimi, hasta kaydı ve hatırlatma mesajı aynı yerde."),
    ("lokanta", "Lokanta", 3769740, "Lokanta mutfağında yemek hazırlayan aşçı",
     "panel-lokanta-siparis", "masa ve paket siparişi", "Panelde lokanta sipariş ekranı",
     "n109-cine-lokanta", "Sofra Lokanta",
     "Masa, paket ve yemek platformu siparişleri aynı ekrana düşer."),
]

GUN = [
    ("09:00", "Günün randevularına bakarsınız",
     "Her uzmanın günü yan yana görünür. Boş saate dokunup randevu açar, müşteriye hatırlatma gönderirsiniz.",
     "panel-k-takvim", "randevu takvimi", "Panelde iki uzmanın günlük randevu takvimi"),
    ("11:30", "Siteden gelen sipariş panele düşer",
     "Sitenizdeki sipariş ve formlar ayrı bir yere değil, doğrudan bu listeye kayıt olarak gelir.",
     "panel-d-siparis", "siparişler", "Panelde sipariş listesi"),
    ("13:00", "Pazaryeri siparişlerini aynı listede görürsünüz",
     "Trendyol, Hepsiburada ve N11 siparişleri buraya gelir. Satış oldukça stok her kanalda düşer.",
     "panel-d-pazaryeri", "pazaryeri", "Panelde pazaryeri bağlantıları ekranı"),
    ("15:30", "Sitenizdeki bir yazıyı değiştirirsiniz",
     "Bölümleri, yazıları ve resimleri panelden düzenler, yayına almadan önce telefonda nasıl göründüğüne bakarsınız.",
     "panel-d-site", "web sitesi", "Panelde web sitesi düzenleme ekranı ve sitenin önizlemesi"),
    ("19:00", "Günü kapatırsınız",
     "Nakit, kart ve havale dağılımı ile elde kalan tutar tek ekranda. İsterseniz Excel olarak alırsınız.",
     "panel-k-kasa", "kasa", "Panelde kasa ekranı: giren, çıkan ve elde kalan tutar"),
]

SEKTOR = [
    ("kuafor", 5368632, "Kuaförde saç kesimi yapan usta", "Kuaför", "Randevu, uzman takvimi ve kasa"),
    ("klima", 7347538, "Klima bakımı yapan servis ustası", "Klima servisi", "Montaj, bakım ve imzalı servis fişi"),
    ("oto-servis", 8985971, "Araç bakımı yapan oto servis ustası", "Oto servis", "Araç kaydı, takvim ve kasa"),
    ("dis-klinigi", 6627325, "Diş kliniğinde muayene", "Diş kliniği", "Randevu kaydı, takvim ve kasa"),
    ("eticaret", 7857532, "Sipariş paketini hazırlayan e-ticaret çalışanı", "E-ticaret", "Site, pazaryeri siparişi ve stok"),
    ("lokanta", 3769740, "Lokanta mutfağında yemek hazırlayan aşçı", "Lokanta", "Sipariş, menü ve kasa"),
    ("dil-okulu", 6502822, "Dil okulunda ders", "Dil okulu", "Kayıt, ders takvimi ve kasa"),
    ("nakliye", 20706506, "Taşınma için eşya yükleyen nakliye ekibi", "Nakliye", "Çağrı kaydı, takvim ve kasa"),
]

MODUL = [
    ("/web-sitesi.html", "Web sitesi", "Hazır temalar, alan adı, formların panele düşmesi"),
    ("/bilgi-randevu-ve-takvim.html", "Randevu ve takvim", "Uzman takvimi, online randevu, hatırlatma mesajı"),
    ("/servis-takip-programi.html", "Servis kaydı", "Arıza kaydı, usta ataması, imzalı servis fişi"),
    ("/is-takibi.html", "İş takibi", "Kimde hangi iş var, hangisi gecikti"),
    ("/e-ticaret.html", "E-ticaret", "Ürün, sipariş, kargo ve iade"),
    ("/pazaryeri-entegrasyonu.html", "Pazaryeri bağlantısı", "Trendyol, Hepsiburada, N11 ve 26 pazaryeri daha"),
    ("/muhasebe-ve-stok.html", "Kasa, stok ve raporlar", "Gün sonu, cari hesaplar, 17 hazır rapor"),
    ("/e-fatura-e-arsiv-entegrasyonu.html", "e-Fatura ve e-Arşiv", "Siparişten faturayı panelden kesin"),
    ("/sms-whatsapp-eposta-entegrasyonu.html", "SMS, WhatsApp ve e-posta", "Hatırlatma ve bilgilendirme mesajları"),
    ("/bilgi-personel-ve-prim.html", "Personel ve prim", "Yetkiler, çalışma saatleri, prim hesabı"),
]


def sahne_html():
    t = ['<div class="ay-sahne" data-ay-sahne>',
         '<div class="ay-sek-t" role="tablist" aria-label="Sektöre göre örnek">']
    for n, (k, ad, *_r) in enumerate(SAHNE):
        sec = "true" if n == 0 else "false"
        t.append('<button type="button" role="tab" id="ays-t-%s" aria-controls="ays-%s" aria-selected="%s"%s>%s</button>'
                 % (k, k, sec, "" if n == 0 else ' tabindex="-1"', ad))
    t.append('</div>')
    for n, (k, ad, fid, falt, pan, pet, palt, tema, tad, alt) in enumerate(SAHNE):
        ilk = n == 0
        yuk = 'loading="lazy"'  # bu bölüm ilk ekranın altında; öncelik giriş görselinde kalsın
        t.append('<div class="ay-sh" role="tabpanel" id="ays-%s" aria-labelledby="ays-t-%s"%s>' % (k, k, "" if ilk else " hidden"))
        t.append('<img class="ay-sh-f" src="%s" width="1200" height="800" alt="" aria-hidden="true" %s decoding="async">' % (px(fid, 1200), 'loading="lazy"'))
        t.append('<figure class="ay-pen"><div class="ay-pen-bar"><span>onlinekaydet / <b>%s</b></span><span>örnek hesap</span></div>'
                 '<img src="/v9/img/%s.webp" width="1400" height="875" alt="%s" %s decoding="async"></figure>' % (pet, pan, palt, yuk))
        t.append('<figure class="ay-tel"><img src="/v9/img/tema-%s-m.webp" width="390" height="780" alt="%s temasının telefonda görünüşü" %s decoding="async"></figure>' % (tema, tad, yuk))
        t.append('</div>')
    k0 = SAHNE[0]
    t.append('<p class="ay-sh-alt" aria-live="polite"><b>%s</b> · %s Telefondaki site: %s teması.</p>' % (k0[1], k0[9], k0[8]))
    t.append('</div>')
    return "\n".join(t)


TR = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")


def sektorler():
    """site/sektor-*.html dosyalarından (slug, ad) listesi; ad sayfa başlığından alınır."""
    out = []
    for f in sorted((KOK / "site").glob("sektor-*.html")):
        bas = re.search(r"<title>(.*?)</title>", f.read_text(encoding="utf-8")[:20000], re.S)
        if not bas:
            continue
        ad = bas.group(1).split("|")[0].strip()
        kes = [ad.find(a) for a in (" İçin ", " Web Sitesi", " Takip", " Randevu", " Rezervasyon", " Sipariş", " Programı", ":") if a in ad]
        if kes:
            ad = ad[:min(kes)].strip()
        out.append((f.stem[7:], ad))
    out.sort(key=lambda x: x[1].replace("&amp;", "&").translate(TR).lower())
    return out


def secim_html():
    sec = "".join('<option value="%s">%s</option>' % (s, a) for s, a in sektorler())
    return ('<form class="ay-sec" action="/tum-sektorler.html" data-ay-sec>'
            '<label for="ay-sec-s">Hangi işi yapıyorsunuz?</label>'
            '<div class="ay-sec-s"><select id="ay-sec-s" name="s" required>'
            '<option value="">Sektörünüzü seçin</option>' + sec + '</select>'
            '<button class="ay-btn dolu" type="submit">Size göre hazırlanan sayfa</button></div>'
            '<small>Kayıt formları, ekranlar ve site teması seçtiğiniz işe göre gelir. Bilgi istemiyoruz.</small>'
            '</form>')


def arka_html():
    k = SAHNE[0]
    return ('<div class="ay-arka"><img src="%s" width="1600" height="1067" alt="%s" fetchpriority="high" decoding="async">%s</div>'
            % (px(k[2], 1600), k[3], C.video_html()))


def gun_html():
    li, fig = [], []
    for n, (saat, bas, acik, img, et, alt) in enumerate(GUN):
        k = "g%d" % n
        cur = ' aria-current="true"' if n == 0 else ""
        li.append('<li%s data-g="%s"><button type="button"><time>%s</time><b>%s</b><span>%s</span></button>'
                  '<figure class="ay-gun-m"><div class="ay-pen-bar"><span>onlinekaydet / <b>%s</b></span></div>'
                  '<img src="/v9/img/%s.webp" width="1400" height="875" alt="%s" loading="lazy" decoding="async"></figure></li>'
                  % (cur, k, saat, bas, acik, et, img, alt))
        fig.append('<figure id="ay-%s"%s><div class="ay-pen-bar"><span>onlinekaydet / <b>%s</b></span><span>%s</span></div>'
                   '<img src="/v9/img/%s.webp" width="1400" height="875" alt="%s" loading="lazy" decoding="async"></figure>'
                   % (k, "" if n == 0 else " hidden", et, saat, img, alt))
    return ('<section class="ay-bol ay-gun" aria-labelledby="ay-gun-b"><div class="ay-w">\n'
            '<div class="ay-bas"><div><span class="ay-et">Örnek hesaptan</span><h2 id="ay-gun-b" style="margin-top:14px">Bir iş günü, tek panelde.</h2>'
            '<p>Aşağıdakiler örnek hesaptaki gerçek ekranlardır. Aynılarını kendiniz açıp deneyebilirsiniz.</p></div>'
            '<a class="ay-bag" href="/demo.html">Örnek hesabı açın ' + OK + '</a></div>\n'
            '<div class="ay-gun-g" data-ay-gun><ol>\n' + "\n".join(li) + '\n</ol>\n'
            '<div class="ay-gun-ek">\n' + "\n".join(fig) + '\n</div></div>\n</div></section>')


def sektor_html():
    li = []
    for n, (slug, fid, alt, ad, acik) in enumerate(SEKTOR):
        w = 1000 if n == 0 else 600
        vid = C.MOZAIK_VIDEO.get(slug)
        vh = ('<video muted loop playsinline preload="none" aria-hidden="true" tabindex="-1" data-src="%s"></video>' % vid) if vid else ""
        li.append('<li><a href="/sektor-%s.html"><img src="%s" width="%d" height="%d" alt="%s" loading="lazy" decoding="async">%s<b>%s</b><span>%s</span></a></li>'
                  % (slug, px(fid, w), w, w * 2 // 3, alt, vh, ad, acik))
    return ('<section class="ay-bol ay-mozaik" aria-labelledby="ay-sek-b"><div class="ay-w">\n'
            '<div class="ay-bas"><div><span class="ay-et">Sektörler</span><h2 id="ay-sek-b" style="margin-top:14px">Hangi işi yapıyorsunuz?</h2>'
            '<p>Panel, işinizin kendi diliyle açılır. Kuaförde uzman ve hizmet, serviste cihaz ve usta, lokantada masa ve menü görürsünüz.</p></div>'
            '<a class="ay-bag" href="/tum-sektorler.html">78 sektörün tamamı ' + OK + '</a></div>\n'
            '<ul class="ay-sek">\n' + "\n".join(li) + '\n</ul>\n</div></section>')


def modul_html():
    li = []
    for n, (href, ad, acik) in enumerate(MODUL, 1):
        li.append('<li><a href="%s"><i>%s</i><b>%s</b>%s<span>%s</span></a></li>' % (href, C.ikon(C.MODUL_IKON[n - 1]), ad, OK, acik))
    return ('<section class="ay-bol ay-modb" aria-labelledby="ay-mod-b"><div class="ay-w">\n'
            '<div class="ay-bas"><div><span class="ay-et">Panelde neler var</span><h2 id="ay-mod-b" style="margin-top:14px">Bir hesap, on bölüm.</h2>'
            '<p>Hepsi aynı müşteri kaydını kullanır. Bir yerde girdiğiniz bilgi öbür bölümlerde de hazırdır.</p></div>'
            '<a class="ay-bag" href="/entegrasyonlar.html">Tüm entegrasyonlar ' + OK + '</a></div>\n'
            '<ul class="ay-mod">\n' + "\n".join(li) + '\n</ul>\n</div></section>')


def kamp_kart(n, cls):
    ik, bas, alt, zaman = C.BILDIRIM[n]
    return ('<div class="ay-kk %s">%s<div><b>%s</b><span>%s</span></div><time>%s</time></div>'
            % (cls, C.ikon(ik), bas, alt, zaman))


def giris_html():
    sekil = ('<div class="ay-kz" aria-hidden="true">'
             '<i class="h1"></i><i class="h2"></i><i class="h3"></i>'
             '<i class="e1"></i><i class="e2"></i><i class="e3"></i><i class="e4"></i>'
             '<i class="a1"></i><i class="a2"></i><i class="n1"></i><i class="n2"></i></div>')
    return ('<section class="ay-kamp" aria-labelledby="ay-h1">\n' + sekil + '\n'
            '<div class="ay-w ay-kamp-izgara">\n'
            '<div class="ay-kamp-ust">\n'
            '<h1 id="ay-h1">İşinizin kayıtları, siteniz ve kasanız <span class="isa">tek ekranda.</span></h1>\n'
            '<p class="ay-acik">Müşteri kaydından tahsilata kadar her işi aynı yerden yürütün. Sitenizden gelen randevu ve siparişler de bu panele düşer.</p>\n'
            '</div>\n'
            '<div class="ay-kamp-alt">\n'
            '<ul class="ay-tik"><li>İlk 6 ay ücretsiz</li><li>Kurulum ücreti yok</li><li>Kart bilgisi istenmez</li></ul>\n'
            + secim_html() + '\n'
            '<p class="ay-ikinci"><a href="/demo.html">Örnek hesabı açın</a><a href="/fiyatlar.html">Paketleri inceleyin</a></p>\n'
            '</div>\n'
            '<div class="ay-kamp-sahne" aria-hidden="true">'
            '<div class="ay-kamp-disk"></div>'
            '<picture><source media="(max-width:640px)" srcset="/v9/img/giris-kadin-k.webp?v=' + CSS_V + '">'
            '<img class="ay-kamp-kisi" src="/v9/img/giris-kadin.webp?v=' + CSS_V + '" width="982" height="983" alt="" fetchpriority="high" decoding="async"></picture>'
            + C.rozet_html() + kamp_kart(0, "k1") + kamp_kart(2, "k2") + kamp_kart(1, "k3") +
            '</div>\n'
            '</div>\n'
            '<div class="ay-w ay-kamp-olgu"><div class="ay-olgu"><ul>'
            '<li><b data-n="78">78</b><span>sektör için ayrı terimler ve ekranlar</span></li>'
            '<li><b data-n="550">550</b><span>web siteniz için hazır tema</span></li>'
            '<li><b data-n="17">17</b><span>hazır rapor, Excel çıktısıyla</span></li>'
            '<li><b data-n="29">29</b><span>pazaryeri entegrasyonu: 9’u hazır, kalanı hazırlanıyor</span></li>'
            '</ul></div></div>\n</section>\n' + C.serit_html([a for _s, a in sektorler()]) + '\n'
            '<section class="ay-bol ay-ornek" aria-labelledby="ay-ornek-b"><div class="ay-w ay-ornek-g">\n'
            '<div class="ay-bas"><div><span class="ay-et">Sektöre göre</span><h2 id="ay-ornek-b" style="margin-top:14px">Panel ve siteniz, işinize göre.</h2>'
            '<p>Bir sektör seçin: solda panelden bir ekran, sağda o işe hazırlanmış sitenin telefondaki hali.</p>'
            '<ul class="ay-madde">'
            '<li>' + C.ikon("liste") + '<span><b>Formlar işinizin diliyle</b>Kuaförde uzman ve hizmet, serviste cihaz ve usta.</span></li>'
            '<li>' + C.ikon("site") + '<span><b>Site teması işe göre</b>Yazı, resim ve renkleri panelden değiştirirsiniz.</span></li>'
            '<li>' + C.ikon("kisi") + '<span><b>Tek müşteri kaydı</b>Randevu, fiş ve ödeme aynı kişinin altında durur.</span></li>'
            '</ul></div></div>\n'
            + sahne_html() + '\n</div></section>')


ADIM_FIYAT_SSS_SON = '''<section class="ay-bol ay-fotobant" aria-labelledby="ay-adim-b">
<img class="ay-fotobant-r" src="'''+px(6502822, 1600)+'''" width="1600" height="1067" alt="Beyaz tahta başında iş planı yapan iki kişi" loading="lazy" decoding="async">
<div class="ay-w">
<div class="ay-bas"><div><span class="ay-et">Başlangıç</span><h2 id="ay-adim-b" style="margin-top:14px">Üç adımda hazırsınız.</h2><p>Kurulumu sizinle birlikte yaparız. Başka bir programdan geliyorsanız kayıtlarınızı da taşırız.</p></div></div>
<ol class="ay-adim">
<li><b>Hesabınızı açın</b><p>Kart bilgisi istenmez. Yeni hesaplar ilk 6 ay ücretsizdir.</p></li>
<li><b>Sitenizi ve kayıtlarınızı hazırlayın</b><p>Hazır temalardan birini seçin, hizmet ya da ürünlerinizi girin. Başka altyapıdan geliyorsanız verilerinizi birlikte taşırız.</p></li>
<li><b>İşinizi panelden yürütün</b><p>Randevu, servis, sipariş ve kasa aynı yerde. Kurulum sırasında yardımcı oluruz.</p></li>
</ol>
</div></section>
<section class="ay-bol ay-fiyatb" aria-labelledby="ay-fiyat-b"><div class="ay-w">
<div class="ay-bas"><div><span class="ay-et">Paketler</span><h2 id="ay-fiyat-b" style="margin-top:14px">İlk 6 ay ücretsiz.</h2><p>Sonra seçtiğiniz paketin fiyatı. Kurulum ücreti yok, fiyatlara KDV dahildir.</p></div></div>
<div class="ay-fiyat">
<a href="/fiyatlar.html#baslangic"><b>Başlangıç</b><span>Küçük ekip; servis kaydı ve iş takibi</span><strong>990 ₺ <small>/ ay</small></strong></a>
<a href="/fiyatlar.html#profesyonel"><b>Profesyonel</b><span>Kasa, rapor ve müşteri mesajı panelden</span><strong>1.990 ₺ <small>/ ay</small></strong></a>
<a class="one" href="/fiyatlar.html#tam-paket"><i>En çok seçilen</i><b>Tam Paket</b><span>Web sitesi ve online randevu</span><strong>3.490 ₺ <small>/ ay</small></strong></a>
<a href="/fiyatlar.html#kurumsal"><b>Kurumsal</b><span>Teklif, online tahsilat, bayi ve e-ticaret</span><strong>5.990 ₺ <small>/ ay</small></strong></a>
</div>
<p class="ay-fiyat-not"><span>Sonraki 6 ay seçtiğiniz paketin bugünkü fiyatıyla devam eder.</span><a class="ay-bag" href="/fiyatlar.html#paketler">Paketleri karşılaştırın ''' + OK + '''</a></p>
</div></section>
<section class="ay-bol ay-sssb" aria-labelledby="ay-sss-b"><div class="ay-w ay-sss">
<div class="ay-bas"><span class="ay-et">Sorular</span><h2 id="ay-sss-b" style="margin-top:14px">Sık sorulanlar</h2><p>Başka bir sorunuz varsa <a href="/sss.html">tüm sorulara</a> bakabilirsiniz.</p>
<figure class="ay-sss-f"><img src="'''+px(7772022, 900)+'''" width="900" height="600" alt="Dükkânında dizüstü bilgisayarla çalışan esnaf" loading="lazy" decoding="async"><figcaption><b>Kurulumda yanınızdayız.</b> Sorunuz olursa <a href="/iletisim.html">bize yazın</a>.</figcaption></figure>
</div>
<div>
<details><summary>İlk 6 ay gerçekten ücretsiz mi?</summary><p>Evet. Yeni hesaplar ilk 6 ay ücretsizdir; kurulum ücreti alınmaz ve kart bilgisi istenmez.</p></details>
<details><summary>6 ay bitince ne olur?</summary><p>Bitmeden size hatırlatırız. Paket seçip ödemeyi yaparsanız kesintisiz devam edersiniz. Seçmezseniz hesabınız silinmez, yalnız işlem yapılması durur. Verileriniz size aittir.</p></details>
<details><summary>Pazaryeri hesaplarımı kim bağlar?</summary><p>Hesap bilgilerinizi siz girersiniz, kurulum sırasında yardımcı oluruz. Listede 29 pazaryeri var. Trendyol, Hepsiburada, N11, Çiçeksepeti, PttAVM, Pazarama, Beymen, Etsy ve Ozon bağlantıları hazırdır, diğerleri hazırlanıyor.</p></details>
<details><summary>Sektörüm listede yoksa ne olur?</summary><p>Bize yazın. Listede olmayan bir iş kolu için paneldeki terimleri ve ekranları sizinle birlikte uyarlarız.</p></details>
</div>
</div></section>
<section class="ay-son"><div class="ay-w">
<div><h2>Önce kendiniz bakın.</h2><p>Örnek hesapta bütün ekranlar dolu gelir; bir şey kurmanız gerekmez. Sorunuz olursa bize yazmanız yeterli.</p></div>
<div class="ay-btns"><a class="ay-btn dolu" href="/demo.html">Örnek hesabı açın</a><a class="ay-btn bos" href="/iletisim.html">Bize yazın</a></div>
</div></section>'''


def betik():
    alt = {k: '<b>%s</b> · %s Telefondaki site: %s teması.' % (ad, a, tad)
           for (k, ad, _f, _fa, _p, _pe, _pa, _t, tad, a) in SAHNE}
    import json
    return ('<script>(function(){var A=' + json.dumps(alt, ensure_ascii=False) + ';'
            'var s=document.querySelector("[data-ay-sahne]");if(s){var bs=s.querySelectorAll("[role=tab]"),alt=s.querySelector(".ay-sh-alt");'
            'function sec(b,f){bs.forEach(function(x){var on=x===b;x.setAttribute("aria-selected",on);x.tabIndex=on?0:-1;'
            'var p=document.getElementById(x.getAttribute("aria-controls"));if(on){p.hidden=false;p.querySelectorAll("img[loading=lazy]").forEach(function(i){i.loading="eager"})}else{p.hidden=true}});'
            'alt.innerHTML=A[b.id.slice(6)];if(f)b.focus()}'
            'bs.forEach(function(b,i){b.addEventListener("click",function(){sec(b)});b.addEventListener("keydown",function(e){var j=e.key=="ArrowRight"?i+1:e.key=="ArrowLeft"?i-1:-1;if(j<0&&e.key!="ArrowLeft")return;e.preventDefault();sec(bs[(j+bs.length)%bs.length],1)})})}'
            'var g=document.querySelector("[data-ay-gun]");if(g){g.querySelectorAll("li").forEach(function(l){l.querySelector("button").addEventListener("click",function(){'
            'g.querySelectorAll("li").forEach(function(x){var on=x===l;if(on)x.setAttribute("aria-current","true");else x.removeAttribute("aria-current");'
            'var f=document.getElementById("ay-"+x.dataset.g);if(f)f.hidden=!on})})})}'
            'var sf=document.querySelector("[data-ay-sec]");if(sf)sf.addEventListener("submit",function(e){var v=sf.querySelector("select").value;if(v){e.preventDefault();location.href="/sektor-"+v+".html"}});'
            '})();' + KMP_JS + C.BETIK + '</script>')


KMP = ('<!--kmp--><div class="ay-kmp"><p class="ay-kmp-m"><b>İlk 6 ay ücretsiz</b>'
       '<span class="ay-kmp-r" aria-live="off"><i>Kart bilgisi istenmez.</i><i>78 sektöre göre hazır panel.</i><i>550 hazır site teması.</i></span></p>'
       '<ul class="ay-kmp-s" aria-label="Kampanya özeti">'
       '<li class="ay-kmp-1"><b data-n="6">6</b><span>ay ücretsiz</span></li>'
       '<li><b data-n="78">78</b><span>sektör</span></li><li><b data-n="550">550</b><span>tema</span></li></ul>'
       '<a class="ay-kmp-a" href="/fiyatlar.html#paketler">Paketleri görün</a></div><!--/kmp-->')
SH_KMP = ('<!--shk--><a class="ay-shk" href="/fiyatlar.html#paketler"><span class="ay-shk-r">6 ay</span>'
          '<span><b>İlk 6 ay ücretsiz</b><small>Kart bilgisi istenmez</small></span></a><!--/shk-->')


MBN = ('<!--mbn--><nav class="mbn ay-mbn ay-mbn2" aria-label="Hızlı gezinme">'
       '<a class="mbn-ara ay-mbn-ara" href="tel:+905444444004" aria-label="Hemen ara"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 16.4v3a2 2 0 0 1-2.2 2 19.6 19.6 0 0 1-8.5-3 19.3 19.3 0 0 1-6-6 19.6 19.6 0 0 1-3-8.6A2 2 0 0 1 3.3 1.6h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L7.3 9.4a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.5 2z"/></svg><span>Hemen ara</span></a>'
       '<a class="mbn-cta ay-mbn-ana" href="/demo.html"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>Ücretsiz deneyin</span></a>'
       '</nav><!--/mbn-->')

KMP_JS = ('(function(){var r=document.querySelector(".ay-kmp-r");if(r){var i=r.children,k=0;i[0].className="on";'
          'if(!matchMedia("(prefers-reduced-motion: reduce)").matches)setInterval(function(){i[k].className="";k=(k+1)%i.length;i[k].className="on"},2800)}'
          'var bs=document.querySelectorAll(".ay-kmp-s b[data-n]");if(matchMedia("(prefers-reduced-motion: reduce)").matches)return;'
          'bs.forEach(function(b,j){var n=+b.dataset.n,t0=0,d=1100+j*250;b.textContent="0";'
          'function f(t){if(!t0)t0=t;var p=Math.min(1,(t-t0)/d);b.textContent=Math.round(n*(1-Math.pow(1-p,3)));if(p<1)requestAnimationFrame(f)}'
          'setTimeout(function(){requestAnimationFrame(f)},300+j*120)})})();'
          '(function(){var c=document.querySelector(".ay-tnt-c");if(!c)return;var v=c.querySelector("video"),pb=c.querySelector(".ay-tnt-p"),ad=c.querySelector(".ay-tnt-ad b"),ds=c.querySelector(".ay-tnt-ad span"),ks=document.querySelectorAll(".ay-tnt-k");'
          'function oy(){c.classList.add("oy");v.controls=true;var p=v.play();if(p&&p.catch)p.catch(function(){c.classList.remove("oy")})}'
          'pb.addEventListener("click",oy);v.addEventListener("ended",function(){c.classList.remove("oy");v.controls=false;v.currentTime=0});'
          'ks.forEach(function(k){k.addEventListener("click",function(){ks.forEach(function(x){x.classList.remove("on");x.removeAttribute("aria-current")});'
          'k.classList.add("on");k.setAttribute("aria-current","true");v.pause();v.poster=k.dataset.p;v.src=k.dataset.v;ad.textContent=k.dataset.t;ds.textContent=k.dataset.d;'
          'pb.setAttribute("aria-label","Videoyu oynat: "+k.dataset.t);var r=c.getBoundingClientRect();if(r.top<0||r.bottom>innerHeight)c.scrollIntoView({behavior:"smooth",block:"center"});oy()})})})();')


def video_html():
    return ('<section class="ay-tnt" aria-labelledby="ay-tnt-b"><div class="ay-w ay-tnt-w">'
            '<div class="ay-tnt-m"><span class="ay-et">Tanıtım videoları</span>'
            '<h2 id="ay-tnt-b">OnlineKaydet\'i kısa videolarla tanıyın.</h2>'
            '<p>Her video 30 saniyeden kısa. Ekranların hepsi örnek hesaptan alındı; izledikten sonra aynılarını kendiniz açabilirsiniz.</p>'
            '<a class="ay-tnt-a" href="/demo.html">Örnek hesabı açın</a></div>'
            '<figure class="ay-tnt-f"><div class="ay-tnt-c"><video src="/v9/video/ok-tanitim.mp4" poster="/v9/video/ok-tanitim.jpg" '
            'width="1280" height="720" muted playsinline preload="none" aria-label="OnlineKaydet tanıtım videosu"></video>'
            '<button type="button" class="ay-tnt-p" aria-label="Videoyu oynat: Genel tanıtım"><i aria-hidden="true"></i></button>'
            '<div class="ay-tnt-ad" aria-hidden="true"><b>Genel tanıtım</b><span>0:30</span></div></div>'
            '<figcaption>Sessiz kısa videolar, ekranlar alt yazılı.</figcaption></figure></div>'
            '<div class="ay-w"><ul class="ay-tnt-g" aria-label="Videolar">'
            '<li><button type="button" class="ay-tnt-k on" aria-current="true" data-v="/v9/video/ok-tanitim.mp4" data-p="/v9/video/ok-tanitim.jpg" data-t="Genel tanıtım" data-d="0:30"><span class="ay-tnt-th"><img src="/v9/video/ok-tanitim.jpg" width="1280" height="720" loading="lazy" alt=""><i aria-hidden="true"></i><em>0:30</em></span><b>Genel tanıtım</b><small>Panelin tamamı tek videoda</small></button></li><li><button type="button" class="ay-tnt-k" data-v="/v9/video/ok-randevu.mp4" data-p="/v9/video/ok-randevu.jpg" data-t="Randevu ve servis" data-d="0:20"><span class="ay-tnt-th"><img src="/v9/video/ok-randevu.jpg" width="1280" height="720" loading="lazy" alt=""><i aria-hidden="true"></i><em>0:20</em></span><b>Randevu ve servis</b><small>Takvim, ekip, rapor ve kasa</small></button></li><li><button type="button" class="ay-tnt-k" data-v="/v9/video/ok-eticaret.mp4" data-p="/v9/video/ok-eticaret.jpg" data-t="E-ticaret ve pazaryeri" data-d="0:23"><span class="ay-tnt-th"><img src="/v9/video/ok-eticaret.jpg" width="1280" height="720" loading="lazy" alt=""><i aria-hidden="true"></i><em>0:23</em></span><b>E-ticaret ve pazaryeri</b><small>Ürün, sipariş, kampanya, iade</small></button></li><li><button type="button" class="ay-tnt-k" data-v="/v9/video/ok-web-sitesi.mp4" data-p="/v9/video/ok-web-sitesi.jpg" data-t="Web siteniz" data-d="0:20"><span class="ay-tnt-th"><img src="/v9/video/ok-web-sitesi.jpg" width="1280" height="720" loading="lazy" alt=""><i aria-hidden="true"></i><em>0:20</em></span><b>Web siteniz</b><small>Temalar ve site düzenleme</small></button></li>'
            '</ul></div></section>')


def ust_kur(s):
    """Üst şerit, koyu logo alanı ve mobil çekmece için işaretli parçalar (tekrar çalışınca aynı sonuç)."""
    if '<!--kmp-->' in s:
        s = re.sub(r'<!--kmp-->.*?<!--/kmp-->', lambda m: KMP, s, count=1, flags=re.S)
    else:
        s = re.sub(r'<p class="uw-ann-m">.*?</p>', lambda m: KMP, s, count=1, flags=re.S)
    s = s.replace('<div class="uw-ann" role="region"', '<div class="uw-ann ay-kmp-z" role="region"', 1) \
        if 'uw-ann ay-kmp-z' not in s else s
    s = s.replace('<a class="uw-logo" href="/" aria-label="OnlineKaydet ana sayfa"><img src="/logo-renkli-s.png"',
                  '<a class="uw-logo" href="/" aria-label="OnlineKaydet ana sayfa"><img src="/logo-acik-s.png"', 1)
    s = s.replace('<div class="uw-sh-top"><a href="/" aria-label="OnlineKaydet ana sayfa"><img src="/logo-renkli-s.png"',
                  '<div class="uw-sh-top"><a href="/" aria-label="OnlineKaydet ana sayfa"><img src="/logo-acik-s.png"', 1)
    s = s.replace('<a class="ft-logo" href="/" aria-label="OnlineKaydet ana sayfa"><img src="/logo-renkli-s.png"',
                  '<a class="ft-logo" href="/" aria-label="OnlineKaydet ana sayfa"><img src="/logo-acik-s.png"', 1)
    if '<!--mbn-->' in s:
        s = re.sub(r'<!--mbn-->.*?<!--/mbn-->', lambda m: MBN, s, count=1, flags=re.S)
    else:
        s = re.sub(r'<nav class="mbn" aria-label="Hızlı gezinme">.*?</nav>', lambda m: MBN, s, count=1, flags=re.S)
    s = re.sub(r'<!--shk-->.*?<!--/shk-->', '', s, flags=re.S)
    i = s.find('<div class="uw-sh-top">')
    if i >= 0:
        j = s.find('</div>', i) + len('</div>')
        s = s[:j] + SH_KMP + s[j:]
    return s


VIDEO_LD = [
    ("ok-tanitim", "OnlineKaydet genel tanıtım", "Panelin tamamı tek videoda: randevu, servis, e-ticaret, site ve kasa.", "PT30S"),
    ("ok-randevu", "Randevu ve servis takibi", "Takvim, ekip, rapor ve kasa ekranları örnek hesaptan.", "PT20S"),
    ("ok-eticaret", "E-ticaret ve pazaryeri yönetimi", "Ürün, sipariş, kampanya ve iade ekranları örnek hesaptan.", "PT23S"),
    ("ok-web-sitesi", "Web sitesi ve temalar", "Hazır temalar ve site düzenleme ekranı örnek hesaptan.", "PT20S"),
]


def video_ld():
    import json
    g = []
    for ad, baslik, acik, sure in VIDEO_LD:
        g.append({"@type": "VideoObject", "name": baslik, "description": acik,
                  "thumbnailUrl": "https://onlinekaydet.com/v9/video/" + ad + ".jpg",
                  "contentUrl": "https://onlinekaydet.com/v9/video/" + ad + ".mp4",
                  "uploadDate": "2026-12-14T17:00:00+03:00", "duration": sure, "inLanguage": "tr"})
    return ('<script type="application/ld+json" id="ay-video-ld">'
            + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False) + '</script>')


def kur(s):
    i = s.find('<main')
    j = s.find('</main>')
    a = s.find('<!--tema-vitrin-->')
    b = s.find('<!--/tema-vitrin-->')
    if min(i, j, a, b) < 0:
        sys.exit("index.html beklenen işaretleri içermiyor")
    vitrin = s[a:b + len('<!--/tema-vitrin-->')]
    main = ('<main id="icerik" class="ay">\n' + giris_html() + '\n' + video_html() + '\n' + gun_html() + '\n'
            + vitrin + '\n' + sektor_html() + '\n' + modul_html() + '\n' + ADIM_FIYAT_SSS_SON + '\n'
            + betik() + '\n')
    s = s[:i] + main + s[j:]
    # baş kısmı
    s = re.sub(r'\n?<link rel="stylesheet" href="/v9/(?:ana-(?:canli|zengin|giris)|ust-yeni)\.css[^"]*">', '', s)
    s = re.sub(r'<link rel="preload" as="font" type="font/woff2" href="/v9/fonts/inter-latin-wght\.woff2" crossorigin>\n?', '', s)
    s = re.sub(r'<link rel="stylesheet" href="/v9/yazi\.css[^"]*">\n?', '', s)
    s = re.sub(r'<link rel="stylesheet" href="/v9/ana-(dogal|yeni)\.css[^"]*">',
               '<link rel="preload" as="font" type="font/woff2" href="/fonts/archivo-latin-wdth-normal.woff2" crossorigin>\n'
               '<link rel="preload" as="font" type="font/woff2" href="/v9/fonts/plex-latin.woff2" crossorigin>\n'
               '<link rel="stylesheet" href="/v9/ana-yeni.css?v=' + CSS_V + '">\n'
               '<link rel="stylesheet" href="/v9/ana-canli.css?v=' + CSS_V + '">\n'
               '<link rel="stylesheet" href="/v9/ana-zengin.css?v=' + CSS_V + '">\n'
               '<link rel="stylesheet" href="/v9/ana-giris.css?v=' + CSS_V + '">\n'
               '<link rel="stylesheet" href="/v9/ust-yeni.css?v=' + CSS_V + '">', s, count=1)
    s = re.sub(r'(<link rel="preload" as="font"[^>]+archivo[^>]+>\n<link rel="preload" as="font"[^>]+plex-latin[^>]+>\n)+',
               '<link rel="preload" as="font" type="font/woff2" href="/fonts/archivo-latin-wdth-normal.woff2" crossorigin>\n'
               '<link rel="preload" as="font" type="font/woff2" href="/v9/fonts/plex-latin.woff2" crossorigin>\n', s)
    # giriş görseli: telefonda küçük sürüm (picture ile aynı kırılım), ikisi de yüksek öncelikli
    s = re.sub(r'(?:<link rel="preload" as="image" href="[^"]*"[^>]*>)+',
               '<link rel="preload" as="image" href="/v9/img/giris-kadin-k.webp?v=' + CSS_V + '" media="(max-width:640px)" fetchpriority="high">'
               '<link rel="preload" as="image" href="/v9/img/giris-kadin.webp?v=' + CSS_V + '" media="(min-width:641px)" fetchpriority="high">', s, count=1)
    s = re.sub(r'<body class="[^"]*">', '<body class="nxi ay-sayfa">', s, count=1)
    s = re.sub(r'<meta name="theme-color" content="[^"]*">', '<meta name="theme-color" content="#061a3e">', s)
    s = re.sub(r'<script type="application/ld\+json" id="ay-video-ld">.*?</script>\n?', '', s, flags=re.S)
    s = s.replace('</head>', video_ld() + '\n</head>', 1)
    s = ust_kur(s)
    return s


if __name__ == "__main__":
    yol = Path(sys.argv[1]) if len(sys.argv) > 1 else INDEX
    import ana_css_paket as P  # stil paketi: önce ayrı dosyalara dön, kurduktan sonra yeniden birleştir
    s = P.geri(INDEX.read_text(encoding="utf-8"))
    s, icerik = P.paketle(kur(s))
    if icerik is not None and yol == INDEX:
        P.PAKET.write_text(icerik, encoding="utf-8")
    yol.write_text(s, encoding="utf-8")
    print("yazıldı:", yol)
