# -*- coding: utf-8 -*-
"""Yerel teslimat yapan perakende sektörlerinin mağaza temaları (market, çiçekçi, pastane).
Mağaza motoru eshop.build ile aynıdır; farkı kargo yerine kurye ve teslimat saati dili (loc) ile
bozulabilir ürünlere uygun iade metinleridir. Fotoğraflar Pexels'in ücretsiz lisanslı fotoğraflarıdır."""
from eshop_data import REN

MKT = {
    'cats': [('sebze', 'Meyve ve sebze', 15279910), ('kahvalti', 'Kahvaltılık', 40537794), ('sarkuteri', 'Zeytin ve peynir', 4096837), ('firin', 'Ekmek ve fırın', 20717982)],
    'free': 750, 'fee': 39, 'fast': 29, 'cod': 0,
    'spl': ('Miktar', 'Menşei'),
    'u': ['Sabah halden, aynı gün raftan', 'Beğenmediğiniz ürünü kuryeye geri verin', 'Soğuk zincirle, kendi kuryemizle teslim'],
    'p': [
        (1, 'Salkım domates', 'sebze', 54, 0, 11895396, '1 kg · Antalya', 'Çok satan', '50% 50%', 'Dalında olgunlaşmış, sulu salkım domates. Salata ve kahvaltı için her sabah halden alıyoruz.', 'K'),
        (2, 'Kapya biber', 'sebze', 46, 59, 38285922, '500 g · Bursa', '', '50% 50%', 'Etli, tatlı kapya biber. Közlemek ve dolma için ideal.', ''),
        (3, 'Yeşil ve sarı dolmalık biber', 'sebze', 42, 0, 10847032, '500 g · Antalya', '', '50% 50%', 'Kalın etli dolmalık biber; dolma, sote ve fırın yemekleri için.', ''),
        (4, 'Bahçe sepeti: domates, biber, patlıcan', 'sebze', 149, 0, 19534771, '3 kg · karışık', 'Yeni', '50% 50%', 'Haftalık yemekler için domates, sivri biber ve patlıcandan oluşan karışık sepet.', ''),
        (5, 'Mevsim meyve sepeti', 'sebze', 189, 219, 37022356, '3 kg · nar, elma, portakal', '', '50% 50%', 'Nar, elma, portakal ve greyfurttan oluşan mevsim sepeti. Ürünler mevsime göre değişir.', ''),
        (6, 'Mandalina ve portakal', 'sebze', 89, 0, 15626438, '2 kg · Mersin', '', '50% 50%', 'Bol sulu Mersin mandalinası ve sıkmalık portakal.', 'K'),
        (7, 'Gezen tavuk yumurtası', 'kahvalti', 135, 0, 40537794, '15’li · L boy', 'Çok satan', '50% 50%', 'Köy tipi çiftlikten haftada iki kez gelen, kahverengi kabuklu gezen tavuk yumurtası.', ''),
        (8, 'Organik yumurta', 'kahvalti', 119, 0, 31679608, '10’lu · M boy', '', '50% 50%', 'Organik sertifikalı çiftlikten, kâğıt viyolde.', ''),
        (9, 'Günlük süt, cam şişede', 'kahvalti', 64, 0, 5946724, '1 L · tam yağlı', 'Yeni', '50% 50%', 'Her sabah sağılan, pastörize günlük süt. Boş şişeyi bir sonraki siparişte kuryeye verin, depozito iade edilir.', ''),
        (10, 'Tereyağı', 'kahvalti', 149, 0, 8188934, '250 g · Trabzon', '', '50% 50%', 'Yayık tereyağı; kahvaltıda ve yemeklerde.', ''),
        (11, 'Siyah zeytin', 'sarkuteri', 129, 149, 4096837, '500 g · Gemlik', 'Çok satan', '50% 50%', 'Az tuzlu, yağlı sele zeytin. Açık olarak tartılır, vakumlu poşette gelir.', ''),
        (12, 'Yeşil kırma zeytin', 'sarkuteri', 109, 0, 12474258, '500 g · Ayvalık', '', '50% 50%', 'Limon ve zeytinyağıyla hazırlanmış kırma zeytin.', ''),
        (13, 'Klasik beyaz peynir', 'sarkuteri', 219, 0, 6128854, '500 g · tam yağlı', '', '50% 50%', 'Altı ay olgunlaştırılmış, tam yağlı inek peyniri. Dilimlemeye ve ufalamaya uygun.', ''),
        (14, 'Köy ekmeği', 'firin', 45, 0, 20717982, '750 g · ekşi mayalı', '', '50% 50%', 'Mahalle fırınımızdan her sabah 07.00’de gelen ekşi mayalı köy ekmeği.', ''),
        (15, 'Susamlı sandviç ekmeği', 'firin', 55, 0, 36241607, '4’lü · susamlı', '', '50% 50%', 'Yumuşak içli, susam ve çörekotlu küçük ekmekler.', ''),
    ],
}
OPT_MK = {'K': [{'n': 'Miktar', 'v': ['500 g', '1 kg', '2 kg']}]}

