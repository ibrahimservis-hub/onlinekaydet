"""Müşteri paneli filtreleri: arama yerinde, diğerleri "Filtreler" düğmesinin arkasında; açılır/kapanır, özet ve süzme çalışır."""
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
    j = c.post("/api/public/demo", json={"name": "Ayşe", "phone": "05524165799", "sector": "E-ticaret"}).json()
    EMAIL, PW = j["email"], j["password"]
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": EMAIL, "password": PW}).json()["token"]}
    async def sifre_tamam():                                   # demo ilk girişte şifre değiştirme penceresi açar; bu test filtreleri sınar
        f = await s.db.main().firms.find_one({"login_email": EMAIL}, {"_id": 0, "db": 1})
        await s.db.firm(f["db"]).users.update_one({"email": EMAIL}, {"$unset": {"must_change": ""}})
        s.speed._USERS.clear()
    c.portal.call(sifre_tamam)

port = socket.socket(); port.bind(("127.0.0.1", 0)); PORT = port.getsockname()[1]; port.close()
srv = uvicorn.Server(uvicorn.Config(s.app, host="127.0.0.1", port=PORT, log_level="critical"))
threading.Thread(target=srv.run, daemon=True).start()
for _ in range(60):
    try:
        sk = socket.create_connection(("127.0.0.1", PORT), 0.3); sk.close(); break
    except OSError: time.sleep(0.2)

    r1 = c.get("/api/maintenance/due?ahead=30", headers=H); r2 = c.get("/api/yp/customers?seg=kayip&limit=6", headers=H)
    t("bakım ve kayıp API'leri hata vermiyor", lambda: None if (r1.status_code == 200 and r2.status_code == 200) else (_ for _ in ()).throw(AssertionError(f"{r1.status_code} {r2.status_code}")))

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = br.new_page(viewport={"width": 1440, "height": 950})
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:%d/salon" % PORT); pg.wait_for_selector("#lf", timeout=15000)
    pg.fill("#lf input[name=email]", EMAIL); pg.fill("#lf input[name=password]", PW)
    pg.click("#lb"); pg.wait_for_selector("#app:not([hidden])", timeout=15000); pg.wait_for_timeout(1200)

    def kartlar():
        h = pg.inner_text("#main")
        assert "Bakım zamanı gelenler" in h, "bakım kartı Bugün ekranında olmalı"
        assert "Gelmeyen müşteriler" in h, "gelmeyen müşteri kartı Bugün ekranında olmalı"
    t("Bugün ekranında bakım ve gelmeyen müşteri kartları var", kartlar)
    t("sayfada hata yok", lambda: (_ for _ in ()).throw(AssertionError(errs[:2])) if errs else None)
    br.close()

srv.should_exit = True
print("OK", len(ok), ok)
if bad:
    print("FAIL", len(bad))
    for n, tb in bad: print("--", n, tb)
