#!/usr/bin/env python3
"""Blog: yeni yazıları kurar, eski yazılara okuma bilgisi, içindekiler,
ilgili yazılar ve BlogPosting verisi ekler, blog.html listesini yeniden yazar,
sitemap-blog.xml'i günceller. Tekrar çalıştırılabilir (idempotent)."""
import html, json, math, os, re, subprocess, sys
from datetime import date

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(KOK, 'site')
KABUK = 'blog-kuafor-randevu-duzeni.html'
ALAN = 'https://onlinekaydet.com'
BUGUN = '2026-12-14'

FOTO = {  # yeni yazılar için siteden seçilmiş gerçek fotoğraflar (Pexels)
    'blog-e-ticaret-sitesi-acmak-icin-gerekenler': ('9052803', 'Dizüstü bilgisayarda açık bir web sitesi'),
    'blog-pazaryeri-mi-kendi-site-mi': ('7674983', 'Sipariş paketleyen satıcı'),
    'blog-google-isletme-profili-yerel-musteri': ('7772022', 'Dükkânında dizüstü bilgisayarla çalışan esnaf'),
    'blog-whatsapp-ile-musteri-iletisimi': ('8681897', 'Telefonla müşteriyle görüşen işletme sahibi'),
    'blog-kargo-anlasmasi-ve-desi': ('6667684', 'Paketleme ve teslimat hazırlığı'),
    'blog-stok-sayimi-nasil-yapilir': ('4487383', 'Depoda raflar arasında çalışan ekip'),
    'blog-kupon-ve-indirim-stratejisi': ('6214382', 'Akıllı telefonla çevrimiçi alışveriş'),
    'blog-telefonla-urun-fotografi': ('36697538', 'Stüdyoda ürün çekimi yapan fotoğrafçı'),
    'blog-musteri-yorumu-toplama': ('8422708', 'Markette müşteriye yardım eden çalışan'),
    'blog-gun-sonu-kasa-kapanisi': ('34638901', 'Mağazada ödeme ve barkod okuma'),
    'blog-teknik-serviste-yedek-parca-stogu': ('33531806', 'Atölyede bilgisayar onarımı'),
    'blog-sezon-oncesi-bakim-kampanyasi': ('7347538', 'Klima bakımı yapan teknisyen'),
}
KAT_ADI = {'Servis': 'Teknik servis'}  # eski grup adını yeni adla birleştir
KAT_SIRA = ['E-ticaret', 'Pazarlama', 'Esnaf ve kasa', 'Teknik servis', 'Randevu',
            'Güzellik ve bakım', 'Yeme içme', 'Perakende', 'Araç ve servis',
            'Ev ve yaşam hizmetleri', 'Sağlık', 'Spor ve sağlıklı yaşam',
            'Emlak ve gayrimenkul', 'Taşıma ve lojistik', 'Yaratıcı hizmetler', 'Eğitim']
AY = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos',
      'Eylül', 'Ekim', 'Kasım', 'Aralık']


def oku(f):
    return open(os.path.join(SITE, f), encoding='utf-8').read()


def yaz(f, s):
    open(os.path.join(SITE, f), 'w', encoding='utf-8').write(s)


def e(t):
    return html.escape(t, quote=True)


def duz(t):
    return re.sub(r'<[^>]+>', '', t)


def kimlik(t):
    t = duz(t).lower()
    for a, b in zip('çğıöşüâî', 'cgiosuai'):
        t = t.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')[:48]


def tarih_tr(iso):
    y, m, d = map(int, iso[:10].split('-'))
    return f'{d} {AY[m-1]} {y}'


def foto_url(pid, w):
    return f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w={w}'


def img(pid, alt, sizes, w, h, lazy=True):
    ss = ', '.join(f'{foto_url(pid, x)} {x}w' for x in (480, 800, 1200, 1600))
    yuk = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return (f'<img src="{foto_url(pid, 1200)}" srcset="{ss}" sizes="{sizes}" alt="{e(alt)}" '
            f'width="{w}" height="{h}"{yuk} decoding="async">')


