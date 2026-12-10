# -*- coding: utf-8 -*-
"""Ana sayfa, Aralık 2026: e-ticaret önde, "ilk 6 ay ücretsiz" kampanyası, videolar tek tek.

- Giriş bölümü e-ticaret sloganıyla; kampanya rozeti ve düğmesi.
- "Servis programı satış yapmaz, e-ticaret sitesi kayıt tutmaz" (iki ayrı program yerine tek panel) karşılaştırması kaldırıldı.
- Kampanya sayacı bölümü (v9/ana-kamp.js): 12 ayın ilk 6'sı ücretsiz, bugün başlayanın bitiş tarihi.
- E-ticaret bölümü yukarı alındı, üç slogan kartı eklendi.
- "İşiniz büyüdükçe" bölümündeki 4 video ızgarası yerine her video kendi satırında.
- Paket kartlarına kampanya notu, SSS'ye kampanya soruları.
Tekrar çalıştırılırsa bir şey değiştirmez (işaret: data-ana2612).
"""
import json
import os
import re

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
P = os.path.join(SITE, 'index.html')

HERO = '''<section class="z-hero" data-ana2612><div class="z-o z-g"><div><h1>E-ticaret veya internet siteniz olsun, <em>üstelik ücretsiz.</em></h1>
<p class="z-l">İlk 6 ay hiçbir ücret ödemeden kendi sitenizi ve online mağazanızı açın. Siparişler, stok, kasa, randevu ve servis takibi aynı panelde; Trendyol, Hepsiburada ve N11 de bağlanır.</p>
<div class="z-row"><a class="z-btn z-p" href="/demo.html">Ücretsiz sitenizi açın</a><a class="z-btn" href="/fiyatlar.html">Paketleri ve fiyatları görün</a></div><div class="z-chips"><a href="/e-ticaret.html">E-ticaret sitesi</a><a href="/pazaryeri-entegrasyonu.html">Pazaryerleri</a><a href="/stok-siparis-programi.html">Stok ve sipariş</a><a href="/servis-takip-programi.html">Servis ve randevu</a></div><p class="z-nt">Kart bilgisi istenmez · Kurulumda yanınızdayız</p>
</div>
<figure class="z-pnl"><a class="km-rz" href="#kampanya" aria-label="Kampanya: ilk 6 ay ücretsiz"><b>6</b><span>AY ÜCRETSİZ</span><small>kurulum yok</small></a><img class="z-ft" src="/v9/img/nx/hero-foto.webp" width="900" height="1125" alt="Ekip panelde siparişlere bakıyor"></figure></div></section>'''

KAMP = '''<section class="z-sec z-kmp" id="kampanya"><div class="z-o km-g"><div><span class="km-k">Kampanya · tüm paketlerde geçerli</span><h2 class="z-h2">İlk 6 ay bizden. <em>Kurulum ücreti yok.</em></h2>
<p class="z-lead">Hesabınızı bugün açın, ilk 6 ay hiçbir ücret ödemeden kullanın: siteniz, mağazanız, siparişleriniz ve kayıtlarınız hazır olsun. Sonraki 6 ay seçtiğiniz paketin bugünkü fiyatıyla devam eder.</p>
<div class="z-row"><a class="z-btn z-p" href="/demo.html">6 ay ücretsiz başlayın</a><a class="z-btn" href="/fiyatlar.html#paketler">Paket fiyatlarını görün</a></div>
<p class="km-not">Paket fiyatları değişmedi. Ücretsiz dönem bitmeden size hatırlatırız; paket seçmezseniz hesabınız silinmez, yalnız işlem yapılması durur.</p></div>
<div class="km-say" data-kmsay data-ay="6" aria-label="Ücretsiz kullanım sayacı"><div class="km-top"><span class="km-n"><b data-kmay>6</b><small>ay<br>ücretsiz</small></span><span class="km-d"><b data-kmgun>182</b><small>gün ücretsiz kullanım</small></span></div>
<div class="km-bar" aria-hidden="true">%s</div><div class="km-lj"><span data-kmlj>1–6. ay ücretsiz</span><span data-kmlj2>7–12. ay paket fiyatı</span></div>
<p class="km-bit">Bugün başlarsanız ücretsiz kullanımınız <b data-kmbit>6 ay sonra</b> tarihine kadar sürer.</p>
<ul class="km-f"><li>Kurulum ücreti yok</li><li>Kart bilgisi istenmez</li><li>Fiyatlar aynı, 990&nbsp;₺’den</li></ul></div></div></section>''' % ''.join('<i%s>%d</i>' % (' class="on"' if i < 6 else '', i + 1) for i in range(12))

