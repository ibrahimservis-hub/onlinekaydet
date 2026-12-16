"""Yönetim paneli: tema galerisi + onlinekaydet.com bölüm düzenleyicisi (tarayıcı testi)."""
import sys, os, threading, time, socket, tempfile, shutil
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"; os.environ["ANASITE_DIR"] = tempfile.mkdtemp()
import logging; logging.disable(logging.CRITICAL)
import uvicorn
from playwright.sync_api import sync_playwright
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n); print("  +", n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-900:])); print("  -", n)
port = socket.socket(); port.bind(("127.0.0.1", 0)); PORT = port.getsockname()[1]; port.close()
srv = uvicorn.Server(uvicorn.Config(s.app, host="127.0.0.1", port=PORT, log_level="critical"))
threading.Thread(target=srv.run, daemon=True).start()
for _ in range(60):
    try: sk = socket.create_connection(("127.0.0.1", PORT), 0.3); sk.close(); break
    except OSError: time.sleep(0.2)
import wsgiref  # noqa
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for W, H in ((1440, 900), (390, 800)):
        pg = br.new_page(viewport={"width": W, "height": H}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://127.0.0.1:%d/yonetim" % PORT); pg.wait_for_selector("#le", timeout=15000)
        pg.fill("#le", "admin@servis.com"); pg.fill("#lp", "admin123"); pg.click("button[type=submit]"); pg.wait_for_selector(".tbar", timeout=15000)
        def g():
            pg.evaluate("location.hash='#temalar'"); pg.wait_for_selector("img[src*=tema-thumb]", timeout=8000)
            n = pg.locator("img[src*=tema-thumb]").count(); assert n >= 60, n
            pg.select_option("select >> nth=0", "kombi"); pg.wait_for_timeout(700)
            assert 0 < pg.locator("img[src*=tema-thumb]").count() < 60
            assert pg.locator("a:has-text('Önizle')").first.get_attribute("href").startswith("/tema-onizleme/")
        t("%d: tema galerisi sektöre göre süzülür" % W, g)
        def a():
            pg.evaluate("location.hash='#anasite'"); pg.wait_for_selector("#an-alan input[data-k]", timeout=8000)
            e = pg.locator("#an-alan input[data-k]").first; v = e.input_value(); e.fill(v + " DENEME"); pg.click("#an-kay"); pg.wait_for_timeout(2500)
            h = open(os.path.join(os.environ["ANASITE_DIR"], "index.html"), encoding="utf-8").read()
            assert v + " DENEME" in h
        t("%d: ana sayfa bölümündeki yazı düzenlenip yayınlanır" % W, a)
        def sr():
            pg.evaluate("AN.tab='ortak';AN.sec='serit';anCiz()"); pg.wait_for_selector("#an-alan input[data-k]", timeout=8000)
            e = pg.locator("#an-alan input[data-k]").first; v = e.input_value(); e.fill("Kampanya bu ay"); pg.click("#an-kay"); pg.wait_for_timeout(2500)
            h = open(os.path.join(os.environ["ANASITE_DIR"], "fiyatlar.html"), encoding="utf-8").read()
            assert "Kampanya bu ay" in h
            pg.click(".an-er .tg"); pg.click("#an-kay"); pg.wait_for_timeout(2500)
            h = open(os.path.join(os.environ["ANASITE_DIR"], "index.html"), encoding="utf-8").read()
            assert ".uw-ann{display:none" in h.replace(" ", "")
            pg.click(".an-er .tg"); pg.click("#an-kay"); pg.wait_for_timeout(2500)
            assert ".uw-ann{display:none" not in open(os.path.join(os.environ["ANASITE_DIR"], "index.html"), encoding="utf-8").read().replace(" ", "")
        t("%d: üst şerit yazısı ve görünürlüğü tüm sayfalarda birlikte değişir" % W, sr)
        t("%d: JS hatası yok" % W, lambda: (_ for _ in ()).throw(AssertionError(errs)) if errs else None)
        pg.close()
    br.close()
# yayın: düzenlenen sayfa servis edilir
import passenger_wsgi as pw_
pw_._OVR = os.environ["ANASITE_DIR"]
def yay():
    r = pw_._ovr_file("/"); assert r and r.endswith("index.html"), r
    assert "DENEME" in open(r, encoding="utf-8").read()
t("düzenlenen ana sayfa sunucuda önce servis edilir", yay)
print("OK", len(ok), "FAIL", len(bad))
for n, e in bad: print(n, e)
shutil.rmtree(os.environ["ANASITE_DIR"], ignore_errors=True)
