# -*- coding: utf-8 -*-
"""Herkese açık API (v1) ve MCP uç noktası.

İşletme panelden bir API anahtarı üretir ("okp_..."). Anahtarla:
  GET/POST/PUT /api/v1/products, /api/v1/orders, /api/v1/orders/{id}/status, /api/v1/reports ...
  POST /api/v1/mcp   (Model Context Protocol, JSON-RPC; Claude ve benzeri asistanlar bağlanabilir)

Güvenlik tasarımı:
  - Anahtar yalnız oluşturulurken bir kez gösterilir; veritabanında yalnız SHA-256 özeti durur.
  - Anahtar firmanın veritabanına bağlıdır; başka firmanın verisine ulaşamaz.
  - İzinli uçlar bir listedir (aşağıda ROUTES); listede olmayan yol 404 döner. Silme ucu yoktur.
  - "okuma" anahtarı yalnız GET yapar; "yazma" anahtarı ürün/sipariş değiştirebilir.
  - Her istek, panelin kendi uçlarına kısa ömürlü bir oturumla iç yönlendirilir: stok düşme, doğrulama,
    kanal eşitleme gibi tüm kurallar panelle aynıdır, ikinci bir iş mantığı yoktur.
  - Dakikada 120 istek sınırı (anahtar başına).
"""
import hashlib
import json
import re
import secrets
import time
from collections import defaultdict, deque
from datetime import datetime, timezone

from fastapi import Depends, HTTPException
from fastapi.responses import JSONResponse

PREFIX = "okp_"
LIMIT = 120
_ID = r"[A-Za-z0-9_\-]{1,64}"
_RATE = defaultdict(deque)
# (yöntem, yol deseni, iç yol, gereken izin)
ROUTES = [
    ("GET", r"products", "/api/yp/products", "read"),
    ("POST", r"products", "/api/yp/products", "write"),
    ("GET", r"products/(%s)" % _ID, "/api/yp/products/{0}", "read"),
    ("PUT", r"products/(%s)" % _ID, "/api/yp/products/{0}", "write"),
    ("GET", r"orders", "/api/yp/orders", "read"),
    ("POST", r"orders", "/api/yp/orders", "write"),
    ("GET", r"orders/(%s)" % _ID, "/api/yp/orders/{0}", "read"),
    ("PUT", r"orders/(%s)" % _ID, "/api/yp/orders/{0}", "write"),
    ("POST", r"orders/(%s)/status" % _ID, "/api/yp/orders/{0}/status", "write"),
    ("GET", r"reports", "/api/yp/rapor", "read"),
    ("GET", r"reports/([a-z_]{1,30})", "/api/yp/rapor/{0}", "read"),
]


def _h(k):
    return hashlib.sha256(str(k).encode("utf-8")).hexdigest()


def _now():
    return datetime.now(timezone.utc).isoformat()


def _bearer(headers):
    h = headers.get("authorization", "")
    if h[:7].lower() == "bearer " and h[7:].startswith(PREFIX):
        return h[7:].strip()
    k = headers.get("x-api-key", "")
    return k.strip() if k.startswith(PREFIX) else ""


def _hata(kod, msg, extra=None):
    return JSONResponse({"error": {"code": kod, "message": msg}}, status_code=kod, headers=extra or {})


def eslestir(method, rest):
    """(iç yol, izin) ya da None."""
    for m, rx, hedef, izin in ROUTES:
        if m != method:
            continue
        mt = re.fullmatch(rx, rest)
        if mt:
            return hedef.format(*mt.groups()), izin
    return None


def _limit(kid):
    q = _RATE[kid]
    now = time.monotonic()
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= LIMIT:
        return int(60 - (now - q[0])) + 1
    q.append(now)
    if len(_RATE) > 5000:
        for k in list(_RATE)[:1000]:
            _RATE.pop(k, None)
    return 0


async def asgi_cagir(app, method, path, headers, query=b"", body=b""):
    """Uygulamayı ağ olmadan çağırır; (durum, gövde baytı) döner."""
    sent = {"status": 500, "body": b""}
    gonder = [{"type": "http.request", "body": body, "more_body": False}]

    async def receive():
        return gonder.pop(0) if gonder else {"type": "http.disconnect"}

    async def send(m):
        if m["type"] == "http.response.start":
            sent["status"] = m["status"]
        elif m["type"] == "http.response.body":
            sent["body"] += m.get("body", b"")

    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": method, "scheme": "https",
             "path": path, "raw_path": path.encode(), "query_string": query, "root_path": "",
             "headers": [(k.lower().encode(), v.encode()) for k, v in headers.items()],
             "client": ("127.0.0.1", 0), "server": ("onlinekaydet.com", 443)}
    await app(scope, receive, send)
    return sent["status"], sent["body"]


# ---------------------------------------------------------------- MCP araçları
def _ob(props, req=()):
    return {"type": "object", "properties": props, "required": list(req)}


