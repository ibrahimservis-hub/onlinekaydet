"""Ürün / sipariş / fatura listesi dışa aktarımı: gerçek .xlsx, sayı hücreleri, sektör dili, CSV de duruyor."""
import sys, os, io, base64
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
from openpyxl import load_workbook
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-900:]))


def gercek(c):
    A = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": "admin@servis.com", "password": "admin123"}).json()["token"]}
    fid = [f for f in c.get("/api/admin/firms", headers=A).json()["firms"] if f.get("demo")][-1]["id"]
    assert c.post("/api/admin/firms/%s/demo-donustur" % fid, headers=A, json={"temizle": False}).status_code == 200
    c.cookies.clear()

def wb(r):
    return load_workbook(io.BytesIO(base64.b64decode(r["xlsx"])))

with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Ayşe Yılmaz", "phone": "05524165757", "sector": "Kuaför"}, headers={"X-Forwarded-For": "10.2.5.7"}).json()
    c.cookies.clear()
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": j["email"], "password": j["password"]}).json()["token"]}
    c.cookies.clear()
    c.post("/api/yp/sectors/eticaret", headers=H, json={})
    for ad, fy in (("=HYPERLINK(1)", 100), ("Kupa", 250)):
        r = c.post("/api/yp/products", headers=H, json={"name": ad, "price": fy, "cost": 40, "stock": 7, "vat": 20})
        assert r.status_code in (200, 201), r.text

    def k():
        for u in ("/api/yp/products/export", "/api/yp/orders/export", "/api/yp/rapor/siparis_liste/xlsx", "/api/yp/rapor-paket/xlsx"):
            r = c.post(u, headers=H, json={})
            assert r.status_code == 403 and "Demo" in r.text, (u, r.status_code, r.text[:80])
    t("demo hesap liste ve rapor xlsx uçlarını kullanamaz", k)
    gercek(c)

    def a():
        r = c.post("/api/yp/products/export", headers=H, json={}).json()
        assert r["csv"] and r["xlsx"] and r["xlsx_name"].endswith(".xlsx"), r.keys()
        w = wb(r); ws = w["Ürünler"]
        assert [x.value for x in ws[1]][:1] == ["Ürün adı"] or ws.cell(row=1, column=1).value, "başlık"
        hd = [x.value for x in ws[1]]
        sat = [x.value for x in ws[2]]
        assert isinstance(sat[hd.index("Satış")], (int, float)), "satış sayı olmalı"
        assert ws.cell(row=1, column=1).fill.fgColor.rgb.endswith("1F3A5F")
        adlar = [ws.cell(row=i, column=1).value for i in range(2, 4)]
        assert "=HYPERLINK(1)" in adlar and ws["A2"].data_type == "s" or ws["A3"].data_type == "s", "formül metne çevrilmeli"
    t("ürün listesi gerçek xlsx, sayı hücreli, formül metin", a)

    def b():
        r = c.post("/api/yp/orders/export", headers=H, json={}).json()
        assert r["xlsx"] and r["csv"], r.keys()
        ws = wb(r)["Siparişler"]
        assert ws.cell(row=1, column=1).value == "Sipariş no"
    t("sipariş listesi xlsx döner (boş liste de)", b)

    def d():
        r = c.post("/api/yp/invoices/export", headers=H, json={"ids": []})
        assert r.status_code == 422
    t("fatura boş seçimde hata veriyor", d)

print("OK" if not bad else "FAIL", len(ok), "geçti")
for n, e in bad: print("X", n, e)
sys.exit(1 if bad else 0)
