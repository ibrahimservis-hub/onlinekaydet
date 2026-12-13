"""Sahip panelinden firma işi silinince işe bağlı kasa kayıtları da silinir, stoktan düşülen parçalar geri döner."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server
with TestClient(s.app) as c:
    A = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": "admin@servis.com", "password": "admin123"}).json()["token"]}
    r = c.post("/api/admin/firms", headers=A, json={"name": "Sil Firma", "email": "sil@x.com", "password": "sifre12345", "package": "tam"}); assert r.status_code == 200, r.text
    F = r.json()["id"]
    async def kur():
        f = await s.db.main().firms.find_one({"id": F}, {"_id": 0, "db": 1}); d = s.db.firm(f["db"])
        await d.spare_parts.insert_one({"id": "p1", "name": "Sensör", "stock_qty": 3})
        await d.service_jobs.insert_one({"id": "j1", "job_number": "S-1", "customer_name": "Ali", "status": "tamamlandi", "parts_used": [{"part_id": "p1", "qty": 2}]})
        await d.cash_transactions.insert_many([{"id": "t1", "job_id": "j1", "type": "gelir", "amount": 500}, {"id": "t2", "job_id": "j1", "type": "teknisyen_prim", "amount": 350}, {"id": "t3", "job_id": "", "type": "gider", "amount": 40}])
        return f["db"]
    DB = c.portal.call(kur)
    r = c.delete("/api/admin/firms/%s/jobs/j1" % F, headers=A); assert r.status_code == 200 and r.json()["reverted_cash_transactions"] == 2, r.text
    async def bak():
        d = s.db.firm(DB)
        return (await d.service_jobs.count_documents({}), [x["id"] for x in await d.cash_transactions.find({}, {"_id": 0}).to_list(10)], (await d.spare_parts.find_one({"id": "p1"}))["stock_qty"])
    n, kalan, stok = c.portal.call(bak)
    assert n == 0 and kalan == ["t3"] and stok == 5, (n, kalan, stok)
    assert c.delete("/api/admin/firms/%s/jobs/j1" % F, headers=A).status_code == 404
print("OK 1 FAIL 0")
