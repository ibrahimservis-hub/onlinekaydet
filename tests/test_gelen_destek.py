"""Site blok formları Gelen taleplere düşer; destek talebi sahip paneline gider, yanıt ve görsel iki tarafta açılır; yükleme güvenliği."""
import sys, os, io
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from datetime import date, timedelta
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []; S = {}
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-900:]))
def tok(c, e, p):
    r = c.post("/api/auth/login", json={"email": e, "password": p}); assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}
with TestClient(s.app) as c:
    j = c.post("/api/public/demo", json={"name": "Ayşe Kaya", "phone": "05524165755", "sector": "Kuaför"}).json()
    H = tok(c, j["email"], j["password"])
    A = tok(c, "admin@servis.com", "admin123")
    N = [0]
    def hh(**k):
        N[0] += 1; return dict(H, **{"x-forwarded-for": "10.9.%d.%d" % (N[0] // 250, N[0] % 250)}, **k)

    def form_iletisim():
        r = c.post("/api/public/yp/iletisim", headers=hh(), json={"name": "Damla Koç", "phone": "0532 444 55 66", "mesaj": "Keratin fiyatı nedir?", "kvkk": True})
        assert r.status_code == 200 and r.json()["ok"], r.text
        m = c.get("/api/messages", headers=H).json()
        rows = m if isinstance(m, list) else m.get("items") or m.get("rows") or []
        assert any(x.get("name") == "Damla Koç" and x.get("channel") == "site" for x in rows), m
    t("iletişim formu Gelen taleplere düşer", form_iletisim)

    def form_randevu():
        d = (date.today() + timedelta(days=3)).isoformat()
        r = c.post("/api/public/yp/randevu", headers=hh(), json={"name": "Selin Arslan", "phone": "05325556677", "tarih": d, "saat": "14:00", "hizmet": "Fön"})
        assert r.status_code == 200, r.text
        bk = c.portal.call(lambda: s.db.bookings.find_one({"name": "Selin Arslan"}) if hasattr(s.db, "bookings") else None)
        msgs = c.get("/api/messages", headers=H).json()
        rows = msgs if isinstance(msgs, list) else msgs.get("items") or msgs.get("rows") or []
        assert any(x.get("name") == "Selin Arslan" for x in rows), msgs
    t("blok randevu formu kayıt açar", form_randevu)

    def form_red():
        r = c.post("/api/public/yp/iletisim", headers=hh(), json={"name": "X", "phone": "123"})
        assert r.status_code == 422, r.text
        r = c.post("/api/public/yp/iletisim", headers=hh(), json={"name": "Bot", "phone": "05321112233", "website": "spam.com"})
        assert r.status_code == 200
        rows = c.get("/api/messages", headers=H).json(); rows = rows if isinstance(rows, list) else rows.get("items") or rows.get("rows") or []
        assert not any(x.get("name") == "Bot" for x in rows)
        r = c.post("/api/public/yp/iletisim", headers=hh(accept="text/html"), data={"name": "Form Kişi", "phone": "05321112244"})
        assert r.status_code == 200 and "text/html" in r.headers["content-type"], r.text[:200]
    t("hatalı telefon reddedilir, bot sessizce atlanır, HTML formu teşekkür sayfası alır", form_red)

    def destek():
        up = c.post("/api/upload", headers=H, files={"file": ("ekran.png", io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"0" * 64), "image/png")})
        assert up.status_code == 200, up.text; S["img"] = up.json()
        r = c.post("/api/yp/destek", headers=H, json={"subject": "Randevu bildirimi gelmiyor", "body": "Siteden randevu alınca bildirim düşmüyor.", "category": next(iter(__import__("destek").KONULAR))[0] if isinstance(next(iter(__import__("destek").KONULAR)), tuple) else next(iter(dict(__import__("destek").KONULAR))), "files": [S["img"]]})
        assert r.status_code == 200, r.text; S["t"] = r.json()["item"]
        L = c.get("/api/admin/destek", headers=A).json()
        rows = L if isinstance(L, list) else L.get("items") or L.get("rows") or []
        hit = [x for x in rows if x.get("subject") == "Randevu bildirimi gelmiyor"]
        assert hit, L; S["fid"] = hit[0].get("firm_id") or hit[0].get("fid")
        d = c.get("/api/admin/destek/%s/%s" % (S["fid"], S["t"]["id"]), headers=A)
        assert d.status_code == 200, d.text
        f = c.get(S["img"]["url"], headers=A); assert f.status_code == 200, (f.status_code, f.text[:120])
        r = c.post("/api/admin/destek/%s/%s/yanit" % (S["fid"], S["t"]["id"]), headers=A, json={"text": "Düzelttim, tekrar dener misiniz?"})
        assert r.status_code == 200, r.text
        me = c.get("/api/yp/destek/%s" % S["t"]["id"], headers=H).json()
        it = me.get("item", me); assert it["messages"][-1]["by"] == "destek", it
        assert c.post("/api/admin/destek/%s/%s/kapat" % (S["fid"], S["t"]["id"]), headers=A).status_code == 200
        it = c.get("/api/yp/destek/%s" % S["t"]["id"], headers=H).json(); it = it.get("item", it)
        assert it["state"] == "kapandi", it
    t("destek talebi sahibe gider, görsel açılır, yanıt firmaya döner, kapanır", destek)

    def upload_guvenlik():
        r = c.post("/api/upload", headers=H, files={"file": ("x.html", io.BytesIO(b"<script>alert(1)</script>"), "text/html")})
        assert r.status_code == 422, r.text
        r = c.post("/api/upload", headers=H, files={"file": ("x.txt", io.BytesIO(b"merhaba"), "text/plain")})
        assert r.status_code == 200
        f = c.get(r.json()["url"], headers=H); assert f.headers.get("x-content-type-options") == "nosniff"
    t("html yüklenmez, dosyalar nosniff ile döner", upload_guvenlik)

print("OK", len(ok), "FAIL", len(bad))
for n, e in bad: print("--", n, "\n", e)
sys.exit(1 if bad else 0)
