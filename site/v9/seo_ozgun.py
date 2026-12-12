# -*- coding: utf-8 -*-
"""Sektör sayfalarına (program / muhasebe / web sitesi) sektöre özgü içerik ekler.

Neden: Search Console'da bu sayfaların çoğu "Keşfedildi - şu anda dizine eklenmedi" durumunda kaldı; metinlerinin
%90'ı sektörden sektöre aynıydı. Bu betik her sayfaya o sektörün kendi verisinden (panel/sektor.py işler, kontrol listesi,
markalar; sektor_kayit adımları, hesap kalemleri) üretilmiş bir bölüm ve sektöre özel iki SSS ekler.
Sayı, ödül, müşteri uydurulmaz; yalnızca panelde gerçekten bulunan alanlar anlatılır.

İşaret: <!--sz-->...<!--/sz--> (tekrar çalıştırmak güvenlidir). Sıra: seo_uret (sayfaları üretir) -> seo_guclendir -> seo_ozgun.
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(SITE, '..', 'panel'))
import seo_uret as su  # noqa: E402
import sektor as sc  # noqa: E402
import sitegen as g  # noqa: E402
import sektor_cok2 as c2  # noqa: E402

E = html.escape
DET = {r[0]: r for r in c2.R}


def lo(x):
    return x.replace('I', 'ı').replace('İ', 'i').lower()


def kayit(n, ek):
    """'servis kaydı' + 'na' -> 'servis kaydına'; 'iş emri' + 'na' -> 'iş emri kaydına'."""
    return n + ek if n.endswith('kaydı') else n + ' kaydı' + ek


def virgul(l, son='ve'):
    l = [x for x in l if x]
    if len(l) <= 1:
        return ''.join(l)
    return ', '.join(l[:-1]) + ' ' + son + ' ' + l[-1]


def pick(k, n, i=0):
    return (sum(ord(c) for c in k) + i) % n


def chips(l):
    return '<div class="sxchips">%s</div>' % ''.join('<span>%s</span>' % E(x) for x in l)


def sec(h, govde):
    govde = govde.replace('<p>', '<p style="margin:14px 0 0;max-width:62em">').replace('<div class="sxcols">', '<div class="sxcols" style="margin-top:26px">')
    return '<section class="sec"><div class="w"><h2>%s</h2>%s</div></section>' % (E(h), govde)


def kart(h, l):
    return '<div class="sxcard"><h3>%s</h3><ul class="sxl">%s</ul></div>' % (E(h), ''.join('<li>%s</li>' % E(x) for x in l))


def veriler(k):
    s = sc.SECTORS.get(k, {})
    ad_kisa = s.get('name', k)
    tip = su.MAN.get(k) or (DET[k][2] if k in DET else 'servis')
    if tip not in su.PROG:
        tip = 'servis'
    v = su.veri(k, ad_kisa, tip)
    isler = list(s.get('faults', []))
    kontrol = list(s.get('checklist', []))
    zor = [a for a, b in kontrol if b]
    opsiyonel = [a for a, b in kontrol if not b]
    tchk = None
    if GENEL_KONTROL[tuple(a for a, b in kontrol)] > 3:
        # 60'tan fazla sektörde aynı olan genel liste yerine sektörün kayıt şablonundaki kendi listesi
        zor, opsiyonel = [], []
        if v.get('chk'):
            tchk = (v.get('chk_t') or 'Kontrol listesi', v['chk'])
    marka = s.get('brands') or {}
    markalar = [m for m, mod in marka.items() if mod]  # gerçek marka -> modeller
    paketler = [m for m, mod in marka.items() if not mod]
    modeller = [x for m, mod in marka.items() for x in mod]
    return dict(tchk=tchk, s=s, tip=tip, v=v, isler=isler, zor=zor, opsiyonel=opsiyonel, markalar=markalar, paketler=paketler,
                modeller=modeller, servis=s.get('servis', {}), ad=ad_kisa)


import collections as _c
GENEL_KONTROL = _c.Counter(tuple(a for a, b in v.get('checklist', [])) for v in sc.SECTORS.values())


def foto_cumle(d):
    sv = d['servis']
    a, b = sv.get('foto_once'), sv.get('foto_sonra')
    if a == 'zorunlu' and b == 'zorunlu':
        return 'Bu iş kolunda işten önce ve sonra fotoğraf çekmek zorunlu olarak ayarlıdır.'
    if a == 'zorunlu':
        return 'Bu iş kolunda işe başlamadan önce fotoğraf çekmek zorunlu olarak ayarlıdır.'
    if b == 'zorunlu':
        return 'Bu iş kolunda iş bittikten sonra fotoğraf çekmek zorunlu olarak ayarlıdır.'
    return ''


# ---------------------------------------------------------------- bölümler
def prog_blok(k, d):
    v, ad = d['v'], d['ad']
    nl, pl = lo(v['noun']), lo(v['plural'])
    isler = d['isler']
    steps = v['steps']
    G = []
    if isler:
        c = pick(k, 3)
        ilk = virgul([lo(x) for x in isler[:4]])
        if c == 0:
            g1 = '%s için kayıt açarken işi listeden seçersiniz: %s. Her iş ayrı %s olur; %s adımıyla başlar, %s adımıyla kapanır.' % (ad, ilk, nl, lo(steps[0]), lo(steps[-1]))
        elif c == 1:
            g1 = '%s işinde sık gelen işler panelde hazırdır: %s. Seçtiğiniz işle %s açılır ve %s adımından %s adımına kadar listede izlenir.' % (ad, ilk, nl, lo(steps[0]), lo(steps[-1]))
        else:
            g1 = 'Hazır iş türleri %s için hazırlandı: %s. Birini seçtiğinizde %s açılır, durum %s olarak başlar.' % (ad, ilk, nl, lo(steps[0]))
        G.append('<p>%s</p>' % E(g1))
    if d['zor']:
        g2 = 'Kontrol listesinde zorunlu olan madde%s: %s.' % ('ler' if len(d['zor']) > 1 else '', virgul([lo(x) for x in d['zor'][:4]]))
        g2 += ' Çalışan işi tamamlarken bu madde%s işaretli değilse sistem uyarır ve kaydı kapatmaz.' % ('ler' if len(d['zor']) > 1 else '')
        if d['opsiyonel']:
            g2 += ' İsteğe bağlı olanlar: %s.' % virgul([lo(x) for x in d['opsiyonel'][:3]])
        f = foto_cumle(d)
        if f:
            g2 += ' ' + f
        G.append('<p>%s</p>' % E(g2))
    elif d['tchk']:
        G.append('<p>%s</p>' % E('Her kayıtta “%s” listesi bulunur; işi yapan kişi şunları işaretler: %s.' % (d['tchk'][0], virgul([lo(x) for x in d['tchk'][1][:4]]))))
    if d['markalar']:
        g3 = 'Marka listesi hazır gelir (%s); kayıt açarken markayı seçince modeller listelenir, elle yazmanız gerekmez.' % virgul(d['markalar'][:6])
        G.append('<p>%s</p>' % E(g3))
    kart1 = kart('%s için hazır işler' % ad, d['isler'][:8]) if d['isler'] else ''
    kart2 = kart('Zorunlu kontroller', d['zor'][:6]) if d['zor'] else (kart(d['tchk'][0], d['tchk'][1][:6]) if d['tchk'] else '')
    kart3 = kart('Kayıt adımları', steps)
    cols = '<div class="sxcols">%s%s%s</div>' % (kart1, kart2, kart3)
    return sec('%s işinde %s nasıl tutulur?' % (ad, nl), ''.join(G) + cols)


def muh_blok(k, d):
    v, ad = d['v'], d['ad']
    nl = lo(v['noun'])
    hesap = v['hesap'] or v['items']
    G = []
    if d['isler']:
        gel = virgul([lo(x) for x in d['isler'][:5]])
        c = pick(k, 2)
        if c == 0:
            g1 = '%s işinde panelde açılan iş türleri şunlardır: %s. Ödeme, işin açıldığı %s girilir; tahsilat kasaya o kayıttan geçer.' % (ad, gel, kayit(nl, 'na'))
        else:
            g1 = '%s için kasa, kayıtlara bağlı çalışır. %s gibi işlerin her biri kendi %s tutulur; alınan ödeme ve kalan borç aynı kayıtta görünür.' % (ad, buyuk(gel), kayit(nl, 'nda'))
        G.append('<p>%s</p>' % E(g1))
    if len(hesap) > 1:
        g2 = 'Bir kaydın tutarı şu kalemlerden oluşur: %s.' % virgul([lo(x) for x in hesap])
    elif hesap:
        g2 = 'Kaydın tutarı %s kaleminden oluşur.' % lo(hesap[0])
    else:
        g2 = ''
    if v.get('stok'):
        g2 += ' Gider tarafında %s ile kira, maaş ve fatura gibi sabit giderleri ayrı tutarsınız.' % lo(v['stok'])
    if g2.strip():
        G.append('<p>%s</p>' % E(g2.strip()))
    if v.get('comm'):
        G.append('<p>%s</p>' % E('%s için prim oranı panelden belirlenir; tamamlanan işlerden hesaplanır ve ekip ekranında görünür.' % v['staff']))
    else:
        G.append('<p>%s</p>' % E('Ekipte kimin hangi işi yaptığı ekip ekranında listelenir; ödeme ve borç durumu kayıt bazında izlenir.'))
    cols = []
    if d['isler']:
        cols.append(kart('Panelde açılan iş türleri', d['isler'][:8]))
    if len(hesap) > 1:
        cols.append(kart('Kayıt hesabındaki kalemler', hesap[:8]))
    cols.append(kart('Tahsilat öncesi kontrol', (d['zor'] or v['chk'])[:6]))
    return sec('%s işinde gelir ve gider takibi' % ad, ''.join(G) + '<div class="sxcols">%s</div>' % ''.join(cols))


def web_blok(k, d):
    v, ad = d['v'], d['ad']
    G = []
    if d['isler']:
        sv = virgul([lo(x) for x in d['isler'][:5]])
        G.append('<p>%s</p>' % E('%s sitesinin hizmetler bölümünde şunlar yer alabilir: %s. Hizmet adını, açıklamasını ve görselini panelden yazarsınız.' % (ad, sv)))
    if d['markalar']:
        G.append('<p>%s</p>' % E('Çalıştığınız markaları (%s) sitede ayrı bölümde gösterebilirsiniz; ziyaretçi kendi cihazının markasını görünce ulaşmak için daha rahat karar verir.' % virgul(d['markalar'][:6])))
    alanlar = [lo(x) for x in v['fields'][:6]]
    if alanlar:
        G.append('<p>%s</p>' % E('Sitedeki iletişim formundan gelen talepte şu bilgiler bulunur: %s. Talep panele düşer, tek dokunuşla %s dönüşür.' % (virgul(alanlar), kayit(lo(v['noun']), 'na'))))
    liste = kart('Sitede göstereceğiniz hizmetler', d['isler'][:8]) if d['isler'] else ''
    form = kart('Formdan gelen bilgiler', v['fields'][:7])
    sayfa = kart('Panelden değiştirdikleriniz', ['Hizmet adı, açıklaması ve görseli', 'Telefon, adres ve iletişim bilgisi', 'Metin ve yazı tipi', 'Bölüm ekleme ve kaldırma'])
    return sec('%s web sitesinde neler olur?' % ad, ''.join(G) + '<div class="sxcols">%s%s%s</div>' % (liste, form, sayfa))


def buyuk(x):
    return x[:1].upper() + x[1:]


def sss_ek(k, d, kind):
    v, ad = d['v'], d['ad']
    nl = lo(v['noun'])
    q = []
    if d['isler']:
        a, b = d['isler'][0], (d['isler'][1] if len(d['isler']) > 1 else d['isler'][0])
        if kind == 'prog':
            q.append(('%s için “%s” işi nasıl kaydedilir?' % (ad, a), 'Yeni %s açıp işi listeden seçersiniz; müşteri, tarih ve notları girince kayıt %s adımında başlar. “%s” gibi diğer işler de aynı listededir.' % (nl, lo(v['steps'][0]), b)))
        elif kind == 'muh':
            q.append(('“%s” işinin ödemesi kasaya nasıl işlenir?' % a, '“%s” için açılan %s ödeme girilir; tahsilat o kayıttan kasaya geçer, kalan tutar kayıtta görünür.' % (a, kayit(nl, 'na'))))
        else:
            q.append(('%s sitesinde “%s” hizmetini nasıl gösteririm?' % (ad, a), 'Hizmetler bölümüne yeni bir kart eklersiniz; adı, kısa açıklaması ve görseli panelden girilir, yayın anında güncellenir.'))
    if d['zor'] and kind == 'prog':
        q.append(('%s kaydında hangi kontroller zorunlu?' % ad, 'Zorunlu olanlar: %s. Çalışan işi tamamlarken bunlar işaretli değilse sistem kaydı kapatmaz.' % virgul([lo(x) for x in d['zor'][:4]])))
    elif d['tchk'] and kind == 'prog':
        q.append(('%s kaydında hangi kontroller işaretlenir?' % ad, 'Kayıttaki “%s” listesinde şunlar yer alır: %s.' % (d['tchk'][0], virgul([lo(x) for x in d['tchk'][1][:4]]))))
    elif d['markalar'] and kind == 'web':
        q.append(('Sitede çalıştığım markaları gösterebilir miyim?', 'Evet. %s gibi markaları ayrı bir bölümde listeleyebilirsiniz.' % virgul(d['markalar'][:4])))
    elif kind == 'muh' and len(v['hesap'] or v['items']) > 1:
        q.append(('%s için hangi hesap kalemleri var?' % ad, 'Kayıt tutarı şu kalemlerden oluşur: %s.' % virgul([lo(x) for x in (v['hesap'] or v['items'])])))
    return q[:2]


def faq_json(t, q):
    m = re.search(r'<script type="application/ld\+json">(\{[^<]*"FAQPage"[^<]*\})</script>', t)
    if not m or not q:
        return t
    dd = json.loads(m.group(1))
    # önceki çalıştırmaların soruları (ilk sürümde @id yoktu)
    eski = ('Bunlar işaretlenmeden kayıt kapatılamaz', 'ücreti kasaya nasıl işlenir', 'kaydında hangi kontroller zorunlu')
    dd['mainEntity'] = [x for x in dd['mainEntity'] if x.get('@id') != '#sz'
                        and not any(e in json.dumps(x, ensure_ascii=False) for e in eski)]
    var = {x['name'] for x in dd['mainEntity']}
    dd['mainEntity'] += [{"@type": "Question", "@id": "#sz", "name": s, "acceptedAnswer": {"@type": "Answer", "text": c}} for s, c in q if s not in var]
    return t[:m.start(1)] + json.dumps(dd, ensure_ascii=False) + t[m.end(1):]


def uygula(path, blok, q):
    t = open(path, encoding='utf-8').read()
    t = re.sub(r'<!--sz-->.*?<!--/sz-->', '', t, flags=re.S)
    # önceki çalıştırmada JSON-LD'ye eklenen sorular tekrar eklenmesin
    ek = ''
    if q:
        ek = '<section class="sec"><div class="w"><div class="yz"><h3 style="margin-top:0">Bu iş koluna özel sorular</h3>%s</div></div></section>' % ''.join(
            '<details class="sssd"><summary>%s</summary><p>%s</p></details>' % (E(a), E(b)) for a, b in q)
    html_ = '<!--sz-->' + blok + ek + '<!--/sz-->'
    i = t.find('<section class="sec"><div class="w"><div class="yz"><h2 style="margin-top:0">Sık sorulan sorular')
    if i < 0:
        i = t.find('<!--gk-->')
    if i < 0:
        return False
    t = t[:i] + html_ + t[i:]
    t = faq_json(t, q)
    open(path, 'w', encoding='utf-8').write(t)
    return True


def main():
    n = 0
    for k, _ in g.SECTORS.items():
        d = veriler(k)
        s = k.replace('_', '-')
        for kind, fn, slug in (('prog', prog_blok, '%s-%s.html' % (s, su.URL[d['tip']])),
                               ('muh', muh_blok, '%s-muhasebe-programi.html' % s),
                               ('web', web_blok, '%s-web-sitesi.html' % s)):
            p = os.path.join(SITE, slug)
            if not os.path.exists(p):
                continue
            if uygula(p, fn(k, d), sss_ek(k, d, kind)):
                n += 1
    print('güncellenen sayfa:', n)


if __name__ == '__main__':
    main()
