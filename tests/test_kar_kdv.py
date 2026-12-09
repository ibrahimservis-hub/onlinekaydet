"""Kâr-zarar (usta primi gider sayılır) ve KDV raporu (hesaplanan/indirilecek/ödenecek) doğrulaması."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
from datetime import datetime, timedelta, timezone
s = boot.server; ok, bad = [], []
TR = timezone(timedelta(hours=3))
def t(n, f):
    try: f(); ok.append(n)
    except Exception as e: bad.append((n, repr(e)[:400]))
def tok(c, e, p): r = c.post("/api/auth/login", json={"email": e, "password": p}); assert r.status_code == 200, r.text; return {"Authorization": "Bearer " + r.json()["token"]}
today = datetime.now(TR).date(); month = today.strftime("%Y-%m"); ts = today.isoformat() + "T10:00:00+03:00"
with TestClient(s.app) as c:
    A = tok(c, "admin@servis.com", "admin123")
    r = c.post("/api/admin/firms", headers=A, json={"name": "Kar Test", "email": "kar@x.com", "password": "sifre12345", "package": "tam", "sector": "eticaret"}); assert r.status_code == 200, r.text
    F = r.json()["id"]; O = tok(c, "kar@x.com", "sifre12345")
    async def seed():
        f = await s.db.main().firms.find_one({"id": F}, {"_id": 0, "db": 1}); d = s.db.firm(f["db"])
        await d.service_jobs.insert_one({"id": "jk1", "job_number": "SRV-K1", "status": "tamamlandi", "customer_name": "Kar Müşteri", "total_amount": 1200, "collected_amount": 1200, "completed_at": ts, "collection_at": ts, "collection_log": []})
        await d.cash_transactions.insert_many([
            {"id": "k1", "type": "gelir", "amount": 1200.0, "job_id": "jk1", "date": ts, "description": "Servis Geliri"},
            {"id": "k2", "type": "teknisyen_prim", "amount": 960.0, "job_id": "jk1", "technician_id": "T9", "date": ts},
            {"id": "k3", "type": "teknisyen_borc", "amount": 240.0, "job_id": "jk1", "technician_id": "T9", "date": ts},
            {"id": "k4", "type": "gelir", "amount": 300.0, "date": ts, "description": "Manuel satış"},
            {"id": "k5", "type": "gider", "amount": 100.0, "category": "Kira", "date": ts, "has_invoice": False},
            {"id": "k6", "type": "gider", "amount": 120.0, "category": "Malzeme", "date": ts, "has_invoice": True, "vat_rate": 20.0, "invoice_no": "F-1"},
        ])
    c.portal.call(seed)
    def kar():
        r = c.get("/api/accounting/trends?months=3", headers=O); assert r.status_code == 200, r.text
        row = next(x for x in r.json()["months"] if x["month"] == month)
        assert row["income"] == 1500, row
        assert row["usta_primi"] == 960, row
        assert row["expense"] == 1180, row   # 100 kira + 120 malzeme + 960 usta primi (teknisyen_borc gider sayılmaz)
        assert row["net"] == 320, row
    t("kâr-zarar: usta primi gider olarak düşülür, borç kaydı gider sayılmaz", kar)
    def kdv():
        r = c.get("/api/finance/vat?month=" + month, headers=O); assert r.status_code == 200, r.text
        v = r.json()
        assert abs(v["sales"]["gross"] - 1500) < 0.01, v["sales"]
        assert abs(v["sales"]["vat"] - 250) < 0.5, v["sales"]       # 1500 KDV dahil, %20: 1500 - 1500/1.2
        assert abs(v["purchases"]["vat"] - 20) < 0.5, v["purchases"]  # faturalı 120 gider: 120 - 120/1.2
        assert abs(v["purchases"]["no_invoice_total"] - 100) < 0.01, v["purchases"]
        assert abs(v["payable"] - 230) < 0.5, v["payable"]
    t("KDV: hesaplanan, indirilecek ve ödenecek KDV doğru", kdv)
    def yetki():
        c.cookies.clear(); assert c.get("/api/finance/vat").status_code in (401, 403)
    t("KDV ve kâr-zarar yetkisiz erişime kapalı", yetki)
print("OK", len(ok)); [print(" +", n) for n in ok]
for n, e in bad: print(" FAIL", n, e)
sys.exit(1 if bad else 0)
