#!/usr/bin/env python3
"""Sektör sayfalarını (site/sektor-*.html) yeni ana sayfanın sade düzeninde yeniden kurar.

Sayfanın <head> kısmı (başlık, açıklama, canonical, ld+json) ve üst/alt bilgi aynı kalır; yalnız <main>
yeniden yazılır. İçerik, sayfanın kendi mevcut metninden okunur (uydurma metin eklenmez):
giriş, hazır gelenler, neler değişir tablosu, nasıl geliştirir maddeleri, kayıt akışı, tema görseli,
sık sorulan sorular, benzer iş kolları, detaylı sayfalar ve rehberler.

Kullanım: python3 tools/sektor_ana.py [sektor-kuafor.html ...]   (boşsa hepsi)
Bir kez çalışınca sayfaya <!--sektor-ana--> işareti konur; işaretli sayfa yeniden işlenmez.
"""
import glob
import html as H
import os
import re
import sys

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
ISARET = '<!--sektor-ana-->'
SATIS = {'eticaret', 'market', 'tekstil'}
YEMEK = {'lokanta', 'pastane', 'catering'}
SON = '''<section class="an-son"><div class="an-w">
<div><h2>Önce kendiniz bakın.</h2><p>Örnek hesapta bütün ekranlar dolu gelir; bir şey kurmanız gerekmez. Sorunuz olursa bize yazmanız yeterli.</p></div>
<div class="an-btns"><a class="an-btn dolu" href="/demo.html">Örnek hesabı açın</a><a class="an-btn bos" href="/iletisim.html">Bize yazın</a></div>
</div></section>'''
YEDEK = ['eticaret', 'market', 'tekstil', 'kuyumcu-saat', 'cicekci', 'kuafor', 'oto-servis', 'dis-klinigi', 'klima', 'lokanta', 'nakliye', 'dil-okulu']


def temiz(x):
    return H.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x or '')).strip())


def bul(pat, s, g=1, d=''):
    m = re.search(pat, s, re.S)
    return m.group(g) if m else d


def bolum(m, anah):
    """anah geçen <section ...> ... </section> bloğunu döndürür."""
    i = m.find(anah)
    if i < 0:
        return ''
    a = m.rfind('<section', 0, i)
    b = m.find('</section>', i)
    return m[a:b + 10]


def pexels(src):
    return bul(r'pexels\.com/photos/(\d+)/', src)


def px(i, w):
    return f'https://images.pexels.com/photos/{i}/pexels-photo-{i}.jpeg?auto=compress&cs=tinysrgb&w={w}'


def foto(i, alt, ws=(400, 600, 900), sizes='(max-width:640px) 50vw, 280px', w=600, h=450, lazy=True, ana=1):
    ss = ', '.join(f'{px(i, x)} {x}w' for x in ws)
    yk = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return (f'<img src="{px(i, ws[ana])}" srcset="{ss}" sizes="{sizes}" width="{w}" height="{h}" '
            f'alt="{H.escape(alt, quote=True)}"{yk} decoding="async">')


def ekran(src, alt, w=1400, h=875):
    return (f'<figure class="an-ekran"><img src="/v9/img/{src}.webp" width="{w}" height="{h}" '
            f'alt="{H.escape(alt, quote=True)}" loading="lazy" decoding="async"></figure>')


