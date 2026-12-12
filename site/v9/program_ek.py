#!/usr/bin/env python3
"""Ulusal program sayfalarına (kayıt, rezervasyon, sipariş vb.) panelin kendi sektör şablonundan bölüm ekler:
iş koluna göre kayıt adımları, kayıt alanları ve kontrol listesi; bir kayıtta tutulanlar; ek SSS.
Veri yalnız panel/sektor_kayit şablonlarından gelir, uydurma özellik yazılmaz. Tekrar çalıştırılabilir (<!--progek--> işaretleri).
Çalıştır: python3 site/v9/program_ek.py [sayfa.html ...]"""
import os, re, sys, json, types, html
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)

# panel modülleri sunucu bağımlılıklarını içe aktarır; burada yalnız şablon verisi okunduğu için boş yer tutucu yeter
class _M(types.ModuleType):
    def __getattr__(self, n):
        if n.startswith('__'): raise AttributeError(n)
        return _Any()
class _Any:
    def __init__(self, *a, **k): pass
    def __call__(self, *a, **k): return a[0] if len(a) == 1 and callable(a[0]) and not k else _Any()
    def __getattr__(self, n): return _Any()
for m in ('fastapi', 'fastapi.responses', 'pydantic', 'sqlalchemy', 'sqlalchemy.orm'):
    sys.modules.setdefault(m, _M(m))
import seo_uret as su

E = lambda s: html.escape(s, quote=False)
SAYFA = sys.argv[1:] or ['kayit-takip-programi.html', 'rezervasyon-programi.html', 'siparis-rezervasyon-programi.html']
TP = {v + '.html': k for k, v in su.URL.items()}
SITE = os.path.join(D, '..')

def bloklar(tp, alt):
    grup = {}
    for k, ad in alt:
        v = su.veri(k, ad, tp)
        alan = tuple(f for f in v.get('fields', []) if f not in ('Müşteri',))[:5]
        anahtar = (tuple(v['steps']), alan, v.get('chk_t') or 'Kontrol listesi', tuple(v.get('chk') or [])[:4])
        grup.setdefault(anahtar, []).append((k, ad))
    kart = ''
    for i, ((adim, alan, chk_t, chk), ks) in enumerate(grup.items()):
        p = '<b>Adımlar:</b> %s.' % ' → '.join(E(x) for x in adim)
        if alan: p += '<br><b>Kayıt alanları:</b> %s.' % ', '.join(E(x) for x in alan)
        if chk: p += '<br><b>%s:</b> %s.' % (E(chk_t), ', '.join(E(x) for x in chk))
        bas = ', '.join('<a href="/%s-%s.html">%s</a>' % (k.replace('_', '-'), su.URL[tp], E(ad)) for k, ad in ks)
        kart += '<div class="fk"><span class="no">%02d</span><h3>%s</h3><p>%s</p></div>' % (i + 1, bas, p)
    adlar = ', '.join(a for _, a in alt)
    return ('<!--progek--><section class="sec"><div class="w"><h2>İş koluna göre hazır kayıt adımları</h2>'
            '<p>Hesabı açarken iş kolunuzu seçtiğinizde panel aşağıdaki adımlar, alanlar ve kontrol listesiyle gelir. %s için ayrı ayrı hazırlandı; isimler menüde de kendi işinizin diliyle görünür.</p>'
            '<div class="fg">%s</div></div></section>'
            '<section class="sec"><div class="w"><div class="yz"><h2 style="margin-top:0">Bir kayıtta neler tutulur?</h2>'
            '<p>Her kayıt müşteri kartına bağlıdır; geçmiş işlere isim ya da telefonla ulaşırsınız. Bir kayıtta şunlar yer alır:</p><ul class="sxl">%s</ul>'
            '<p>Tahsilat ve kalan borç kasa bölümüne, işi yapan kişi ekip bölümüne işlenir; gün sonu ve raporlar aynı veriden çıkar.</p></div></div></section><!--/progek-->') % (
        E(adlar), kart, su.li(su.KAYIT[tp]))

n = 0
for fn in SAYFA:
    tp = TP.get(fn); yol = os.path.join(SITE, fn)
    if not tp or not os.path.exists(yol): print('atlandı', fn); continue
    h = open(yol, encoding='utf-8').read()
    h = re.sub(r'<!--progek-->.*?<!--/progek-->', '', h, flags=re.S)
    m = re.search(r'<div class="slst">(.*?)</div>', h, re.S)
    alt = [(s.replace('-', '_'), html.unescape(a)) for s, a in re.findall(r'<a href="/([a-z0-9-]+)-%s\.html">([^<]+)</a>' % su.URL[tp], m.group(1))] if m else []
    if not alt: print('iş kolu yok', fn); continue
    i = h.find('<h2 style="margin-top:0">Sık sorulan sorular</h2>')
    i = h.rfind('<section', 0, i)
    h = h[:i] + bloklar(tp, alt) + h[i:]
    # ek SSS: görünür liste ve FAQPage
    yeni = [(q % su.PROG[tp] if '%s' in q else q, a) for q, a in su.SSS.get(tp, [])]
    var = set(html.unescape(x) for x in re.findall(r'<summary>(.*?)</summary>', h))
    yeni = [(q, a) for q, a in yeni if q not in var]
    if yeni:
        j = h.find('</div></div></section>', h.find('Sık sorulan sorular</h2>'))
        h = h[:j] + su.sss_html(yeni) + h[j:]
        def ld(mm):
            d = json.loads(mm.group(2))
            if d.get('@type') != 'FAQPage': return mm.group(0)
            ad = {x['name'] for x in d['mainEntity']}
            d['mainEntity'] += [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in yeni if q not in ad]
            return mm.group(1) + json.dumps(d, ensure_ascii=False) + '</script>'
        h = re.sub(r'(<script type="application/ld\+json">)(.*?)</script>', ld, h, flags=re.S)
    open(yol, 'w', encoding='utf-8').write(h); n += 1
    print(fn, len(alt), 'iş kolu,', len(yeni), 'ek soru')
print(n, 'sayfa')
