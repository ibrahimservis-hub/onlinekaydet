"""Stok sayım oturumu: dondurulmuş sistem stoğu, iki kişilik doğrulama, uyuşmazlık çözümü, kısmi/tam kapanış, stok hareketi ve tutanak."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception as e: bad.append((n, repr(e)[:400]))
def tok(c, e, p): r = c.post("/api/auth/login", json={"email": e, "password": p}); assert r.status_code == 200, r.text; return {"Authorization": "Bearer " + r.json()["token"]}
with TestClient(s.app) as c:
    A = tok(c, "admin@servis.com", "admin123")
    r = c.post("/api/admin/firms", headers=A, json={"name": "Sayim Test", "email": "sayim@x.com", "password": "sifre12345", "package": "tam", "sector": "eticaret"}); assert r.status_code == 200, r.text
    F_ID = r.json()["id"]
    O = tok(c, "sayim@x.com", "sifre12345")
    for body in ({"name": "Süt", "price": 30, "stock": 10, "barcode": "SAY1", "sku": "S1", "cost": 12.5},
                 {"name": "Peynir", "price": 90, "stock": 4, "barcode": "SAY2", "sku": "S2", "cost": 40}):
        assert c.post("/api/yp/products", headers=O, json=body).status_code == 200
    holder = {}
    def ac():
        r = c.post("/api/yp/stok/sayim-oturum", headers=O, json={"name": "Mart sayımı"}); assert r.status_code == 200, r.text
        holder["id"] = r.json()["id"]
        assert c.post("/api/yp/stok/sayim-oturum", headers=O, json={"name": "ikinci"}).status_code == 409, "aynı anda iki açık oturum olmamalı"
    t("oturum açılır, aynı anda ikinci açık oturum engellenir", ac)
    def say():
        oid = holder["id"]
        r = c.post("/api/yp/stok/sayim-oturum/%s/say" % oid, headers=O, json={"sayan": "Ali", "items": [{"barcode": "SAY1", "miktar": 9}, {"barcode": "SAY2", "miktar": 5}]}); assert r.status_code == 200, r.text
        r = c.post("/api/yp/stok/sayim-oturum/%s/say" % oid, headers=O, json={"sayan": "Ali", "items": [{"barcode": "SAY1", "miktar": 9}]}).json()
        assert r["kaydedilen"] == 0 and r["hatalar"], "doğrulama aynı kişiyle yapılamaz"
        r = c.post("/api/yp/stok/sayim-oturum/%s/say" % oid, headers=O, json={"sayan": "Veli", "items": [{"barcode": "SAY1", "miktar": 9}, {"barcode": "SAY2", "miktar": 7}]}).json()
        assert r["kaydedilen"] == 2, r
        d = c.get("/api/yp/stok/sayim-oturum/%s" % oid, headers=O).json()
        durum = {x["ad"]: x["durum"] for x in d["lines"]}
        assert durum["Süt"] == "dogrulandi" and durum["Peynir"] == "uyusmazlik", durum
    t("iki farklı sayan eşleşirse doğrulanır, eşleşmezse uyuşmazlık olur", say)
    def tamam_erken():
        r = c.post("/api/yp/stok/sayim-oturum/%s/tamamla" % holder["id"], headers=O, json={}); assert r.status_code == 422, "uyuşmazlık varken kapanmamalı"
    t("uyuşmazlık veya bekleyen satır varken tam kapanış reddedilir", tamam_erken)
    def coz():
        oid = holder["id"]
        assert c.post("/api/yp/stok/sayim-oturum/%s/coz" % oid, headers=O, json={"product": "SAY2", "nihai": 6}).status_code == 422, "gerekçesiz çözüm olmaz"
        r = c.post("/api/yp/stok/sayim-oturum/%s/coz" % oid, headers=O, json={"product": "SAY2", "nihai": 6, "neden": "Fire: bozuk ürün kaydedildi"}); assert r.status_code == 200, r.text
    t("uyuşmazlık gerekçeyle çözülür, gerekçesiz çözülmez", coz)
    def kapat():
        oid = holder["id"]
        r = c.post("/api/yp/stok/sayim-oturum/%s/tamamla" % oid, headers=O, json={}); assert r.status_code == 200, r.text
        j = r.json(); assert j["duzeltilen"] == 2, j; assert j["satis_sirasinda"] == 0, j
        det = c.get("/api/yp/stok/sayim-oturum/%s" % oid, headers=O).json()
        assert det["status"] == "tamamlandi" and det["kapsam"] == "tam"
        p1 = c.get("/api/yp/hizli/bul?kod=SAY1", headers=O).json()["urun"]["stock"]; p2 = c.get("/api/yp/hizli/bul?kod=SAY2", headers=O).json()["urun"]["stock"]
        assert p1 == 9 and p2 == 6, (p1, p2)
    t("tamamlanınca stok sayılan değere düşer ve oturum kapanır", kapat)
    def degerler():
        d = c.get("/api/yp/stok/sayim-oturum/%s" % holder["id"], headers=O).json()["totals"]
        # Süt: 10 -> 9 (eksik 1 x 12,50 = 12,50); Peynir: 4 -> 6 (fazla 2 x 40 = 80)
        assert abs(d["eksik_deger"] - 12.5) < 0.01 and abs(d["fazla_deger"] - 80) < 0.01 and abs(d["net_deger"] - 67.5) < 0.01, d
    t("fark değeri maliyet üzerinden hesaplanır (eksik 12,50, fazla 80, net 67,50)", degerler)
    def hareket():
        r = c.get("/api/yp/stok/sayim-oturum/%s/tutanak.csv" % holder["id"], headers=O); assert r.status_code == 200 and r.headers["content-type"].startswith("text/csv")
        assert "Durum" in r.content.decode("utf-8-sig") and "Fire: bozuk" in r.content.decode("utf-8-sig")
    t("tutanak CSV'si çözüm gerekçesini ve Türkçe başlıkları içerir", hareket)
    def kapali():
        oid = holder["id"]
        assert c.post("/api/yp/stok/sayim-oturum/%s/say" % oid, headers=O, json={"sayan": "X", "items": [{"barcode": "SAY1", "miktar": 1}]}).status_code == 409
        assert c.post("/api/yp/stok/sayim-oturum/%s/iptal" % oid, headers=O).status_code == 409
        assert c.post("/api/yp/stok/sayim", headers=O, json={"uygula": True, "items": [{"barcode": "SAY1", "sayilan": 1}]}).status_code == 409
    t("kapanmış oturuma sayım girilemez, iptal edilemez, doğrudan düzeltme yapılamaz", kapali)
    def kismi():
        r = c.post("/api/yp/stok/sayim-oturum", headers=O, json={"name": "Kısmi"}); assert r.status_code == 200, r.text
        oid = r.json()["id"]
        c.post("/api/yp/stok/sayim-oturum/%s/say" % oid, headers=O, json={"sayan": "Ali", "items": [{"barcode": "SAY1", "miktar": 9}]})
        c.post("/api/yp/stok/sayim-oturum/%s/say" % oid, headers=O, json={"sayan": "Veli", "items": [{"barcode": "SAY1", "miktar": 9}]})
        assert c.post("/api/yp/stok/sayim-oturum/%s/tamamla" % oid, headers=O, json={}).status_code == 422, "sayılmamış satırlar varken tam kapanış yok"
        r = c.post("/api/yp/stok/sayim-oturum/%s/tamamla" % oid, headers=O, json={"sadece_sayilanlar": True}); assert r.status_code == 200, r.text
        assert c.get("/api/yp/stok/sayim-oturum/%s" % oid, headers=O).json()["kapsam"] == "kismi"
    t("kısmi sayım: yalnız sayılan ürünlerle kapanır", kismi)
    def satis_devam():
        """Sayım açıkken satış sürer; sayımdan sonra yapılan satış kapanışta korunur, yalnız sayım farkı uygulanır."""
        oid = c.post("/api/yp/stok/sayim-oturum", headers=O, json={"name": "Satış sırasında"}).json()["id"]
        c.post("/api/yp/stok/sayim-oturum/%s/say" % oid, headers=O, json={"sayan": "Ali", "items": [{"barcode": "SAY1", "miktar": 9}]})
        c.post("/api/yp/stok/sayim-oturum/%s/say" % oid, headers=O, json={"sayan": "Veli", "items": [{"barcode": "SAY1", "miktar": 9}]})
        async def sat():
            from stok_ek import _stok_log
            f = await s.db.main().firms.find_one({"id": F_ID}, {"_id": 0, "db": 1}); d = s.db.firm(f["db"])
            pr = await d.yp_products.find_one({"barcode": "SAY1"}, {"_id": 0, "id": 1, "stock": 1})
            await d.yp_products.update_one({"barcode": "SAY1"}, {"$inc": {"stock": -2}})
            await _stok_log(d, pr["id"], -2, pr["stock"], pr["stock"] - 2, "satis", "siparis-1")
        c.portal.call(sat)
        assert c.get("/api/yp/hizli/bul?kod=SAY1", headers=O).json()["urun"]["stock"] == 7, "sayım sırasında satış yapılabilmeli"
        r = c.post("/api/yp/stok/sayim-oturum/%s/tamamla" % oid, headers=O, json={"sadece_sayilanlar": True}); assert r.status_code == 200, r.text
        j = r.json(); assert j["satis_sirasinda"] == 1, j
        assert c.get("/api/yp/hizli/bul?kod=SAY1", headers=O).json()["urun"]["stock"] == 7, "sayılan 9, sonra 2 satış: 7 olmalı"
    t("sayım açıkken satış sürer; sayım sonrası satış kapanışta korunur", satis_devam)
    def iptal():
        onceki = c.get("/api/yp/hizli/bul?kod=SAY1", headers=O).json()["urun"]["stock"]
        r = c.post("/api/yp/stok/sayim-oturum", headers=O, json={"name": "İptal"}); oid = r.json()["id"]
        assert c.post("/api/yp/stok/sayim-oturum/%s/iptal" % oid, headers=O).status_code == 200
        assert c.get("/api/yp/hizli/bul?kod=SAY1", headers=O).json()["urun"]["stock"] == onceki, "iptal stok değiştirmemeli"
    t("açık oturum iptal edilir, stok değişmez", iptal)
    def yetki():
        c.cookies.clear(); assert c.get("/api/yp/stok/sayim-oturum").status_code in (401, 403)
    t("sayım uçları yetkisiz erişime kapalı", yetki)
print("OK", len(ok)); [print(" +", n) for n in ok]
for n, e in bad: print(" FAIL", n, e)
sys.exit(1 if bad else 0)
