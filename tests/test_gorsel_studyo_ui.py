"""Ürün düzenleyicide görsel stüdyosu (tarayıcı)."""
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
    import io, random
    from PIL import Image, ImageDraw
    _im = Image.new("RGB", (1200, 900), (248, 248, 248)); ImageDraw.Draw(_im).ellipse((250, 150, 800, 750), fill=(190, 40, 50))
    _b = io.BytesIO(); _im.save(_b, "JPEG", quality=88)
    c.cookies.clear()
    IMG = c.post("/api/upload", headers=H, files={"file": ("u.jpg", _b.getvalue(), "image/jpeg")}).json()["url"]
    pid = c.post("/api/yp/products", headers=H, json={"name": "Keten Gömlek", "price": 900,
                                                      "cost": 400, "stock": 30, "images": [IMG]}).json()["id"]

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
        pg.evaluate("location.hash='#urun'"); pg.wait_for_selector("[data-a=urun-yeni]", timeout=8000)
        pg.click("[data-a=urun-yeni]"); pg.wait_for_selector("#ueimgs", state="attached", timeout=8000)
        pg.evaluate("document.getElementById('ueimgs').scrollIntoView()"); pg.wait_for_timeout(300)
        pg.evaluate("(u)=>{UE.images.push(u);ueImgs()}", IMG)
        assert pg.eval_on_selector_all("#ueimgs figure", "a=>a.length") == 1
        assert "Stüdyo" in pg.inner_text("#ueimgs")
    t("düzenleyicide görselde Stüdyo düğmesi var", a)

    def b():
        pg.evaluate("document.querySelector('[data-a=st-ac]').click()"); pg.wait_for_selector("#stf", timeout=5000)
        pg.click("[data-a=st-onizle]"); pg.wait_for_selector("#stonizle img", timeout=15000)
        src = pg.get_attribute("#stonizle img", "src"); assert src.startswith("data:image/jpeg;base64,"), src[:40]
    t("önizleme sonucu gösteriyor", b)

    def d():
        pg.click("[data-a=st-ekle]"); pg.wait_for_function("UE.images.length===2", timeout=15000)
        n = pg.evaluate("UE.images"); assert n[0].startswith("/api/files/") and n[1].startswith("/api/files/") and n[0] != n[1], n
        assert pg.eval_on_selector_all("#ueimgs figure", "a=>a.length") == 2
    t("Görsele ekle: stüdyo görseli özgünün yanına eklenir", d)

    def e():
        pg.evaluate("document.querySelector('#ueimgs figure:nth-child(1) [data-a=st-ac]').click()"); pg.wait_for_selector("#stf")
        pg.select_option("#stf select[name=zemin]", "gri"); pg.click("[data-a=st-yerine]")
        pg.wait_for_function("document.querySelector('#stf')===null", timeout=15000)
        assert pg.evaluate("UE.images.length") == 2 and pg.evaluate("UE.images[0]") != IMG
    t("Yerine koy: görsel değişir, sayı artmaz", e)

    def f():
        pg.evaluate("document.querySelector('#ueimgs figure:nth-child(1) [data-a=st-ac]').click()"); pg.wait_for_selector("#stf")
        pg.evaluate("ST.url='/api/files/yok/yok.jpg'"); pg.click("[data-a=st-onizle]"); pg.wait_for_selector("#stm:not([hidden])", timeout=8000)
        assert "bulunamadı" in pg.inner_text("#stm")
        pg.click(".md [data-a=close]")
    t("hata iletisi pencerede gösteriliyor", f)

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
