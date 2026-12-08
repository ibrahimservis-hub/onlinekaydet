"""E-ticaret altyapısı: Shopify (GraphQL), WooCommerce (REST), ikas (GraphQL) — sipariş çekme, stok düşme, iptalde geri gelme, stok/fiyat gönderimi."""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []; S = {}
import shop_sync, markets_hub, eticaret_hub
def t(n, f):
    try: f(); ok.append(n)
    except Exception as e: import traceback; bad.append((n, traceback.format_exc()[-700:]))
def tok(c, e, p): r = c.post("/api/auth/login", json={"email": e, "password": p}); assert r.status_code == 200, r.text; return {"Authorization": "Bearer " + r.json()["token"]}
CALLS = []; DATA = {"shop": [], "woo": [], "ikas": [], "ozon": []}
def now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 120))
async def fake_http(method, url, headers, body=None):
    CALLS.append((method, url, headers, body))
    if "myshopify.com" in url and "graphql" in url:
        q = body["query"]
        if "orders(" in q: return 200, {"data": {"orders": {"nodes": DATA["shop"]}}}
        if "productVariants(" in q: return 200, {"data": {"productVariants": {"nodes": [{"id": "gid://shopify/ProductVariant/1", "sku": "SH-1", "product": {"id": "gid://shopify/Product/9"}, "inventoryItem": {"id": "gid://shopify/InventoryItem/5"}}]}}}
        if "locations(" in q: return 200, {"data": {"locations": {"nodes": [{"id": "gid://shopify/Location/3"}]}}}
        if "inventorySetQuantities" in q: return 200, {"data": {"inventorySetQuantities": {"userErrors": []}}}
        if "productVariantsBulkUpdate" in q: return 200, {"data": {"productVariantsBulkUpdate": {"userErrors": []}}}
    if "/wp-json/wc/v3/orders" in url: return 200, DATA["woo"]
    if "/wp-json/wc/v3/products?sku=" in url: return 200, [{"id": 41, "parent_id": 0}]
    if "/wp-json/wc/v3/products/" in url and method == "PUT": return 200, {"id": 41}
    if "api-seller.ozon.ru" in url:
        if "/v3/posting/fbs/list" in url: return 200, {"result": {"postings": DATA["ozon"], "has_next": False}}
        if "/v1/warehouse/list" in url: return 200, {"result": [{"warehouse_id": 2222, "name": "FBS"}]}
        if "/v2/products/stocks" in url: return 200, {"result": [{"offer_id": x["offer_id"], "updated": True, "errors": []} for x in body["stocks"]]}
    if "oauth/token" in url: return 200, {"access_token": "IKTOK", "expires_in": 3600}
    if "api.myikas.com" in url: return 200, {"data": {"listOrder": {"data": DATA["ikas"]}}}
    return 200, {}
