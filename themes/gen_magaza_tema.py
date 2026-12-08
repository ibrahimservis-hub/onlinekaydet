"""k7-k10 mağaza temalarına ürün listesi, ürün detayı, sepet ve iletişim sayfaları ekler.

Ana sayfa (site/tema-onizleme/<dosya>.html) yamalanır: menü, alt bilgi, mobil alt çubuk,
ürün kartları ve bağlantılar; alt sayfalar bu ana sayfadan türetilir (site/tema-onizleme/<dosya>/).
Tekrar çalıştırmak güvenlidir.  Kullanım: python3 themes/gen_magaza_tema.py
"""
import json
import os
import re

KOK = os.path.join(os.path.dirname(__file__), '..', 'site', 'tema-onizleme')

REN = lambda *a: [{'t': t, 'c': c} for t, c in a]
GIY = {
    'brand_ek': 'giyim',
    'cats': [('triko', 'Triko'), ('dis', 'Dış giyim'), ('elbise', 'Elbise ve gömlek'), ('aksesuar', 'Aksesuar ve ayakkabı')],
    'ft': ['Aynı gün kargo (16.00’a kadar)', '14 gün ücretsiz değişim ve iade', 'Kapıda ödeme seçeneği'],
    'free': 1500, 'fee': 49,
    'p': [
        (1, 'Bal rengi triko kazak', 'triko', 1290, 0, 5789010, 'Yün karışım · XS–XL', 'Yeni', '50% 25%', 'Yumuşak dokulu, rahat kesim triko kazak. Tek başına ya da gömleğin üzerine giyebilirsiniz.', 'S'),
        (2, 'Yeşil balıkçı yaka kazak', 'triko', 1390, 0, 19605098, 'Yün karışım · XS–XL', '', '50% 30%', 'Sıcak tutan balıkçı yaka; derin yeşil rengi her kombine uyar.', 'S'),
        (3, 'Bej örgü kazak', 'triko', 1190, 0, 5788200, 'Pamuk karışım · XS–XL', '', '50% 30%', 'Nötr rengiyle her pantolonla giyilen, hafif örgü kazak.', 'S'),
        (4, 'Pudra örgü hırka', 'triko', 1250, 1490, 7585677, 'Pamuk karışım · XS–L', 'İndirim', '50% 30%', 'Delikli örgü desenli, ince hırka. Yaz akşamlarında omuza atılır.', 'S'),
        (5, 'Siyah deri ceket', 'dis', 2450, 0, 36484175, 'Suni deri · S–L', 'Son 3', '50% 25%', 'Astarlı, fermuarlı klasik motor kesim. Zamansız ve uzun ömürlü.', 'M'),
        (6, 'Yeşil palto', 'dis', 3290, 3790, 19129082, 'Yün karışım · S–L', 'İndirim', '50% 30%', 'Yarım astarlı, yün karışımlı palto. Belden oturan kesimiyle şık durur.', 'M'),
        (7, 'Gri kaban', 'dis', 3490, 0, 35114789, 'Yün karışım · S–L', '', '50% 30%', 'Geniş yakalı, uzun kaban; kışlık kombinlerin ana parçası.', 'M'),
        (8, 'Yeşil mini elbise', 'elbise', 1690, 0, 29762904, 'Krep · 34–42', 'Yeni', '50% 30%', 'Katlı etek detaylı, hafif kumaşlı elbise.', 'E'),
        (9, 'Çiçekli yazlık elbise', 'elbise', 1490, 1790, 4589213, 'Viskon · 34–42', 'İndirim', '50% 40%', 'Çiçek desenli, uzun yazlık elbise; hasır çantayla tamamlayın.', 'E'),
        (10, 'Pembe poplin gömlek', 'elbise', 990, 0, 40226521, 'Pamuk poplin · XS–XL', '', '50% 35%', 'Ütü istemeyen poplin kumaş, geniş omuz kesimi.', 'S'),
        (11, 'Yeşil el çantası', 'aksesuar', 1890, 0, 22432991, 'Hakiki deri · tek ebat', 'Çok satan', '50% 50%', 'Geniş iç hacimli, iki saplı el çantası.', 'C'),
        (12, 'Deri sneaker', 'aksesuar', 1590, 0, 27516985, 'Hakiki deri · 36–41', '', '50% 60%', 'Hafif taban, kauçuk tutuş; her gün giyilir.', 'A'),
    ],
}
OPT_G = {
    'S': [{'n': 'Renk', 'v': REN(('Bal', '#c79a63'), ('Krem', '#e7ddc8'), ('Siyah', '#1b1814'))}, {'n': 'Beden', 'v': ['XS', 'S', 'M', 'L', 'XL']}],
    'M': [{'n': 'Renk', 'v': REN(('Siyah', '#1b1814'), ('Zeytin', '#5b6347'), ('Kahve', '#6a4a36'))}, {'n': 'Beden', 'v': ['S', 'M', 'L']}],
    'E': [{'n': 'Renk', 'v': REN(('Yeşil', '#4f6b4a'), ('Krem', '#e7ddc8'), ('Siyah', '#1b1814'))}, {'n': 'Beden', 'v': ['34', '36', '38', '40', '42']}],
    'C': [{'n': 'Renk', 'v': REN(('Yeşil', '#3e6b4f'), ('Siyah', '#1b1814'), ('Taba', '#9a6a3b'))}],
    'A': [{'n': 'Renk', 'v': REN(('Beyaz', '#f2efe9'), ('Siyah', '#1b1814'))}, {'n': 'Numara', 'v': ['36', '37', '38', '39', '40', '41']}],
}
MOB = {
    'cats': [('salon', 'Salon'), ('yemek', 'Yemek odası'), ('yatak', 'Yatak odası'), ('aksesuar', 'Aydınlatma ve depolama')],
    'ft': ['Ücretsiz teslimat ve yerinde kurulum', '14 gün koşulsuz iade', '5 yıl iskelet ve döşeme garantisi'],
    'free': 15000, 'fee': 650,
    'p': [
        (1, 'Zeytin Koltuk', 'salon', 18900, 0, 6312055, 'Kadife döşeme · tek kişilik', 'Yeni', '50% 50%', 'Yuvarlak hatlı, derin oturumlu koltuk. Kadife döşeme leke tutmayan kaplamayla gelir.', 'K'),
        (2, 'Sora Berjer', 'salon', 22500, 0, 10567019, 'Kadife · kapitone', '', '50% 40%', 'Kapitone sırtlı, yüksek kollu berjer. Okuma köşeniz için.', 'K'),
        (3, 'Deri Berjer Çifti', 'salon', 31900, 0, 33646085, 'Hakiki deri · 2 adet', 'Set', '50% 50%', 'Birbirini tamamlayan iki deri berjer, krom ayaklı.', 'D'),
        (4, 'Gri Berjer', 'salon', 14900, 16900, 18258470, 'Keten karışım · tek kişilik', 'İndirim', '50% 50%', 'Sade çizgili, rahat oturumlu keten berjer.', 'K'),
        (5, 'Orman Kanepe', 'salon', 36900, 0, 4846087, 'Kadife · 3 kişilik', 'Çok satan', '50% 60%', 'Zümrüt yeşili kadife, geniş kollu üç kişilik kanepe.', 'N'),
        (6, 'Taş Kanepe', 'salon', 41500, 0, 6758245, 'Keten · köşe takımı', '', '50% 60%', 'Taş rengi keten döşemeli, modüler köşe takımı.', 'N'),
        (7, 'Bal Kanepe', 'salon', 28900, 32900, 4740494, 'Deri görünümlü · 3 kişilik', 'İndirim', '50% 50%', 'Bal rengi, yumuşak dokulu üç kişilik kanepe.', 'N'),
        (8, 'Forma Sandalye', 'yemek', 7400, 0, 29917912, 'Masif ahşap · tek', '', '50% 50%', 'Masif ahşap iskelet, el işçiliği sırt detayı.', 'S'),
        (9, 'Yemek Sandalye Seti', 'yemek', 12800, 0, 6969827, 'Döşemeli · 4 adet', 'Set', '50% 60%', 'Dört sandalyelik, yastıklı oturumlu yemek odası seti.', 'S'),
        (10, 'Beyaz Yemek Masası', 'yemek', 15600, 0, 6180676, 'Lake · 160 cm', '', '50% 60%', 'Dört ile altı kişilik, sade çizgili lake masa.', 'M'),
        (11, 'Yeşil Yatak Odası Takımı', 'yatak', 24500, 0, 8135505, 'Baza ve başlık · 160x200', 'Yeni', '50% 60%', 'Başlıklı yatak, baza ve iki komodin; zümrüt yeşili kumaş.', 'Y'),
        (12, 'Krem Yatak', 'yatak', 21900, 24900, 15743375, 'Keten başlık · 160x200', 'İndirim', '50% 50%', 'Yumuşak başlıklı, açık renk keten yatak.', 'Y'),
        (13, 'Altın Zemin Lambası', 'aksesuar', 3450, 0, 11850174, 'Metal gövde · 3 kollu', '', '50% 50%', 'Sıcak ışıklı, üç kollu zemin lambası.', 'L'),
        (14, 'Açık Kitaplık', 'aksesuar', 9800, 0, 8045884, 'Meşe kaplama · 5 raf', '', '50% 50%', 'Beş raflı, duvara sabitlenebilen kitaplık.', 'L'),
    ],
}
OPT_M = {
    'K': [{'n': 'Kumaş', 'v': REN(('Zeytin', '#5b6347'), ('Krem', '#e7ddc8'), ('Antrasit', '#3a3a3c'))}],
    'D': [{'n': 'Deri', 'v': REN(('Kahve', '#6a4a36'), ('Siyah', '#1b1814'), ('Taba', '#9a6a3b'))}],
    'N': [{'n': 'Kumaş', 'v': REN(('Zümrüt', '#2f5a45'), ('Taş', '#b9b2a3'), ('Bal', '#c79a63'))}],
    'S': [{'n': 'Ahşap', 'v': REN(('Ceviz', '#6a4a36'), ('Meşe', '#b58b5a'), ('Siyah', '#1b1814'))}],
    'M': [{'n': 'Renk', 'v': REN(('Beyaz', '#f2efe9'), ('Krem', '#e7ddc8'))}, {'n': 'Ölçü', 'v': ['140 cm', '160 cm', '180 cm']}],
    'Y': [{'n': 'Kumaş', 'v': REN(('Krem', '#e7ddc8'), ('Zümrüt', '#2f5a45'), ('Gri', '#8a8a8a'))}, {'n': 'Ölçü', 'v': ['140x200', '160x200', '180x200']}],
    'L': [{'n': 'Renk', 'v': REN(('Altın', '#c9a24a'), ('Siyah', '#1b1814'))}],
}

