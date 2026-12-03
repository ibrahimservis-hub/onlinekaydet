#!/usr/bin/env python3
"""Ana sayfayı sadeleştirir: ayrıntılı bölümleri (animasyon/video dahil, silmeden) ilgili sayfalara taşır.
Ana sayfada kalan: giriş, pazaryeri şeridi, kampanya, tek giriş/her yerde, paketler, SSS.
Tekrar çalıştırılırsa bir şey yapmaz (taşınan bölümler hedefte varsa atlanır)."""
import os, re, sys
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
def oku(a): return open(os.path.join(SITE, a), encoding='utf-8').read()
def yaz(a, t): open(os.path.join(SITE, a), 'w', encoding='utf-8').write(t)

def bolumler(t):
    out, i = [], 0
    while True:
        m = re.compile(r'<section\b').search(t, i)
        if not m: break
        e = t.index('</section>', m.start()) + 10
        out.append((m.start(), e)); i = e
    return out

def baslik(s):
    h = re.search(r'<h2[^>]*>(.*?)</h2>', s, re.S)
    return re.sub(r'<[^>]+>', '', h.group(1)).strip() if h else ''

# (başlık başı, hedef sayfa, hedefte şu başlıklı bölümden ÖNCE eklenir)
TASI = [
    ('Mağazanız büyüdükçe', 'e-ticaret.html', 'Her özelliğin ayrıntılı'),
    ('Panel, mesleğinizin kelimeleriyle', 'sektorler.html', 'Kullandığınız hesaplarla'),
    ('Sektörünüzü seçin', 'sektorler.html', 'Kullandığınız hesaplarla'),
    ('Bir iş, dört adımda', 'usta-uygulamasi.html', 'Usta sahada ne yapar'),
    ('Usta sahada, iş emri', 'usta-uygulamasi.html', 'Usta sahada ne yapar'),
    ('Eski programınızdan', 'servis-takip-programi.html', 'Sık sorulan sorular'),
    ('İşiniz nerede olursa', 'ozellikler.html', 'Hangi özellik hangi sorunu'),
    ('Sektörünüze göre rehberler', 'sektorler.html', 'Tema seçin, yarın'),
]
CSS = ['v9/nx.css', 'v9/sade.css', 'v9/yeni-sayfa.css', 'v9/ana-hareket.css', 'v9/ana-ek.css', 'v9/ek-logo.css', 'v9/ana-sektor.css']
EK_CSS = {'e-ticaret.html': ['v9/ana-kamp.css']}
EK_JS = {'e-ticaret.html': ['v9/ana-kamp.js']}
JS = ['v9/sektor-ara.js', 'v9/ana-hareket.js', 'v9/ana-sektor.js', 'v9/ana-ek.js', 'v9/dunya-nokta.js', 'v9/anasayfa-video.js']

def main():
    ana = oku('index.html')
    kaynak_ver = {}
    for m in re.finditer(r'(?:href|src)="/?(v9/[^"?]+)(\?v=[^"]*)?"', ana): kaynak_ver[m.group(1)] = m.group(2) or ''
    scripts = {m.group(0) for m in re.finditer(r'<script>\(function\(\)\{var s=(?:document\.getElementById\(.nasil-calisir.|document\.querySelector\(.\.ek-kure.).*?</script>', ana, re.S)}
    ana_bol = bolumler(ana)
    cikar, hedef = [], {}
    for a, b in ana_bol:
        s = ana[a:b]; h = baslik(s)
        for bas, sayfa, once in TASI:
            if h.startswith(bas):
                hedef.setdefault(sayfa, []).append((once, s)); cikar.append((a, b)); break
    if not cikar: print('Taşınacak bölüm yok (zaten yapılmış).'); return
    for sayfa, liste in hedef.items():
        t = oku(sayfa)
        gruplar = {}
        for once, s in liste: gruplar.setdefault(once, []).append(s)
        for once, ss in gruplar.items():
            ss = [s for s in ss if s not in t]
            bl = [(a, b) for a, b in bolumler(t) if baslik(t[a:b]).startswith(once)]
            ek = '\n'.join(ss) + '\n'
            if bl: t = t[:bl[0][0]] + ek + t[bl[0][0]:]
            else: t = t.replace('<footer', ek + '<footer', 1)
        govde = ' '.join(s for _, ss in gruplar.items() for s in ss)
        kafa = ''
        for c in CSS + EK_CSS.get(sayfa, []):
            if c not in t: kafa += '<link rel="stylesheet" href="/%s%s">' % (c, kaynak_ver.get(c, ''))
        t = t.replace('</head>', kafa + '</head>', 1) if kafa else t
        son = ''
        for j in JS + EK_JS.get(sayfa, []):
            if j not in t: son += '<script src="/%s%s" defer></script>' % (j, kaynak_ver.get(j, ''))
        for sc in scripts:
            anahtar = 'nasil-calisir' if 'nasil-calisir' in sc else 'ek-kure'
            gerekli = ('id="nasil-calisir"' in govde) if anahtar == 'nasil-calisir' else ('class="ek-kure"' in govde)
            if gerekli and sc not in t: son += sc
        t = t.replace('</body>', son + '</body>', 1) if son else t
        yaz(sayfa, t)
    for a, b in sorted(cikar, reverse=True): ana = ana[:a] + ana[b:]
    yaz('index.html', ana)
    print('Taşınan bölüm:', len(cikar), '· hedef:', ', '.join(hedef))
main()
