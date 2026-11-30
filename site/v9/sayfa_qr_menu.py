# -*- coding: utf-8 -*-
"""Ücretsiz QR menü oluşturucu (qr-menu-olusturucu.html) ve menü görüntüleme sayfası (m.html)."""
import os
from kabuk_sayfa import yaz, ld, sss_ld, yol_ld, sss_html, hero, SITE, URL

SLUG = 'qr-menu-olusturucu.html'
AD = 'QR menü oluşturucu'
TITLE = 'Ücretsiz QR Menü Oluşturucu: Menü Hazırla, Masa Kartı Yazdır | OnlineKaydet'
DESC = ('Ücretsiz QR menü oluşturucu: restoran ve kafe menünüzü yazın, karekodu PNG ya da SVG indirin, masa numaralı '
        'kartları ve A4 fiyat listesini yazdırın. Üyelik yok, süresi dolmaz.')

SSS = [
    ('QR menü ücretsiz mi, süresi doluyor mu?',
     'Ücretsizdir ve kayıt istemez. Menü bağlantının içine yazıldığı için bir aboneliğe ya da yönlendirme sunucusuna bağlı değildir; süresi dolmaz.'),
    ('Fiyat değişince ne yapmalıyım?',
     'Bu araçta menü karekodun içindedir. Fiyat değişince yeni kod oluşturup kartları yeniden basmanız gerekir. '
     'Basılı kartı değiştirmeden menüyü güncellemek isterseniz OnlineKaydet panelindeki QR menüyü kullanabilirsiniz; orada karekod sabit kalır, menü panelden değişir.'),
    ('Menü bilgilerim nerede saklanıyor?',
     'Menü sunucumuza gönderilmez. Bağlantıda # işaretinden sonraki kısma sıkıştırılarak yazılır; tarayıcılar bu kısmı sunucuya iletmez. '
     'Düzenlemeye devam edebilmeniz için yalnızca bu cihazdaki tarayıcıda saklanır.'),
    ('Kaç ürün ekleyebilirim?',
     'Karekod okunaklı kaldığı sürece. Kısa açıklamalarla 40 civarı ürün rahat sığar; kod yoğunlaştığında araç uyarır ve en küçük baskı boyutunu söyler. '
     'Çok uzun menülerde kendi bağlantınızı (PDF ya da web sitesi) seçin.'),
    ('Masa numaralı kart nasıl çalışır?',
     'Masa sayısını yazdığınızda her masa için ayrı kart çıkar ve menü açıldığında üstte masa numarası görünür. Bu ücretsiz sürümde masadan sipariş alınmaz, numara bilgi amaçlıdır.'),
    ('QR menü tek başına yeterli mi?',
     'Hayır. 11 Ekim 2025’te değişen Fiyat Etiketi Yönetmeliği’ne göre yiyecek-içecek işletmeleri fiyat listesini karekodla da sunabilir; '
     'ancak tüketici isterse fiyat listesini fiziksel olarak göstermek zorundadır. Bu yüzden araç aynı menüyü A4 fiyat listesi olarak da yazdırır.'),
]