def oku(dosya):
    s = open(os.path.join(SITE, dosya), encoding='utf-8').read()
    m = s[s.find('<main'):s.find('</main>') + 7]
    d = {'dosya': dosya, 'slug': dosya[7:-5]}
    d['ad'] = temiz(bul(r'<p class="et">(.*?) işinde</p>', m)) or temiz(bul(r'<h2>(.*?) işinde neler değişir', m))
    d['h1'] = bul(r'<h1[^>]*>(.*?)</h1>', m).strip()
    d['lead'] = temiz(bul(r'</h1>\s*<p[^>]*>(.*?)</p>', m))
    # giriş fotoğrafı
    ft = bul(r'<section class="ft-band">(.*?)</section>', m)
    d['foto'] = pexels(ft)
    d['foto_alt'] = H.unescape(bul(r'alt="([^"]*)"', ft))
    d['foto_not'] = temiz(bul(r'<figcaption>(.*?)</figcaption>', ft))
    # hazır gelenler (ilk .fg) ya da sorunlar
    ilk = bul(r'<section class="sec"><div class="w"><div class="fg">(.*?)</div></div></section>', m)
    d['hazir'] = [(temiz(a), temiz(b)) for a, b in re.findall(r'<h3>(.*?)</h3>\s*<p>(.*?)</p>', ilk)]
    sor = bolum(m, 'en sık yaşadığı')
    d['sorun_bas'] = temiz(bul(r'<h2>(.*?)</h2>', sor))
    d['sorun'] = [(temiz(a), temiz(b), temiz(c)) for a, b, c in
                  re.findall(r'<h3>(.*?)</h3>\s*<p>(.*?)</p>\s*<p><b>Çözüm:</b>(.*?)</p>', sor)]
    # kurulu başlar (8 servis sektörü)
    kur = bolum(m, 'için kurulu başlar')
    d['kur_bas'] = temiz(bul(r'<h2>(.*?)</h2>', kur))
    d['kur'] = []
    for bas, govde in re.findall(r'<h3[^>]*>(.*?)</h3>\s*(<div class="chp">.*?</div>|<ul class="ticks">.*?</ul>)', kur, re.S):
        d['kur'].append((temiz(bas), [temiz(x) for x in re.findall(r'<(?:span|li)>(.*?)</(?:span|li)>', govde)]))
    # neler değişir
    nd = bolum(m, 'id="neler-degisir"')
    d['nd_bas'] = temiz(bul(r'<h2>(.*?)</h2>', nd))
    d['nd_lead'] = temiz(bul(r'<p class="lead">(.*?)</p>', nd))
    d['tablo'] = [(temiz(a), temiz(b), temiz(c)) for a, b, c in
                  re.findall(r'<tr><th>((?:(?!</tr>).)*?)</th><td>(.*?)</td><td>(.*?)</td></tr>', nd)]
    # nasıl geliştirir
    ig = bolum(m, 'id="isinizi-gelistirin"')
    d['ig_bas'] = temiz(bul(r'<h2>(.*?)</h2>', ig))
    d['gelistir'] = [(temiz(a), temiz(b)) for a, b in re.findall(r'<h3>(.*?)</h3>\s*<p>(.*?)</p>', ig)]
    d['ipucu'] = temiz(bul(r'<p class="sxy"><b>İpucu:</b>(.*?)</p>', ig))
    # kayıt akışı
    ka = bolum(m, 'id="kayit-akisi"')
    d['ka_bas'] = temiz(bul(r'<h2>(.*?)</h2>', ka))
    d['ka_lead'] = temiz(bul(r'<p class="uu-lead">(.*?)</p>', ka))
    d['adimlar'] = [temiz(x) for x in re.findall(r'<li><b>\d+</b><span>(.*?)</span></li>', ka)]
    d['yan'] = temiz(bul(r'<p class="sxy">Yan durumlar:(.*?)</p>', ka))
    kart = bul(r'<p style="margin-top:18px"><b>(.*?)</b>(.*?)</p>', ka, 0)
    d['kart_ad'] = temiz(bul(r'<b>(.*?)</b>', kart)).rstrip(':')
    d['kart'] = [x.strip() for x in temiz(re.sub(r'<b>.*?</b>', '', kart)).rstrip('.').split(';') if x.strip()]
    # zaman çizelgesi (8 servis sektörü)
    sq = bolum(m, 'class="bnd sq"')
    d['sq_bas'] = temiz(bul(r'<h2>(.*?)</h2>', sq))
    d['sq'] = [(temiz(t), temiz(b), temiz(p)) for t, b, p in
               re.findall(r'<time>(.*?)</time><div><b>(.*?)</b><p>(.*?)</p>', sq)]
    # tema
    d['tema'] = bul(r'<img src="/v9/img/(tema-[^".]+)\.webp"', m)
    # ikili fotoğraflar
    ik = bul(r'<section class="ft-band ft-ikili">(.*?)</section>', m)
    d['ikili'] = [(pexels(a), H.unescape(b)) for a, b in re.findall(r'<img src="([^"]+)"[^>]*?alt="([^"]*)"', ik)]
    # SSS
    ss = bolum(m, 'id="sss"')
    d['sss'] = [(a.strip(), b.strip()) for a, b in re.findall(r'<summary>(.*?)</summary>\s*<p>(.*?)</p>', ss, re.S)]
    # benzer ve detaylı
    bz = bul(r'<h2>Benzer iş kolları</h2>\s*<div class="slst">(.*?)</div>', m)
    if not bz:
        bz = bul(r'<h2>Diğer sektörler</h2></div><div class="chp rel">(.*?)</div>', m)
    d['benzer'] = [(re.sub(r'^/?', '/', a), temiz(b)) for a, b in re.findall(r'<a href="([^"]+)">(.*?)</a>', bz)
                   if 'sektor-' in a]
    dt = bul(r'için detaylı sayfalar</h2>\s*<div class="slst">(.*?)</div>', m)
    d['detay'] = [(a, temiz(b)) for a, b in re.findall(r'<a href="([^"]+)">(.*?)</a>', dt)]
    kk = bolum(m, 'class="kk t"')
    d['rehber'] = [(a, temiz(re.sub(r'<small>.*?</small>', '', b)), temiz(bul(r'<small>(.*?)</small>', b)))
                   for a, b in re.findall(r'<a href="([^"]+)">(.*?)</a>', kk)]
    return s, d


