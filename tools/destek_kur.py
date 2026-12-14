#!/usr/bin/env python3
"""destek.html içeriğini kurar: arama, iletişim kanalları, konu rehberleri,
kısa videolar, kurulum adımları, destek talebi formu ve SSS. Tekrar çalıştırılabilir."""
import html, json, os, re

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(KOK, 'site')
WA = 'https://wa.me/905444444004?text=' + 'Merhaba%2C%20OnlineKaydet%20panelinde%20yard%C4%B1m%20istiyorum.'

GRUP = [
    ('Başlarken', ['bilgi-sifirdan-baslangic', 'bilgi-baslangic', 'bilgi-alan-adi', 'bilgi-web-sitesi-duzenleme']),
    ('Ürün, sipariş ve fatura', ['bilgi-urun-ekleme', 'bilgi-xml-ile-urun-aktarma', 'bilgi-pazaryerine-gonderme',
                                 'bilgi-siparis-ve-kargo', 'bilgi-toplu-fatura', 'bilgi-etiket-tasarimi']),
    ('Randevu, müşteri ve ekip', ['bilgi-randevu-ve-takvim', 'bilgi-musteri-yonetimi', 'bilgi-personel-ve-prim', 'bilgi-ilan-ekleme']),
    ('Restoran ve kafe', ['bilgi-yemek-menusu', 'bilgi-yemek-siparisleri', 'bilgi-menu-pazaryerine-gonderme']),
    ('Kasa, bağlantılar ve güvenlik', ['bilgi-kasa-ve-muhasebe', 'bilgi-entegrasyon-baglama', 'bilgi-ve-veri-guvenligi']),
]
VIDEO = [('ok-tanitim', 'OnlineKaydet’e genel bakış', '30 sn'),
         ('ok-randevu', 'Randevu ve iş takibi', '20 sn'),
         ('ok-eticaret', 'E-ticaret ve sipariş', '23 sn'),
         ('ok-web-sitesi', 'Web sitenizi düzenleme', '20 sn')]
KONU = ['Kurulum ve ilk gün', 'Ürün ekleme ve aktarma', 'Pazaryeri bağlantısı', 'Sipariş ve kargo',
        'Randevu ve takvim', 'Web sitesi ve alan adı', 'Fatura, kasa ve muhasebe', 'Paket ve ödeme', 'Diğer']
SSS = [
    ('Kurulum için teknik bilgi gerekir mi?', 'Hayır. Kurulumu birlikte yaparız; firma bilgilerinizi göndermeniz yeterli.'),
    ('İlk 6 ay gerçekten ücretsiz mi?', 'Evet. İlk 6 ay ücret alınmaz ve kart bilgisi istenmez. Kurulum ve veri aktarımı da bu süreye dahildir.'),
    ('Mevcut kayıtlarımı taşıyabilir miyim?', 'Evet. Excel ya da defter kayıtlarınızı, ürün listenizi ve müşteri bilgilerinizi birlikte aktarırız.'),
    ('Ürünü nasıl eklerim, pazaryerine nasıl gönderirim?', 'Ürünler ekranından tek tek ya da Excel ve XML ile eklersiniz; seçip “Pazaryerlerine gönder” dersiniz. Adım adım anlatım yukarıdaki rehberlerde.'),
    ('Restoranım için menüyü Yemeksepeti, Trendyol, Getir ve Migros’a gönderebilir miyim?', 'Trendyol Yemek’e fiyat ve satış durumu panelden gider; diğer platformlar için menü dosyasını indirip satıcı panelinden yüklersiniz. Siparişler dördünden de panele düşer.'),
    ('E-ticaret ve restoran ekranları herkeste görünür mü?', 'Hayır. Panel sektörünüze göre açılır: restoran ekranları restoran, kafe ve pastane hesaplarında, mağaza ekranları e-ticaret yapan hesaplarda görünür.'),
    ('Müşteriye SMS gidiyor mu?', 'Randevu, usta yolda ve servis tamamlandı adımlarında otomatik SMS gider. Kendi SMS sağlayıcı hesabınızı bağlarsınız.'),
    ('Şifremi unuttum, ne yapmalıyım?', 'Giriş ekranındaki şifre yenileme bağlantısını kullanın. Hesabınıza ulaşamıyorsanız WhatsApp’tan yazın.'),
    ('Fiş biçimini ve etiketleri değiştirebilir miyim?', 'Evet. Fişi Servis Ayarları’ndan, kargo etiketini ve QR menü kartını Etiket tasarımı ekranından düzenlersiniz.'),
    ('Verilerim güvende mi?', 'Oturum, yetki ve yedekleme ayrıntılarını bilgi ve veri güvenliği sayfasında anlattık. Verilerinizi istediğiniz zaman Excel olarak dışarı alabilirsiniz.'),
]


