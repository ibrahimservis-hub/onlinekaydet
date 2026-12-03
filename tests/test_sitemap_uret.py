"""Site haritası üreticisi: kapsam kuralları, gerçek lastmod, bölümler, görsel/video, hreflang, depodaki dosyaların güncelliği."""
import sys, os, re, json, tempfile, shutil
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import sitemap_uret as su
ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-700:]))

GTM = '<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-AAA"></script>'
STUB = "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());</script>"
def sayfa(govde="<h1>Merhaba</h1>", baslik="", ek="", gtm=False, v="1"):
    return "<!doctype html><html><head>%s<title>x</title>%s<link rel=stylesheet href=/a.css?v=%s></head><body>%s</body></html>" % (
        (GTM + STUB) if gtm else "", baslik + ek, v, govde)

def kur(dosyalar, robots="User-agent: *\nAllow: /\nDisallow: /tema-onizleme/\nDisallow: /m.html\n"):
    d = tempfile.mkdtemp()
    with open(os.path.join(d, "robots.txt"), "w") as f: f.write(robots)
    for ad, ic in dosyalar.items():
        yol = os.path.join(d, ad); os.makedirs(os.path.dirname(yol), exist_ok=True)
        with open(yol, "w", encoding="utf-8") as f: f.write(ic)
    return d

def urls(dosyalar, ad):
    return re.findall(r"<url><loc>([^<]*)</loc><lastmod>([^<]*)</lastmod>", dosyalar.get(ad, ""))

def ilk(ad, ozet, bugun): return "2026-01-01"

def kapsam():
    d = kur({"index.html": sayfa(), "fiyatlar.html": sayfa(),
             "gizli.html": sayfa(baslik='<meta name="robots" content="noindex,follow">'),
             "kopya.html": sayfa(baslik='<link rel="canonical" href="https://onlinekaydet.com/fiyatlar.html">'),
             "kendi.html": sayfa(baslik='<link rel="canonical" href="https://onlinekaydet.com/kendi.html">'),
             "m.html": sayfa(), "yon.html": sayfa(baslik='<meta http-equiv="refresh" content="0;url=/">'),
             "tema-onizleme/a.html": sayfa()})
    dos, _, rap = su.uret(d, None, "2026-02-02", ilk)
    tum = [u for ad in dos if ad.startswith("sitemap-") and "gorsel" not in ad and "video" not in ad for u, _ in urls(dos, ad)]
    assert sorted(tum) == ["https://onlinekaydet.com/", "https://onlinekaydet.com/fiyatlar.html", "https://onlinekaydet.com/kendi.html"], tum
    assert set(rap["disarida"]) == {"gizli.html", "kopya.html", "m.html", "yon.html"}, rap["disarida"]
    shutil.rmtree(d)
t("noindex, başka canonical, yönlendirme ve robots yasağı haritaya girmez; alt klasör girmez", kapsam)

def tarih():
    d = kur({"index.html": sayfa(gtm=False), "a.html": sayfa("<p>bir</p>")})
    _, durum, _ = su.uret(d, None, "2026-02-02", ilk)
    assert durum["sayfalar"]["a.html"]["d"] == "2026-01-01"             # ilk görülen: geçmiş tarihi
    # GTM + önbellek sürümü değişir: tarih oynamaz
    with open(os.path.join(d, "a.html"), "w") as f: f.write(sayfa("<p>bir</p>", gtm=True, v="9"))
    _, d2, _ = su.uret(d, durum, "2026-03-03", ilk)
    assert d2["sayfalar"]["a.html"]["d"] == "2026-01-01", d2
    # içerik değişir: bugünün tarihi
    with open(os.path.join(d, "a.html"), "w") as f: f.write(sayfa("<p>iki</p>", gtm=True, v="9"))
    dos, d3, _ = su.uret(d, d2, "2026-03-03", ilk)
    assert d3["sayfalar"]["a.html"]["d"] == "2026-03-03"
    assert d3["sayfalar"]["index.html"]["d"] == "2026-01-01"            # dokunulmayan sayfa aynı kalır
    assert "<lastmod>2026-03-03</lastmod>" in dos["sitemap.xml"]         # index en yeni tarihi taşır
    shutil.rmtree(d)
t("lastmod yalnızca gerçek içerik değişince güncellenir (GTM/?v= sayılmaz)", tarih)