def govde():
    fs = '''<section class="sf" id="sf"><div class="w sf-g"><form class="sf-form" id="qm-form" onsubmit="return false" aria-label="QR menü">
<fieldset><legend>Menü türü</legend><div class="sf-f"><label for="qm-tur">Karekod neyi açsın?</label><select id="qm-tur" name="tur"><option value="olustur">Burada hazırladığım menüyü</option><option value="baglanti">Elimdeki menü bağlantısını (PDF, site, Instagram)</option></select></div></fieldset>
<fieldset><legend>İşletme</legend><div class="sf-f"><label for="qm-ad">İşletme adı</label><input id="qm-ad" name="ad" maxlength="50" autocomplete="organization"></div>
<div data-qm="olustur"><div class="sf-r"><div class="sf-f"><label for="qm-alt">Alt yazı</label><input id="qm-alt" name="alt" maxlength="70" placeholder="Örn. Kahvaltı · ev yemekleri"></div><div class="sf-f"><label for="qm-renk">Renk</label><select id="qm-renk" name="renk"><option value="bordo">Bordo</option><option value="zeytin">Zeytin yeşili</option><option value="lacivert">Lacivert</option><option value="kahve">Kahverengi</option><option value="siyah">Siyah</option></select></div></div></div>
<div data-qm="baglanti" hidden><div class="sf-f"><label for="qm-url">Menü bağlantısı</label><input id="qm-url" name="url" type="url" inputmode="url" placeholder="https://"></div></div></fieldset>
<fieldset data-qm="olustur"><legend>Menü</legend><div id="qm-bolumler"></div><div class="sf-ac"><button type="button" class="sf-k" id="qm-bolum-ekle">+ Bölüm ekle</button><button type="button" class="sf-k" id="qm-temizle">Menüyü boşalt</button></div><p class="sf-not">Fiyatı yalnızca rakamla yazın (örn. 180), ₺ işareti kendiliğinden eklenir. Açıklamaya gramaj ya da içerik yazabilirsiniz.</p></fieldset>
<fieldset><legend>Masa kartı</legend><div class="sf-r"><div class="sf-f"><label for="qm-masa">Masa sayısı</label><input id="qm-masa" name="masa" type="number" min="0" max="60" value="8" inputmode="numeric"></div><div class="sf-f"><label for="qm-kart-yazi">Karttaki yazı</label><input id="qm-kart-yazi" name="kart" maxlength="40" value="Menü için kareyi okutun"></div></div><p class="sf-not">0 yazarsanız masa numarasız 4 kart basılır. Kendi bağlantınızı seçtiyseniz kartlar numarasız çıkar.</p></fieldset>
<fieldset><legend>Önceki menüyü düzenleyin</legend><div class="sf-f"><label for="qm-yukle">Menü bağlantınızı yapıştırın</label><input id="qm-yukle" name="yukle" placeholder="https://onlinekaydet.com/m.html#…"></div><button type="button" class="sf-k" id="qm-yukle-bt">Menüyü yükle</button><p class="sf-not" id="qm-yukle-not" aria-live="polite"></p></fieldset>
</form>
<div class="sf-on"><div class="sf-onb"><span>Telefonda böyle görünür</span><span></span></div><div class="qm-tel"><div id="qm-onizle"></div></div>
<div class="qm-cikis"><div><p class="qm-durum" id="qm-durum" aria-live="polite"></p><p class="qm-bag" id="qm-bag"></p><div class="qm-bt"><button type="button" class="sf-k" id="qm-kopya">Bağlantıyı kopyala</button><button type="button" class="sf-k" id="qm-ac">Menüyü aç</button></div></div><div class="qm-kod" id="qm-kod"></div></div>
<div class="qm-bt"><button type="button" class="sf-k p" id="qm-kart-bt">Masa kartlarını yazdır</button><button type="button" class="sf-k" id="qm-a4">A4 fiyat listesi yazdır</button><button type="button" class="sf-k" id="qm-png">PNG indir</button><button type="button" class="sf-k" id="qm-svg">SVG indir</button></div>
<div class="sf-cta"><b>Kartı değiştirmeden menüyü güncelleyin</b><p>Panelde QR menü sabit bir bağlantıya bağlıdır: fiyatı panelden değiştirirsiniz, masadaki kart aynı kalır. Ürün fotoğrafları, logolu masa kartı tasarımı ve Trendyol Yemek fiyat güncellemesi de aynı yerde.</p><a href="/lokanta-siparis-rezervasyon-programi.html">Restoran programını inceleyin</a></div></div></div></section>'''
    # buton kimliklerini betikle eşleştir
    fs = fs.replace('id="qm-kart-bt"', 'id="qm-kart"').replace('id="qm-yukle-bt"', 'id="qm-yukle"').replace('<input id="qm-yukle" name="yukle"', '<input id="qm-yukle-in" name="yukle"').replace('<label for="qm-yukle">', '<label for="qm-yukle-in">')
    adim = ('<section class="kk"><div class="w"><h2>QR menü 4 adımda hazır</h2><ol class="qmh">'
            '<li><b>Menüyü yazın.</b> Bölüm ekleyin (Kahvaltı, Ana yemekler, İçecekler), altına ürün ve fiyatı girin.</li>'
            '<li><b>Önizlemeye bakın.</b> Sağdaki telefon ekranı, müşterinin göreceği menüdür; bölümler üstte kaydırılabilir düğme olarak çıkar.</li>'
            '<li><b>Karekodu okutun.</b> Kendi telefonunuzla deneyin; menü açılıyorsa kod doğrudur.</li>'
            '<li><b>Kartları basın.</b> “Masa kartlarını yazdır” A4’e dört kart basar, kesip masaya koyarsınız. Fiyat listesini de A4 basıp girişe asın.</li></ol></div></section>')
    kars = ('<section class="kk t"><div class="w"><h2>Ücretsiz araç mı, paneldeki QR menü mü?</h2><div class="kt p">'
            '<div class="r h"><b>Özellik</b><span>Bu araç</span><span>OnlineKaydet paneli</span></div>'
            '<div class="r"><b>Fiyat değişince</b><span>Yeni kod, yeni kart</span><span>Panelden değişir, kart aynı kalır</span></div>'
            '<div class="r"><b>Ürün fotoğrafı</b><span>Yok</span><span>Var, ürün kaydından gelir</span></div>'
            '<div class="r"><b>Masa kartı</b><span>Sade tasarım, masa numaralı</span><span>Logolu, 5 hazır stil, renk ve yazı tipi seçimi</span></div>'
            '<div class="r"><b>Web sitesi</b><span>Yok</span><span>Aynı menü sitenizde de görünür</span></div>'
            '<div class="r"><b>Yemek platformları</b><span>Yok</span><span>Trendyol Yemek’e fiyat ve satış durumu; Yemeksepeti, Getir ve Migros için menü dosyası</span></div>'
            '<div class="r"><b>Ücret</b><span>Ücretsiz</span><span>Web sitesi olan paketlerde; ilk 6 ay ücretsiz deneme</span></div></div>'
            '<p class="mini">Panel ekranında masa kartı tasarımı:</p>'
            '<figure class="qmf"><img src="/v9/img/panel-lokanta-etiket.webp" alt="OnlineKaydet panelinde restoran QR masa kartı tasarım ekranı, logolu iki kart önizlemesi" width="1200" height="791" loading="lazy"></figure></div></section>')
    yasal = ('<section class="kk"><div class="w"><h2>QR menü ve fiyat listesi kuralları</h2>'
             '<p>11 Ekim 2025’te değişen Fiyat Etiketi Yönetmeliği ile lokanta, kafe ve pastaneler fiyat listesini karekodla da sunabiliyor. '
             'Ancak tüketici isterse fiyat listesinin fiziksel olarak gösterilmesi gerekiyor. Bu araçtaki “A4 fiyat listesi yazdır” düğmesi bu yüzden var.</p>'
             '<p>Tarım ve Orman Bakanlığı da menülerde içerik ve kalori bilgisine yönelik kademeli bir düzenleme başlattı. Ürün açıklamasına gramaj ve içerik yazabilirsiniz; '
             'işletmenize düşen yükümlülükler için bakanlık duyurularını takip edin.</p>'
             '<p class="mini">Kaynak: <a href="https://ticaret.gov.tr/haberler/fiyat-etiketinde-yeni-donem-basliyor" rel="noopener" target="_blank">Ticaret Bakanlığı, “Fiyat etiketinde yeni dönem başlıyor”</a>. Bu bilgi hukuki danışmanlık değildir.</p></div></section>')
    ipucu = ('<section class="kk t"><div class="w"><h2>Masa kartı için baskı ipuçları</h2><ul>'
             '<li>Araç, kodun yoğunluğuna göre en küçük baskı boyutunu yazar; masada bunun altına inmeyin.</li>'
             '<li>Mat kâğıt ya da mat laminasyon kullanın; parlak yüzey ışığı yansıtıp okumayı zorlaştırır.</li>'
             '<li>Kartı masanın ortasına, eğik bir standa koyun; düz yatan kart lekelenir ve zor okunur.</li>'
             '<li>Başkasının kartın üstüne sahte kod yapıştırmasına karşı kartları ara ara kontrol edin.</li></ul></div></section>')
    return (hero([('Ücretsiz araçlar', 'ucretsiz-araclar.html')], AD, 'Ücretsiz QR menü oluşturucu',
                 'Restoran, kafe ya da pastane menünüzü yazın; karekodu indirin, masa numaralı kartları ve A4 fiyat listesini yazdırın. '
                 'Üyelik yok, abonelik yok. Menü bağlantının içine yazıldığı için süresi dolmaz.',
                 [('Menüyü hazırlayın', '#sf'), ('Paneli ücretsiz deneyin', '/demo.html')])
            + '<style>.qmh{max-width:760px;line-height:1.7;padding-left:22px}.qmh li{margin-bottom:8px}.qmf{margin:12px 0 0;max-width:980px}.qmf img{width:100%;height:auto;border-radius:12px;border:1px solid #d9dce6}</style>'
            + fs + adim + kars + yasal + ipucu + '<!--ua--><!--/ua-->' + sss_html(SSS))


