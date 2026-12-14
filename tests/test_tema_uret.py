"""Sahip panelindeki tema listesi paket bilgisini taşır; 'Temaları yeniden üret' üreticiyi çalıştırır, themes.json bozulmaz;
mağaza önce temalarda ürün araması girişte, vitrin hemen altında."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
ROOT = os.path.join(os.path.dirname(__file__), "..")
c = TestClient(boot.server.app); c.__enter__()
tok = lambda e, p: {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": e, "password": p}).json()["token"]}
A = tok("admin@servis.com", "admin123")
ok = 0
once = json.load(open(os.path.join(ROOT, "panel", "themes.json"), encoding="utf-8"))
r = c.post("/api/admin/themes/generate", headers=A, json={})
assert r.status_code == 200 and r.json()["ok"], r.text[:400]
sonra = json.load(open(os.path.join(ROOT, "panel", "themes.json"), encoding="utf-8"))
assert [t["slug"] for t in once] == [t["slug"] for t in sonra], "themes.json temaları değişmemeli"
import tema_uret
assert tema_uret.guncel_mi() and tema_uret.uret()["ran"] is False      # kaynak değişmediyse yeniden üretmez
ok += 1
L = c.get("/api/admin/temalar", headers=A).json()["themes"]
mg = [t for t in L if t["shop"]]; sf = [t for t in L if t["store_first"]]
assert mg and sf and len(mg) < len(L)
ok += 1
for t in sf[:12]:
    h = open(os.path.join(ROOT, "themes", "html", t["slug"] + ".html"), encoding="utf-8").read()
    assert ('class="hr hrm"' in h or 'class="hr hr-' in h) and "yedek parça" not in h, t["slug"]
    if 'class="hr hr-' in h:   # e-ticaret motoru: girişle vitrin arasında yalnız mağaza bölümleri (kategoriler) olabilir
        a, b = h.find('class="hr hr-'), h.find('id="urunler"')
        ara = re.findall(r'<section[^>]+class="sec[^>]*>', h[a:b])
        assert 0 < a < b and all('data-shop' in x for x in ara), t["slug"] + ": vitrin girişin hemen altında olmalı"
    else:
        a, b = h.find('id="top2"'), h.find('id="urunler"')
        assert 0 < a < b and not re.search(r'<section[^>]+class="sec', h[a:b]), t["slug"] + ": vitrin girişin hemen altında olmalı"
ok += 1
p = c.get("/tema-onizleme/%s.html" % sf[0]["slug"])
assert p.status_code == 200 and 'id="hsq"' in p.text
ok += 1
subprocess.run(["git", "checkout", "-q", "--", "panel/themes.json", "site/themes.json"], cwd=ROOT)
print("OK %d FAIL 0" % ok)
