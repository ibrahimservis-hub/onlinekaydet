"""Ürün görseli stüdyosu: zemin temizleme, ortalama, gölge, uyarılar, uç, güvenlik."""
import sys, os, io, base64, random, time
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from PIL import Image, ImageDraw
from starlette.testclient import TestClient
import gorsel_studyo as G
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-900:]))

def urun(bg=(250, 250, 250), gurultu=3, boyut=(1400, 1000)):
    random.seed(1)
    im = Image.new("RGB", boyut, bg)
    d = ImageDraw.Draw(im)
    d.ellipse((300, 200, 900, 800), fill=(200, 30, 40))          # kırmızı ürün, sol tarafta
    d.rectangle((550, 450, 760, 520), fill=(30, 30, 30))
    px = im.load()
    for _ in range(40000):
        x, y = random.randrange(boyut[0]), random.randrange(boyut[1])
        c = px[x, y]; k = random.randint(-gurultu, gurultu)
        px[x, y] = tuple(max(0, min(255, v + k)) for v in c)
    b = io.BytesIO(); im.save(b, "JPEG", quality=88); return b.getvalue()

def ac(b): return Image.open(io.BytesIO(b)).convert("RGB")

def a():
    cikti, tur, uyari = G.studyo(urun(), "beyaz", 1000, 8, True, 30)
    im = ac(cikti)
    assert im.size == (1000, 1000) and tur == "image/jpeg" and not uyari, (im.size, uyari)
    assert im.getpixel((5, 5)) == (255, 255, 255) and im.getpixel((995, 995)) == (255, 255, 255)
    r, g, b = im.getpixel((500, 320))
    assert r > 150 and g < 90 and b < 90, "ürün ortada ve rengi korunmalı: %s" % ((r, g, b),)
    # ürün sol taraftaydı, çıktıda ortalanmış: sol ve sağ boşluk benzer
    gri = im.convert("L").point(lambda v: 255 if v < 200 else 0); kb = gri.getbbox()
    sol, sag = kb[0], 1000 - kb[2]
    assert abs(sol - sag) < 40, (sol, sag, kb)
t("düz zeminli ürün temizlenir, kareye ortalanır, rengi korunur", a)

def b():
    cikti, tur, _ = G.studyo(urun(), "#102a43", 800, 8, False, 30)
    im = ac(cikti); assert im.getpixel((5, 5)) == (16, 42, 67), im.getpixel((5, 5))
    cikti, tur, _ = G.studyo(urun(), "beyaz", 800, 8, True, 30, seffaf=True)
    im = Image.open(io.BytesIO(cikti)); assert tur == "image/png" and im.mode == "RGBA" and im.getpixel((3, 3))[3] == 0
    assert im.getpixel((400, 250))[3] == 255
t("renkli zemin ve şeffaf PNG", b)

def c():
    # zemin gürültülü beyaz değil, krem; yine de ayrılır
    cikti, _t, uy = G.studyo(urun(bg=(232, 224, 205)), "gri", 800, 8, True, 30)
    assert ac(cikti).getpixel((4, 4)) == (243, 244, 246)
    # kalabalık zemin: uyarı ya da hata
    rnd = Image.effect_noise((900, 700), 90).convert("RGB")
    bb = io.BytesIO(); rnd.save(bb, "PNG")
    try:
        _o, _t2, uy2 = G.studyo(bb.getvalue(), "beyaz", 800, 8, True, 30)
        assert uy2, "düz olmayan zeminde uyarı verilmeli"
    except G.Hata:
        pass
    # tamamı tek renk
    bb = io.BytesIO(); Image.new("RGB", (400, 400), (250, 250, 250)).save(bb, "PNG")
    try: G.studyo(bb.getvalue(), "beyaz", 800, 8, True, 30); assert False, "boş görselde hata beklenir"
    except G.Hata as e: assert "Ürün seçilemedi" in str(e)
    try: G.studyo(b"degil", "beyaz"); assert False
    except G.Hata as e: assert "okunamadı" in str(e)
    try: G.studyo(urun(), "mor?"); assert False
    except G.Hata: pass
t("krem zemin; kalabalık zeminde uyarı; boş ve bozuk görselde anlaşılır hata", c)

def d():
    t0 = time.time(); G.studyo(urun(boyut=(3000, 2400)), "beyaz", 1600, 8, True, 30); sure = time.time() - t0
    assert sure < 12, "büyük fotoğraf çok yavaş: %.1f sn" % sure
t("3000x2400 fotoğraf makul sürede işlenir", d)

def e():
    for u in ("http://127.0.0.1/x.png", "http://10.0.0.5/a.jpg", "http://localhost/a.jpg", "file:///etc/passwd", "ftp://x/y.png", "http://169.254.169.254/latest"):
        try: G.disaridan_indir(u); assert False, u
        except G.Hata: pass
t("dış adresten indirmede yerel ve özel ağ adresleri reddedilir", e)

with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Ayşe Yılmaz", "phone": "05524165755", "sector": "E-ticaret"}).json()
    c.cookies.clear()
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": j["email"], "password": j["password"]}).json()["token"]}
    c.cookies.clear()
    def f():
        up = c.post("/api/upload", headers=H, files={"file": ("u.jpg", urun(), "image/jpeg")}).json()
        r = c.post("/api/yp/gorsel/studyo", headers=H, json={"url": up["url"], "zemin": "beyaz", "boyut": 1000})
        assert r.status_code == 200, r.text
        j2 = r.json(); assert j2["onizleme"].startswith("data:image/jpeg;base64,") and "url" not in j2
        raw = base64.b64decode(j2["onizleme"].split(",")[1]); assert Image.open(io.BytesIO(raw)).size[0] <= 640
        r = c.post("/api/yp/gorsel/studyo", headers=H, json={"url": up["url"], "kaydet": True, "boyut": 1000}).json()
        assert r["url"].startswith("/api/files/") and r["url"] != up["url"]
        g = c.get(r["url"], headers=H); assert g.status_code == 200 and Image.open(io.BytesIO(g.content)).size == (1000, 1000)
    t("uç: önizleme, kaydetme ve kaydedilen dosyanın sunulması", f)

    def g():
        assert c.post("/api/yp/gorsel/studyo", headers=H, json={}).status_code == 422
        assert c.post("/api/yp/gorsel/studyo", headers=H, json={"url": "/api/files/baska/yol.jpg"}).status_code == 404
        assert c.post("/api/yp/gorsel/studyo", headers=H, json={"url": "http://127.0.0.1/a.png"}).status_code == 422
        bos = c.post("/api/upload", headers=H, files={"file": ("b.png", (lambda: (lambda b: (Image.new("RGB", (300, 300), (250, 250, 250)).save(b, "PNG"), b.getvalue())[1])(io.BytesIO()))(), "image/png")}).json()
        r = c.post("/api/yp/gorsel/studyo", headers=H, json={"url": bos["url"]}); assert r.status_code == 422 and "Ürün seçilemedi" in r.text, r.text
        c.cookies.clear()
        assert c.post("/api/yp/gorsel/studyo", json={"url": "x"}).status_code in (401, 403)
    t("uç: eksik, başkasının dosyası, yerel adres, boş görsel ve oturumsuz istek", g)

print("OK %d" % len(ok)) if not bad else [print("HATA", n, "\n", m) for n, m in bad]
sys.exit(1 if bad else 0)