def ilk_tarih(f):
    try:
        out = subprocess.run(['git', '-C', KOK, 'log', '--diff-filter=A', '--format=%aI', '--',
                              'site/' + f], capture_output=True, text=True).stdout.split()
        return out[-1][:10] if out else BUGUN
    except Exception:
        return BUGUN


def okuma_dk(s):
    i = s.find('<div class="pgh')
    j = s.find('<section id="kayit"')
    govde = re.sub(r'<style.*?</style>|<script.*?</script>|<!--bm-->.*?<!--/bm-->|<!--bi-->.*?<!--/bi-->', '', s[i:j], flags=re.S)
    return max(3, math.ceil(len(duz(govde).split()) / 200))


# ---------------------------------------------------------------- yeni yazılar
def yeni_govde(x):
    p = []
    for k, b in enumerate(x['bolumler']):
        t = ' t' if k % 2 else ''
        ic = ''.join(f'<p>{c}</p>' for c in b['p'])
        if b.get('liste'):
            ic += '<ul>' + ''.join(f'<li>{c}</li>' for c in b['liste']) + '</ul>'
        p.append(f'<section class="kk{t}"><div class="w"><h2>{b["h2"]}</h2>{ic}</div></section>')
    p.append('<section class="kk"><div class="w"><h2>Kontrol listesi</h2><ul style="list-style:none;padding-left:0">'
             + ''.join(f'<li>&#9744; {c}</li>' for c in x['kontrol']) + '</ul></div></section>')
    sss = ''.join(f'<details{" open" if k == 0 else ""}><summary>{q["s"]}</summary><p>{q["c"]}</p></details>'
                  for k, q in enumerate(x['sss']))
    p.append(f'<section id="sss"><div class="w"><div class="sss"><h2>Sık sorulan sorular</h2><div>{sss}</div></div></div></section>')
    il = list(x['ilgili']) + [['/demo.html', 'İlk 6 ay ücretsiz'], ['/blog.html', 'Tüm blog yazıları']]
    p.append('<section class="kk t"><div class="w"><h2>İlgili sayfalar</h2><ul>'
             + ''.join(f'<li><a href="{a}">{b}</a></li>' for a, b in il) + '</ul></div></section>')
    return ''.join(p)


def yeni_yazi(kabuk, x):
    s = kabuk
    slug = x['slug']
    url = f'{ALAN}/{slug}.html'
    bas, acik = x['baslik'], x['aciklama']
    s = re.sub(r'<title>.*?</title>', f'<title>{e(bas)}</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(acik)}">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', s, count=1)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(bas)}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(acik)}">', s, count=1)
    s = re.sub(r'<meta name="twitter:title" content="[^"]*">', f'<meta name="twitter:title" content="{e(bas)}">', s)
    s = re.sub(r'<meta name="twitter:description" content="[^"]*">', f'<meta name="twitter:description" content="{e(acik)}">', s)
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": duz(q['s']), "acceptedAnswer": {"@type": "Answer", "text": duz(q['c'])}}
        for q in x['sss']]}
    s = re.sub(r'<script type="application/ld\+json">.*?</script>',
               lambda m: '<script type="application/ld+json">' + json.dumps(faq, ensure_ascii=False) + '</script>', s, count=1, flags=re.S)
    # kahraman
    i = s.find('<div class="pgh')
    j = s.find('<!--ft-->', i)
    pid, alt = FOTO[slug]
    kah = ('<div class="pgh"><div class="w"><div><nav class="crumb" aria-label="Sayfa yolu"><a href="/">Ana sayfa</a> / '
           f'<a href="/blog.html">Blog</a></nav><h1>{bas}</h1><p>{x["ozet"]}</p><div class="acts">'
           '<a class="bt" href="/demo.html">6 ay ücretsiz başlayın</a><a class="bt l" href="/fiyatlar.html">Paketleri görün</a></div></div></div></div>')
    band = ('<!--ft--><section class="ft-band"><div class="w"><figure class="ftb">'
            + img(pid, alt, '(max-width: 1240px) 100vw, 1200px', 1600, 700, lazy=False)
            + '</figure></div></section><!--/ft-->')
    k = s.find('<section class="kk"', j)
    stil_i = s.find('<style>.kk{', j)
    if 0 <= stil_i < k:
        k = stil_i
    stil = re.search(r'<style>\.kk\{.*?</style>', s, re.S).group(0)
    son = s.find('<section id="kayit"')
    s = s[:i] + kah + band + stil + yeni_govde(x) + s[son:]
    return s


