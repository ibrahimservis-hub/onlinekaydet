"""İade kabulü: adet bazlı kabul, kısmi onay (not zorunlu), red, tekrar kabul engeli, fotoğraflar."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []; S = {}
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-800:]))
FOTO = "data:image/jpeg;base64,/9j/4AAQSkZJRg=="
with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Ayşe", "phone": "05524165756", "sector": "Kuaför"}).json()
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": j["email"], "password": j["password"]}).json()["token"]}
    def stok(pid):
        r = c.get("/api/yp/products/" + pid, headers=H).json()
        return (r.get("item") or r)["stock"]
    def kur():
        pid = c.post("/api/yp/products", headers=H, json={"name": "Keten Gömlek", "price": 900, "cost": 400, "stock": 10,
                                                          "cat": "Gömlek", "channels": {"trendyol": True}}).json()["id"]
        o = c.post("/api/yp/orders", headers=H, json={"channel": "site", "customer": {"name": "Mehmet", "phone": "05321110077"},
                                                     "items": [{"product": pid, "name": "Keten Gömlek", "price": 900, "qty": 5, "cost": 400}]}).json()["item"]
        return pid, o["id"]
    def iade(oid, pid, qty):
        r = c.post("/api/yp/returns", headers=H, json={"order": oid, "items": [{"product": pid, "qty": qty, "reason": "bedeni olmadi"}]})
        assert r.status_code == 200, r.text
        return r.json()["item"]["id"]

    def tam():
        pid, oid = kur(); before = stok(pid)
        rid = iade(oid, pid, 2)
        r = c.post("/api/yp/returns/%s/kabul" % rid, headers=H, json={"items": [{"i": 0, "qty": 2}]})
        assert r.status_code == 200, r.text
        it = r.json()["item"]
        assert it["state"] == "onay" and it["refund"] == 1800.0, it
        assert stok(pid) == before + 2, "tam kabulde kabul edilen adet stoğa eklenmeli"
    t("tam kabul: onay, kabul edilen adet kadar stok geri eklenir", tam)

    def kismi():
        pid, oid = kur(); before = stok(pid)
        rid = iade(oid, pid, 2)
        assert c.post("/api/yp/returns/%s/kabul" % rid, headers=H, json={"items": [{"i": 0, "qty": 1}]}).status_code == 422, "kısmi onay notsuz olamaz"
        r = c.post("/api/yp/returns/%s/kabul" % rid, headers=H, json={"items": [{"i": 0, "qty": 1}], "note": "Bir adet kullanılmış, kabul edilmedi"})
        assert r.status_code == 200, r.text
        it = r.json()["item"]
        assert it["state"] == "kismi" and it["kabul_note"].startswith("Bir adet") and it["refund"] == 900.0, it
        assert it["items"][0]["kabul_qty"] == 1
        assert stok(pid) == before + 1, "yalnız kabul edilen 1 adet stoğa eklenmeli"
        assert c.post("/api/yp/returns/%s/kabul" % rid, headers=H, json={"items": [{"i": 0, "qty": 2}]}).status_code == 422, "ikinci kabul engellenmeli"
        assert stok(pid) == before + 1, "tekrar kabul stok çiftlemeli mi"
        o = c.post("/api/yp/returns/%s/state" % rid, headers=H, json={"state": "tamam", "refund": 900}).json()["item"]
        assert o["state"] == "tamam", "kısmi onaydan ücret iadesine geçilebilmeli"
    t("kısmi onay: kabul edilen adet stoğa girer, not zorunlu, tekrar kabul engellenir", kismi)

    def red():
        pid, oid = kur(); before = stok(pid)
        rid = iade(oid, pid, 1)
        assert c.post("/api/yp/returns/%s/state" % rid, headers=H, json={"state": "red"}).status_code == 422, "red notsuz olamaz"
        r = c.post("/api/yp/returns/%s/state" % rid, headers=H, json={"state": "red", "note": "Ürün kullanılmış, iade kabul edilmedi"})
        assert r.status_code == 200 and r.json()["item"]["state"] == "red", r.text
        assert stok(pid) == before, "reddedilen iade stoğa eklenmemeli"
    t("red: not zorunlu, reddedilen iade stoğa girmez", red)

    def foto():
        pid, oid = kur()
        rid = iade(oid, pid, 1)
        assert c.post("/api/yp/returns/%s/kabul" % rid, headers=H, json={"items": [{"i": 0, "qty": 1}], "fotolar": ["http://x/y.jpg"]}).status_code == 422, "yalnız data:image kabul edilir"
        assert c.post("/api/yp/returns/%s/kabul" % rid, headers=H, json={"items": [{"i": 0, "qty": 1}], "fotolar": [FOTO] * 5}).status_code == 422, "en fazla 4 fotoğraf"
        r = c.post("/api/yp/returns/%s/kabul" % rid, headers=H, json={"items": [{"i": 0, "qty": 1}], "fotolar": [FOTO, FOTO]})
        assert r.status_code == 200 and r.json()["item"]["foto_n"] == 2
        assert "fotolar" not in r.json()["item"], "fotoğraflar yanıtta gelmemeli"
        lst = c.get("/api/yp/returns", headers=H).json()["items"]
        assert all("fotolar" not in x for x in lst), "liste fotoğraf taşımamalı"
        assert c.get("/api/yp/returns/%s/fotolar" % rid, headers=H).json()["fotolar"] == [FOTO, FOTO]
    t("fotoğraflar: en fazla 4, yalnız görsel veri, liste hafif kalır", foto)

    if bad:
        for n, e in bad: print("FAIL", n, e)
    print("OK %d geçti" % len(ok) if not bad else "HATA %d/%d" % (len(bad), len(ok) + len(bad)))
    for n in ok: print("  ✓", n)
