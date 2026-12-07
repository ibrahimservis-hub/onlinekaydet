"""Etsy: sipariş çekme (receipts), TL çevirisi, stok gönderimi (envanter oku -> miktarı değiştir -> yaz), yenileme anahtarının saklanması."""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []; S = {}
import shop_sync, markets_hub
def t(n, f):
    try: f(); ok.append(n)
    except Exception as e: import traceback; bad.append((n, traceback.format_exc()[-700:]))
def tok(c, e, p): r = c.post("/api/auth/login", json={"email": e, "password": p}); assert r.status_code == 200, r.text; return {"Authorization": "Bearer " + r.json()["token"]}
CALLS = []; RECEIPTS = {"results": []}
INV = {"products": [{"product_id": 1, "sku": "ET-1", "is_deleted": False, "property_values": [], "offerings": [{"offering_id": 9, "quantity": 5, "is_enabled": True, "is_deleted": False,
        "price": {"amount": 2500, "divisor": 100, "currency_code": "USD"}}]}], "price_on_property": [], "quantity_on_property": [], "sku_on_property": []}
async def fake_http(method, url, headers, body=None):
    CALLS.append((method, url, headers, body))
    if "oauth/token" in url: return 200, {"access_token": "ETOK", "refresh_token": "RT2", "expires_in": 3600}
    if "/receipts" in url: return 200, {"count": len(RECEIPTS["results"]), "results": RECEIPTS["results"]}
    if "/shops/" in url and "/listings" in url: return 200, {"results": [{"listing_id": 777, "inventory": {"products": [{"sku": "ET-1"}]}}]}
    if "/inventory" in url and method == "GET": return 200, INV
    if "/inventory" in url and method == "PUT": return 200, {"ok": True}
    return 200, {}
