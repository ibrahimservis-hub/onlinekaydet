# -*- coding: utf-8 -*-
"""E-ticaret temalarının örnek katalogları. Fotoğraflar Pexels'in ücretsiz lisanslı ürün fotoğraflarıdır (markasız seçildi).
Ürün satırı: (id, ad, kategori, fiyat, eski fiyat, pexels no, kısa özellik, etiket, görsel odağı, açıklama, seçenek anahtarı)."""
from gen_magaza_tema import GIY, MOB, OPT_G, OPT_M, REN

TEK = {
    'cats': [('kulaklik', 'Kulaklık', 7772548), ('kulakici', 'Kablosuz kulak içi', 33298188), ('saat', 'Akıllı saat', 12007330), ('hoparlor', 'Hoparlör', 1034653)],
    'free': 2000, 'fee': 79, 'fast': 129, 'cod': 39,
    'spl': ('Bağlantı', 'Kullanım'),
    'u': ['Faturalı, kutusunda ve 2 yıl garantili', 'Türkçe kullanım kılavuzu', 'Kargo sigortalı, darbeye dayanıklı paket'],
    'p': [
        (1, 'Sinyal ANC kulak üstü kulaklık', 'kulaklik', 4990, 5790, 7772548, 'Bluetooth 5.3 · 40 saat pil', 'Çok satan', '50% 50%', 'Aktif gürültü engelleme ile metroda, uçakta ve açık ofiste sessizlik. Yumuşak yastıklar uzun kullanımda kulağı sıkmaz; katlanır gövdesi kutusuyla çantaya sığar.', 'R'),
        (2, 'Katlanır kulaklık, taşıma kutulu', 'kulaklik', 2490, 0, 3394656, 'Bluetooth 5.2 · 30 saat pil', '', '50% 50%', 'Katlanır gövde ve sert taşıma kutusu; seyahatte çantada ezilmez. Kablolu kullanım için 3,5 mm giriş de var.', 'R'),
        (3, 'Beyaz kablosuz kulaklık', 'kulaklik', 3790, 0, 3394650, 'Bluetooth 5.3 · 30 saat pil', 'Yeni', '50% 50%', 'Hafif gövde, mat beyaz kaplama. Çift cihaz bağlantısıyla telefon ile bilgisayar arasında tek dokunuşla geçer.', 'R'),
        (4, 'Gümüş kulak üstü kulaklık', 'kulaklik', 3290, 0, 27350775, 'Bluetooth 5.2 · 35 saat pil', '', '50% 50%', 'Katlanır bant, yumuşak yastık ve hızlı şarj: 10 dakika şarjla 4 saat dinleme.', 'R'),
        (5, 'Kulak üstü kulaklık, gri', 'kulaklik', 2790, 3190, 9058883, 'Bluetooth 5.0 · 28 saat pil', '', '50% 50%', 'Günlük kullanım için dengeli ses, dahili mikrofon ve tuşlu kontrol.', ''),
        (6, 'Saat 3 akıllı saat', 'saat', 6990, 0, 12007330, 'AMOLED ekran · 7 gün pil', 'Yeni', '50% 50%', 'Nabız, uyku ve adım takibi; telefon bildirimlerini bilekten okuyun. 5 ATM suya dayanıklı gövde.', 'W'),
        (7, 'Spor akıllı saat', 'saat', 5490, 6290, 9142237, 'GPS · 10 gün pil', '', '50% 50%', 'Dahili GPS ile koşu ve bisiklet rotası kaydı, 100’den fazla spor modu.', 'W'),
        (8, 'Klasik kordonlu akıllı saat', 'saat', 4890, 0, 2861929, 'Bluetooth · 5 gün pil', '', '50% 50%', 'Klasik görünümlü kasa, deri kordon. Bildirim, nabız ve uyku takibi.', 'W'),
        (9, 'Fitness bileklik saat', 'saat', 2290, 0, 3646165, 'Nabız · 14 gün pil', '', '50% 50%', 'İnce ve hafif; adım, nabız ve uyku takibi için uzun pil ömrü.', 'W'),
        (10, 'Kablosuz kulak içi kulaklık', 'kulakici', 1890, 2290, 33444591, 'Bluetooth 5.3 · 24 saat (kutuyla)', 'Çok satan', '50% 50%', 'Kulağa tam oturan silikon uçlar, dokunmatik kontrol ve şarj kutusu. Ter ve yağmura dayanıklı.', 'R'),
        (11, 'ANC kulak içi kulaklık', 'kulakici', 2490, 2890, 33298188, 'Aktif gürültü engelleme · 30 saat', '', '50% 50%', 'Gürültü engelleme ve şeffaf mod; görüşmelerde rüzgâr sesini azaltan üç mikrofon.', 'R'),
        (12, 'Mini kulak içi kulaklık', 'kulakici', 1490, 0, 16703772, 'Bluetooth 5.2 · 20 saat', '', '50% 50%', 'Cep boyu şarj kutusu, hafif tasarım; günlük kullanım için.', ''),
        (13, 'Taşınabilir hoparlör, beyaz', 'hoparlor', 1990, 0, 1034653, 'Bluetooth · 12 saat pil', '', '50% 50%', 'Masada ya da piknikte dolgun ses. Askı halkası ve suya dayanıklı gövde.', ''),
        (14, 'Kompakt hoparlör, kırmızı', 'hoparlor', 1490, 1790, 13465232, 'Bluetooth · 10 saat pil', '', '50% 50%', 'Avuç içi boyutunda, güçlü bas. İki hoparlörü eşleyip stereo dinleyin.', ''),
        (15, 'Akıllı ev hoparlörü', 'hoparlor', 3990, 0, 4132542, 'Wi-Fi ve Bluetooth · 360° ses', 'Yeni', '50% 50%', 'Odanın her yönüne yayılan ses, metal gövde. Telefonunuzdan ya da sesli komutla çalın.', ''),
    ],
}
OPT_T = {
    'R': [{'n': 'Renk', 'v': REN(('Siyah', '#1b1d22'), ('Beyaz', '#f1f2f4'), ('Gri', '#8b9099'))}],
    'W': [{'n': 'Kordon', 'v': REN(('Siyah', '#1b1d22'), ('Gece mavisi', '#22324d'), ('Kum', '#cbbfa8'))}, {'n': 'Kasa', 'v': ['41 mm', '45 mm']}],
}

