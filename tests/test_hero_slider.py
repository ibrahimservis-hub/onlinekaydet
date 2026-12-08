"""Ana sayfa banner (hero) slaytları: metin kaçışı, ok/nokta geçişi, sarma."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "panel"))
import bake
from playwright.sync_api import sync_playwright

ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception as e: bad.append((n, repr(e)[:300]))

H = {"enabled": True, "mode": "slides", "autoplay": False, "interval": 5, "height": 300, "overlay": 0.3, "slides": [
    {"title": "Birinci <b>x</b>", "text": "Metin & \"tırnak\"", "cta_text": "Gönder", "cta_url": "/a"},
    {"title": "İkinci", "text": "", "cta_text": "", "cta_url": ""},
    {"title": "Üçüncü", "text": "", "cta_text": "", "cta_url": ""}]}
html = bake.hero_html(H, "")
t("başlık/metin kaçış", lambda: (None if "&lt;b&gt;" in html and "<b>x</b>" not in html else (_ for _ in ()).throw(AssertionError("kaçış yok"))))

page = "<!doctype html><html><head><meta charset='utf-8'><style>%s</style></head><body>%s</body></html>" % (bake.HERO_CSS, html)
d = tempfile.mkdtemp(); fp = os.path.join(d, "index.html")
open(fp, "w", encoding="utf-8").write(page)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1024, "height": 500})
    pg.goto("file://" + fp)
    cur = lambda: pg.evaluate("[...document.querySelectorAll('.spc-slide')].findIndex(s=>s.classList.contains('on'))")
    t("başlangıç ilk slayt", lambda: None if cur() == 0 else (_ for _ in ()).throw(AssertionError(cur())))
    pg.click("[data-d='1']")
    t("ileri ok", lambda: None if cur() == 1 else (_ for _ in ()).throw(AssertionError(cur())))
    pg.click("[data-d='-1']"); pg.click("[data-d='-1']")
    t("geri ok sarar", lambda: None if cur() == 2 else (_ for _ in ()).throw(AssertionError(cur())))
    pg.click(".spc-dots i[data-i='1']")
    t("nokta geçişi", lambda: None if cur() == 1 else (_ for _ in ()).throw(AssertionError(cur())))
    b.close()

print("OK %d geçti" % len(ok) if not bad else "HATA %d" % len(bad))
for n, e in bad: print("  ✗", n, e)
sys.exit(1 if bad else 0)
