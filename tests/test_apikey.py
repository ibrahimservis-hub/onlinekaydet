"""Herkese açık API v1 + MCP: anahtar yaşam döngüsü, izin, firma yalıtımı, MCP araçları, hız sınırı."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
s = boot.server; ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-900:]))

def firma(c, ad, tel):
    j = c.post("/api/public/demo", json={"name": ad, "phone": tel, "sector": "Kuaför"}, headers={"X-Forwarded-For": "10.1.%d.%d" % (int(tel[-2:]), 7)}).json()
    c.cookies.clear()
    H = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": j["email"], "password": j["password"]}).json()["token"]}
    c.cookies.clear()
    c.post("/api/yp/sectors/eticaret", headers=H, json={})
    return H

def liste(x):
    return x["items"] if "items" in x else (x["rows"] if "rows" in x else x)

with TestClient(s.app) as c:
    H1 = firma(c, "Ayşe Yılmaz", "05524165755"); H2 = firma(c, "Mehmet Kaya", "05524165756")
    K = {}
    def a():
        r = c.post("/api/yp/api-keys", headers=H1, json={"name": "Muhasebe", "scope": "write"}).json()
        assert r["key"].startswith("okp_") and r["scope"] == "write" and r["prefix"] == r["key"][:10], r
        K["w"] = r["key"]; K["wid"] = r["id"]
        r2 = c.post("/api/yp/api-keys", headers=H1, json={"name": "Panel görünümü"}).json()
        assert r2["scope"] == "read"; K["r"] = r2["key"]
        l = c.get("/api/yp/api-keys", headers=H1).json()
        assert len(l["items"]) == 2 and all("key" not in x and "hash" not in x for x in l["items"]), l["items"]
        assert c.post("/api/yp/api-keys", headers=H1, json={"name": ""}).status_code == 422
        assert c.get("/api/yp/api-keys", headers=H2).json()["items"] == [], "başka firma anahtarı görmemeli"
    t("anahtar oluşur, yalnız bir kez görünür, firmaya özel listelenir", a)

    def b():
        A = {"Authorization": "Bearer " + K["w"]}
        c.cookies.clear()
        assert c.get("/api/v1/me", headers=A).json()["scope"] == "write"
        r = c.post("/api/v1/products", headers=A, json={"name": "API Gömlek", "price": 900, "cost": 400, "stock": 10})
        assert r.status_code == 200, r.text
        pid = r.json().get("id") or r.json()["item"]["id"]; K["pid"] = pid
        r = c.put("/api/v1/products/" + pid, headers=A, json={"stock": 7})
        assert r.status_code == 200, r.text
        g = c.get("/api/v1/products", headers=A, params={"q": "API Göm"}).json()
        assert any(x["id"] == pid and x["stock"] == 7 for x in liste(g)), g
    t("yazma anahtarı ürün ekler, stok günceller ve listeler", b)

    def d():
        R = {"Authorization": "Bearer " + K["r"]}
        c.cookies.clear()
        assert c.get("/api/v1/products", headers=R).status_code == 200
        assert c.post("/api/v1/products", headers=R, json={"name": "x", "price": 1}).status_code == 403
        assert c.delete("/api/v1/products/" + K["pid"], headers=R).status_code == 404, "silme ucu yok"
        assert c.get("/api/v1/api-keys", headers=R).status_code == 404 and c.get("/api/v1/auth/login", headers=R).status_code == 404
        assert c.get("/api/v1/products").status_code == 401
        assert c.get("/api/v1/products", headers={"Authorization": "Bearer okp_yanlis"}).status_code == 401
        assert c.get("/api/v1/products", headers=H1).status_code == 401, "panel oturumu /api/v1'de geçmemeli"
    t("okuma anahtarı yazamaz; izinsiz uç, silme ve sahte anahtar reddedilir", d)

    def e():
        A = {"Authorization": "Bearer " + K["w"]}
        c.cookies.clear()
        assert [x for x in liste(c.get("/api/v1/products", headers=A).json()) if x["name"] == "API Gömlek"]
        K2 = c.post("/api/yp/api-keys", headers=H2, json={"name": "k"}).json()["key"]
        c.cookies.clear()
        B = {"Authorization": "Bearer " + K2}
        rb = c.get("/api/v1/products", headers=B); assert rb.status_code == 200, (rb.status_code, rb.text[:300])
        assert not [x for x in liste(rb.json()) if x["name"] == "API Gömlek"], "firmalar arası sızıntı"
        assert c.get("/api/v1/products/" + K["pid"], headers=B).status_code == 404
    t("firma yalıtımı: başka firmanın anahtarı ürünü görmez", e)

    def f():
        A = {"Authorization": "Bearer " + K["w"]}
        o = c.post("/api/yp/orders", headers=H1, json={"channel": "site", "customer": {"name": "Ali", "phone": "05320000001"},
             "items": [{"product": K["pid"], "name": "API Gömlek", "price": 900, "qty": 1, "cost": 400}]}).json()
        oid = (o.get("item") or o)["id"]; c.cookies.clear()
        assert c.get("/api/v1/orders", headers=A).status_code == 200
        r = c.post("/api/v1/orders/%s/status" % oid, headers=A, json={"status": "onaylandi"})
        assert r.status_code == 200, r.text
        assert c.post("/api/v1/orders/%s/status" % oid, headers=A, json={"status": "teslim"}).status_code == 422
        rp = c.get("/api/v1/reports/siparis_liste", headers=A)
        assert rp.status_code == 200 and rp.json()["n"] >= 1, rp.text
    t("siparişler okunur, durum ilerler, geçersiz geçiş reddedilir, rapor gelir", f)

    def g():
        A = {"Authorization": "Bearer " + K["w"], "Content-Type": "application/json"}
        c.cookies.clear()
        def rpc(m, p=None, hh=A):
            return c.post("/api/v1/mcp", headers=hh, content=json.dumps({"jsonrpc": "2.0", "id": 1, "method": m, "params": p or {}}))
        r = rpc("initialize").json()["result"]
        assert r["serverInfo"]["name"] == "onlinekaydet" and "tools" in r["capabilities"], r
        assert c.post("/api/v1/mcp", headers=A, content=json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"})).status_code == 202
        tl = rpc("tools/list").json()["result"]["tools"]
        assert {"urunleri_listele", "urun_guncelle", "siparis_durumu_degistir", "rapor_getir"} <= {x["name"] for x in tl}
        r = rpc("tools/call", {"name": "urun_guncelle", "arguments": {"id": K["pid"], "alanlar": {"stock": 3}}}).json()["result"]
        assert not r["isError"], r
        r = rpc("tools/call", {"name": "urun_getir", "arguments": {"id": K["pid"]}}).json()["result"]
        assert not r["isError"] and json.loads(r["content"][0]["text"]).get("stock", json.loads(r["content"][0]["text"]).get("item", {}).get("stock")) == 3, r
        assert rpc("tools/call", {"name": "urun_getir", "arguments": {"id": "../x"}}).json()["result"]["isError"]
        assert "error" in rpc("tools/call", {"name": "yok"}).json()
        A2 = {"Authorization": "Bearer " + K["r"], "Content-Type": "application/json"}
        r = rpc("tools/call", {"name": "urun_guncelle", "arguments": {"id": K["pid"], "alanlar": {"stock": 99}}}, A2).json()["result"]
        assert r["isError"] and "okuma" in r["content"][0]["text"], r
    t("MCP: initialize, araç listesi, ürün güncelleme ve okuma anahtarı kısıtı", g)

    def h():
        c.cookies.clear()
        assert c.delete("/api/yp/api-keys/" + K["wid"], headers=H1).status_code == 200
        c.cookies.clear()
        assert c.get("/api/v1/products", headers={"Authorization": "Bearer " + K["w"]}).status_code == 401
        assert c.delete("/api/yp/api-keys/" + K["wid"], headers=H2).status_code == 404
        import apikey
        apikey.LIMIT = 3; apikey._RATE.clear()
        R = {"Authorization": "Bearer " + K["r"]}
        sts = [c.get("/api/v1/products", headers=R).status_code for _ in range(5)]
        apikey.LIMIT = 120
        assert sts.count(429) >= 2 and sts[0] == 200, sts
    t("iptal edilen anahtar çalışmaz; hız sınırı 429 verir", h)

print("OK %d" % len(ok)) if not bad else [print("HATA", n, "\n", m) for n, m in bad]
sys.exit(1 if bad else 0)
