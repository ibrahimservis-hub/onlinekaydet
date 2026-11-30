# -*- coding: utf-8 -*-
"""1 Aralık 2026: "7 gün ücretsiz deneme" yerine "ilk 6 ay ücretsiz, kurulum ücreti yok" kampanyası.

Sitedeki tüm sayfalarda, ortak menü/alt bilgi/şeritte, yapılandırılmış veride ve sayfa üreten betiklerde metinleri değiştirir.
Önce uzun ve özel cümleler, sonra kalan genel kalıplar. Tekrar çalıştırmak güvenlidir (değişecek bir şey kalmaz).
"""
import glob
import os
import re

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')

OZEL = [
    ('Yedi gün ücretsiz deneyin, <em>kart bilgisi istemiyoruz.</em>', 'İlk 6 ay ücretsiz, <em>kurulum ücreti yok.</em>'),
    ('Demo hesabı açarken kart bilgisi istenmez; demo 7 gün açık kalır.', 'Hesap açarken kart bilgisi istenmez; yeni hesaplar ilk 6 ay ücretsizdir.'),
    ('Demo hesabı 7 gün açık kalır; kart bilgisi istenmez.', 'Hesabınız ilk 6 ay ücretsiz açık kalır; kart bilgisi istenmez.'),
    ('Demo hesabında ilk 6 ay ücretsiz denenebilir.', 'Yeni hesaplarda ilk 6 ay ücretsizdir.'),
    ('<span class="mm-rz"><b>7 GÜN</b><small>ÜCRETSİZ</small></span><p class="mm-t1">Satın almadan önce deneyin</p><p class="mm-t2">Kart bilgisi istenmez. Üç adımda kendi sitenizi ve panelinizi görün.</p>',
     '<span class="mm-rz"><b>6 AY</b><small>ÜCRETSİZ</small></span><p class="mm-t1">İlk 6 ay ücretsiz</p><p class="mm-t2">Kurulum ücreti yok, kart bilgisi istenmez. Üç adımda kendi sitenizi ve panelinizi açın.</p>'),
    ('7 gün ücretsiz deneyin <i>→</i>', '6 ay ücretsiz başlayın <i>→</i>'),
    ('7 gün ücretsiz deneyin, <em>kurulumda yanınızdayız.</em>', 'İlk 6 ay ücretsiz, <em>kurulum ücreti yok.</em>'),
    ('Yedi gün ücretsiz deneyin, kart bilgisi istemiyoruz.', 'İlk 6 ay ücretsiz, kurulum ücreti yok.'),
    ('7 gün ücretsiz demo · Kart bilgisi gerekmez', 'İlk 6 ay ücretsiz · Kurulum ücreti yok · Kart bilgisi gerekmez'),
    ('Demo hesabını 7 gün ücretsiz kullanın ya da formu doldurun', 'İlk 6 ay ücretsiz kullanın, kurulum ücreti yok; ya da formu doldurun'),
    ('Aylık, Başlangıç paketinden itibaren; 7 gün ücretsiz deneme', 'Aylık, Başlangıç paketinden itibaren; ilk 6 ay ücretsiz'),
    ('"description": "7 gün ücretsiz deneme"', '"description": "İlk 6 ay ücretsiz, kurulum ücreti yok"'),
    ('Hayır. Demo hesabı 7 gün ücretsiz kullanılır, kart bilgisi istenmez.', 'Hayır. Yeni hesaplar ilk 6 ay ücretsizdir; kurulum ücreti alınmaz, kart bilgisi istenmez.'),
    ('Hayır, demo hesabı 7 gün ücretsiz kullanılır.', 'Hayır. Yeni hesaplar ilk 6 ay ücretsizdir, kurulum ücreti alınmaz.'),
    ('Demo hesabı 7 gün ücretsiz kullanılır.', 'Yeni hesaplar ilk 6 ay ücretsizdir; kurulum ücreti alınmaz.'),
    ('Hayır. Demo hesabı 7 gün ücretsizdir.', 'Hayır. Yeni hesaplar ilk 6 ay ücretsizdir.'),
    ('Hayır. Demo hesabı 7 gün ücretsizdir, kart bilgisi istenmez.', 'Hayır. İlk 6 ay ücretsizdir, kart bilgisi istenmez.'),
    ('Evet. Demo hesabını 7 gün ücretsiz deneyebilirsiniz. Deneme bitince', 'Evet. Yeni hesaplar ilk 6 ay ücretsizdir. Ücretsiz dönem bitince'),
    ('OnlineKaydet’te 7 gün ücretsiz denersiniz.', 'OnlineKaydet’te ilk 6 ay ücretsizdir.'),
    ("OnlineKaydet&#x27;te 7 gün ücretsiz.", "OnlineKaydet&#x27;te ilk 6 ay ücretsiz."),
    ("OnlineKaydet'te 7 gün ücretsiz", "OnlineKaydet'te ilk 6 ay ücretsiz"),
    ('önce ücretsiz 7 günde kendi işinizle deneyin', 'ilk 6 ay ücretsiz, kendi işinizle deneyin'),
    ('Demo hesabı 7 gün açık kalır.', 'Hesabınız ilk 6 ay ücretsiz açık kalır; sonrası paket fiyatıyla.'),
    ('satın almadan önce ücretsiz demo hesabı açabilirsiniz; demo 7 gün açık kalır.', 'satın almadan önce ücretsiz hesap açabilirsiniz; yeni hesaplarda ilk 6 ay ücretsizdir.'),
    ('Satın almadan önce ücretsiz demo hesabı açabilirsiniz; demo 7 gün açık kalır.', 'Hesabınızı hemen açabilirsiniz; yeni hesaplarda ilk 6 ay ücretsizdir.'),
    ('Satın almadan önce ücretsiz demo hesabı açabilirsiniz; yeni hesaplarda ilk 6 ay ücretsizdir.', 'Hesabınızı hemen açabilirsiniz; yeni hesaplarda ilk 6 ay ücretsizdir.'),
    ('>7 gün ücretsiz demo<', '>İlk 6 ay ücretsiz<'),
    ('Deneme süresi bitince ne olur?', 'Ücretsiz dönem bitince ne olur?'),
    ('Deneme süresi bitince bir paket seçersiniz;', 'Ücretsiz dönem bitmeden size hatırlatırız; bir paket seçersiniz,'),
    ('Deneme süresi bitince paket seçmezseniz hesabınız silinmez', 'Ücretsiz dönem bitince paket seçmezseniz hesabınız silinmez'),
    ('Deneme bitince paket seçmezseniz hesabınız silinmez.', 'Ücretsiz dönem bitince paket seçmezseniz hesabınız silinmez.'),
    ('Deneme bitince ne olur?', 'Ücretsiz dönem bitince ne olur?'),
    ('7 gün ücretsiz deneyin', '6 ay ücretsiz başlayın'),
]
# kalanlar: cümle başında büyük, içinde küçük harf
GENEL = [
    (re.compile(r'(^|[.!?>]\s*|"\s*)7 gün ücretsiz'), lambda m: m.group(1) + 'İlk 6 ay ücretsiz'),
    (re.compile(r'7 gün ücretsiz'), lambda m: 'ilk 6 ay ücretsiz'),
    (re.compile(r'7 GÜN ÜCRETSİZ'), lambda m: '6 AY ÜCRETSİZ'),
]


def degistir(t):
    for a, b in OZEL:
        t = t.replace(a, b)
    for rx, f in GENEL:
        t = rx.sub(f, t)
    return t


def calistir():
    dosyalar = glob.glob(os.path.join(SITE, '*.html')) + glob.glob(os.path.join(SITE, '**', '*.html'), recursive=True) + \
        glob.glob(os.path.join(SITE, 'v9', '*.js')) + glob.glob(os.path.join(SITE, 'v9', '*.py')) + [os.path.join(SITE, 'llms.txt')]
    n = 0
    for p in sorted(set(dosyalar)):
        if p.endswith('kampanya_6ay.py') or '/tema-onizleme/' in p or '/temalar/' in p:
            continue
        try:
            t = open(p, encoding='utf-8').read()
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        y = degistir(t)
        # kampanya şeridi betiğinin sürümü (önbellek)
        y = y.replace('kampanya.js?v=11', 'kampanya.js?v=13')
        if y != t:
            open(p, 'w', encoding='utf-8').write(y)
            n += 1
    return n


if __name__ == '__main__':
    print(calistir(), 'dosya değişti')
