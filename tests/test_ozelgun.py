"""Özel günler: bayramda bayrak, 10 Kasım / millî yasta gri logo + siyah fular; sahip ayarları, firma kapatma, her yerde betik."""
import sys, os, threading, time, socket, functools, http.server
sys.path.insert(0, os.path.dirname(__file__)); import boot
from ilk_giris import ilk_giris_kapat
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
import uvicorn
from starlette.testclient import TestClient
from playwright.sync_api import sync_playwright
s = boot.server; ok, bad = [], []
import ozelgun
from datetime import date
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-600:]))
def eq(a, b):
    assert a == b, (a, b)
SHOT = os.environ.get("SHOT", "/tmp/og")
os.makedirs(SHOT, exist_ok=True)
with TestClient(s.app) as c:
    A = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": "admin@servis.com", "password": "admin123"}).json()["token"]}
    def takvim():
        a = {k: dict(v) for k, v in ozelgun.VARSAYILAN.items()}
        eq(ozelgun.aktif(a, date(2026, 10, 29))["ust"], "103. yıl")
        eq(ozelgun.aktif(a, date(2027, 4, 23))["ust"], "107. yıl")
        eq(ozelgun.aktif(a, date(2026, 11, 10))["tip"], "yas")
        eq(ozelgun.aktif(a, date(2026, 12, 1)), None)
        a["gunler"]["29ekim"] = False; eq(ozelgun.aktif(a, date(2026, 10, 29)), None)
        a["yas"] = {"acik": True, "ust": "Başımız sağ olsun", "alt": "", "bitis": "2026-12-03"}
        eq(ozelgun.aktif(a, date(2026, 12, 2))["tip"], "yas"); eq(ozelgun.aktif(a, date(2026, 12, 4)), None)
    t("takvim, yıl sayısı, kapalı gün, yas bitişi", takvim)
    t("önizleme ucu", lambda: eq(c.get("/api/public/ozel-gun?onizle=29ekim").json()["aktif"]["ek"], ""))
    t("betik ve görseller sunulur", lambda: [eq(c.get(u).status_code, 200) for u in ("/api/public/ozelgun.js", "/api/public/ozelgun/bayrak.webp", "/api/public/ozelgun/kurdele.webp", "/api/public/ozelgun/balon.webp")] and eq(c.get("/api/public/ozelgun/../ozelgun.py").status_code, 404))
    def sahip():
        r = c.put("/api/admin/ozel-gun", json={"yas": {"acik": True, "ust": "Başımız sağ olsun", "alt": "Deneme", "bitis": "2099-01-01"}, "kapsam": {"musteri": True}}, headers=A); eq(r.status_code, 200)
        eq(r.json()["bugun"]["ust"], "Başımız sağ olsun")
        eq(c.get("/api/public/ozel-gun?k=site").json()["aktif"]["alt"], "Deneme")
        eq(c.put("/api/admin/ozel-gun", json={"yas": {"acik": True, "bitis": "01.01.2099"}}, headers=A).status_code, 422)
        c.put("/api/admin/ozel-gun", json={"kapsam": {"site": False}}, headers=A)
        eq(c.get("/api/public/ozel-gun?k=site").json()["aktif"], None); eq(c.get("/api/public/ozel-gun?k=panel").json()["aktif"]["tip"], "yas")
        c.put("/api/admin/ozel-gun", json={"kapsam": {"site": True}}, headers=A)
    t("sahip millî yası açar, kapsam çalışır", sahip)
    j = c.post("/api/public/demo", json={"name": "Ayşe Yılmaz", "phone": "05524165792", "firm": "Yılmaz Kombi", "sector": "E-ticaret"}).json()
    EMAIL, PW = j["email"], j["password"]
    F = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": EMAIL, "password": PW}).json()["token"]}
    async def hazirla():
        f = await s.db.main().firms.find_one({"login_email": EMAIL}, {"_id": 0, "db": 1, "id": 1})
        await s.db.firm(f["db"]).users.update_one({"email": EMAIL}, {"$unset": {"must_change": ""}}); s.speed._USERS.clear()
        await s.db.main().firm_domains.insert_one({"domain": "yilmazkombi.com", "firm_id": f["id"], "status": "yayinda"})
    c.portal.call(hazirla)
    def firma():
        eq(c.get("/api/firm/ozel-gun", headers=F).json()["acik"], True)
        eq(c.get("/api/public/ozel-gun?k=musteri", headers={"host": "www.yilmazkombi.com"}).json()["aktif"]["tip"], "yas")
        c.put("/api/firm/ozel-gun", json={"acik": False}, headers=F)
        eq(c.get("/api/public/ozel-gun?k=musteri", headers={"host": "yilmazkombi.com"}).json()["aktif"], None)
        eq(c.get("/api/public/ozel-gun?k=musteri", headers={"host": "baska.com"}).json()["aktif"]["tip"], "yas")
        c.put("/api/firm/ozel-gun", json={"acik": True}, headers=F)
        assert c.get("/api/admin/ozel-gun", headers=F).status_code in (401, 403)
    t("firma kendi sitesinde kapatabilir; sahip ucu firmaya kapalı", firma)
    t("müşteri sitesine betik eklenir", lambda: (lambda h: None if 'ozelgun.js" data-k="musteri"' in h else (_ for _ in ()).throw(AssertionError("yok")))(c.get("/tema-onizleme/1-kombi.html").text))
    c.put("/api/admin/ozel-gun", json={"yas": {"acik": False}}, headers=A)

