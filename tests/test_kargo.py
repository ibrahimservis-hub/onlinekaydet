"""Navlungo: onaylı mağaza siparişi için gönderi, takip/durum geri yazımı, iptal, kapıda ödeme, depo siparişine dokunmama."""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []; S = {}
import shop_sync, kargo_hub
def t(n, f):
    try: f(); ok.append(n)
    except Exception as e: import traceback; bad.append((n, traceback.format_exc()[-700:]))
def tok(c, e, p): r = c.post("/api/auth/login", json={"email": e, "password": p}); assert r.status_code == 200, r.text; return {"Authorization": "Bearer " + r.json()["token"]}
CALLS = []; ST = {"code": 1, "login": 200}
async def fake_http(method, url, headers, body=None):
    CALLS.append((method, url, headers, body))
    if "navlungo.com" not in url: return 200, {}
    if url.endswith("/auth/api"): return (200, {"status": True, "data": {"token_type": "Bearer", "access_token": "JWT1", "expires_in": "2099-01-01 00:00:00"}}) if ST["login"] == 200 else (401, {"status": False, "error": "gecersiz"})
    if url.endswith("/post/create"): return 201, {"status": True, "data": {"post_number": "MFYS1", "reference_id": body["posts"][0]["reference_id"], "tracking_url": "https://t/MFYS1", "barcode_url": "https://b/MFYS1"}}
    if "/post/check/" in url: return 200, {"status": True, "data": {"post_number": "MFYS1", "carrier_tracking_code": "SRT999", "status": {"status_code": ST["code"]}}}
    if url.endswith("/post/cancel"): return 200, {"status": True}
    return 200, {}
