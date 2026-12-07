#!/usr/bin/env python3
"""Alt sayfaları (hizmetler, randevu, iletişim, ürün, sepet...) yeni 'dünya' diline geçirir.
Kaynak: themes/kaynak_alt/NN/*.html (eski alt sayfalar, içerik ve betikler korunur)
Kabuk (menü, header, footer, alt çubuk): site/tema-onizleme/yeni/NN/index.html (tema_dunya.py çıktısı)
Çıktı: site/tema-onizleme/yeni/NN/<sayfa>.html
"""
import re, os, sys, copy
from bs4 import BeautifulSoup
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tema_dunya as D

KAYNAK = os.path.join(D.KOK, 'themes', 'kaynak_alt')
PH = {'A': 'ph-a', 'B': 'ph-b', 'C': 'ph-c', 'D': 'ph-b', 'E': 'ph-a', 'F': 'ph-c'}

def donustur(n, dosya, shell):
    eski = BeautifulSoup(open(os.path.join(KAYNAK, n, dosya), encoding='utf-8').read(), 'html.parser')
    s = copy.copy(shell)  # sığ kopya yetmez; yeniden ayrıştır
    s = BeautifulSoup(str(shell), 'html.parser')
    w = D.W[n]
    # başlık
    t = eski.title.string if eski.title else None
    if t and s.title: s.title.string = t
    body = s.body
    marka = ''
    lg = body.select_one('header.top a.lg')
    if lg: marka = lg.get('aria-label') or ''
    # ana içerik
    om = eski.select_one('main')
    main = s.new_tag('main'); main['class'] = ['sub']
    for sec in om.find_all('section', recursive=False):
        cl = sec.get('class', [])
        if 'ph' in cl:
            bc = sec.select_one('.bc'); h1 = sec.select_one('h1'); p = sec.select_one('p')
            yeni = BeautifulSoup('<section class="ph2 %s" data-k="%s"><div class="w">%s%s%s</div></section>' % (
                PH[w['hero']], marka.replace('"', ''), str(bc) if bc else '', str(h1) if h1 else '', str(p) if p else ''), 'html.parser')
            main.append(yeni); continue
        ek = []
        for c in sec.select('.cards'):
            ek.append(w['rec']['cards']); c['class'] = ['cards']
        if sec.select_one('.gl'): ek.append(w['rec']['gl'])
        sec['class'] = cl + ek
        main.append(sec)
    body.select_one('main').replace_with(main)
    # betikler: kabuktaki sayfa betikleri atılır, eski sayfanın betikleri konur
    for sc in body.select('script'): sc.decompose()
    for sc in eski.body.select('script'):
        src = sc.get('src') or ''
        if 'googletagmanager' in src or 'canli' in src: continue
        body.append(sc.extract() if False else copy.copy(sc))
    dj = s.new_tag('script', src='../dunya.js?v=2'); dj['defer'] = ''
    body.append(dj)
    # CSS: alt.css
    head = s.head
    for l in head.select('link[href*="dunya.css"]'):
        l2 = s.new_tag('link', rel='stylesheet', href='../alt.css?v=1'); l.insert_after(l2)
    html = '<!doctype html>\n' + str(s).replace('<!DOCTYPE html>', '').replace('<!doctype html>', '').lstrip()
    # eski sayfadaki telefon yazısı
    html = re.sub(r'(>)\s*0?5\d{2}\s?\d{3}\s?\d{2}\s?\d{2}\s*(<)', r'\1Hemen arayın\2', html)
    open(os.path.join(D.OUT, n, dosya), 'w', encoding='utf-8').write(html)

def uret(n):
    shell = open(os.path.join(D.OUT, n, 'index.html'), encoding='utf-8').read()
    for f in sorted(os.listdir(os.path.join(KAYNAK, n))):
        if f.endswith('.html'): donustur(n, f, BeautifulSoup(shell, 'html.parser'))
    print('ok', n)

if __name__ == '__main__':
    for n in (sys.argv[1:] or sorted(D.W)): uret(n)
