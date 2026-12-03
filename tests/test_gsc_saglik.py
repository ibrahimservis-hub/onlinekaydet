"""Sitemap sağlık izleme: alt haritalar gönderilir, Google durumu okunur, hata/uyarıda bildirim bir kez gider, panel durumu gösterir."""
import sys, os, asyncio
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
import gsc_auto, mkt, notify
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-700:]))

INDEX = "https://onlinekaydet.com/sitemap.xml"
KIDS = ["https://onlinekaydet.com/sitemap-sayfalar.xml", "https://onlinekaydet.com/sitemap-sektor.xml"]
class R:
    def __init__(s, code=200, j=None, text=""): s.status_code = code; s._j = j or {}; s.text = text
    def json(s): return s._j
GOOGLE = {"hata": 0}
PUTS, BILDIRIM = [], []
def girdi(path, **k):
    d = {"path": path, "lastSubmitted": "2026-12-02T10:00:00Z", "lastDownloaded": "2026-12-02T11:00:00Z", "isPending": False,
         "errors": 0, "warnings": 0, "contents": [{"type": "web", "submitted": 100, "indexed": 40}]}
    d.update(k); return d
def fake_request(method, url, **k):
    if method == "PUT": PUTS.append(url); return R(204)
    if method == "GET" and "sitemapIndex=" in url:
        return R(200, {"sitemap": [girdi(KIDS[0]), girdi(KIDS[1], errors=GOOGLE["hata"])]})
    if method == "GET" and url.endswith("/sitemaps"):
        return R(200, {"sitemap": [girdi(INDEX, isSitemapsIndex=True, contents=[])]})
    return R(200)
def fake_get(url, timeout=25):
    if url == INDEX:
        return R(200, text='<sitemapindex xmlns="x">' + "".join("<sitemap><loc>%s</loc></sitemap>" % k for k in KIDS) + "</sitemapindex>")
    return R(404)
async def fake_notify(db, mesaj, kind=""):
    BILDIRIM.append((kind, mesaj))
gsc_auto.requests.request = fake_request
gsc_auto._get = fake_get
mkt.g_token = lambda g, kind: "tok"
notify.notify_owner = fake_notify

# saf fonksiyon
def saf():
    liste = [{"path": INDEX, "is_index": True, "contents": []},
             {"path": KIDS[0], "errors": 2, "warnings": 0, "contents": [{"type": "web", "submitted": 5}], "last_downloaded": "x", "last_submitted": "x"},
             {"path": KIDS[1], "errors": 0, "warnings": 1, "contents": [{"type": "web", "submitted": 0}], "last_downloaded": "x", "last_submitted": "x"}]
    sorun = gsc_auto.saglik_ozeti(liste, beklenen=KIDS + ["https://onlinekaydet.com/sitemap-blog.xml"])
    turler = sorted(k for k, _ in sorun)
    assert turler.count("hata") == 1 and turler.count("uyari") == 1 and turler.count("bilgi") == 2, sorun
t("saglik_ozeti: Google hatası, uyarısı ve henüz gönderilmemiş harita ayrışır", saf)

with TestClient(s.app) as c:
    loop = asyncio.new_event_loop(); db = s.db
    A = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": "admin@servis.com", "password": "admin123"}).json()["token"]}
    loop.run_until_complete(db.app_settings.update_one({"_id": "mkt"}, {"$set": {"google.gsc_refresh_token": "rt", "google.client_id": "x", "google.client_secret": "y", "google.gsc_site": "sc-domain:onlinekaydet.com"}}, upsert=True))
    loop.run_until_complete(db.app_settings.update_one({"_id": "gsc_auto"}, {"$set": {"sitemaps": [INDEX], "saglik_imza": "", "sitemap_saglik": {}}}, upsert=True))
    def a():
        PUTS.clear()
        r = c.post("/api/admin/gsc/run", headers=A, json={"parts": ["sitemap"]})
        assert r.status_code == 200, r.text
        gonderilen = [u for u in PUTS]
        assert any(INDEX.replace(":", "%3A").replace("/", "%2F") in u for u in gonderilen), gonderilen
        for k in KIDS:
            assert any(k.replace(":", "%3A").replace("/", "%2F") in u for u in gonderilen), (k, gonderilen)
    t("index ile birlikte alt haritalar da Google'a gönderilir", a)
    def b():
        r = c.get("/api/admin/gsc/sitemaps", headers=A).json()
        yollar = {x["path"]: x for x in r}
        assert set(yollar) == {INDEX, *KIDS}, list(yollar)
        assert yollar[INDEX]["is_index"] and yollar[KIDS[0]]["parent"] == INDEX
    t("sitemap listesi alt haritaları index'in altında getirir", b)
    def d():
        BILDIRIM.clear(); GOOGLE["hata"] = 0
        assert c.post("/api/admin/gsc/run", headers=A, json={"parts": ["saglik"]}).status_code == 200
        st = c.get("/api/admin/gsc/status", headers=A).json()["sitemap_health"]
        assert st["toplam"] == 3 and st["hata"] == 0 and st["gonderilen"] == 200 and st["dizinde"] == 80, st
        assert BILDIRIM == []
    t("sorunsuz durumda sağlık özeti kaydedilir, bildirim gitmez", d)
    def e():
        BILDIRIM.clear(); GOOGLE["hata"] = 3
        c.post("/api/admin/gsc/run", headers=A, json={"parts": ["saglik"]})
        st = c.get("/api/admin/gsc/status", headers=A).json()["sitemap_health"]
        assert st["hata"] == 1 and "sitemap-sektor.xml: 3 hata" in st["sorunlar"][0]["m"], st
        assert len(BILDIRIM) == 1 and BILDIRIM[0][0] == "gsc_sitemap", BILDIRIM
        c.post("/api/admin/gsc/run", headers=A, json={"parts": ["saglik"]})
        assert len(BILDIRIM) == 1, "aynı sorun için bildirim tekrarlanmamalı"
        GOOGLE["hata"] = 0
    t("Google'da hata varsa sahibe bir kez bildirilir (aynı sorun tekrarlanmaz)", e)
    def f():
        GOOGLE["hata"] = 0
        hook = gsc_auto.YAYIN_SONRASI
        PUTS.clear()
        loop.run_until_complete(hook(["site/sitemap-sektor.xml"]))
        assert PUTS, "yalnız harita dosyası değişse de Google'a gönderilmeli"
    t("yayında yalnız sitemap dosyası değişince de Google'a gönderilir", f)
print(len(ok), "geçti", len(bad), "kaldı")
for n, e in bad: print("X", n, e)
sys.exit(1 if bad else 0)