AYK = {
    'cats': [('ayakkabi', 'Klasik ayakkabı', 9327156), ('spor', 'Spor ayakkabı', 2529148), ('topuklu', 'Topuklu', 6046184), ('canta', 'Çanta', 22432989)],
    'free': 1500, 'fee': 59, 'fast': 99, 'cod': 29,
    'spl': ('Malzeme', 'Numara / ölçü'),
    'u': ['14 gün içinde ücretsiz değişim', 'Numara uymazsa kargo bizden', 'Kutusunda, toz torbasıyla gönderim'],
    'size': 'Numaralar standart kalıptır. Geniş ayak için bir numara büyük seçin.',
    'p': [
        (1, 'Siyah tokalı deri loafer', 'ayakkabi', 3290, 0, 9327156, 'Hakiki deri · 36–44', 'Çok satan', '50% 55%', 'Metal tokalı, yumuşak hakiki deri loafer. Kauçuk taban; ofiste de hafta sonu da rahat.', 'U'),
        (2, 'Kahverengi deri derby', 'ayakkabi', 3490, 3990, 15059774, 'Hakiki deri · 40–45', 'Yeni', '50% 50%', 'Açık bağcıklı klasik derby. Deri astar ve kösele görünümlü kauçuk taban; takım elbiseyle de kotla da gider.', 'E'),
        (3, 'Kahverengi deri brogue', 'ayakkabi', 3690, 0, 15059775, 'Hakiki deri · 40–45', '', '50% 50%', 'Delikli burun işlemeli brogue. El boyası kahverengi deri, zamanla güzelleşen bir patina kazanır.', 'E'),
        (4, 'Taba deri oxford', 'ayakkabi', 2990, 0, 12210270, 'Hakiki deri · 40–45', '', '50% 60%', 'Burun kapaklı, ince dikişli taba oxford. Kalın taban, günlük kullanıma dayanıklı.', 'E'),
        (5, 'Renkli file koşu ayakkabısı', 'spor', 2490, 0, 2529148, 'File · 36–45', 'Çok satan', '50% 50%', 'Nefes alan file üst, yastıklı taban. Koşu bandında da şehirde yürürken de hafif.', 'U'),
        (6, 'Kahverengi süet sneaker', 'spor', 2290, 2690, 6961151, 'Süet · 36–44', '', '50% 50%', 'Yumuşak süet, beyaz kauçuk taban. Sade rengiyle her kombine uyar.', 'U'),
        (7, 'Bordo rugan stiletto', 'topuklu', 2690, 3190, 27100521, 'Rugan · 10 cm topuk', '', '50% 50%', 'Parlak rugan, sivri burun, ince topuk. Davetlerde ve özel günlerde.', 'K'),
        (8, 'Bej bilekten bağlı sandalet', 'topuklu', 2190, 0, 6046184, 'Suni deri · 8 cm topuk', 'Yeni', '50% 50%', 'İnce biyeli, bilekten tokalı topuklu sandalet. Ten rengi bej bacağı uzun gösterir.', 'K'),
        (9, 'Pembe platform topuklu ve çanta seti', 'topuklu', 3790, 0, 26965820, 'Rugan · 12 cm platform topuk', 'Set', '50% 50%', 'Pembe ve mavi rugan platform topuklu, aynı tonda mini çantayla birlikte. Kalın platform yüksek topuğu rahatlatır.', 'K'),
        (10, 'Taba deri çapraz çanta', 'canta', 2890, 0, 22432989, 'Hakiki deri · ayarlı askı', '', '50% 50%', 'Çapraz takılan, fermuarlı deri çanta. Telefon, cüzdan ve anahtar için iç cepler.', 'C'),
        (11, 'Pembe el çantası', 'canta', 1990, 2390, 21897145, 'Suni deri · 26 cm', '', '50% 50%', 'Yapılı gövde, çıkarılabilir zincir askı.', 'C'),
        (12, 'Yeşil deri el çantası', 'canta', 2190, 0, 22432991, 'Hakiki deri · 30 cm', 'Yeni', '50% 50%', 'İki saplı, geniş iç hacimli el çantası; laptop bölmesi yok, günlük kullanım için.', 'C'),
    ],
}
OPT_A = {
    'E': [{'n': 'Numara', 'v': ['40', '41', '42', '43', '44', '45']}],
    'U': [{'n': 'Numara', 'v': ['36', '37', '38', '39', '40', '41', '42', '43', '44']}],
    'K': [{'n': 'Numara', 'v': ['36', '37', '38', '39', '40']}],
    'C': [{'n': 'Renk', 'v': REN(('Taba', '#9a6a3b'), ('Siyah', '#1a1a1a'), ('Bordo', '#6e1f2b'))}],
}