TEMALAR = [
    dict(key='k7', dosya='k7-butik-giyim', marka='Nehir Butik', veri=GIY, opt=OPT_G, kat1='triko',
         map='--s-bg:var(--bg);--s-ink:var(--ink);--s-mut:var(--mut);--s-card:var(--cr);--s-ln:var(--ln);--s-ac:var(--ac);--s-r:22px;--s-fb:var(--fb);--s-fh:var(--fh);--s-hw:300',
         adres='Kadıköy, İstanbul', mail='merhaba@nehirbutik.example', alt='Kadın giyim, aksesuar ve hediye',
         bilgi=[('hakkimizda', 'Hakkımızda', 'Nehir Butik, doğal kumaşları ve sade kesimleri bir araya getiren küçük bir kadın giyim markasıdır. Koleksiyonu her sezon kısa tutar, her parçayı uzun yıllar giyilecek şekilde seçeriz.'),
                ('kargo', 'Kargo ve teslimat', 'Saat 16.00’a kadar verilen siparişler aynı gün kargoya çıkar. 1.500 ₺ ve üzeri siparişlerde kargo ücretsizdir. Türkiye geneli 1–3 iş gününde teslim edilir.'),
                ('iade', 'İade ve değişim', 'Ürünü teslim aldıktan sonra 14 gün içinde ücretsiz değiştirebilir veya iade edebilirsiniz. Etiketi çıkarılmamış, kullanılmamış ürünler kabul edilir.'),
                ('beden', 'Beden tablosu', 'Bedenler standarttır: XS 34, S 36, M 38, L 40, XL 42. İki beden arasında kalırsanız büyük bedeni öneririz; sorularınız için bize yazın.')]),
    dict(key='k8', dosya='k8-butik-giyim-koyu', marka='Gece Butik', veri=GIY, opt=OPT_G, kat1='triko',
         map='--s-bg:var(--bg);--s-ink:var(--ink);--s-mut:var(--mut);--s-card:var(--cr);--s-ln:var(--ln);--s-ac:var(--ac);--s-r:22px;--s-fb:var(--fb);--s-fh:var(--fh);--s-hw:300',
         adres='Beşiktaş, İstanbul', mail='merhaba@gecebutik.example', alt='Kadın giyim ve aksesuar',
         bilgi=[('hakkimizda', 'Hakkımızda', 'Gece Butik, akşam ve gündüz giyilebilen sade parçalar sunar. Koyu tonlar ve doğal dokular koleksiyonun temelidir.'),
                ('kargo', 'Kargo ve teslimat', 'Saat 16.00’a kadar verilen siparişler aynı gün kargoya çıkar. 1.500 ₺ ve üzeri siparişlerde kargo ücretsizdir.'),
                ('iade', 'İade ve değişim', 'Teslimattan sonra 14 gün içinde ücretsiz değişim ve iade yapabilirsiniz.'),
                ('beden', 'Beden tablosu', 'Bedenler standarttır: XS 34, S 36, M 38, L 40, XL 42.')]),
    dict(key='k9', dosya='k9-butik-giyim-vitrin', marka='Sade Butik', veri=GIY, opt=OPT_G, kat1='triko',
         map='--s-bg:var(--bg);--s-ink:var(--ink);--s-mut:var(--mut);--s-card:var(--card);--s-ln:var(--ln);--s-ac:var(--ac);--s-r:24px;--s-fb:var(--fb);--s-fh:var(--fb);--s-hw:500',
         adres='Çankaya, Ankara', mail='merhaba@sadebutik.example', alt='Kadın ve erkek giyim',
         bilgi=[('hakkimizda', 'Hakkımızda', 'Sade Butik, kadın ve erkek için az ama seçilmiş parçalar sunar. Vitrin her hafta yenilenir.'),
                ('kargo', 'Kargo ve teslimat', 'Aynı gün kargo, 1.500 ₺ üzeri siparişlerde ücretsiz teslimat.'),
                ('iade', 'İade ve değişim', '14 gün içinde ücretsiz değişim ve iade.'),
                ('beden', 'Beden tablosu', 'Bedenler standarttır: XS 34, S 36, M 38, L 40, XL 42.')]),
    dict(key='k10', dosya='k10-mobilya-forma', marka='Forma Mobilya', veri=MOB, opt=OPT_M, kat1='salon',
         map='--s-bg:var(--bg);--s-ink:var(--ink);--s-mut:var(--mut);--s-card:var(--cd);--s-ln:var(--ln);--s-ac:var(--ac);--s-r:22px;--s-fb:var(--fb);--s-fh:var(--fs);--s-hw:400',
         adres='Nilüfer, Bursa', mail='merhaba@formamobilya.example', alt='Koltuk, sandalye ve salon takımları',
         bilgi=[('hakkimizda', 'Hakkımızda', 'Forma, sade tasarımlı ve uzun ömürlü mobilya üretir. Masif ahşap, kaliteli kumaş ve el işçiliği ürünlerin temelidir.'),
                ('kargo', 'Teslimat ve kurulum', 'Siparişiniz 5–10 iş gününde teslim edilir. 15.000 ₺ üzeri siparişlerde teslimat ve yerinde kurulum ücretsizdir.'),
                ('iade', 'İade ve değişim', 'Teslimattan sonra 14 gün içinde koşulsuz iade edebilirsiniz; ürünü evinizden biz alırız.'),
                ('bakim', 'Bakım önerileri', 'Kadife ve keten döşemeler için nemli bezle hafifçe silin; deri ürünlerde yılda iki kez deri bakım kremi kullanın.')]),
]


