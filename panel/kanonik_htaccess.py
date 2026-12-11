"""onlinekaydet.com için http→https ve www→apex 301 yönlendirmesi (.htaccess).

Statik .html dosyalarını LiteSpeed uygulamaya uğramadan doğrudan sunduğu için uygulamadaki yönlendirme
bu sayfalara erişemez; kural docroot/.htaccess'e eklenmelidir. Yayın hattı nokta dosyalarını yazmadığından
blok, uygulama açılırken buradan eklenir.

Güvenlik:
- Blok işaretli (BEGIN/END) ve yalnız onlinekaydet.com / www.onlinekaydet.com ana makinelerine uygulanır;
  aynı docroot'u kullanan müşteri alan adları etkilenmez. /api ve /.well-known hariçtir (cron, SSL doğrulaması).
- Yazmadan önce yedek alınır; yazdıktan sonra site denetlenir. https ana sayfa 5xx dönerse ya da hiç
  doğrulanamazsa eski .htaccess geri yazılır.
- AKTIF = False yapılırsa blok bir sonraki açılışta kaldırılır.
- Sonuç tmp/kanonik-htaccess.json dosyasına yazılır.
"""
import fcntl
import json
import os
import re
import time

AKTIF = True
SURUM = "v1"
BAS, SON = "# BEGIN onlinekaydet-kanonik", "# END onlinekaydet-kanonik"
BLOK = """%s %s
<IfModule mod_rewrite.c>
RewriteEngine On
RewriteCond %%{HTTP_HOST} ^www\\.onlinekaydet\\.com$ [NC]
RewriteCond %%{REQUEST_URI} !^/\\.well-known/
RewriteCond %%{REQUEST_URI} !^/api(/|$)
RewriteRule ^ https://onlinekaydet.com%%{REQUEST_URI} [R=301,L]
RewriteCond %%{HTTP_HOST} ^onlinekaydet\\.com$ [NC]
RewriteCond %%{HTTPS} !=on
RewriteCond %%{REQUEST_URI} !^/\\.well-known/
RewriteCond %%{REQUEST_URI} !^/api(/|$)
RewriteRule ^ https://onlinekaydet.com%%{REQUEST_URI} [R=301,L]
</IfModule>
%s
""" % (BAS, SURUM, SON)
_BLOK_RE = re.compile(r"(?ms)^" + re.escape(BAS) + r".*?^" + re.escape(SON) + r"[^\n]*\n?")

HERE = os.path.dirname(os.path.abspath(__file__))


def blok_cikar(metin):
    return _BLOK_RE.sub("", metin)


def blok_ekle(metin):
    """Bloğu en başa koyar (eski sürümü varsa önce çıkarır)."""
    return BLOK + blok_cikar(metin).lstrip("\n")


def _dogrula(get):
    """(tamam_mi, ayrinti). get(url, **kw) -> (status, location) ya da istisna."""
    sonuc, gorulen = {}, False
    for ad, url in (("https", "https://onlinekaydet.com/"), ("https_sayfa", "https://onlinekaydet.com/fiyatlar.html"),
                    ("http", "http://onlinekaydet.com/fiyatlar.html")):
        try:
            st, loc = get(url)
            sonuc[ad] = [st, loc]
            gorulen = True
        except Exception as e:                          # noqa: BLE001
            sonuc[ad] = ["hata", type(e).__name__]
    for ad in ("https", "https_sayfa"):
        st = sonuc[ad][0]
        if isinstance(st, int) and (st >= 500 or st in (301, 302, 307, 308)):
            return False, sonuc                         # bozuk ya da döngü
    return gorulen and isinstance(sonuc["https"][0], int), sonuc


def _get(url):
    import requests
    r = requests.get(url, allow_redirects=False, timeout=20, headers={"User-Agent": "onlinekaydet-kanonik-denetim"})
    return r.status_code, r.headers.get("Location", "")


def uygula(docroot=None, durum_yolu=None, get=_get, bekle=20):
    docroot = docroot or os.path.normpath(os.path.join(HERE, "..", "onlinekaydet.com"))
    durum_yolu = durum_yolu or os.path.join(HERE, "tmp", "kanonik-htaccess.json")
    yol = os.path.join(docroot, ".htaccess")
    os.makedirs(os.path.dirname(durum_yolu), exist_ok=True)
    kilit = open(durum_yolu + ".lock", "w")
    try:
        try:
            fcntl.flock(kilit, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return "kilitli"
        try:
            onceki = json.load(open(durum_yolu, encoding="utf-8"))
        except Exception:                               # noqa: BLE001
            onceki = {}
        if AKTIF and onceki.get("islem") == "geri-alindi" and onceki.get("surum") == SURUM:
            return "onceden-geri-alindi"                # aynı sürüm bir kez başarısız oldu; yeniden deneme
        eski = open(yol, encoding="utf-8").read() if os.path.isfile(yol) else ""
        istenen = blok_ekle(eski) if AKTIF else blok_cikar(eski)
        if istenen == eski:
            return "degisiklik-yok"
        if not os.path.isdir(docroot):
            return "docroot-yok"
        yedek = yol + ".kanonik-yedek"
        if os.path.isfile(yol):
            with open(yedek, "w", encoding="utf-8") as fh:
                fh.write(eski)
        tmp = yol + ".tmp-kanonik"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(istenen)
        os.replace(tmp, yol)
        durum = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "islem": "eklendi" if AKTIF else "kaldirildi", "surum": SURUM}
        if AKTIF:
            time.sleep(bekle)
            tamam, ayrinti = _dogrula(get)
            durum["denetim"] = ayrinti
            if not tamam:
                if eski or os.path.isfile(yedek):
                    with open(tmp, "w", encoding="utf-8") as fh:
                        fh.write(eski)
                    os.replace(tmp, yol)
                else:
                    os.remove(yol)
                durum["islem"] = "geri-alindi"
        with open(durum_yolu, "w", encoding="utf-8") as fh:
            json.dump(durum, fh, ensure_ascii=False)
        return durum["islem"]
    finally:
        kilit.close()