SLG = ('<div class="et-slg"><a href="/e-ticaret-sitesi-kurmak.html"><b>Kendi sitenizde satın.</b><span>Hazır tema, ürün sayfaları, sepet ve ödeme; alan adınızla.</span></a>'
       '<a href="/pazaryeri-entegrasyonu.html"><b>Pazaryerinde satın.</b><span>Trendyol, Hepsiburada ve N11 siparişleri sitenizdekilerle aynı listede.</span></a>'
       '<a href="/stok-siparis-programi.html"><b>Tek stoktan yönetin.</b><span>Satış nereden gelirse gelsin stok tek yerde düşer, eksik ürün satılmaz.</span></a></div>')

VID = [
    ('nx-entegrasyon', 'poster-entegrasyon', 'Trendyol, Hepsiburada ve N11 siparişleri tek listede',
     'Pazaryeri hesaplarınızı bağlayın; ürün, stok ve fiyat panelden gider, gelen siparişler sitenizdekilerle aynı listeye düşer. Fatura ve sipariş sistemleriyle de bağlanır.',
     ['Stok ve fiyat eşitleme', 'Pazaryeri siparişleri sitenizdekilerle aynı listede', 'e-Arşiv ve fatura entegratörü bağlantısı'], 'pazaryeri-entegrasyonu.html', 'Pazaryeri entegrasyonunu inceleyin'),
    ('nx-seo-goz', 'poster-seo-goz', 'Ürünleriniz Google’da bulunsun',
     'Siteniz hızlı açılır; ürün ve kategori sayfalarının başlık ve açıklamaları düzenli gelir, site haritası kendiliğinden güncellenir. Ürün listeniz fiyat karşılaştırma sitelerine de gider.',
     ['Ürün ve kategori sayfaları arama motoruna uygun', 'Google Merchant ürün beslemesi', 'Akakçe ve Cimri fiyat karşılaştırma XML’i'], 'e-ticaret-seo.html', 'E-ticaret SEO’yu inceleyin'),
    ('nx-otomasyon', 'poster-otomasyon', 'Sipariş ve mesajlar kendiliğinden yürür',
     'Sipariş alındı, kargoya verildi, randevu yaklaştı, ödeme gecikti: müşteriye giden mesajlar hazır şablonlarla gider. Riskli siparişler panelde işaretlenir.',
     ['Sipariş ve kargo bilgilendirmesi', 'Randevu ve ödeme hatırlatması', 'Sipariş risk puanı'], 'e-ticaret-pazarlama-araclari.html', 'Pazarlama araçlarını görün'),
    ('nx-yazilim', 'poster-yazilim', 'Kendi yazılımınızla konuşan açık API',
     'ERP, muhasebe ya da kendi yazdığınız araç ürün, fiyat ve stok verisini anahtarla okur ve günceller. API’den yapılan değişiklik mağazaya ve bağlı pazaryerlerine de yansır.',
     ['Her yazılım için ayrı anahtar, okuma ve yazma yetkisi', 'Ürün, fiyat ve stok güncelleme', 'Değişiklik pazaryerlerine de gider'], 'acik-api-ve-entegrasyon.html', 'Açık API’yi inceleyin'),
]


def videolar():
    r = []
    for i, (v, po, h, p, li, u, a) in enumerate(VID):
        r.append('<article class="vt-r%s"><div class="vt-m"><video class="z-vid" muted loop playsinline preload="none" poster="/v9/img/nx/%s.jpg" width="736" height="400" aria-hidden="true"><source src="/v9/img/vid/%s.mp4" type="video/mp4"></video></div>'
                 '<div class="vt-x"><span class="vt-no">%02d</span><h3>%s</h3><p>%s</p><ul>%s</ul><a class="z-tum" href="/%s">%s</a></div></article>'
                 % (' vt-t' if i % 2 else '', po, v, i + 1, h, p, ''.join('<li>%s</li>' % x for x in li), u, a))
    return ('<section class="z-sec z-vt"><div class="z-o"><h2 class="z-h2">Mağazanız büyüdükçe panel de büyür.</h2>'
            '<p class="z-lead">Pazaryeri, Google görünürlüğü, otomasyon ve açık API aynı hesapta; ek modül ücreti yok.</p>%s</div></section>' % ''.join(r))


SSS_YENI = [
    ('İlk 6 ay gerçekten ücretsiz mi?', 'Evet. Tüm paketlerde yeni hesaplar ilk 6 ay ücretsizdir; kurulum ücreti alınmaz, kart bilgisi istenmez. Sonraki 6 ay seçtiğiniz paketin bugünkü fiyatıyla devam eder.'),
    ('6 ay bitince ne olur?', 'Bitmeden önce size hatırlatırız. Paketinizi seçip ödemeyi yaparsanız kesintisiz devam edersiniz; seçmezseniz hesabınız silinmez, yalnız işlem yapılması durur. Verileriniz size aittir.'),
]


