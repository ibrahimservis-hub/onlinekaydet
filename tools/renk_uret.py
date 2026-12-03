#!/usr/bin/env python3
"""OnlineKaydet günlük renk teması.

Site 8 renk temasından birini kullanır; tema her gün (Türkiye saatiyle) bir sonrakine geçer:
  0 mor-erik (mevcut)  1 mavi  2 altın  3 yeşil  4 kırmızı  5 mor  6 antrasit  7 gri

Çalışma şekli
  1. v9/*.css içindeki marka renkleri (erik/pembe ailesi) `var(--p-<hex>,#hex)` biçimine çevrilir; öntanımlı değer
     eski rengin kendisidir, yani tema dosyası yüklenmezse sayfa eskisi gibi görünür.
  2. v9/renk.css her tema için bu değişkenlerin karşılığını içerir (eski rengin açıklığına göre tema rampasından seçilir).
  3. Kök klasördeki her sayfanın <head> başına küçük bir betik konur: günün temasını seçer, öntanımlı tema dışındaysa
     renk.css'i yükler. `?renk=mavi` ile o temayı sabitler, `?renk=oto` günlük döngüye döner.

Yeni CSS/sayfa eklenince bu betiği yeniden çalıştırın (tekrar çalıştırmak güvenlidir).
  python3 tools/renk_uret.py            yazar
  python3 tools/renk_uret.py --kontrol  yazmaz; güncel değilse 1 ile çıkar
"""
import colorsys
import glob
import hashlib
import os
import re
import sys

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(KOK, "site")

SIRA = ["erik", "mavi", "altin", "yesil", "kirmizi", "mor", "antrasit", "gri"]       # günlük döngü sırası ("" = mevcut tema)
# Tema rampası: [en koyu zemin, ana renk, koyu zemin üstünde açık vurgu, kenarlık tonu, çok açık zemin] + vurgu (x)
TEMALAR = {
    "mavi":     {"ad": "Mavi",     "r": ["#001F3F", "#0047AB", "#66CCFF", "#CFE5FA", "#EAF3FD"], "x": "#0066CC"},
    "altin":    {"ad": "Altın",    "r": ["#2B2200", "#8A6D0A", "#FFD700", "#FBEDB0", "#FFF8DC"], "x": "#9A6B00"},
    "yesil":    {"ad": "Yeşil",    "r": ["#12372A", "#3A6D5A", "#A5E6CC", "#D0F4E0", "#E8F9F0"], "x": "#1F7A55"},
    "kirmizi":  {"ad": "Kırmızı",  "r": ["#3D0000", "#B80000", "#FF9999", "#FFD6D6", "#FFEDED"], "x": "#990000"},
    "mor":      {"ad": "Mor",      "r": ["#2E0057", "#7B2FD0", "#C77DF3", "#E6C7F2", "#F4E6FA"], "x": "#8A22C9"},
    "antrasit": {"ad": "Antrasit", "r": ["#111111", "#444444", "#CCCCCC", "#E2E2E2", "#F1F1F1"], "x": "#222222"},
    "gri":      {"ad": "Gri",      "r": ["#333333", "#666666", "#DDDDDD", "#EBEBEB", "#F6F6F6"], "x": "#444444"},
}
# Mevcut (erik) tema rampası; renkler bu noktalara göre ölçeklenir
ERIK = ["#2E1A2E", "#7D4A78", "#E3A6D8", "#E3CDE2", "#F2E4F3"]
ERIK_X = "#B8264F"
VURGU = {"b8264f", "b82a52", "b0244b", "9a3149", "8c1f44"}          # erik temadaki kırmızımsı vurgular (etiket/uyarı)


def rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def hexs(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(x))) for x in c)


def acik(c):
    r, g, b = [x / 255 for x in c]
    return colorsys.rgb_to_hls(r, g, b)[1]


def karis(a, b, t):
    return [a[i] + (b[i] - a[i]) * t for i in range(3)]


