# -*- coding: utf-8 -*-
"""Şablon sektör sayfalarını (program / muhasebe / web sitesi) sektöre özel içerikle zenginleştirir.

Neden: <sektör>-web-sitesi, -muhasebe-programi, -randevu-programi, -servis-takip-programi, -kayit-takip-programi ve
-musteri-takip-programi sayfalarının metni sektörden sektöre büyük ölçüde aynıydı; Search Console çoğunu
"Keşfedildi - şu anda dizine eklenmedi" gösterdi ve sayfalar site haritasından çıkarıldı.

Veri: site/v9/sektor_icerik/<anahtar>.json (sektör başına bir dosya). Her sayfa için: hedef kelime, başlık, açıklama,
giriş, sektörün gerçek iş akışına dayanan bölümler ve sektöre özel SSS. Metinler yalnızca panelde gerçekten bulunan
özellikleri anlatır; sayı, ödül, müşteri uydurulmaz; telefon numarası metne yazılmaz.

İşaretler: <!--sz3a-->...<!--/sz3a--> (giriş, kahraman bölümünden hemen sonra), <!--sz3-->...<!--/sz3--> (bölümler,
SSS'nin önünde), <!--sz3q-->...<!--/sz3q--> (SSS listesinin başına eklenen sorular). FAQPage JSON-LD'ye eklenen
sorular "@id": "#sz3" taşır. Tekrar çalıştırmak güvenlidir.

karar "zengin" olan sayfaya <!--sitemap:dahil--> konur (tools/sitemap_uret.py haritaya geri alır).
karar "kanonik" olan sayfanın canonical adresi sektör ana sayfasına çevrilir (haritaya girmez, silinmez).

Sıra: seo_uret -> seo_guclendir -> seo_ozgun -> seo_sektor_zengin.
Kullanım: python3 site/v9/seo_sektor_zengin.py [--kontrol] [anahtar ...]   (anahtar verilmezse tüm JSON dosyaları;
          --kontrol dosyalara yazmadan denetler)
"""
import glob
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(os.path.join(HERE, '..'))
VERI = os.path.join(HERE, 'sektor_icerik')
ALAN = 'https://onlinekaydet.com'
DAHIL = '<!--sitemap:dahil-->'
KONTROL = False  # --kontrol: dosyaya yazmadan denetler
TUR_URL = {'randevu': 'randevu-programi', 'servis': 'servis-takip-programi', 'kurs': 'kayit-takip-programi',
           'ilan': 'musteri-takip-programi'}
E = html.escape
P_STIL = '<p style="margin:14px 0 0;max-width:62em">'
YASAK = re.compile(r'(\+?90[\s-]?)?0?\s?5\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}|444\s?40\s?04')


class Hata(Exception):
    pass


def metin(s, linkler):
    """Düz metni kaçırır; [yazı](/yol) biçimini yalnızca sitede var olan iç bağlantıya çevirir."""
    if YASAK.search(s):
        raise Hata('telefon numarası metinde: %r' % s[:80])
    out, son = [], 0
    for m in re.finditer(r'\[([^\]]+)\]\((/[a-z0-9\-./#]*)\)', s):
        out.append(E(s[son:m.start()]))
        yol = m.group(2).split('#')[0]
        dosya = os.path.join(SITE, yol.lstrip('/')) if yol != '/' else os.path.join(SITE, 'index.html')
        if os.path.isfile(dosya):
            out.append('<a href="%s">%s</a>' % (E(m.group(2)), E(m.group(1))))
            linkler.append(yol)
        else:
            raise Hata('olmayan iç bağlantı: %s' % yol)
        son = m.end()
    out.append(E(s[son:]))
    if '[' in s[son:] and '](' in s[son:]:
        raise Hata('çözülmeyen bağlantı: %r' % s[son:son + 80])
    return ''.join(out)


