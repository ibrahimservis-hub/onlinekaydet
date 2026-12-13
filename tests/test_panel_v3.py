"""Panel yazı tipleri kendi sunucumuzdan gelir; iki panel yeni görünümü ve kısayolları taşır."""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__)); import boot
from starlette.testclient import TestClient
s = boot.server
with TestClient(s.app) as c:
    r = c.get("/salon/font/plex-sans-latin-ext-600.woff2")
    assert r.status_code == 200 and r.headers["content-type"] == "font/woff2" and r.content[:4] == b"wOF2", r.status_code
    assert "immutable" in r.headers.get("cache-control", "")
    for bad in ("plex-sans-latin-600x", "plex-sans-latin-900", "x"):
        assert c.get("/salon/font/%s.woff2" % bad).status_code == 404, bad
    y = c.get("/salon").text
    for k in ('IBM Plex Sans', 'class="rfirm"', 'id="gp"', '<kbd>Ctrl K</kbd>', "'Gün'", '.ev.y{'):
        assert k in y, k
    used = set(re.findall(r"/salon/font/([a-z0-9-]+)\.woff2", y))
    assert used and all(os.path.isfile(os.path.join(os.path.dirname(__file__), "..", "panel", "fonts", u + ".woff2")) for u in used), used
    h = open(os.path.join(os.path.dirname(__file__), "..", "panel", "sahip", "index.html"), encoding="utf-8").read()
    for k in ('IBM Plex Sans', 'nav class="dnav"', 'nav class="mnav"', 'function dstSay', '"Talepler ve demolar"'):
        assert k in h, k
    for u in set(re.findall(r"/salon/font/([a-z0-9-]+)\.woff2", h)):
        assert c.get("/salon/font/%s.woff2" % u).status_code == 200, u
print("OK 1 FAIL 0")