shop_sync.HTTP["fn"] = fake_http
with TestClient(s.app) as c:
    A = tok(c, "admin@servis.com", "admin123")
    r = c.post("/api/admin/firms", headers=A, json={"name": "Eticaret Firma", "email": "ec@x.com", "password": "sifre12345", "package": "tam"}); assert r.status_code == 200, r.text
    F = r.json()["id"]; O = tok(c, "ec@x.com", "sifre12345")
    c.put("/api/site/features", headers=O, json={"shop_enabled": True})
    def setcfg():
        async def go():
            f = await s.db.main().firms.find_one({"id": F}, {"_id": 0, "db": 1}); S["db"] = f["db"]
            await s.db.firm(f["db"]).app_settings.update_one({"_id": "sp_modules"}, {"$set": {"config": {
                "shopify": {"shop_domain": "demo", "access_token": "shpat_x", "fiyat_gonder": "1"},
                "woocommerce": {"site_url": "https://demo.com/", "api_key": "ck_1", "api_secret": "cs_1"},
                "ikas": {"store": "demo", "client_id": "ci", "client_secret": "cs"},
                "ozon": {"client_id": "777", "api_key": "OZKEY", "kur": "0.4"}}}}, upsert=True)
        c.portal.call(go)
    setcfg()
    def prod(sku):
        r = c.post("/api/shop/products", headers=O, json={"name": "Kupa " + sku, "brand": "B", "price": 100, "stock": 10, "sku": sku, "barcode": "", "kdv": 20,
                "description": "Açıklama metni en az otuz karakter olmalıdır tamam.", "images": ["https://x.com/a.jpg"]}); assert r.status_code == 200, r.text; return r.json()["id"]
    def stock(pid):
        async def go(): return (await s.db.firm(S["db"]).shop_products.find_one({"id": pid}, {"_id": 0, "stock": 1}))["stock"]
        return c.portal.call(go)
    S["sh"] = prod("SH-1"); S["wc"] = prod("WC-1"); S["ik"] = prod("IK-1"); S["oz"] = prod("OZ-1")
    def shop_order(st="UNFULFILLED", cancelled=None):
        return {"id": "gid://o/1", "name": "#1001", "createdAt": now(), "cancelledAt": cancelled, "displayFinancialStatus": "PAID", "displayFulfillmentStatus": st, "email": "a@b.com", "phone": "",
                "totalPriceSet": {"shopMoney": {"amount": "200.00"}}, "customer": {"firstName": "Ali", "lastName": "Veli", "email": "a@b.com", "phone": None},
                "shippingAddress": {"name": "Ali Veli", "address1": "Cadde 1", "address2": None, "city": "Çankaya", "province": "Ankara", "phone": "5551112233"},
                "lineItems": {"nodes": [{"sku": "SH-1", "title": "Kupa", "quantity": 2, "originalUnitPriceSet": {"shopMoney": {"amount": "100.00"}}}]}}
    def sh_pull():
        DATA["shop"] = []; c.post("/api/admin/market/shopify/pull-orders", headers=O)
        DATA["shop"] = [shop_order()]
        j = c.post("/api/admin/market/shopify/pull-orders", headers=O).json(); assert j["new"] == 1, j
        assert stock(S["sh"]) == 8, stock(S["sh"])
        g = [x for x in CALLS if "graphql" in x[1]][-1]; assert g[2]["X-Shopify-Access-Token"] == "shpat_x" and "demo.myshopify.com" in g[1], g
    t("Shopify siparişi gelir, stok düşer, anahtar ve adres doğru", sh_pull)
    def sh_cancel():
        DATA["shop"] = [shop_order(cancelled="2026-12-08T10:00:00Z")]
        c.post("/api/admin/market/shopify/pull-orders", headers=O); assert stock(S["sh"]) == 10, stock(S["sh"])
    t("Shopify iptalinde stok geri gelir", sh_cancel)
    def sh_push():
        CALLS.clear()
        async def go():
            c_ = await shop_sync.market_cfg(s.db.firm(S["db"]), "shopify")
            p = await s.db.firm(S["db"]).shop_products.find_one({"id": S["sh"]}, {"_id": 0})
            import shop_channels as ch
            return await eticaret_hub.push("shopify", c_, [u for u in ch.units(p, "shopify")])
        code, data = c.portal.call(go); assert code == 200 and data["updated"] == 1, (code, data)
        inv = next(x for x in CALLS if "inventorySetQuantities" in x[3]["query"])[3]["variables"]["i"]["quantities"][0]
        assert inv == {"inventoryItemId": "gid://shopify/InventoryItem/5", "locationId": "gid://shopify/Location/3", "quantity": 10}, inv
        pr = next(x for x in CALLS if "productVariantsBulkUpdate" in x[3]["query"])[3]["variables"]; assert pr["v"][0]["price"] == "100.00", pr
    t("Shopify stok ve fiyat gönderimi (envanter miktarı, konum, fiyat)", sh_push)
    def wc():
        DATA["woo"] = []; c.post("/api/admin/market/woocommerce/pull-orders", headers=O)
        DATA["woo"] = [{"id": 77, "number": "77", "status": "processing", "total": "300.00", "date_created_gmt": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() + 120)),
                        "billing": {"first_name": "Ay", "last_name": "Se", "email": "w@x.com", "phone": "5559998877", "address_1": "Sk 2", "city": "Kadıköy", "state": "İstanbul"}, "shipping": {},
                        "line_items": [{"sku": "WC-1", "name": "Kupa", "quantity": 3, "price": 100}]}]
        j = c.post("/api/admin/market/woocommerce/pull-orders", headers=O).json(); assert j["new"] == 1, j
        assert stock(S["wc"]) == 7, stock(S["wc"])
        g = [x for x in CALLS if "/wc/v3/orders" in x[1]][-1]; assert g[2]["Authorization"].startswith("Basic ") and "demo.com/wp-json" in g[1], g
        DATA["woo"][0]["status"] = "cancelled"; c.post("/api/admin/market/woocommerce/pull-orders", headers=O); assert stock(S["wc"]) == 10, stock(S["wc"])
    t("WooCommerce siparişi gelir, stok düşer, iptalde geri gelir", wc)
    def wc_push():
        CALLS.clear()
        async def go():
            c_ = await shop_sync.market_cfg(s.db.firm(S["db"]), "woocommerce")
            p = await s.db.firm(S["db"]).shop_products.find_one({"id": S["wc"]}, {"_id": 0})
            import shop_channels as ch
            return await eticaret_hub.push("woocommerce", c_, [u for u in ch.units(p, "woocommerce")])
        code, data = c.portal.call(go); assert code == 200 and data["updated"] == 1, (code, data)
        put = next(x for x in CALLS if x[0] == "PUT"); assert put[1].endswith("/products/41") and put[3]["stock_quantity"] == 10 and put[3]["manage_stock"] is True, put
    t("WooCommerce stok gönderimi SKU ile ürünü bulup günceller", wc_push)
    def ik():
        DATA["ikas"] = []; c.post("/api/admin/market/ikas/pull-orders", headers=O)
        DATA["ikas"] = [{"id": "i1", "orderNumber": "1055", "status": "CREATED", "orderPackageStatus": "UNFULFILLED", "orderedAt": int((time.time() + 120) * 1000), "totalFinalPrice": 100,
                         "customer": {"firstName": "Can", "lastName": "Y", "email": "i@x.com", "phone": ""}, "shippingAddress": {"firstName": "Can", "lastName": "Y", "phone": "5550001122", "addressLine1": "Mah 3", "addressLine2": "", "city": {"name": "İzmir"}, "district": {"name": "Konak"}},
                         "orderLineItems": [{"quantity": 1, "finalPrice": 100, "variant": {"sku": "IK-1", "name": "Kupa"}}]}]
        j = c.post("/api/admin/market/ikas/pull-orders", headers=O).json(); assert j["new"] == 1, j
        assert stock(S["ik"]) == 9, stock(S["ik"])
        g = [x for x in CALLS if "api.myikas.com" in x[1]][-1]; assert g[2]["Authorization"] == "Bearer IKTOK", g
        DATA["ikas"][0]["status"] = "CANCELLED"; c.post("/api/admin/market/ikas/pull-orders", headers=O); assert stock(S["ik"]) == 10, stock(S["ik"])
    t("ikas siparişi gelir, stok düşer, iptalde geri gelir", ik)
    def oz():
        DATA["ozon"] = []; c.post("/api/admin/market/ozon/pull-orders", headers=O)
        DATA["ozon"] = [{"posting_number": "0001-1", "status": "awaiting_packaging", "in_process_at": now(), "products": [{"offer_id": "OZ-1", "name": "Kupa", "price": "500.00", "quantity": 2, "sku": 1}],
                         "customer": {"name": "Ivan", "phone": "7000", "address": {"city": "Moskva", "district": "Tverskoy", "address_tail": "ul 1"}}}]
        j = c.post("/api/admin/market/ozon/pull-orders", headers=O).json(); assert j["new"] == 1, j
        assert stock(S["oz"]) == 8, stock(S["oz"])
        g = [x for x in CALLS if "/v3/posting/fbs/list" in x[1]][-1]; assert g[2]["Client-Id"] == "777" and g[2]["Api-Key"] == "OZKEY", g
        DATA["ozon"][0]["status"] = "cancelled"; c.post("/api/admin/market/ozon/pull-orders", headers=O); assert stock(S["oz"]) == 10, stock(S["oz"])
    t("Ozon siparişi gelir (Client-Id/Api-Key), stok düşer, iptalde geri gelir", oz)
    def oz_push():
        CALLS.clear()
        async def go():
            c_ = await shop_sync.market_cfg(s.db.firm(S["db"]), "ozon")
            p = await s.db.firm(S["db"]).shop_products.find_one({"id": S["oz"]}, {"_id": 0})
            import shop_channels as ch
            return await eticaret_hub.push("ozon", c_, [u for u in ch.units(p, "ozon")])
        code, data = c.portal.call(go); assert code == 200 and data["updated"] == 1, (code, data)
        b = next(x for x in CALLS if "/v2/products/stocks" in x[1])[3]["stocks"][0]; assert b == {"offer_id": "OZ-1", "stock": 10, "warehouse_id": 2222}, b
    t("Ozon stok gönderimi: ilk depo bulunur, offer_id ile yazılır", oz_push)
    def listed():
        r = c.get("/api/admin/market/status", headers=O)
        ids = {x["id"]: x for x in (r.json().get("markets") or r.json())} if r.status_code == 200 else {}
        assert {"shopify", "woocommerce", "ikas", "ozon"} <= set(ids) and ids["shopify"]["connected"], ids.keys()
    t("pazaryeri durum listesinde üç platform bağlı görünür", listed)
    def katalog():
        r = c.get("/api/yp/integrations", headers=O); assert r.status_code == 200, r.text
        j = r.json(); items = j.get("items") or j; ids = {x["id"] for x in items}
        assert {"shopify", "woocommerce", "ikas", "ticimax", "tsoft", "ozon", "temu_global", "aliexpress", "teknosa", "boyner", "ecza1"} <= ids, ids
    t("entegrasyon kataloğunda e-ticaret grubu (5 platform) var", katalog)
print("\nGEÇTİ" if not bad else "\nHATA", f"{len(ok)}/{len(ok)+len(bad)}")
for n in ok: print(" +", n)
for n, e in bad: print(" -", n, e)