CIC = {
    'cats': [('buket', 'Buketler', 28205918), ('gul', 'Güller', 38160259), ('saksi', 'Saksı çiçekleri', 5714450), ('aranjman', 'Kutu ve vazo', 31860719)],
    'free': 1000, 'fee': 79, 'fast': 99, 'cod': 0,
    'spl': ('İçerik', 'Boy'),
    'u': ['Teslimattan önce fotoğrafını WhatsApp’tan gönderiyoruz', 'Ücretsiz not kartı', 'Solgun çiçeği aynı gün yeniliyoruz'],
    'p': [
        (1, 'Kırmızı gül buketi', 'gul', 1450, 1650, 38160259, '11 kırmızı gül · kraft kâğıt', 'Çok satan', '50% 45%', 'Uzun saplı kırmızı güller, okaliptüs yaprakları ve kraft kâğıtla. Gül sayısını aşağıdan seçebilirsiniz.', 'G'),
        (2, 'Pembe gül buketi', 'gul', 1290, 0, 38323759, '11 pembe gül · kâğıt sargı', '', '50% 50%', 'Açık pembe güller, doğal kâğıt sargıda.', 'G'),
        (3, 'Kırmızı ve beyaz gül buketi', 'gul', 1590, 0, 13065399, '15 gül · okaliptüs', 'Yeni', '50% 50%', 'Kırmızı ve beyaz güller okaliptüs yapraklarıyla.', 'G'),
        (4, 'Gül ve kır çiçekleri buketi', 'buket', 1190, 0, 4238349, 'Gül, kır çiçekleri', '', '50% 50%', 'Pudra ve şeftali rengi güllerle mevsimin kır çiçeklerinden hazırlanan buket.', 'B'),
        (5, 'Ayçiçeği ve papatya buketi', 'buket', 890, 990, 28205918, 'Ayçiçeği, papatya, kır çiçekleri', 'Çok satan', '50% 50%', 'Yaz renklerinde ayçiçeği ve papatyalar, mor kâğıt sargıda.', 'B'),
        (6, 'Gazete kâğıdında ayçiçekleri', 'buket', 790, 0, 39904755, '5 ayçiçeği · gazete sargı', '', '50% 50%', 'Sade ve neşeli bir buket: beş iri ayçiçeği, gazete kâğıdına sarılı.', 'B'),
        (7, 'Renkli lale demeti', 'buket', 690, 0, 30734753, '15 lale · mevsimlik', 'Yeni', '50% 50%', 'Mevsiminde renk renk laleler. Kış ve bahar aylarında satıştadır.', 'B'),
        (8, 'Beyaz orkide, cam saksıda', 'saksi', 1350, 0, 5714450, 'Tek dal · cam saksı', 'Çok satan', '50% 50%', 'Beyaz falanopsis orkide, cam saksıda. Haftada bir kez, saksıyı suya batırarak sulayın.', ''),
        (9, 'Pembe orkide', 'saksi', 1250, 1390, 12069513, 'Tek dal · seramik saksı', '', '50% 50%', 'Pembe falanopsis orkide, beyaz seramik saksıda.', ''),
        (10, 'Çift dal beyaz orkide', 'saksi', 1690, 0, 35961189, 'Çift dal · ahşap saksı', '', '50% 50%', 'İki dallı beyaz orkide, ahşap saksıda. Ofis ve açılış hediyesi olarak sık tercih ediliyor.', ''),
        (11, 'Kutuda pembe şakayık', 'aranjman', 1890, 0, 31860719, 'Şakayık · hediye kutusu', 'Yeni', '50% 50%', 'Pembe şakayıklar, kapaklı hediye kutusunda. Şakayık mayıs ve haziranda bulunur; diğer aylarda gülle hazırlanır.', ''),
        (12, 'Vazoda gül ve şakayık aranjmanı', 'aranjman', 1990, 2290, 36133849, 'Gül, şakayık · vazo dahil', '', '50% 50%', 'Gül, şakayık ve yeşilliklerden geniş aranjman. Vazo hediyedir.', ''),
    ],
}
OPT_C = {
    'G': [{'n': 'Gül sayısı', 'v': ['11', '21', '31']}],
    'B': [{'n': 'Boy', 'v': ['Standart', 'Büyük']}],
}

