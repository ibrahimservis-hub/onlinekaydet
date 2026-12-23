"""Sahip, açılamamış demo başvurusunu Talepler'den tek dokunuşla tamamlar; giriş bilgisi çalışır, çift hesap açılmaz."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; db = s.db
with TestClient(s.app) as c:
    run = c.portal.call
    A = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": "admin@servis.com", "password": "admin123"}).json()["token"]}
    async def ekle():
        await db.main().leads.insert_one({"id": "L1", "name": "Berat Soyadı", "phone": "5321112233", "firm": "Demo Teknik", "sector": __import__("sektor").SECTORS["klima"]["name"],
                                          "form": "demo-hesabi", "status": "yeni", "note": "Demo hesabı AÇILAMADI", "src": {}, "extra": {}, "created_at": "2026-12-23T13:04:00+00:00"})
    run(ekle)
    async def ekle2(): await db.main().leads.insert_one({"id": "L2", "name": "Berat Soyadı", "phone": "5321112233", "form": "demo-hesabi", "status": "yeni", "note": "Demo hesabı AÇILAMADI", "created_at": "2026-12-23T13:15:00+00:00"})
    run(ekle2)
    c.cookies.clear(); assert c.post("/api/admin/leads/L1/hesap-ac").status_code in (401, 403)
    r = c.post("/api/admin/leads/L1/hesap-ac", headers=A, json={}); assert r.status_code == 200, r.text; r = r.json()
    g = lambda e, p: c.post("/api/auth/login", json={"email": e, "password": p}).status_code
    assert g(r["email"], r["password"]) == 200
    assert r["email"] == "berat-soyadi@hesap.onlinekaydet.com", r["email"]
    ls = c.get("/api/admin/talepler", headers=A).json()["leads"]; assert len(ls) == 2 and all(x["status"] == "demo" and x["firm_id"] and "AÇILAMADI" not in x["note"] for x in ls), ls
    v = c.post("/api/admin/leads/L1/hesap-ac", headers=A, json={}).json(); assert v["var"] and v["email"] == r["email"] and "password" not in v
    y = c.post("/api/admin/leads/L1/hesap-ac", headers=A, json={"sifre_yenile": True}).json(); assert y["email"] == r["email"]
    assert g(r["email"], r["password"]) == 401 and g(y["email"], y["password"]) == 200
    async def say(): return await db.main().firms.count_documents({})
    assert run(say) == 1
    c.cookies.clear(); F = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": y["email"], "password": y["password"]}).json()["token"]}
    c.cookies.clear(); assert c.post("/api/admin/leads/L1/hesap-ac", headers=F, json={}).status_code == 403
    # SMS açıksa bilgi kendiliğinden gider, kayıtta şifre maskeli durur
    import notify; giden = []
    async def ayar(d): return {"provider": "netgsm"}
    async def yolla(d, k, tel, metin, **kw): giden.append((tel, metin, kw.get("store_text"))); return {"status": "sent"}
    notify.get_settings, notify.send = ayar, yolla
    async def ekle3(): await db.main().leads.insert_one({"id": "L3", "name": "Ayşe Öz", "phone": "5329998877", "sector": "kombi", "form": "demo-hesabi", "status": "yeni", "note": "x", "created_at": "2026-12-23T13:15:00+00:00"})
    run(ekle3); z = c.post("/api/admin/leads/L3/hesap-ac", headers=A, json={}).json()
    assert z["sms"] is True and z["password"] in giden[-1][1] and z["password"] not in giden[-1][2], (z, giden)
print("GEÇTİ")