shop_sync.HTTP["fn"] = fake_http
markets_hub._ETOK.clear(); markets_hub._ESKU.clear()
with TestClient(s.app) as c:
    A = tok(c, "admin@servis.com", "admin123")
    r = c.post("/api/admin/firms", headers=A, json={"name": "Etsy Firma", "email": "et@x.com", "password": "sifre12345", "package": "tam"}); assert r.status_code == 200, r.text
    F = r.json()["id"]; O = tok(c, "et@x.com", "sifre12345")
    c.put("/api/site/features", headers=O, json={"shop_enabled": True})
    def setcfg():
        async def go():
            f = await s.db.main().firms.find_one({"id": F}, {"_id": 0, "db": 1}); S["db"] = f["db"]
            await s.db.firm(f["db"]).app_settings.update_one({"_id": "sp_modules"}, {"$set": {"config": {"etsy": {"api_key": "KS", "api_secret": "SH", "shop_id": "555", "refresh_token": "RT1", "kur": "35"}}}}, upsert=True)
        c.portal.call(go)
    setcfg()
    def prod():
        r = c.post("/api/shop/products", headers=O, json={"name": "Seramik Kupa", "brand": "B", "price": 900, "stock": 10, "sku": "ET-1", "barcode": "", "kdv": 20,
                "description": "Açıklama metni en az otuz karakter olmalıdır tamam.", "images": ["https://x.com/a.jpg"]}); assert r.status_code == 200, r.text; S["pid"] = r.json()["id"]
    t("ürün oluşturulur", prod)
    def stock():
        async def go(): return (await s.db.firm(S["db"]).shop_products.find_one({"id": S["pid"]}, {"_id": 0, "stock": 1}))["stock"]
        return c.portal.call(go)
    def receipt(no, qty, **k):
        return {"receipt_id": no, "name": "Jane Doe", "buyer_email": "j@x.com", "status": "paid", "is_shipped": False, "first_line": "1 Main St", "city": "Austin", "state": "TX",
                "created_timestamp": int(time.time()) + 60, "grandtotal": {"amount": 3000 * qty, "divisor": 100, "currency_code": "USD"},
                "transactions": [{"title": "Mug", "sku": "ET-1", "quantity": qty, "price": {"amount": 3000, "divisor": 100, "currency_code": "USD"}}], **k}
    def pull1():
        RECEIPTS["results"] = []
        r = c.post("/api/admin/market/etsy/pull-orders", headers=O); assert r.status_code == 200, r.text
        RECEIPTS["results"] = [receipt(9001, 2)]
        j = c.post("/api/admin/market/etsy/pull-orders", headers=O).json(); assert j["new"] == 1, j
        assert stock() == 8, stock()
        g = [x for x in CALLS if "/receipts" in x[1]][-1]
        assert g[2]["x-api-key"] == "KS:SH" and g[2]["Authorization"] == "Bearer ETOK", g[2]
    t("Etsy siparişi gelir, stok düşer, x-api-key ve Bearer gider", pull1)
    def tl():
        rows = c.get("/api/shop/orders", headers=O).json(); rows = rows.get("rows", rows) if isinstance(rows, dict) else rows
        o = next(x for x in rows if x["order_no"] == "ET-9001"); assert o["source"] == "etsy" and abs(float(o["total"]) - 2100.0) < 0.01, o
    t("tutar kurla TL'ye çevrilir (60 USD x 35)", tl)
    def persist():
        async def go():
            d = await s.db.firm(S["db"]).app_settings.find_one({"_id": "sp_modules"}, {"_id": 0}); return d["config"]["etsy"]["refresh_token"]
        assert c.portal.call(go) == "RT2", "yenilenen refresh token saklanmalı"
    t("yenilenen refresh token ayara geri yazılır", persist)
    def cancel():
        RECEIPTS["results"] = [receipt(9001, 2, status="canceled")]
        c.post("/api/admin/market/etsy/pull-orders", headers=O); assert stock() == 10, stock()
    t("iptalde stok geri gelir", cancel)
    def push():
        CALLS.clear()
        async def go():
            c_ = await shop_sync.market_cfg(s.db.firm(S["db"]), "etsy")
            p = await s.db.firm(S["db"]).shop_products.find_one({"id": S["pid"]}, {"_id": 0})
            import shop_channels as ch
            return await markets_hub.etsy_push(c_, [u for u in ch.units(p, "etsy")])
        code, data = c.portal.call(go); assert code == 200 and data["updated"] == 1, (code, data)
        put = next(x for x in CALLS if x[0] == "PUT"); b = put[3]
        assert put[1].endswith("/listings/777/inventory") and b["products"][0]["sku"] == "ET-1", put
        o = b["products"][0]["offerings"][0]; assert o["quantity"] == 10 and o["price"] == 25.0, o
    t("stok: envanter okunur, miktar değişir, fiyat korunur, tamamı geri yazılır", push)
    def oauth():
        from urllib.parse import urlparse, parse_qs
        r = c.get("/api/admin/market/etsy/oauth-url", headers=O); assert r.status_code == 200, r.text
        q = parse_qs(urlparse(r.json()["url"]).query)
        assert q["code_challenge_method"] == ["S256"] and q["client_id"] == ["KS"] and "transactions_w" in q["scope"][0], q
        CALLS.clear()
        async def tokfake(method, url, headers, body=None):
            CALLS.append((method, url, headers, body))
            if "oauth/token" in url: return 200, {"access_token": "42.abc", "refresh_token": "RT9", "expires_in": 3600}
            if "/users/42/shops" in url: return 200, {"shop_id": 777001, "shop_name": "X"}
            return 200, {}
        shop_sync.HTTP["fn"] = tokfake
        rr = c.get("/api/public/etsy/oauth/callback", params={"code": "CODE1", "state": q["state"][0]}); assert "bağlandı" in rr.text, rr.text[:300]
        tk = next(x for x in CALLS if "oauth/token" in x[1])[3]["__form__"]; assert tk["grant_type"] == "authorization_code" and tk["code_verifier"] and tk["code"] == "CODE1", tk
        async def go():
            d = await s.db.firm(S["db"]).app_settings.find_one({"_id": "sp_modules"}, {"_id": 0}); return d["config"]["etsy"]
        e = c.portal.call(go); assert e["refresh_token"] == "RT9" and e["shop_id"] == "777001" and e["api_key"] == "KS", e
        bad_ = c.get("/api/public/etsy/oauth/callback", params={"code": "X", "state": "bozuk"}); assert "süresi doldu" in bad_.text
        shop_sync.HTTP["fn"] = fake_http
    t("Etsy ile bağlan: PKCE adresi, geri dönüşte token alınır, shop_id ve refresh token yazılır, bozuk state reddedilir", oauth)
print("\nGEÇTİ" if not bad else "\nHATA", f"{len(ok)}/{len(ok)+len(bad)}")
for n in ok: print(" +", n)
for n, e in bad: print(" -", n, e)