def ekranlar(d):
    ad = d['ad']
    if d['slug'] in SATIS:
        sat = [('Siparişler tek listede',
                'Sitenizden, pazaryerinden ve telefondan gelen siparişler aynı listeye düşer. Kargo ve ödeme durumu satırda görünür.',
                ['Kanal, tutar ve durum bir bakışta', 'Kargo takip numarası siparişte', 'İade ve değişim ayrı izlenir'],
                ('/e-ticaret.html', 'E-ticaret altyapısı'), ekran('panel-d-siparis', 'Panelde sipariş listesi')),
               ('Pazaryeri bağlantıları',
                'Ürünü bir kez girersiniz; satış yapıldıkça stok her kanalda kendiliğinden düşer. Trendyol, Hepsiburada ve N11 bağlantısı hazır.',
                ['Tek ürün kaydı, birden çok kanal', 'Stok her satışta düşer', 'Sipariş panele kendiliğinden gelir'],
                ('/entegrasyonlar.html', 'Tüm entegrasyonlar'), ekran('panel-d-pazaryeri', 'Panelde pazaryeri bağlantıları ekranı'))]
    elif d['slug'] in YEMEK:
        sat = [('Siparişler mutfağa düzenli gelir',
                'Masadan, paketten ve sitenizden gelen siparişler aynı ekranda sıraya girer. Hazırlanan ve teslim edilen ayrı görünür.',
                ['Masa ve paket siparişi bir arada', 'Hazırlık durumu ekranda', 'Sitenizden gelen sipariş de düşer'],
                ('/demo.html', 'Örnek hesapta deneyin'),
                ekran('panel-lokanta-siparis', 'Panelde lokanta sipariş ekranı', 1200, 592)),
               ('Menünüz panelden güncellenir',
                'Ürün, fiyat ve fotoğrafı panelden değiştirirsiniz. Değişiklik sitenizdeki menüye de yansır.',
                ['Kategori ve ürün sırası sizde', 'Fiyat değişikliği tek yerden', 'Biten ürünü satıştan kaldırın'],
                ('/demo.html', 'Örnek hesapta deneyin'), ekran('panel-lokanta-menu', 'Panelde menü düzenleme ekranı'))]
    else:
        sat = [('Günün işleri tek takvimde',
                f'{ad} için günün kayıtları kişi ve saate göre yan yana görünür. Boş saate dokunup kayıt açarsınız; sitenizden gelen talepler de bu takvime düşer.',
                ['Kişi ve saate göre günlük görünüm', 'Müşteriye hatırlatma mesajı', 'Gelmeyen ya da iptal olan ayrı işaretlenir'],
                ('/is-takibi.html', 'İş ve randevu takibi'), ekran('panel-k-takvim', 'Panelde kişi bazında günlük takvim'))]
    sat.append(('Kasa ve gün sonu',
                'Kayıttan ya da siparişten alınan her ödeme kasaya ayrı satır olarak yazılır. Nakit, kart ve havale dağılımını gün içinde görürsünüz.',
                ['Para girişi ve çıkışı tek ekranda', 'Günü kapatırken elde kalan tutar', 'Kalan borç kayıtla birlikte görünür'],
                ('/muhasebe-ve-stok.html', 'Muhasebe ve kasa'), ekran('panel-k-kasa', 'Panelde kasa ekranı: giren, çıkan ve elde kalan tutar')))
    if d['tema']:
        sat.append((f'{ad} için hazır web sitesi',
                    'Bu temayı seçer, yazı ve resimleri panelden değiştirirsiniz. Sitedeki formlar panele kayıt olarak düşer.',
                    ['Bilgisayar ve telefon önizlemesi', 'Bölümleri panelden açıp kapatırsınız', 'Alan adınızı bağlarsınız'],
                    ('/temalar.html', 'Tüm temaları görün'), ekran(d['tema'], f'{ad} için hazır web sitesi teması', 1280, 800)))
    else:
        sat.append(('Web siteniz panelin içinde',
                    'Hazır temalardan birini seçersiniz. Bölümleri, yazıları ve resimleri panelden değiştirir, yayına almadan önce önizlersiniz.',
                    ['Sektörünüze uygun hazır temalar', 'Sitedeki formlar panele kayıt olarak düşer', 'Bilgisayar ve telefon önizlemesi'],
                    ('/temalar.html', 'Temaları inceleyin'), ekran('panel-d-site', 'Panelde web sitesi düzenleme ekranı')))
    out = []
    for n, (h3, p, li, (bh, bt), fig) in enumerate(sat):
        ters = ' ters' if n % 2 else ''
        lis = ''.join(f'<li>{H.escape(x)}</li>' for x in li)
        out.append(f'<div class="an-sat{ters}"><div class="an-yazi"><h3>{H.escape(h3)}</h3><p>{H.escape(p)}</p>'
                   f'<ul>{lis}</ul><a class="an-bag" href="{bh}">{bt}</a></div>{fig}</div>')
    return '\n'.join(out)