S = {"type": "string"}
N = {"type": "number"}
TOOLS = [
    ("urunleri_listele", "Ürünleri listeler. q: ad, SKU, barkod veya marka araması.", "GET", "products",
     _ob({"q": S, "limit": N, "offset": N})),
    ("urun_getir", "Tek ürünün tüm bilgisini getirir.", "GET", "products/{id}", _ob({"id": S}, ["id"])),
    ("urun_olustur", "Yeni ürün ekler. alanlar: name, price, cost, stock, sku, barcode, brand, category...", "POST", "products",
     _ob({"alanlar": {"type": "object"}}, ["alanlar"])),
    ("urun_guncelle", "Ürünü günceller (fiyat, stok, ad...). Stok değiştirmek için alanlar içine stock yazın.", "PUT", "products/{id}",
     _ob({"id": S, "alanlar": {"type": "object"}}, ["id", "alanlar"])),
    ("siparisleri_listele", "Siparişleri listeler. status: yeni, onaylandi, hazirlaniyor, kargoda, teslim, iptal ya da acik.", "GET", "orders",
     _ob({"q": S, "status": S, "frm": S, "to": S, "limit": N, "offset": N})),
    ("siparis_getir", "Tek siparişin ayrıntısını getirir.", "GET", "orders/{id}", _ob({"id": S}, ["id"])),
    ("siparis_durumu_degistir", "Siparişin durumunu ilerletir. Stok ve bildirim kuralları panelle aynıdır.", "POST", "orders/{id}/status",
     _ob({"id": S, "status": S, "note": S}, ["id", "status"])),
    ("raporlari_listele", "İşletmenin açık raporlarını listeler.", "GET", "reports", _ob({})),
    ("rapor_getir", "Raporu verir. id: ciro_gun, kanal, urun_satis, stok, siparis_liste gibi. frm/to: YYYY-MM-DD.", "GET", "reports/{id}",
     _ob({"id": S, "frm": S, "to": S}, ["id"])),
]
PROTO = "2025-03-26"


async def mcp(app, headers, istek):
    """JSON-RPC isteğini işler; (cevap sözlüğü ya da None) döner."""
    mid, yontem, prm = istek.get("id"), istek.get("method", ""), istek.get("params") or {}

    def ok(r):
        return {"jsonrpc": "2.0", "id": mid, "result": r}

    def er(c, m):
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": c, "message": m}}

    if yontem == "initialize":
        return ok({"protocolVersion": PROTO, "capabilities": {"tools": {}},
                   "serverInfo": {"name": "onlinekaydet", "version": "1.0"},
                   "instructions": "OnlineKaydet işletme verisi: ürünler, siparişler, stok ve raporlar."})
    if yontem.startswith("notifications/"):
        return None
    if yontem == "ping":
        return ok({})
    if yontem == "tools/list":
        return ok({"tools": [{"name": n, "description": d, "inputSchema": sc} for n, d, _m, _p, sc in TOOLS]})
    if yontem == "tools/call":
        ad, a = prm.get("name"), prm.get("arguments") or {}
        t = next((x for x in TOOLS if x[0] == ad), None)
        if not t:
            return er(-32602, "Bilinmeyen araç")
        _n, _d, method, yol, _sc = t
        a = dict(a)
        if "{id}" in yol:
            i = str(a.pop("id", ""))
            if not re.fullmatch(_ID, i):
                return ok({"isError": True, "content": [{"type": "text", "text": "id geçersiz"}]})
            yol = yol.replace("{id}", i)
        body, qs = b"", b""
        if method == "GET":
            from urllib.parse import urlencode
            qs = urlencode({k: v for k, v in a.items() if isinstance(v, (str, int, float)) and v != ""}).encode()
        else:
            ic = a.get("alanlar") if "alanlar" in a else {k: v for k, v in a.items()}
            body = json.dumps(ic, ensure_ascii=False).encode()
        hh = {"authorization": headers.get("authorization") or "Bearer " + _bearer(headers), "content-type": "application/json"}
        st, raw = await asgi_cagir(app, method, "/api/v1/" + yol, hh, qs, body)
        txt = raw.decode("utf-8", "replace")
        if len(txt) > 60000:
            txt = txt[:60000] + "\n…(yanıt kısaltıldı; q, limit veya tarih aralığı ile daraltın)"
        return ok({"isError": st >= 400, "content": [{"type": "text", "text": txt}]})
    return er(-32601, "Yöntem yok")


