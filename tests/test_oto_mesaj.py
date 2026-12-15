"""Doğum günü ve "sizi özledik" mesajları: yalnız açıkken, yalnız izinli müşteriye, dönem başına bir kez.

Gerçek SMS gönderilmez: otomatik_tara'ya sahte gönderici verilir.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from datetime import datetime, timedelta
from starlette.testclient import TestClient
import bildirim, tenant
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-900:]))
SIMDI = datetime(2026, 5, 14, 12, 0, tzinfo=bildirim.TR)
GIDEN = []
async def sahte(tel, metin, tur, ref):
    GIDEN.append((tel, metin, tur)); return True
with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Ali", "phone": "05524165757", "sector": "Kuaför"}).json()
    EMAIL = j["email"]
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": EMAIL, "password": j["password"]}).json()["token"]}
    async def fdb(): return (await s.db.main().firms.find_one({"login_email": EMAIL}, {"_id": 0, "db": 1}))["db"]
    DB = c.portal.call(fdb)
    def tara():
        async def k():
            tok = tenant.set_firm(DB)
            try: return await bildirim.otomatik_tara(s.db, gonder=sahte, simdi=SIMDI)
            finally: tenant.reset(tok)
        return c.portal.call(k)
    def ekle(kol, doc):
        async def k(): await s.db.firm(DB)[kol].insert_one(dict(doc))
        c.portal.call(k)
    # Müşteriler: biri izinli ve bugün doğum günü, biri izinsiz, biri izni kapalı
    c.put("/api/yp/customers/05321112233", headers=H, json={"name": "Ayşe Kaya", "birth": "14.05.1990", "sms_ok": True})
    c.put("/api/yp/customers/05321112244", headers=H, json={"name": "Mert Can", "birth": "1988-05-14"})
    c.put("/api/yp/customers/05321112255", headers=H, json={"name": "Deniz Ak", "birth": "14.05", "sms_ok": False})
    eski = (SIMDI.date() - timedelta(days=120)).isoformat()
    ekle("yp_orders", {"id": "o1", "status": "teslim", "created_at": eski + "T10:00:00", "customer": {"name": "Ayşe Kaya", "phone": "0532 111 22 33"}})
    ekle("yp_orders", {"id": "o2", "status": "teslim", "created_at": SIMDI.date().isoformat() + "T09:00:00", "customer": {"name": "Can", "phone": "05321112266"}})
    def m1():
        r = c.put("/api/yp/customers/05321112277", headers=H, json={"name": "X", "birth": "31.13.1990"})
        assert r.status_code == 422, r.text
        g = c.get("/api/yp/customers/05321112233", headers=H).json()["customer"]
        assert g["birth"] == "1990-05-14" and g["sms_ok"] is True, g
    t("doğum tarihi doğrulanır ve saklanır", m1)
    def m2():
        GIDEN.clear(); r = tara()
        assert r == {"dogum_gunu": 0, "tekrar_cagri": 0} and not GIDEN, (r, GIDEN)
    t("mesaj kapalıyken hiçbir şey gitmez", m2)
    def m3():
        r = c.put("/api/yp/notify/dogum_gunu", headers=H, json={"on": True, "channels": ["sms"], "yuzde": 15}); assert r.status_code == 200, r.text
        assert r.json()["item"]["oto"]["yuzde"] == 15
        GIDEN.clear(); r = tara()
        assert r["dogum_gunu"] == 1 and len(GIDEN) == 1, (r, GIDEN)
        tel, metin, _ = GIDEN[0]
        assert tel == "05321112233" and "{" not in metin, GIDEN
        async def k(): return await s.db.firm(DB).yp_camps.find_one({"label": "Doğum günü"}, {"_id": 0})
        camp = c.portal.call(k); assert camp and camp["gain"]["percent"] == 15 and camp["cond"]["code"] in metin, (camp, metin)
    t("doğum günü: yalnız izinli müşteriye, tek kullanımlık kodla", m3)
    def m4():
        GIDEN.clear(); tara(); assert not GIDEN, GIDEN
    t("aynı yıl ikinci kez gitmez", m4)
    def m5():
        assert c.put("/api/yp/notify/tekrar_cagri", headers=H, json={"gun": 10}).status_code == 422
        r = c.put("/api/yp/notify/tekrar_cagri", headers=H, json={"on": True, "channels": ["sms"], "gun": 90, "yuzde": 0}); assert r.status_code == 200, r.text
        GIDEN.clear(); r = tara()
        assert r["tekrar_cagri"] == 1 and GIDEN[0][0] == "05321112233", (r, GIDEN)
        assert "{" not in GIDEN[0][1] and "—" not in GIDEN[0][1], GIDEN
        GIDEN.clear(); tara(); assert not GIDEN, GIDEN
    t("sizi özledik: 90 günü geçen izinli müşteriye bir kez, kod kapalıysa koddan söz etmez", m5)
    def m6():
        gece = SIMDI.replace(hour=23)
        async def k():
            tok = tenant.set_firm(DB)
            try: return await bildirim.otomatik_tara(s.db, gonder=sahte, simdi=gece)
            finally: tenant.reset(tok)
        GIDEN.clear(); c.portal.call(k); assert not GIDEN
        assert bildirim._gun("29.02.2000") == "02-29" and bildirim._gun("abc") == ""
    t("gece gönderilmez; tarih biçimleri", m6)
print("OK", len(ok))
for n, e in bad: print("FAIL", n, e)
sys.exit(1 if bad else 0)
