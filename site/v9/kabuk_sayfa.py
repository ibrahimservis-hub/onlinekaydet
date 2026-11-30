# -*- coding: utf-8 -*-
"""Yeni araç ve özellik sayfaları için ortak kabuk.

İskelet olarak qr-kod-olusturucu.html kullanılır: üst menü, kampanya şeridi, alt bilgi ve ortak betikler oradan gelir.
Sayfaya özgü olan başlık, açıklama, canonical, og etiketleri, yapılandırılmış veri, <main> içeriği ve sayfa betikleri değişir.
"""
import html
import json
import os
import re

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
URL = 'https://onlinekaydet.com'
E = html.escape


def ld(o):
    return '<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False)


def sss_ld(sss):
    return ld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": s, "acceptedAnswer": {"@type": "Answer", "text": c}} for s, c in sss]})


def yol_ld(yol, slug, ad):
    it = [{"@type": "ListItem", "position": 1, "name": "Ana sayfa", "item": URL + "/"}]
    for i, (a, u) in enumerate(yol):
        it.append({"@type": "ListItem", "position": i + 2, "name": a, "item": URL + "/" + u})
    it.append({"@type": "ListItem", "position": len(it) + 1, "name": ad, "item": URL + "/" + slug})
    return ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": it})


def sss_html(sss):
    return '<section id="sss"><div class="w"><div class="sss"><h2>Sık sorulan sorular</h2><div>%s</div></div></div></section>' % ''.join(
        '<details%s><summary>%s</summary><p>%s</p></details>' % (' open' if i == 0 else '', E(s), E(c)) for i, (s, c) in enumerate(sss))


def hero(yol, ad, h1, lead, acts):
    cr = '<a href="index.html">Ana sayfa</a> / ' + ''.join('<a href="%s">%s</a> / ' % (u, E(a)) for a, u in yol) + E(ad)
    bt = ''.join('<a class="bt%s" href="%s">%s</a>' % ('' if i == 0 else ' l', u, E(a)) for i, (a, u) in enumerate(acts))
    return ('<div class="pgh"><div class="w"><div><nav class="crumb" aria-label="Sayfa yolu">%s</nav><h1>%s</h1><p>%s</p>'
            '<div class="acts">%s</div></div></div></div>') % (cr, E(h1), lead, bt)


def yaz(slug, title, desc, govde, ldler, css=(), js=(), robots=None, iskelet='qr-kod-olusturucu.html'):
    t = open(os.path.join(SITE, iskelet), encoding='utf-8').read()
    bas, govde_eski = t.split('</head>', 1)
    bas = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title, False), bas, flags=re.S)
    bas = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % E(desc), bas)
    bas = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s/%s">' % (URL, slug), bas)
    bas = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s/%s">' % (URL, slug), bas)
    bas = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % E(title), bas)
    bas = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % E(desc), bas)
    if robots:
        bas = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="%s">' % robots, bas)
    bas = re.sub(r'<script type="application/ld\+json">.*?</script>', '', bas, flags=re.S)
    bas = bas.replace('<link rel="stylesheet" href="/v9/servis-fisi.css?v=2">', '')
    bas += ''.join('<link rel="stylesheet" href="%s">' % c for c in css) + ''.join(ldler)
    on, son = govde_eski.split('<main>', 1)
    _, son = son.split('</main>', 1)
    son = re.sub(r'<script src="/v9/(lib-qrcode|qr-barkod)\.js\?v=\d+" defer></script>', '', son)
    son = son.replace('</body>', ''.join('<script src="%s" defer></script>' % j for j in js) + '</body>')
    out = bas + '</head>' + on + '<main><div class="eski"><div id="icerik">\n' + govde + '\n</div></div></main>' + son
    open(os.path.join(SITE, slug), 'w', encoding='utf-8').write(out)
    return slug
