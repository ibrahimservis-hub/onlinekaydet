"""Yayın sonrası IndexNow (onlinekaydet.com): yalnız dizinlenebilir değişen sayfalar gider, doğrulama dosyası yazılır."""
import sys, os, tempfile, shutil
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
import otomasyon as o
ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-600:]))
class R:
    def __init__(s, c=200): s.status_code = c
GON = []
def post(url, json=None, timeout=0): GON.append((url, json)); return R(200)
def kok():
    d = tempfile.mkdtemp()
    open(os.path.join(d, "sitemap-sayfalar.xml"), "w").write('<urlset><url><loc>https://onlinekaydet.com/</loc></url><url><loc>https://onlinekaydet.com/fiyatlar.html</loc></url></urlset>')
    open(os.path.join(d, "sitemap-gorsel.xml"), "w").write('<urlset><url><loc>https://onlinekaydet.com/sadece-gorsel.html</loc></url></urlset>')
    return d
A = {"indexnow": {"acik": True, "ana_acik": True, "ana_alan": "onlinekaydet.com", "anahtar": "abc123"}}
def a():
    d = kok(); GON.clear()
    r = o.indexnow_ana(A, ["site/index.html", "site/fiyatlar.html", "site/m.html", "site/v9/kurumsal.css", "site/tema-onizleme/x.html", "panel/server.py"], d, post)
    assert r["durum"] == "gitti" and r["adet"] == 2, r
    body = GON[0][1]
    assert body["urlList"] == ["https://onlinekaydet.com/", "https://onlinekaydet.com/fiyatlar.html"], body
    assert body["key"] == "abc123" and body["keyLocation"] == "https://onlinekaydet.com/abc123.txt" and body["host"] == "onlinekaydet.com"
    assert open(os.path.join(d, "abc123.txt")).read() == "abc123"
    shutil.rmtree(d)
t("yalnız haritadaki değişen sayfalar gider; doğrulama dosyası yazılır; CSS/önizleme/noindex gitmez", a)
def b():
    d = kok(); GON.clear()
    assert o.indexnow_ana(A, ["site/v9/kurumsal.css", "panel/server.py"], d, post)["durum"] == "degisen_yok" and GON == []
    k = {"indexnow": {**A["indexnow"], "ana_acik": False}}
    assert o.indexnow_ana(k, ["site/index.html"], d, post)["durum"] == "kapali" and GON == []
    shutil.rmtree(d)
t("değişen sayfa yoksa ya da ayar kapalıysa istek gitmez", b)
def c():
    d = kok()
    r = o.indexnow_ana(A, ["site/index.html"], d, lambda *a, **k: R(403))
    assert r["durum"] == "hata" and r["kod"] == 403
    shutil.rmtree(d)
t("IndexNow hata kodu raporlanır", c)
print(len(ok), "geçti", len(bad), "kaldı")
for n, e in bad: print("X", n, e)
sys.exit(1 if bad else 0)