def para(n):
    return f'{n:,}'.replace(',', '.') + ' ₺'


def katalog(t):
    d = t['veri']
    out = []
    for (i, n, k, f, old, pid, s, tag, pos, desc, og) in d['p']:
        p = {'id': i, 'n': n, 'k': k, 'f': f, 'i': pid, 's': s, 'pos': pos, 'd': desc, 'o': t['opt'][og]}
        if old:
            p['old'] = old
        if tag:
            p['t'] = tag
        out.append(p)
    return out


def img(p, w=700):
    return f"https://images.pexels.com/photos/{p['i']}/pexels-photo-{p['i']}.jpeg?auto=compress&cs=tinysrgb&w={w}"


IC = {
    'home': '<path d="M4 11l8-7 8 7v9a1 1 0 0 1-1 1h-4v-6H9v6H5a1 1 0 0 1-1-1z"/>',
    'grid': '<path d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"/>',
    'bag': '<path d="M5 8h14l-1 12H6zM9 8a3 3 0 0 1 6 0"/>',
    'wa': '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/>',
    'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
}


def ic(k):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true">' + IC[k] + '</svg>')


def yama(t, html, kat):
    base = f"/tema-onizleme/{t['dosya']}"
    home = base + '.html'
    L, U, S_, C = base + '/urunler.html', base + '/urunler.html', base + '/sepet.html', base + '/iletisim.html'
    P = katalog(t)
    # menü
    nav = (f'<nav aria-label="Ana menü"><a href="{home}">Ana sayfa</a><a href="{L}">Ürünler</a>'
           f'<a href="{C}#hakkimizda">Hakkımızda</a><a href="{C}">İletişim</a></nav>')
    html, n = re.subn(r'<nav aria-label="Ana menü">.*?</nav>', lambda m: nav, html, count=1, flags=re.S)
    assert n, 'menü bulunamadı'
    # başlık bağlantıları
    def baslik(m):
        h = m.group(0)
        h = re.sub(r'class="lg" href="[^"]*"', f'class="lg" href="{home}"', h)
        h = re.sub(r'class="(pill|pl)" href="[^"]*"', lambda x: f'class="{x.group(1)}" href="{L}"', h)
        h = re.sub(r'class="sepet" href="[^"]*"', f'class="sepet" href="{S_}"', h)
        return h
    html = re.sub(r'<header.*?</header>', baslik, html, count=1, flags=re.S)
    # alt bilgi
    m = re.search(r'<footer><div class="w">(<div><a class="lg" href="[^"]*">[^<]*</a><p[^>]*>[^<]*</p></div>)', html)
    assert m, 'footer bulunamadı'
    marka = re.sub(r'class="lg" href="[^"]*"', f'class="lg" href="{home}"', m.group(1))
    c1, c2, c3 = kat
    alis = ''.join(f'<a href="{L}?kat={k}">{l}</a>' for k, l in t['veri']['cats'][:3]) + f'<a href="{L}">Tüm ürünler</a>'
    destek = ''.join(f'<a href="{C}#{k}">{l}</a>' for k, l, _ in t['bilgi'][1:])
    sirket = f'<a href="{C}#hakkimizda">Hakkımızda</a><a href="{C}">İletişim</a><a href="{S_}">Sepetim</a>'
    foot = (f'<footer><div class="w">{marka}\n<div><h5>Alışveriş</h5>{alis}</div>\n<div><h5>Destek</h5>{destek}</div>\n'
            f'<div><h5>Şirket</h5>{sirket}</div>\n<p class="cp">© {t["marka"]} · OnlineKaydet altyapısıyla</p></div></footer>')
    html = re.sub(r'<footer>.*?</footer>', lambda m: foot, html, count=1, flags=re.S)
    # mobil alt çubuk
    bar = ('<nav class="mb mb2" aria-label="Hızlı gezinme">'
           f'<a href="{home}">{ic("home")}<span>Ana sayfa</span></a>'
           f'<a href="{L}">{ic("grid")}<span>Ürünler</span></a>'
           f'<a class="fab" href="tel:+905320000000" aria-label="Ara">{ic("phone")}</a>'
           f'<a href="{S_}">{ic("bag")}<span>Sepet</span></a>'
           f'<a href="https://wa.me/905320000000">{ic("wa")}<span>WhatsApp</span></a></nav>')
    html, n = re.subn(r'<nav class="mb mb2".*?</nav>', lambda m: bar, html, count=1, flags=re.S)
    assert n, 'alt çubuk bulunamadı'
    return html, P, home


