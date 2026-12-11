"""onlinekaydet.com tek adres: http -> https ve www -> çıplak alan adı (301). API, müşteri alan adları ve https istekleri etkilenmez."""
import os, sys
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "panel", "passenger_wsgi.py")
src = open(KOK, encoding="utf-8").read()
ns = {"os": os}
exec(src[src.index("_ANA_HOSTLAR"):src.index("def application(")], ns)
ok, bad = [], []


def calis(**env):
    out = {}

    def sr(st, h):
        out["st"], out["h"] = st, dict(h)
    env.setdefault("REQUEST_METHOD", "GET")
    r = ns["_kanonik_yonlendir"](env, sr)
    return None if r is None else (out["st"][:3], out["h"]["Location"])


def t(ad, beklenen, **env):
    gercek = calis(**env)
    (ok if gercek == beklenen else bad).append((ad, gercek, beklenen))


H = {"wsgi.url_scheme": "http", "SERVER_PORT": "80"}
S = {"wsgi.url_scheme": "https", "SERVER_PORT": "443", "HTTPS": "on"}
t("http sayfa -> https (sorgu korunur)", ("301", "https://onlinekaydet.com/sektor-kombi.html?a=1"),
  HTTP_HOST="onlinekaydet.com", PATH_INFO="/sektor-kombi.html", REQUEST_URI="/sektor-kombi.html?a=1", QUERY_STRING="a=1", **H)
t("http ana sayfa -> https", ("301", "https://onlinekaydet.com/"), HTTP_HOST="onlinekaydet.com", PATH_INFO="/", **H)
t("https: yönlendirme yok", None, HTTP_HOST="onlinekaydet.com", PATH_INFO="/", **S)
t("vekil https diyor: döngü yok", None, HTTP_HOST="onlinekaydet.com", PATH_INFO="/", HTTP_X_FORWARDED_PROTO="https", **H)
t("www -> çıplak alan adı", ("301", "https://onlinekaydet.com/fiyatlar.html"), HTTP_HOST="www.onlinekaydet.com", PATH_INFO="/fiyatlar.html", **S)
t("http www -> https çıplak", ("301", "https://onlinekaydet.com/"), HTTP_HOST="www.onlinekaydet.com", PATH_INFO="/", **H)
t("API (cron, formlar) etkilenmez", None, HTTP_HOST="onlinekaydet.com", PATH_INFO="/api/public/otomasyon/cron", **H)
t("POST etkilenmez", None, HTTP_HOST="onlinekaydet.com", PATH_INFO="/giris", REQUEST_METHOD="POST", **H)
t("müşteri alan adı etkilenmez", None, HTTP_HOST="firma.com.tr", PATH_INFO="/", **H)
t("yerel istek etkilenmez", None, HTTP_HOST="localhost", PATH_INFO="/", **H)
t("Türkçe karakterli yol doğru kodlanır", ("301", "https://onlinekaydet.com/hakk%C4%B1m%C4%B1zda"),
  HTTP_HOST="onlinekaydet.com:80", PATH_INFO="/hakkÄ±mÄ±zda", **H)
os.environ["OK_HTTPS_YONLENDIR"] = "0"
t("ortam değişkeniyle kapatılır", None, HTTP_HOST="onlinekaydet.com", PATH_INFO="/", **H)
del os.environ["OK_HTTPS_YONLENDIR"]

print(len(ok), "geçti", len(bad), "kaldı")
for ad, g, b in bad:
    print("X", ad, "gerçek:", g, "beklenen:", b)
sys.exit(1 if bad else 0)
