#!/usr/bin/env python3
"""Satış baskısını azaltır (idempotent).
- Yüzen 'Sizi arayalım' kutusu (uw-fab) kaldırılır; üst şeritteki düğme ve mobil alt çubuk kalır.
- İçerikteki 'Hemen arayın' telefon düğmeleri kaldırılır (destek sayfası hariç).
- Sayfa ortasındaki 'Hemen deneyin' kutusu kaldırılır.
- Alttaki form tek ve sakin iletişim bloğu olur.
"""
import re, glob, os, sys
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ATLA = {'destek.html'}
ESKI = re.compile(r'^(yon\d|ana-sayfa-|yeni-ana-sayfa|tasarim-kuafor5|tema-)')
FAB = re.compile(r'<div class="uw-fab" id="uwfab">.*?</div></div>(?=<!--/uwx-->)', re.S)
TELBTN = re.compile(r'\s?<a class="btn[^"]*" href="tel:\+905444444004">Hemen arayın</a>')
ORTA = re.compile(r'<section class="sec"><div class="w"><div class="yz"><h2 style="margin-top:0">Hemen deneyin</h2>.*?</div></div></section>', re.S)
HERO_ESKI = '<a class="btn bos" href="#teklif">Teklif alın</a>'
HERO_YENI = '<a class="btn bos" href="/fiyatlar.html">Paketleri inceleyin</a>'
SON_ESKI = re.compile(r'<p class="et">Başlayın</p><h2>Numaranızı bırakın, sizi arayalım\.</h2>\s*<div class="cta">.*?</div>', re.S)
SON_YENI = ('<p class="et">İletişim</p><h2>Aklınıza takılan bir şey varsa yazın.</h2>'
            '<p class="son-not">Bilgilerinizi bırakırsanız hafta içi mesai saatlerinde dönüş yaparız. '
            'Önce kendiniz incelemek isterseniz <a href="/demo.html">örnek hesabı açabilirsiniz</a>.</p>')
FORM_B = re.compile(r'(<div class="frm" id="teklif-form"[^>]*>\s*<b[^>]*>)Teklif alın(</b>)')

def isle(f):
    ad = os.path.basename(f)
    s = open(f, encoding='utf-8').read(); o = s
    s = FAB.sub('', s)
    if ad in ('index.html','site-olustur.html'):
        s = re.sub(r'<nav class="ek-alt" aria-label="Hızlı erişim">.*?</nav>', '', s, flags=re.S)
    if ad not in ATLA and not ESKI.match(ad):
        s = TELBTN.sub('', s)
        s = ORTA.sub('', s)
        s = s.replace(HERO_ESKI, HERO_YENI)
        s = SON_ESKI.sub(SON_YENI, s)
        s = FORM_B.sub(r'\1Bize yazın\2', s)
        s = s.replace('>Teklif isteyin</button>', '>Gönderin</button>')
        s = s.replace('<div class="cta"></div>', '')
    # 0544 biçimli eski düğmeler (tüm sayfalar, destek hariç)
    if ad not in ATLA and not re.match(r'^(yon\d|ana-sayfa-|yeni-ana-sayfa|tasarim-kuafor5)', ad):
        s = s.replace('<a class="big" href="tel:05444444004">Hemen arayın</a>', '')
        s = s.replace('<a class="bt l" href="tel:05444444004">Hemen arayın</a>', '<a class="bt l" href="/fiyatlar.html">Paketleri görün</a>')
        s = s.replace('<a class="bt l" href="tel:05444444004">Başvuru için arayın</a>', '<a class="bt l" href="/iletisim.html">Bize yazın</a>')
        s = s.replace(' ya da <a href="tel:05444444004">bizi arayın</a>', '')
        s = s.replace('<a class="bt" href="#">Beni arayın</a><small>', '<a class="bt" href="#">Gönderin</a><small>')
    if ad == 'fiyatlar.html':
        s = s.replace('<a class="z-alt" href="tel:+905444444004">Hemen arayın</a>', '')
        s = s.replace('<a class="z-btn" href="tel:+905444444004">Teklif alın</a>', '<a class="z-btn" href="/iletisim.html">Bize yazın</a>')
    if ad == 'cerez-politikasi.html':
        s = s.replace('<a href="tel:+905444444004">Hemen arayın</a>', '<a href="/iletisim.html">İletişim sayfamızdan</a> bize ulaşabilirsiniz')
    if s != o:
        open(f, 'w', encoding='utf-8').write(s); return 1
    return 0

n = sum(isle(f) for f in glob.glob(os.path.join(KOK, '*.html')))
print('değişen', n)
