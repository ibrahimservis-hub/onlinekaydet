"""Stok sayımı: barkod okutma sayaçları, geri alma, toplu gönderim, mola kilidi ve yönetici şifresiyle devam."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []; S = {}
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-800:]))
with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Ayşe", "phone": "05524165757", "sector": "Kuaför"}).json()
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": j["email"], "password": j["password"]}).json()["token"]}
    def stok(pid):
        r = c.get("/api/yp/products/" + pid, headers=H).json()
        return (r.get("item") or r)["stock"]
    def kur():
        A = c.post("/api/yp/products", headers=H, json={"name": "Filtre", "price": 100, "cost": 40, "stock": 5, "cat": "Yedek", "barcode": "869100000001", "channels": {}}).json()["id"]
        B = c.post("/api/yp/products", headers=H, json={"name": "Termostat", "price": 200, "cost": 90, "stock": 3, "cat": "Yedek", "barcode": "869100000002", "channels": {}}).json()["id"]
        o = c.post("/api/yp/stok/sayim-oturum", headers=H, json={"name": "Tarama testi"}).json()["id"]
        return A, B, o
    S["A"], S["B"], S["o"] = kur()

    def tara():
        for _ in range(3):
            r = c.post("/api/yp/stok/sayim-oturum/%s/tara" % S["o"], headers=H, json={"barkod": "869100000001", "sayan": "Ahmet"})
            assert r.status_code == 200, r.text
        r = c.post("/api/yp/stok/sayim-oturum/%s/tara" % S["o"], headers=H, json={"barkod": "869100000001", "sayan": "Ahmet", "adet": -1})
        assert r.json()["okunan"] == 2, r.json()
        c.post("/api/yp/stok/sayim-oturum/%s/tara" % S["o"], headers=H, json={"barkod": "869100000002", "sayan": "Ahmet"})
        assert c.post("/api/yp/stok/sayim-oturum/%s/tara" % S["o"], headers=H, json={"barkod": "999", "sayan": "Ahmet"}).status_code == 422, "tanımsız barkod"
        lst = c.get("/api/yp/stok/sayim-oturum/%s/tara?sayan=Ahmet" % S["o"], headers=H).json()
        assert lst["toplam"] == 3, lst
        assert lst["rows"] and any(x["adet"] == 2 for x in lst["rows"]), lst
    t("barkod okutma sayaçlara biriktirir, son okutma geri alınır, tanımsız barkod reddedilir", tara)

    def gonder_ilk():
        r = c.post("/api/yp/stok/sayim-oturum/%s/tara/gonder" % S["o"], headers=H, json={"sayan": "Ahmet"})
        assert r.status_code == 200, r.text
        assert r.json()["kaydedilen"] == 2, r.json()
        assert c.get("/api/yp/stok/sayim-oturum/%s/tara?sayan=Ahmet" % S["o"], headers=H).json()["toplam"] == 0, "gönderilen sayaçlar silinmeli"
    t("ilk sayanın okutmaları toplu gönderilir ve sayaçlar temizlenir", gonder_ilk)

    def ikinci_sayan():
        for _ in range(2):
            c.post("/api/yp/stok/sayim-oturum/%s/tara" % S["o"], headers=H, json={"barkod": "869100000001", "sayan": "Kemal"})
        c.post("/api/yp/stok/sayim-oturum/%s/tara" % S["o"], headers=H, json={"barkod": "869100000002", "sayan": "Kemal"})
        r = c.post("/api/yp/stok/sayim-oturum/%s/tara/gonder" % S["o"], headers=H, json={"sayan": "Kemal"})
        assert r.status_code == 200 and r.json()["kaydedilen"] == 2, r.text
        det = c.get("/api/yp/stok/sayim-oturum/%s" % S["o"], headers=H).json()
        durum = {x["product"]: x["durum"] for x in det["lines"]}
        assert durum[S["A"]] == "dogrulandi", durum       # iki sayan, aynı miktar
        assert durum[S["B"]] == "dogrulandi", durum         # Ahmet 1, Kemal 1: eşleşir
    t("ikinci sayan aynı miktarı okutursa ürün doğrulanır", ikinci_sayan)

    def kilit():
        assert c.post("/api/yp/stok/sayim-oturum/%s/kilit" % S["o"], headers=H).json()["kilit"] is True
        assert c.post("/api/yp/stok/sayim-oturum/%s/tara" % S["o"], headers=H, json={"barkod": "869100000002", "sayan": "Ahmet"}).status_code == 409, "kilitte okutma olmamalı"
        assert c.post("/api/yp/stok/sayim-oturum/%s/tara/gonder" % S["o"], headers=H, json={"sayan": "Ahmet"}).status_code == 409
        assert c.post("/api/yp/stok/sayim-oturum/%s/kilit/ac" % S["o"], headers=H, json={"sifre": "yanlis-sifre"}).status_code == 403, "yanlış şifre açamaz"
        assert c.post("/api/yp/stok/sayim-oturum/%s/kilit/ac" % S["o"], headers=H, json={}).status_code == 422
        assert c.post("/api/yp/stok/sayim-oturum/%s/kilit/ac" % S["o"], headers=H, json={"sifre": j["password"]}).json()["kilit"] is False
        assert c.post("/api/yp/stok/sayim-oturum/%s/tara" % S["o"], headers=H, json={"barkod": "869100000002", "sayan": "Ahmet"}).status_code == 200, "açıldıktan sonra okutulabilmeli"
    t("mola kilidi okutmayı durdurur, yönetici şifresiyle devam edilir", kilit)

    if bad:
        for n, e in bad: print("FAIL", n, e)
    print("OK %d geçti" % len(ok) if not bad else "HATA %d/%d" % (len(bad), len(ok) + len(bad)))
    for n in ok: print("  ✓", n)