def ana_kartlar(t, html, P):
    base = f"/tema-onizleme/{t['dosya']}"
    L = base + '/urunler.html'
    D = lambda i: f'{base}/urun.html?id={i}'
    byid = {p['id']: p for p in P}
    key = t['key']
    if key in ('k7', 'k8'):
        ids = [1, 5, 8, 11]
        it = iter(ids)

        def kart(m):
            p = byid[next(it)]
            s = m.group(0)
            s = re.sub(r'<article class="pc"( data-id="\d+")?', f'<article class="pc" data-id="{p["id"]}"', s)
            s = re.sub(r'(<img src=")[^"]*(" alt=")[^"]*(")', lambda x: f'{x.group(1)}{img(p, 700)}{x.group(2)}{p["n"]}{x.group(3)}', s, count=1)
            s = re.sub(r'style="object-position:[^"]*"', f'style="object-position:{p["pos"]}"', s, count=1)
            s = re.sub(r'<a class="ad" href="[^"]*"( data-add="\d+")?', f'<a class="ad" href="#" data-add="{p["id"]}"', s)
            s = re.sub(r'<h4>[^<]*</h4>', f'<h4>{p["n"]}</h4>', s, count=1)
            s = re.sub(r'<p>[^<]*</p>', f'<p>{p["s"]}</p>', s, count=1)
            fy = para(p['f']) + (f' <s>{para(p["old"])}</s>' if p.get('old') else '')
            s = re.sub(r'<div class="fy">.*?</div>', lambda x: f'<div class="fy">{fy}</div>', s, count=1)
            s = re.sub(r'<span class="tag">[^<]*</span>', '', s)
            if p.get('t'):
                s = s.replace('<span class="fv">', f'<span class="tag">{p["t"]}</span><span class="fv">', 1)
            return s
        html = re.sub(r'<article class="pc"[^>]*>.*?</article>', kart, html, flags=re.S)
        # öne çıkan kart
        p = byid[2]
        html = re.sub(r'(<div class="rz"><img src=")[^"]*(")', lambda x: f'{x.group(1)}{img(p, 600)}{x.group(2)}', html, count=1)
        html = re.sub(r'(<div class="rz">.*?<small>Haftanın seçimi</small><b>)[^<]*(</b><small>)[^<]*(</small><a class="pill" href=")[^"]*(")',
                      lambda x: f'{x.group(1)}{p["n"]}{x.group(2)}{para(p["f"])}{x.group(3)}{D(2)}{x.group(4)}', html, count=1, flags=re.S)
        # koleksiyon kartları
        ks = iter(['triko', 'dis', 'elbise'])
        html = re.sub(r'<a class="kc" href="[^"]*"', lambda x: f'<a class="kc" href="{L}?kat={next(ks)}"', html)
        html = html.replace('<a class="pill o" href="#">Tümünü gör', f'<a class="pill o" href="{L}">Tümünü gör')
        html = re.sub(r'(<a class="pill" href=")#urunler(">Koleksiyonu keşfet)', lambda x: f'{x.group(1)}{L}{x.group(2)}', html)
        html = re.sub(r'(<div class="mc"><b>\+120</b>Yeni sezon ürün<a href=")[^"]*(")', lambda x: f'{x.group(1)}{L}{x.group(2)}', html)
    elif key == 'k9':
        ids = iter([5, 2, 6, 9, 11])

        def pk(m):
            p = byid[next(ids)]
            s = m.group(0)
            s = re.sub(r'<article class="pk( big)?"( data-id="\d+")?', lambda x: f'<article class="pk{x.group(1) or ""}" data-id="{p["id"]}"', s)
            s = re.sub(r'(<img src=")[^"]*(" alt=")[^"]*(")', lambda x: f'{x.group(1)}{img(p, 700)}{x.group(2)}{p["n"]}{x.group(3)}', s, count=1)
            s = re.sub(r'style="object-position:[^"]*"', f'style="object-position:{p["pos"]}"', s, count=1)
            s = re.sub(r'<button class="ad"( data-add="\d+")?', f'<button class="ad" data-add="{p["id"]}"', s)
            s = re.sub(r'<h4>[^<]*</h4>', f'<h4>{p["n"]}</h4>', s, count=1)
            s = re.sub(r'<p>[^<]*</p>', f'<p>{p["s"]}</p>', s, count=1)
            s = re.sub(r'<div class="fy">.*?</div>', f'<div class="fy">{para(p["f"])}</div>', s, count=1)
            s = re.sub(r'<span class="tg2">[^<]*</span>', '', s)
            if p.get('t'):
                s = s.replace('<button class="ad"', f'<span class="tg2">{p["t"]}</span><button class="ad"', 1)
            return s
        html = re.sub(r'<article class="pk[ "].*?</article>', pk, html, flags=re.S)
        # tek ürün bölümü
        p = byid[6]
        html = re.sub(r'(<div class="pic"><img src=")[^"]*(" alt=")[^"]*(")', lambda x: f'{x.group(1)}{img(p, 1100)}{x.group(2)}{p["n"]}{x.group(3)}', html, count=1)
        html = re.sub(r'<div><h2>[^<]*</h2><div class="fy">[^<]*</div>', f'<div><h2>{p["n"]}</h2><div class="fy">{para(p["f"])}</div>', html, count=1)
        html = re.sub(r'<p class="ln">[^<]*</p>', f'<p class="ln">{p["d"]}</p>', html, count=1)
        html = html.replace('<a class="pill" href="#sepet" style="margin-top:26px">Sepete ekle →</a>', f'<a class="pill" href="#" data-add="{p["id"]}" style="margin-top:26px">Sepete ekle →</a>')
        # sepet özeti
        c1, c2 = byid[2], byid[5]
        itm = iter([c1, c2])
        html = re.sub(r'<div class="it"><img src="[^"]*" alt="" style="[^"]*"><div><b>[^<]*</b><small>([^<]*)</small></div><b>[^<]*</b></div>',
                      lambda x: (lambda p: f'<div class="it"><img src="{img(p, 300)}" alt="{p["n"]}" style="object-position:{p["pos"]}"><div><b>{p["n"]}</b><small>{x.group(1)}</small></div><b>{para(p["f"])}</b></div>')(next(itm)), html)
        tot = para(c1['f'] + c2['f'])
        html = html.replace('3.740 ₺', tot)
        html = html.replace('<a class="pill" href="/demo.html?tanit=1">Ödemeye geç →</a>', f'<a class="pill" href="{base}/sepet.html">Ödemeye geç →</a>')
        html = re.sub(r'(<div class="t tx[^"]*"><div>.*?</div><a href=")#(">)', lambda x: f'{x.group(1)}{L}{x.group(2)}', html, flags=re.S)
        html = re.sub(r'<a class="pill" href="#vitrin"', f'<a class="pill" href="{L}"', html)
        tabs = iter(['', '', ''])
    elif key == 'k10':
        ids = iter([1, 2, 8, 5])

        def pc(m):
            p = byid[next(ids)]
            s = m.group(0)
            s = re.sub(r'<article class="pc"( data-id="\d+")?', f'<article class="pc" data-id="{p["id"]}"', s)
            s = re.sub(r'background-image:url\([^)]*\)', f'background-image:url({img(p, 900)})', s, count=1)
            s = re.sub(r'<a href="[^"]*" aria-label="Ürün">', f'<a href="{D(p["id"])}" aria-label="{p["n"]}">', s)
            s = re.sub(r'<span class="nm">[^<]*</span>', f'<span class="nm">{p["n"]}</span>', s)
            s = re.sub(r'<span class="pr">[^<]*</span>', f'<span class="pr">{para(p["f"])}</span>', s)
            return s
        html = re.sub(r'<article class="pc"[^>]*>.*?</article>', pc, html, flags=re.S)
        ks = iter(['salon', 'yatak', 'yemek'])
        html = re.sub(r'<a class="cc" href="[^"]*"', lambda x: f'<a class="cc" href="{L}?kat={next(ks)}"', html)
        html = re.sub(r'(<div class="tp">)(.*?)(</div>)',
                      lambda x: x.group(1) + f'<a href="{L}?kat=salon">Salon</a><a href="{L}?kat=yatak">Yatak odası</a><a href="{L}?kat=yemek">Yemek odası</a>' + x.group(3), html, count=1, flags=re.S)
        html = re.sub(r'(<a class="pl" href=")[^"]*(")', lambda x: f'{x.group(1)}{L}{x.group(2)}', html, count=1)
    return html


