"""Müşteri cari hesabı: bakiye, açılış bakiyesi, tarih aralıklı ekstre, CSV ve dönem kilidi."""
import sys, os, uuid
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
from datetime import datetime, timezone
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception as e: bad.append((n, repr(e)[:500]))
def tok(c, e, p): r = c.post("/api/auth/login", json={"email": e, "password": p}); assert r.status_code == 200, r.text; return {"Authorization": "Bearer " + r.json()["token"]}
with TestClient(s.app) as c:
    A = tok(c, "admin@servis.com", "admin123")
    r = c.post("/api/admin/firms", headers=A, json={"name": "Cari Test", "email": "cari@x.com", "password": "sifre12345", "package": "tam", "sector": "eticaret"}); assert r.status_code == 200, r.text
    F = r.json()["id"]; O = tok(c, "cari@x.com", "sifre12345")
    KEY = "t5301112233"
    async def seed():
        f = await s.db.main().firms.find_one({"id": F}, {"_id": 0, "db": 1})
        d = s.db.firm(f["db"])
        await d.service_jobs.insert_many([
            {"id": "j1", "job_number": "SRV-1", "status": "tamamlandi", "customer_name": "Ayşe Yılmaz", "customer_phone": "0530 111 22 33", "total_amount": 1000, "collected_amount": 700, "completed_at": "2026-10-05T10:00:00+03:00", "collection_at": "2026-10-20T10:00:00+03:00",
             "collection_log": [{"id": "x1", "at": "2026-10-10T09:00:00+03:00", "amount": 300, "mode": "tahsilat", "note": "nakit"}, {"id": "x2", "at": "2026-10-20T10:00:00+03:00", "amount": 400, "mode": "tahsilat", "note": ""}]},
            {"id": "j2", "job_number": "SRV-2", "status": "tamamlandi", "customer_name": "Ayşe Yılmaz", "customer_phone": "05301112233", "total_amount": 500, "collected_amount": 0, "completed_at": "2026-11-02T10:00:00+03:00"},
            {"id": "j3", "job_number": "SRV-3", "status": "tamamlandi", "customer_name": "Mehmet Demir", "customer_phone": "05320000000", "total_amount": 800, "collected_amount": 800, "completed_at": "2026-11-03T10:00:00+03:00", "collection_at": "2026-11-03T12:00:00+03:00"},
        ])
    c.portal.call(seed)
    def liste():
        r = c.get("/api/accounting/musteri-cari", headers=O); assert r.status_code == 200, r.text
        rows = {x["key"]: x for x in r.json()["rows"]}
        assert rows[KEY]["borc"] == 1500 and rows[KEY]["tahsilat"] == 700 and rows[KEY]["bakiye"] == 800, rows[KEY]
        assert "t5320000000" not in rows, "kapanmış bakiye (0) listede olmamalı"
        assert r.json()["alacak"] == 800
    t("cari listesi: borç, tahsilat, bakiye; telefon biçimi farklı olsa da tek müşteri", liste)
    def ekstre():
        r = c.get("/api/accounting/musteri-cari/%s/ekstre" % KEY, headers=O); assert r.status_code == 200, r.text
        j = r.json(); rows = j["rows"]
        assert rows[0]["aciklama"] == "Devir / açılış bakiyesi" and rows[0]["bakiye"] == 0
        assert [x["borc"] for x in rows[1:]] == [1000, 0, 0, 500], [x["borc"] for x in rows]
        assert [x["alacak"] for x in rows[1:]] == [0, 300, 400, 0], [x["alacak"] for x in rows]
        assert [x["bakiye"] for x in rows[1:]] == [1000, 700, 300, 800], [x["bakiye"] for x in rows]
        assert j["kapanis"] == 800 and j["borc"] == 1500 and j["alacak"] == 700
    t("ekstre: kronolojik, koşan bakiye doğru, kapanış 800", ekstre)
    def acilis_ve_aralik():
        r = c.put("/api/accounting/musteri-cari/%s/acilis" % KEY, headers=O, json={"amount": 200, "date": "2026-11-01"}); assert r.status_code == 200, r.text
        j = c.get("/api/accounting/musteri-cari/%s/ekstre?start=2026-11-01" % KEY, headers=O).json()
        # 1 Kasım'dan önceki hareketler (1000 borç, 700 tahsilat) devreder: 200 + 300 = 500
        assert j["rows"][0]["bakiye"] == 500, j["rows"][0]
        assert j["kapanis"] == 500 + 500, j["kapanis"]
    t("açılış bakiyesi ve tarih aralığı devri doğru", acilis_ve_aralik)
    def csv():
        r = c.get("/api/accounting/musteri-cari/%s/ekstre?format=csv" % KEY, headers=O); assert r.status_code == 200
        assert r.headers["content-type"].startswith("text/csv"), r.headers
        body = r.content.decode("utf-8-sig"); assert "Tarih;Belge;Açıklama;Borç;Alacak;Bakiye" in body and "1000,00" in body, body[:300]
    t("csv çıktısı Türkçe başlıklı ve virgüllü", csv)
    def lock():
        now = datetime.now(timezone.utc).strftime("%Y-%m")
        r = c.put("/api/accounting/donem-kilidi", headers=O, json={"until": now}); assert r.status_code == 200, r.text
        r = c.put("/api/accounting/donem-kilidi", headers=O, json={"until": "2020-01"}); assert r.status_code == 422, "kilit geri alınamaz"
        r = c.post("/api/cash/transactions", headers=O, json={"type": "gelir", "amount": 10, "description": "x", "date": datetime.now(timezone.utc).strftime("%Y-%m-%dT10:00:00+03:00"), "account_id": "", "category": "Diğer"})
        assert r.status_code == 423, "kilitli dönemde kasa hareketi eklenmemeli: %s %s" % (r.status_code, r.text[:200])
        r = c.put("/api/accounting/musteri-cari/%s/acilis" % KEY, headers=O, json={"amount": 1, "date": datetime.now(timezone.utc).strftime("%Y-%m-10")}); assert r.status_code == 423, "kilitli açılış değişmemeli"
        r = c.put("/api/accounting/musteri-cari/%s/acilis" % KEY, headers=O, json={"amount": 1, "date": "2026-10-01"}); assert r.status_code == 423, "kilit varken devir bakiyesi değişmemeli: %s" % r.status_code
    t("dönem kilidi: kilitli dönemde kasa ve açılış değişmez", lock)
    def lock_tahsilat():
        r = c.put("/api/accounting/donem-kilidi", headers=O, json={"until": ""}); assert r.status_code == 200
    t("kilit kaldırılabilir", lock_tahsilat)
print("OK", len(ok)); [print(" +", n) for n in ok]
for n, e in bad: print(" FAIL", n, e)
sys.exit(1 if bad else 0)