KOZ = {
    'cats': [('serum', 'Serum', 4735932), ('krem', 'Krem ve tonik', 6167442), ('dudak', 'Dudak', 16255112), ('koku', 'Parfüm ve set', 1190829)],
    'free': 750, 'fee': 49, 'fast': 89, 'cod': 25,
    'spl': ('İçerik', 'Hacim'),
    'u': ['Dermatolojik olarak test edildi', 'Hayvanlar üzerinde test edilmedi', 'Açılmamış ürünlerde 14 gün iade'],
    'p': [
        (1, 'C vitamini aydınlatıcı serum', 'serum', 690, 0, 4735932, '%15 C vitamini · 30 ml', 'Çok satan', '50% 50%', 'Mat ve yorgun görünen cilt için sabah serumu. Nemlendiriciden önce 3–4 damla; güneş koruyucuyla birlikte kullanın.', ''),
        (2, 'Hyalüronik asit nem serumu', 'serum', 590, 690, 35274769, '%2 hyalüronik asit · 30 ml', '', '50% 50%', 'Üç farklı molekül boyutuyla cildin farklı katmanlarına nem. Her cilt tipine uygun.', ''),
        (3, 'Niasinamid gözenek serumu', 'serum', 540, 0, 33362028, '%10 niasinamid · 30 ml', 'Yeni', '50% 50%', 'Yağlanma ve görünür gözenekler için. Sabah ve akşam kullanılabilir.', ''),
        (4, 'Retinol gece serumu', 'serum', 790, 0, 4735943, '%0,3 retinol · 30 ml', '', '50% 50%', 'İnce çizgiler ve ton eşitsizliği için gece serumu. Haftada iki geceyle başlayın.', ''),
        (5, 'Peptit sıkılaştırıcı serum', 'serum', 840, 990, 19724478, 'Peptit kompleksi · 30 ml', '', '50% 50%', 'Elastikiyeti destekleyen peptitler; sabah ve akşam.', ''),
        (6, 'Yüz yağı', 'serum', 720, 0, 15794659, 'Kuşburnu ve jojoba · 30 ml', '', '50% 50%', 'Kuru ciltler için gece bakımının son adımı.', ''),
        (7, 'Seramid onarıcı krem', 'krem', 650, 0, 6167442, 'Seramid ve skualan · 50 ml', 'Çok satan', '50% 50%', 'Bariyeri zayıflamış, kuru ve hassas cilt için zengin dokulu krem.', 'H'),
        (8, 'Hafif nemlendirici jel krem', 'krem', 560, 0, 4735904, 'Aloe vera · 50 ml', '', '50% 50%', 'Yağlı ve karma ciltlerde iz bırakmadan emilen jel krem.', 'H'),
        (9, 'Göz çevresi kremi', 'krem', 610, 690, 6167398, 'Kafein · 15 ml', '', '50% 50%', 'Şişlik ve koyu halkalar için serinletici uçlu krem.', ''),
        (10, 'Gül suyu tonik', 'krem', 390, 0, 17220082, 'Isparta gülü · 200 ml', 'Yeni', '50% 50%', 'Alkolsüz, ferahlatıcı tonik. Temizlikten sonra pamukla ya da avuçla.', ''),
        (11, 'Besleyici dudak balmı', 'dudak', 220, 0, 6167864, 'Shea yağı · 15 ml', '', '50% 50%', 'Çatlamış dudaklar için yoğun bakım; gece maskesi olarak da kullanılır.', ''),
        (12, 'Mat ruj', 'dudak', 340, 390, 16255112, 'Kalıcı mat bitiş · 3,5 g', '', '50% 50%', 'Kurutmayan formül, gün boyu kalıcı renk.', 'L'),
        (13, 'Ilık eau de parfum', 'koku', 1290, 0, 1190829, 'Amber ve vanilya · 50 ml', 'Yeni', '50% 50%', 'Sıcak, yumuşak bir ten kokusu; günlük kullanım için kalıcılığı yüksek.', ''),
        (14, 'Bakım seti: serum, krem, tonik', 'koku', 1490, 1880, 2872406, '3 ürün · hediye kutusu', 'Set', '50% 50%', 'En çok tercih edilen üç ürün, hediye kutusunda. Ayrı alımdan 390 TL daha uygun.', ''),
    ],
}
OPT_K = {
    'H': [{'n': 'Hacim', 'v': ['50 ml', '100 ml']}],
    'L': [{'n': 'Renk', 'v': REN(('Gül kurusu', '#a8645e'), ('Kiremit', '#b5543f'), ('Bordo', '#6a1f2a'))}],
}

