"""Alan adı başvurusu: taahhütname PDF, evrak yükleme, gönderme, sahip onayı/reddi, onayda evrakların firma kartına düşmesi, onaysız alan adı eklenememesi."""
import sys, os, base64
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []; S = {}
def t(n, f):
    try: f(); ok.append(n)
    except Exception as e:
        import traceback; bad.append((n, traceback.format_exc()[-400:]))
PDF = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"
PNG = b"\x89PNG\r\n\x1a\n0000"
def d(b, m): return "data:%s;base64,%s" % (m, base64.b64encode(b).decode())
with TestClient(s.app) as c:
    r = c.post("/api/auth/login", json={"email": "admin@servis.com", "password": "admin123"}); A = {"Authorization": "Bearer " + r.json()["token"]}
    r = c.post("/api/admin/firms", json={"name": "Basvuru Firma", "email": "bv@ornek.com", "password": "Sifre123!", "package": "kurumsal"}, headers=A); S["f"] = r.json()["id"]
    lg = c.post("/api/auth/login", json={"email": "bv@ornek.com", "password": "Sifre123!"}); assert lg.status_code == 200, lg.text
    F = {"Authorization": "Bearer " + lg.json()["token"]}
    def bos():
        j = c.get("/api/firm/domain/basvuru", headers=F).json(); assert j["durum"] == "yok" and not j["evraklar"], j
    t("başvuru başlangıçta yok", bos)
    def onaysiz():
        r = c.post("/api/firm/domain", json={"domain": "basvuru-firma.com"}, headers=F); assert r.status_code == 403, r.text
    t("onaysız alan adı eklenemez", onaysiz)
    def kaydet():
        assert c.put("/api/firm/domain/basvuru", json={"alan_adi": "www.Basvuru-Firma.com", "faaliyet": "x"}, headers=F).status_code == 422
        r = c.put("/api/firm/domain/basvuru", json={"alan_adi": "https://www.Basvuru-Firma.com/", "faaliyet": "Kombi yedek parça satışı"}, headers=F); assert r.status_code == 200, r.text
        assert r.json()["durum"] == "taslak" and r.json()["alan_adi"] == "basvuru-firma.com", r.json()
    t("alan adı ve faaliyet kaydedilir", kaydet)
    def pdf():
        r = c.get("/api/firm/domain/taahhutname.pdf", headers=F); assert r.status_code == 200 and r.content[:4] == b"%PDF" and len(r.content) > 3000, (r.status_code, len(r.content))
        assert "attachment" in r.headers["content-disposition"]
    t("taahhütname PDF üretilir", pdf)
    def erken():
        r = c.post("/api/firm/domain/basvuru/gonder", json={"okudum": True}, headers=F); assert r.status_code == 422 and "Eksik evrak" in r.text, r.text
    t("eksik evrakla gönderilemez", erken)
    def yukle():
        assert c.post("/api/firm/domain/basvuru/evrak", json={"tur": "kimlik", "dosya": "x.exe", "data": d(PDF, "application/pdf")}, headers=F).status_code == 422
        assert c.post("/api/firm/domain/basvuru/evrak", json={"tur": "kimlik", "dosya": "k.pdf", "data": d(PNG, "image/png")}, headers=F).status_code == 422
        assert c.post("/api/firm/domain/basvuru/evrak", json={"tur": "diger", "dosya": "k.pdf", "data": d(PDF, "application/pdf")}, headers=F).status_code == 422
        for tur, ad, b, m in (("imzali_sozlesme", "imzali.pdf", PDF, "application/pdf"), ("vergi_levhasi", "levha.png", PNG, "image/png"), ("kimlik", "kimlik.pdf", PDF, "application/pdf")):
            r = c.post("/api/firm/domain/basvuru/evrak", json={"tur": tur, "dosya": ad, "data": d(b, m)}, headers=F); assert r.status_code == 200, r.text
        j = c.get("/api/firm/domain/basvuru", headers=F).json(); assert set(j["evraklar"]) == {"imzali_sozlesme", "vergi_levhasi", "kimlik"} and "data" not in str(j)
    t("üç evrak yüklenir, hatalı dosya reddedilir", yukle)
    def onaysiz_gonder():
        r = c.post("/api/firm/domain/basvuru/gonder", json={}, headers=F); assert r.status_code == 422, r.text
    t("okudum işareti olmadan gönderilemez", onaysiz_gonder)
    def gonder():
        r = c.post("/api/firm/domain/basvuru/gonder", json={"okudum": True}, headers=F); assert r.status_code == 200 and r.json()["durum"] == "inceleme", r.text
        assert c.post("/api/firm/domain/basvuru/evrak", json={"tur": "kimlik", "dosya": "k2.pdf", "data": d(PDF, "application/pdf")}, headers=F).status_code == 409
        assert c.put("/api/firm/domain/basvuru", json={"alan_adi": "baska.com", "faaliyet": "baska urun"}, headers=F).status_code == 409
        assert c.post("/api/firm/domain", json={"domain": "basvuru-firma.com"}, headers=F).status_code == 403
    t("gönderilince kilitlenir, inceleme", gonder)
    def sahip_liste():
        j = c.get("/api/admin/domain-basvuru", headers=A).json(); assert j["bekleyen"] >= 1 and any(x["firm_id"] == S["f"] and x["durum"] == "inceleme" for x in j["items"]), j
        r = c.get("/api/admin/domain-basvuru/%s/evrak/kimlik/indir" % S["f"], headers=A); assert r.status_code == 200 and r.content == PDF and r.headers["x-content-type-options"] == "nosniff"
        assert c.get("/api/admin/domain-basvuru/%s/evrak/kimlik/indir" % S["f"], headers=F).status_code in (401, 403)
        assert c.get("/api/admin/domain-basvuru", headers=F).status_code in (401, 403)
    t("sahip listeler, indirir; firma erişemez", sahip_liste)
    def red():
        assert c.post("/api/admin/domain-basvuru/%s/red" % S["f"], json={"neden": "x"}, headers=A).status_code == 422
        r = c.post("/api/admin/domain-basvuru/%s/red" % S["f"], json={"neden": "Vergi levhası okunmuyor"}, headers=A); assert r.status_code == 200, r.text
        j = c.get("/api/firm/domain/basvuru", headers=F).json(); assert j["durum"] == "red" and "okunmuyor" in j["red_nedeni"]
        assert c.get("/api/admin/firms/%s/evrak" % S["f"], headers=A).json()["items"] == []
        r = c.post("/api/firm/domain/basvuru/evrak", json={"tur": "vergi_levhasi", "dosya": "levha2.png", "data": d(PNG, "image/png")}, headers=F); assert r.status_code == 200 and r.json()["durum"] == "taslak"
        r = c.post("/api/firm/domain/basvuru/gonder", json={"okudum": True}, headers=F); assert r.status_code == 200 and r.json()["durum"] == "inceleme"
    t("red nedeniyle geri döner, düzeltilip yeniden gönderilir", red)
    def onay():
        r = c.post("/api/admin/domain-basvuru/%s/onay" % S["f"], json={}, headers=A); assert r.status_code == 200, r.text
        assert c.post("/api/admin/domain-basvuru/%s/onay" % S["f"], json={}, headers=A).status_code == 409
        items = c.get("/api/admin/firms/%s/evrak" % S["f"], headers=A).json()["items"]
        assert sorted(x["tur"] for x in items) == ["imzali_sozlesme", "kimlik", "vergi_levhasi"], items
        k = [x for x in items if x["tur"] == "vergi_levhasi"][0]; assert k["dosya"] == "levha2.png" and "basvuru-firma.com" in k["ad"]
        r = c.get("/api/admin/evrak/%s/indir" % k["id"], headers=A); assert r.status_code == 200 and r.content == PNG
        assert c.get("/api/firm/domain/basvuru", headers=F).json()["durum"] == "onay"
    t("onayda evraklar firma kartına düşer (tekrar onay 409)", onay)
    def ekle():
        r = c.post("/api/firm/domain", json={"domain": "baska-site.com"}, headers=F); assert r.status_code == 422 and "basvuru-firma.com" in r.text, r.text
        r = c.post("/api/firm/domain", json={"domain": "basvuru-firma.com"}, headers=F); assert r.status_code == 200, r.text
        assert r.json()["domain"]["domain"] == "basvuru-firma.com"
        assert len(c.get("/api/admin/firms/%s/evrak" % S["f"], headers=A).json()["items"]) == 3
    t("onaylı firma yalnız başvurduğu alan adını ekler", ekle)
    def sahip_pdf():
        r = c.get("/api/admin/firms/%s/taahhutname.pdf" % S["f"], headers=A); assert r.status_code == 200 and r.content[:4] == b"%PDF"
    t("sahip firma adına taahhütname PDF alır", sahip_pdf)
print("OK", len(ok)); print("FAIL", len(bad))
for n, e in bad: print("--", n, e)
