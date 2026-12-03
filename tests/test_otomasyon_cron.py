"""Otomatik yayın cron adresi: doğru anahtarla yayını çalıştırır, yanlış anahtarı reddeder; ayarlar (ana_acik) kaydedilir."""
import sys, os, asyncio
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
import otomasyon as o
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-600:]))
CAGRI = []
async def sahte_yayin(db, zorla=False):
    CAGRI.append(1); return {"durum": "guncel", "sha": "abcd1234"}
o.yayin_calistir = sahte_yayin
with TestClient(s.app) as c:
    A = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": "admin@servis.com", "password": "admin123"}).json()["token"]}
    def a():
        j = c.get("/api/admin/otomasyon", headers=A).json()
        assert j["cron_anahtar"] and len(j["cron_anahtar"]) == 20 and "anahtar" not in j["ayar"], j.keys()
        k = j["cron_anahtar"]
        assert c.get("/api/public/otomasyon/cron?k=yanlis").status_code == 403
        assert c.get("/api/public/otomasyon/cron").status_code == 403
        r = c.get("/api/public/otomasyon/cron?k=" + k)
        assert r.status_code == 200 and r.json() == {"ok": True, "yayin": "guncel", "sha": "abcd1234"}, r.text
        assert CAGRI
    t("cron adresi: doğru anahtarla yayın kontrolü çalışır, yanlış/boş anahtar 403", a)
    def b():
        assert c.put("/api/admin/otomasyon", headers=A, json={"indexnow": {"ana_acik": False}}).status_code == 200
        assert c.get("/api/admin/otomasyon", headers=A).json()["ayar"]["indexnow"]["ana_acik"] is False
        c.put("/api/admin/otomasyon", headers=A, json={"indexnow": {"ana_acik": True}})
        assert c.get("/api/admin/otomasyon", headers=A).json()["ayar"]["indexnow"]["ana_acik"] is True
    t("onlinekaydet.com IndexNow ayarı kaydedilir", b)
    def d():
        before = c.get("/api/admin/otomasyon", headers=A).json()["ayar"]["yayin"]["son_sha"]
        c.put("/api/admin/otomasyon", headers=A, json={"saglik": {"acik": True}})
        assert c.get("/api/admin/otomasyon", headers=A).json()["ayar"]["yayin"]["son_sha"] == before
    t("başka ayar kaydedilince son yayın kimliği değişmez", d)
print(len(ok), "geçti", len(bad), "kaldı")
for n, e in bad: print("X", n, e)
sys.exit(1 if bad else 0)
