"""İlan ZIP dışa aktarma (sahibinden'e manuel yükleme): XML + resimler, kaçışlı karakterler, yalnız yayındaki ilanlar."""
import sys, os, io, zipfile, base64
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
import xml.dom.minidom as md
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception as e: bad.append((n, repr(e)[:500]))
def tok(c, e, p): r = c.post("/api/auth/login", json={"email": e, "password": p}); assert r.status_code == 200, r.text; return {"Authorization": "Bearer " + r.json()["token"]}
PNG = "data:image/png;base64," + base64.b64encode(bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360000002000001e221bc330000000049454e44ae426082")).decode()
with TestClient(s.app) as c:
    A = tok(c, "admin@servis.com", "admin123")
    r = c.post("/api/admin/firms", headers=A, json={"name": "Ihrac Emlak", "email": "ihr@x.com", "password": "sifre12345", "package": "tam", "sector": "emlakci"}); assert r.status_code == 200, r.text
    O = tok(c, "ihr@x.com", "sifre12345")
    def ekle():
        r = c.post("/api/admin/listings", headers=O, json={"title": "Çankaya & Kızılay 3+1 daire", "kind": "satilik", "category": "Daire", "price": "3250000", "city": "Ankara", "district": "Çankaya", "rooms": "3+1", "m2": 135, "images": [PNG], "status": "yayinda", "features": ["Asansör", "Otopark <kapalı>"]}); assert r.status_code == 200, r.text
        r = c.post("/api/admin/listings", headers=O, json={"title": "Taslak ofis katı", "kind": "kiralik", "price": 45000, "status": "taslak"}); assert r.status_code == 200
    t("ilan ekle", ekle)
    def zip_yayinda():
        r = c.get("/api/admin/listings/export.zip", headers=O); assert r.status_code == 200, r.text
        assert r.headers["content-type"].startswith("application/zip")
        z = zipfile.ZipFile(io.BytesIO(r.content)); names = z.namelist()
        x = z.read("ilanlar.xml").decode("utf-8")
        dom = md.parseString(x.encode("utf-8"))  # geçerli XML olmalı
        ilanlar = dom.getElementsByTagName("ilan"); assert len(ilanlar) == 1, "yalnız yayındaki ilan olmalı: %d" % len(ilanlar)
        assert dom.getElementsByTagName("baslik")[0].firstChild.data == "Çankaya & Kızılay 3+1 daire", "başlık kaçışı bozuk"
        assert dom.getElementsByTagName("fiyat")[0].firstChild.data == "3250000"
        assert [n.firstChild.data for n in dom.getElementsByTagName("ozellik")] == ["Asansör", "Otopark <kapalı>"]
        resim = dom.getElementsByTagName("resim")[0].firstChild.data
        assert "resimler/" + resim in names, "XML'deki resim ZIP içinde yok: %s %s" % (resim, names)
        assert z.read("resimler/" + resim)[:4] == b"\x89PNG"
    t("zip: geçerli XML, yalnız yayındaki ilan, kaçış ve resim tutarlı", zip_yayinda)
    def zip_tum():
        r = c.get("/api/admin/listings/export.zip?durum=tum", headers=O); assert r.status_code == 200
        dom = md.parseString(zipfile.ZipFile(io.BytesIO(r.content)).read("ilanlar.xml"))
        assert len(dom.getElementsByTagName("ilan")) == 2, "durum=tum iki ilan dönmeli"
    t("durum=tum taslakları da içerir", zip_tum)
    def yetkisiz():
        c.cookies.clear(); assert c.get("/api/admin/listings/export.zip").status_code in (401, 403)
    t("yetkisiz erişim reddedilir", yetkisiz)
print("OK", len(ok)); [print(" +", n) for n in ok]
for n, e in bad: print(" FAIL", n, e)
sys.exit(1 if bad else 0)
