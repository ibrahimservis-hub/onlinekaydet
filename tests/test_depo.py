"""Depo (Oplog): onaylı mağaza siparişi depoya gider, durum/takip döner, iptal iletilir, stok isteğe bağlı işlenir; eski sipariş gönderilmez."""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []; S = {}
import shop_sync, depo_hub
def t(n, f):
    try: f(); ok.append(n)
    except Exception as e: import traceback; bad.append((n, traceback.format_exc()[-700:]))
def tok(c, e, p): r = c.post("/api/auth/login", json={"email": e, "password": p}); assert r.status_code == 200, r.text; return {"Authorization": "Bearer " + r.json()["token"]}
CALLS = []; ST = {"state": "Created", "track": "", "fail_order": False}
async def fake_http(method, url, headers, body=None):
    CALLS.append((method, url, headers, body))
    if "oplog.one" not in url: return 200, {}
    if url.endswith("/Products/BulkUpsert"): return 200, {}
    if url.endswith("/openapi/v1/SalesOrders") and method == "POST":
        return (400, {"error": "district"}) if ST["fail_order"] else (200, {})
    if "/SalesOrders/" in url and method == "GET": return 200, {"state": ST["state"], "shippingInfo": {"shippingTrackingId": ST["track"], "shippingCompany": "Yurtiçi"}}
    if url.endswith(":cancel"): return 200, {}
    if url.endswith("/Stocks"): return 200, {"items": [{"sku": "DP-1", "availableStock": 7}], "count": 1, "offset": 0, "dataSetCount": 3}
    return 200, {}
