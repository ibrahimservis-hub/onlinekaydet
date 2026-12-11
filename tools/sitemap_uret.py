#!/usr/bin/env python3
"""OnlineKaydet site haritalarını üretir.

Üretilenler (site/ içine):
  sitemap.xml          -> sitemap index (alt haritaları listeler; Search Console'a yalnızca bu gönderilir)
  sitemap-sayfalar.xml -> ana sayfalar, araçlar, fiyat/özellik sayfaları
  sitemap-sektor.xml   -> sektör ve sektör-ürün sayfaları
  sitemap-blog.xml     -> blog yazıları
  sitemap-bilgi.xml    -> bilgi bankası / yardım sayfaları
  sitemap-tema.xml     -> tema sayfaları

Kurallar:
  * Yalnızca kök klasördeki .html dosyaları; noindex, başka adrese canonical, yönlendirme (refresh) ve
    robots.txt'te yasaklı olanlar dışarıda kalır. Yeni sayfa kendiliğinden eklenir.
  * Şablondan üretilen sektör varyant sayfaları (<sektör>-web-sitesi, -muhasebe-programi, -randevu-programi,
    -musteri-takip-programi, -servis-takip-programi, -kayit-takip-programi) haritaya girmez: sayfa silinmez,
    noindex de olmaz, sektör sayfasındaki bağlantıyla erişilir. İçeriği sektöre özel zenginleştirilen varyant
    sayfaya <!--sitemap:dahil--> işareti konursa haritaya geri girer.
  * Görseller ayrı bir haritada sayfaları tekrar listelemez; sayfanın kendi kaydına <image:image> olarak eklenir.
    Yalnızca o sayfaya özgü görseller girer (en fazla GORSEL_SAYFA_SINIR sayfada geçen). Logo, paylaşım kartı
    (og-kart) ve her sayfada tekrar eden panel ekran görüntüleri girmez. Video da sayfanın kendi kaydına eklenir.
  * lastmod = sayfanın içeriğinin GERÇEK son değişim günü. Yalnızca ana içerik metni (başlık, açıklama ve
    <main> içindeki görünen metin; üst şerit, menü, mobil alt çubuk, alt bilgi, betik ve stil hariç) değişince tarih ilerler. Etiket kodu, önbellek
    sürümü, renk/stil ya da site geneli menü değişiklikleri tarihi oynatmaz. Durum tools/sitemap-durum.json
    içinde tutulur; ilk kez görülen sayfanın tarihi tam git geçmişinden hesaplanır (sığ klonda uyarı verir).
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
GORSEL_HARIC = re.compile(r"/(logo|ico|icon|flag|sprite)/|favicon|apple-touch|icon-\d|logo-mark|/fonts/|/logo[-_.]|/og-kart|/og[-_]", re.I)
GORSEL_UZANTI = (".webp", ".jpg", ".jpeg", ".png", ".gif", ".avif")
GORSEL_SINIR = 30
GORSEL_SAYFA_SINIR = 3          # bundan çok sayfada geçen görsel site geneli sayılır, haritaya girmez
DURUM_SURUM = 2
SABLON_VARYANT = re.compile(r"-(web-sitesi|muhasebe-programi|randevu-programi|musteri-takip-programi|servis-takip-programi|kayit-takip-programi)\.html$")
SITEMAP_DAHIL = "<!--sitemap:dahil-->"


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


_GIZLE = re.compile(r"(?is)<(script|style|svg|noscript|template|header|nav|footer|aside|dialog)\b.*?</\1\s*>")
_YORUM = re.compile(r"(?s)<!--.*?-->")
_ETIKET = re.compile(r"(?s)<[^>]+>")


def ana_metin(icerik):
    """Sayfanın anlamlı içeriği: başlık + açıklama + görünen ana metin (menü, alt bilgi, betik, stil hariç)."""
    bas = re.search(r"(?is)<title[^>]*>(.*?)</title>", icerik)
    acik = re.search(r'(?is)<meta\b[^>]*name=["\']description["\'][^>]*content=["\']([^"\']*)["\']', icerik)
    govde = re.search(r"(?is)<main\b[^>]*>(.*)</main>", icerik) or re.search(r"(?is)<body\b[^>]*>(.*)</body>", icerik)
    t = govde.group(1) if govde else icerik         # <main> varsa yalnız o: üst şerit, mobil alt çubuk, menü dışarıda
    t = _YORUM.sub(" ", t)
    t = _GIZLE.sub(" ", t)
    t = _ETIKET.sub(" ", t)
    parca = [bas.group(1) if bas else "", acik.group(1) if acik else "", t]
    return re.sub(r"\s+", " ", html.unescape(" | ".join(parca))).strip()


def normal_ozet(icerik):
    """Yalnızca anlamlı içerikten özet: etiket kodu, önbellek sürümü, stil, menü/alt bilgi değişikliği özeti değiştirmez."""
    return hashlib.sha1(ana_metin(icerik).encode("utf-8")).hexdigest()[:12]


class _Git:
    """git cat-file --batch ile hızlı geçmiş okuma."""
    def __init__(self):
        self.p = subprocess.Popen(["git", "cat-file", "--batch"], cwd=KOK_DEPO, stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def oku(self, nesne):
        self.p.stdin.write((nesne + "\n").encode("utf-8"))
        self.p.stdin.flush()
        bas = self.p.stdout.readline().decode("utf-8", "ignore").split()
        if len(bas) < 3 or bas[1] == "missing":
            return None
        n = int(bas[2])
        veri = self.p.stdout.read(n)
        self.p.stdout.read(1)
        return veri.decode("utf-8", "ignore")


_GIT = {}


def _git():
    if "g" not in _GIT:
        _GIT["g"] = _Git()
    return _GIT["g"]


def sig_klon():
    try:
        return subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=KOK_DEPO, capture_output=True,
                              text=True, timeout=30).stdout.strip() == "true"
    except Exception:                                   # noqa: BLE001
        return False


def git_ilk_tarih(ad, ozet, bugun):
    """Sayfanın şu anki içeriğinin (anlamlı metin) git geçmişinde kesintisiz aynı kaldığı ilk gün."""
    yol = "site/" + ad
    try:
        cikti = subprocess.run(["git", "log", "--format=%H %cs", "--", yol], cwd=KOK_DEPO,
                               capture_output=True, text=True, timeout=120).stdout.split("\n")
        durum = subprocess.run(["git", "status", "--porcelain", "--", yol], cwd=KOK_DEPO,
                               capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:                                   # noqa: BLE001
        return bugun
    kayitlar = [s.split() for s in cikti if s.strip()]
    if not kayitlar:
        return bugun
    g = _git()
    if durum:                                           # çalışma ağacı HEAD'den farklı: önce HEAD ile kıyasla
        head = g.oku("HEAD:" + yol)
        if head is None or normal_ozet(head) != ozet:
            return bugun
    en_eski_esit = None
    for sha, tarih in kayitlar:
        icerik = g.oku("%s:%s" % (sha, yol))
        if icerik is None:
            break
        if normal_ozet(icerik) == ozet:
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
    durum = durum or {"v": DURUM_SURUM, "sayfalar": {}}
    eski = durum.get("sayfalar", {}) if durum.get("v") == DURUM_SURUM else {}   # eski özet biçimi: tarihler geçmişten yeniden
    robots = _oku(os.path.join(site_kok, "robots.txt")) if os.path.isfile(os.path.join(site_kok, "robots.txt")) else ""
    yasak = robots_yasak(robots)
    yeni, rapor = {}, {"disarida": {}, "toplam": 0}
    kayit = {}          # ad -> dict(url, tarih, grup, gorseller, videolar)
    sayac = {}          # görsel -> kaç sayfada geçtiği
    for ad, yol in _sayfa_listesi(site_kok):
        icerik = _oku(yol)
        tr_ad = ad
        ok, neden = dizinlenebilir(ad if not ad.startswith("en/") else ad[3:], icerik, yasak)
        if ad.startswith("en/"):                       # en/ sayfası: yasaklı yol kontrolü /en/.. üzerinden
            ok = ok and not any(("/" + ad).startswith(y) for y in yasak)
        for u in gorselleri_bul(icerik, site_kok):      # site geneli tekrar sayımı tüm sayfalar üzerinden
            sayac[u] = sayac.get(u, 0) + 1
        if ok and SABLON_VARYANT.search(ad) and SITEMAP_DAHIL not in icerik:
            ok, neden = False, "şablon varyant (sektör sayfasından bağlantılı)"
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

    # site geneli görseller (logo, paylaşım kartı, her sayfada tekrar eden ekran görüntüleri) çıkarılır
    for k in kayit.values():
        k["gorseller"] = [u for u in k["gorseller"] if sayac[u] <= GORSEL_SAYFA_SINIR]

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

    def gorsel_xml(k):
        return "".join("<image:image><image:loc>%s</image:loc></image:image>" % kacis(u) for u in k["gorseller"])

    def video_xml(k):
        vs = ""
        for v in k["videolar"]:
            vs += "<video:video><video:thumbnail_loc>%s</video:thumbnail_loc><video:title>%s</video:title><video:description>%s</video:description><video:content_loc>%s</video:content_loc>" % (
                kacis(v["kucuk"]), kacis(v["ad"]), kacis(v["acik"]), kacis(v["icerik"]))
            if v["sure"]:
                vs += "<video:duration>%d</video:duration>" % v["sure"]
            if v["tarih"]:
                vs += "<video:publication_date>%s</video:publication_date>" % kacis(v["tarih"])
            vs += "</video:video>"
        return vs

    for g in GRUPLAR:
        adlar = sorted((a for a, k in kayit.items() if k["grup"] == g), key=sirala)
        if not adlar:
            continue
        satirlar, hl, gr, vd = [], False, False, False
        for ad in adlar:
            k = kayit[ad]
            s = "<url><loc>%s</loc><lastmod>%s</lastmod>" % (kacis(k["url"]), k["tarih"])
            if ad in alternatif:
                hl = True
                tr, en = (ad, alternatif[ad]) if not ad.startswith("en/") else (alternatif[ad], ad)
                s += '<xhtml:link rel="alternate" hreflang="tr" href="%s"/>' % kacis(kayit[tr]["url"])
                s += '<xhtml:link rel="alternate" hreflang="en" href="%s"/>' % kacis(kayit[en]["url"])
                s += '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % kacis(kayit[tr]["url"])
            if k["gorseller"]:
                gr = True
                s += gorsel_xml(k)
            if k["videolar"]:
                vd = True
                s += video_xml(k)
            satirlar.append(s + "</url>\n")
        ek = (' xmlns:xhtml="http://www.w3.org/1999/xhtml"' if hl else "") + \
             (' xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"' if gr else "") + \
             (' xmlns:video="http://www.google.com/schemas/sitemap-video/1.1"' if vd else "")
        dosyalar["sitemap-%s.xml" % g] = urlset("".join(satirlar), ek)

    # index
    cocuklar = []
    for ad in sorted(dosyalar):
        grup = ad[len("sitemap-"):-4]
        cocuklar.append((ad, max(k["tarih"] for k in kayit.values() if k["grup"] == grup)))
    sirali = sorted(cocuklar, key=lambda c: (0 if c[0] == "sitemap-sayfalar.xml" else 1, c[0]))
    dosyalar["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex %s>\n%s</sitemapindex>\n' % (
        ns, "".join("<sitemap><loc>%s/%s</loc><lastmod>%s</lastmod></sitemap>\n" % (ALAN, ad, t) for ad, t in sirali)))
    rapor["gruplar"] = {g: sum(1 for k in kayit.values() if k["grup"] == g) for g in GRUPLAR}
    rapor["gorselli_sayfa"] = sum(1 for k in kayit.values() if k["gorseller"])
    rapor["gorsel"] = sum(len(k["gorseller"]) for k in kayit.values())
    rapor["videolu_sayfa"] = sum(1 for k in kayit.values() if k["videolar"])
    return dosyalar, {"v": DURUM_SURUM, "sayfalar": yeni}, rapor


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
    if sig_klon():
        print("Uyarı: sığ git klonu; yeni sayfaların ilk tarihi eksik geçmişten hesaplanabilir.", file=sys.stderr)
    degisen, rapor = yaz(yalniz_kontrol=kontrol)
    print("Sayfa: %d  |  gruplar: %s  |  görselli: %d (%d görsel)  |  videolu: %d  |  dışarıda: %d" % (
        rapor["toplam"], rapor["gruplar"], rapor["gorselli_sayfa"], rapor["gorsel"], rapor["videolu_sayfa"], len(rapor["disarida"])))
    if degisen:
        print(("Güncel değil: " if kontrol else "Yazıldı: ") + ", ".join(degisen))
    sys.exit(1 if (kontrol and degisen) else 0)
