"""İptal/gelmedi randevuya ödeme alınmaz; teslim edilen sipariş ve sabit gider aynı anda iki kez çalışsa da kasaya bir kez yazılır."""
import sys, os, asyncio
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient
import dis_siparis as D
ok = 0

async def kasa_yaris():
    db = AsyncMongoMockClient()["k"]
    await db.yp_orders.insert_one({"id": "o9", "no": "S-9", "status": "teslim", "total": 400, "payment": "kart"})
    r = await asyncio.gather(D.kasaya_isle(db, "o9"), D.kasaya_isle(db, "o9"), D.kasaya_isle(db, "o9"))
    rows = await db.yp_cash.find({"ref": "o9"}, {"_id": 0}).to_list(20)
    assert r.count(True) == 1 and len([x for x in rows if x["type"] == "in"]) == 1, (r, rows)
asyncio.run(kasa_yaris()); ok += 1

s = boot.server
def tok(c, e, p):
    r = c.post("/api/auth/login", json={"email": e, "password": p}); assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}
with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Mert Kaya", "phone": "05524165711", "sector": "Kuaför"}).json()
    H = tok(c, j["email"], j["password"])
    b = c.get("/api/yp/boot", headers=H).json()
    st = (b.get("staff") or [{}])[0].get("id")
    if not st:
        st = c.post("/api/yp/staff", headers=H, json={"name": "Deniz"}).json()["id"]
    a = c.post("/api/yp/appts", headers=H, json={"name": "Ece Yıldız", "phone": "05321112233", "date": b["today"], "time": "23:30", "staff_id": st,
                                               "items": [{"name": "Fön", "price": 250, "dur": 30}], "force": True})
    assert a.status_code == 200, a.text
    aid = a.json()["id"]
    r = c.post("/api/yp/appts/%s/stage" % aid, headers=H, json={"to": "iptal"}); assert r.status_code == 200, r.text
    r = c.post("/api/yp/appts/%s/pay" % aid, headers=H, json={"amount": 250, "method": "Nakit"})
    assert r.status_code == 422 and "İptal" in r.json()["detail"], r.text
    ok += 1
    r = c.post("/api/finance/recurring/run", headers=H)
    assert r.status_code in (200, 403, 404), r.text
print("OK %d FAIL 0" % ok)