def kur(d, fotolar, son, adlar):
    e = H.escape
    ad = d['ad']
    p = []
    # giriş
    gf = ''
    if d['foto']:
        cap = f'<figcaption>{e(d["foto_not"])}</figcaption>' if d['foto_not'] else ''
        gf = (f'<figure class="sa-foto">{foto(d["foto"], d["foto_alt"] or ad, (600, 900, 1300), "(max-width:980px) 100vw, 640px", 1300, 975, False)}'
              f'{cap}</figure>')
    p.append(f'''<section class="an-giris sa-giris"><div class="an-w">
<div>
<p class="an-ust sa-kr"><a href="/">Ana sayfa</a> <span aria-hidden="true">/</span> <a href="/tum-sektorler.html">Sektörler</a> <span aria-hidden="true">/</span> {e(ad)}</p>
<h1>{d["h1"]}</h1>
<p class="an-acik">{e(d["lead"])}</p>
<div class="an-btns"><a class="an-btn dolu" href="/demo.html">Örnek hesabı açın</a><a class="an-btn bos" href="/fiyatlar.html">Paketleri inceleyin</a></div>
<p class="an-not"><span>İlk 6 ay ücretsiz</span><span>Kurulum ücreti yok</span><span>Kart bilgisi istenmez</span></p>
</div>
{gf}
</div></section>''')
    # hazır gelenler / sorunlar
    if d['sorun']:
        li = ''.join(f'<li><b>{e(a)}</b><p>{e(b)}</p><p class="sa-cozum">{e(c)}</p></li>' for a, b, c in d['sorun'])
        p.append(f'<section class="an-bol"><div class="an-w"><div class="an-bas"><h2>{e(d["sorun_bas"])}</h2>'
                 f'<p>Her birinin panelde nasıl çözüldüğü altında yazıyor.</p></div><ol class="an-adim">{li}</ol></div></section>')
    elif d['hazir']:
        li = ''.join(f'<li><b>{e(a)}</b><p>{e(b)}</p></li>' for a, b in d['hazir'])
        p.append(f'<section class="an-bol"><div class="an-w"><div class="an-bas"><h2>{e(ad)} için panelde neler hazır gelir?</h2>'
                 f'<p>Hesabınızı açtığınızda kayıt formları, durumlar ve web sitesi teması {e(ad)} işine göre kurulu gelir.</p></div>'
                 f'<ol class="an-adim sa-dort">{li}</ol></div></section>')
    # neler değişir
    if d['tablo']:
        tr = ''.join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td><td>{e(c)}</td></tr>' for a, b, c in d['tablo'])
        p.append(f'<section class="an-bol gri"><div class="an-w sa-iki"><div class="an-bas"><h2>{e(d["nd_bas"])}</h2><p>{e(d["nd_lead"])}</p></div>'
                 f'<div class="sa-tablo"><table><thead><tr><th></th><th>Şimdi</th><th>OnlineKaydet ile</th></tr></thead><tbody>{tr}</tbody></table></div></div></section>')
    # nasıl geliştirir
    if d['gelistir']:
        li = ''.join(f'<li><b>{e(a)}</b><p>{e(b)}</p></li>' for a, b in d['gelistir'])
        ip = f'<p class="sa-ipucu"><b>İpucu:</b> {e(d["ipucu"])}</p>' if d['ipucu'] else ''
        p.append(f'<section class="an-bol"><div class="an-w"><div class="an-bas"><h2>{e(d["ig_bas"])}</h2></div>'
                 f'<ul class="sa-kart">{li}</ul>{ip}</div></section>')
    # ekranlar
    p.append(f'<section class="an-bol gri"><div class="an-w"><div class="an-bas"><h2>Her gün kullanacağınız ekranlar</h2>'
             f'<p>Aşağıdakiler örnek hesaptaki gerçek ekranlardır. Aynılarını örnek hesabı açarak kendiniz deneyebilirsiniz.</p></div>'
             f'{ekranlar(d)}</div></section>')
    # akış
    if d['adimlar'] or d['sq']:
        if d['sq']:
            st = ''.join(f'<li><time>{e(t)}</time><b>{e(b)}</b><p>{e(x)}</p></li>' for t, b, x in d['sq'])
            akis = f'<ol class="sa-zaman">{st}</ol>'
            bas = d['sq_bas'] or d['ka_bas']
        else:
            st = ''.join(f'<li><span>{e(x)}</span></li>' for x in d['adimlar'])
            akis = f'<ol class="sa-adim">{st}</ol>'
            bas = d['ka_bas']
        ek = ''
        if d['yan']:
            ek += f'<p class="sa-yan">Yan durumlar: {e(d["yan"])}</p>'
        if d['kart']:
            ek += (f'<div class="sa-liste"><b>{e(d["kart_ad"])}</b><ul>' + ''.join(f'<li>{e(x)}</li>' for x in d['kart']) +
                   '</ul><p>Maddeleri ayarlardan değiştirebilirsiniz.</p></div>')
        kurlar = [(b, xs) for b, xs in d['kur'] if not (d['kart'] and 'kontrol' in b.lower())]
        if kurlar:
            ek += '<div class="sa-kur">' + ''.join(
                f'<div><b>{e(b)}</b><p class="sa-cip">' + ''.join(f'<span>{e(x)}</span>' for x in xs) + '</p></div>'
                for b, xs in kurlar) + '</div>'
        lead = f'<p>{e(d["ka_lead"])}</p>' if d['ka_lead'] else ''
        p.append(f'<section class="an-bol"><div class="an-w"><div class="an-bas"><h2>{e(bas)}</h2>{lead}</div>{akis}{ek}</div></section>')
    # fotoğraf çifti
    ik = [x for x in d['ikili'] if x[0]][:2]
    if len(ik) == 2:
        p.append('<section class="sa-ikili"><div class="an-w"><div>' + ''.join(
            f'<figure>{foto(i, a or ad, (500, 800, 1200), "(max-width:640px) 100vw, 580px", 800, 600)}</figure>' for i, a in ik)
            + '</div></div></section>')
    # paketler
    p.append('''<section class="an-bol gri"><div class="an-w">
<div class="an-bas"><h2>Paketler</h2><p>İlk 6 ay ücretsiz, sonra seçtiğiniz paketin fiyatı. Kurulum ücreti yok, fiyatlara KDV dahildir.</p></div>
<div class="an-fiyat">
<a href="/fiyatlar.html#baslangic"><b>Başlangıç</b><span>Küçük ekip; kayıt ve iş takibi</span><strong>990 ₺ <small>/ ay</small></strong></a>
<a href="/fiyatlar.html#profesyonel"><b>Profesyonel</b><span>Kasa, rapor ve müşteri mesajı panelden</span><strong>1.990 ₺ <small>/ ay</small></strong></a>
<a href="/fiyatlar.html#tam-paket"><b>Tam Paket</b><span>Web sitesi ve online randevu</span><strong>3.490 ₺ <small>/ ay</small></strong></a>
<a href="/fiyatlar.html#kurumsal"><b>Kurumsal</b><span>Teklif, online tahsilat, bayi ve e-ticaret</span><strong>5.990 ₺ <small>/ ay</small></strong></a>
</div>
<p class="an-fiyat-not"><span>Sonraki 6 ay seçtiğiniz paketin bugünkü fiyatıyla devam eder.</span><a class="an-bag" href="/fiyatlar.html#paketler">Paketleri karşılaştırın</a></p>
</div></section>''')
    # SSS
    if d['sss']:
        dt = ''.join(f'<details><summary>{a}</summary><p>{b}</p></details>' for a, b in d['sss'])
        p.append(f'<section class="an-bol"><div class="an-w an-sss"><div class="an-bas"><h2>{e(ad)} için sık sorulan sorular</h2>'
                 f'<p>Başka bir sorunuz varsa <a class="an-bag" href="/sss.html">tüm sorulara</a> bakabilirsiniz.</p></div><div>{dt}</div></div></section>')
    # benzer iş kolları
    bz = [(h, a) for h, a in d['benzer'] if h.strip('/')[7:-5] in fotolar]
    for y in YEDEK:
        if len(bz) >= 4:
            break
        if y != d['slug'] and y in fotolar and all(h.strip('/')[7:-5] != y for h, _ in bz):
            bz.append((f'/sektor-{y}.html', adlar.get(y, y)))
    bz = bz[:8] if len(bz) >= 8 else bz[:4]
    if bz:
        li = ''.join(
            f'<li><a href="{h}">{foto(fotolar[h.strip("/")[7:-5]][0], fotolar[h.strip("/")[7:-5]][1] or a)}<b>{e(a)}</b></a></li>'
            for h, a in bz)
        p.append(f'<section class="an-bol gri"><div class="an-w"><div class="an-bas-sat"><div class="an-bas"><h2>Benzer iş kolları</h2></div>'
                 f'<a class="an-bag" href="/tum-sektorler.html">78 sektörün tamamını görün</a></div><ul class="an-sek sa-benzer">{li}</ul></div></section>')
    # detaylı sayfalar ve rehberler
    bag = [(h, a, '') for h, a in d['detay']] + d['rehber']
    if bag:
        li = ''.join(f'<li><a href="{h}">{e(a)}</a>' + (f'<span>{e(s)}</span>' if s else '') + '</li>' for h, a, s in bag)
        p.append(f'<section class="an-bol"><div class="an-w"><div class="an-bas"><h2>{e(ad)} için daha fazlası</h2></div>'
                 f'<ul class="sa-bag">{li}</ul></div></section>')
    p.append(son)
    return '<main id="icerik" class="an sa">\n' + '\n'.join(p) + '\n</main>'