def calistir():
    # Emekli: ana sayfa artık doğrudan site/index.html olarak elle yönetiliyor.
    # Bu betik canlı sayfanın üzerine yazmasın diye hiçbir şey yapmadan çıkar.
    return 'emekli: index.html elle yönetiliyor, dosya değiştirilmedi'
    t = open(P, encoding='utf-8').read()
    if 'data-ana2612' in t:
        return 'zaten yapılmış'
    m, e = t.find('<main'), t.find('</main>')
    bas, s, son = t[:m], t[m:e], t[e:]
    acilis = s[:s.find('<section')]
    st = [x.start() for x in re.finditer(r'<section', s)]
    parca = [s[a:(st[i + 1] if i + 1 < len(st) else len(s))] for i, a in enumerate(st)]
    hero, ref = parca[0].split('</section>', 1)
    karsi, sektor, adim, et, usta, video, paket, gecis, sss = parca[1:10]
    assert 'karsilastirma' in karsi and 'z-et' in et and 'z-vl' in video and 'z-mini' in paket and 'id="sss"' in sss
    et = et.replace('<section class="z-sec z-et"><div class="z-o z-etg">', '<section class="z-sec z-et"><div class="z-o">' + SLG + '</div><div class="z-o z-etg">', 1)
    for ad in ('Başlangıç', 'Profesyonel', 'Tam Paket', 'Kurumsal'):
        paket = re.sub(r'(<h3>%s</h3>.*?<span class="z-yl">[^<]*</span>)' % re.escape(ad), r'\1<span class="km-pk">İlk 6 ay ücretsiz</span>', paket, count=1, flags=re.S)
    paket = paket.replace('<h2 class="z-h2">Dört paket, fiyatlar KDV dahil.</h2>', '<h2 class="z-h2">Dört paket, ilk 6 ay ücretsiz.</h2><p class="z-lead">Fiyatlar değişmedi ve KDV dahil. Kampanya tüm paketlerde: ilk 6 ay ücretsiz, sonraki 6 ay paket fiyatıyla; kurulum ücreti yok.</p>', 1)
    sss = sss.replace('<details><summary>Ücretsiz dönem bitince ne olur?</summary><p>Ücretsiz dönem bitmeden size hatırlatırız; bir paket seçersiniz, seçmezseniz hesabınız silinmez, yalnız işlem yapılması durur. Verileriniz size aittir.</p></details>', '')
    sss = sss.replace('<div class="z-sq">', '<div class="z-sq">' + ''.join('<details><summary>%s</summary><p>%s</p></details>' % q for q in SSS_YENI), 1)
    yeni = acilis + HERO + ref + KAMP + et + videolar() + sektor + adim + usta + paket + gecis + sss
    # baş: başlık, açıklama, stil, betik, SSS verisi
    bas = re.sub(r'<title>[^<]*</title>', '<title>Ücretsiz İnternet Sitesi ve E-Ticaret Sitesi | OnlineKaydet · İlk 6 Ay Ücretsiz</title>', bas, count=1)
    ac = 'Ücretsiz internet sitesi ve e-ticaret sitesi: ilk 6 ay ücretsiz, kurulum ücreti yok, kart bilgisi istenmez. Trendyol, Hepsiburada ve N11 siparişleri, stok, kasa ve servis takibi tek panelde.'
    bas = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % ac, bas, count=1)
    bas = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % ac, bas, count=1)
    mm = re.search(r'<script type="application/ld\+json">(\{[^<]*"FAQPage"[^<]*\})</script>', bas)
    if mm:
        d = json.loads(mm.group(1))
        d['mainEntity'] = [q for q in d['mainEntity'] if q['name'] != 'Ücretsiz dönem bitince ne olur?']
        d['mainEntity'] = [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in SSS_YENI] + d['mainEntity']
        bas = bas[:mm.start(1)] + json.dumps(d, ensure_ascii=False) + bas[mm.end(1):]
    bas = bas.replace('</head>', '<link rel="stylesheet" href="/v9/ana-kamp.css?v=1"></head>', 1)
    bas = bas.replace('</head>', '<link rel="stylesheet" href="/v9/kurumsal-onizleme.css?v=1"></head>', 1)
    son = son.replace('</body>', '<script src="/v9/ana-kamp.js?v=1" defer></script></body>', 1)
    open(P, 'w', encoding='utf-8').write(bas + yeni + son)
    return 'tamam'


if __name__ == '__main__':
    print(calistir())
