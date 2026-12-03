#!/usr/bin/env python3
"""OnlineKaydet site haritalarını üretir.

Üretilenler (site/ içine):
  sitemap.xml          -> sitemap index (alt haritaları listeler; Search Console'a yalnızca bu gönderilir)
  sitemap-sayfalar.xml -> ana sayfalar, araçlar, fiyat/özellik sayfaları
  sitemap-sektor.xml   -> sektör ve sektör-ürün sayfaları
  sitemap-blog.xml     -> blog yazıları
  sitemap-bilgi.xml    -> bilgi bankası / yardım sayfaları
  sitemap-tema.xml     -> tema sayfaları
  sitemap-gorsel.xml   -> sayfalardaki içerik görselleri (image uzantısı)
  sitemap-video.xml    -> JSON-LD VideoObject içeren sayfalar (video uzantısı)

Kurallar:
  * Yalnızca kök klasördeki .html dosyaları; noindex, başka adrese canonical, yönlendirme (refresh) ve
    robots.txt'te yasaklı olanlar dışarıda kalır. Yeni sayfa kendiliğinden eklenir.
  * lastmod = sayfanın içeriğinin GERÇEK son değişim günü. Etiket kodu (GTM), önbellek sürümü (?v=..) gibi
    içerik olmayan değişiklikler tarihi oynatmaz. Durum tools/sitemap-durum.json içinde tutulur; ilk kez
    görülen sayfanın tarihi git geçmişinden hesaplanır.
  * Kök altında en/ klasöründe aynı adlı sayfa varsa hreflang (tr / en / x-default) karşılıklı eklenir.

Kullanım:  python3 tools/sitemap_uret.py            (yazar)
           python3 tools/sitemap_uret.py --kontrol  (yazmaz; güncel değilse 1 ile çıkar)
"""
import datetime
import glob
import hashlib
import html
import json
import os
import re
import subprocess
import sys

KOK_DEPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(KOK_DEPO, "site")
DURUM = os.path.join(KOK_DEPO, "tools", "sitemap-durum.json")
ALAN = "https://onlinekaydet.com"
GRUPLAR = ("sayfalar", "sektor", "blog", "bilgi", "tema")
GORSEL_HARIC = re.compile(r"/(logo|ico|icon|flag|sprite)/|favicon|apple-touch|icon-\d|logo-mark|/fonts/", re.I)
GORSEL_UZANTI = (".webp", ".jpg", ".jpeg", ".png", ".gif", ".avif")
GORSEL_SINIR = 30


# ---------------------------------------------------------------- yardımcılar
def _oku(yol):
    with open(yol, encoding="utf-8", errors="ignore") as f:
        return f.read()


def kacis(s):
    return html.escape(s, quote=False)


def url_of(ad):
    """Dosya adından (kök göreli) kanonik adres."""
    if ad == "index.html":
        return ALAN + "/"
    return "%s/%s" % (ALAN, ad)


def grup_of(ad):
    if ad.startswith("blog-"):
        return "blog"
    if ad.startswith("bilgi-") or ad in ("sss.html", "sozluk.html", "hata-kodlari.html", "bilgi-bankasi.html"):
        return "bilgi"
    if ad.startswith(("tema-", "temalar", "yeni-temalar")):
        return "tema"
    if (ad.startswith("sektor-") or ad == "tum-sektorler.html" or
            re.search(r"-(web-sitesi|muhasebe-programi|randevu-programi|musteri-takip-programi|servis-takip-programi|kayit-takip-programi)\.html$", ad)):
        return "sektor"
    return "sayfalar"


def robots_yasak(robots_metni):
    """User-agent: * altındaki Disallow yolları."""
    yollar, genel = [], False
    for sat in robots_metni.splitlines():
        sat = sat.split("#")[0].strip()
        if not sat:
            continue
        k, _, v = sat.partition(":")
        k, v = k.strip().lower(), v.strip()
        if k == "user-agent":
            genel = v == "*"
        elif k == "disallow" and genel and v:
            yollar.append(v)
    return yollar


def dizinlenebilir(ad, icerik, yasak, alan=ALAN):
    """(True, '') ya da (False, neden)."""
    yol = "/" + ad
    if any(yol.startswith(y) for y in yasak):
        return False, "robots.txt yasak"
    for m in re.finditer(r"<meta\b[^>]*>", icerik[:60000], re.I):
        etiket = m.group(0)
        if re.search(r'name=["\']robots["\']', etiket, re.I) and re.search(r"noindex", etiket, re.I):
            return False, "noindex"
        if re.search(r'http-equiv=["\']refresh["\']', etiket, re.I):
            return False, "yönlendirme"
    c = re.search(r'<link\b[^>]*rel=["\']canonical["\'][^>]*>', icerik[:60000], re.I)
    if c:
        h = re.search(r'href=["\']([^"\']*)["\']', c.group(0))
        if h and h.group(1).rstrip("/") != url_of(ad).rstrip("/") and h.group(1) not in (alan + "/index.html",):
            # ana sayfa için canonical "/" ya da "/index.html" olabilir
            if not (ad == "index.html" and h.group(1).rstrip("/") == alan):
                return False, "canonical başka adrese"
    return True, ""


