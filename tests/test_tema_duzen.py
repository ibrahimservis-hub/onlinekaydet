"""Her tema ailesinde (c, k, numaralı, p, n; hizmet ve mağaza) düzenleyici işler: bölümler listelenir, yazı değişir,
bölüm yazı tipi değişir, bölüm gizlenir, resim değiştirilir ve önizlemede görünür."""
import sys, os, json, re, base64, io
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
ROOT = os.path.join(os.path.dirname(__file__), "..")
if not os.path.exists(os.path.join(ROOT, "themes", "html", "n31-neon-eticaret.html")):
    import subprocess; subprocess.run([sys.executable, "gen4.py"], cwd=os.path.join(ROOT, "themes"), capture_output=True)
    subprocess.run(["git", "checkout", "-q", "--", "panel/themes.json", "site/themes.json"], cwd=ROOT)
TEMALAR = sys.argv[1:] or ["k10-mobilya-forma", "k7-butik-giyim", "c01-makas", "k6-butik-kuafor", "1-kombi", "p01-cine-kombi", "n13-lux-kuafor", "n31-neon-eticaret", "n217-cine-pastane", "n91-lux-avukat"]
from PIL import Image
b = io.BytesIO(); Image.new("RGB", (64, 48), (200, 30, 30)).save(b, "PNG"); PNG = "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
ok, bad = [], []
with TestClient(boot.server.app) as c:
    tok = lambda e, p: {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": e, "password": p}).json()["token"]}
    A = tok("admin@servis.com", "admin123")
    r = c.post("/api/admin/firms", headers=A, json={"name": "Tema Deneme", "email": "td@x.com", "password": "sifre12345", "package": "tam", "sector": "eticaret"}); assert r.status_code == 200, r.text
    assert c.put("/api/admin/firms/%s" % r.json()["id"], headers=A, json={"premium_themes": True}).status_code == 200
    H = tok("td@x.com", "sifre12345")
    c.put("/api/site/features", headers=H, json={"shop_enabled": True})
    k = c.post("/api/site/image", headers=H, json={"data": PNG}).json()["k"]
    b2 = io.BytesIO(); Image.new("RGB", (64, 48), (30, 30, 200)).save(b2, "PNG")
    k2 = c.post("/api/site/image", headers=H, json={"data": "data:image/png;base64," + base64.b64encode(b2.getvalue()).decode()}).json()["k"]
    for slug in TEMALAR:
        try:
            r = c.put("/api/brand", headers=H, json={"theme": slug}); assert r.status_code == 200, (slug, r.text[:200])
            B = c.get("/api/site/blocks", headers=H).json()["blocks"]
            gor = [x for x in B if not x["hidden"]]
            assert len(gor) >= 3, (slug, "görünen bölüm az", [x["name"] for x in B])
            gizle = gor[-1]; T = []
            for x in gor[1:-1] + gor[:1]:
                T = c.get("/api/site/block-text", headers=H, params={"name": x["name"]}).json()["texts"]
                if T:
                    hedef = x["name"]; break
            assert T, (slug, hedef, "düzenlenebilir yazı yok")
            I = c.get("/api/site/block-images", headers=H, params={"name": hedef}).json()["images"]
            iblok = hedef
            if not I:                                   # resimli ilk bölümü bul
                for x in gor:
                    I = c.get("/api/site/block-images", headers=H, params={"name": x["name"]}).json()["images"]
                    if I:
                        iblok = x["name"]; break
            assert I, (slug, "hiçbir bölümde değiştirilebilir resim yok")
            prof = c.get("/api/site/profile", headers=H).json()["profile"]
            prof = dict(prof, edits={slug: {hedef: {str(T[0]["i"]): "ÖZEL YAZI 7781"}}}, blockstyle={slug: {hedef: {"h": "Playfair Display"}}},
                        imgedits={slug: {iblok: {str(I[0]["i"]): k}}}, layout={"order": [], "hidden": [gizle["name"]]})
            r = c.put("/api/site/profile", headers=H, json=prof); assert r.status_code == 200, r.text[:200]
            h = c.get("/api/site/preview", headers=H).text
            assert "ÖZEL YAZI 7781" in h, (slug, "yazı önizlemede yok")
            assert re.search(r"Playfair", h, re.I), (slug, "yazı tipi önizlemede yok")
            assert k in h, (slug, "yüklenen resim önizlemede yok")
            B2 = {x["name"]: x for x in c.get("/api/site/blocks", headers=H).json()["blocks"]}
            assert B2[gizle["name"]]["hidden"], (slug, "bölüm gizlenmedi")
            TI = c.get("/api/site/theme-images", headers=H).json()["images"]
            iv = [x for x in TI if x["pid"].startswith("im")]
            if iv:                                       # temanın kendi resim değişkenleri (gen3/gen4 temaları) bütün sitede değişir
                assert iv[0]["thumb"].startswith("data:image"), (slug, "tema resmi küçük görseli yok")
                prof = c.get("/api/site/profile", headers=H).json()["profile"]
                prof["imgmap"] = {slug: {iv[0]["pid"]: k2}}
                assert c.put("/api/site/profile", headers=H, json=prof).status_code == 200
                h = c.get("/api/site/preview", headers=H).text
                m = re.search(r'<style id="ok-imvar">(.*?)</style>', h)
                assert m and ("--%s:url(" % iv[0]["pid"]) in m.group(1), (slug, "tema resmi değişmedi")
            ok.append(slug)
        except AssertionError as e:
            bad.append((slug, str(e)[:300]))
# bütün temalarda en az bir resim değiştirilebilir olmalı (bölüm resmi ya da tema resmi)
sys.path.insert(0, os.path.join(ROOT, "panel")); import sitegen
yok = []
for t in json.load(open(os.path.join(ROOT, "panel", "themes.json"), encoding="utf-8")):
    f = os.path.join(ROOT, "themes", "html", t["slug"] + ".html")
    f = f if os.path.exists(f) else os.path.join(ROOT, "site", "tema-onizleme", t["slug"] + ".html")
    from bs4 import BeautifulSoup
    raw = open(f, encoding="utf-8").read() if os.path.exists(f) else ""
    if raw and not sitegen.theme_image_ids(raw) and not sitegen.img_nodes(BeautifulSoup(raw, "html.parser")):
        yok.append(t["slug"])
if yok:
    bad.append(("resimsiz temalar", ", ".join(yok[:20]) + " (%d)" % len(yok)))
else:
    ok.append("tüm temalar")
for s, e in bad:
    print("  ✗", s, e)
print("OK %d FAIL %d" % (len(ok), len(bad)))
sys.exit(1 if bad else 0)
