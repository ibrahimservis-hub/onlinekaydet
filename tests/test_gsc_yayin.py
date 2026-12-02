"""Yayın sonrası Google gönderimi: değişen sayfalar bulunur, sitemap gider, yalnız değişenler denetlenir (Google sahte)."""
import sys, os, asyncio
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
import gsc_auto, mkt
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-600:]))
class R:
    def __init__(s, code=200, j=None): s.status_code = code; s._j = j or {}; s.text = ""
    def json(s): return s._j
CALLS = []
def fake_request(method, url, **k):
    CALLS.append((method, url)); return R(200)
def fake_post(url, **k):
    CALLS.append(("POST", url, (k.get("json") or {}).get("inspectionUrl")))
    return R(200, {"inspectionResult": {"indexStatusResult": {"verdict": "PASS", "coverageState": "Submitted and indexed"}}})
gsc_auto.requests.request = fake_request
gsc_auto.requests.post = fake_post
mkt.g_token = lambda g, kind: "tok"
with TestClient(s.app) as c:
    loop = asyncio.new_event_loop()
    db = s.db
    def bagla():
        loop.run_until_complete(db.app_settings.update_one({"_id": "mkt"}, {"$set": {"google.gsc_refresh_token": "rt", "google.client_id": "x", "google.client_secret": "y", "google.gsc_site": "sc-domain:onlinekaydet.com"}}, upsert=True))
        loop.run_until_complete(db.app_settings.update_one({"_id": "gsc_auto"}, {"$set": {"sitemaps": ["https://onlinekaydet.com/sitemap.xml"], "yayin_sonrasi": True}}, upsert=True))
    bagla()
    hook = gsc_auto.YAYIN_SONRASI
    def a():
        CALLS.clear()
        loop.run_until_complete(hook(["site/index.html", "site/fiyatlar.html", "site/v9/kurumsal.css", "site/tema-onizleme/x.html", "panel/server.py"]))
        ins = [x[2] for x in CALLS if x[0] == "POST"]
        su = loop.run_until_complete(mkt.get_cfg(db))["site_url"].rstrip("/")
        assert sorted(ins) == [su + "/", su + "/fiyatlar.html"], ins
        assert any(x[0] == "PUT" and "sitemaps" in x[1] for x in CALLS), CALLS
    t("yayında değişen sayfalar: sitemap gider, yalnız o sayfalar denetlenir", a)
    def b():
        CALLS.clear()
        loop.run_until_complete(hook(["site/v9/kurumsal.css", "panel/server.py"]))
        assert CALLS == [], CALLS
    t("yalnız CSS/panel değişince Google'a istek gitmez", b)
    def d():
        loop.run_until_complete(db.app_settings.update_one({"_id": "gsc_auto"}, {"$set": {"yayin_sonrasi": False}}))
        CALLS.clear(); loop.run_until_complete(hook(["site/index.html"])); assert CALLS == []
        loop.run_until_complete(db.app_settings.update_one({"_id": "gsc_auto"}, {"$set": {"yayin_sonrasi": True}}))
    t("ayar kapalıyken gönderim yapılmaz", d)
print(len(ok), "geçti", len(bad), "kaldı")
for n, e in bad: print("X", n, e)