def enjekte(html, t, P, home, view=None):
    base = f"/tema-onizleme/{t['dosya']}"
    veri = {'key': t['key'], 'brand': t['marka'], 'base': base, 'home': home, 'c': [{'k': k, 'l': l} for k, l in t['veri']['cats']],
            'ft': t['veri']['ft'], 'free': t['veri']['free'], 'fee': t['veri']['fee'], 'p': P}
    if 'id="shop-map"' not in html:
        html = html.replace('</head>', f'<link rel="stylesheet" href="/tema-onizleme/shop/shop.css?v=1"><style id="shop-map">:root{{{t["map"]}}}</style></head>', 1)
    html = re.sub(r'<script id="shop-data">.*?</script><script src="/tema-onizleme/shop/shop.js[^"]*" defer></script>', '', html, flags=re.S)
    veri_js = json.dumps(veri, ensure_ascii=False, separators=(',', ':'))
    html = html.replace('</body>', f'<script id="shop-data">window.SHOP={veri_js};</script><script src="/tema-onizleme/shop/shop.js?v=1" defer></script></body>', 1)
    return html


def alt_sayfa(html, t, view, baslik, aciklama, ic_html):
    m0 = html.index('<main')
    m1 = html.index('</main>') + len('</main>')
    govde = f'<main id="shop-main" data-view="{view}">{ic_html}</main>'
    s = html[:m0] + govde + html[m1:]
    s = re.sub(r'<title>.*?</title>', f'<title>{baslik} · {t["marka"]} | OnlineKaydet</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{aciklama}">', s, count=1)
    s = re.sub(r'<link rel="canonical"[^>]*>', '', s)
    return s