# ------------------------------------------------------- tüm yazılara ekler
def bilgi_ekle(s, f, kat, katalog):
    # eski eklemeleri temizle
    s = re.sub(r'<!--bm-->.*?<!--/bm-->', '', s, flags=re.S)
    s = re.sub(r'<!--bi-->.*?<!--/bi-->', '', s, flags=re.S)
    s = re.sub(r'<script type="application/ld\+json" id="bp-ld">.*?</script>\n?', '', s, flags=re.S)
    # breadcrumb'daki Blog'u bağlantı yap
    s = s.replace('<a href="/">Ana sayfa</a> / Blog</nav>', '<a href="/">Ana sayfa</a> / <a href="/blog.html">Blog</a></nav>', 1)
    # h2'lere kimlik ver
    ids = []

    def h2(m):
        bas = m.group(1)
        if 'İlgili sayfalar' in bas or 'Sık sorulan' in bas:
            return f'<h2>{bas}</h2>'
        k = kimlik(bas)
        while k in [a for a, _ in ids]:
            k += '-2'
        ids.append((k, duz(bas)))
        return f'<h2 id="{k}">{bas}</h2>'
    i = s.find('<div class="pgh')
    j = s.find('<section id="kayit"')
    govde = re.sub(r'(<section class="kk[^"]*"><div class="w">)<h2(?: id="[^"]*")?>(.*?)</h2>',
                   lambda m: m.group(1) + h2(re.match(r'(.*)', m.group(2), re.S)), s[i:j], flags=re.S)
    a1 = govde.find('<article class="art">')
    if a1 >= 0:
        a2 = govde.find('</article>', a1)
        art = re.sub(r'<h2(?: id="[^"]*")?>(.*?)</h2>', lambda m: h2(re.match(r'(.*)', m.group(1), re.S)), govde[a1:a2], flags=re.S)
        govde = govde[:a1] + art + govde[a2:]
    s = s[:i] + govde + s[j:]
    bilgi = katalog[f]
    toc = ''.join(f'<li><a href="#{k}">{e(t)}</a></li>' for k, t in ids)
    bm = (f'<!--bm--><section class="bm"><div class="w"><div class="bm-ust"><span class="bm-k">{e(kat)}</span>'
          f'<span>{bilgi["dk"]} dk okuma</span><span>Güncelleme: {tarih_tr(BUGUN)}</span></div>'
          + (f'<nav class="btoc" aria-label="İçindekiler"><b>Bu yazıda</b><ol>{toc}</ol></nav>' if len(ids) >= 3 else '')
          + '</div></section><!--/bm-->')
    adaylar = [s.find(x) for x in ('<section><div class="w"><article class="art">', '<style>.kk{', '<section class="kk')]
    k = min(x for x in adaylar if x >= 0)
    s = s[:k] + bm + s[k:]
    # ilgili yazılar: aynı kategoriden, yoksa en yeni
    ayni = [g for g, v in katalog.items() if g != f and v['kat'] == kat]
    diger = [g for g, v in sorted(katalog.items(), key=lambda kv: kv[1]['tarih'], reverse=True) if g != f and g not in ayni]
    sec = (ayni + diger)[:3]
    kart = ''.join(kart_html(g, katalog[g], kucuk=True) for g in sec)
    bi = (f'<!--bi--><section class="bilg"><div class="w"><h2>Bunlar da işinize yarayabilir</h2>'
          f'<div class="bkart">{kart}</div></div></section><!--/bi-->')
    j = s.find('<section id="kayit"')
    s = s[:j] + bi + s[j:]
    # BlogPosting verisi
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": bilgi['baslik'][:110],
          "description": bilgi['aciklama'], "image": foto_url(bilgi['foto'], 1200),
          "datePublished": bilgi['tarih'], "dateModified": BUGUN, "inLanguage": "tr-TR",
          "mainEntityOfPage": f"{ALAN}/{f}", "articleSection": kat,
          "author": {"@type": "Organization", "name": "OnlineKaydet", "url": ALAN + "/"},
          "publisher": {"@type": "Organization", "name": "OnlineKaydet", "url": ALAN + "/",
                        "logo": {"@type": "ImageObject", "url": ALAN + "/og-kart.png"}}}
    s = s.replace('</head>', '<script type="application/ld+json" id="bp-ld">'
                  + json.dumps(ld, ensure_ascii=False) + '</script>\n</head>', 1)
    return s


