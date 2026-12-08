"""Beymen: sipariş çekme (Basic kimlik, shipmentLines, shipmentStatus), stok düşümü ve iade, stok/fiyat gönderimi (barkoddan ürün kimliği), durum bildirimi, bağlantı denemesi."""
import sys, os, time, base64
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []; S = {}
import shop_sync, markets_hub
def t(n, f):
    try: f(); ok.append(n)
    except Exception: import traceback; bad.append((n, traceback.format_exc()[-800:]))
def tok(c, e, p): r = c.post("/api/auth/login", json={"email": e, "password": p}); assert r.status_code == 200, r.text; return {"Authorization": "Bearer " + r.json()["token"]}
CALLS = []; ORDERS = {"items": [], "pageCount": 1}; FAIL = {"shipment": False}
async def fake_http(method, url, headers, body=None):
    CALLS.append((method, url, headers, body))
    if method == "GET" and "/orders" in url: return 200, {"items": ORDERS["items"], "page": 0, "pageCount": ORDERS["pageCount"], "total": len(ORDERS["items"])}
    if method == "GET" and "/products?" in url and "barcode=BY-1" in url: return 200, {"items": [{"id": "guid-1", "barcode": "BY-1"}], "pageCount": 1}
    if method == "GET" and "/products?" in url: return 200, {"items": [], "pageCount": 0}
    if "/shipment/status" in url and FAIL["shipment"]: return 400, {"message": "Geçersiz kargo kodu"}
    return 202, {}
shop_sync.HTTP["fn"] = fake_http
def sip(no, durum, qty=2, **k):
    return {"id": "ord-%s" % no, "orderNumber": str(no), "mpOrderId": "mp-%s" % no, "shipmentStatus": durum, "customerName": "Ayşe Kaya", "totalAmount": 1800.0 * qty / 2,
            "orderDate": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() + 60)),
            "shipmentAddress": {"customerName": "Ayşe Kaya", "address": "Cad. 1", "city": "İstanbul", "district": "Kadıköy", "phone": "05320000000", "email": "a@x.com"},
            "shipmentLines": [{"id": "l1", "status": "Yeni Sipariş", "productId": "guid-1", "quantity": qty, "price": 900.0, "product": {"name": "Keten Gömlek", "barcode": "BY-1", "stockCode": "BY-1"}}], **k}