shop_sync.HTTP["fn"] = fake_http
with TestClient(s.app) as c:
    A = tok(c, "admin@servis.com", "admin123")
    r = c.post("/api/admin/firms", headers=A, json={"name": "Depo Firma", "email": "dp@x.com", "password": "sifre12345", "package": "tam"}); assert r.status_code == 200, r.text
    F = r.json()["id"]; O = tok(c, "dp@x.com", "sifre12345")
    c.put("/api/site/features", headers=O, json={"shop_enabled": True})
    def firma():
        async def go():
            f = await s.db.main().firms.find_one({"id": F}, {"_id": 0, "db": 1}); S["db"] = f["db"]
        c.portal.call(go)
    firma()
    def run(coro_fn):
        async def go():
            tk = s.tenant.set_firm(S["db"])
            try: return await coro_fn(s.db)
            finally: s.tenant.reset(tk)
        return c.portal.call(go)
    def setcfg(cfg):
        async def go(): await s.db.firm(S["db"]).app_settings.update_one({"_id": "sp_modules"}, {"$set": {"config": {"oplog": cfg}}}, upsert=True)
        c.portal.call(go)
    def prod(sku):
        r = c.post("/api/shop/products", headers=O, json={"name": "Kupa " + sku, "brand": "B", "price": 100, "stock": 10, "sku": sku, "barcode": "", "kdv": 20,
                "description": "Açıklama metni en az otuz karakter olmalıdır tamam.", "images": ["https://x.com/a.jpg"]}); assert r.status_code == 200, r.text; return r.json()["id"]
    def order(no, pid, st="onaylandi", email="a@b.com", created=None, ext=False):
        async def go():
            d = s.db.firm(S["db"])
            await d.shop_orders.insert_one({"id": "id-" + no, "order_no": no, "status": st, "external": ext,
                "customer": {"name": "Ali Veli Yılmaz", "phone": "0555 111 22 33", "email": email, "city": "Ankara", "district": "Çankaya", "address": "Atatürk Bulvarı No 5 Daire 3"},
                "items": [{"product_id": pid, "name": "Kupa", "sku": "DP-1", "qty": 2, "price": 100, "line_total": 200}], "total": 200, "payment": {"method": "kart", "status": "odendi"},
                "tracking_no": "", "carrier": "", "created_at": created or time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime(time.time() + 5)), "history": []})
        c.portal.call(go)
    def get(no):
        async def go(): return await s.db.firm(S["db"]).shop_orders.find_one({"order_no": no}, {"_id": 0})
        return c.portal.call(go)
    P = prod("DP-1")
    t("bagli_degil_atlanir", lambda: (setcfg({}), run(lambda db: depo_hub.cevrim(db))) and None)
    setcfg({"tenant_id": "T1", "token": "TKN", "stok_cek": "1"})
    def baslat():                                   # sayaç başlar; öncesi gönderilmez
        order("ESKI-1", P, created="2020-01-01T00:00:00+00:00")
        r = run(lambda db: depo_hub.cevrim(db)); assert r["orders"]["sent"] == 0, r
        assert get("ESKI-1").get("fulfillment") is None
    t("eski_siparis_gonderilmez", baslat)
    def gonder():
        CALLS.clear(); order("SIP-100", P)
        r = run(lambda db: depo_hub.cevrim(db)); assert r["orders"]["sent"] == 1, r
        o = get("SIP-100"); assert o["fulfillment"]["oplog"]["ref"] == "SIP-100", o
        m = [x for x in CALLS if x[0] == "POST" and x[1].endswith("/openapi/v1/SalesOrders")][0]
        assert m[2]["X-Tenant-Id"] == "T1" and m[2]["Authorization"] == "Bearer TKN", m[2]
        b = m[3]; assert b["customer"]["phone"] == "+905551112233" and b["lineItems"][0] == {"amountInOrder": 2, "sku": "DP-1", "productSalePrice": 100.0, "currency": "TRY"}, b
        assert b["payment"]["paymentOption"] == "Paid" and b["cargo"]["cargoType"] == "RegularDelivery" and b["shippingAddress"]["district"] == "Çankaya", b
        u = [x for x in CALLS if x[1].endswith("/Products/BulkUpsert")][0]; assert isinstance(u[3], list) and u[3][0]["sku"] == "DP-1" and u[3][0]["type"] == "Product", u[3]
        assert [x for x in CALLS if x[1].startswith("https://api.oplog.one/")], "canlı adres"
    t("siparis_depoya_gider", gonder)
    def tekrar():
        CALLS.clear(); run(lambda db: depo_hub.cevrim(db)); assert not [x for x in CALLS if x[0] == "POST" and x[1].endswith("/SalesOrders")], "ikinci kez gönderilmemeli"
    t("ikinci_kez_gonderilmez", tekrar)
    def durum():
        ST.update(state="Picked"); run(lambda db: depo_hub.cevrim(db)); assert get("SIP-100")["status"] == "hazirlaniyor", get("SIP-100")["status"]
        ST.update(state="Shipped", track="TRK123"); run(lambda db: depo_hub.cevrim(db)); o = get("SIP-100")
        assert o["status"] == "kargoda" and o["tracking_no"] == "TRK123" and o["carrier"] == "Yurtiçi", o
        ST.update(state="Delivered"); run(lambda db: depo_hub.cevrim(db)); assert get("SIP-100")["status"] == "teslim_edildi"
    t("durum_ve_takip_panele_doner", durum)
    def geri_gitmez():
        ST.update(state="Picked"); order("SIP-101", P, st="kargoda")
        async def zorla(db): await db.shop_orders.update_one({"order_no": "SIP-101"}, {"$set": {"fulfillment.oplog": {"ref": "SIP-101", "state": "Created"}}})
        run(zorla); run(lambda db: depo_hub.cevrim(db)); assert get("SIP-101")["status"] == "kargoda"
    t("depo_gecmis_durumu_ilerlemisi_geri_almaz", geri_gitmez)
    def iptal():
        CALLS.clear(); ST.update(state="Created"); order("SIP-102", P); run(lambda db: depo_hub.cevrim(db))
        c.put("/api/shop/orders/id-SIP-102", headers=O, json={"status": "iptal"}); run(lambda db: depo_hub.cevrim(db))
        assert [x for x in CALLS if x[1].endswith("/SalesOrders/SIP-102:cancel") and x[0] == "PUT"], [x[1] for x in CALLS]
        assert get("SIP-102")["fulfillment"]["oplog"]["cancel_sent"] is True
    t("magaza_iptali_depoya_iletilir", iptal)
    def eposta_yok():
        order("SIP-103", P, email=""); r = run(lambda db: depo_hub.cevrim(db)); o = get("SIP-103")
        assert r["orders"]["failed"] == 1 and "e-posta" in o["fulfillment"]["oplog_err"]["error"] and not o["fulfillment"].get("oplog"), o
        setcfg({"tenant_id": "T1", "token": "TKN", "varsayilan_eposta": "depo@firma.com"}); r = run(lambda db: depo_hub.cevrim(db)); assert r["orders"]["sent"] == 1, r
    t("eposta_yoksa_hata_sonra_varsayilanla_gider", eposta_yok)
    def pazaryeri_hic():
        order("TY-1", P, ext=True); CALLS.clear(); run(lambda db: depo_hub.cevrim(db)); assert get("TY-1").get("fulfillment") is None
    t("pazaryeri_siparisi_gonderilmez", pazaryeri_hic)
    def hata_sinir():
        ST["fail_order"] = True; order("SIP-104", P)
        for _ in range(5): run(lambda db: depo_hub.cevrim(db))
        o = get("SIP-104"); assert o["fulfillment"]["oplog_err"]["attempts"] == depo_hub.MAX_DENEME, o["fulfillment"]; ST["fail_order"] = False
    t("hatali_siparis_sinirli_denenir", hata_sinir)
    def stok():
        setcfg({"tenant_id": "T1", "token": "TKN", "stok_cek": "1"}); r = run(lambda db: depo_hub.cevrim(db)); assert r["stock"]["read"] == 1 and r["stock"]["remaining"] == 2, r["stock"]
        async def go(): return (await s.db.firm(S["db"]).shop_products.find_one({"id": P}, {"_id": 0, "stock": 1}))["stock"]
        assert c.portal.call(go) == 7
        setcfg({"tenant_id": "T1", "token": "TKN"}); assert run(lambda db: depo_hub.stok_isle(db, {"tenant_id": "T1", "token": "TKN"}))["skipped"]
    t("stok_ayar_aciksa_islenir_kismi_okuma_bildirilir", stok)
    def staging():
        assert depo_hub.base({"ortam": "staging"}) == "https://api.staging.oplog.one" and depo_hub.base({}) == "https://api.oplog.one"
        assert depo_hub.referans("SIP_9 /x") == "SIP-9--x" and len(depo_hub.referans("A" * 50)) == 30
    t("adresler_ve_referans", staging)
    def katalog():
        import entegrasyon as en
        assert en.BY_ID["oplog"]["group"] == "depo" and en.BY_ID["hepsilojistik"]["group"] == "depo"
        ok_, e = en.check("oplog", {"tenant_id": "T", "token": "x", "ortam": "garip"}); assert not ok_ and "Ortam" in e
        ok_, e = en.check("oplog", {"tenant_id": "T", "token": "x"}); assert ok_, e
        import sp_ext; assert "oplog" in sp_ext.MODULE_IDS and "oplog" in sp_ext.CONFIG_FIELDS
    t("katalog_ve_denetim", katalog)
print("OK", len(ok)); [print("HATA", n, "\n", m) for n, m in bad]
sys.exit(1 if bad else 0)