def bolum():
    d = kur({"index.html": sayfa(), "sektor-klima.html": sayfa(), "kombi-web-sitesi.html": sayfa(),
             "kombi-muhasebe-programi.html": sayfa(), "blog-a.html": sayfa(), "bilgi-x.html": sayfa(), "tema-1.html": sayfa(), "sss.html": sayfa()})
    dos, _, rap = su.uret(d, None, "2026-02-02", ilk)
    assert rap["gruplar"] == {"sayfalar": 1, "sektor": 3, "blog": 1, "bilgi": 2, "tema": 1}, rap["gruplar"]
    assert dos["sitemap.xml"].startswith('<?xml') and "<sitemapindex" in dos["sitemap.xml"]
    for g in ("sayfalar", "sektor", "blog", "bilgi", "tema"):
        assert "https://onlinekaydet.com/sitemap-%s.xml" % g in dos["sitemap.xml"]
    assert urls(dos, "sitemap-sayfalar.xml")[0][0] == "https://onlinekaydet.com/"
    shutil.rmtree(d)
t("sayfalar bölümlere ayrılır, sitemap.xml index olur", bolum)

def gorsel_video():
    ld = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"VideoObject","name":"Nasıl & çalışır","description":"Açıklama","thumbnailUrl":"https://onlinekaydet.com/k.webp","uploadDate":"2026-12-01","duration":"PT1M5S","contentUrl":"https://onlinekaydet.com/v.mp4"}</script>'
    d = kur({"index.html": sayfa('<img src="/img/a.webp"><img src="/img/yok.webp"><img src="/v9/img/logo/x.png"><img src="https://baska.com/x.jpg">', baslik=ld),
             "b.html": sayfa("<p>görselsiz</p>")})
    os.makedirs(os.path.join(d, "img")); open(os.path.join(d, "img", "a.webp"), "wb").write(b"x")
    dos, _, rap = su.uret(d, None, "2026-02-02", ilk)
    g = dos["sitemap-gorsel.xml"]
    assert g.count("<image:loc>") == 1 and "https://onlinekaydet.com/img/a.webp" in g and "b.html" not in g, g
    v = dos["sitemap-video.xml"]
    assert "<video:duration>65</video:duration>" in v and "Nasıl &amp; çalışır" in v and "b.html" not in v, v
    assert "sitemap-gorsel.xml" in dos["sitemap.xml"] and "sitemap-video.xml" in dos["sitemap.xml"]
    shutil.rmtree(d)
t("görsel ve video haritası: yalnız var olan içerik görselleri, logo/ikon ve dış adresler girmez; video süresi saniye", gorsel_video)

def hreflang():
    d = kur({"index.html": sayfa(), "fiyatlar.html": sayfa(), "en/fiyatlar.html": sayfa("<h1>Pricing</h1>")})
    dos, _, _ = su.uret(d, None, "2026-02-02", ilk)
    x = dos["sitemap-sayfalar.xml"]
    assert 'hreflang="tr" href="https://onlinekaydet.com/fiyatlar.html"' in x and 'hreflang="en" href="https://onlinekaydet.com/en/fiyatlar.html"' in x
    assert 'hreflang="x-default"' in x and "xmlns:xhtml" in x
    assert x.count("<url>") == 3
    shutil.rmtree(d)
t("en/ sayfası varsa hreflang tr/en/x-default karşılıklı eklenir", hreflang)

def eski_silinir():
    d = kur({"index.html": sayfa()})
    st = os.path.join(d, "durum.json")
    su.yaz(d, st, "2026-02-02")
    assert os.path.isfile(os.path.join(d, "sitemap.xml")) and not os.path.isfile(os.path.join(d, "sitemap-video.xml"))
    open(os.path.join(d, "sitemap-eski.xml"), "w").write("x")
    degisen, _ = su.yaz(d, st, "2026-02-02")
    assert "-sitemap-eski.xml" in degisen and not os.path.isfile(os.path.join(d, "sitemap-eski.xml"))
    degisen, _ = su.yaz(d, st, "2026-02-02", yalniz_kontrol=True)
    assert degisen == [], degisen
    shutil.rmtree(d)
t("artık üretilmeyen harita silinir; ikinci çalıştırma değişiklik yapmaz", eski_silinir)

def depo_guncel():
    degisen, rap = su.yaz(yalniz_kontrol=True)
    assert degisen == [], "tools/sitemap_uret.py çalıştırın, güncel değil: %s" % degisen
    assert rap["toplam"] > 400
    tum = open(os.path.join(su.SITE, "sitemap.xml"), encoding="utf-8").read()
    assert "<sitemapindex" in tum
    assert "Sitemap: https://onlinekaydet.com/sitemap.xml" in open(os.path.join(su.SITE, "robots.txt")).read()
t("depodaki site haritaları güncel (yeni sayfa eklenip betik çalıştırılmadıysa kırılır)", depo_guncel)

print(len(ok), "geçti", len(bad), "kaldı")
for n, e in bad: print("X", n, e)
sys.exit(1 if bad else 0)
