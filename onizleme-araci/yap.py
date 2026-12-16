# Geçici: temalar.html'in canlı siteye bağlı önizleme kopyası (ana dala alınmaz)
import re, json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
h = open('site/temalar.html', encoding='utf-8').read()
css = open('site/v9/temalar-galeri.css', encoding='utf-8').read()
js = open('site/v9/temalar-galeri.js', encoding='utf-8').read()
G = 'https://raw.githack.com/ibrahimservis-hub/onlinekaydet/temalar-onizleme/'
sl = [f[:-5] for f in os.listdir('panel/tema_thumb') if re.match(r'c\d\d-|k(7|8|9|10)-(butik|mobilya)', f)]
tgx = {s: G + 'panel/tema_thumb/' + s + '.webp' for s in sl}
js = js.replace("'<img src=\"/api/public/tema-thumb/'+t.s+'\"", "'<img src=\"'+(window.TGX[t.s]||'/api/public/tema-thumb/'+t.s)+'\"").replace('loading="lazy"', 'loading="eager"')
for f in re.findall(r'/v9/img/tema-[a-z0-9-]+\.webp', h):
    if os.popen('git log --oneline -1 origin/main -- site' + f).read().strip() == '':
        h = h.replace('"' + f + '"', '"' + G + 'site' + f + '"')
h = re.sub(r'<head[^>]*>', lambda m: m.group(0) + '<base href="https://onlinekaydet.com/">', h, 1)
h = h.replace('loading="lazy"', 'loading="eager"')
h = re.sub(r'<link rel="stylesheet" href="/v9/temalar-galeri\.css[^"]*">', lambda m: '<style>' + css + '</style>', h)
h = re.sub(r'<script src="/v9/temalar-galeri\.js[^"]*" defer></script>', lambda m: '<script>window.TGX=' + json.dumps(tgx) + ';\n' + js + '</script>', h)
assert 'TGX' in h and '<base' in h
open('onizleme-araci/temalar.html', 'w', encoding='utf-8').write(h)
print(len(tgx), len(h))
