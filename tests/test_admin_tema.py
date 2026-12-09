"""Yönetim ekranı firma adına tema seçebilir ve firma verisini firma veritabanında değiştirebilir; müşteri paneline girmek gerekmez."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception as e: bad.append((n, repr(e)[:500]))
def tok(c, e, p): r = c.post("/api/auth/login", json={"email": e, "password": p}); assert r.status_code == 200, r.text; return {"Authorization": "Bearer " + r.json()["token"]}
with TestClient(s.app) as c:
    A = tok(c, "admin@servis.com", "admin123")
    r = c.post("/api/admin/firms", headers=A, json={"name": "Yonetim Tema", "email": "ytm@x.com", "password": "sifre12345", "package": "tam"}); assert r.status_code == 200, r.text
    F = r.json()["id"]; O = tok(c, "ytm@x.com", "sifre12345")
    c.put(f"/api/admin/firms/{F}", headers=A, json={"premium_themes": True})
    def tok_ok():
        r = c.post(f"/api/admin/firms/{F}/scoped-token", headers=A); assert r.status_code == 200, r.text
        global FT; FT = {"Authorization": "Bearer " + r.json()["token"]}
    t("yönetici firma adına jeton üretir", tok_ok)
    def list_and_pick():
        d = c.get("/api/brand", headers=FT).json(); assert d["themes"], "tema listesi boş"
        slug = next(x["slug"] for x in d["themes"] if x.get("premium"))
        r = c.put("/api/brand", headers=FT, json={"theme": slug, "dark": False, "accent": "", "radius": 22}); assert r.status_code == 200, r.text
        assert c.get("/api/brand", headers=O).json()["brand"]["theme"] == slug, "müşteri tarafında seçim görünmüyor"
    t("admin firma adına premium temayı seçer, müşteri aynı seçimi görür", list_and_pick)
    def no_secret_for_other():
        r = c.post("/api/admin/firms/000000000000/scoped-token", headers=A); assert r.status_code == 404, r.text
    t("olmayan firma için jeton üretilmez", no_secret_for_other)
    def no_token_for_firm_user():
        r = c.post(f"/api/admin/firms/{F}/scoped-token", headers=O); assert r.status_code in (401, 403), r.status_code
    t("firma kullanıcısı başka firma için jeton alamaz", no_token_for_firm_user)
print("OK", len(ok)); [print(" +", n) for n in ok]
for n, e in bad: print(" FAIL", n, e)
sys.exit(1 if bad else 0)