def bolum_html(b, linkler):
    g = '<section class="sec"><div class="w"><h2>%s</h2>' % metin(b['h2'], linkler)
    g += ''.join(P_STIL + metin(p, linkler) + '</p>' for p in b.get('p', []))
    if b.get('liste'):
        g += '<ul class="sxl" style="margin-top:18px">%s</ul>' % ''.join('<li>%s</li>' % metin(x, linkler) for x in b['liste'])
    return g + '</div></section>'


def giris_html(sy, linkler):
    g = '<section class="sec"><div class="w"><div class="yz"><h2 style="margin-top:0">%s</h2>' % metin(sy['giris_h2'], linkler)
    g += ''.join('<p>%s</p>' % metin(p, linkler) for p in sy['giris'])
    return g + '</div></div></section>'


def attr(t, ad, deger, prop=False):
    k = 'property' if prop else 'name'
    pat = re.compile(r'(<meta %s="%s" content=")[^"]*(")' % (k, re.escape(ad)))
    if not pat.search(t):
        return t
    return pat.sub(lambda m: m.group(1) + E(deger, quote=True) + m.group(2), t, count=1)


def faq_json(t, q):
    m = re.search(r'<script type="application/ld\+json">(\{[^<]*"FAQPage"[^<]*\})</script>', t)
    if not m:
        raise Hata('FAQPage yok')
    dd = json.loads(m.group(1))
    dd['mainEntity'] = [x for x in dd['mainEntity'] if x.get('@id') != '#sz3']
    var = {x['name'] for x in dd['mainEntity']}
    yeni = [{"@type": "Question", "@id": "#sz3", "name": s, "acceptedAnswer": {"@type": "Answer", "text": c}}
            for s, c in q if s not in var]
    dd['mainEntity'] = yeni + dd['mainEntity']
    return t[:m.start(1)] + json.dumps(dd, ensure_ascii=False) + t[m.end(1):]


def denetle(sy, tur):
    for a in ('hedef', 'title', 'description', 'lead', 'giris_h2', 'giris', 'bolumler', 'sss'):
        if not sy.get(a):
            raise Hata('%s: %s alanı boş' % (tur, a))
    if len(sy['title']) > 70:
        raise Hata('%s: title çok uzun (%d)' % (tur, len(sy['title'])))
    if not 70 <= len(sy['description']) <= 170:
        raise Hata('%s: description uzunluğu %d' % (tur, len(sy['description'])))
    if sy['hedef'].lower() not in (sy['title'] + ' ' + sy.get('h1', '')).replace('I', 'ı').replace('İ', 'i').lower():
        raise Hata('%s: hedef kelime başlıkta ya da h1de yok' % tur)
    if len(sy['bolumler']) < 3 or len(sy['sss']) < 4:
        raise Hata('%s: en az 3 bölüm ve 4 soru gerekir' % tur)


