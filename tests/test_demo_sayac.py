"""Demo hesabı: panelde yazılan firma adı görünür, /yp/lisans kalan günü verir, /yp/boot paralel okumayla doğru döner, müşteri kartı uçları çalışır."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
import demo
s = boot.server; ok = []; bad = []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-700:]))
demo.GUNLUK_LIMIT = 10 ** 6
demo.IP_TEK = False
with TestClient(s.app) as c:
    R = {}
    def ac():
        r = c.post("/api/public/demo", json={"name": "Ayse Yilmaz", "phone": "05329990001", "sector": "kuafor", "firm": "Güzel Salon"}); assert r.status_code == 200, r.text
        R.update(r.json())
        lg = c.post("/api/auth/login", json={"email": R["email"], "password": R["password"]}); assert lg.status_code == 200, lg.text
        R["H"] = {"Authorization": "Bearer " + lg.json()["token"]}
    t("demo açılır, giriş", ac)
    def boot_():
        b = c.get("/api/yp/boot", headers=R["H"]); assert b.status_code == 200, b.text
        j = b.json(); assert j["firm"] == "Güzel Salon", j["firm"]; assert "staff" in j and "services" in j and "modules" in j
    t("panelde firma adı Demo N değil, yazılan ad", boot_)
    def lis():
        L = c.get("/api/yp/lisans", headers=R["H"]).json()
        assert L["var"] and L["demo"] and L["kalan_sn"] > 0 and L["firma"] == "Güzel Salon", L
    t("lisans: demo, kalan süre, firma", lis)
    def musteri():
        r = c.get("/api/yp/customers/05329990009", headers=R["H"]); assert r.status_code == 200, r.text
        assert r.json()["customer"]["phone"], r.text
        assert c.get("/api/yp/customers", headers=R["H"]).status_code == 200
        r = c.get("/api/customers/yok", headers=R["H"]); assert r.status_code == 404, r.status_code
    t("müşteri kartı uçları (paralel okuma)", musteri)
    def disa():
        for u, m in (("/api/export-xlsx/customers", "get"), ("/api/export/customers", "get"), ("/api/yp/uyelik/export", "get"), ("/api/yp/products/export", "post"), ("/api/yp/orders/export", "post"), ("/api/governance/backups", "get")):
            r = getattr(c, m)(u, headers=R["H"]); assert r.status_code == 403 and "satın" in r.json()["detail"], (u, r.status_code, r.text[:120])
        assert c.get("/api/yp/customers", headers=R["H"]).status_code == 200
    t("demo hesabı dışa aktaramaz", disa)
    def adsiz():
        r = c.post("/api/public/demo", json={"name": "Veli", "phone": "05329990002", "sector": "kuafor"}); assert r.status_code == 200, r.text
        lg = c.post("/api/auth/login", json={"email": r.json()["email"], "password": r.json()["password"]}).json()
        import re
        b = c.get("/api/yp/boot", headers={"Authorization": "Bearer " + lg["token"]}).json()
        assert b["firm"] == "Veli" and "demo" not in r.json()["email"], (b["firm"], r.json()["email"])
    t("firma adı yazılmadıysa kişinin adı görünür", adsiz)
print("OK", len(ok), ok); print("FAIL", len(bad))
for n, e in bad: print("--", n, e)