GUR = {
    'cats': [('kahve', 'Kahve', 11073147), ('zeytinyagi', 'Zeytinyağı', 7656594), ('bal', 'Bal', 30666803), ('cikolata', 'Çikolata', 4113364)],
    'free': 900, 'fee': 69, 'fast': 119, 'cod': 29,
    'spl': ('Menşe', 'Miktar'),
    'u': ['Üreticiden, aracısız', 'Isı yalıtımlı kutuda gönderim', 'Son kullanma tarihi en az 6 ay'],
    'p': [
        (1, 'Türk kahvesi, orta kavrum', 'kahve', 290, 0, 11073147, 'Brezilya · 250 g', 'Çok satan', '50% 50%', 'Her sabah taze çekilir, aynı gün kargoya verilir. Bol köpüklü, yumuşak içimli.', 'G'),
        (2, 'Filtre kahve, Etiyopya', 'kahve', 420, 0, 16873215, 'Etiyopya Yirgacheffe · 250 g', 'Yeni', '50% 50%', 'Çiçeksi, limonlu notalar. Çekirdek ya da demleme yönteminize göre çekilmiş.', 'C'),
        (3, 'Espresso harmanı', 'kahve', 390, 450, 26117179, 'Brezilya ve Kolombiya · 250 g', '', '50% 50%', 'Kakao ve fındık notalı, yoğun gövdeli harman. Sütlü içeceklere de uygun.', 'C'),
        (4, 'Kolombiya çekirdek kahve', 'kahve', 410, 0, 30278118, 'Kolombiya Huila · 250 g', '', '50% 50%', 'Karamel ve kırmızı meyve notaları; dengeli asidite.', 'C'),
        (5, 'Dibek kahvesi', 'kahve', 260, 0, 16309237, 'Taş dibekte · 250 g', '', '50% 50%', 'Taş dibekte dövülmüş, kakulesiz geleneksel dibek kahvesi.', ''),
        (6, 'Erken hasat zeytinyağı', 'zeytinyagi', 890, 0, 7656594, 'Ayvalık, soğuk sıkım · 1 L', 'Çok satan', '50% 50%', 'Ekim başında yeşil zeytinden sıkılır. Yakıcı, meyvemsi ve taze çimen kokulu.', 'O'),
        (7, 'Natürel sızma zeytinyağı', 'zeytinyagi', 640, 720, 9814628, 'Edremit · 1 L', '', '50% 50%', 'Günlük mutfak için yumuşak içimli sızma zeytinyağı. Asit oranı %0,5’in altında.', 'O'),
        (8, 'Memecik zeytinyağı', 'zeytinyagi', 690, 0, 25745504, 'Aydın · 1 L', '', '50% 50%', 'Hafif acı ve badem notalı; salata ve zeytinyağlılar için.', 'O'),
        (9, 'Teneke zeytinyağı', 'zeytinyagi', 2890, 3290, 8469437, 'Ayvalık · 5 L', 'Avantajlı', '50% 50%', 'Ailenin yıllık ihtiyacı için teneke ambalaj. Işık almadığı için uzun süre tazeliğini korur.', ''),
        (10, 'Zeytinyağı tadım seti', 'zeytinyagi', 790, 0, 38667635, '3 bölge · 3 x 250 ml', 'Set', '50% 50%', 'Ayvalık, Edremit ve Aydın; üç bölgenin farkını tadın.', ''),
        (11, 'Kestane balı', 'bal', 950, 0, 30666803, 'Karadeniz · 850 g', '', '50% 50%', 'Koyu renkli, hafif acımsı; analizi yapılmış ham bal.', ''),
        (12, 'Çiçek balı', 'bal', 520, 0, 7990484, 'Muğla · 850 g', 'Çok satan', '50% 50%', 'Yumuşak tatlı, açık renkli çiçek balı. Kahvaltının vazgeçilmezi.', ''),
        (13, 'Petek bal', 'bal', 780, 890, 5634207, 'Yayla · 1 kg', '', '50% 50%', 'Ahşap çerçevede doğal petek; sürülmez, kesilerek yenir.', ''),
        (14, 'Çam balı', 'bal', 480, 0, 18581550, 'Marmaris · 850 g', '', '50% 50%', 'Az şekerli, mineral oranı yüksek salgı balı.', ''),
        (15, 'Bitter çikolata %70', 'cikolata', 180, 0, 4113364, 'Kakao %70 · 100 g', '', '50% 50%', 'Tek kökenli kakaodan, katkısız bitter tablet.', ''),
        (16, 'Fındıklı sütlü çikolata', 'cikolata', 160, 0, 4113363, 'Giresun fındığı · 100 g', 'Çok satan', '50% 50%', 'Bütün Giresun fındıklı sütlü tablet.', ''),
        (17, 'El yapımı pralin kutusu', 'cikolata', 320, 380, 12715961, '12 adet · 150 g', 'Hediye', '50% 50%', 'Antep fıstığı, fındık ve kahve dolgulu, el yapımı pralinler.', ''),
        (18, 'Portakallı bitter çikolata', 'cikolata', 190, 0, 4113300, 'Kakao %60 · 100 g', '', '50% 50%', 'Şekerlenmiş portakal kabuklu bitter tablet.', ''),
    ],
}
OPT_GU = {
    'G': [{'n': 'Miktar', 'v': ['250 g', '500 g', '1 kg']}],
    'C': [{'n': 'Öğütme', 'v': ['Çekirdek', 'Filtre', 'Espresso', 'French press']}],
    'O': [{'n': 'Ambalaj', 'v': ['500 ml cam şişe', '1 L cam şişe']}],
}

GIY_X = dict(GIY, cats=[('triko', 'Triko', 5789010), ('dis', 'Dış giyim', 19129082), ('elbise', 'Elbise ve gömlek', 4589213), ('aksesuar', 'Aksesuar', 22432991)],
             fast=99, cod=29, spl=('Kumaş', 'Beden aralığı'), u=['14 gün ücretsiz değişim ve iade', 'Beden uymazsa değişim kargosu bizden', 'Askıda ve kokulu kağıtla paketlenir'],
             size='Kalıplar standarttır. İki beden arasındaysanız büyük olanı seçin.')
MOB_X = dict(MOB, cats=[('salon', 'Salon', 4846087), ('yemek', 'Yemek odası', 6969827), ('yatak', 'Yatak odası', 8135505), ('aksesuar', 'Aydınlatma ve depolama', 11850174)],
             fast=0, cod=0, spl=('Malzeme', 'Ölçü'), u=['Ücretsiz teslimat ve yerinde kurulum', '5 yıl iskelet garantisi', '14 gün içinde iade'])
