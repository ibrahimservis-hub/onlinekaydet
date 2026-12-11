# -*- coding: utf-8 -*-
"""web-sitesi-fiyatlari.html sayfasını üretir ("web sitesi fiyatları" 1.900/ay, "web sitesi yaptırmak" 590/ay).

Kabuk (üst menü, alt bilgi, formlar) cari-hesap-takip-programi.html'den alınır; yalnız head bilgileri, yapısal veri ve
<main> içeriği değişir. Fiyatlar fiyatlar.html ile aynı olmalıdır; paket fiyatı değişirse burada da güncelleyip çalıştırın.
"""
import html
import json
import os
import re

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
E = html.escape
SLUG = 'web-sitesi-fiyatlari.html'
URL = 'https://onlinekaydet.com/' + SLUG
TITLE = 'Web Sitesi Fiyatları: Maliyet Neye Göre Değişir? | OnlineKaydet'
DESC = ('Web sitesi fiyatları: alan adı, barındırma, tasarım, içerik ve bakım kalemleri; hazır platform, serbest çalışan ve ajans farkı, '
        'teklif alırken sorulacaklar. OnlineKaydet’te site 3.490 ₺/ay, ilk 6 ay ücretsiz.')

KALEM = [('Alan adı', 'firmaniz.com gibi adres. Yıllık ödenir; ücreti uzantıya (.com, .com.tr) ve alan adı firmasına göre değişir.'),
         ('Barındırma ve SSL', 'Sitenin yayında durduğu sunucu ve güvenli bağlantı sertifikası. Bazı tekliflerde dahildir, bazılarında her yıl ayrıca ödenir.'),
         ('Tasarım ve kurulum', 'Hazır tema üzerinde düzenleme mi, sıfırdan özel tasarım mı? Fiyatı en çok bu kalem değiştirir.'),
         ('İçerik', 'Hizmet yazıları, fotoğraflar, çeviri. Siz hazırlarsanız ücret çıkmaz; yazdırırsanız ayrıca fiyatlanır.'),
         ('Bakım ve güncelleme', 'Yazı, fiyat ya da fotoğraf değişikliğini kim yapacak? Her değişiklik için ücret alınıyorsa yıllık maliyet büyür.'),
         ('Ek özellikler', 'Online randevu, e-ticaret, ödeme alma, çok dil, üyelik. Her biri tasarım ve bakım maliyetini artırır.')]

YOL = [('Hazır site platformu', 'Aylık ya da yıllık abonelik. Tasarım, sunucu ve SSL hazırdır; değişikliği kendiniz yaparsınız. Maliyet önceden bellidir, özel yazılım yapılamaz.'),
       ('Serbest çalışan', 'Çoğu zaman tek seferlik tasarım ücreti. Barındırma, alan adı ve sonraki değişiklikler ayrıca ücretlendirilebilir; fiyat kişiye ve işe göre çok değişir.'),
       ('Ajans', 'Özel tasarım, marka çalışması ve yazılım. Bütçesi ve süresi en yüksek yoldur; büyük kurumsal siteler ve özel yazılım gereken işler için uygundur.')]

SORU = ['Alan adı kimin adına kayıtlı olacak?',
        'Barındırma ve SSL fiyata dahil mi, kaç yıl için?',
        'Yazı ve fotoğrafı kendim değiştirebilecek miyim, yoksa her değişiklik ücretli mi?',
        'Site telefonda düzgün görünüyor mu?',
        'İlk yıldan sonra yıllık yenileme ücreti ne kadar?',
        'Formdan, randevudan ve siparişten gelen talepler nereye düşüyor?',
        'Çalışmayı bırakırsam içerik ve alan adı bende kalıyor mu?']

