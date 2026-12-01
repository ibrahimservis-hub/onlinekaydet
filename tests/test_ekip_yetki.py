"""Alt kullanıcı rolleri: stok, servis işi ve dış talep adresi için doğru izinler."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-800:]))
with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Ahmet", "phone": "05321110077", "sector": "Kuaför"}).json()
    tok = lambda e, p: {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": e, "password": p}).json()["token"]}
    HO = tok(j["email"], j["password"])
    c.post("/api/yp/sectors/teknik", headers=HO, json={})
    uid = c.post("/api/firm/users", headers=HO, json={"email": "alt@deneme.com", "password": "Sifre12345", "name": "Alt"}).json()["id"]
    def as_rol(rol):
        c.put(f"/api/firm/users/{uid}", headers=HO, json={"rol": rol})
        return tok("alt@deneme.com", "Sifre12345")
    ST = {"name": "Vana", "qty": 5, "min_qty": 1, "unit_price": 10}
    JOB = {"customer": {"name": "M", "phone": "05320001122"}, "data": {"cihaz": "Kombi", "sikayet": "x"}, "parts": [], "labor": 0}
    def roller():
        beklenen = {  # rol: (stok yaz, stok oku, iş aç, anahtar oku)
            "manager": (200, 200, 200, 200), "operations": (200, 200, 200, 403),
            "accounting": (403, 200, 403, 403), "viewer": (403, 200, 403, 403),
            "site_editor": (403, 403, 403, 403)}
        for rol, (yw, yr, jw, ka) in beklenen.items():
            H = as_rol(rol)
            got = (c.post("/api/yp/stok", headers=H, json=ST).status_code, c.get("/api/yp/stok", headers=H).status_code,
                   c.post("/api/yp/is/servis", headers=H, json=JOB).status_code, c.get("/api/yp/talep-anahtar", headers=H).status_code)
            assert got == (yw, yr, jw, ka), (rol, got, (yw, yr, jw, ka))
    t("her rol stok, servis işi ve dış talep adresinde yalnız kendi iznini kullanır", roller)
    def silme():
        H = as_rol("operations")
        sid = c.get("/api/yp/stok", headers=HO).json()["items"][0]["id"]
        assert c.post(f"/api/yp/stok/{sid}/hareket", headers=H, json={"delta": -1}).status_code == 200
        jid = c.get("/api/yp/is/servis", headers=HO).json()["items"][0]["id"]
        assert c.delete(f"/api/yp/is/servis/{jid}", headers=H).status_code == 403, "müdür dışı silemez"
    t("operasyon stok hareketi yapar ama iş kaydı silemez", silme)
    def kasiyer():
        H = as_rol("cashier")
        r = lambda m, u, **k: getattr(c, m)(u, headers=H, **k).status_code
        assert r("post", "/api/yp/cash", json={"type": "in", "amount": 100, "desc": "Deneme girişi"}) == 200, "kasa girişi"
        assert r("post", "/api/yp/walkin", json={"name": "M", "service_ids": []}) != 403, "gelen müşteri"
        for u in ("/api/yp/boot", "/api/yp/cash?a=2026-01-01&b=2026-12-31", "/api/yp/customers", "/api/yp/orders"):
            assert r("get", u) == 200, u
        for u in ("/api/yp/rapor", "/api/yp/report", "/api/yp/stok", "/api/yp/talep-anahtar", "/api/yp/team"):
            assert r("get", u) == 403, u + " kasiyere kapalı olmalı"
        assert r("post", "/api/yp/stok", json=ST) == 403
        assert r("post", "/api/yp/is/servis", json=JOB) == 403
        assert r("post", "/api/yp/staff", json={"name": "X"}) == 403, "ekip yönetimi kapalı"
        assert r("post", "/api/firm/users", json={"email": "x@y.com", "password": "Sifre12345"}) == 403
        assert r("delete", "/api/yp/cash/abc") == 403, "silme kapalı"
    t("kasiyer kasa ve satış yapar; rapor, stok, ekip, ayar ve silme kapalı", kasiyer)
print("\n".join(f"  ✓ {n}" for n in ok))
for n, tb in bad: print(f"  ✗ {n}\n{tb}")
print(f"OK {len(ok)} geçti" if not bad else f"HATA {len(bad)} / {len(ok)+len(bad)}")
sys.exit(1 if bad else 0)