def rampa(liste):
    """Koyu→açık sıralı (açıklık, renk) noktaları; uçlara çok koyu ve beyaz eklenir."""
    kal = [rgb(x) for x in liste]
    pts = [(acik(karis(kal[0], [0, 0, 0], .55)), karis(kal[0], [0, 0, 0], .55))]
    pts += [(acik(c), c) for c in kal]
    pts += [(1.0, [255, 255, 255])]
    return pts


def eslestir(orijinal, tema):
    """Orijinal (erik ailesi) rengin tema karşılığı: aynı açıklıktaki konumdan seçilir."""
    o = rgb(orijinal)
    L = acik(o)
    po, pt = rampa(ERIK), rampa(TEMALAR[tema]["r"])
    if L <= po[0][0]:
        return hexs(pt[0][1])
    for i in range(len(po) - 1):
        if po[i][0] <= L <= po[i + 1][0]:
            t = (L - po[i][0]) / max(1e-6, po[i + 1][0] - po[i][0])
            return hexs(karis(pt[i][1], pt[i + 1][1], t))
    return hexs(pt[-1][1])


def vurgu_esle(orijinal, tema):
    """Kırmızımsı vurgu renkleri: temanın vurgu rengi, koyu/açık oranı korunarak."""
    x = rgb(TEMALAR[tema]["x"])
    o = rgb(orijinal)
    oran = acik(o) / acik(rgb(ERIK_X))
    return hexs(karis(x, [0, 0, 0], max(0, 1 - oran) * .7) if oran < 1 else karis(x, [255, 255, 255], min(.5, (oran - 1) * .5)))


def marka_mi(h):
    """Erik/pembe ailesi mi? (ton 265-325°, doygunluk 0.12-0.60)"""
    if h in VURGU:
        return "vurgu"
    r, g, b = [x / 255 for x in rgb(h)]
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    hh *= 360
    if 265 <= hh <= 325 and 0.12 <= s <= 0.60 and l > 0.04:
        return "erik"
    if 325 < hh <= 355 and l >= 0.86 and s >= 0.4:          # pembe açık zeminler (kampanya bandı vb.)
        return "erik"
    return ""


# --------------------------------------------------------------------------- CSS dönüşümü
_TOKEN = re.compile(r"""url\((?:[^()"']|"[^"]*"|'[^']*')*\)          # url(...) içine dokunma
                      |var\(--[pr]-[0-9a-f]{6},[^)]*\)                # zaten dönüştürülmüş
                      |\#([0-9a-fA-F]{6})\b
                      |rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*(?:,\s*([\d.]+%?)\s*)?\)""", re.X)


def css_donustur(metin, kullanilan):
    def f(m):
        if m.group(0).startswith(("url(", "var(")):
            return m.group(0)
        if m.group(1):
            h = m.group(1).lower()
            if not marka_mi(h):
                return m.group(0)
            kullanilan["p"].add(h)
            return "var(--p-%s,#%s)" % (h, h)
        r, g, b = int(m.group(2)), int(m.group(3)), int(m.group(4))
        if max(r, g, b) > 255:
            return m.group(0)
        h = "%02x%02x%02x" % (r, g, b)
        if not marka_mi(h) or h == "ffffff":
            return m.group(0)
        kullanilan["r"].add(h)
        a = m.group(5)
        return "rgb(var(--r-%s,%d %d %d)%s)" % (h, r, g, b, (" / " + a) if a else "")
    return _TOKEN.sub(f, metin)


def css_dosyalari():
    return [f for f in sorted(glob.glob(os.path.join(SITE, "v9", "*.css"))) if not f.endswith("renk.css")]


def donusmus_css():
    """{dosya: (eski, yeni)} — dönüşüm bellekte yapılır."""
    cikti = {}
    for f in css_dosyalari():
        t = open(f, encoding="utf-8", errors="ignore").read()
        cikti[f] = (t, css_donustur(t, {"p": set(), "r": set()}))
    return cikti