def kart_html(f, v, kucuk=False, one=False):
    sinif = 'bk one' if one else 'bk'
    w, h = (800, 500) if one else (600, 380)
    sizes = '(max-width: 900px) 100vw, 640px' if one else '(max-width: 900px) 100vw, 380px'
    return (f'<a class="{sinif}" href="/{f}" data-k="{e(v["kat"])}"><figure>{img(v["foto"], v["alt"], sizes, w, h)}</figure>'
            f'<div class="bk-i"><span class="bk-k">{e(v["kat"])}</span><b>{e(v["baslik"])}</b>'
            + ('' if kucuk else f'<p>{e(v["aciklama"])}</p>')
            + f'<span class="bk-a">{v["dk"]} dk okuma · {tarih_tr(v["tarih"])}</span></div></a>')


# ------------------------------------------------------------- katalog
def eski_kategoriler():
    s = oku('blog.html')
    kat = {}
    for m in re.finditer(r'<h2[^>]*>([^<]+)</h2><div class="blg">(.*?)</div>', s, re.S):
        for h in re.findall(r'href="/([^"]+)"', m.group(2)):
            kat[h] = KAT_ADI.get(m.group(1), m.group(1))
    return kat


def katalog_kur(yeni):
    kayit = 'tools/blog_katalog.json'
    yol = os.path.join(KOK, kayit)
    eski_kat = json.load(open(yol)) if os.path.exists(yol) else {}
    if not eski_kat:
        eski_kat = {k: v for k, v in eski_kategoriler().items()}
        json.dump(eski_kat, open(yol, 'w'), ensure_ascii=False, indent=1)
    for x in yeni:
        eski_kat[x['slug'] + '.html'] = x['kategori']
    kat = {}
    for f in sorted(os.listdir(SITE)):
        if not (f.startswith('blog-') and f.endswith('.html')):
            continue
        s = oku(f)
        bas = duz(re.search(r'<h1>(.*?)</h1>', s, re.S).group(1)).strip()
        aci = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))
        m = re.search(r'<!--ft--><section class="ft-band[^"]*">.*?pexels-photo-(\d+).*?alt="([^"]*)"', s, re.S)
        pid, alt = (m.group(1), html.unescape(m.group(2))) if m else ('7772022', 'İşletme sahibi')
        if f[:-5] in FOTO:
            pid, alt = FOTO[f[:-5]]
        yeni_mi = f[:-5] in {x['slug'] for x in yeni}
        kat[f] = {'kat': eski_kat.get(f, 'Rehber'), 'baslik': bas, 'aciklama': aci, 'foto': pid, 'alt': alt,
                  'tarih': BUGUN if yeni_mi else ilk_tarih(f), 'dk': okuma_dk(s)}
    return kat