# ---------------------------------------------------------------- ara katman
async def gecis(request, db, token_yap):
    """/api/v1/* istekleri için. Hata ya da doğrudan cevap varsa JSONResponse döner;
    yönlendirilecek istekte kapsamı (yol + yetki başlığı) değiştirip None döner."""
    sc = request.scope
    hd = {k.decode().lower(): v.decode("latin-1") for k, v in sc["headers"]}
    rest = sc["path"][len("/api/v1/"):].strip("/")
    anahtar = _bearer(hd)
    if not anahtar:
        return _hata(401, "API anahtarı gerekli: Authorization: Bearer okp_...", {"WWW-Authenticate": "Bearer"})
    kayit = await db.main().api_keys.find_one({"hash": _h(anahtar), "revoked": {"$ne": True}}, {"_id": 0})
    if not kayit:
        return _hata(401, "API anahtarı geçersiz ya da iptal edilmiş")
    bekle = _limit(kayit["id"])
    if bekle:
        return _hata(429, "Dakikada en çok %d istek" % LIMIT, {"Retry-After": str(bekle)})
    if time.time() - float(kayit.get("seen") or 0) > 60:
        await db.main().api_keys.update_one({"id": kayit["id"]}, {"$set": {"seen": time.time(), "last_used": _now()}})
    if rest == "me":
        return JSONResponse({"name": kayit["name"], "scope": kayit["scope"], "prefix": kayit["prefix"], "created_at": kayit["created_at"]})
    if rest == "mcp":
        if request.method == "GET":
            return JSONResponse({"name": "onlinekaydet", "mcp": PROTO, "info": "POST ile JSON-RPC gönderin"}, status_code=405)
        if request.method != "POST":
            return _hata(405, "POST kullanın")
        try:
            istek = json.loads((await request.body()) or b"{}")
        except ValueError:
            return JSONResponse({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "JSON okunamadı"}}, status_code=400)
        if isinstance(istek, list):
            sonuc = [r for r in [await mcp(request.app, hd, x) for x in istek if isinstance(x, dict)] if r]
            return JSONResponse(sonuc) if sonuc else JSONResponse(None, status_code=202)
        r = await mcp(request.app, hd, istek if isinstance(istek, dict) else {})
        return JSONResponse(r) if r else JSONResponse(None, status_code=202)
    e = eslestir(request.method, rest)
    if not e:
        return _hata(404, "Bu uç yok ya da bu yöntem desteklenmiyor")
    hedef, izin = e
    if izin == "write" and kayit["scope"] != "write":
        return _hata(403, "Bu anahtar yalnız okuma yapabilir")
    tk = token_yap(kayit["user_id"], kayit.get("email", ""), "admin", firm=kayit["firm"])
    sc["path"], sc["raw_path"] = hedef, hedef.encode()
    yeni = [(k, v) for k, v in sc["headers"] if k.lower() not in (b"authorization", b"x-api-key", b"cookie")]
    yeni.append((b"authorization", ("Bearer " + tk).encode()))
    sc["headers"] = yeni
    for a in ("_headers", "_url", "_cookies", "_query_params"):
        request.__dict__.pop(a, None)
    request.state._apikey = kayit["id"]
    return None


# ---------------------------------------------------------------- yönetim uçları
def register(api_router, db, deps):
    adm = deps["require_admin"]
    import tenant

    def goster(k):
        return {"id": k["id"], "name": k["name"], "scope": k["scope"], "prefix": k["prefix"],
                "created_at": k["created_at"], "last_used": k.get("last_used", ""), "revoked": bool(k.get("revoked"))}

    @api_router.get("/yp/api-keys")
    async def liste(_: dict = Depends(adm)):
        f = tenant.current()
        rows = await db.main().api_keys.find({"firm": f or ""}, {"_id": 0}).sort("created_at", -1).to_list(100)
        return {"items": [goster(k) for k in rows], "limit": LIMIT,
                "routes": [{"method": m, "path": "/api/v1/" + re.sub(r"\(.*?\)", "{id}", rx), "scope": iz} for m, rx, _h2, iz in ROUTES],
                "tools": [{"name": n, "description": d} for n, d, *_ in TOOLS]}

    @api_router.post("/yp/api-keys")
    async def olustur(payload: dict, user: dict = Depends(adm)):
        f = tenant.current()
        if not f:
            raise HTTPException(403, "API anahtarı firma hesabında oluşturulur")
        ad = str(payload.get("name") or "").strip()[:60]
        if not ad:
            raise HTTPException(422, "Anahtara bir ad verin (örn. Muhasebe programı)")
        scope = "write" if payload.get("scope") == "write" else "read"
        if await db.main().api_keys.count_documents({"firm": f, "revoked": {"$ne": True}}) >= 10:
            raise HTTPException(409, "En çok 10 etkin anahtar olabilir; kullanmadığınızı iptal edin")
        ham = PREFIX + secrets.token_urlsafe(30)
        k = {"id": secrets.token_hex(6), "firm": f, "user_id": user["id"], "email": user.get("email", ""), "name": ad,
             "scope": scope, "prefix": ham[:10], "hash": _h(ham), "created_at": _now(), "revoked": False}
        await db.main().api_keys.insert_one(dict(k))
        return dict(goster(k), key=ham)

    @api_router.delete("/yp/api-keys/{kid}")
    async def iptal(kid: str, _: dict = Depends(adm)):
        r = await db.main().api_keys.update_one({"id": kid, "firm": tenant.current() or ""}, {"$set": {"revoked": True, "revoked_at": _now()}})
        if not r.matched_count:
            raise HTTPException(404, "Anahtar bulunamadı")
        return {"ok": True}

    return api_router