def meta(slug):
    s = open(os.path.join(SITE, slug + '.html'), encoding='utf-8').read()
    h1 = re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S).group(1)).strip()
    d = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))
    if len(d) > 110:
        d = d[:107].rsplit(' ', 1)[0] + '…'
    return h1, d


def e(t):
    return html.escape(t, quote=True)


def govde():
    p = ['<!--dsk--><div class="dsk">']
    # kahraman
    p.append('<section class="dsk-h" id="icerik"><div class="w"><div class="dsk-h-y"><p class="dsk-kr"><a href="/">Ana sayfa</a> / Destek</p>'
             '<h1>Size nasıl yardımcı olalım?</h1><p class="dsk-l">Aradığınız konuyu yazın, adım adım rehbere gidin. '
             'Rehber yetmezse ekran görüntüsüyle bize yazın, birlikte çözelim.</p>'
             '<form class="dsk-ara" action="/ara.html" role="search"><label class="gz" for="dsk-q">Rehberlerde ara</label>'
             '<input id="dsk-q" name="q" type="search" placeholder="Örneğin: ürün ekleme, alan adı, kargo etiketi" autocomplete="off">'
             '<button type="submit">Ara</button></form>'
             '<div class="dsk-pop"><span>Sık aranan:</span><a href="/bilgi-urun-ekleme.html">Ürün ekleme</a>'
             '<a href="/bilgi-alan-adi.html">Alan adı bağlama</a><a href="/bilgi-pazaryerine-gonderme.html">Pazaryeri</a>'
             '<a href="/bilgi-randevu-ve-takvim.html">Randevu</a></div></div>'
             '<figure class="dsk-h-f"><img src="https://images.pexels.com/photos/8681899/pexels-photo-8681899.jpeg?auto=compress&cs=tinysrgb&w=900" '
             'srcset="https://images.pexels.com/photos/8681899/pexels-photo-8681899.jpeg?auto=compress&cs=tinysrgb&w=600 600w, '
             'https://images.pexels.com/photos/8681899/pexels-photo-8681899.jpeg?auto=compress&cs=tinysrgb&w=900 900w, '
             'https://images.pexels.com/photos/8681899/pexels-photo-8681899.jpeg?auto=compress&cs=tinysrgb&w=1200 1200w" '
             'sizes="(max-width: 900px) 100vw, 520px" alt="Kulaklıkla destek veren çalışan" width="900" height="700" fetchpriority="high" decoding="async">'
             '</figure></div></section>')
    # kanallar
    p.append('<section class="dsk-k"><div class="w"><div class="dsk-kg">'
             f'<a class="dsk-kk wa" href="{WA}" rel="noopener" target="_blank"><b>WhatsApp’tan yazın</b>'
             '<span>Ekran görüntüsü gönderin, sorunu görerek yanıtlayalım.</span><i>Yazışmayı başlatın →</i></a>'
             '<a class="dsk-kk" href="#talep"><b>Destek talebi bırakın</b><span>Konuyu seçip kısaca anlatın, sizi arayalım.</span><i>Forma gidin →</i></a>'
             '<a class="dsk-kk" href="tel:+905444444004"><b>Telefonla arayın</b><span>Kurulum ve kullanım sorularınız için doğrudan konuşalım.</span><i>Hemen arayın →</i></a>'
             '<a class="dsk-kk" href="/bilgi-bankasi.html"><b>Bilgi bankası</b><span>Panelin her ekranı için adım adım, resimli anlatımlar.</span><i>Rehberlere gidin →</i></a>'
             '</div></div></section>')
    # rehberler
    p.append('<section class="dsk-r"><div class="w"><h2>Konuya göre rehberler</h2><p class="dsk-alt">Her rehber panelde tıklayacağınız ekranları sırayla gösterir.</p><div class="dsk-rg">')
    for ad, liste in GRUP:
        p.append(f'<div class="dsk-rk"><h3>{e(ad)}</h3><ul>')
        for sl in liste:
            if not os.path.exists(os.path.join(SITE, sl + '.html')):
                continue
            h1, d = meta(sl)
            p.append(f'<li><a href="/{sl}.html"><b>{e(h1)}</b><span>{e(d)}</span></a></li>')
        p.append('</ul></div>')
    p.append('</div></div></section>')
    # videolar
    p.append('<section class="dsk-v"><div class="w"><h2>Kısa videolar</h2><p class="dsk-alt">Paneli birkaç saniyede tanıyın. Videolar sessizdir.</p><div class="dsk-vg">')
    for ad, bas, sure in VIDEO:
        p.append(f'<figure><video controls muted playsinline preload="none" poster="/v9/video/{ad}.jpg" width="640" height="360">'
                 f'<source src="/v9/video/{ad}.mp4" type="video/mp4"></video><figcaption><b>{e(bas)}</b><span>{sure}</span></figcaption></figure>')
    p.append('</div></div></section>')
    # kurulum
    p.append('<section class="dsk-a"><div class="w"><h2>Kurulum nasıl ilerler?</h2><ol class="dsk-ag">'
             '<li><b>Hesabınızı açın</b><span>Ücretsiz deneme formunu doldurun, sektörünüzü seçin.</span></li>'
             '<li><b>Bilgilerinizi gönderin</b><span>Firma bilgileri, logonuz ve varsa ürün ya da müşteri listeniz.</span></li>'
             '<li><b>Birlikte kuralım</b><span>Temanızı seçer, kayıtlarınızı aktarır, ekranları işinize göre açarız.</span></li>'
             '<li><b>Yayına alın</b><span>Siteniz kendi alan adınızda açılır, randevu ve siparişler panele düşer.</span></li>'
             '</ol><p class="dsk-alt">Hiç bilmeden başlıyorsanız <a href="/bilgi-sifirdan-baslangic.html">ilk gün rehberi</a> her adımı ekran ekran anlatır.</p></div></section>')
    # form
    sec = ''.join(f'<option>{e(k)}</option>' for k in KONU)
    p.append('<section class="dsk-t" id="talep"><div class="w"><div class="dsk-tg"><div><h2>Destek talebi bırakın</h2>'
             '<p>Konuyu seçin ve kısaca anlatın. Talebiniz ekibimize düşer, sizi arayarak birlikte çözeriz.</p>'
             '<ul class="dsk-ip"><li>Hata mesajını olduğu gibi yazın.</li><li>Hangi ekranda olduğunuzu belirtin.</li>'
             '<li>Ekran görüntüsünü WhatsApp’tan iletebilirsiniz.</li></ul></div>'
             '<div class="frm" data-form="destek-talebi"><div><label for="d1">Ad soyad</label><input id="d1" autocomplete="name"></div>'
             '<div><label for="d2">Telefon</label><input id="d2" type="tel" autocomplete="tel"></div>'
             '<div><label for="d3">Firma adı</label><input id="d3" autocomplete="organization"></div>'
             f'<div><label for="d4">Konu türü</label><select id="d4"><option>Seçiniz</option>{sec}</select></div>'
             '<div class="tam"><label for="d5">Mesajınız</label><textarea id="d5" rows="4"></textarea></div>'
             '<a class="bt" href="#">Talebi gönderin</a><small>Bilgileriniz yalnızca destek için kullanılır (KVKK).</small></div>'
             '</div></div></section>'
             '<script>(function(){var k=document.getElementById("d4");if(!k)return;k.addEventListener("change",function(){'
             'window.OK_CTX=Object.assign(window.OK_CTX||{},{konu:k.value==="Seçiniz"?"":k.value})})})();</script>')
    # sss
    p.append('<section class="dsk-s" id="sss"><div class="w"><h2>Sık sorulan sorular</h2><div class="dsk-sl">')
    for k, (s, c) in enumerate(SSS):
        c = c.replace('bilgi ve veri güvenliği sayfasında', '<a href="/bilgi-ve-veri-guvenligi.html">bilgi ve veri güvenliği</a> sayfasında')
        p.append(f'<details{" open" if k == 0 else ""}><summary>{e(s)}</summary><p>{c}</p></details>')
    p.append('</div></div></section></div><!--/dsk-->')
    return ''.join(p)


def main():
    f = os.path.join(SITE, 'destek.html')
    s = open(f, encoding='utf-8').read()
    i = s.find('<main>') + len('<main>')
    j = s.find('</main>')
    s = s[:i] + govde() + s[j:]
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in SSS]}
    s = re.sub(r'<script type="application/ld\+json" id="dsk-ld">.*?</script>\n?', '', s, flags=re.S)
    s = s.replace('</head>', '<script type="application/ld+json" id="dsk-ld">' + json.dumps(faq, ensure_ascii=False) + '</script>\n</head>', 1)
    s = re.sub(r'<meta name="description" content="[^"]*">',
               '<meta name="description" content="OnlineKaydet destek merkezi: rehberlerde arayın, kısa videoları izleyin, WhatsApp’tan yazın ya da destek talebi bırakın. Kurulum, ürün, sipariş, randevu ve alan adı rehberleri.">', s, count=1)
    s = re.sub(r'<title>[^<]*</title>', '<title>Destek merkezi: rehberler, videolar ve iletişim | OnlineKaydet</title>', s, count=1)
    open(f, 'w', encoding='utf-8').write(s)
    print('destek.html kuruldu')


if __name__ == '__main__':
    main()
