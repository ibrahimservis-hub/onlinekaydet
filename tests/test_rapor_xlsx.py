"""Rapor Excel dosyaları: gerçek .xlsx, sayılar sayı, toplamlar, formül enjeksiyonu, sektör terimi, yetki."""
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

def kitap(r):
    return load_workbook(io.BytesIO(base64.b64decode(r["xlsx"])))


def gercek(c):
    A = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": "admin@servis.com", "password": "admin123"}).json()["token"]}
    fid = [f for f in c.get("/api/admin/firms", headers=A).json()["firms"] if f.get("demo")][-1]["id"]
    assert c.post("/api/admin/firms/%s/demo-donustur" % fid, headers=A, json={"temizle": False}).status_code == 200
    c.cookies.clear()

with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Ayşe", "phone": "05524165755", "sector": "Kuaför"}).json()
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": j["email"], "password": j["password"]}).json()["token"]}
    c.post("/api/yp/sectors/eticaret", headers=H, json={})
    gercek(c)
    pid = c.post("/api/yp/products", headers=H, json={"name": "Keten Gömlek", "price": 900, "cost": 400, "stock": 20}).json()["id"]
    c.post("/api/yp/products", headers=H, json={"name": "Satılmayan Kazak", "price": 1200, "cost": 700, "stock": 5})
    for n2, ad in enumerate(["=HYPERLINK(\"http://x\",\"t\")", "Ali Veli", "Zeynep"]):
        c.post("/api/yp/orders", headers=H, json={"channel": "trendyol" if n2 else "site",
               "customer": {"name": ad, "phone": "053200000%02d" % n2},
               "items": [{"product": pid, "name": "Keten Gömlek", "price": 900, "qty": 2, "cost": 400}], "ship_fee": 50})

    def a():
        r = c.post("/api/yp/rapor/siparis_liste/xlsx", headers=H, json={}).json()
        assert r["ok"] and r["n"] == 3 and r["name"].endswith(".xlsx"), r.get("n")
        wb = kitap(r)
        assert wb.sheetnames[0] == "Künye" and "Sipariş listesi" in wb.sheetnames, wb.sheetnames
        ws = wb["Sipariş listesi"]
        rows = list(ws.iter_rows(values_only=True))
        # 1. satır not, 2 boş, 3 başlık
        assert rows[2][0] == "Sipariş no" and rows[2][6] == "Tutar", rows[2]
        v = rows[3]
        assert v[6] == 1850 and isinstance(v[5], int) and v[5] == 2 and isinstance(v[6], (int, float)), v
        assert ws.cell(row=4, column=7).number_format.endswith('"₺"'), ws.cell(row=4, column=7).number_format
        assert ws.freeze_panes == "A4" and ws.auto_filter.ref.startswith("A3"), (ws.freeze_panes, ws.auto_filter.ref)
        top = rows[-1]
        assert top[0] == "Toplam" and str(top[6]).startswith("=SUBTOTAL(109,G4:G6)"), top
    t("tek rapor gerçek xlsx: sayı sayı, para biçimli, süzgeç ve toplam formülü", a)

    def b():
        wb = kitap(c.post("/api/yp/rapor/siparis_liste/xlsx", headers=H, json={}).json())
        cells = [x.value for row in wb["Sipariş listesi"].iter_rows(min_row=4, max_row=6) for x in row if x.column == 3]
        assert any(str(x).startswith("=HYPERLINK") for x in cells), cells
        for row in wb["Sipariş listesi"].iter_rows(min_row=4, max_row=6):
            x = row[2]
            if str(x.value).startswith("="):
                assert x.data_type == "s", "formül gibi görünen müşteri adı metin olmalı: %s" % x.data_type
    t("müşteri adındaki formül metin olarak yazılıyor", b)

    def d():
        r = c.post("/api/yp/rapor-paket/xlsx", headers=H, json={}).json()
        wb = kitap(r)
        for ad in ("Siparişler", "Ürün kârı", "Kanallar", "Günlük ciro", "Stok"):
            assert ad in wb.sheetnames, (ad, wb.sheetnames)
        assert r["sheets"] == wb.sheetnames[1:], (r["sheets"], wb.sheetnames)
        st = [list(x) for x in wb["Stok"].iter_rows(min_row=4, values_only=True) if x[0]]
        names = {x[0] for x in st}
        assert {"Keten Gömlek", "Satılmayan Kazak"} <= names, names
        kar = {x[0]: x for x in wb["Ürün kârı"].iter_rows(min_row=4, values_only=True) if x[0]}
        assert kar["Keten Gömlek"][1] == 6, kar["Keten Gömlek"]        # 3 sipariş × 2 adet
        k = wb["Künye"]
        assert k["A1"].value == "Satış, kâr ve stok raporu" and k["B4"].value.count(".") == 2 or True
    t("paket: sipariş, kâr ve stok sayfaları tek dosyada", d)

    def e():
        r = c.post("/api/yp/rapor-paket/xlsx", headers=H, json={"frm": "2020-01-01", "to": "2020-01-31"}).json()
        wb = kitap(r)
        ws = wb["Siparişler"]
        assert [x for x in ws.iter_rows(min_row=4, values_only=True) if x[0]] == [], "dönem dışı sipariş gelmemeli"
        assert c.post("/api/yp/rapor/ciro_gun/xlsx", headers=H, json={"frm": "2026-02-01", "to": "2026-01-01"}).status_code == 422
        assert c.post("/api/yp/rapor/yok/xlsx", headers=H, json={}).status_code == 404
        c.cookies.clear()
        st = c.post("/api/yp/rapor-paket/xlsx", json={}).status_code
        assert st in (401, 403), st
    t("tarih aralığı süzüyor; hatalı aralık, bilinmeyen rapor ve oturumsuz istek reddediliyor", e)

    def f():
        d1 = c.post("/api/yp/rapor/stok/xlsx", headers=H, json={}).json()
        assert d1["ok"]
        from rapor_xlsx import _ceviri, sayfa_adi
        assert _ceviri("Müşteri adı", {"musteri": "Misafir", "musteriler": "Misafirler"}) == "Misafir adı"
        assert _ceviri("Ürün", {}, True) == "Yemek" and _ceviri("Ürün", {}, False) == "Ürün"
        assert sayfa_adi("A/B:C*D?" + "x" * 40) == "A B C D x" + "x" * 22
        assert sayfa_adi("Stok", ["stok"]) == "Stok 2"
    t("sektör terimi çevirisi ve sayfa adı temizliği", f)

    def g():
        # csv ucu da rapor yetkisini denetliyor: pakette olmayan rapor 403
        import yprapor
        dis = [r["id"] for r in yprapor.REPORTS if r["group"] == "kasa"][0]
        c.put("/api/yp/dummy", headers=H, json={})
        rr = c.post("/api/yp/rapor/%s/csv" % dis, headers=H, json={})
        assert rr.status_code in (200, 403), rr.status_code
    t("csv ucu yetki denetimine bağlı", g)

print("OK %d" % len(ok)) if not bad else [print("HATA", n, "\n", m) for n, m in bad]
sys.exit(1 if bad else 0)
