# -*- coding: utf-8 -*-
"""30 Kasım 2026: QR menü aracı ve dört özellik sayfasını siteye bağlar (sitemap, site haritası, llms.txt, araç listeleri, iç bağlantılar)."""
import os
import re

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
GUN = '2026-12-01'
YENI = ['qr-menu-olusturucu.html', 'personel-takip-programi.html', 'is-takip-programi.html', 'cari-hesap-takip-programi.html', 'teklif-hazirlama-programi.html']
GUNCEL = ['randevu-programi.html', 'stok-siparis-programi.html', 'musteri-takip-programi.html', 'muhasebe-ve-stok.html', 'web-sitesi.html', 'e-ticaret.html',
          'lokanta-siparis-rezervasyon-programi.html', 'oto-servis-servis-takip-programi.html', 'oto-yikama-servis-takip-programi.html',
          'beyaz-esya-servis-takip-programi.html', 'ucretsiz-araclar.html', 'ozellikler.html', 'site-haritasi.html', 'fiyat-teklifi-sablonu.html',
          'tahsilat-makbuzu.html', 'qr-kod-olusturucu.html', 'blog-lokanta-qr-menu-siparis.html']
OZ = [('Personel takip programı', 'personel-takip-programi.html'), ('İş takip programı', 'is-takip-programi.html'),
      ('Cari hesap takip programı', 'cari-hesap-takip-programi.html'), ('Teklif hazırlama programı', 'teklif-hazirlama-programi.html'),
      ('Ön muhasebe programı', 'muhasebe-ve-stok.html'), ('Stok takip programı', 'stok-siparis-programi.html'),
      ('Müşteri takip programı (CRM)', 'musteri-takip-programi.html'), ('Randevu sistemi', 'randevu-programi.html'),
      ('Servis takip programı', 'servis-takip-programi.html'), ('Hazır web sitesi', 'web-sitesi.html')]


def oku(f):
    return open(os.path.join(SITE, f), encoding='utf-8').read()


def yaz(f, t):
    open(os.path.join(SITE, f), 'w', encoding='utf-8').write(t)


def sitemap():
    t = oku('sitemap.xml')
    for s in YENI:
        if '/%s<' % s not in t:
            t = t.replace('</urlset>', '  <url><loc>https://onlinekaydet.com/%s</loc><lastmod>%s</lastmod></url>\n</urlset>' % (s, GUN))
    for s in GUNCEL + [f for f in os.listdir(SITE) if f.endswith('.html') and '<!--ua-->' in oku(f)]:
        t = re.sub(r'(<loc>https://onlinekaydet\.com/%s</loc><lastmod>)[^<]*' % re.escape(s), r'\g<1>' + GUN, t)
    yaz('sitemap.xml', t)
    return t.count('<url>')


def ua_bloklari():
    """Araç sayfalarındaki 'Diğer ücretsiz araçlar' listesine QR menüyü ekler; QR menü sayfasının listesini doldurur."""
    n = 0
    for f in sorted(os.listdir(SITE)):
        if not f.endswith('.html'):
            continue
        t = oku(f)
        if '<!--ua-->' not in t:
            continue
        m = re.search(r'<!--ua-->(.*?)<!--/ua-->', t, re.S)
        blok = m.group(1)
        if f == 'qr-menu-olusturucu.html':
            kaynak = re.search(r'<!--ua-->(.*?)<!--/ua-->', oku('qr-kod-olusturucu.html'), re.S).group(1)
            blok = kaynak.replace('<a href="/servis-formu-sablonu.html">', '<a href="/qr-kod-olusturucu.html">QR kod oluşturucu</a> · <a href="/servis-formu-sablonu.html">', 1)
            blok = re.sub(r'<a href="/qr-menu-olusturucu\.html">QR menü oluşturucu</a> · ', '', blok)
        elif 'qr-menu-olusturucu' not in blok:
            if '<a href="/qr-kod-olusturucu.html">' in blok:
                blok = re.sub(r'(<a href="/qr-kod-olusturucu\.html">[^<]*</a>)', r'\1 · <a href="/qr-menu-olusturucu.html">QR menü oluşturucu</a>', blok, count=1)
            else:
                blok = blok.replace('<a href="/servis-formu-sablonu.html">', '<a href="/qr-menu-olusturucu.html">QR menü oluşturucu</a> · <a href="/servis-formu-sablonu.html">', 1)
        if blok != m.group(1):
            t = t[:m.start(1)] + blok + t[m.end(1):]
            yaz(f, t)
            n += 1
    return n


def hub():
    t = oku('ucretsiz-araclar.html')
    if 'qr-menu-olusturucu' not in t:
        t = t.replace('<a href="/barkod-olusturucu.html"><b>Barkod oluşturucu</b>',
                      '<a href="/qr-menu-olusturucu.html"><b>QR menü oluşturucu</b><span>Restoran ve kafe menüsü, masa numaralı kart ve A4 fiyat listesi.</span></a><a href="/barkod-olusturucu.html"><b>Barkod oluşturucu</b>', 1)
        yaz('ucretsiz-araclar.html', t)