def uret():
    ldler = [ld({"@context": "https://schema.org", "@type": "WebApplication", "name": "Ücretsiz QR menü oluşturucu", "url": URL + '/' + SLUG,
                 "applicationCategory": "BusinessApplication", "operatingSystem": "Web",
                 "offers": {"@type": "Offer", "price": "0", "priceCurrency": "TRY"}, "inLanguage": "tr-TR"}),
             sss_ld(SSS), yol_ld([('Ücretsiz araçlar', 'ucretsiz-araclar.html')], SLUG, AD)]
    yaz(SLUG, TITLE, DESC, govde(), ldler, css=['/v9/servis-fisi.css?v=2', '/v9/qr-menu.css?v=1'],
        js=['/v9/lib-qrcode.js?v=1', '/v9/qr-menu-ortak.js?v=1', '/v9/qr-menu.js?v=1'])
    # menü görüntüleme sayfası: restoranın menüsü, bizim site menüsü olmadan, arama motorlarına kapalı
    m = '''<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Menü</title><meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer"><meta name="theme-color" content="#8a1c2b">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="stylesheet" href="/v9/qr-menu.css?v=1">
<style>html,body{margin:0;background:#fbf8f3}.qm{max-width:640px;margin:0 auto;min-height:100vh}.qm-alt{text-align:center;font:13px/1.5 -apple-system,Segoe UI,Roboto,Arial,sans-serif;color:#7a7266;padding:22px 16px 30px}.qm-alt a{color:#7a7266}.qm-hata{max-width:520px;margin:0 auto;padding:60px 22px;font:16px/1.6 -apple-system,Segoe UI,Roboto,Arial,sans-serif;color:#333;text-align:center}</style></head>
<body><main id="menu"><noscript><p class="qm-hata">Menüyü görmek için tarayıcınızda JavaScript açık olmalıdır.</p></noscript></main>
<p class="qm-alt">Bu menü <a href="/qr-menu-olusturucu.html">OnlineKaydet ücretsiz QR menü oluşturucu</a> ile hazırlandı. Fiyatlar işletme tarafından yazılmıştır.</p>
<script src="/v9/qr-menu-ortak.js?v=1"></script><script>
(function(){var k=document.getElementById('menu');QRMenu.coz(location.hash).then(function(m){k.innerHTML=QRMenu.ciz(m);document.title=(m.ad||'Menü')+' · Menü';var r=QRMenu.RENK[m.renk];if(r)document.querySelector('meta[name=theme-color]').content=r;},function(){k.innerHTML='<p class="qm-hata">Menü bulunamadı. Karekodu yeniden okutun ya da işletmeden basılı fiyat listesini isteyin.</p>';});})();
</script></body></html>'''
    open(os.path.join(SITE, 'm.html'), 'w', encoding='utf-8').write(m)
    return [SLUG]


if __name__ == '__main__':
    print(uret())