shop_sync.HTTP["fn"] = fake_http
CFG = {"user": "u", "pass": "p", "carrier_id": "9", "adres_id": "150"}
with TestClient(s.app) as c:
    A = tok(c, "admin@servis.com", "admin123")
    r = c.post("/api/admin/firms", headers=A, json={"name": "Kargo Firma", "email": "kg@x.com", "password": "sifre12345", "package": "tam"}); assert r.status_code == 200, r.text
    F = r.json()["id"]; O = tok(c, "kg@x.com", "sifre12345")
    c.put("/api/site/features", headers=O, json={"shop_enabled": True})
    async def f0(): S["db"] = (await s.db.main().firms.find_one({"id": F}, {"_id": 0, "db": 1}))["db"]
    c.portal.call(f0)
    def run(fn):
        async def go():
            tk = s.tenant.set_firm(S["db"])
            try: return await fn(s.db)
            finally: s.tenant.reset(tk)
        return c.portal.call(go)
    def setcfg(cfg):
        async def go(): await s.db.firm(S["db"]).app_settings.update_one({"_id": "sp_modules"}, {"$set": {"config": {"navlungo": cfg}}}, upsert=True)
        c.portal.call(go)
    def order(no, st="onaylandi", pay="odendi", created=None, extra=None):
        async def go():
            d = {"id": "id-" + no, "order_no": no, "status": st, "external": False,
                 "customer": {"name": "Ali Veli", "phone": "05551112233", "email": "a@b.com", "city": "İstanbul", "district": "Kadıköy", "address": "Moda Cad. No 5 Daire 3"},
                 "items": [{"product_id": "x", "name": "Kupa", "sku": "K1", "qty": 1, "price": 100}], "total": 150, "payment": {"method": "kart", "status": pay},
                 "tracking_no": "", "carrier": "", "created_at": created or time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime(time.time() + 5)), "history": []}
            d.update(extra or {}); await s.db.firm(S["db"]).shop_orders.insert_one(d)
        c.portal.call(go)
    def get(no):
        async def go(): return await s.db.firm(S["db"]).shop_orders.find_one({"order_no": no}, {"_id": 0})
        return c.portal.call(go)
    kargo_hub._TOK.clear()
    setcfg(CFG)
    def eski():
        order("OLD-1", created="2020-01-01T00:00:00+00:00"); r = run(lambda db: kargo_hub.cevrim(db)); assert r["shipments"]["created"] == 0 and get("OLD-1").get("fulfillment") is None
    t("bagli_degilse_atlanir_eski_siparis_acilmaz", lambda: (setcfg({"user": "u"}), run(lambda db: kargo_hub.cevrim(db)), setcfg(CFG), eski()) and None)
    def ac():
        CALLS.clear(); order("SIP-1"); r = run(lambda db: kargo_hub.cevrim(db)); assert r["shipments"]["created"] == 1, r
        o = get("SIP-1"); assert o["tracking_no"] == "SRT999" and o["carrier"] == "Navlungo" and o["fulfillment"]["navlungo"]["tracking_url"] == "https://t/MFYS1", o
        m = [x for x in CALLS if x[1].endswith("/post/create")][0]; p = m[3]["posts"][0]
        assert m[2]["Authorization"] == "Bearer JWT1" and m[1].startswith("https://domestic-api.navlungo.com/v2.1/"), m[1]
        assert p["carrier_id"] == 9 and p["post_type"] == 2 and p["sender"] == {"addressId": 150} and p["cod_payment_type"] == "" and p["recipient"]["phone"] == "+905551112233", p
        assert p["reference_id"] == "SIP-1" and "price" not in p["post"] and p["post"]["package_count"] == 1, p
    t("gonderi_acilir_takip_siparise_yazilir", ac)
    def tekrar():
        CALLS.clear(); run(lambda db: kargo_hub.cevrim(db)); assert not [x for x in CALLS if x[1].endswith("/post/create")]
        assert len([x for x in CALLS if x[1].endswith("/auth/api")]) == 0, "token önbellekten"
    t("tekrar_acilmaz_token_onbellekten", tekrar)
    def durum():
        ST["code"] = 17; run(lambda db: kargo_hub.cevrim(db)); assert get("SIP-1")["status"] == "kargoda" and get("SIP-1")["tracking_no"] == "SRT999", get("SIP-1")
        ST["code"] = 2; run(lambda db: kargo_hub.cevrim(db)); assert get("SIP-1")["status"] == "teslim_edildi"
    t("durum_ve_tasiyici_takip_no_doner", durum)
    def kapida():
        CALLS.clear(); order("SIP-2", pay="kapida_tahsil"); run(lambda db: kargo_hub.cevrim(db))
        p = [x for x in CALLS if x[1].endswith("/post/create")][0][3]["posts"][0]; assert p["cod_payment_type"] == 1 and p["post"]["price"] == 150.0, p
    t("kapida_odeme_tutari_gonderilir", kapida)
    def iptal():
        ST["code"] = 1; CALLS.clear(); order("SIP-3"); run(lambda db: kargo_hub.cevrim(db))
        c.put("/api/shop/orders/id-SIP-3", headers=O, json={"status": "iptal"}); run(lambda db: kargo_hub.cevrim(db))
        x = [y for y in CALLS if y[1].endswith("/post/cancel")]; assert x and x[0][3] == {"post_number": "MFYS1"}, CALLS
        assert get("SIP-3")["fulfillment"]["navlungo"]["cancel_sent"] is True
    t("magaza_iptali_gonderiyi_iptal_eder", iptal)
    def depo():
        order("SIP-4", extra={"fulfillment": {"oplog": {"ref": "SIP-4"}}}); CALLS.clear(); run(lambda db: kargo_hub.cevrim(db))
        assert not [x for x in CALLS if x[1].endswith("/post/create")] and not get("SIP-4")["fulfillment"].get("navlungo")
    t("depoya_giden_siparise_dokunmaz", depo)
    def adres():
        order("SIP-5", extra={"customer": {"name": "A", "phone": "", "city": "", "district": "", "address": ""}}); r = run(lambda db: kargo_hub.cevrim(db))
        assert r["shipments"]["failed"] == 1 and "telefon" in get("SIP-5")["fulfillment"]["navlungo_err"]["error"]
    t("eksik_bilgi_hatasi_yazilir", adres)
    def katalog():
        import entegrasyon as en
        assert en.BY_ID["navlungo"]["can_test"] and not en.check("navlungo", {"user": "u", "pass": "p", "carrier_id": "x", "adres_id": "1"})[0]
        assert en.check("navlungo", {"user": "u", "pass": "p", "carrier_id": "9", "adres_id": "1"})[0]
        assert kargo_hub.base({"ortam": "test"}).startswith("https://domestic-api-qa.")
    t("katalog_ve_denetim", katalog)
print("OK", len(ok)); [print("HATA", n, "\n", m) for n, m in bad]
sys.exit(1 if bad else 0)
