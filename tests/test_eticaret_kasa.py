"""Site mağazası siparişi teslim edilince kasaya bir kez girer, iptal edilince kasadan geri çıkar; cari satış kasaya girmez."""
import sys, os, asyncio
sys.path.insert(0, os.path.dirname(__file__)); import boot
import dis_siparis as D
from mongomock_motor import AsyncMongoMockClient
async def main():
    db = AsyncMongoMockClient()["t"]
    o = {"id": "o1", "order_no": "S-1001", "total": 750, "payment": {"method": "kapida_nakit"}}
    assert await D.eticaret_kasa(db, o, "teslim_edildi")
    assert not await D.eticaret_kasa(db, o, "teslim_edildi")
    rows = await db.yp_cash.find({}, {"_id": 0}).to_list(10)
    assert len(rows) == 1 and rows[0]["type"] == "in" and rows[0]["amount"] == 750 and rows[0]["method"] == "Nakit", rows
    await D.eticaret_kasa(db, o, "iptal"); await D.eticaret_kasa(db, o, "iptal")
    out = await db.yp_cash.find({"type": "out"}, {"_id": 0}).to_list(10)
    assert len(out) == 1 and out[0]["amount"] == 750, out
    c = {"id": "o2", "total": 300, "payment": {"method": "cari"}}
    assert not await D.eticaret_kasa(db, c, "teslim_edildi")
    print("OK 3 FAIL 0")
asyncio.run(main())
