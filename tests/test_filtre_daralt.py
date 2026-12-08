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

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = br.new_page(viewport={"width": 1440, "height": 950})
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e) + " | " + (e.stack or "")[:400]))
    pg.goto("http://127.0.0.1:%d/salon" % PORT); pg.wait_for_selector("#lf", timeout=15000)
    pg.fill("#lf input[name=email]", EMAIL); pg.fill("#lf input[name=password]", PW)
    pg.click("#lb"); pg.wait_for_selector("#app:not([hidden])", timeout=15000); pg.wait_for_timeout(500)
    pg.click("a[data-r=musteri]"); pg.wait_for_selector("#mq", timeout=8000); pg.wait_for_timeout(300)

    def a():
        assert pg.is_visible("#mq"), "arama kutusu görünmeli"
        assert pg.eval_on_selector_all("#main .fd-btn", "a=>a.length") >= 1, "Filtreler düğmesi yok"
        assert not pg.is_visible("#mseg"), "süzgeçler kapalıyken gizli olmalı"
    t("arama açık, süzgeçler düğmenin arkasında gizli", a)

    def b():
        pg.click("#main .fd-btn >> nth=0"); pg.wait_for_timeout(200)
        assert pg.is_visible("#mseg"), "düğmeye basılınca süzgecler açılmalı"
        assert pg.get_attribute("#main .fd-btn >> nth=0", "aria-expanded") == "true"
    t("Filtreler düğmesi süzgeçleri açıyor", b)

    def c_():
        chips = pg.eval_on_selector_all("#mseg .chip", "a=>a.map(x=>x.textContent.trim())")
        assert len(chips) >= 2, chips
        pg.click("#mseg .chip >> nth=1"); pg.wait_for_timeout(400)
        assert pg.is_visible("#mseg"), "seçimden sonra süzgeç açık kalmalı"
        assert "1" in pg.inner_text("#main .fd-btn >> nth=0"), "aktif süzgeç sayısı görünmeli"
        assert not errs, errs
    t("süzgeç seçimi çalışıyor, açık kalıyor, özet gösteriyor", c_)

    def d():
        pg.fill("#mq", "zzzz-yok"); pg.wait_for_timeout(500)
        assert pg.is_visible("#mq") and pg.input_value("#mq") == "zzzz-yok"
        assert not errs, errs
    t("arama kutusu süzmeye devam ediyor", d)
    br.close()
print("OK", len(ok), ok); print("FAIL", len(bad))
for n, e in bad: print("--", n, e)