PAS = {
    'cats': [('pasta', 'Yaş pasta', 8104140), ('baklava', 'Baklava', 37336809), ('tart', 'Tart ve cheesecake', 13918179), ('firin', 'Fırından', 38975930)],
    'free': 900, 'fee': 59, 'fast': 79, 'cod': 0,
    'spl': ('Boy', 'İçerik'),
    'u': ['Pastalar sipariş günü sabah hazırlanır', 'Pastaya yazı ücretsiz', 'Soğuk taşıma kutusuyla teslim'],
    'p': [
        (1, 'Meyveli çikolatalı pasta', 'pasta', 1150, 0, 8104140, '6–8 kişilik · çikolata, frambuaz', 'Çok satan', '50% 50%', 'Çikolatalı pandispanya, bitter ganaj ve taze orman meyveleri. Pastanın üstüne yazı yazdırmak için sipariş notuna ekleyin.', 'P'),
        (2, 'Çikolatalı yaş pasta', 'pasta', 950, 1090, 10594796, '6–8 kişilik · sütlü çikolata', '', '50% 50%', 'Sütlü çikolatalı krema ve renkli şeker süslemeli, çocuk doğum günlerinin favorisi.', 'P'),
        (3, 'Çilekli pasta', 'pasta', 1050, 0, 17929133, '6–8 kişilik · çilek, krema', 'Yeni', '50% 50%', 'Vanilyalı pandispanya, taze çilek ve hafif krema.', 'P'),
        (4, 'Çilekli beyaz pasta', 'pasta', 1100, 0, 40450580, '8–10 kişilik · çilek, vanilya', '', '50% 50%', 'Beyaz krema kaplı, üstü taze çileklerle süslü kutlama pastası.', 'P'),
        (5, 'Fıstıklı baklava', 'baklava', 1400, 0, 37336809, '1 kg · Antep fıstığı', 'Çok satan', '50% 50%', 'Tereyağıyla, 40 kat elde açılan yufkayla hazırlanan fıstıklı baklava. Tepsiden kesilip kutulanır.', 'K'),
        (6, 'Yuvarlak tepsi fıstıklı baklava', 'baklava', 2650, 0, 37376149, '2 kg · tepsi', '', '50% 50%', 'Bayram ve misafir sofraları için tepsiyle gönderilen fıstıklı baklava.', ''),
        (7, 'Ev usulü baklava', 'baklava', 1100, 1250, 34776704, '1 kg · ceviz, fıstık', '', '50% 50%', 'İnce yufka, az şerbet; ev baklavası tadında.', 'K'),
        (8, 'Meyveli mini tart', 'tart', 540, 0, 13918179, '6’lı kutu · mevsim meyveleri', '', '50% 50%', 'Tereyağlı tart hamuru, vanilyalı krema ve mevsim meyveleri.', ''),
        (9, 'Çilekli tart', 'tart', 620, 0, 703115, '20 cm · 6 kişilik', 'Yeni', '50% 50%', 'Bütün çilekli tart, elma dilimleri ve naneyle.', ''),
        (10, 'Frambuazlı cheesecake', 'tart', 175, 0, 4051730, 'Dilim · frambuaz', '', '50% 50%', 'Fırında pişmiş klasik cheesecake, frambuaz sosu ile.', ''),
        (11, 'Tereyağlı kruvasan', 'firin', 260, 0, 38975930, '4’lü · tereyağlı', '', '50% 50%', 'Üç gün dinlendirilen hamurdan, katmerli tereyağlı kruvasan. Sabah fırından çıkar.', ''),
        (12, 'Karışık kruvasan kutusu', 'firin', 340, 0, 4828315, '6’lı · sade, çikolatalı, pudra şekerli', '', '50% 50%', 'Sade, çikolatalı ve pudra şekerli kruvasanlardan karışık kahvaltı kutusu.', ''),
    ],
}
OPT_P = {
    'P': [{'n': 'Kişi sayısı', 'v': ['6–8 kişilik', '10–12 kişilik', '14–16 kişilik']}],
    'K': [{'n': 'Gramaj', 'v': ['500 g', '1 kg', '2 kg']}],
}

