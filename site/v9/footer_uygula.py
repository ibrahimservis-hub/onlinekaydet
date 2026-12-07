# -*- coding: utf-8 -*-
"""Footer'ı tüm sayfalarda yeniler (iç sayfalar: <!--nxf--> bloğu, ana sayfa: footer.alt). Tekrar çalıştırılabilir.
Kullanım: python3 site/v9/footer_uygula.py"""
import os, re, glob, sys
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(H)
sys.path.insert(0, H)
from footer_kol import KOL2
src = open(os.path.join(H, 'nx_kabuk.py'), encoding='utf-8').read()
ns = {'__file__': os.path.join(H, 'nx_kabuk.py')}
exec(src[:src.index('FONTS =')], ns)
FTR, V = ns['FTR'], ns['V']
n = 0
for f in sorted(glob.glob(S + '/*.html')):
    s = open(f, encoding='utf-8').read(); t = s
    if '<!--nxf-->' in t:
        t = re.sub(r'<!--nxf-->.*?<!--/nxf-->', lambda m: FTR, t, count=1, flags=re.S)
        t = re.sub(r'(/v9/nx-ic\.css\?v=)\w+', r'\g<1>' + V, t)
    elif '<footer class="alt">' in t:
        i = t.index('<footer class="alt">'); j = t.index('</footer>', i)
        blk = t[i:j]
        a = blk.find('<div class="kol">')
        b = blk.find('<div class="son">')
        if a > 0 and b > a:
            blk = blk[:a] + KOL2 + '\n ' + blk[b:]
        elif '<div class="kol2"' in blk:
            a = blk.index('<div class="kol2"'); a2 = blk.index('<div class="son">')
            blk = blk[:a] + KOL2 + '\n ' + blk[a2:]
        t = t[:i] + blk + t[j:]
    if t != s:
        open(f, 'w', encoding='utf-8').write(t); n += 1
print('footer yenilendi:', n, 'sayfa')
