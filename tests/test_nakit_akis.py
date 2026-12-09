"""Nakit akış tahmini: açılış kasası, usta payı, çek/senet, sabit gider, maaş ve haftalık koşan bakiye."""
import sys, os, math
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
today = datetime.now(TR).date()
with TestClient(s.app) as c:
    A = tok(c, "admin@servis.com", "admin123")
    r = c.post("/api/admin/firms", headers=A, json={"name": "Nakit Test", "email": "nakit@x.com", "password": "sifre12345", "package": "tam", "sector": "eticaret"}); assert r.status_code == 200, r.text
    F = r.json()["id"]; O = tok(c, "nakit@x.com", "sifre12345")
    async def seed():
        f = await s.db.main().firms.find_one({"id": F}, {"_id": 0, "db": 1}); d = s.db.firm(f["db"])
        await d.accounts.insert_one({"id": "acc1", "name": "Kasa", "type": "kasa", "opening_balance": 5000.0, "is_default": True, "is_active": True, "created_at": "2026-01-01"})
        await d.cash_transactions.insert_many([
            {"id": "g1", "type": "gelir", "amount": 1000.0, "account_id": "acc1", "date": today.isoformat() + "T09:00:00+03:00", "description": "manuel"},
            {"id": "u1", "type": "teknisyen_borc", "amount": 800.0, "technician_id": "T1", "date": today.isoformat() + "T09:00:00+03:00"},
            {"id": "u2", "type": "teknisyen_odeme", "amount": 300.0, "technician_id": "T1", "account_id": "acc1", "date": today.isoformat() + "T09:00:00+03:00"},
        ])
        await d.cek_senet.insert_one({"id": "c1", "direction": "borc", "status": "bekliyor", "amount": 400.0, "due": (today + timedelta(days=10)).isoformat(), "party": "Tedarikçi"})
        await d.recurring_expenses.insert_one({"id": "r1", "title": "Kira", "amount": 200.0, "day_of_month": (today + timedelta(days=3)).day, "is_active": True, "category": "Kira"})
        await d.staff.insert_one({"id": "s1", "name": "Ayşe", "salary": 1000.0, "is_active": True})
    c.portal.call(seed)
    holder = {}
    def fc():
        r = c.get("/api/accounting/nakit-akis?days=90&vade_gun=30&maas_gun=%d" % (today + timedelta(days=20)).day, headers=O); assert r.status_code == 200, r.text
        holder["j"] = r.json(); return holder["j"]
    def acilis():
        assert abs(fc()["opening"] - 6300) < 0.01, holder["j"]["opening"]
    t("açılış kasası: hesap açılışı + manuel gelir + usta ödemesi", acilis)
    def kinds():
        j = holder["j"]; k = {}
        for it in j["items"]: k.setdefault(it["kind"], []).append(it)
        assert "usta_borc" in k and abs(k["usta_borc"][0]["amount"] - 500) < 0.01, k.get("usta_borc")
        assert k["usta_borc"][0]["date"] == (today + timedelta(days=30)).isoformat()
        assert "cek_borc" in k and k["cek_borc"][0]["amount"] == -400
        assert k["cek_borc"][0]["date"] == (today + timedelta(days=10)).isoformat()
        assert "sabit_gider" in k and k["sabit_gider"][0]["amount"] == -200
        assert "maas" in k and k["maas"][0]["amount"] == -1000
        assert "cek_alacak" not in k and "tahsilat" not in k, "müşteri veresiye/portföy alacağı kasa girişi sayılmamalı"
    t("tahmin kalemleri: usta payı, çek, sabit gider, maaş; müşteri veresiyesi girişe girmez", lambda: (fc(), kinds()))
    def kovalar():
        j = holder["j"]; b = j["buckets"]
        assert len(b) == math.ceil(90 / 7) == 13, len(b)
        assert b[1]["out"] == 400 or any(x["out"] >= 400 for x in b[:2]), b[:2]
        tin = round(sum(x["in"] for x in b), 2); tout = round(sum(x["out"] for x in b), 2)
        assert abs(tin - j["in_total"]) < 0.01 and abs(tout - j["out_total"]) < 0.01
        assert abs(j["closing"] - (j["opening"] + tin - tout)) < 0.02, (j["closing"], j["opening"], tin, tout)
        run = j["opening"]
        for x in b:
            run = round(run + x["net"], 2); assert abs(run - x["closing"]) < 0.02, (run, x)
    t("haftalık kovalar: giriş/çıkış toplamları ve koşan bakiye tutarlı", kovalar)
    def risk():
        j = holder["j"]
        assert j["risk_week"] is None and j["lowest"]["amount"] > 0, j["lowest"]
        assert j["assumptions"]["vade_gun"] == 30 and len(j["assumptions"]["notlar"]) >= 3
    t("risk yok, varsayımlar ve notlar döner", risk)
    def yetki():
        c.cookies.clear(); r = c.get("/api/accounting/nakit-akis"); assert r.status_code in (401, 403), r.status_code
    t("yetkisiz erişim reddedilir", yetki)
print("OK", len(ok)); [print(" +", n) for n in ok]
for n, e in bad: print(" FAIL", n, e)
sys.exit(1 if bad else 0)
