"""Temadaki mağaza bölümü yayında firmanın gerçek ürünlerini gösterir; sepete ekle mağaza sepetine, karta tıklama ürün sayfasına gider."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
import tema_magaza as T
ok = 0
TEMA = os.path.join(os.path.dirname(__file__), "..", "themes", "html", "n31-neon-eticaret.html")
if not os.path.isfile(TEMA):
    import subprocess
    subprocess.run([sys.executable, "gen4.py"], cwd=os.path.join(os.path.dirname(__file__), "..", "themes"), capture_output=True,
                   env=dict(os.environ, OK_APP_DIR=os.path.join(os.path.dirname(__file__), "..", "panel")))
    import shutil
    for p in ("panel/themes.json", "site/themes.json"):
        subprocess.run(["git", "checkout", "--", p], cwd=os.path.join(os.path.dirname(__file__), ".."))
raw = open(TEMA, encoding="utf-8").read()

# 1) saf dönüşüm: her yama tema betiğinde bulunur
ESHOP = 'class="hr hr-' in raw          # yeni e-ticaret motoru: canlı mağaza desteği betiğin içinde (window.__OKLIVE)
if not ESHOP:
    for a, b in T._YAMALAR:
        assert a in raw, a[:60]
else:
    assert "LIVE=!!W.__OKLIVE" in raw and "okcart-live" in raw and "/magaza#sepet" in raw
h = T.donustur(raw, [{"id": "p1", "slug": "keten-gomlek", "name": "Keten gömlek", "brand": "Atlas", "category": "Gömlek", "price": 899, "old_price": 1099,
                      "stock": 5, "images": ["/uploads/a.webp"]}], 70)
m = re.search(r"window\.__SHOP=(\[.*?\]);", h, re.S); D = json.loads(m.group(1))
assert D[0][1] == "Keten gömlek" and D[0][6] == "/uploads/a.webp" and D[0][7] == "keten-gomlek" and D[0][8] == "p1", D
assert "ÜR-1001" not in h and "window.__OKLIVE=1;" in h and "/magaza/urun/" in h
if not ESHOP:
    assert "okLiveAdd" in h and "Tüm ürünleri gör (70)" in h
assert T.donustur(h, []) == h                      # ikinci kez uygulanmaz
e = T.donustur(raw, [])
assert (ESHOP or "Ürünlerimiz çok yakında" in e) and json.loads(re.search(r"window\.__SHOP=(\[.*?\]);", e, re.S).group(1)) == []
ok += 1

# 2) yayında: mağazası açık firmanın sitesi kendi ürününü gösterir
s = boot.server
with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Deniz Butik", "phone": "05524165713", "sector": "E-ticaret"}).json()
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": j["email"], "password": j["password"]}).json()["token"]}
    assert c.put("/api/brand", headers=H, json={"theme": "n31-neon-eticaret"}).status_code == 200
    r = c.put("/api/site/features", headers=H, json={"shop_enabled": True}); assert r.status_code == 200, r.text
    r = c.post("/api/shop/products", headers=H, json={"name": "Örgü hırka", "price": 1290, "category": "Triko", "brand": "Nehir", "stock": 4, "active": True})
    assert r.status_code == 200, r.text
    h = c.get("/api/site/preview", headers=H).text
    D = json.loads(re.search(r"window\.__SHOP=(\[.*?\]);", h, re.S).group(1))
    names = [x[1] for x in D]
    # demo firma kendi örnek ürünleriyle gelir; hepsi gerçek kayıt (id dolu) olmalı
    assert "Örgü hırka" in names, names[:8]
    assert all(len(x) == 12 and x[8] and isinstance(x[11], list) for x in D), D[:2]
    assert any(["Yeni", "#00265b"] in x[11] for x in D), "ürün etiketleri vitrine gelmeli"
    assert "window.__OKLIVE=1;" in h
    assert ('class="hr hrm"' in h or 'class="hr hr-' in h) and 'id="hsq"' in h   # mağaza girişi: arama en üstte
    ok += 1
    # mağaza kapalıyken girişteki arama kutusu kalkar
    c.put("/api/site/features", headers=H, json={"shop_enabled": False})
    h = c.get("/api/site/preview", headers=H).text
    assert 'id="hsq"' not in h, "arama kutusu kalmadı olmalı"
    ok += 1
print("OK %d FAIL 0" % ok)