port = socket.socket(); port.bind(("127.0.0.1", 0)); PORT = port.getsockname()[1]; port.close()
srv = uvicorn.Server(uvicorn.Config(s.app, host="127.0.0.1", port=PORT, log_level="critical")); threading.Thread(target=srv.run, daemon=True).start()
sp = socket.socket(); sp.bind(("127.0.0.1", 0)); SP = sp.getsockname()[1]; sp.close()
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.path.join(os.path.dirname(__file__), "..", "site"))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
hs = http.server.ThreadingHTTPServer(("127.0.0.1", SP), functools.partial(Q, directory=os.path.join(os.path.dirname(__file__), "..", "site"))); threading.Thread(target=hs.serve_forever, daemon=True).start()
for _ in range(60):
    try: sk = socket.create_connection(("127.0.0.1", PORT), 0.3); sk.close(); break
    except OSError: time.sleep(0.2)
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    def sayfa(w=1366, h=800):
        pg = br.new_page(viewport={"width": w, "height": h}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("http://127.0.0.1:%d/api/**" % SP, lambda r: r.fulfill(response=pg.request.fetch(r.request.url.replace(str(SP), str(PORT)))))
        pg.add_init_script("document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='#okc,.cerez,[id*=cookie],[class*=cookie]{display:none!important}';document.head.appendChild(s)})")
        return pg, errs
    def site(k, w=1366):
        pg, errs = sayfa(w); pg.goto("http://127.0.0.1:%d/?ozelgun=%s" % (SP, k)); pg.wait_for_selector(".og-b", timeout=10000); pg.wait_for_timeout(3500)
        pg.screenshot(path="%s/site-%s-%d.png" % (SHOT, k, w), clip={"x": 0, "y": 0, "width": w, "height": 160})
        if k in ("10kasim", "yas"): assert pg.locator("a.logo .og-f").count() == 1
        assert not errs, errs; pg.close()
    t("platform sitesi 29 Ekim", lambda: site("29ekim"))
    t("platform sitesi 23 Nisan", lambda: site("23nisan"))
    t("platform sitesi 10 Kasım", lambda: site("10kasim"))
    t("platform sitesi telefon", lambda: site("29ekim", 390))
    t("platform sitesi telefon yas", lambda: site("yas", 390))
    def normal():
        pg, errs = sayfa(); pg.goto("http://127.0.0.1:%d/" % SP); pg.wait_for_timeout(1500); assert pg.locator(".og-b").count() == 0; pg.close()
    t("özel gün yokken hiçbir şey eklenmez", normal)
    def tema(k):
        pg, errs = sayfa(); pg.goto("http://127.0.0.1:%d/tema-onizleme/1-kombi.html?ozelgun=%s" % (PORT, k)); pg.wait_for_selector(".og-b", timeout=10000); pg.wait_for_timeout(900)
        pg.screenshot(path="%s/tema-%s.png" % (SHOT, k), clip={"x": 0, "y": 0, "width": 1366, "height": 200}); pg.close()
    t("müşteri teması 30 Ağustos", lambda: tema("30agustos"))
    t("müşteri teması 10 Kasım", lambda: tema("10kasim"))
    def panel(k, w=1366):
        pg, errs = sayfa(w)
        pg.goto("http://127.0.0.1:%d/salon?ozelgun=%s" % (PORT, k)); pg.wait_for_selector("#lf", timeout=15000)
        pg.fill("#lf input[name=email]", EMAIL); pg.fill("#lf input[name=password]", PW); pg.click("#lb"); pg.wait_for_selector("#app:not([hidden])", timeout=15000)
        pg.wait_for_selector(".og-b", timeout=10000); pg.wait_for_timeout(900)
        pg.screenshot(path="%s/panel-%s-%d.png" % (SHOT, k, w), clip={"x": 0, "y": 0, "width": w, "height": 140})
        assert not errs, errs; pg.close()
    t("panel 29 Ekim", lambda: panel("29ekim"))
    t("panel 10 Kasım", lambda: panel("10kasim"))
    t("panel telefon", lambda: panel("10kasim", 390))
    br.close()
srv.should_exit = True
print("OK", len(ok)); print("FAIL", len(bad))
for n, e in bad: print("--", n, e)
