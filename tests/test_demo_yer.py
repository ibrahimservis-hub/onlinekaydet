"""Veritabanı koleksiyon sınırı dolunca demo kaydı: 500 dönmez, yarım veri kalmaz, yer açılıp yeniden denenir, olmazsa talep düşer."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
from pymongo.errors import OperationFailure
import demo, yer, hiz
demo.IP_TEK = False
s = boot.server; db = s.db
HATA = OperationFailure("cannot create a new collection -- already using 500 collections of 500", 8000)
import sektor
asil = sektor.apply
def post(c, tel, sec="kombi"): return c.post("/api/public/demo", json={"name": "Sınır Deneme", "phone": tel, "sector": sec})
with TestClient(s.app, raise_server_exceptions=False) as c:
    run = c.portal.call
    async def dbs(): return set(await db._client.list_database_names())
    async def firma(): return await db.main().firms.count_documents({})
    async def hazirla():
        r = db._client[db._main + "_f_dolufirma0001"]
        await r.customers.insert_one({"id": "1"}); await r.shop_products.insert_one({"id": "1"})
        await r.create_collection("yp_returns"); await r.create_collection("bookings")
        await db.main().firms.insert_one({"id": "dolufirma0001", "db": r.name, "name": "Gerçek"})
        k = db._client[db._main + "_f_kayitsiz0001"]                 # firms kaydı yok ama verisi var: kalmalı
        await k.users.insert_one({"id": "1", "firm_owner": True, "created_at": "2026-01-01"}); await k.service_jobs.insert_one({"id": "1"})
        y = db._client[db._main + "_f_yarim00000001"]                # yarım kalmış açılış: gitmeli
        await y.users.insert_one({"id": "1", "firm_owner": True, "created_at": "2026-01-01"}); await y.brands.insert_one({"id": "1"})
        t = db._client[db._main + "_f_taze000000001"]                # şu an açılıyor olabilir: kalmalı
        await t.users.insert_one({"id": "1", "firm_owner": True, "created_at": demo._now()})
    run(hazirla)
    # 1) ilk denemede sınır, yer açılınca başarılı
    n = {"i": 0}
    async def bir(*a, **k):
        n["i"] += 1
        if n["i"] == 1: raise HATA
        return await asil(*a, **k)
    sektor.apply = bir
    r = post(c, "05321110001"); assert r.status_code == 200, r.text
    assert c.post("/api/auth/login", json={"email": r.json()["email"], "password": r.json()["password"]}).status_code == 200
    ad = run(dbs); m = db._main + "_f_"
    assert m + "yarim00000001" not in ad and {m + "dolufirma0001", m + "kayitsiz0001", m + "taze000000001"} <= ad, ad
    async def kol(): return set(await db._client[m + "dolufirma0001"].list_collection_names())
    assert run(kol) == {"customers", "shop_products", "bookings"}, run(kol)
    # 2) hep sınır: 500 yok, geride firma/veritabanı yok, talep düşer
    async def hep(*a, **k): raise HATA
    sektor.apply = hep
    d0, f0 = run(dbs), run(firma)
    r = post(c, "05321110002"); assert r.status_code == 409 and r.json()["talep"] is True, (r.status_code, r.text)
    assert run(dbs) == d0 and run(firma) == f0
    async def talep(): return await db.main().leads.find_one({"phone": {"$regex": "5321110002"}}, {"_id": 0})
    assert run(talep)["status"] == "yeni" and "AÇILAMADI" in run(talep)["note"]
    # 3) başka bir hata da 500 olmaz
    async def baska(*a, **k): raise RuntimeError("x")
    sektor.apply = baska
    assert post(c, "05321110003").status_code == 409
    sektor.apply = asil
    # 4) indeks kurulumu boş koleksiyon açmaz
    async def ix():
        d = db._client[m + "indeks0000001"]; await d.yp_orders.insert_one({"id": "1"}); await hiz._kur(d); return await d.list_collection_names()
    assert run(ix) == ["yp_orders"]
    # 5) sahip ekranı
    A = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": "admin@servis.com", "password": "admin123"}).json()["token"]}
    y = c.get("/api/admin/system", headers=A).json()["yer"]; assert y["koleksiyon"] > 0, y
    assert c.post("/api/admin/yer-ac", headers=A).status_code == 200
    c.cookies.clear(); assert c.post("/api/admin/yer-ac").status_code in (401, 403)
print("GEÇTİ")