_GTM = re.compile(r'<script[^>]*googletagmanager\.com/gtm\.js[^>]*>\s*</script>', re.I)
_STUB = re.compile(r"<script>\s*window\.dataLayer\s*=\s*window\.dataLayer\s*\|\|\s*\[\];.*?</script>", re.I | re.S)
_SURUM = re.compile(r"\?v=[A-Za-z0-9._-]+")


def normal_ozet(icerik):
    """İçerik olmayan değişiklikleri (etiket kodu, önbellek sürümü, boşluk) çıkarıp özet alır."""
    t = _GTM.sub("", icerik)
    t = _STUB.sub("", t)
    t = re.sub(r"<script>/\*renk\*/.*?</script>", "", t, flags=re.S)
    t = _SURUM.sub("", t)
    t = re.sub(r"\s+", " ", t)
    return hashlib.sha1(t.encode("utf-8")).hexdigest()[:12]


def git_ilk_tarih(ad, ozet, bugun):
    """Sayfanın şu anki içeriğinin (normalize) git geçmişindeki ilk görüldüğü gün."""
    yol = "site/" + ad
    try:
        cikti = subprocess.run(["git", "log", "-n", "60", "--format=%H %cs", "--", yol], cwd=KOK_DEPO,
                               capture_output=True, text=True, timeout=60).stdout.split("\n")
        durum = subprocess.run(["git", "status", "--porcelain", "--", yol], cwd=KOK_DEPO,
                               capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:                                   # noqa: BLE001
        return bugun
    kayitlar = [s.split() for s in cikti if s.strip()]
    if not kayitlar:
        return bugun
    en_eski_esit = None
    if durum:                                           # çalışma ağacı HEAD'den farklı: önce HEAD ile kıyasla
        head = subprocess.run(["git", "show", "HEAD:" + yol], cwd=KOK_DEPO, capture_output=True, text=True).stdout
        if normal_ozet(head) != ozet:
            return bugun
    for sha, tarih in kayitlar:
        r = subprocess.run(["git", "show", "%s:%s" % (sha, yol)], cwd=KOK_DEPO, capture_output=True)
        if r.returncode != 0:
            break
        if normal_ozet(r.stdout.decode("utf-8", "ignore")) == ozet:
            en_eski_esit = tarih
        else:
            break
    return en_eski_esit or bugun


def gorselleri_bul(icerik, site_kok):
    """Sayfadaki içerik görselleri: [mutlak adres]."""
    bulunan = []
    ham = re.findall(r'<img\b[^>]*?\ssrc=["\']([^"\']+)["\']', icerik, re.I)
    ham += re.findall(r'<meta\b[^>]*property=["\']og:image["\'][^>]*content=["\']([^"\']+)["\']', icerik, re.I)
    for s in ham:
        s = html.unescape(s).split("#")[0].split("?")[0].strip()
        if s.startswith(ALAN):
            s = s[len(ALAN):]
        if not s.startswith("/") or s.startswith("//"):
            continue
        if not s.lower().endswith(GORSEL_UZANTI) or GORSEL_HARIC.search(s):
            continue
        if not os.path.isfile(os.path.join(site_kok, s.lstrip("/"))):
            continue
        a = ALAN + s
        if a not in bulunan:
            bulunan.append(a)
    return bulunan[:GORSEL_SINIR]


def sure_saniye(iso):
    m = re.match(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$", iso or "")
    if not m or not any(m.groups()):
        return None
    h, mi, s = (int(x or 0) for x in m.groups())
    return h * 3600 + mi * 60 + s


def videolari_bul(icerik):
    """JSON-LD VideoObject kayıtları (gerekli alanları tam olanlar)."""
    sonuc = []

    def gez(o):
        if isinstance(o, list):
            for x in o:
                gez(x)
        elif isinstance(o, dict):
            t = o.get("@type")
            if t == "VideoObject" or (isinstance(t, list) and "VideoObject" in t):
                sonuc.append(o)
            for v in o.values():
                if isinstance(v, (list, dict)):
                    gez(v)

    for m in re.finditer(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', icerik, re.I | re.S):
        try:
            gez(json.loads(m.group(1)))
        except ValueError:
            continue
    cikti = []
    for v in sonuc:
        icerik_url, kucuk, ad, acik = v.get("contentUrl"), v.get("thumbnailUrl"), v.get("name"), v.get("description")
        if isinstance(kucuk, list):
            kucuk = kucuk[0] if kucuk else None
        if icerik_url and kucuk and ad and acik:
            cikti.append({"icerik": icerik_url, "kucuk": kucuk, "ad": ad, "acik": acik,
                          "tarih": v.get("uploadDate") or "", "sure": sure_saniye(v.get("duration"))})
    return cikti


# ---------------------------------------------------------------- üretim
def _sayfa_listesi(site_kok):
    """[(ad, dosya yolu)] kök .html dosyaları + en/ klasörü."""
    liste = [(os.path.basename(f), f) for f in sorted(glob.glob(os.path.join(site_kok, "*.html")))]
    for f in sorted(glob.glob(os.path.join(site_kok, "en", "*.html"))):
        liste.append(("en/" + os.path.basename(f), f))
    return liste


def uret(site_kok=SITE, durum=None, bugun=None, ilk_tarih=git_ilk_tarih):
    """Dosya içeriklerini üretir. (dosyalar{ad: xml}, yeni_durum, rapor) döndürür."""
    bugun = bugun or os.environ.get("SITEMAP_BUGUN") or datetime.date.today().isoformat()
    durum = durum or {"v": 1, "sayfalar": {}}
    eski = durum.get("sayfalar", {})
    robots = _oku(os.path.join(site_kok, "robots.txt")) if os.path.isfile(os.path.join(site_kok, "robots.txt")) else ""
    yasak = robots_yasak(robots)
    yeni, rapor = {}, {"disarida": {}, "toplam": 0}
    kayit = {}          # ad -> dict(url, tarih, grup, gorseller, videolar)
    for ad, yol in _sayfa_listesi(site_kok):
        icerik = _oku(yol)
        tr_ad = ad
        ok, neden = dizinlenebilir(ad if not ad.startswith("en/") else ad[3:], icerik, yasak)
        if ad.startswith("en/"):                       # en/ sayfası: yasaklı yol kontrolü /en/.. üzerinden
            ok = ok and not any(("/" + ad).startswith(y) for y in yasak)
        if not ok:
            rapor["disarida"][ad] = neden or "robots.txt yasak"
            continue
        ozet = normal_ozet(icerik)
        eskiK = eski.get(ad)
        if eskiK and eskiK.get("h") == ozet:
            tarih = eskiK["d"]
        elif eskiK:
            tarih = bugun
        else:
            tarih = ilk_tarih(ad, ozet, bugun)
        yeni[ad] = {"h": ozet, "d": tarih}
        adr = url_of(ad) if not ad.startswith("en/") else "%s/%s" % (ALAN, ad)
        kayit[ad] = {"url": adr, "tarih": tarih, "grup": grup_of(tr_ad[3:] if ad.startswith("en/") else tr_ad),
                     "gorseller": gorselleri_bul(icerik, site_kok), "videolar": videolari_bul(icerik)}
    rapor["toplam"] = len(kayit)

    # hreflang eşleşmeleri
    alternatif = {}
    for ad in kayit:
        if ad.startswith("en/") and ad[3:] in kayit:
            alternatif[ad[3:]] = ad
            alternatif[ad] = ad[3:]

    def sirala(ad):
        return (0, "") if ad == "index.html" else (1, ad)

    dosyalar = {}
    ns = 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'

    def urlset(gövde, ek=""):
        return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset %s%s>\n%s</urlset>\n' % (ns, ek, gövde)

    alt_ns = ' xmlns:xhtml="http://www.w3.org/1999/xhtml"'
    for g in GRUPLAR:
        adlar = sorted((a for a, k in kayit.items() if k["grup"] == g), key=sirala)
        if not adlar:
            continue
        satirlar, hl = [], False
        for ad in adlar:
            k = kayit[ad]
            s = "<url><loc>%s</loc><lastmod>%s</lastmod>" % (kacis(k["url"]), k["tarih"])
            if ad in alternatif:
                hl = True
                tr, en = (ad, alternatif[ad]) if not ad.startswith("en/") else (alternatif[ad], ad)
                s += '<xhtml:link rel="alternate" hreflang="tr" href="%s"/>' % kacis(kayit[tr]["url"])
                s += '<xhtml:link rel="alternate" hreflang="en" href="%s"/>' % kacis(kayit[en]["url"])
                s += '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % kacis(kayit[tr]["url"])
            satirlar.append(s + "</url>\n")
        dosyalar["sitemap-%s.xml" % g] = urlset("".join(satirlar), alt_ns if hl else "")

    gorselli = [ad for ad in sorted(kayit, key=sirala) if kayit[ad]["gorseller"]]
    if gorselli:
        satirlar = []
        for ad in gorselli:
            k = kayit[ad]
            satirlar.append("<url><loc>%s</loc><lastmod>%s</lastmod>%s</url>\n" % (
                kacis(k["url"]), k["tarih"], "".join("<image:image><image:loc>%s</image:loc></image:image>" % kacis(u) for u in k["gorseller"])))
        dosyalar["sitemap-gorsel.xml"] = urlset("".join(satirlar), ' xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"')

    videolu = [ad for ad in sorted(kayit, key=sirala) if kayit[ad]["videolar"]]
    if videolu:
        satirlar = []
        for ad in videolu:
            k = kayit[ad]
            vs = ""
            for v in k["videolar"]:
                vs += "<video:video><video:thumbnail_loc>%s</video:thumbnail_loc><video:title>%s</video:title><video:description>%s</video:description><video:content_loc>%s</video:content_loc>" % (
                    kacis(v["kucuk"]), kacis(v["ad"]), kacis(v["acik"]), kacis(v["icerik"]))
                if v["sure"]:
                    vs += "<video:duration>%d</video:duration>" % v["sure"]
                if v["tarih"]:
                    vs += "<video:publication_date>%s</video:publication_date>" % kacis(v["tarih"])
                vs += "</video:video>"
            satirlar.append("<url><loc>%s</loc><lastmod>%s</lastmod>%s</url>\n" % (kacis(k["url"]), k["tarih"], vs))
        dosyalar["sitemap-video.xml"] = urlset("".join(satirlar), ' xmlns:video="http://www.google.com/schemas/sitemap-video/1.1"')

    # index
    cocuklar = []
    for ad in sorted(dosyalar):
        if ad == "sitemap.xml":
            continue
        grup = ad[len("sitemap-"):-4]
        if grup in GRUPLAR:
            son = max(k["tarih"] for k in kayit.values() if k["grup"] == grup)
        elif grup == "gorsel":
            son = max(kayit[a]["tarih"] for a in gorselli)
        else:
            son = max(kayit[a]["tarih"] for a in videolu)
        cocuklar.append((ad, son))
    sirali = sorted(cocuklar, key=lambda c: (0 if c[0] == "sitemap-sayfalar.xml" else 1, c[0]))
    dosyalar["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex %s>\n%s</sitemapindex>\n' % (
        ns, "".join("<sitemap><loc>%s/%s</loc><lastmod>%s</lastmod></sitemap>\n" % (ALAN, ad, t) for ad, t in sirali)))
    rapor["gruplar"] = {g: sum(1 for k in kayit.values() if k["grup"] == g) for g in GRUPLAR}
    rapor["gorselli_sayfa"] = len(gorselli)
    rapor["videolu_sayfa"] = len(videolu)
    return dosyalar, {"v": 1, "sayfalar": yeni}, rapor


def yaz(site_kok=SITE, durum_yolu=DURUM, bugun=None, yalniz_kontrol=False):
    durum = None
    if os.path.isfile(durum_yolu):
        durum = json.loads(_oku(durum_yolu))
    dosyalar, yeni, rapor = uret(site_kok, durum, bugun)
    yeni_json = json.dumps(yeni, ensure_ascii=False, sort_keys=True, indent=0) + "\n"
    degisen = []
    mevcut = {os.path.basename(f) for f in glob.glob(os.path.join(site_kok, "sitemap*.xml"))}
    for ad, icerik in dosyalar.items():
        yol = os.path.join(site_kok, ad)
        if not os.path.isfile(yol) or _oku(yol) != icerik:
            degisen.append(ad)
            if not yalniz_kontrol:
                with open(yol, "w", encoding="utf-8") as f:
                    f.write(icerik)
    for ad in sorted(mevcut - set(dosyalar)):           # artık üretilmeyen eski harita
        degisen.append("-" + ad)
        if not yalniz_kontrol:
            os.remove(os.path.join(site_kok, ad))
    if not os.path.isfile(durum_yolu) or _oku(durum_yolu) != yeni_json:
        degisen.append(os.path.basename(durum_yolu))
        if not yalniz_kontrol:
            os.makedirs(os.path.dirname(durum_yolu), exist_ok=True)
            with open(durum_yolu, "w", encoding="utf-8") as f:
                f.write(yeni_json)
    return degisen, rapor


if __name__ == "__main__":
    kontrol = "--kontrol" in sys.argv
    degisen, rapor = yaz(yalniz_kontrol=kontrol)
    print("Sayfa: %d  |  gruplar: %s  |  görselli: %d  |  videolu: %d  |  dışarıda: %d" % (
        rapor["toplam"], rapor["gruplar"], rapor["gorselli_sayfa"], rapor["videolu_sayfa"], len(rapor["disarida"])))
    if degisen:
        print(("Güncel değil: " if kontrol else "Yazıldı: ") + ", ".join(degisen))
    sys.exit(1 if (kontrol and degisen) else 0)