_LOC_RET = 'Gıda ürünlerinde iade alınmaz. Teslimatta bozuk ya da eksik ürün çıkarsa kuryeye geri verin ya da aynı gün bize yazın; ürünü yeniler ya da ücretini iade ederiz.'

PERAKENDE = [
    dict(key='taze', slug='r01-taze-market', name='Taze Market', letter='T', sector='market', data=MKT, opt=OPT_MK,
         gf='family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=Manrope:wght@400;500;600;700', fd="'Bricolage Grotesque',sans-serif", fb="'Manrope',sans-serif",
         css=dict(bg='#ffffff', sf='#f2f0e9', card='#ffffff', ink='#18201b', mut='#5d655f', ln='#e3e1d8', ac='#d23a26', aci='#ffffff', dk='#173b26', dki='#f3f1ea',
                  hw='800', ht='-.025em', r='12px', rb='8px', pa='1/1', sale='#d23a26', hrbg='#f2f0e9', rh='12px', kta='1/1', ey='#173b26', star='#e0a100'),
         extra='.ann{background:#173b26;color:#f3f1ea}.hrt h1 em{font-style:normal;color:var(--ac)}.hr .hri{aspect-ratio:4/3.4;min-height:0}.hr .hri img{border-radius:var(--r)}'
               '.kt a{aspect-ratio:auto;background:var(--sf)}.kt img{aspect-ratio:1/1;height:auto}.kt span{position:static;background:none;color:var(--ink);padding:12px 14px}.kt h3{color:var(--ink);font-size:1.05rem}.kt small{color:var(--mut)}'
               '.cmp{background:#173b26;color:#f3f1ea}.cmp .btn{background:var(--ac);border-color:var(--ac)}.prk{background:var(--sf)}',
         head='l', hero='split', hero_img=8900041,
         tag=('Bugün 20.00’ye kadar', 'Verdiğiniz sipariş 2 saat içinde kapınızda'),
         ey='Mahallenizin marketi, kapınızda', h1='Sabah haldeydi, öğlen <em>sofranızda</em>.',
         sub='Meyve, sebze, kahvaltılık ve fırın ürünlerini kendi kuryemizle 2 saat içinde getiriyoruz. Ürünleri sizin için tek tek seçiyoruz.',
         cta=('Alışverişe başla', '#urunler'), cta2=('Meyve ve sebze', '#urunler/sebze'),
         hrf=[('truck', '{free_txt}'), ('clock', '2 saatte teslimat'), ('cash', 'Kapıda kartla ödeme')],
         free_what='teslimat',
         ann=['750 TL üzeri teslimat ücretsiz', 'Kadıköy, Ataşehir ve Üsküdar’a 2 saatte', 'Kapıda kartla ödeme'],
         cmp=('İlk siparişe 100 TL indirim', 'HOSGELDIN10 kodunu sepette yazın, ilk siparişinizde %10 indirim kazanın.', 'HOSGELDIN10'),
         sto=('Yirmi yıldır aynı köşedeyiz', 'Taze Market 2006’dan beri Moda’da hizmet veriyor. Sebze ve meyveyi her sabah halden kendimiz seçiyor, ekmeği mahalle fırınından, peyniri ve zeytini yıllardır çalıştığımız üreticilerden alıyoruz. Online siparişleri de dükkândaki ekip hazırlıyor.', 18947040, 'Domatesi elinizle seçer gibi seçiyoruz; beğenmezseniz kurye geri getirir.'),
         perks=[('truck', '{free_txt}', 'Altındaki siparişlerde teslimat 39 TL.'), ('clock', '2 saatte kapınızda', 'Hafta içi ve hafta sonu 09.00–21.00 arası.'), ('leaf', 'Tek tek seçilmiş ürünler', 'Meyve ve sebzeyi siparişinize göre seçiyoruz.'), ('cash', 'Kapıda ödeme', 'Nakit ya da kartla, ek ücret yok.')],
         rv=[('Selin A.', 'Kadıköy', 5, 'Domatesler gerçekten kokuyor. Kurye bir saatte geldi.', '3 gün önce'),
             ('Murat K.', 'Ataşehir', 5, 'Yumurtalar ve ekmek sabah taze geliyor, haftalık alışverişi buradan yapıyorum.', '1 hafta önce'),
             ('Deniz T.', 'Üsküdar', 4, 'Bir kez mandalina eksik geldi, aynı gün getirdiler.', '2 hafta önce'),
             ('Ayten G.', 'Kadıköy', 5, 'Zeytin ve peynir eskiden dükkândan aldığım gibi.', '1 ay önce'),
             ('Barış Ö.', 'Moda', 5, 'Süt şişesini geri alıp depozitoyu düşmeleri çok iyi.', '5 gün önce'),
             ('Esra N.', 'Ataşehir', 4, 'Akşam saat aralığı seçebilmek işime yarıyor.', '3 hafta önce')],
         faq=[('Hangi semtlere teslimat yapıyorsunuz?', 'Kadıköy, Ataşehir ve Üsküdar’ın tamamına teslimat yapıyoruz. Adresinizi ödeme adımında yazdığınızda teslimat yapılıp yapılmadığını görürsünüz.'),
              ('Sipariş ne zaman gelir?', 'Saat 20.00’ye kadar verilen siparişler 2 saat içinde gelir. İsterseniz ödeme adımında bir saat aralığı seçebilirsiniz.'),
              ('Tartılı ürünlerde fiyat değişir mi?', 'Meyve ve sebzede tartım birkaç gram farklı olabilir. Fark çıkarsa kapıda değil, kartınızdan çekilen tutarda düzeltilir.'),
              ('Beğenmediğim ürünü ne yapabilirim?', 'Teslimatta kuryeye geri verin ya da aynı gün bize yazın. Ürünü yeniler ya da ücretini iade ederiz.')],
         faq_sub='Teslimat, tartılı ürünler ve ödeme hakkında merak edilenler.', hours='Her gün 09.00–21.00', ft_ret='Beğenmediğiniz ürünü kuryeye geri verin',
         loc=dict(ready='Bugün hazırlanır', eta='Saat 20.00’ye kadar verilen siparişler <b>2 saat içinde</b> kapınızda.',
                  std=('2 saat içinde', 'Siparişiniz hazırlanır hazırlanmaz yola çıkar'), fast=('Saat aralığı seçeyim', 'Bugün ya da yarın, istediğiniz 1 saatlik aralıkta'),
                  ret='Beğenmediğiniz ürünü kuryeye geri verin', retShort='Kuryeye iade',
                  shipText='Saat 20.00’ye kadar verilen siparişleri 2 saat içinde, kendi kuryemizle teslim ediyoruz. 750 TL üzeri siparişlerde teslimat ücretsizdir.', retText=_LOC_RET)),
    dict(key='lale', slug='r02-lale-cicekci', name='Lale Çiçek Atölyesi', letter='L', sector='cicekci', data=CIC, opt=OPT_C,
         gf='family=Instrument+Serif:ital@0;1&family=Instrument+Sans:wght@400;500;600;700', fd="'Instrument Serif',serif", fb="'Instrument Sans',sans-serif",
         css=dict(bg='#faf6f1', sf='#f1e9e1', card='#fffdfa', ink='#2a1c1e', mut='#74625f', ln='#e7dcd2', ac='#9e2a3f', aci='#ffffff', dk='#2a1c1e', dki='#faf6f1',
                  hw='400', ht='-.01em', r='4px', rb='999px', pa='4/5', sale='#9e2a3f', hrbg='#2a1c1e', rh='4px', kta='4/5', ey='#9e2a3f', star='#9e2a3f'),
         extra='.hr{color:#faf6f1}.hr .hrt h1{color:#faf6f1;font-size:clamp(2.8rem,6.4vw,5.6rem);line-height:1}.hr .hrt h1 em{font-style:italic;color:#f0b9c2}.hr .hrt>p{color:rgba(250,246,241,.78)}.hr .ey{color:#f0b9c2}'
               '.hr .btn{background:#faf6f1;color:#2a1c1e;border-color:#faf6f1}.hr .btn-o{color:#faf6f1;border-color:rgba(250,246,241,.6)}.hr .btn-o:hover{background:#faf6f1;color:#2a1c1e}.hr .hrf{color:rgba(250,246,241,.72)}.hr .hrf svg{color:#f0b9c2}'
               '.hr .hri{aspect-ratio:4/5;min-height:0;max-width:520px;justify-self:end;width:100%}.hr .hri2{border-color:#2a1c1e}'
               '.sh h2,.sto h2,.cmp h2{font-weight:400}.sh h2 em{font-style:italic}.kt span{background:linear-gradient(to top,rgba(30,18,20,.66),rgba(30,18,20,0) 60%)}.kt h3{font-size:clamp(1.4rem,2.4vw,1.9rem);font-weight:400}'
               '.cmp{background:#9e2a3f;color:#fff}.cmp .btn{background:#fff;color:#2a1c1e;border-color:#fff}'
               '@media(max-width:860px){.hr .hri{max-width:none;justify-self:stretch;aspect-ratio:1/1}}',
         head='c', hero='collage', hero_img=12074474, hero_img2=5414034,
         ey='Kadıköy’de el yapımı buketler', h1='Bugün sipariş verin, <em>bugün</em> açsın.',
         sub='Buketleri her sabah gelen taze çiçeklerle, siparişiniz geldikten sonra hazırlıyoruz. Teslimattan önce buketin fotoğrafını size gönderiyoruz.',
         cta=('Buketleri gör', '#urunler'), cta2=('Güller', '#urunler/gul'),
         hrf=[('truck', 'İstanbul içi aynı gün teslimat'), ('gift', 'Ücretsiz not kartı'), ('ok', 'Teslimattan önce fotoğraf')],
         free_what='teslimat',
         ann=['Saat 17.00’ye kadar verilen siparişler aynı gün', 'Not kartı ücretsiz', '1.000 TL üzeri teslimat ücretsiz'],
         cmp=('İlk siparişinize %10 indirim', 'HOSGELDIN10 kodunu sepette kullanın. Doğum günü, yıl dönümü ve geçmiş olsun buketlerinde geçerli.', 'HOSGELDIN10'),
         sto=('Çiçekleri sabah 6’da çiçek halinden seçiyoruz', 'Lale Çiçek Atölyesi’nde her buketi siparişiniz geldikten sonra hazırlıyoruz. Çiçekleri sabah erkenden halden seçiyor, buketi bağladıktan sonra fotoğrafını çekip size gönderiyoruz. Beğenmezseniz kurye çıkmadan değiştiriyoruz.', 5413997, 'Kapıya gelen buket, fotoğrafta gördüğünüz buketin aynısı olsun istiyoruz.'),
         perks=[('truck', 'Aynı gün teslimat', 'Saat 17.00’ye kadar verilen siparişler aynı gün kapıda.'), ('gift', 'Ücretsiz not kartı', 'Notunuzu el yazısıyla karta yazıyoruz.'), ('ok', 'Önce fotoğraf', 'Buketi göndermeden önce fotoğrafını size iletiyoruz.'), ('cash', 'Güvenli ödeme', 'Kartla ya da havaleyle ödeyin.')],
         rv=[('Kerem D.', 'Beşiktaş', 5, 'Yıl dönümü için gül buketi gönderdim, fotoğrafını önceden attılar. Eşim çok sevdi.', '1 hafta önce'),
             ('Pınar S.', 'Kadıköy', 5, 'Orkide hâlâ çiçekte, üç ay oldu.', '2 ay önce'),
             ('Onur Y.', 'Şişli', 4, 'Teslimat söylenen saatten yarım saat geç geldi ama buket harikaydı.', '3 hafta önce'),
             ('Melis A.', 'Ataşehir', 5, 'Ayçiçeği buketi fotoğraftakinden de canlıydı.', '5 gün önce'),
             ('Hakan T.', 'Üsküdar', 5, 'Not kartını el yazısıyla yazmışlar, çok hoş bir ayrıntı.', '1 ay önce'),
             ('Gül E.', 'Maltepe', 4, 'Şakayık mevsimi değildi, gülle hazırladılar, önceden sordular.', '2 hafta önce')],
         faq=[('Aynı gün teslimat yapıyor musunuz?', 'Evet. Saat 17.00’ye kadar verilen siparişleri İstanbul içinde aynı gün teslim ediyoruz. Sonraki siparişler ertesi gün sabah yola çıkar.'),
              ('Not kartına ne yazabilirim?', 'Ödeme adımındaki not alanına yazdığınız mesajı karta el yazısıyla yazıyoruz. İsterseniz adınızı yazmayabilirsiniz.'),
              ('Alıcı evde değilse ne olur?', 'Kurye alıcıyı arar. Ulaşamazsa sizi arar ve buketi komşuya, kapıcıya ya da yeni bir saate bırakırız.'),
              ('Çiçekler kaç gün dayanır?', 'Güller ve kır çiçekleri vazoda 5–7 gün, orkideler doğru bakımla aylarca dayanır. Bakım kartını buketle birlikte gönderiyoruz.')],
         faq_sub='Teslimat, not kartı ve çiçek bakımı hakkında merak edilenler.', hours='Her gün 08.00–20.00', ft_ret='Solgun çiçeği aynı gün yeniliyoruz',
         loc=dict(ready='Bugün hazırlanır', eta='Saat 17.00’ye kadar verilen siparişler <b>bugün</b> teslim edilir.',
                  std=('Bugün teslim', 'Saat 17.00’ye kadar verilen siparişler'), fast=('Saat aralığı seçeyim', 'Doğum günü sürprizi için 1 saatlik aralık'),
                  ret='Solgun çiçeği aynı gün yeniliyoruz', retShort='Aynı gün yenileme',
                  shipText='Saat 17.00’ye kadar verilen siparişleri İstanbul içinde aynı gün teslim ediyoruz. Buketi göndermeden önce fotoğrafını size iletiyoruz.',
                  retText='Canlı çiçekte iade alınmaz. Buket solgun ya da hasarlı gelirse fotoğrafını aynı gün bize gönderin; buketi yeniler ya da ücretini iade ederiz.')),
    dict(key='tarcin', slug='r03-tarcin-pastane', name='Tarçın Pastanesi', letter='T', sector='pastane', data=PAS, opt=OPT_P,
         gf='family=Young+Serif&family=Outfit:wght@400;500;600;700', fd="'Young Serif',serif", fb="'Outfit',sans-serif",
         css=dict(bg='#fdf7ee', sf='#f5e9d8', card='#fffbf5', ink='#3b2418', mut='#7a6152', ln='#ecdcc6', ac='#b8512a', aci='#ffffff', dk='#3b2418', dki='#fdf7ee',
                  hw='400', ht='-.01em', r='18px', rb='999px', pa='1/1', sale='#b8512a', hrbg='#3b2418', rh='999px 999px 18px 18px', kta='1/1', ey='#b8512a', star='#b8512a'),
         extra='.hr{color:#fdf7ee}.hr .hrt h1{color:#fdf7ee}.hr .hrt h1 em{font-style:normal;color:#f0b27a}.hr .hrt>p{color:rgba(253,247,238,.8)}.hr .ey{color:#f0b27a}'
               '.hr .btn{background:#f0b27a;color:#3b2418;border-color:#f0b27a}.hr .btn-o{color:#fdf7ee;border-color:rgba(253,247,238,.55)}.hr .btn-o:hover{background:#fdf7ee;color:#3b2418}.hr .hrf{color:rgba(253,247,238,.72)}.hr .hrf svg{color:#f0b27a}'
               '.hr .hri{aspect-ratio:1/1.05;min-height:0;max-width:540px;justify-self:end;width:100%}'
               '.kt a{border-radius:50%;aspect-ratio:1/1}.kt span{position:static;background:none;color:var(--ink);justify-content:center;text-align:center;padding:14px 0 0}.kt{gap:clamp(14px,3vw,40px)}.kt a{overflow:visible;background:none}.kt img{border-radius:50%;aspect-ratio:1/1;height:auto}.kt h3{color:var(--ink)}.kt small{display:none}'
               '.cmp{background:#b8512a;color:#fff}.cmp .btn{background:#3b2418;border-color:#3b2418}.sto{background:var(--sf)}'
               '@media(max-width:860px){.hr .hri{max-width:none;justify-self:stretch}}',
         head='c', hero='split', hero_img=7300733,
         ey='1987’den beri Moda’da', h1='Pastanız bu sabah, <em>sizin için</em> yapıldı.',
         sub='Yaş pasta, baklava ve kruvasanı sipariş günü sabah hazırlıyoruz. Pastaya yazıyı ücretsiz yazıyor, soğuk taşıma kutusuyla kapınıza getiriyoruz.',
         cta=('Pastaları gör', '#urunler/yas-pasta'), cta2=('Baklava', '#urunler/baklava'),
         hrf=[('truck', 'İstanbul içi aynı gün teslimat'), ('gift', 'Pastaya yazı ücretsiz'), ('cash', 'Kapıda kartla ödeme')],
         free_what='teslimat',
         ann=['Pastalar bir gün önceden sipariş edilebilir', 'Pastaya yazı ücretsiz', '900 TL üzeri teslimat ücretsiz'],
         cmp=('Doğum günü pastasına mum ve kart hediye', 'Doğum günü pastası siparişlerine mum ve kartı biz ekliyoruz. İlk siparişte HOSGELDIN10 ile %10 indirim.', 'HOSGELDIN10'),
         sto=('Aynı tarif, aynı tezgâh', 'Tarçın Pastanesi 1987’de Moda’da açıldı. Pandispanyayı hâlâ aynı tarifle, kremayı her sabah taze çırpıyoruz. Baklavanın yufkası elde açılıyor, kruvasan hamuru üç gün dinleniyor. Online siparişler de dükkândaki tezgâhta hazırlanıyor.', 18266876, 'Pastanın tadı, sabah yapıldığı gibi kalsın diye soğuk kutuda taşıyoruz.'),
         perks=[('truck', 'Aynı gün teslimat', 'Saat 15.00’e kadar verilen siparişler aynı gün kapıda.'), ('gift', 'Yazı ve mum ücretsiz', 'Pastaya istediğiniz yazıyı yazıyoruz.'), ('leaf', 'Katkısız tarifler', 'Tereyağı, taze krema ve gerçek meyve.'), ('cash', 'Kapıda ödeme', 'Nakit ya da kartla ödeyin.')],
         rv=[('Zehra Ç.', 'Kadıköy', 5, 'Kızımın doğum günü pastası tam istediğimiz gibiydi, yazı da çok düzgündü.', '1 hafta önce'),
             ('Emre B.', 'Üsküdar', 5, 'Baklava şerbeti tam kıvamında, ağır değil.', '3 hafta önce'),
             ('Sevgi H.', 'Ataşehir', 4, 'Pasta biraz geç geldi ama soğuk kutuda, hiç bozulmamıştı.', '2 hafta önce'),
             ('Cem A.', 'Moda', 5, 'Pazar kahvaltısı için kruvasan kutusu aldık, sıcacık geldi.', '4 gün önce'),
             ('Nazlı E.', 'Göztepe', 5, 'Çilekli tart çok taze, meyveleri bol.', '1 ay önce'),
             ('Volkan D.', 'Kadıköy', 4, 'Cheesecake güzel ama dilimler biraz küçük.', '2 ay önce')],
         faq=[('Pastayı kaç gün önceden sipariş etmeliyim?', 'Vitrindeki pastaları aynı gün teslim ediyoruz. Özel boy ve yazılı pastalar için bir gün önceden sipariş vermenizi öneriyoruz.'),
              ('Pastaya yazı yazdırabilir miyim?', 'Evet, ücretsiz. Ödeme adımındaki sipariş notuna yazmak istediğiniz metni ekleyin.'),
              ('Pasta yolda bozulur mu?', 'Pastaları soğuk taşıma kutusunda, kendi kuryemizle taşıyoruz. Teslim aldıktan sonra buzdolabında saklayın.'),
              ('Alerjen bilgisi var mı?', 'Her ürün sayfasında içerik yazıyor. Ürünlerimiz aynı mutfakta hazırlandığı için fındık, fıstık ve gluten izi taşıyabilir.')],
         faq_sub='Sipariş zamanı, pasta yazısı ve teslimat hakkında merak edilenler.', hours='Her gün 07.30–21.00', ft_ret='Hasarlı pastayı aynı gün yeniliyoruz',
         loc=dict(ready='Sipariş günü sabah hazırlanır', eta='Saat 15.00’e kadar verilen siparişler <b>bugün</b> teslim edilir.',
                  std=('Bugün teslim', 'Saat 15.00’e kadar verilen siparişler'), fast=('İleri tarih ve saat', 'Doğum günü için gün ve saat seçin'),
                  ret='Hasarlı pastayı aynı gün yeniliyoruz', retShort='Aynı gün yenileme',
                  shipText='Saat 15.00’e kadar verilen siparişleri aynı gün, soğuk taşıma kutusunda ve kendi kuryemizle teslim ediyoruz. 900 TL üzeri siparişlerde teslimat ücretsizdir.', retText=_LOC_RET)),
]