# ------------------------------------------------------------- blog.html
def blog_sayfa(katalog, one_cikan):
    s = oku('blog.html')
    i = s.find('<div class="pgh')
    j = s.find('<section id="kayit"')
    katlar = [k for k in KAT_SIRA if any(v['kat'] == k for v in katalog.values())]
    katlar += sorted({v['kat'] for v in katalog.values()} - set(katlar))
    sira = sorted(katalog.items(), key=lambda kv: (kv[1]['tarih'], kv[0]), reverse=True)
    kah = ('<div class="pgh blh"><div class="w"><div><nav class="crumb" aria-label="Sayfa yolu"><a href="/">Ana sayfa</a> / Blog</nav>'
           '<h1>Küçük işletmeler için pratik rehberler</h1><p>E-ticaret, randevu, servis kaydı, stok ve kasa üzerine '
           f'kısa ve uygulanabilir yazılar. {len(katalog)} yazı, {len(katlar)} konu.</p></div></div></div>')
    one = katalog[one_cikan]
    ust = (f'<section class="bl-ust"><div class="w">{kart_html(one_cikan, one, one=True)}'
           '<div class="bl-yan"><b>Son eklenenler</b>'
           + ''.join([f'<a href="/{f}"><span>{e(v["kat"])}</span>{e(v["baslik"])}</a>'
                      for f, v in sira if f != one_cikan][:5])
           + '</div></div></section>')
    cip = ('<div class="bl-cip" role="toolbar" aria-label="Konuya göre süz"><button type="button" class="on" data-k="">Tümü</button>'
           + ''.join(f'<button type="button" data-k="{e(k)}">{e(k)} <i>{sum(v["kat"] == k for v in katalog.values())}</i></button>' for k in katlar)
           + '</div>')
    liste = ''.join(kart_html(f, v) for f, v in sira)
    js = ('<script>(function(){var c=document.querySelector(".bl-cip");if(!c)return;c.addEventListener("click",function(e){'
          'var b=e.target.closest("button");if(!b)return;var k=b.getAttribute("data-k");'
          'c.querySelectorAll("button").forEach(function(x){x.classList.toggle("on",x===b)});'
          'document.querySelectorAll(".bl-grid .bk").forEach(function(a){a.hidden=!!k&&a.getAttribute("data-k")!==k})});})();</script>')
    govde = (kah + ust + f'<section class="bl-tum"><div class="w"><h2>Tüm yazılar</h2>{cip}<div class="bl-grid">{liste}</div></div></section>' + js)
    s = s[:i] + govde + s[j:]
    ld = {"@context": "https://schema.org", "@type": "Blog", "name": "OnlineKaydet Blog", "url": ALAN + "/blog.html",
          "inLanguage": "tr-TR", "blogPost": [{"@type": "BlogPosting", "headline": v['baslik'][:110],
                                               "url": f"{ALAN}/{f}", "datePublished": v['tarih']} for f, v in sira]}
    s = re.sub(r'<script type="application/ld\+json" id="blog-ld">.*?</script>\n?', '', s, flags=re.S)
    s = s.replace('</head>', '<script type="application/ld+json" id="blog-ld">' + json.dumps(ld, ensure_ascii=False) + '</script>\n</head>', 1)
    yaz('blog.html', s)


def sitemap(katalog):
    f = os.path.join(SITE, 'sitemap-blog.xml')
    s = open(f, encoding='utf-8').read()
    for g, v in katalog.items():
        loc = f'{ALAN}/{g}'
        if loc in s:
            s = re.sub(r'(<loc>' + re.escape(loc) + r'</loc>\s*<lastmod>)[^<]*', r'\g<1>' + BUGUN, s)
        else:
            s = s.replace('</urlset>', f'  <url>\n    <loc>{loc}</loc>\n    <lastmod>{BUGUN}</lastmod>\n  </url>\n</urlset>')
    s = re.sub(r'(<loc>' + re.escape(ALAN + '/blog.html') + r'</loc>\s*<lastmod>)[^<]*', r'\g<1>' + BUGUN, s)
    open(f, 'w', encoding='utf-8').write(s)


def main():
    yeni = json.load(open(os.path.join(KOK, 'tools/blog_yeni.json'), encoding='utf-8'))
    kabuk = oku(KABUK)
    kabuk = re.sub(r'<!--bm-->.*?<!--/bm-->|<!--bi-->.*?<!--/bi-->', '', kabuk, flags=re.S)
    kabuk = re.sub(r'<script type="application/ld\+json" id="bp-ld">.*?</script>\n?', '', kabuk, flags=re.S)
    for x in yeni:
        yaz(x['slug'] + '.html', yeni_yazi(kabuk, x))
    katalog = katalog_kur(yeni)
    for f, v in katalog.items():
        yaz(f, bilgi_ekle(oku(f), f, v['kat'], katalog))
    blog_sayfa(katalog, yeni[0]['slug'] + '.html')
    sitemap(katalog)
    print(len(katalog), 'yazı;', len(yeni), 'yeni')


if __name__ == '__main__':
    main()