def kelime_say(sy):
    parca = [sy['lead']] + sy['giris'] + [q + ' ' + a for q, a in sy['sss']]
    for b in sy['bolumler']:
        parca += [b['h2']] + b.get('p', []) + b.get('liste', [])
    return len(re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', ' '.join(parca)).split())


def uygula(yol, sy, hub, tur):
    t = open(yol, encoding='utf-8').read()
    t = re.sub(r'<!--sz3a-->.*?<!--/sz3a-->', '', t, flags=re.S)
    t = re.sub(r'<!--sz3-->.*?<!--/sz3-->', '', t, flags=re.S)
    t = re.sub(r'<!--sz3q-->.*?<!--/sz3q-->', '', t, flags=re.S)
    ad = os.path.basename(yol)
    kendi = '%s/%s' % (ALAN, ad)
    if sy.get('karar') == 'kanonik':
        t = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + ALAN + hub + m.group(2), t, count=1)
        if not KONTROL:
            open(yol, 'w', encoding='utf-8').write(t)
        return 'kanonik', 0
    t = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + kendi + m.group(2), t, count=1)
    denetle(sy, tur)
    linkler = []
    baslik = sy['title'] if sy['title'].endswith('OnlineKaydet') else sy['title'] + ' | OnlineKaydet'
    if len(baslik) > 70:
        baslik = sy['title']
    t = re.sub(r'<title>[^<]*</title>', lambda m: '<title>%s</title>' % E(baslik, quote=False), t, count=1)
    t = attr(t, 'description', sy['description'])
    t = attr(t, 'og:title', baslik, prop=True)
    t = attr(t, 'og:description', sy['description'], prop=True)
    if sy.get('h1'):
        t = re.sub(r'(<main>.*?<h1>)[^<]*(</h1>)', lambda m: m.group(1) + E(sy['h1'], quote=False) + m.group(2), t, count=1, flags=re.S)
    t = re.sub(r'(<main>.*?<p class="lead">)[^<]*(</p>)', lambda m: m.group(1) + metin(sy['lead'], linkler) + m.group(2), t, count=1, flags=re.S)
    # giriş: kahraman bölümünden hemen sonra
    i = t.find('<section class="pb" id="icerik">')
    j = t.find('</section>', i)
    if i < 0 or j < 0:
        raise Hata('kahraman bölümü bulunamadı')
    j += len('</section>')
    t = t[:j] + '<!--sz3a-->' + DAHIL + giris_html(sy, linkler) + '<!--/sz3a-->' + t[j:]
    # bölümler: SSS'nin önünde
    sss_bas = '<section class="sec"><div class="w"><div class="yz"><h2 style="margin-top:0">Sık sorulan sorular</h2>'
    k = t.find(sss_bas)
    if k < 0:
        raise Hata('SSS bölümü bulunamadı')
    t = t[:k] + '<!--sz3-->' + ''.join(bolum_html(b, linkler) for b in sy['bolumler']) + '<!--/sz3-->' + t[k:]
    k = t.find(sss_bas) + len(sss_bas)
    q = [(a, b) for a, b in sy['sss']]
    sorular = ''.join('<details class="sssd"><summary>%s</summary><p>%s</p></details>' % (metin(a, linkler), metin(b, linkler)) for a, b in q)
    t = t[:k] + '<!--sz3q-->' + sorular + '<!--/sz3q-->' + t[k:]
    temiz = [(re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', a), re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', b)) for a, b in q]
    t = faq_json(t, temiz)
    if not KONTROL:
        open(yol, 'w', encoding='utf-8').write(t)
    return 'zengin', kelime_say(sy)


def sayfa_adi(slug, tur, tip):
    if tur == 'web':
        return '%s-web-sitesi.html' % slug
    if tur == 'muh':
        return '%s-muhasebe-programi.html' % slug
    return '%s-%s.html' % (slug, TUR_URL.get(tip, ''))


def isle(dosya):
    d = json.load(open(dosya, encoding='utf-8'))
    slug = d['k'].replace('_', '-')
    hub = '/sektor-%s.html' % slug
    sonuc = []
    for tur, sy in d['sayfalar'].items():
        ad = sayfa_adi(slug, tur, d.get('tip'))
        yol = os.path.join(SITE, ad)
        if not os.path.exists(yol):
            continue
        sonuc.append((ad,) + uygula(yol, sy, hub, tur))
    return sonuc


def main(argv):
    global KONTROL
    if '--kontrol' in argv:
        KONTROL = True
        argv = [a for a in argv if a != '--kontrol']
    dosyalar = [os.path.join(VERI, a + '.json') for a in argv] if argv else sorted(glob.glob(os.path.join(VERI, '*.json')))
    toplam = {'zengin': 0, 'kanonik': 0}
    hatalar = []
    for f in dosyalar:
        try:
            for ad, karar, n in isle(f):
                toplam[karar] += 1
                print('%-48s %-8s %4d kelime' % (ad, karar, n))
        except Hata as e:
            hatalar.append('%s: %s' % (os.path.basename(f), e))
    print('zengin: %(zengin)d  kanonik: %(kanonik)d' % toplam)
    for h in hatalar:
        print('HATA', h)
    return 1 if hatalar else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
