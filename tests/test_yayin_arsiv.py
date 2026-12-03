"""Yayın indirme: az dosyada tek tek (paralel) indirilir, çok dosyada arşiv akıtılıp yalnızca istenenler alınır."""
import sys, os, io, tarfile
sys.path.insert(0, os.path.dirname(__file__)); import boot
import logging; logging.disable(logging.CRITICAL)
import otomasyon as o
ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-600:]))
A = {"yayin": {"repo": "x/y", "token": ""}}
def a():
    CAGRI = []
    o._ham = lambda a_, sha, y: (CAGRI.append(y), ("icerik:" + y).encode())[1]
    r = o._arsiv(A, "abc", ["site/a.html", "panel/b.py", "site/a.html"])
    assert r == {"site/a.html": b"icerik:site/a.html", "panel/b.py": b"icerik:panel/b.py"} and sorted(CAGRI) == ["panel/b.py", "site/a.html"], (r, CAGRI)
t("az dosya: tekrarsız, tek tek indirilir (arşiv indirilmez)", a)
def b():
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for yol, ic in {"site/1.html": b"bir", "site/2.html": b"iki", "site/dev-resim.webp": b"X" * 1000}.items():
            ti = tarfile.TarInfo("sahip-depo-sha1/" + yol); ti.size = len(ic); tf.addfile(ti, io.BytesIO(ic))
    veri = buf.getvalue()
    class Raw(io.BytesIO):
        decode_content = False
    class Resp:
        status_code = 200
        def __init__(s): s.raw = Raw(veri)
    o.requests.get = lambda url, **k: Resp()
    yollar = ["site/1.html", "site/2.html"] + ["site/yok%d.html" % i for i in range(150)]
    r = o._arsiv(A, "abc", yollar)
    assert r == {"site/1.html": b"bir", "site/2.html": b"iki"}, list(r)
t("çok dosya: arşiv akıtılır, yalnızca istenen dosyalar belleğe alınır", b)
print(len(ok), "geçti", len(bad), "kaldı")
for n, e in bad: print("X", n, e)
sys.exit(1 if bad else 0)
