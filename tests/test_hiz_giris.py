"""Toplu okuma ucu yetkileri aynen uygular; giriş sayısı; açılamamış başvuru kendiliğinden açılır; lider süreç; WSGI yanıt boyu."""
import sys, os, time, json, asyncio
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
import demo, sektor
demo.IP_TEK = False
s = boot.server; db = s.db
with TestClient(s.app) as c:
    run = c.portal.call
    def tok(e, p):
        c.cookies.clear(); r = c.post("/api/auth/login", json={"email": e, "password": p}); c.cookies.clear()
        assert r.status_code == 200, r.text; return {"Authorization": "Bearer " + r.json()["token"]}
    A = tok("admin@servis.com", "admin123")
    f1 = c.post("/api/public/demo", json={"name": "Ayşe Bir", "phone": "05320000011", "sector": "kombi"}).json()
    demo._RATE.clear(); f2 = c.post("/api/public/demo", json={"name": "Ali İki", "phone": "05320000012", "sector": "kuafor"}).json()
    F1, F2 = tok(f1["email"], f1["password"]), tok(f2["email"], f2["password"])
    # --- toplu okuma: tek tek istekle aynı sonuç, yetki ve firma ayrımı korunur
    ys = ["/yp/boot", "/firm/users", "/customers", "/jobs", "/admin/firms", "/yok-boyle", "/coklu", "/../api/customers"]
    def coklu(h, y): c.cookies.clear(); r = c.post("/api/coklu", headers=h, json={"y": y}); assert r.status_code == 200, r.text; return r.json()["r"]
    for H in (F1, F2, A, {}):
        for y, r in zip(ys[:6], coklu(H, ys)):
            c.cookies.clear(); t = c.get("/api" + y, headers=H); assert r["s"] == t.status_code, (y, r, t.status_code)
            if t.status_code == 200:
                a, b = r["b"], t.json(); [d.pop("now", None) for d in (a, b) if isinstance(d, dict)]; assert a == b, y
    r = coklu(F1, ys); assert r[4]["s"] == 403 and r[6]["s"] == 400 and r[7]["s"] == 400, [x["s"] for x in r]
    assert [x["name"] for x in coklu(F1, ["/customers"])[0]["b"]] and coklu({}, ["/customers"])[0]["s"] in (401, 403)
    for kotu in ({}, {"y": []}, {"y": ["/a"] * 13}, {"y": ["http://x"]}, {"y": [1]}): assert c.post("/api/coklu", headers=F1, json=kotu).status_code == 422
    # --- giriş sayısı
    fl = {f["login_email"]: f for f in c.get("/api/admin/firms", headers=A).json()["firms"]}; F = fl[f1["email"]]
    assert F["giris_sayisi"] == 1, F.get("giris_sayisi")
    tok(f1["email"], f1["password"]); tok(f1["email"], f1["password"]); c.post("/api/auth/login", json={"email": f1["email"], "password": "yanlis"})
    time.sleep(.2); g = c.get("/api/admin/firms/%s/girisler" % F["id"], headers=A).json()
    assert g["giris_sayisi"] == 3 and len(g["liste"]) == 3 and g["acilis_sayisi"] == 1 and g["son_gorulme"], g
    assert c.get("/api/admin/firms/%s/girisler" % F["id"], headers=F2).status_code == 403
    sup = c.post("/api/admin/firms/%s/support-link" % F["id"], headers=A, json={}); assert sup.status_code == 200
    async def gec(): await db.main().firms.update_one({"id": F["id"]}, {"$unset": {"giris_sayisi": 1}}); import giris_say; await giris_say.gecmisi_say(db); return (await db.main().firms.find_one({"id": F["id"]}))["giris_sayisi"]
    assert run(gec) == 3
    # --- açılamamış başvuru onay beklemeden açılır, çift satır tek hesap
    async def ekle():
        for i in ("L1", "L2"):
            await db.main().leads.insert_one({"id": i, "name": "Berat Mısır", "phone": "5388282200", "sector": sektor.SECTORS["klima"]["name"], "form": "demo-hesabi",
                                              "status": "yeni", "note": "Demo hesabı AÇILAMADI, elle açılmalı.", "created_at": demo._now()})
        await db.main().leads.insert_one({"id": "L3", "name": "Sektörsüz", "phone": "5388282201", "sector": "", "form": "demo-hesabi", "status": "yeni", "note": "Demo hesabı AÇILAMADI", "created_at": demo._now()})
        for _ in range(5): await s.api_router.demo_bekleyen(db)
        L = {l["id"]: l async for l in db.main().leads.find({"id": {"$in": ["L1", "L2", "L3"]}})}
        return L, await db.main().firms.find({"demo_phone": "5388282200"}).to_list(9)
    L, fr = run(ekle)
    assert len(fr) == 1 and fr[0]["login_email"] == "berat-misir@hesap.onlinekaydet.com" and fr[0]["status"] == "aktif" and fr[0]["expires_at"] > "2027", fr
    assert L["L1"]["status"] == L["L2"]["status"] == "demo" and L["L3"]["status"] == "yeni" and L["L3"]["oto_deneme"] == 3, L
    r = c.post("/api/admin/leads/L1/hesap-ac", headers=A, json={}).json(); tok(r["email"], r["password"])      # hiç girilmemiş: tek dokunuşta bilgi
    r = c.post("/api/admin/leads/L1/hesap-ac", headers=A, json={}).json(); assert r.get("var") and "password" not in r   # girilmiş: sormadan değişmez
    # --- Genel ekranı özeti
    a = c.get("/api/admin/onboarding", headers=A).json()["firms"]; b = c.get("/api/admin/onboarding?ozet=1", headers=A).json()["firms"]
    assert {(x["id"], x["done"]) for x in a} == {(x["id"], x["done"]) for x in b}
# --- lider
import lider
if os.path.exists(lider._YOL): os.remove(lider._YOL)
json.dump({"pid": 1, "t": time.time()}, open(lider._YOL, "w")); assert lider._yasiyor(1) and not lider.dene()
json.dump({"pid": 1, "t": time.time() - 100}, open(lider._YOL, "w")); assert lider.dene() and lider.dene()          # donmuş lider devralınır
json.dump({"pid": 4000000, "t": time.time()}, open(lider._YOL, "w")); assert lider.dene()                            # ölmüş lider devralınır
os.remove(lider._YOL)
# --- WSGI sarmalayıcı
os.environ["SPX_PRELOAD"] = "0"
src = open(os.path.join(os.path.dirname(__file__), "../panel/passenger_wsgi.py"), encoding="utf-8").read()
ns = {}; exec(src[src.index("def _boylu("):src.index("def _wrap(")], ns)
def uyg(tur, parca, ek=()):
    def f(sr): sr("200 OK", [("content-type", tur)] + list(ek)); return iter(parca)
    g = []; b = b"".join(ns["_boylu"](f, lambda d, h, e=None: g.append((d, dict(h))))); return g, b
g, b = uyg("application/json", [b"{", b"}"]); assert g == [("200 OK", {"content-type": "application/json", "Content-Length": "2"})] and b == b"{}"
g, b = uyg("text/html", [b"a", b"b"]); assert "Content-Length" not in g[0][1] and b == b"ab"
g, b = uyg("application/json", []); assert g[0][1]["Content-Length"] == "0"
print("GEÇTİ")