def iletisim(t):
    base = f"/tema-onizleme/{t['dosya']}"
    bl = ''.join(f'<div class="box" id="{k}"><h3>{b}</h3><p>{m}</p></div>' for k, b, m in t['bilgi'])
    return (f'<div class="w s-wrap"><div class="s-head"><div><h1>İletişim</h1><p>Sorularınız için bize yazın veya arayın.</p></div></div>'
            f'<div class="s-ct"><div class="box"><h3>{t["marka"]}</h3><p>{t["alt"]}.</p><p>Adres: {t["adres"]}<br>Çalışma saatleri: hafta içi 10.00–19.00, cumartesi 10.00–17.00<br>E-posta: {t["mail"]}</p>'
            f'<div class="ac"><a class="s-btn" href="tel:+905320000000">Hemen ara</a><a class="s-btn o" href="https://wa.me/905320000000">WhatsApp ile yaz</a></div></div>'
            f'<div class="box"><h3>Bize yazın</h3><form class="s-f" id="s-contact"><input required placeholder="Ad soyad" autocomplete="name"><input required type="email" placeholder="E-posta" autocomplete="email"><textarea required placeholder="Mesajınız"></textarea><button class="s-btn" type="submit">Gönder</button></form></div></div>'
            f'<div class="s-info-g">{bl}</div></div>')


def calistir():
    for t in TEMALAR:
        yol = os.path.join(KOK, t['dosya'] + '.html')
        html = open(yol, encoding='utf-8').read()
        html, P, home = yama(t, html, (0, 0, 0))
        html = ana_kartlar(t, html, P)
        html = enjekte(html, t, P, home)
        open(yol, 'w', encoding='utf-8').write(html)
        d = os.path.join(KOK, t['dosya'])
        os.makedirs(d, exist_ok=True)
        sayfalar = [
            ('urunler', 'list', 'Ürünler', f'{t["marka"]} tüm ürünler', ''),
            ('urun', 'detail', 'Ürün', f'{t["marka"]} ürün detayı', ''),
            ('sepet', 'cart', 'Sepetim', f'{t["marka"]} sepet', ''),
            ('iletisim', 'contact', 'İletişim', f'{t["marka"]} iletişim ve bilgi', iletisim(t)),
        ]
        for dosya, view, baslik, ac, ic_html in sayfalar:
            s = alt_sayfa(html, t, view, baslik, ac, ic_html)
            open(os.path.join(d, dosya + '.html'), 'w', encoding='utf-8').write(s)
        print(t['dosya'], 'tamam')


if __name__ == '__main__':
    calistir()