with TestClient(s.app) as c:
    A = tok(c, "admin@servis.com", "admin123")
    r = c.post("/api/admin/firms", headers=A, json={"name": "Beymen Firma", "email": "by@x.com", "password": "sifre12345", "package": "tam"}); assert r.status_code == 200, r.text
    F = r.json()["id"]; O = tok(c, "by@x.com", "sifre12345")
    c.put("/api/site/features", headers=O, json={"shop_enabled": True})
    async def setcfg():
        f = await s.db.main().firms.find_one({"id": F}, {"_id": 0, "db": 1}); S["db"] = f["db"]
        await s.db.firm(f["db"]).app_settings.update_one({"_id": "sp_modules"}, {"$set": {"config": {"beymen": {"api_key": "KEY", "api_secret": "PASS", "kargo_kodu": "YRTICI"}}}}, upsert=True)
    c.portal.call(setcfg)
    r = c.post("/api/shop/products", headers=O, json={"name": "Keten Gömlek", "brand": "B", "price": 900, "stock": 10, "sku": "BY-1", "barcode": "", "kdv": 20,
            "description": "Açıklama metni en az otuz karakter olmalıdır tamam.", "images": ["https://x.com/a.jpg"]}); assert r.status_code == 200, r.text; S["pid"] = r.json()["id"]
    def stock():
        async def go(): return (await s.db.firm(S["db"]).shop_products.find_one({"id": S["pid"]}, {"_id": 0, "stock": 1}))["stock"]
        return c.portal.call(go)
    def pull1():
        ORDERS["items"] = []
        assert c.post("/api/admin/market/beymen/pull-orders", headers=O).status_code == 200
        ORDERS["items"] = [sip(7001, 1)]
        j = c.post("/api/admin/market/beymen/pull-orders", headers=O).json(); assert j["new"] == 1, j
        assert stock() == 8, stock()
        g = [x for x in CALLS if x[0] == "GET" and "/orders" in x[1]][-1]
        assert g[1].startswith("https://partner-api.beymen.com/orders?size=50"), g[1]
        assert g[2]["Authorization"] == "Basic " + base64.b64encode(b"KEY:PASS").decode(), g[2]
    t("Beymen siparişi gelir, stok düşer, Basic kimlik ve canlı adres kullanılır", pull1)
    def liste():
        rows = c.get("/api/shop/orders", headers=O).json(); rows = rows.get("rows", rows) if isinstance(rows, dict) else rows
        o = next(x for x in rows if x["order_no"] == "BY-7001")
        assert o["source"] == "beymen" and o["status"] == "onaylandi" and abs(float(o["total"]) - 1800.0) < 0.01, o
        assert o["customer"]["name"] == "Ayşe Kaya" and o["customer"]["city"] == "İstanbul" and o["customer"]["phone"] == "05320000000", o["customer"]
        assert o["items"][0]["sku"] == "BY-1" and o["items"][0]["qty"] == 2, o["items"]
    t("sipariş listesine müşteri, adres, kalem ve tutar doğru yazılır", liste)
    def durum():
        ORDERS["items"] = [sip(7001, 4)]
        c.post("/api/admin/market/beymen/pull-orders", headers=O)
        rows = c.get("/api/shop/orders", headers=O).json(); rows = rows.get("rows", rows) if isinstance(rows, dict) else rows
        assert next(x for x in rows if x["order_no"] == "BY-7001")["status"] == "kargoda"
        assert stock() == 8, "ikinci çekimde stok tekrar düşmemeli"
    t("shipmentStatus 4 = kargoda; aynı sipariş stoğu ikinci kez düşürmez", durum)
    def iptal():
        ORDERS["items"] = [sip(7001, 16)]
        c.post("/api/admin/market/beymen/pull-orders", headers=O); assert stock() == 10, stock()
    t("iptal (16) stoğu geri verir", iptal)
    def sayfa():
        ORDERS["items"] = [sip(7002, 1, qty=1)]; ORDERS["pageCount"] = 3; CALLS.clear()
        c.post("/api/admin/market/beymen/pull-orders", headers=O)
        n = len([x for x in CALLS if x[0] == "GET" and "/orders?" in x[1]]); assert n == 3, n
        ORDERS["pageCount"] = 1
    t("birden çok sayfa varsa sayfalar gezilir", sayfa)
    def push_stok():
        CALLS.clear()
        async def go():
            c_ = await shop_sync.market_cfg(s.db.firm(S["db"]), "beymen")
            p = await s.db.firm(S["db"]).shop_products.find_one({"id": S["pid"]}, {"_id": 0})
            import shop_channels as ch
            return await markets_hub.beymen_push(c_, [u for u in ch.units(p, "beymen")])
        code, data = c.portal.call(go); assert code == 200 and data["updated"] == 1 and data["not_found"] == [], (code, data)
        put = next(x for x in CALLS if x[0] == "PUT")
        assert put[1] == "https://partner-api.beymen.com/products/guid-1/price-stock", put[1]
        assert put[3] == {"stockRequest": {"stock": {"count": stock()}}}, put[3]
    t("yalnız stok: barkoddan ürün kimliği bulunur, ürün başına PUT price-stock gider", push_stok)
    def push_fiyat():
        CALLS.clear()
        async def go():
            await s.db.firm(S["db"]).app_settings.update_one({"_id": "sp_modules"}, {"$set": {"config.beymen.fiyat_gonder": "1"}})
            c_ = await shop_sync.market_cfg(s.db.firm(S["db"]), "beymen")
            p = await s.db.firm(S["db"]).shop_products.find_one({"id": S["pid"]}, {"_id": 0})
            import shop_channels as ch
            return await markets_hub.beymen_push(c_, [u for u in ch.units(p, "beymen")])
        code, data = c.portal.call(go); assert code == 200, (code, data)
        post = next(x for x in CALLS if x[0] == "POST"); it = post[3]["items"][0]
        assert post[1].endswith("/batch/products/price-stock") and it["productId"] == "guid-1" and it["platformPrice"] == 900.0 and it["salesPrice"] >= it["platformPrice"], post
    t("fiyatla birlikte: toplu price-stock, satış fiyatı >= platform fiyatı", push_fiyat)
    def bulunamayan():
        async def go():
            c_ = await shop_sync.market_cfg(s.db.firm(S["db"]), "beymen")
            return await markets_hub.beymen_push(c_, [{"barcode": "YOK-9", "sku": "YOK-9", "stock": 3, "price": 10}])
        code, data = c.portal.call(go); assert code == 200 and data["updated"] == 0 and data["not_found"] == ["YOK-9"], data
    t("Beymen'de olmayan barkod atlanır ve bildirilir", bulunamayan)
    def d_ep():
        ORDERS["items"] = [sip(7003, 1, qty=1)]; c.post("/api/admin/market/beymen/pull-orders", headers=O); CALLS.clear()
        r = c.post("/api/admin/market/beymen/siparis/BY-7003/durum", headers=O, json={"durum": "hazirlaniyor"}); assert r.status_code == 200, r.text
        assert CALLS[-1][0] == "PUT" and CALLS[-1][1] == "https://partner-api.beymen.com/orders/ord-7003/status/picking", CALLS[-1]
        r = c.post("/api/admin/market/beymen/siparis/BY-7003/durum", headers=O, json={"durum": "kargoda", "takip_no": "TRK1"}); assert r.status_code == 200, r.text
        x = CALLS[-1]; assert x[1].endswith("/orders/ord-7003/shipment/status") and x[3] == {"trackingNumber": "TRK1", "cargoCompanyCode": "YRTICI", "status": 4}, x
        rows = c.get("/api/shop/orders", headers=O).json(); rows = rows.get("rows", rows) if isinstance(rows, dict) else rows
        o = next(x for x in rows if x["order_no"] == "BY-7003"); assert o["status"] == "kargoda" and o["tracking_no"] == "TRK1", o
    t("durum: hazırlanıyor = picking; kargoda = shipment/status (takip no ve kargo kodu); panel de güncellenir", d_ep)
    def d_hata():
        FAIL["shipment"] = True
        r = c.post("/api/admin/market/beymen/siparis/BY-7003/durum", headers=O, json={"durum": "teslim", "takip_no": "TRK1"}); assert r.status_code == 502, r.text
        rows = c.get("/api/shop/orders", headers=O).json(); rows = rows.get("rows", rows) if isinstance(rows, dict) else rows
        assert next(x for x in rows if x["order_no"] == "BY-7003")["status"] == "kargoda", "Beymen reddedince panel değişmemeli"
        r = c.post("/api/admin/market/beymen/siparis/BY-7003/durum", headers=O, json={"durum": "kargoda"}); assert r.status_code in (422, 502), r.text
        FAIL["shipment"] = False
    t("Beymen reddederse panel durumu değişmez; takip numarasız kargoya verilmez", d_hata)
    def d_iptal():
        CALLS.clear()
        r = c.post("/api/admin/market/beymen/siparis/BY-7003/durum", headers=O, json={"durum": "iptal"}); assert r.status_code == 200, r.text
        x = CALLS[-1]; assert x[1].endswith("/orders/ord-7003/status/cancel"), x
        assert x[3]["products"][0] == {"productId": "guid-1", "quantity": 1, "cancelReasonStatus": 2, "shipmentLineStatus": 32}, x[3]
    t("iptal: stok yok nedeniyle (2), shipmentLineStatus 32 ile bildirilir", d_iptal)
    def probe():
        import entg_probe, requests
        got = {}
        class R:
            status_code = 200
        def fk(m, u, **kw):
            got.update(u=u, h=kw.get("headers")); return R()
        old = entg_probe._istek; entg_probe._istek = fk
        try:
            okk, err, msg = entg_probe._beymen({"keys": {"api_key": "K", "api_secret": "P", "env": "test"}})
            assert okk and got["u"] == "https://stage-partner-api.beymen.com/products", got
            R.status_code = 401
            okk, err, msg = entg_probe._beymen({"keys": {"api_key": "K", "api_secret": "x"}}); assert not okk and "kabul edilmedi" in err
        finally: entg_probe._istek = old
    t("bağlantı denemesi yalnız ürün listesini okur; test ortamı ve yanlış şifre ayrımı", probe)
    def katalog():
        import entegrasyon
        b = [x for x in entegrasyon.CATALOG if x["id"] == "beymen"][0]
        assert not b["desc"].startswith("Hazırlanıyor") and b["can_test"] and [f["key"] for f in b["fields"]][:2] == ["api_key", "api_secret"], b
    t("katalogda Beymen artık canlı olarak listelenir", katalog)
print("OK %d" % len(ok)) if not bad else [print("HATA", n, "\n", m) for n, m in bad]
sys.exit(1 if bad else 0)
