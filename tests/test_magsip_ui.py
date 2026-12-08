"""Müşteri paneli: Mağaza siparişleri ekranı, Navlungo etiket/takip bağlantıları, arama (tarayıcı)."""
import sys, os, threading, time, socket
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
import uvicorn
from starlette.testclient import TestClient
from playwright.sync_api import sync_playwright

s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-800:]))

with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Ayşe Demir", "phone": "05524165761", "sector": "E-ticaret"}).json()
    EMAIL, PW = j["email"], j["password"]
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": EMAIL, "password": PW}).json()["token"]}
    c.put("/api/site/features", headers=H, json={"shop_enabled": True})

    async def firm_db():
        return (await s.db.main().firms.find_one({"demo": True}, {"_id": 0, "db": 1}, sort=[("created_at", -1)]))["db"]
    FDB = c.portal.call(firm_db)

    def seed_orders():
        async def go():
            tk = s.tenant.set_firm(FDB)
            try:
                for no, nv, st in [("SP-MAG-1", {"barcode_url": "https://nav.example/etiket/1", "tracking_url": "https://nav.example/takip/1", "post_number": "P1"}, "kargoda"),
                                   ("SP-MAG-2", {"barcode_url": "javascript:alert(1)"}, "onaylandi")]:
                    d = {"id": "id-" + no, "order_no": no, "status": st, "external": False,
                         "customer": {"name": "Ali <b>Veli</b>", "phone": "05551112233", "email": "a@b.com"},
                         "items": [{"product_id": "x", "name": "Kupa", "qty": 2, "price": 100}], "total": 200,
                         "payment": {"method": "kart", "status": "odendi"}, "tracking_no": "", "carrier": "Navlungo",
                         "created_at": time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime()), "history": [],
                         "fulfillment": {"navlungo": nv}}
                    await s.db.shop_orders.insert_one(d)
            finally:
                s.tenant.reset(tk)
        c.portal.call(go)
    seed_orders()

    def api_listesi():
        r = c.get("/api/shop/orders", headers=H)
        assert r.status_code == 200, r.text[:200]
        nos = [o["order_no"] for o in r.json()]
        assert "SP-MAG-1" in nos and "SP-MAG-2" in nos, nos
    t("API mağaza siparişlerini firma kapsamında listeliyor", api_listesi)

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
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:%d/salon" % PORT); pg.wait_for_selector("#lf", timeout=15000)
    pg.fill("#lf input[name=email]", EMAIL); pg.fill("#lf input[name=password]", PW)
    pg.click("#lb"); pg.wait_for_selector("#app:not([hidden])", timeout=15000); pg.wait_for_timeout(500)
    pg.evaluate("(function(){var o=document.getElementById('ov');if(o&&!o.hidden){var b=o.querySelector('[data-a=close]');if(b)b.click()}})()"); pg.wait_for_timeout(200)

    def nav():
        pg.evaluate("location.hash='#magsip'"); pg.wait_for_selector("#msT", timeout=8000)
        assert "Mağaza siparişleri" in pg.inner_text("#main h1"), pg.inner_text("#main")[:200]
    t("Mağaza siparişleri ekranı açılıyor", nav)

    def etiket():
        html = pg.inner_html("#msT")
        assert "Etiketi yazdır" in html and "https://nav.example/etiket/1" in html, html[:400]
        assert "https://nav.example/takip/1" in html
        assert "javascript:alert" not in html, "https dışı bağlantı basılmamalı"
        assert "<b>Veli</b>" not in html and "&lt;b&gt;Veli&lt;/b&gt;" in html, "müşteri adı kaçışlanmalı"
    t("Navlungo etiketi ve takip https bağlantısı, kötü bağlantı yok", etiket)

    def arama():
        pg.fill("#msq", "veli"); pg.wait_for_timeout(200)
        vis = pg.evaluate("[...document.querySelectorAll('#msT tr[data-s]')].filter(r=>r.style.display!=='none').length")
        assert vis >= 1, vis
        pg.fill("#msq", "zzzyok"); pg.wait_for_timeout(200)
        vis2 = pg.evaluate("[...document.querySelectorAll('#msT tr[data-s]')].filter(r=>r.style.display!=='none').length")
        assert vis2 == 0, vis2
    t("arama sipariş no, müşteri ve telefonla süzüyor", arama)

    def hata():
        assert not errs, errs[:3]
    t("sayfada JavaScript hatası yok", hata)
    br.close()

srv.should_exit = True
print("OK", len(ok), "geçti" if not bad else "")
for n, tb in bad:
    print("✗", n, tb)
print("HATA", len(bad))
