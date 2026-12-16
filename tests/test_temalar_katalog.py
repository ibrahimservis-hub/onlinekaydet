"""Temalar sayfası: panel/themes.json'daki her tema sayfanın kataloğunda, her temanın küçük resmi var, vitrin görselleri yerinde, SEO etiketleri korunmuş."""
import html, json, os, re, sys
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
h = open(os.path.join(KOK, "site", "temalar.html"), encoding="utf-8").read()
temalar = json.load(open(os.path.join(KOK, "panel", "themes.json"), encoding="utf-8"))
m = re.search(r'<script type="application/json" id="tg-veri">(.*?)</script>', h, re.S)
assert m, "katalog verisi yok"
veri = json.loads(m.group(1))
sayfa = {t["s"] for t in veri["temalar"]}
eksik = sorted({t["slug"] for t in temalar} - sayfa)
assert not eksik, "Sayfada görünmeyen temalar (python3 site/v9/sayfa_temalar.py çalıştırın): %s" % eksik[:20]
assert all(t["k"] in veri["sektor"] for t in veri["temalar"]), "adı olmayan sektör"
aile = {k for a in veri["aile"] for k in a[2]}
assert all(t["k"] in aile for t in veri["temalar"]), "gruba girmemiş sektör"
resimsiz = [t["slug"] for t in temalar if not os.path.isfile(os.path.join(KOK, "panel", "tema_thumb", t["slug"] + ".webp"))]
assert not resimsiz, "küçük resmi olmayan temalar: %s" % resimsiz[:20]
sitede_yok = [s for s in sayfa if not os.path.isfile(os.path.join(KOK, "site", "v9", "tt", s + ".webp"))]
assert not sitede_yok, "site/v9/tt içinde küçük resmi olmayan temalar (sayfa_temalar.py çalıştırın): %s" % sitede_yok[:20]
for src in re.findall(r'src="(/v9/img/tema-[^"]+)"', h):
    assert os.path.isfile(os.path.join(KOK, "site", src.lstrip("/"))), src
assert "<title>Hazır Web Sitesi Temaları | OnlineKaydet</title>" in h
assert '<link rel="canonical" href="https://onlinekaydet.com/temalar.html">' in h
assert 'name="description"' in h and '"BreadcrumbList"' in h
assert h.count("<h1") == 1 and 'id="sektorler"' in h and 'data-form="teklif"' in h
assert not re.search(r">\s*0?5\d\d[\s\d]{7,}<", h[h.index("<main"):h.index("</main>")]), "telefon numarası metin olarak görünmemeli"
assert "/temalar.html" in open(os.path.join(KOK, "site", "sitemap-tema.xml"), encoding="utf-8").read(), "site haritasında temalar.html yok"
print("OK: %d tema sayfada" % len(sayfa))