SSS = [('Web sitesi fiyatları neye göre değişir?', 'Tasarımın hazır mı özel mi olduğuna, sayfa sayısına, randevu, e-ticaret ve ödeme gibi ek özelliklere, barındırmanın ve sonraki bakımın fiyata dahil olup olmadığına göre değişir.'),
       ('OnlineKaydet’te web sitesi kaça mal olur?', 'Web sitesi Tam Paket’tedir: 3.490 ₺/ay, yıllık 41.880 ₺, KDV dahil. Tema, düzenleme paneli, barındırma, SSL, alan adı bağlama ve online randevu dahildir. Yeni hesaplarda ilk 6 ay ücretsizdir, kurulum ücreti alınmaz.'),
       ('Alan adı fiyata dahil mi?', 'Hayır. Alan adı alan adı firmasından alınır ve yıllık ücreti size aittir. Bağlama ve SSL için ayrıca ücret alınmaz.'),
       ('E-ticaret sitesinin fiyatı farklı mı?', 'Evet. E-ticaret, pazaryeri ve online tahsilat Kurumsal pakettedir: 5.990 ₺/ay, yıllık 71.880 ₺, KDV dahil. Satış başına komisyon alınmaz.'),
       ('Web sitesi yaptırmak mı, hazır site mi daha ucuz?', 'Tek seferlik tasarım ücreti ilk anda düşük görünebilir; barındırma, SSL ve her değişiklik ayrıca ödendiğinde yıllık toplam değişir. Karşılaştırırken ilk yılı değil, iki üç yıllık toplamı hesaplayın.'),
       ('Ücretsiz web sitesi seçenekleri neden ücretsiz?', 'Tamamen ücretsiz site kurucularda çoğu zaman alt alan adı (siteniz.ornek.com) ve sayfada reklam olur. OnlineKaydet’te ilk 6 ay ücretsizdir, kendi alan adınız bağlanır ve sitede reklam gösterilmez.')]


def kartlar(liste):
    return '<div class="oz-g">%s</div>' % ''.join('<div class="oz-k"><span>%02d</span><h3>%s</h3><p>%s</p></div>' % (i + 1, E(a), E(b)) for i, (a, b) in enumerate(liste))


def main_html():
    return (
        '<main><div class="eski"><div id="icerik">'
        '<div class="pgh"><div class="w"><div><nav class="crumb" aria-label="Sayfa yolu"><a href="/">Ana sayfa</a> / <a href="fiyatlar.html">Paketler</a> / Web sitesi fiyatları</nav>'
        '<h1>Web sitesi fiyatları: maliyet neye göre değişir?</h1>'
        '<p>Web sitesinin fiyatı tek bir rakam değildir: alan adı, barındırma, tasarım, içerik ve sonraki bakım ayrı kalemlerdir. Bu sayfada kalemleri, üç yaygın yolu ve '
        'OnlineKaydet’te sitenin size kaça mal olacağını anlatıyoruz.</p>'
        '<div class="acts"><a class="bt" href="/demo.html">6 ay ücretsiz başlayın</a><a class="bt l" href="/fiyatlar.html#paketler">Paketleri görün</a></div></div></div></div>'
        '<section class="oz t"><div class="w"><h2>Web sitesi maliyetini oluşturan kalemler</h2>'
        '<p>Teklifleri karşılaştırırken toplam rakamdan önce hangi kalemin dahil olduğuna bakın. Aynı görünen iki teklif, ikinci yılda çok farklı tutarlara çıkabilir.</p>'
        + kartlar(KALEM) + '</div></section>'
        '<section class="oz"><div class="w"><h2>Hazır platform, serbest çalışan ya da ajans</h2>'
        '<p>Web sitesi yaptırmanın üç yaygın yolu vardır. Hangisinin uygun olduğu, sitenin ne iş göreceğine bağlıdır: hizmetlerinizi anlatıp talep toplayan bir işletme sitesi mi, '
        'yoksa özel yazılım isteyen bir proje mi?</p>' + kartlar(YOL) + '</div></section>'
        '<section class="oz t"><div class="w oz-i"><div><h2>Teklif alırken sorulacaklar</h2><ul class="oz-l">%s</ul></div>' % ''.join('<li>%s</li>' % E(s) for s in SORU)
        + '<div><h2>OnlineKaydet’te web sitesi kaça mal olur?</h2>'
        '<p>Web sitesi <a href="/fiyatlar.html#paketler">Tam Paket’te</a>: <b>3.490 ₺/ay</b>, yıllık 41.880 ₺, KDV dahil. Fiyata hazır tema, düzenleme paneli, barındırma, SSL, '
        'alan adı bağlama, online randevu ve paneldeki müşteri, iş ve kasa takibi dahildir. Ayrıca ödediğiniz tek kalem alan adının yıllık ücretidir.</p>'
        '<ul class="oz-l"><li>Yeni hesaplarda ilk 6 ay ücretsiz, kurulum ücreti yok, kart bilgisi istenmez</li>'
        '<li>E-ticaret ve pazaryeri Kurumsal pakette: 5.990 ₺/ay, satış başına komisyon yok</li>'
        '<li>Yazı ve fotoğraf değişikliği için ücret alınmaz; panelden kendiniz yaparsınız</li></ul>'
        '<p class="mini" style="font-size:14px;color:#5b6173">Panelde site hazır temalar üzerinden kurulur. Sıfırdan özel tasarım ya da özel yazılım gerekiyorsa bir ajans daha uygun olabilir.</p></div></div></section>'
        '<section class="oz"><div class="w"><h2>İlgili sayfalar</h2><div class="oz-c"><a href="/web-sitesi.html">Web sitesi kurma</a><a href="/ucretsiz-web-sitesi.html">Ücretsiz web sitesi</a>'
        '<a href="/temalar.html">Temalar</a><a href="/e-ticaret-sitesi-kurmak.html">E-ticaret sitesi kurmak</a><a href="/bilgi-alan-adi.html">Alan adı bağlama rehberi</a>'
        '<a href="/fiyatlar.html">Paketler ve fiyatlar</a></div></div></section>'
        '<section id="sss"><div class="w"><div class="sss"><h2>Sık sorulan sorular</h2><div>%s</div></div></div></section>' % ''.join(
            '<details%s><summary>%s</summary><p>%s</p></details>' % (' open' if i == 0 else '', E(s), E(c)) for i, (s, c) in enumerate(SSS))
        + '<section class="oz t"><div class="w"><div class="oz-son"><div><h2>6 ay ücretsiz başlayın</h2><p>Kart bilgisi istenmez. Kurulumda yardımcı oluyoruz.</p></div>'
        '<a href="/demo.html">Örnek hesabı açın</a></div></div></section>'
        '</div></div></main>')