def main():
    dosyalar = sys.argv[1:] or sorted(os.path.basename(x) for x in glob.glob(os.path.join(SITE, 'sektor-*.html')))
    hepsi = sorted(os.path.basename(x) for x in glob.glob(os.path.join(SITE, 'sektor-*.html')))
    fotolar, veri, adlar = {}, {}, {}
    for f in hepsi:
        s, d = oku(f)
        if ISARET in s:
            m = re.search(r'<!--sektor-foto:(\d+):([^>]*)-->', s)
            if m:
                fotolar[f[7:-5]] = (m.group(1), H.unescape(m.group(2)))
            a = re.search(r'<!--sektor-ad:([^>]*)-->', s)
            if a:
                adlar[f[7:-5]] = H.unescape(a.group(1))
            continue
        veri[f] = (s, d)
        adlar[d['slug']] = d['ad']
        if d['foto']:
            fotolar[d['slug']] = (d['foto'], d['foto_alt'])
    son = SON
    sayi = 0
    for f in dosyalar:
        if f not in veri:
            continue
        s, d = veri[f]
        assert d['ad'] and d['h1'], f
        yeni = kur(d, fotolar, son, adlar)
        a, b = s.find('<main'), s.find('</main>') + 7
        isaret = ISARET + f'<!--sektor-ad:{H.escape(d["ad"], quote=True)}-->' + (f'<!--sektor-foto:{d["foto"]}:{H.escape(d["foto_alt"], quote=True)}-->' if d['foto'] else '')
        s = s[:a] + isaret + yeni + s[b:]
        s = re.sub(r'<link rel="stylesheet" href="/v9/foto\.css\?v=\d+">', '', s)
        s = s.replace('<style>.uu-lead{max-width:720px;line-height:1.65;margin:0 0 22px;color:#4a5160}</style>', '')
        s = s.replace('</head>', '<link rel="stylesheet" href="/v9/ana-dogal.css?v=1"><link rel="stylesheet" href="/v9/sektor-ana.css?v=1">\n</head>', 1)
        assert s.count('<main') == 1 and s.count('</main>') == 1, f
        open(os.path.join(SITE, f), 'w', encoding='utf-8').write(s)
        sayi += 1
    print(sayi, 'sayfa yazıldı')


if __name__ == '__main__':
    main()
