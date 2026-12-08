"""Müşteri paneli > Alan adı: başvuru adımları (kaydet, PDF indir, evrak yükle, gönder), onay sonrası alan adı ekleme formu."""
import sys, os, threading, time, socket
sys.path.insert(0, os.path.dirname(__file__)); import boot
from ilk_giris import ilk_giris_kapat
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
import uvicorn
from starlette.testclient import TestClient
from playwright.sync_api import sync_playwright
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-700:]))
with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Ayşe Yılmaz", "phone": "05524165791", "firm": "Yılmaz Ticaret", "sector": "E-ticaret"}).json()
    EMAIL, PW = j["email"], j["password"]
    t("kullanıcı adında demo yazmaz", lambda: None if "demo" not in EMAIL and EMAIL.startswith("yilmaz-ticaret") else (_ for _ in ()).throw(AssertionError(EMAIL)))
    A = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": "admin@servis.com", "password": "admin123"}).json()["token"]}
    async def sifre_tamam():
        f = await s.db.main().firms.find_one({"login_email": EMAIL}, {"_id": 0, "db": 1, "id": 1})
        await s.db.firm(f["db"]).users.update_one({"email": EMAIL}, {"$unset": {"must_change": ""}}); s.speed._USERS.clear(); return f["id"]
    FID = c.portal.call(sifre_tamam)
port = socket.socket(); port.bind(("127.0.0.1", 0)); PORT = port.getsockname()[1]; port.close()
srv = uvicorn.Server(uvicorn.Config(s.app, host="127.0.0.1", port=PORT, log_level="critical"))
threading.Thread(target=srv.run, daemon=True).start()
for _ in range(60):
    try: sk = socket.create_connection(("127.0.0.1", PORT), 0.3); sk.close(); break
    except OSError: time.sleep(0.2)
os.makedirs("/tmp/ab", exist_ok=True)
for n, b in (("imzali.pdf", b"%PDF-1.4\n%%EOF"), ("levha.png", b"\x89PNG\r\n\x1a\n0000"), ("kimlik.pdf", b"%PDF-1.4\n%%EOF")): open("/tmp/ab/" + n, "wb").write(b)
import requests
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width": 1280, "height": 1000}, accept_downloads=True); pg = ctx.new_page()
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:%d/salon#alanadi" % PORT); pg.wait_for_selector("#lf", timeout=15000)
    pg.fill("#lf input[name=email]", EMAIL); pg.fill("#lf input[name=password]", PW); pg.click("#lb"); pg.wait_for_selector("#app:not([hidden])", timeout=15000)
    pg.goto("http://127.0.0.1:%d/salon#alanadi" % PORT); pg.wait_for_selector("text=Alan adı başvurusu", timeout=10000)
    def adim1():
        assert "Başlanmadı" in pg.inner_text("#main"); assert pg.locator("#xdn").count() == 0, "onaysız alan adı ekle formu görünmemeli"
        pg.fill("#xbad", "yilmaz-ticaret.com"); pg.fill("#xbfa", "Kombi yedek parça satışı"); pg.click("[data-a=x4-bkaydet]"); pg.wait_for_selector("text=Hazırlanıyor", timeout=8000)
    t("alan adı ve faaliyet kaydedilir", adim1)
    def pdf():
        with pg.expect_download() as d: pg.click("[data-a=x4-bpdf]")
        p = d.value.path(); assert open(p, "rb").read(4) == b"%PDF"
    t("taahhütname PDF iner", pdf)
    def yukle():
        for tur, f in (("imzali_sozlesme", "imzali.pdf"), ("vergi_levhasi", "levha.png"), ("kimlik", "kimlik.pdf")):
            pg.set_input_files("input[data-xtur=%s]" % tur, "/tmp/ab/" + f); pg.wait_for_selector("text=✓ " + f, timeout=8000)
    t("üç evrak yüklenir", yukle)
    pg.screenshot(path="/tmp/ab/adim.png", full_page=True)
    def gonder():
        pg.click("[data-a=x4-bgonder]"); pg.wait_for_timeout(500); assert "İncelemede" not in pg.inner_text("#main"), "okudum işaretsiz gönderilmemeli"
        pg.check("#xbok"); pg.click("[data-a=x4-bgonder]"); pg.wait_for_selector("text=İncelemede", timeout=8000); assert "Evraklarınız alındı" in pg.inner_text("#main")
    t("onay kutusuyla gönderilir, inceleme görünür", gonder)
    def onay():
        r = requests.post("http://127.0.0.1:%d/api/admin/domain-basvuru/%s/onay" % (PORT, FID), json={}, headers=A); assert r.status_code == 200, r.text
        pg.reload(); pg.wait_for_selector("text=Başvurunuz onaylandı", timeout=10000)
        assert pg.input_value("#xdn") == "yilmaz-ticaret.com"
    t("onayda alan adı ekleme formu açılır", onay)
    pg.screenshot(path="/tmp/ab/onay.png", full_page=True)
    t("sayfada hata yok", lambda: (_ for _ in ()).throw(AssertionError(errs[:2])) if errs else None)
    br.close()
srv.should_exit = True
print("OK", len(ok), ok)
if bad:
    print("FAIL", len(bad))
    for n, tb in bad: print("--", n, tb)
