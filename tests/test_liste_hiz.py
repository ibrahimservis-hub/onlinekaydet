"""Ürün ve sipariş listesi: büyük veride doğru sayım, sayfalama, sıralama; listede uzun alanlar yok; panel sayfası önbellekli."""
import sys, os, uuid, asyncio
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n); print("  ✓", n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-900:])); print("  ✗", n)
with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Ayşe", "phone": "05524165755", "sector": "Kuaför"}).json()
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": j["email"], "password": j["password"]}).json()["token"]}
    c.post("/api/yp/products", headers=H, json={"name": "İlk", "price": 10, "stock": 1})
    async def _fdb(): return (await s.db.main().firms.find_one({"login_email": j["email"]}))["db"]
    firm = asyncio.run(_fdb())
    db = s.db.firm(firm)
    P = [{"id": "p%04d" % i, "name": "Ürün %d %s" % (i, "Elbise" if i % 2 else "Gömlek"), "sku": "S%04d" % i,
          "cat": "Elbise" if i % 2 else "Gömlek", "brand": "Ada", "price": 100 + i, "sale_price": 50 + i if i % 5 == 0 else 0,
          "cost": 40, "vat": 20, "stock": i % 7, "track_stock": True, "low_at": 5, "desc": "uzun açıklama " * 200,
          "channels": {"site": True}, "status": "draft" if i % 10 == 0 else "live", "created_at": "2026-01-01T00:%02d:%02d" % (i // 60, i % 60)}
         for i in range(300)]
    O = [{"id": "o%04d" % i, "no": "SP-%05d" % i, "seq": i + 1, "status": ["yeni", "kargoda", "teslim", "iptal"][i % 4],
          "channel": "site", "at": "2026-02-01T10:00:00", "total": 100.0, "customer": {"name": "Ali (Veli) %d" % i, "phone": "0532%07d" % i},
          "items": [{"name": "Ürün", "price": 100, "qty": 1, "cost": 40}], "timeline": []} for i in range(250)]
    async def doldur():
        await db.yp_products.insert_many(P); await db.yp_orders.insert_many(O)
    asyncio.run(doldur())

    def a():
        r = c.get("/api/yp/products?limit=50", headers=H).json()
        assert r["total"] == 301 and r["counts"]["hepsi"] == 301, r["total"]
        assert len(r["rows"]) == 50 and all("desc" not in x for x in r["rows"]), "listede açıklama olmamalı"
        assert r["rows"][0]["name"] == "İlk" and r["rows"][1]["id"] == "p0299", [x["id"] for x in r["rows"][:2]]   # en yeni önce
        assert r["counts"]["taslak"] == 30 and r["counts"]["indirimli"] == 60, r["counts"]
        assert all(k in r["rows"][0] for k in ("sale", "margin", "low", "out", "channels_on", "variant_count")), r["rows"][0].keys()
        r2 = c.get("/api/yp/products?limit=50&offset=50", headers=H).json()
        assert not {x["id"] for x in r["rows"]} & {x["id"] for x in r2["rows"]}, "sayfalar çakışmamalı"
    t("ürün listesi: sayım, sayfa, sıralama doğru; açıklama listede yok", a)

    def b():
        r = c.get("/api/yp/products?q=elbise&seg=az_stok&sort=fiyat_d&limit=200", headers=H).json()
        beklenen = [p for p in P if p["cat"] == "Elbise" and 0 < p["stock"] <= 5]
        assert r["total"] == len(beklenen), (r["total"], len(beklenen))
        fiyat = [x["sale"] for x in r["rows"]]
        assert fiyat == sorted(fiyat, reverse=True), "fiyata göre azalan sıralı olmalı"
        r = c.get("/api/yp/products?cat=G%C3%B6mlek&limit=1", headers=H).json()
        assert r["total"] == 150, r["total"]
        f = c.get("/api/yp/products/filters", headers=H).json()
        assert {"name": "Elbise", "n": 150} in f["cats"] and any(x["name"] == "Ada" and x["n"] == 300 for x in f["brands"]), f
        tam = c.get("/api/yp/products/p0001", headers=H).json()
        assert "uzun açıklama" in (tam.get("item") or tam)["desc"], "düzenleyici tam belgeyi almalı"
    t("ürün arama, süzgeç, kategori ve tek ürün", b)

    def d():
        r = c.get("/api/yp/orders?limit=40", headers=H).json()
        assert r["total"] == 250 and r["counts"]["hepsi"] == 250 and r["counts"]["iptal"] == 62, r["counts"]
        assert r["counts"]["acik"] == 63 + 63, r["counts"]
        assert r["sum"] == 25000.0, r["sum"]
        assert [x["seq"] for x in r["items"][:3]] == [250, 249, 248]
        r = c.get("/api/yp/orders?status=acik&limit=10&offset=10&sort=eski", headers=H).json()
        assert r["total"] == 126 and r["items"][0]["seq"] == 21, (r["total"], r["items"][0]["seq"])
        r = c.get("/api/yp/orders?q=(Veli) 12&limit=40", headers=H)
        assert r.status_code == 200, r.text
        assert any(x["no"] == "SP-00012" for x in r.json()["items"]), "parantezli arama çalışmalı"
        assert c.get("/api/yp/orders?q=*[&limit=5", headers=H).status_code == 200
        o = c.get("/api/yp/orders/report/ozet", headers=H).json()
        assert o["n"] == 188 and o["iptal"] == 62 and o["ciro"] == 18800.0, o
    t("sipariş listesi: sayım, toplam, sıra, sayfa, özel karakterli arama, özet", d)

    def e():
        r = c.get("/salon", headers={"Accept-Encoding": "gzip"})
        assert r.status_code == 200 and r.headers.get("content-encoding") == "gzip" and r.headers.get("etag"), r.headers
        assert "<html" in r.text[:2000].lower()
        r2 = c.get("/salon", headers={"If-None-Match": r.headers["etag"]})
        assert r2.status_code == 304, r2.status_code
    t("panel sayfası sıkıştırılmış ve tarayıcı önbelleğinden açılıyor", e)

print("OK", len(ok), "FAIL", len(bad))
for n, tb in bad:
    print("---", n); print(tb)
