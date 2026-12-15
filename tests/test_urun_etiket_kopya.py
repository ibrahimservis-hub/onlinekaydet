"""Ürün etiketleri (Fırsat, Yeni, İndirimli…) ve renk renk kopyalama."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-900:]))
with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Ali", "phone": "05524165756", "sector": "Kuaför"}).json()
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": j["email"], "password": j["password"]}).json()["token"]}
    P = lambda **k: c.post("/api/yp/products", headers=H, json=dict({"price": 500, "cost": 200, "stock": 8}, **k)).json()
    G = lambda pid: (lambda r: r.get("item") or r)(c.get("/api/yp/products/" + pid, headers=H).json())
    a = P(name="Keten gömlek", sku="KG1", sale_price=400, etiketler=["firsat", "YOK!"])
    def e1():
        r = c.get("/api/yp/rozetler", headers=H).json()
        ids = [x["id"] for x in r["liste"]]
        assert "firsat" in ids and "yeni" in ids and r["en_fazla"] == 3, r
        assert r["elle_sayi"].get("firsat") == 1, r
    t("etiket listesi ve elle sayısı", e1)
    def e2():
        g = G(a["id"]); assert g["etiketler"] == ["firsat", "yok"], g["etiketler"]
        ads = [x[0] for x in g["etiket_goster"]]
        assert ads[0] == "Fırsat" and "Yeni" in ads and any(x.startswith("İndirimli %20") for x in ads), ads
    t("ürün: elle + kendiliğinden etiketler hesaplanır", e2)
    def e3():
        b = P(name="Pamuklu tişört", sku="PT1")
        r = c.post("/api/yp/rozetler/ver", headers=H, json={"id": "yerli", "ids": [b["id"]]}); assert r.status_code == 200, r.text
        assert "yerli" in G(b["id"])["etiketler"]
        c.post("/api/yp/rozetler/ver", headers=H, json={"id": "yerli", "ids": [b["id"]], "kaldir": True})
        assert "yerli" not in G(b["id"])["etiketler"]
        assert c.post("/api/yp/rozetler/ver", headers=H, json={"id": "yeni", "ids": [b["id"]]}).status_code == 422
    t("toplu etiket ver / kaldır; otomatik etiket elle verilmez", e3)
    def e4():
        r = c.get("/api/yp/rozetler", headers=H).json(); L = r["liste"]
        for x in L:
            if x["id"] == "yeni": x["on"] = False
        assert c.put("/api/yp/rozetler", headers=H, json={"liste": L}).status_code == 200
        ads = [x[0] for x in G(a["id"])["etiket_goster"]]; assert "Yeni" not in ads, ads
    t("kapatılan etiket görünmez", e4)
    def k1():
        r = c.post("/api/yp/products/%s/kopya" % a["id"], headers=H, json={"renkler": ["Siyah", "Bej", "siyah"], "ad": "Keten gömlek", "al": {"gorsel": True}}).json()
        it = r["items"]; assert len(it) == 2, r
        assert it[0]["name"] == "Keten gömlek Siyah" and it[0]["status"] == "draft" and it[0]["stock"] == 0
        assert it[0]["sku"].startswith("KG1-") and it[0]["sku"] != it[1]["sku"] and it[0]["id"] != a["id"]
    t("renk renk ayrı ürün: taslak, yeni stok kodu", k1)
    def k2():
        b = P(name="Sweat", sku="SW1", var_axes=[{"ad": "Beden", "degerler": ["S", "M"]}],
              variants=[{"opts": {"Beden": "S"}, "stock": 3}, {"opts": {"Beden": "M"}, "stock": 2}])
        r = c.post("/api/yp/products/%s/kopya" % b["id"], headers=H, json={"mod": "secenek", "renkler": ["Lacivert"], "mevcut": "Gri"})
        assert r.status_code == 200, r.text
        g = G(b["id"]); assert len(g["variants"]) == 4, g["variants"]
        ax = {x["ad"]: x["degerler"] for x in g["var_axes"]}; assert ax["Renk"] == ["Gri", "Lacivert"], ax
        yeni = [v for v in g["variants"] if v["opts"]["Renk"] == "Lacivert"]
        assert all(v["stock"] == 0 for v in yeni) and len({v["sku"] for v in yeni}) == 2 and all(v["sku"].startswith("SW1-") for v in yeni), yeni
    t("renk seçeneği olarak ekle: her bedene yeni renk", k2)
    def k3():
        r = c.post("/api/yp/products/%s/kopya" % a["id"], headers=H, json={"adet": 2}).json()
        assert len(r["items"]) == 2 and r["items"][0]["name"].endswith("(kopya)")
    t("düz kopya", k3)
print("OK", len(ok)); [print("FAIL", n, "\n", e) for n, e in bad]
sys.exit(1 if bad else 0)
