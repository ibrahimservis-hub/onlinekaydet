"""Müşteri paneli: parça stoku (az stok uyarısı ve tamamlanınca düşme), dış talep girişi, tekrar arıza işareti."""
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
PNG = "data:image/png;base64," + "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=" * 2

with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Ahmet", "phone": "05321110099", "sector": "Kuaför"}).json()
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": j["email"], "password": j["password"]}).json()["token"]}
    c.post("/api/yp/sectors/teknik", headers=H, json={})

    def stok():
        r = c.post("/api/yp/stok", headers=H, json={"name": "Conta", "qty": 3, "min_qty": 2, "unit_price": 40})
        assert r.status_code == 200, r.text
        lst = c.get("/api/yp/stok", headers=H).json()
        assert lst["items"] and lst["items"][0]["qty"] == 3 and not lst["low"], lst
        sid = lst["items"][0]["id"]
        c.post(f"/api/yp/stok/{sid}/hareket", headers=H, json={"delta": -2})
        lst = c.get("/api/yp/stok", headers=H).json()
        assert lst["low"] and lst["low"][0]["name"] == "Conta", lst
        assert c.post(f"/api/yp/stok/{sid}/hareket", headers=H, json={"delta": 0}).status_code == 422
    t("parça eklenir, minimum stok altına düşünce az stokta görünür", stok)

    def tamamlaninca_dus():
        jr = c.post("/api/yp/is/servis", headers=H, json={
            "customer": {"name": "Zeynep", "phone": "05321112233"}, "staff": "Ahmet",
            "data": {"cihaz": "Kombi", "sikayet": "Su kaçırıyor"},
            "parts": [{"name": "conta", "qty": 1, "price": 40}], "labor": 100}).json()
        jid = jr["item"]["id"]
        assert c.post(f"/api/yp/is/servis/{jid}/imza", headers=H, json={"sign": PNG, "by": "Zeynep"}).status_code == 200
        assert c.post(f"/api/yp/is/servis/{jid}/adim", headers=H, json={"step": "bitti"}).status_code == 200
        lst = c.get("/api/yp/stok", headers=H).json()
        assert lst["items"][0]["qty"] == 0, lst["items"]   # 1 -> 0 (büyük/küçük harf fark etmez)
        c.post(f"/api/yp/is/servis/{jid}/adim", headers=H, json={"step": "bitti"})
        assert c.get("/api/yp/stok", headers=H).json()["items"][0]["qty"] == 0, "tekrar bitti stoktan ikinci kez düşmemeli"
    t("tamamlanan işin parçası stoktan düşer, ikinci tamamlamada tekrar düşmez", tamamlaninca_dus)

    def talep():
        k = c.get("/api/yp/talep-anahtar", headers=H).json()
        assert k["key"] and k["path"].endswith(k["key"]), k
        assert c.get("/api/yp/talep-anahtar", headers=H).json()["key"] == k["key"], "anahtar sabit kalmalı"
        assert c.post("/api/public/yp/talep/yanlis", json={"name": "A", "phone": "05320000000"}).status_code == 404
        assert c.post(k["path"], json={"name": "", "phone": "05320000000"}).status_code == 422
        r = c.post(k["path"], json={"name": "Armut Müşteri", "phone": "0532 111 22 44", "cihaz": "Klima", "sikayet": "Soğutmuyor"})
        assert r.status_code == 200 and r.json()["no"], r.text
        rows = c.get("/api/yp/is/servis", headers=H).json()["items"]
        assert any(x["customer"]["name"] == "Armut Müşteri" and x.get("source") == "Dış talep" for x in rows), "talep servis listesinde görünmeli"
    t("dış talep anahtarlı adresten servis kaydı olarak açılır", talep)

    def tekrar():
        for _ in range(2):
            c.post("/api/yp/is/servis", headers=H, json={
                "customer": {"name": "Tekrar Bey", "phone": "05329998877"}, "staff": "",
                "data": {"cihaz": "Kombi", "sikayet": "Isınmıyor"}, "parts": [], "labor": 0})
        rows = c.get("/api/yp/is/servis", headers=H).json()["items"]
        tk = [x for x in rows if x["customer"]["name"] == "Tekrar Bey"]
        assert len(tk) == 2 and sum(1 for x in tk if x.get("tekrar")) == 1, [(x["no"], x.get("tekrar")) for x in tk]
    t("aynı telefon ve cihaz için 90 gün içinde ikinci iş tekrar arıza olarak işaretlenir", tekrar)

print("\n".join(f"  ✓ {n}" for n in ok))
for n, tb in bad: print(f"  ✗ {n}\n{tb}")
print(f"OK {len(ok)} geçti" if not bad else f"HATA {len(bad)} / {len(ok)+len(bad)}")
sys.exit(1 if bad else 0)
