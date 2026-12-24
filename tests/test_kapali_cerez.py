"""Kapanmış hesabın çerezi tarayıcıda kalınca sayfalar ve giriş ekranı kapanmaz; hesabın verisi yine kapalıdır."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
import demo; demo.IP_TEK = False
s = boot.server; db = s.db
with TestClient(s.app, base_url="https://testserver") as c:
    d = c.post("/api/public/demo", json={"name": "Ayşe Bir", "phone": "05320000011", "sector": "kombi"}).json()
    c.cookies.clear(); t = c.post("/api/auth/login", json={"email": d["email"], "password": d["password"]}).json()["token"]
    F = {"Authorization": "Bearer " + t}
    def ck(): c.cookies.clear(); return {"Cookie": "access_token=" + t}
    assert c.get("/api/customers", headers=ck()).status_code == 200
    for durum in ({"status": "askida"}, {"status": "silindi"}, {"status": "aktif", "expires_at": "2020-01-01"}):
        async def kapat(): await db.main().firms.update_one({"login_email": d["email"]}, {"$set": durum})
        c.portal.call(kapat); __import__("firms").__dict__.get("_ACC", {}).clear()
        for y in ("/yonetim", "/salon", "/api/auth/captcha-config", "/api/public/demo/ayar"):
            r = c.get(y, headers=ck(), follow_redirects=False)
            assert r.status_code < 400 and "süreniz doldu" not in r.text[:300], (durum, y, r.status_code, r.text[:200])
            assert 'access_token=""' in r.headers.get("set-cookie", ""), (y, r.headers.get("set-cookie"))
        for h in (ck(), F): c.cookies.clear() if h is F else None; r = c.get("/api/customers", headers=h); assert r.status_code == 403, (durum, r.status_code)
        r = c.get("/api/auth/me", headers=ck()); assert r.status_code == 401, r.status_code
        c.cookies.clear(); A = {"Authorization": "Bearer " + c.post("/api/auth/login", headers=ck(), json={"email": "admin@servis.com", "password": "admin123"}).json()["token"], **ck()}
        assert c.get("/api/admin/firms", headers=A).status_code == 200
print("GEÇTİ")
