#!/usr/bin/env python3
"""Ana sayfadaki üst alanı (kampanya şeridi, koyu logo/menü, mobil çekmece, mobil alt bar, alt bilgi)
diğer sayfalara taşır.

1. site/v9/ust-genel.css dosyasını ana-yeni.css'in üst alan kısmından ve ust-yeni.css'ten üretir
   (yalnız body.ay-ust içinde geçerli; sayfa içerikleri değişmez).
2. <body class="nxi"> olan sayfalara ay-ust sınıfını, şerit/menü/alt bar işaretlemesini,
   stil bağlantısını ve şerit sayaç betiğini ekler. Tekrar çalışınca aynı sonuç.
"""
import glob
import importlib.util
import os
import re
import sys

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(KOK, 'site')
CSS_V = '2'
IC_V = '2'

_sp = importlib.util.spec_from_file_location('ana_yeni', os.path.join(KOK, 'tools', 'ana_yeni.py'))
ana = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(ana)


def parcala(css):
    """En üst düzey parçalar: (tür, metin). tür: yorum, kural, at."""
    out, i, n = [], 0, len(css)
    while i < n:
        if css[i].isspace():
            i += 1
            continue
        if css.startswith('/*', i):
            j = css.index('*/', i) + 2
            out.append(('yorum', css[i:j]))
            i = j
            continue
        j = css.index('{', i)
        derinlik, k = 0, j
        while True:
            c = css[k]
            if c == '{':
                derinlik += 1
            elif c == '}':
                derinlik -= 1
                if derinlik == 0:
                    break
            elif css.startswith('/*', k):
                k = css.index('*/', k) + 1
            k += 1
        bas = css[i:j].strip()
        out.append(('at' if bas.startswith('@') else 'kural', css[i:k + 1]))
        i = k + 1
    return out


def secici(kural):
    s = kural[:kural.index('{')]
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    return [x.strip() for x in s.split(',') if x.strip()]


ICERIK = ('main.ay', '.ay-tnt', '.ay-serit', '.ay-sss', '.ay-gun', '.ay-sek', '.ay-mod', '.ay-fiyat')


def kural_kalsin(kural):
    sec = secici(kural)
    return not all(any(k in x for k in ICERIK) for x in sec)


def suz(parcalar):
    out = []
    for tur, m in parcalar:
        if tur == 'yorum':
            out.append(m)
        elif tur == 'kural':
            if kural_kalsin(m):
                out.append(m)
        else:
            bas = m[:m.index('{')].strip()
            if bas.startswith('@media'):
                ic = suz(parcala(m[m.index('{') + 1:m.rindex('}')]))
                ic = [x for x in ic if not x.startswith('/*')]
                if ic:
                    out.append(bas + '{\n ' + '\n '.join(ic) + '\n}')
            else:
                out.append(m)
    return out


def css_uret():
    ay = open(os.path.join(SITE, 'v9/ana-yeni.css')).read()
    ay = ay[:ay.index('/* temel */')]
    ust = open(os.path.join(SITE, 'v9/ust-yeni.css')).read()
    parca = []
    for tur, m in parcala(ay):
        if tur == 'yorum':
            continue
        if tur == 'kural':
            sec = secici(m)
            if sec == ['body.ay-sayfa']:
                # yalnız değişkenler; sayfanın arka planı, rengi ve yazı tipi aynı kalır
                m = re.sub(r'\n\s*background:#fff;color:var\(--ay-ink\);font-family:var\(--ay-b\)\s*\n', '\n', m)
                m = m.replace('--fb:var(--ay-b);--fd:var(--ay-d);', '')
            elif sec in (['html body.ay-sayfa'], ['body.ay-sayfa', 'body.ay-sayfa *:not(svg):not(svg *)'], ['.ay *']):
                continue
        parca.append(m)
    parca += suz(parcala(ust))
    govde = '\n'.join(parca)
    govde = govde.replace('body.ay-sayfa', 'body.ay-ust')
    yazi = ('body.ay-ust .uw-ann,body.ay-ust .uw-ann *:not(svg):not(svg *),body.ay-ust header.uw,'
            'body.ay-ust header.uw *:not(svg):not(svg *),body.ay-ust .uw-sh,body.ay-ust .uw-sh *:not(svg):not(svg *),'
            'body.ay-ust footer.ft,body.ay-ust footer.ft *:not(svg):not(svg *),body.ay-ust nav.mbn,'
            'body.ay-ust nav.mbn *:not(svg):not(svg *){font-family:var(--ay-b)}')
    bas = ('/* Ana sayfanın üst alanı, mobil alt bar ve alt bilgisi diğer sayfalarda.\n'
           '   tools/ust_genel.py ana-yeni.css ve ust-yeni.css dosyalarından üretir; elle düzenlemeyin.\n'
           '   Yalnız body.ay-ust içinde geçerli. */\n')
    return bas + govde + '\n' + yazi + '\n'


LINK = ('<link rel="stylesheet" href="/v9/ust-genel.css?v=' + CSS_V + '">\n'
        '<link rel="stylesheet" href="/v9/ic-ortak.css?v=' + IC_V + '">')
JS = '<!--kmpjs--><script>' + ana.KMP_JS.split('})();', 1)[0] + '})();</script><!--/kmpjs-->'


def sayfa_kur(s):
    s = s.replace('<body class="nxi">', '<body class="nxi ay-ust">', 1)
    s = ana.ust_kur(s)
    s = re.sub(r'\n?<link rel="stylesheet" href="/v9/(?:ust-genel|ic-ortak)\.css[^"]*">', '', s)
    m = None
    for ad in ('foto', 'alt-bilgi', 'yazi', 'ust-ortak', 'ust-w', 'mbn'):
        m = re.search(r'<link rel="stylesheet" href="/v9/' + ad + r'\.css[^"]*">', s)
        if m:
            break
    if m:
        s = s[:m.end()] + '\n' + LINK + s[m.end():]
    else:
        s = s.replace('</head>', LINK + '\n</head>', 1)
    s = re.sub(r'<!--kmpjs-->.*?<!--/kmpjs-->\n?', '', s, flags=re.S)
    k = s.rfind('</body>')
    s = s[:k] + JS + '\n' + s[k:]
    return s


def sayfalar():
    out = []
    for f in sorted(glob.glob(os.path.join(SITE, '**/*.html'), recursive=True)):
        rel = os.path.relpath(f, SITE)
        if rel == 'index.html' or rel.startswith(('onizleme', 'tema-onizleme', 'v7', 'v9')):
            continue
        s = open(f, encoding='utf-8').read()
        if ('<body class="nxi">' in s or '<body class="nxi ay-ust">' in s) and 'class="uw-ann' in s and '<header class="uw"' in s:
            out.append(f)
    return out


def main():
    css = css_uret()
    open(os.path.join(SITE, 'v9/ust-genel.css'), 'w').write(css)
    n = 0
    for f in sayfalar():
        s = open(f, encoding='utf-8').read()
        y = sayfa_kur(s)
        if sayfa_kur(y) != y:
            sys.exit('tekrar çalışınca farklı: ' + f)
        if y != s:
            open(f, 'w', encoding='utf-8').write(y)
            n += 1
    print('ust-genel.css', len(css), 'bayt;', n, 'sayfa güncellendi;', len(sayfalar()), 'sayfa kapsamda')


if __name__ == '__main__':
    main()