def tema_css(donusmus):
    p, r = set(), set()
    for _, y in donusmus.values():
        p |= set(re.findall(r"var\(--p-([0-9a-f]{6}),", y))
        r |= set(re.findall(r"var\(--r-([0-9a-f]{6}),", y))
    p, r = sorted(p), sorted(r)
    cikti = ["/* OnlineKaydet günlük renk temaları: tools/renk_uret.py üretir, elle düzenlemeyin. */"]
    for ad in SIRA[1:]:
        satir = []
        for h in p:
            satir.append("--p-%s:%s" % (h, vurgu_esle(h, ad) if marka_mi(h) == "vurgu" else eslestir(h, ad)))
        for h in r:
            c = vurgu_esle(h, ad) if marka_mi(h) == "vurgu" else eslestir(h, ad)
            satir.append("--r-%s:%d %d %d" % ((h,) + tuple(rgb(c))))
        cikti.append('html[data-renk="%s"]{%s}' % (ad, ";".join(satir)))
    return "\n".join(cikti) + "\n", len(p), len(r)


# --------------------------------------------------------------------------- sayfa betiği
def betik(surum):
    liste = ",".join('"%s"' % x for x in SIRA)
    return ('<script>/*renk*/(function(){var L=[%s],r="",s=null,q;try{s=localStorage}catch(e){}'
            'try{q=location.search.match(/[?&]renk=([a-z]+)/);if(q&&s){q[1]=="oto"?s.removeItem("ok_renk"):L.indexOf(q[1])>-1&&s.setItem("ok_renk",q[1])}'
            'if(s)r=s.getItem("ok_renk")||""}catch(e){}'
            'if(!r||L.indexOf(r)<0)r=L[Math.floor((Date.now()+108e5)/864e5)%%%d];'
            'if(r!="erik"){document.documentElement.setAttribute("data-renk",r);document.write(\'<link rel="stylesheet" href="/v9/renk.css?v=%s">\')}})()</script>'
            % (liste, len(SIRA), surum))


_BETIK = re.compile(r"<script>/\*renk\*/.*?</script>", re.S)


def sayfalar():
    return [f for f in sorted(glob.glob(os.path.join(SITE, "*.html")))]


def calistir(yalniz_kontrol=False):
    degisen = []
    dm = donusmus_css()
    for f, (eski, y) in dm.items():
        if y != eski:
            degisen.append(os.path.relpath(f, KOK))
            if not yalniz_kontrol:
                open(f, "w", encoding="utf-8").write(y)
    tcss, np_, nr_ = tema_css(dm)
    yol = os.path.join(SITE, "v9", "renk.css")
    mevcut = open(yol, encoding="utf-8").read() if os.path.isfile(yol) else ""
    if mevcut != tcss:
        degisen.append("site/v9/renk.css")
        if not yalniz_kontrol:
            open(yol, "w", encoding="utf-8").write(tcss)
    yeni = betik(hashlib.sha1(tcss.encode()).hexdigest()[:6])
    for f in sayfalar():
        t = open(f, encoding="utf-8", errors="ignore").read()
        if _BETIK.search(t):
            y = _BETIK.sub(lambda m: yeni, t, count=1)
        else:
            y, n = re.subn(r"(<head[^>]*>)", lambda m: m.group(1) + yeni, t, count=1, flags=re.I)
            if not n:
                continue
        if y != t:
            degisen.append(os.path.relpath(f, KOK))
            if not yalniz_kontrol:
                open(f, "w", encoding="utf-8").write(y)
    return degisen, np_, nr_


if __name__ == "__main__":
    kontrol = "--kontrol" in sys.argv
    d, np_, nr_ = calistir(kontrol)
    print("Marka renk değişkeni: %d (rgb: %d) · değişen dosya: %d" % (np_, nr_, len(d)))
    if kontrol and d:
        print("Güncel değil:", ", ".join(d[:8]), "…" if len(d) > 8 else "")
    sys.exit(1 if (kontrol and d) else 0)