def ld():
    app = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "OnlineKaydet Web sitesi", "url": URL,
           "applicationCategory": "BusinessApplication", "operatingSystem": "Web, Android", "inLanguage": "tr-TR",
           "offers": {"@type": "Offer", "price": "3490", "priceCurrency": "TRY", "description": "Aylık, Tam Paket (web sitesi dahil), yıllık ödenir; ilk 6 ay ücretsiz"}}
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": s, "acceptedAnswer": {"@type": "Answer", "text": c}} for s, c in SSS]}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Ana sayfa", "item": "https://onlinekaydet.com/"},
        {"@type": "ListItem", "position": 2, "name": "Paketler", "item": "https://onlinekaydet.com/fiyatlar.html"},
        {"@type": "ListItem", "position": 3, "name": "Web sitesi fiyatları", "item": URL}]}
    return ''.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in (app, faq, bc))


def uret():
    t = open(os.path.join(SITE, 'cari-hesap-takip-programi.html'), encoding='utf-8').read()
    eski = 'https://onlinekaydet.com/cari-hesap-takip-programi.html'
    t = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(TITLE, False), t, count=1, flags=re.S)
    for k, v in (('name="description"', DESC), ('property="og:title"', TITLE), ('property="og:description"', DESC), ('property="og:url"', URL)):
        t = re.sub(r'<meta %s content="[^"]*">' % re.escape(k), '<meta %s content="%s">' % (k, E(v)), t, count=1)
    t = t.replace('<link rel="canonical" href="%s">' % eski, '<link rel="canonical" href="%s">' % URL, 1)
    # cari sayfasının yapısal verilerini (ve güçlendirme eklerini) çıkar, yenisini koy
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', '', t, flags=re.S)
    t = t.replace('<link rel="stylesheet" href="/v9/ozellik.css?v=1g2">', '')
    t = t.replace('</head>', ld() + '</head>', 1)
    i, j = t.find('<main'), t.find('</main>') + len('</main>')
    t = t[:i] + main_html() + t[j:]
    assert eski not in t, 'eski adres kaldı'
    open(os.path.join(SITE, SLUG), 'w', encoding='utf-8').write(t)
    return SLUG


if __name__ == '__main__':
    print(uret())