def ic_baglanti():
    d = {
        'fiyat-teklifi-sablonu.html': ('<b>Teklifi panelden müşteriye gönderin</b><p>Panelde teklif kabul edilince iş kaydına dönüşür, ödeme linki ve fatura aynı yerden çıkar.</p><a href="/demo.html">6 ay ücretsiz başlayın</a>',
                                       '<b>Teklifi panelden müşteriye gönderin</b><p>Panelde müşteri teklifi telefonundan onaylar; onaylanan teklif iş kaydına dönüşür, ödeme linki ve fatura aynı yerden çıkar.</p><a href="/teklif-hazirlama-programi.html">Teklif hazırlama programı</a>'),
        'tahsilat-makbuzu.html': ('müşterinin carisinden düşer ve gün sonu raporuna girer.</p><a href="/demo.html">6 ay ücretsiz başlayın</a>',
                                  'müşterinin carisinden düşer ve gün sonu raporuna girer.</p><a href="/cari-hesap-takip-programi.html">Cari hesap takip programı</a>'),
    }
    for f, (a, b) in d.items():
        t = oku(f)
        if b not in t and a in t:
            yaz(f, t.replace(a, b, 1))
    # blog yazısından araca
    f = 'blog-lokanta-qr-menu-siparis.html'
    t = oku(f)
    if 'qr-menu-olusturucu' not in t:
        t2 = re.sub(r'(<h2[^>]*>Menüyü sadeleştirin</h2>)',
                    '<p><b>Hemen deneyin:</b> <a href="/qr-menu-olusturucu.html">Ücretsiz QR menü oluşturucu</a> ile menünüzü yazın, masa kartlarını ve A4 fiyat listesini yazdırın.</p>\\1', t, count=1)
        yaz(f, t2)


def ozellikler():
    f = 'ozellikler.html'
    t = oku(f)
    if '<!--oz1130-->' in t:
        return
    if '/v9/ozellik.css' not in t:
        t = t.replace('</head>', '<link rel="stylesheet" href="/v9/ozellik.css?v=1"></head>', 1)
    blok = ('<!--oz1130--><section class="kk"><div class="w"><h2>Programlara göre özellikler</h2>'
            '<p>Aradığınız program hangisiyse ayrıntılı sayfasına gidin; her sayfada panelde olanlar ve henüz olmayanlar açıkça yazılı.</p>'
            '<div class="oz-c">%s</div></div></section><!--/oz1130-->') % ''.join('<a href="/%s">%s</a>' % (u, a) for a, u in OZ)
    t = t.replace('<section class="kk t"><div class="w"><h2>Kimler için uygun?</h2>', blok + '<section class="kk t"><div class="w"><h2>Kimler için uygun?</h2>', 1)
    yaz(f, t)


def site_haritasi():
    f = 'site-haritasi.html'
    t = oku(f)
    if 'personel-takip-programi' not in t:
        ek = ''.join('<li><a href="/%s">%s</a></li>' % (u, a) for a, u in OZ[:4])
        t = t.replace('<li><a href="/ozellikler.html">Özellikler</a></li>', '<li><a href="/ozellikler.html">Özellikler</a></li>' + ek, 1)
        t = re.sub(r'(Ürün ve paketler <span[^>]*>\()(\d+)', lambda m: m.group(1) + str(int(m.group(2)) + 4), t, count=1)
    if 'qr-menu-olusturucu' not in t:
        if '<li><a href="/qr-kod-olusturucu.html">' in t:
            t = re.sub(r'(<li><a href="/qr-kod-olusturucu\.html">[^<]*</a></li>)', r'\1<li><a href="/qr-menu-olusturucu.html">Ücretsiz QR menü oluşturucu</a></li>', t, count=1)
        else:
            t = t.replace('<li><a href="/ozellikler.html">Özellikler</a></li>', '<li><a href="/ozellikler.html">Özellikler</a></li><li><a href="/qr-menu-olusturucu.html">Ücretsiz QR menü oluşturucu</a></li>', 1)
    yaz(f, t)


def llms():
    f = 'llms.txt'
    t = oku(f)
    if 'qr-menu-olusturucu' not in t:
        t = t.replace('- [Barkod oluşturucu]', '- [QR menü oluşturucu](https://onlinekaydet.com/qr-menu-olusturucu.html): Restoran ve kafe menüsü, masa numaralı kart, A4 fiyat listesi\n- [Barkod oluşturucu]', 1)
    if 'personel-takip-programi' not in t:
        t = t.replace('## Diğer', '## Programlar ve özellikler\n' + ''.join('- [%s](https://onlinekaydet.com/%s)\n' % (a, u) for a, u in OZ) + '\n## Diğer', 1)
    yaz(f, t)


if __name__ == '__main__':
    print('ua', ua_bloklari())
    hub(); ic_baglanti(); ozellikler(); site_haritasi(); llms()
    print('sitemap url', sitemap())
