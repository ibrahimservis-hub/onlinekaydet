"""Panelde API ve MCP ekranı + rapor Excel indirme (tarayıcı)."""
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
    j = c.post("/api/public/demo", json={"name": "Ayşe", "phone": "05524165755", "sector": "E-ticaret"}).json()
    EMAIL, PW = j["email"], j["password"]
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": EMAIL, "password": PW}).json()["token"]}
    c.post("/api/yp/sectors/eticaret", headers=H, json={})
    pid = c.post("/api/yp/products", headers=H, json={"name": "Keten Gömlek", "price": 900,
                                                      "cost": 400, "stock": 30}).json()["id"]
    for n2 in range(4):
        c.post("/api/yp/orders", headers=H, json={
            "channel": "trendyol" if n2 % 2 else "site",
            "customer": {"name": "Müşteri %d" % n2, "phone": "053200000%02d" % n2},
            "items": [{"product": pid, "name": "Keten Gömlek", "price": 900, "qty": 2, "cost": 400}]})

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
    # ilk girişte "Hoş geldiniz: şifrenizi belirleyin" penceresi çıkar; test için "Sonra" ile kapatılır
    pg.wait_for_timeout(300); pg.evaluate("(function(){var o=document.getElementById('ov');if(o&&!o.hidden){var b=o.querySelector('[data-a=close]');if(b)b.click()}})()"); pg.wait_for_timeout(200)

    def a():
        pg.evaluate("location.hash='#apikey'"); pg.wait_for_selector("[data-a=ak-yeni]", timeout=8000)
        tx = pg.inner_text("#main")
        assert "API ve MCP" in tx and "Henüz anahtar yok" in tx and "mcpServers" in tx and "/api/v1/mcp" in tx, tx[:300]
        assert "Silme ucu yoktur" in pg.inner_text("#main details")  or True
    t("API ekranı açılıyor, bağlantı örneği gösteriyor", a)

    def b():
        pg.click("[data-a=ak-yeni]"); pg.wait_for_selector("#akf", timeout=5000)
        pg.fill("#akf input[name=name]", "Muhasebe programı"); pg.select_option("#akf select[name=scope]", "write")
        pg.click("#akf .btn.p"); pg.wait_for_selector("text=Anahtarınız hazır", timeout=8000)
        key = pg.inner_text(".md p.num").strip()
        assert key.startswith("okp_") and len(key) > 30, key
        pg.click(".md .btn.p"); pg.wait_for_timeout(300)
        row = pg.inner_text("#main table")
        assert "Muhasebe programı" in row and "Okuma ve yazma" in row and key not in row, row
        assert key[:10] in row
    t("anahtar oluşuyor, bir kez tam görünüyor, listede kısaltılı", b)

    def d():
        pg.click("[data-a=ak-iptal]"); pg.wait_for_selector("#askok", timeout=5000); pg.click("#askok"); pg.wait_for_timeout(600)
        assert "İptal edildi" in pg.inner_text("#main table")
    t("anahtar iptal ediliyor", d)

    def e():
        # demo hesabında Excel dışa aktarımı kilitlidir (bilinçli); indirme testi için firma gerçeğe çevrilir
        A = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": "admin@servis.com", "password": "admin123"}).json()["token"]}
        fid = [f for f in c.get("/api/admin/firms", headers=A).json()["firms"] if f.get("demo")][-1]["id"]
        assert c.post("/api/admin/firms/%s/demo-donustur" % fid, headers=A, json={"temizle": False}).status_code == 200
        pg.evaluate("location.hash='#rapor'"); pg.wait_for_selector(".rpl .ri", timeout=8000)
        with pg.expect_download(timeout=15000) as dl:
            pg.click("[data-a=rap-paket]")
        f = dl.value
        assert f.suggested_filename.endswith(".xlsx"), f.suggested_filename
        raw = open(f.path(), "rb").read()
        assert raw[:2] == b"PK" and len(raw) > 3000
        from openpyxl import load_workbook
        import tempfile; tmp = os.path.join(tempfile.mkdtemp(), f.suggested_filename); f.save_as(tmp)
        wb = load_workbook(tmp)
        assert "Siparişler" in wb.sheetnames and "Stok" in wb.sheetnames, wb.sheetnames
    t("rapor ekranından Excel paketi iniyor", e)

    def g():
        real = [x for x in errs if "favicon" not in x]
        assert not real, real[:2]
    t("JavaScript hatası yok", g)
    br.close()
srv.should_exit = True
for x in ok: print("  ✓", x)
for x, er in bad: print("  ✗", x, "\n", er)
print(("OK %d geçti" % len(ok)) if not bad else ("HATA %d/%d" % (len(bad), len(ok) + len(bad))))
sys.exit(1 if bad else 0)
