"""Slack / Teams ekip bildirimi: adres denetimi (SSRF), yük biçimi, olay süzgeci, notify_owner ve push_admins bağlantısı, Test et düğmesi."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []; S = {}
import shop_sync, ekip_bildirim, notify, entg_probe
def t(n, f):
    try: f(); ok.append(n)
    except Exception as e: import traceback; bad.append((n, traceback.format_exc()[-700:]))
def tok(c, e, p): r = c.post("/api/auth/login", json={"email": e, "password": p}); assert r.status_code == 200, r.text; return {"Authorization": "Bearer " + r.json()["token"]}
CALLS = []
async def fake_http(method, url, headers, body=None):
    CALLS.append((method, url, headers, body)); return 200, {"raw": "ok"}
shop_sync.HTTP["fn"] = fake_http
SL = "https://hooks.slack.com/services/T000/B000/XXXX"; TM = "https://prod-12.westeurope.logic.azure.com:443/workflows/abc"
def adres():
    assert ekip_bildirim.valid_url("slack", SL) and ekip_bildirim.valid_url("teams", TM)
    for bad_ in ("http://hooks.slack.com/x", "https://evil.com/hooks.slack.com", "https://hooks.slack.com.evil.com/x", "https://127.0.0.1/x", "file:///etc/passwd"):
        assert not ekip_bildirim.valid_url("slack", bad_), bad_
    assert not ekip_bildirim.valid_url("teams", SL)
t("adres denetimi: yalnız Slack/Teams alan adları, https", adres)
def yuk():
    p = ekip_bildirim.payload("slack", "Yeni sipariş", "Mağaza"); assert p["text"].startswith("*Mağaza*") and "Yeni sipariş" in p["text"], p
    q = ekip_bildirim.payload("teams", "Yeni sipariş", "Mağaza"); card = q["attachments"][0]
    assert card["contentType"] == "application/vnd.microsoft.card.adaptive" and card["content"]["body"][1]["text"] == "Yeni sipariş", q
t("Slack metin, Teams uyarlanabilir kart biçimi", yuk)
def suzgec():
    assert ekip_bildirim.wants({}, "low_stock") and ekip_bildirim.wants({"olaylar": "stok, hata"}, "low_stock")
    assert not ekip_bildirim.wants({"olaylar": "stok"}, "shop_order") and ekip_bildirim.wants({"olaylar": "siparis"}, "shop_order")
t("olay süzgeci: boş = hepsi, seçilince yalnız o grup", suzgec)
with TestClient(s.app) as c:
    A = tok(c, "admin@servis.com", "admin123")
    r = c.post("/api/admin/firms", headers=A, json={"name": "Ekip Firma", "email": "ek@x.com", "password": "sifre12345", "package": "tam"}); assert r.status_code == 200, r.text
    F = r.json()["id"]; O = tok(c, "ek@x.com", "sifre12345")
    async def dbf():
        f = await s.db.main().firms.find_one({"id": F}, {"_id": 0, "db": 1}); return s.db.firm(f["db"])
    def cfg(**k):
        async def go():
            d = await dbf(); await d.app_settings.update_one({"_id": "sp_modules"}, {"$set": {"config": k}}, upsert=True)
        c.portal.call(go)
    cfg(slack={"webhook_url": SL, "olaylar": "siparis,stok"}, teams={"webhook_url": TM})
    def owner():
        CALLS.clear()
        async def go(): d = await dbf(); return await notify.notify_owner(d, "Yeni Trendyol siparişi TY-1: 250.00 TL", kind="shop_order")
        c.portal.call(go)
        urls = [x[1] for x in CALLS]; assert SL in urls and TM in urls, urls
        sl = next(x for x in CALLS if x[1] == SL)[3]; assert "TY-1" in sl["text"], sl
    t("notify_owner sipariş: hem Slack hem Teams'e gider", owner)
    def filtre():
        CALLS.clear()
        async def go(): d = await dbf(); return await notify.notify_owner(d, "Sunucu hatası: x", kind="error")
        c.portal.call(go)
        urls = [x[1] for x in CALLS]; assert SL not in urls and TM in urls, urls
    t("hata bildirimi olaylarda yoksa Slack'e gitmez, süzgeçsiz Teams'e gider", filtre)
    def push():
        CALLS.clear()
        async def go(): d = await dbf(); return await notify.push_admins(d, "Yeni online mağaza siparişi", "Ali · 2 ürün · 400 TL")
        c.portal.call(go)
        sl = next(x for x in CALLS if x[1] == SL)[3]; assert "Ali" in sl["text"] and "Yeni online mağaza siparişi" in sl["text"], sl
    t("push_admins (site siparişi) kanala düşer", push)
    def bozuk():
        CALLS.clear(); cfg(slack={"webhook_url": "https://evil.com/x"})
        async def go(): d = await dbf(); return await notify.notify_owner(d, "x", kind="shop_order")
        c.portal.call(go); assert not [x for x in CALLS if "evil.com" in x[1]], CALLS
    t("geçersiz adrese hiç istek atılmaz", bozuk)
    def katalog():
        r = c.get("/api/yp/integrations", headers=O); assert r.status_code == 200, r.text
        j = r.json(); items = j.get("items") or j; ids = {x["id"] for x in items}; assert {"slack", "teams"} <= ids, ids
        r = c.put("/api/yp/integrations/slack", headers=O, json={"keys": {"webhook_url": "https://x.com/y"}, "on": True})
        r2 = c.post("/api/yp/integrations/slack/test", headers=O); assert r2.status_code in (200, 422) and not (r2.json().get("ok")), r2.text
    t("kataloğda Slack/Teams var; yanlış adres Test et'te reddedilir", katalog)
    def probe():
        sent = []
        class R: status_code = 200
        entg_probe._istek = lambda m, u, **k: (sent.append((m, u, k)), R())[1]
        okk, err, msg = entg_probe._ekip({"keys": {"webhook_url": SL}}, "slack"); assert okk and sent[0][1] == SL and "text" in sent[0][2]["json"], (okk, err, sent)
        okk, err, _ = entg_probe._ekip({"keys": {"webhook_url": "https://evil.com"}}, "teams"); assert not okk
    t("Test et: kanala deneme mesajı atar, kötü adresi reddeder", probe)
print("\nGEÇTİ" if not bad else "\nHATA", f"{len(ok)}/{len(ok)+len(bad)}")
for n in ok: print(" +", n)
for n, e in bad: print(" -", n, e)
