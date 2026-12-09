# -*- coding: utf-8 -*-
"""Pazaryeri merkezi: tüm pazaryerlerinden siparişleri OTOMATİK çeker, sipariş listesine ekler ve tek stok havuzundan düşer.

- Pazaryerleri: Trendyol, Hepsiburada, N11 (belgeli uçlar) + Çiçeksepeti, Pazarama, PttAVM (uçlar ayardan değiştirilebilir; gerçek hesapla test edilmelidir).
- Otomatik çekim: 5 dakikada bir, bağlantı bilgisi tam olan her firma ve pazaryeri için. Tek işçi çalışsın diye veritabanında kısa süreli kilit (lease) vardır.
- Stok doğruluğu: ilk bağlanışta bulunan ESKİ siparişler listeye "geçmiş" diye alınır ama stoktan düşülmez (stok zaten güncel girilmiştir);
  yalnızca bağlantıdan SONRA gelen siparişler stoğu bir kez düşer. İptal/iade olursa stok geri gelir. Düşen stok tüm kanallara yansır.
- Çekilen sipariş `sp_market_orders` (ham kayıt) ve `shop_orders` (kaynak=pazaryeri, external=True) koleksiyonlarına yazılır.
"""
import asyncio
import base64
import logging
import os
import time
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, Request
from pymongo.errors import DuplicateKeyError

import hmac
import shop_sync
import shop_channels as ch

log = logging.getLogger("markets_hub")

ALL = ["trendyol", "hepsiburada", "n11", "ciceksepeti", "pazarama", "pttavm", "etsy"]
# Yemek platformları (restoran/lokanta): siparişler aynı sipariş listesine düşer; ürün listesi/stok gönderimi yoktur.
FOOD = {"yemeksepeti": "Yemeksepeti", "trendyol_yemek": "Trendyol Yemek", "getir_yemek": "Getir Yemek", "migros_yemek": "Migros Yemek"}
ALL = ALL + list(FOOD)
# E-ticaret altyapıları (Shopify, WooCommerce, ikas): müşterinin mevcut sitesi; sipariş çekilir, stok gönderilir.
import eticaret_hub
ALL = ALL + list(eticaret_hub.LIVE)
ALL = ALL + ["beymen"]                                       # Beymen Partner API (partner-docs.beymen.com)
PREFIX = {"trendyol": "TY", "hepsiburada": "HB", "n11": "N11", "ciceksepeti": "CS", "pazarama": "PZ", "pttavm": "PTT", "etsy": "ET",
          "yemeksepeti": "YS", "trendyol_yemek": "TYY", "getir_yemek": "GY", "migros_yemek": "MY",
          "beymen": "BY", **eticaret_hub.PREFIX}
VERIFIED = {"trendyol": True, "hepsiburada": True, "n11": True, "ciceksepeti": False, "pazarama": False, "pttavm": False, "etsy": False,
            "yemeksepeti": False, "trendyol_yemek": False, "getir_yemek": False, "migros_yemek": False,
            "shopify": False, "woocommerce": False, "ikas": False, "ozon": False, "beymen": False}


def _name(mk: str) -> str:
    return FOOD.get(mk) or ch.MARKETS[mk]["name"]
INTERVAL = int(os.environ.get("MARKET_PULL_S", "60"))   # aktif pazaryerleri her 60 saniyede bir taranır
_TOK = {}                      # Pazarama erişim anahtarı önbelleği


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _f(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def _first(d, *keys):
    for k in keys:
        if isinstance(d, dict) and d.get(k) not in (None, ""):
            return d.get(k)
    return None


# =================================================================== bağlantı bilgisi / istek kurulumu
connected = shop_sync.connected


async def _pazarama_token(c: dict) -> str:
    key = c.get("client_id")
    hit = _TOK.get(key)
    if hit and hit[1] > time.time():
        return hit[0]
    url = c.get("token_url") or "https://isortagimgiris.pazarama.com/connect/token"
    basic = base64.b64encode(f"{c['client_id']}:{c['client_secret']}".encode()).decode()
    hdr = {"Authorization": "Basic " + basic, "Content-Type": "application/x-www-form-urlencoded"}
    code, data = await shop_sync.http("POST", url, hdr, {"__form__": {"grant_type": "client_credentials", "scope": "merchantgatewayapi.fullaccess"}})
    tok = (data or {}).get("access_token") if isinstance(data, dict) else None
    if code >= 300 or not tok:
        raise RuntimeError(f"Pazarama anahtarı alınamadı ({code}): {str(data)[:120]}")
    _TOK[key] = (tok, time.time() + min(int(_f((data or {}).get("expires_in"), 3600)), 3600) - 120)
    return tok


ETSY = "https://openapi.etsy.com/v3/application"
_ETOK = {}                       # Etsy erişim anahtarı önbelleği
_ESKU = {}                       # Etsy: dükkân -> (zaman, {stok kodu: ilan no})


async def etsy_token(c: dict) -> str:
    """Etsy erişim anahtarı (1 saat geçerli). Yenileme anahtarı her yenilemede değişir; yeni değer c['refresh_token']'a yazılır ve etsy_persist ile saklanır."""
    key = (c.get("api_key"), c.get("shop_id"))
    hit = _ETOK.get(key)
    if hit and hit[1] > time.time():
        return hit[0]
    rt = c.get("refresh_token")
    if not rt:
        if c.get("access_token"):
            return c["access_token"]
        raise RuntimeError("Etsy yenileme anahtarı yok; Etsy hesabını yeniden bağlayın")
    code, data = await shop_sync.http("POST", "https://api.etsy.com/v3/public/oauth/token", {"Content-Type": "application/x-www-form-urlencoded"},
                                      {"__form__": {"grant_type": "refresh_token", "client_id": c["api_key"], "refresh_token": rt}})
    tok = (data or {}).get("access_token") if isinstance(data, dict) else None
    if code >= 300 or not tok:
        raise RuntimeError(f"Etsy anahtarı alınamadı ({code}): {str(data)[:120]}")
    _ETOK[key] = (tok, time.time() + min(int(_f((data or {}).get("expires_in"), 3600)), 3600) - 120)
    new = (data or {}).get("refresh_token")
    if new and new != rt:
        c["refresh_token"] = new
        c["_rt_new"] = True
    return tok


async def etsy_persist(db, c: dict):
    """Yenilenen Etsy yenileme anahtarını, ayarın okunduğu yere geri yazar (yoksa bir sonraki yenileme başarısız olur)."""
    if not c.pop("_rt_new", False):
        return
    rt = c.get("refresh_token")
    r = await db.app_settings.update_one({"_id": "sp_modules", "config.etsy": {"$exists": True}}, {"$set": {"config.etsy.refresh_token": rt}})
    if not getattr(r, "matched_count", 1):
        await db.yp_integrations.update_one({"id": "etsy"}, {"$set": {"keys.refresh_token": rt}})
    _ETOK.pop((c.get("api_key"), c.get("shop_id")), None)


def _money(m, kur=1.0):
    if isinstance(m, dict):
        return round(_f(m.get("amount")) / (_f(m.get("divisor"), 100) or 100) * kur, 2)
    return round(_f(m) * kur, 2)


def _etsy_flat(r: dict, kur: float = 1.0) -> dict:
    """Etsy makbuzu (receipt) -> ortak sipariş biçimi. Para birimi dükkân para birimidir; ayarda 'kur' (TL karşılığı) varsa TL'ye çevrilir."""
    st = str(r.get("status") or "").lower()
    status = "canceled" if "cancel" in st or "refund" in st else ("delivered" if st == "completed" and r.get("is_shipped") else ("shipped" if r.get("is_shipped") else "paid"))
    lines = [{"sku": t.get("sku") or "", "title": t.get("title") or "", "quantity": t.get("quantity") or 1, "price": _money(t.get("price"), kur)}
             for t in (r.get("transactions") or []) if isinstance(t, dict)]
    return {"orderNumber": r.get("receipt_id"), "status": status, "lines": lines, "totalPrice": _money(r.get("grandtotal"), kur),
            "customerName": r.get("name") or "", "customerEmail": r.get("buyer_email") or "",
            "shippingAddress": {"fullAddress": ", ".join(x for x in (r.get("first_line"), r.get("second_line")) if x), "city": r.get("city") or "",
                                "district": r.get("state") or ""},
            "orderDate": r.get("created_timestamp")}


async def _etsy_listing_map(c: dict, hdr: dict) -> dict:
    """{stok kodu: ilan no} — etkin ilanlardan, 1 saat önbellekli."""
    key = c.get("shop_id")
    hit = _ESKU.get(key)
    if hit and hit[0] > time.time():
        return hit[1]
    out, offset = {}, 0
    while offset < 2000:
        code, data = await shop_sync.http("GET", f"{ETSY}/shops/{c['shop_id']}/listings?state=active&limit=100&offset={offset}&includes=Inventory", hdr, None)
        if code >= 300:
            raise RuntimeError(f"Etsy ilan listesi {code}: {str(data)[:160]}")
        res = (data or {}).get("results") or []
        for li in res:
            inv = li.get("inventory") or {}
            skus = [p.get("sku") for p in (inv.get("products") or [])] + list(li.get("skus") or [])
            for s in skus:
                if s:
                    out[str(s)] = li.get("listing_id")
        if len(res) < 100:
            break
        offset += 100
    _ESKU[key] = (time.time() + 3600, out)
    return out


async def etsy_push(c: dict, prods: list) -> tuple:
    """Stok (ve istenirse fiyat) gönderimi. Etsy envanteri tümüyle değiştirir: önce ilanın envanteri okunur, yalnız ilgili stok kodlarının
    miktarı değişir, hepsi geri yazılır. Miktar 0 olan ilan Etsy'de pasife alınır."""
    hdr = await headers("etsy", c)
    mp = await _etsy_listing_map(c, hdr)
    want, miss = {}, []
    for p in prods:
        s = str(p.get("sku") or p.get("barcode") or "")
        if s in mp:
            want.setdefault(mp[s], {})[s] = p
        else:
            miss.append(s)
    kur = _f(c.get("kur"), 1.0) or 1.0
    for lid, items in want.items():
        code, inv = await shop_sync.http("GET", f"{ETSY}/listings/{lid}/inventory", hdr, None)
        if code >= 300:
            return code, inv
        body_prods = []
        for pr in (inv or {}).get("products") or []:
            offs = []
            for o in pr.get("offerings") or []:
                price = _money(o.get("price"))
                u = items.get(str(pr.get("sku") or ""))
                if u is not None and str(c.get("fiyat_gonder") or "").lower() in ("1", "true", "evet", "on"):
                    price = round(ch.channel_price(u, "etsy") / kur, 2)
                offs.append({"price": price, "quantity": int(ch.channel_stock(u, "etsy")) if u is not None else int(o.get("quantity") or 0),
                             "is_enabled": bool(o.get("is_enabled", True)), **({"readiness_state_id": o["readiness_state_id"]} if o.get("readiness_state_id") else {})})
            body_prods.append({"sku": pr.get("sku") or "", "property_values": [{k: v for k, v in pv.items() if k in ("property_id", "property_name", "scale_id", "value_ids", "values")}
                                                                            for pv in pr.get("property_values") or []], "offerings": offs})
        body = {"products": body_prods, "price_on_property": inv.get("price_on_property") or [], "quantity_on_property": inv.get("quantity_on_property") or [],
                "sku_on_property": inv.get("sku_on_property") or []}
        code, data = await shop_sync.http("PUT", f"{ETSY}/listings/{lid}/inventory", hdr, body)
        if code >= 300:
            return code, data
    return 200, {"updated": len(want), "not_found": miss}


async def headers(mk: str, c: dict) -> dict:
    if mk == "etsy":
        return {"x-api-key": f"{c['api_key']}:{c.get('api_secret') or ''}", "Authorization": "Bearer " + await etsy_token(c), "Content-Type": "application/json"}
    if mk in ("trendyol", "hepsiburada", "n11"):
        return shop_sync._headers(mk, c)
    if mk == "trendyol_yemek":                                     # developers.tgoapps.com/docs/authorization
        return {"Authorization": "Basic " + base64.b64encode(f"{c['api_key']}:{c['api_secret']}".encode()).decode(),
                "User-Agent": f"{c.get('seller_id')} - SelfIntegration", "Content-Type": "application/json",
                "x-agentname": "onlinekaydet", "x-executor-user": c.get("executor_user") or "entegrasyon@onlinekaydet.com"}
    if mk in ("getir_yemek", "migros_yemek"):
        return {"Authorization": c.get("token") or "", "x-api-key": c.get("token") or "", "Content-Type": "application/json"}
    if mk == "yemeksepeti":
        return {"Authorization": "Bearer " + (c.get("token") or ""), "Content-Type": "application/json"}
    if mk == "beymen":                                             # partner-docs.beymen.com: Basic Base64(ApiKey:ApiPassword)
        return {"Authorization": "Basic " + base64.b64encode(f"{c['api_key']}:{c['api_secret']}".encode()).decode(),
                "Accept-Language": "tr", "Content-Type": "application/json"}
    if mk == "ciceksepeti":
        return {"x-api-key": c["api_key"], "Content-Type": "application/json"}
    if mk == "pazarama":
        return {"Authorization": "Bearer " + await _pazarama_token(c), "Content-Type": "application/json"}
    return {"Api-Key": c["api_key"], "Access-Token": c["access_token"], "Content-Type": "application/json"}


def tgo_base(c: dict) -> str:
    """Trendyol Go Yemek sipariş servisi (PROD; ayarda env=stage ise test ortamı)."""
    host = "stageapi.tgoapis.com" if str(c.get("env") or "").lower() in ("stage", "test") else "api.tgoapis.com"
    return f"https://{host}/integrator/order/meal"


def order_request(mk: str, c: dict) -> tuple:
    """(yöntem, adres, gövde) — adres/yöntem ayardaki orders_url / orders_method ile değiştirilebilir."""
    since = (datetime.now(timezone.utc) - timedelta(days=7))
    if mk == "trendyol":
        sid = c.get("seller_id")
        m, u, b = "GET", f"https://apigw.trendyol.com/integration/order/sellers/{sid}/orders?size=50&orderByField=PackageLastModifiedDate&orderByDirection=DESC", None
    elif mk == "hepsiburada":
        m, u, b = "GET", f"https://oms-external.hepsiburada.com/packages/merchantid/{c.get('merchant_id')}?limit=50&offset=0", None
    elif mk == "n11":
        m, u, b = "GET", "https://api.n11.com/rest/delivery/v1/shipmentPackages?size=50", None
    elif mk == "ciceksepeti":
        m, u, b = "POST", "https://apis.ciceksepeti.com/api/v1/Order/GetOrders", {"PageSize": 50, "Page": 0}
    elif mk == "pazarama":
        m, u, b = "POST", "https://isortagimapi.pazarama.com/order/getOrdersForApi", {"pageSize": 50, "pageNumber": 1, "startDate": since.strftime("%Y-%m-%dT%H:%M:%S"), "endDate": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")}
    elif mk == "etsy":
        m, u, b = "GET", f"{ETSY}/shops/{c.get('shop_id')}/receipts?limit=50&sort_on=created&sort_order=desc&was_paid=true", None
    elif mk == "trendyol_yemek":
        m, u, b = "GET", f"{tgo_base(c)}/suppliers/{c.get('seller_id')}/packages?size=50&packageModificationStartDate={int(since.timestamp() * 1000)}", None
    elif mk in ("getir_yemek", "migros_yemek", "yemeksepeti"):
        m, u, b = "GET", "", None                                   # adres ayardan gelir (orders_url); yemeksepeti siparişleri çoğunlukla webhook ile gelir
    else:
        m, u, b = "GET", "https://integration-api.pttavm.com/api/orders?page=1&size=50", None
    return (c.get("orders_method") or m).upper(), (c.get("orders_url") or u), b


def stock_request(mk: str, c: dict, prods: list) -> tuple:
    """Yeni pazaryerleri için stok gönderimi: (adres, gövde). Eski üçü shop_sync.urls/stock_body kullanır."""
    rows = [(p.get("sku") or p.get("barcode"), ch.channel_stock(p, mk), ch.channel_price(p, mk), max(float(p.get("old_price") or 0), ch.channel_price(p, mk))) for p in prods]
    if mk == "ciceksepeti":
        return (c.get("stock_url") or "https://apis.ciceksepeti.com/api/v1/Products/price-and-stock",
                {"items": [{"stockCode": s, "stockQuantity": q, "salesPrice": pr, "listPrice": lp} for s, q, pr, lp in rows]})
    if mk == "pazarama":
        return (c.get("stock_url") or "https://isortagimapi.pazarama.com/product/updateStock-v2",
                {"stockList": [{"code": s, "stockCount": q} for s, q, _pr, _lp in rows]})
    return (c.get("stock_url") or "https://integration-api.pttavm.com/api/products/stock",
            {"items": [{"sku": s, "stock": q, "price": pr} for s, q, pr, _lp in rows]})


# =================================================================== normalize
def map_status(s: str) -> str:
    low = str(s or "").strip().lower()
    if any(k in low for k in ("undeliver", "cancel", "iptal", "return", "iade", "unsupplied")):
        return "iptal"
    if any(k in low for k in ("deliver", "teslim")):
        return "teslim_edildi"
    if any(k in low for k in ("ship", "kargo", "transit", "yolda", "ontheway", "on_the_way", "dispatch", "picked")):
        return "kargoda"
    if any(k in low for k in ("pick", "invoic", "hazir", "prepar", "fatura", "ready", "cook")):
        return "hazirlaniyor"
    return "onaylandi"


def _ts(v):
    """Epoch (sn/ms) veya ISO metin -> datetime(UTC) | None."""
    try:
        if isinstance(v, (int, float)) or (isinstance(v, str) and v.strip().isdigit()):
            n = float(v)
            return datetime.fromtimestamp(n / 1000 if n > 1e11 else n, timezone.utc)
        if isinstance(v, str) and v:
            d = datetime.fromisoformat(v.replace("Z", "+00:00"))
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except (ValueError, OverflowError, OSError):
        return None
    return None


def rows_of(data):
    if isinstance(data, list):
        return data
    if not isinstance(data, dict):
        return []
    for k in ("content", "items", "data", "shipmentPackages", "packages", "orders", "orderList", "results", "result", "supplierOrderListWithBranch"):
        v = data.get(k)
        if isinstance(v, list):
            return v
        if isinstance(v, dict):
            r = rows_of(v)
            if r:
                return r
    return []


def _ys_flat(r: dict) -> dict:
    """Yemeksepeti (Delivery Hero) bildirim yükü -> ortak alanlar. Alanlar developer.yemeksepeti.com örnek yükünden."""
    if not isinstance(r, dict) or not (r.get("order_id") or isinstance(r.get("payment"), dict) and "order_total" in r["payment"]):
        return r
    r = dict(r)
    pay = r.get("payment") if isinstance(r.get("payment"), dict) else {}
    cu = r.get("customer") if isinstance(r.get("customer"), dict) else {}
    ad = cu.get("delivery_address") if isinstance(cu.get("delivery_address"), dict) else {}
    r.setdefault("orderId", r.get("order_id"))
    if pay.get("order_total") is not None:
        r.setdefault("totalPrice", pay.get("order_total"))
    items = []
    for it in r.get("items") or []:
        if not isinstance(it, dict):
            continue
        pr = it.get("pricing") if isinstance(it.get("pricing"), dict) else {}
        bc = it.get("barcode")
        bc = bc[0] if isinstance(bc, list) and bc else bc
        if str(it.get("status") or "").upper() == "NOT_FOUND":
            continue                                               # bulunamayan kalem satışa sayılmaz
        items.append({"sku": it.get("sku") or bc, "barcode": bc or it.get("sku"), "name": it.get("name"),
                      "quantity": pr.get("quantity") or 1, "price": pr.get("unit_price") or 0})
    r["items"] = items
    r["customer"] = {"name": (str(cu.get("first_name") or "") + " " + str(cu.get("last_name") or "")).strip(), "phone": cu.get("phone_number") or "",
                     "address": {"fullAddress": ad.get("formattedAddress") or ad.get("street") or "", "city": ad.get("city") or "", "district": ad.get("district") or ""}}
    r["createdAt"] = (r.get("sys") or {}).get("created_at") if isinstance(r.get("sys"), dict) else None
    return r


def _tgo_flat(r: dict) -> dict:
    """Trendyol Go Yemek paketi -> ortak alanlar (ymk-siparis-paketlerini.cekme örnek yanıtı)."""
    if not isinstance(r, dict) or "packageStatus" not in r:
        return r
    r = dict(r)
    cu = r.get("customer") if isinstance(r.get("customer"), dict) else {}
    ad = dict(r.get("address") or {})
    for k in list(ad):
        if ad[k] == "TGO Yemek":                                   # Model 2: adres Trendyol kuryesinde, restorana gösterilmez
            ad[k] = ""
    lines = []
    for ln in r.get("lines") or []:
        if not isinstance(ln, dict):
            continue
        qty = len([i for i in (ln.get("items") or []) if not (isinstance(i, dict) and i.get("isCancelled"))]) or 0
        if qty == 0:
            continue                                               # tüm adetleri iptal
        lines.append({"sku": str(ln.get("productId") or ""), "name": ln.get("name"), "quantity": qty, "price": ln.get("unitSellingPrice") or ln.get("price") or 0})
    r["lines"] = lines
    r["customer"] = {"name": (str(cu.get("firstName") or "") + " " + str(cu.get("lastName") or "")).strip(), "phone": ad.get("phone") or "",
                     "email": cu.get("email") or "", "address": {"fullAddress": ad.get("address1") or "", "city": ad.get("city") or "", "district": ad.get("district") or ""}}
    r["status"] = r.get("packageStatus")
    app = (r.get("userInformation") or {}).get("appName") if isinstance(r.get("userInformation"), dict) else ""
    r["customerNote"] = ((("GetirYemek · " if app == "Galaxy" else "") + str(r.get("customerNote") or "")).strip(" ·"))   # appName=Galaxy: GetirYemek siparişi
    return r


# =================================================================== Beymen
BEYMEN_DURUM = {1: "NewOrder", 2: "ReadyToShip", 4: "Shipped", 8: "DeliveredToCustomer", 16: "Cancelled", 32: "Divided"}
_BSKU = {}                       # Beymen: (firma anahtarı, barkod) -> (zaman, ürün kimliği)


def beymen_base(c: dict) -> str:
    return "https://stage-partner-api.beymen.com" if str(c.get("env") or c.get("ortam") or "").lower() in ("stage", "test", "deneme") else "https://partner-api.beymen.com"


def _beymen_flat(r: dict) -> dict:
    """Beymen siparişi -> ortak biçim. Durum yalnız sayısal shipmentStatus'tur; kalemler shipmentLines içindedir."""
    lines = []
    for ln in r.get("shipmentLines") or []:
        if not isinstance(ln, dict):
            continue
        pr = ln.get("product") or {}
        if "cancel" in str(ln.get("status") or "").lower() or "iptal" in str(ln.get("status") or "").lower():
            continue
        lines.append({"barcode": pr.get("barcode") or pr.get("stockCode") or "", "quantity": ln.get("quantity") or 1,
                      "productName": pr.get("name") or "", "price": ln.get("price") or 0})
    ad = r.get("shipmentAddress") or {}
    return dict(r, lines=lines, status=BEYMEN_DURUM.get(r.get("shipmentStatus"), str(r.get("shipmentStatus") or "")),
                customerPhone=ad.get("phone") or "", customerEmail=ad.get("email") or "")


async def beymen_fetch(c: dict) -> list:
    """Sipariş listesi sayfa sayfa (en çok 5 sayfa x 50). Tarih süzgeci gönderilmez: biçimi dokümanda yazılı değil."""
    base, hdr, out = beymen_base(c), await headers("beymen", c), []
    for page in range(5):
        code, data = await shop_sync.http("GET", f"{base}/orders?size=50&page={page}", hdr, None)
        if code >= 300:
            raise RuntimeError(f"beymen yanıtı {code}: {str(data)[:200]}")
        items = (data or {}).get("items") if isinstance(data, dict) else None
        out += [_beymen_flat(r) for r in (items or []) if isinstance(r, dict)]
        if not items or page + 1 >= int((data or {}).get("pageCount") or 0):
            break
    return out


async def _beymen_ids(c: dict, hdr: dict, barcodes: list) -> dict:
    """{barkod: Beymen ürün kimliği}; 1 saat önbellekli. Ürün listesi barkodla süzülür."""
    base, out, now = beymen_base(c), {}, time.time()
    for b in dict.fromkeys(str(x) for x in barcodes if x):
        hit = _BSKU.get((c.get("api_key"), b))
        if hit and hit[0] > now:
            out[b] = hit[1]
            continue
        code, data = await shop_sync.http("GET", f"{base}/products?size=1&barcode={b}", hdr, None)
        if code >= 300:
            raise RuntimeError(f"Beymen ürün sorgusu {code}: {str(data)[:160]}")
        it = ((data or {}).get("items") or [None])[0] if isinstance(data, dict) else None
        pid = (it or {}).get("id") or (it or {}).get("productId")
        if pid:
            out[b] = pid
            _BSKU[(c.get("api_key"), b)] = (now + 3600, pid)
    return out


async def beymen_push(c: dict, prods: list) -> tuple:
    """Stok (ve ayarda fiyat_gonder=1 ise fiyat) gönderimi. Beymen ürün kimliğiyle çalışır: barkoddan bulunur, bulunamayanlar atlanır ve bildirilir.
    Yalnız stok: ürün başına PUT /products/{id}/price-stock. Fiyatla birlikte: POST /batch/products/price-stock (en çok 1000 kalem)."""
    hdr, base = await headers("beymen", c), beymen_base(c)
    ids = await _beymen_ids(c, hdr, [p.get("barcode") or p.get("sku") for p in prods])
    miss = [str(p.get("barcode") or p.get("sku")) for p in prods if str(p.get("barcode") or p.get("sku")) not in ids]
    fiyat = str(c.get("fiyat_gonder") or "").lower() in ("1", "true", "evet", "on")
    pr = [(ids[str(p.get("barcode") or p.get("sku"))], p) for p in prods if str(p.get("barcode") or p.get("sku")) in ids]
    sent = 0
    if fiyat:
        for i in range(0, len(pr), 1000):
            items = []
            for pid, p in pr[i:i + 1000]:
                price = round(ch.channel_price(p, "beymen"), 2)
                items.append({"productId": pid, "quantity": min(max(int(ch.channel_stock(p, "beymen")), 0), 1000000),
                              "salesPrice": round(max(float(p.get("old_price") or 0), price), 2), "platformPrice": price})
            code, data = await shop_sync.http("POST", f"{base}/batch/products/price-stock", hdr, {"items": items})
            if code >= 300:
                return code, data
            sent += len(items)
    else:
        for pid, p in pr:
            code, data = await shop_sync.http("PUT", f"{base}/products/{pid}/price-stock", hdr, {"stockRequest": {"stock": {"count": max(int(ch.channel_stock(p, "beymen")), 0)}}})
            if code >= 300:
                return code, data
            sent += 1
    return 200, {"updated": sent, "not_found": miss}


BEYMEN_ISLEM = {"hazirlaniyor": "picking", "kargoda": 4, "teslim": 8, "iptal": "cancel"}


async def beymen_durum(db, c: dict, ext: str, d: str, payload: dict) -> dict:
    """Beymen'e sipariş durumu bildirir: hazırlanıyor=picking, kargoda/teslim=shipment/status (takip numarası ister), iptal=status/cancel (stok yok nedeniyle)."""
    if d not in BEYMEN_ISLEM:
        return {"ok": False, "message": "Durum: " + ", ".join(BEYMEN_ISLEM)}
    doc = await db.sp_market_orders.find_one({"market": "beymen", "key": ext}, {"_id": 0, "raw": 1}) or {}
    raw = doc.get("raw") or {}
    oid = raw.get("id") or raw.get("mpOrderId")
    if not oid:
        return {"ok": False, "message": "Sipariş kimliği bulunamadı (sipariş Beymen'den çekilmemiş)"}
    base, hdr = f"{beymen_base(c)}/orders/{oid}", await headers("beymen", c)
    if d == "hazirlaniyor":
        req = ("PUT", base + "/status/picking", None)
    elif d == "iptal":
        body = [{"productId": ln.get("productId"), "quantity": ln.get("quantity") or 1, "cancelReasonStatus": int(_f(payload.get("neden"), 2)) or 2, "shipmentLineStatus": 32}
                for ln in raw.get("shipmentLines") or [] if isinstance(ln, dict)]
        req = ("PUT", base + "/status/cancel", {"products": body})
    else:
        tn = str(payload.get("takip_no") or raw.get("shipmentTrackingNumber") or "").strip()
        cg = str(payload.get("kargo_kodu") or c.get("kargo_kodu") or "").strip()
        if not tn or not cg:
            return {"ok": False, "message": "Takip numarası ve kargo firması kodu (ör. YRTICI) gerekli"}
        body = {"trackingNumber": tn, "cargoCompanyCode": cg, "status": BEYMEN_ISLEM[d]}
        if payload.get("takip_url"):
            body["trackingUrl"] = str(payload["takip_url"])[:300]
        req = ("PUT", base + "/shipment/status", body)
    try:
        code, data = await shop_sync.http(req[0], req[1], hdr, req[2])
        return {"ok": code < 300, "status": code, "message": "" if code < 300 else str(data)[:160]}
    except Exception as e:                                         # noqa: BLE001
        return {"ok": False, "message": str(e)[:160]}


def normalize(mk: str, r: dict) -> dict:
    if mk == "yemeksepeti":
        r = _ys_flat(r)
    elif mk == "trendyol_yemek":
        r = _tgo_flat(r)
    key = str(_first(r, "orderNumber", "orderId", "id", "packageNumber", "number", "orderCode", "orderNo") or "")
    raw_lines = _first(r, "lines", "items", "orderItems", "lineItems", "orderLines", "products", "orderDetails") or []
    lines = []
    for ln in raw_lines if isinstance(raw_lines, list) else []:
        if not isinstance(ln, dict):
            continue
        code = str(_first(ln, "barcode", "merchantSku", "stockCode", "sku", "productCode", "code", "productBarcode") or "").strip()
        qty = int(_f(_first(ln, "quantity", "qty", "count", "piece", "adet"), 1)) or 1
        price = _f(_first(ln, "price", "salePrice", "unitPrice", "amount", "totalPrice"))
        lines.append({"barcode": code, "quantity": qty, "name": str(_first(ln, "productName", "name", "title", "productTitle") or code)[:200], "price": price})
    total = _f(_first(r, "totalPrice", "totalAmount", "grossAmount", "total", "orderTotal", "payableAmount", "grandTotal", "totalPayment")) or round(sum(x["price"] * x["quantity"] for x in lines), 2)
    adr = _first(r, "shipmentAddress", "shippingAddress", "deliveryAddress", "address") or {}
    adr = adr if isinstance(adr, dict) else {"fullAddress": str(adr)}
    cu = r.get("customer") if isinstance(r.get("customer"), dict) else {}
    if cu:                                                          # yemek platformları müşteriyi iç içe verir
        r = dict(r, customerName=_first(cu, "name", "fullName", "firstName") or "", customerPhone=_first(cu, "phone", "mobile", "gsm") or "")
        if not adr or not _first(adr, "fullAddress", "address", "address1", "addressDetail"):
            adr = _first(cu, "address", "deliveryAddress") or adr
            adr = adr if isinstance(adr, dict) else {"fullAddress": str(adr or "")}
    name = (str(_first(r, "customerFirstName", "firstName") or "") + " " + str(_first(r, "customerLastName", "lastName") or "")).strip() or \
        str(_first(r, "customerName", "buyerName", "receiverName", "fullName") or _first(adr, "fullName", "name") or "")
    created = _ts(_first(r, "orderDate", "createdDate", "createDate", "createdAt", "packageCreationDate", "orderCreatedDate", "creationDate", "date"))
    return {"key": key, "number": key, "status_raw": str(_first(r, "status", "packageStatus", "shipmentPackageStatus", "orderStatus", "statusName") or ""),
            "total": total, "lines": lines, "created": created,
            "customer": {"name": name.strip()[:120], "phone": str(_first(r, "customerPhone", "phone", "gsm", "receiverPhone") or _first(adr, "phone", "gsm") or "")[:30],
                         "email": str(_first(r, "customerEmail", "email") or "")[:120], "city": str(_first(adr, "city", "cityName", "il") or "")[:60],
                         "district": str(_first(adr, "district", "districtName", "ilce") or "")[:60],
                         "address": str(_first(adr, "fullAddress", "address", "address1", "addressDetail") or "")[:300]}}


# =================================================================== çekim
async def _state(db) -> dict:
    return (await db.app_settings.find_one({"_id": "market_auto"}, {"_id": 0})) or {}


async def _set_state(db, mk: str, **kw):
    await db.app_settings.update_one({"_id": "market_auto"}, {"$set": {f"{mk}.{k}": v for k, v in kw.items()}}, upsert=True)


async def fetch(mk: str, c: dict) -> list:
    if mk in eticaret_hub.LIVE:
        return await eticaret_hub.fetch(mk, c)
    if mk == "beymen":
        return await beymen_fetch(c)
    m, u, b = order_request(mk, c)
    if not u:                                                       # yalnızca webhook ile sipariş alan platform (Yemeksepeti)
        return []
    code, data = await shop_sync.http(m, u, await headers(mk, c), b)
    if code >= 300:
        raise RuntimeError(f"{mk} yanıtı {code}: {str(data)[:200]}")
    rows = rows_of(data)
    if mk == "etsy":
        kur = _f(c.get("kur"), 1.0) or 1.0
        rows = [_etsy_flat(r, kur) for r in rows if isinstance(r, dict)]
    return rows


async def _product_id(db, cache: dict, code: str):
    if not code:
        return ""
    if code not in cache:
        p = await db.shop_products.find_one({"$or": [{"barcode": code}, {"sku": code}]}, {"_id": 0, "id": 1})
        cache[code] = (p or {}).get("id", "")
    return cache[code]


async def ingest(db, mk: str, rows: list, since: datetime) -> dict:
    """Siparişleri yazar. since'ten ESKİ olanlar geçmiş sayılır (stok düşülmez)."""
    new = hist = upd = 0
    cache = {}
    for r in rows:
        try:
            n = normalize(mk, r)
            if not n["key"]:
                continue
            mapped = map_status(n["status_raw"])
            old = n["created"] is not None and n["created"] < since
            doc = {"market": mk, "key": n["key"], "raw": r, "pulled_at": _now(), "number": n["number"], "total": n["total"], "customer": n["customer"]["name"], "status": n["status_raw"]}
            exists = await db.sp_market_orders.find_one({"market": mk, "key": n["key"]}, {"_id": 0, "stock_applied": 1})
            await db.sp_market_orders.update_one({"market": mk, "key": n["key"]}, {"$set": doc}, upsert=True)
            if old and not exists:
                # bağlantıdan önceki sipariş: stok zaten güncel girilmiştir; ikinci kez düşmesin
                await db.sp_market_orders.update_one({"market": mk, "key": n["key"]}, {"$set": {"stock_applied": True, "stock_restored": True, "baseline": True}})
                hist += 1
            else:
                await shop_sync.apply_market_order(db, mk, n["key"], {"status": "cancelled" if mapped == "iptal" else n["status_raw"], "lines": n["lines"]})
            try:                                                       # müşteri panelindeki Siparişler listesi
                import dis_siparis
                kom = (await shop_sync.market_cfg(db, mk)).get("komisyon")
                await dis_siparis.yaz(db, mk, n, mapped, comm=_f(kom) if kom not in (None, "") else None)
            except Exception as e:                             # noqa: BLE001
                log.warning("panel sipariş kaydı (%s): %s", mk, e)
            # sipariş listesi kaydı
            no = f"{PREFIX[mk]}-{n['key']}"[:40]
            cur = await db.shop_orders.find_one({"order_no": no}, {"_id": 0, "id": 1, "status": 1})
            if cur:
                if cur["status"] != mapped:
                    await db.shop_orders.update_one({"id": cur["id"]}, {"$set": {"status": mapped, "updated_at": _now(), "market_status": n["status_raw"]},
                                                                        "$push": {"history": {"status": mapped, "at": _now(), "by": mk}}})
                    upd += 1
                continue
            items = []
            for ln in n["lines"]:
                items.append({"product_id": await _product_id(db, cache, ln["barcode"]), "name": ln["name"], "sku": ln["barcode"], "qty": ln["quantity"],
                              "price": ln["price"], "line_total": round(ln["price"] * ln["quantity"], 2)})
            name = _name(mk)
            order = {"id": str(uuid.uuid4()), "order_no": no, "status": mapped, "customer": n["customer"], "note": f"{name} siparişi", "items": items,
                     "subtotal": n["total"], "shipping": 0, "cod_fee": 0, "total": n["total"], "account_id": "", "phone_key": "", "admin_note": "", "tracking_no": "", "carrier": "",
                     "payment": {"method": "pazaryeri", "label": name, "status": "odendi", "amount": n["total"]}, "source": mk, "external": True, "historical": bool(old),
                     "market_status": n["status_raw"], "created_at": (n["created"] or datetime.now(timezone.utc)).isoformat(), "updated_at": _now(),
                     "history": [{"status": mapped, "at": _now(), "by": mk, "note": name}]}
            try:
                await db.shop_orders.insert_one(order)
            except DuplicateKeyError:
                continue
            if not old:
                new += 1
                try:
                    import notify
                    await notify.notify_owner_t(db, f"Yeni {name} siparişi {no}: {n['total']:.2f} TL", kind="shop_order")
                except Exception:                                  # noqa: BLE001
                    pass
        except Exception as e:                                     # noqa: BLE001
            log.warning("sipariş işlenemedi (%s): %s", mk, e)
    return {"new": new, "historical": hist, "updated": upd}


async def baslangic(db, mk: str):
    """Bağlantı açıldığında sipariş sayacı başlar: ilk çekim gelene kadar düşen siparişler de alınır (2 dk pay)."""
    if mk in ALL and not ((await _state(db)).get(mk) or {}).get("since"):
        await _set_state(db, mk, since=(datetime.now(timezone.utc) - timedelta(minutes=2)).isoformat())
        try:
            await pull(db, mk)                                     # hemen bir kez çek; hata olursa döngü yeniden dener
        except Exception:                                          # noqa: BLE001
            pass


async def pull(db, mk: str) -> dict:
    """Tek pazaryeri: siparişleri çek, işle, durumu kaydet. Hata olursa durum kaydına yazılır ve yeniden fırlatılır."""
    c = await shop_sync.market_cfg(db, mk)
    if not connected(mk, c):
        raise HTTPException(status_code=400, detail=f"{_name(mk)} bağlantı bilgileri eksik (Aç/Kapat & Ayarlar)")
    st = (await _state(db)).get(mk) or {}
    since = _ts(st.get("since"))
    first = since is None
    if first:
        since = datetime.now(timezone.utc)
        await _set_state(db, mk, since=since.isoformat())
    try:
        rows = await fetch(mk, c)
        if mk == "etsy":
            await etsy_persist(db, c)
        res = await ingest(db, mk, rows, since)
    except Exception as e:                                         # noqa: BLE001
        await _set_state(db, mk, last=_now(), error=str(e)[:200])
        raise
    await _set_state(db, mk, last=_now(), error="", seen=len(rows), imported=int(st.get("imported") or 0) + res["new"])
    return {"ok": True, "pulled": len(rows), **res, "first": first}


async def pull_all(db) -> int:
    d = await db.app_settings.find_one({"_id": "sp_modules"}, {"_id": 0, "flags": 1}) or {}
    n = 0
    for mk in ALL:
        c = await shop_sync.market_cfg(db, mk)                     # yönetim ayarı ya da müşteri panelindeki Entegrasyonlar
        if not c or not connected(mk, c) or (d.get("flags") or {}).get(mk) is False:
            continue
        if mk == "yemeksepeti" and not c.get("orders_url"):
            continue                                               # bildirimle (webhook) çalışır
        try:
            await pull(db, mk)
            n += 1
        except Exception as e:                                     # noqa: BLE001
            log.warning("otomatik çekim %s: %s", mk, e)
    try:
        import depo_hub
        n += await depo_hub.tum_firma_tur(db)                      # depo (3PL): sipariş gönder, durum ve stok çek
        import kargo_hub
        n += await kargo_hub.tum_firma_tur(db)                     # kargo aracı: gönderi aç, durum çek, iptal ilet
    except Exception as e:                                         # noqa: BLE001
        log.warning("depo turu: %s", e)
    return n


# =================================================================== zamanlayıcı
async def _lease(main, secs: int) -> bool:
    now = time.time()
    try:
        await main.market_lease.find_one_and_update({"_id": "lease", "until": {"$lt": now}}, {"$set": {"until": now + secs, "by": os.getpid()}}, upsert=True)
        return True
    except DuplicateKeyError:
        return False


async def run_cycle(db, firms_mod, tenant) -> int:
    main = db.main()
    if not await _lease(main, max(60, INTERVAL - 30)):
        return 0
    total = 0
    try:
        total += await pull_all(db)                                # firmasız (kendi) hesap
    except Exception as e:                                         # noqa: BLE001
        log.warning("ana hesap çekimi: %s", e)
    async for f in main.firms.find({"status": {"$nin": ["silindi", "askida"]}}, {"_id": 0, "db": 1, "expires_at": 1}):
        try:
            if firms_mod.expired(f):
                continue
            tok = tenant.set_firm(f["db"])
            try:
                total += await pull_all(db)
            finally:
                tenant.reset(tok)
        except Exception as e:                                     # noqa: BLE001
            log.warning("firma çekimi: %s", e)
        await asyncio.sleep(0)
    return total


async def auto_loop(db, firms_mod, tenant, first_delay=150):
    await asyncio.sleep(first_delay)
    while True:
        try:
            await run_cycle(db, firms_mod, tenant)
        except asyncio.CancelledError:
            raise
        except Exception as e:                                     # noqa: BLE001
            log.warning("pazaryeri döngüsü: %s", e)
        await asyncio.sleep(INTERVAL)


# =================================================================== uçlar
YEMEK_DURUM = {"kabul": ("onaylandi", "accepted"), "hazirlaniyor": ("hazirlaniyor", "preparing"), "hazir": ("hazirlaniyor", "ready"),
               "yolda": ("kargoda", "dispatched"), "teslim": ("teslim_edildi", "delivered"), "iptal": ("iptal", "cancelled")}


async def _tgo_status(db, c: dict, ext: str, d: str, payload: dict):
    """Trendyol Go Yemek durum uçları (developers.tgoapps.com): kabul=picked, hazır=invoiced, yolda=manual-shipped, teslim=manual-delivered, iptal=unsupplied."""
    if d == "hazirlaniyor":
        return {"ok": True, "skipped": "Trendyol'da ayrı bir 'hazırlanıyor' durumu yok"}
    doc = await db.sp_market_orders.find_one({"market": "trendyol_yemek", "key": ext}, {"_id": 0, "raw": 1}) or {}
    raw = doc.get("raw") or {}
    pid = raw.get("id")
    if not pid:
        return {"ok": False, "message": "Paket kimliği bulunamadı (sipariş Trendyol'dan çekilmemiş)"}
    base = f"{tgo_base(c)}/suppliers/{c.get('seller_id')}/packages"
    h = await headers("trendyol_yemek", c)
    now = int(datetime.now(timezone.utc).timestamp() * 1000)
    if d == "kabul":
        mins = int(_f(payload.get("sure") or c.get("prep_minutes"), 20)) or 20
        req = ("PUT", base + "/picked", {"packageId": pid, "preparationTime": mins})
    elif d == "hazir":
        req = ("PUT", base + "/invoiced", {"packageId": pid, "actualDate": now - 1000})
    elif d == "yolda":
        req = ("PUT", f"{base}/{pid}/manual-shipped", {"actualDate": now - 1000})
    elif d == "teslim":
        req = ("PUT", f"{base}/{pid}/manual-delivered", {"actualDate": now - 1000})
    else:                                                          # iptal: tüm kalemler, 623 = "Mağaza siparişi hazırlayamıyor"
        ids = [str(i.get("packageItemId")) for ln in raw.get("lines") or [] for i in (ln.get("items") or []) if isinstance(i, dict) and not i.get("isCancelled")]
        req = ("PUT", base + "/unsupplied", {"packageId": pid, "itemIdList": ids, "reasonId": int(_f(payload.get("neden"), 623)) or 623})
    try:
        code, data = await shop_sync.http(req[0], req[1], h, req[2])
        return {"ok": code < 300, "status": code, "message": "" if code < 300 else str(data)[:160]}
    except Exception as e:                                         # noqa: BLE001
        return {"ok": False, "message": str(e)[:160]}


def register(api_router, db, deps):
    adm = Depends(deps["require_admin"])

    @api_router.post("/public/yemek/{mk}")
    async def yemek_webhook(mk: str, request: Request):
        """Yemeksepeti gibi siparişi kendisi gönderen platformlar için. Adres: /api/public/<firma_no>~yemek/<platform>?k=<anahtar>"""
        if mk not in FOOD:
            raise HTTPException(status_code=404, detail="Bilinmeyen platform")
        c = await shop_sync.market_cfg(db, mk)
        key = c.get("webhook_key") or ""
        hdr = request.headers.get("authorization", "")
        cands = {request.query_params.get("k") or "", request.headers.get("x-webhook-key") or "", hdr, hdr.replace("Bearer ", "").replace("Basic ", "")} - {""}
        if not key or not any(hmac.compare_digest(x.encode(), key.encode()) for x in cands):
            raise HTTPException(status_code=401, detail="Anahtar hatalı")
        try:
            body = await request.json()
        except Exception:                                          # noqa: BLE001
            raise HTTPException(status_code=422, detail="Geçersiz sipariş verisi")
        rows = rows_of(body) if not (isinstance(body, dict) and (body.get("orderId") or body.get("order_id") or body.get("id") or body.get("code"))) else [body]
        res = await ingest(db, mk, rows, datetime(2000, 1, 1, tzinfo=timezone.utc))
        await _set_state(db, mk, last=_now(), error="", imported=int(((await _state(db)).get(mk) or {}).get("imported") or 0))
        return {"ok": True, **res}

    @api_router.post("/admin/yemek/{mk}/siparis/{no}/durum")
    async def yemek_durum(mk: str, no: str, payload: dict, _: dict = adm):
        """Sipariş durumunu panelde günceller; ayarda status_url varsa platforma da bildirir (kabul, hazır, yolda, teslim, iptal)."""
        if mk not in FOOD:
            raise HTTPException(status_code=404, detail="Bilinmeyen platform")
        d = str(payload.get("durum") or "")
        if d not in YEMEK_DURUM:
            raise HTTPException(status_code=422, detail="Durum: " + ", ".join(YEMEK_DURUM))
        loc, remote = YEMEK_DURUM[d]
        o = await db.shop_orders.find_one({"order_no": no, "source": mk}, {"_id": 0, "id": 1})
        if not o:
            raise HTTPException(status_code=404, detail="Sipariş bulunamadı")
        await db.shop_orders.update_one({"id": o["id"]}, {"$set": {"status": loc, "updated_at": _now()},
                                                          "$push": {"history": {"status": loc, "at": _now(), "by": "panel"}}})
        ext = no.split("-", 1)[-1]
        yst = "teslim" if loc == "teslim_edildi" else loc
        await db.yp_orders.update_one({"channel": mk, "market_no": ext}, {"$set": {"status": yst},
                                      "$push": {"timeline": {"at": _now(), "by": "panel", "state": yst, "note": "durum: " + d}}})
        c = await shop_sync.market_cfg(db, mk)
        url, sent = c.get("status_url") or "", None
        if mk == "trendyol_yemek" and not url:
            sent = await _tgo_status(db, c, ext, d, payload)
        elif url:
            try:
                code, data = await shop_sync.http("POST", url.replace("{id}", ext), await headers(mk, c), {"orderId": ext, "status": remote})
                sent = {"ok": code < 300, "status": code}
            except Exception as e:                                 # noqa: BLE001
                sent = {"ok": False, "message": str(e)[:160]}
        return {"ok": True, "status": loc, "platform": sent}

    @api_router.post("/admin/market/beymen/siparis/{no}/durum")
    async def beymen_durum_ep(no: str, payload: dict, _: dict = adm):
        """Beymen siparişinin durumunu Beymen'e bildirir (hazırlanıyor, kargoda, teslim, iptal) ve panelde günceller. Beymen kabul etmezse panel değişmez."""
        d = str(payload.get("durum") or "")
        o = await db.shop_orders.find_one({"order_no": no, "source": "beymen"}, {"_id": 0, "id": 1})
        if not o:
            raise HTTPException(status_code=404, detail="Sipariş bulunamadı")
        c = await shop_sync.market_cfg(db, "beymen")
        if not connected("beymen", c):
            raise HTTPException(status_code=400, detail="Beymen bağlantı bilgileri eksik")
        res = await beymen_durum(db, c, no.split("-", 1)[-1], d, payload)
        if not res.get("ok"):
            raise HTTPException(status_code=422 if not res.get("status") else 502, detail=res.get("message") or "Beymen durumu kabul etmedi")
        loc = {"hazirlaniyor": "hazirlaniyor", "kargoda": "kargoda", "teslim": "teslim_edildi", "iptal": "iptal"}[d]
        upd = {"status": loc, "updated_at": _now()}
        if payload.get("takip_no"):
            upd["tracking_no"] = str(payload["takip_no"])[:80]
        await db.shop_orders.update_one({"id": o["id"]}, {"$set": upd, "$push": {"history": {"status": loc, "at": _now(), "by": "panel"}}})
        return {"ok": True, "status": loc, "platform": res}

    ETSY_SCOPE = "transactions_r transactions_w listings_r listings_w shops_r"
    PANEL_URL = os.environ.get("PANEL_PUBLIC_URL", "https://bayi.servisplus.net.tr")
    JWT_SECRET = deps["JWT_SECRET"]

    @api_router.get("/admin/market/etsy/oauth-url")
    async def etsy_oauth_url(_: dict = adm):
        """Etsy ile tek tıkla bağlan: PKCE'li yetkilendirme adresi. Geri dönüş adresi tek ve sabittir (Etsy uygulamasına aynen yazılmalıdır)."""
        import hashlib, secrets, jwt
        from urllib.parse import urlencode
        import tenant as _t
        c = await shop_sync.market_cfg(db, "etsy")
        if not c.get("api_key"):
            raise HTTPException(400, "Önce Etsy keystring (API anahtarı) ve shared secret'ı kaydedin.")
        ver = secrets.token_urlsafe(64)[:96]
        nonce = secrets.token_urlsafe(16)
        await db.app_settings.update_one({"_id": "etsy_oauth"}, {"$set": {nonce: {"v": ver, "t": time.time()}}}, upsert=True)
        chal = base64.urlsafe_b64encode(hashlib.sha256(ver.encode()).digest()).decode().rstrip("=")
        state = jwt.encode({"t": "etsy", "n": nonce, "d": _t.current(), "exp": int(time.time()) + 900}, JWT_SECRET, algorithm="HS256")
        redir = f"{PANEL_URL}/api/public/etsy/oauth/callback"
        q = urlencode({"response_type": "code", "redirect_uri": redir, "scope": ETSY_SCOPE, "client_id": c["api_key"], "state": state,
                       "code_challenge": chal, "code_challenge_method": "S256"})
        return {"url": "https://www.etsy.com/oauth/connect?" + q, "redirect_uri": redir}

    @api_router.get("/public/etsy/oauth/callback")
    async def etsy_oauth_cb(request: Request):
        import html as _html, jwt
        import tenant as _t
        from fastapi.responses import HTMLResponse
        code, state, err = request.query_params.get("code", ""), request.query_params.get("state", ""), request.query_params.get("error", "")

        def page(msg, good):
            col = "#15803d" if good else "#b91c1c"
            return HTMLResponse("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
                                f"<body style='font-family:system-ui;text-align:center;padding:60px 20px'><h2 style='color:{col}'>{_html.escape(msg)}</h2>"
                                "<p>Bu pencereyi kapatıp panele dönebilirsiniz.</p>"
                                "<script>try{window.opener&&window.opener.postMessage('etsy-connected','*')}catch(e){}</script></body>")
        if err or not code:
            return page("Bağlantı iptal edildi: " + (err or "kod gelmedi"), False)
        try:
            st = jwt.decode(state, JWT_SECRET, algorithms=["HS256"])
            assert st.get("t") == "etsy" and st.get("d")
        except Exception:                                              # noqa: BLE001
            return page("Oturum süresi doldu, panelden yeniden deneyin.", False)
        tk = _t.set_firm(st["d"])
        try:
            rec = ((await db.app_settings.find_one({"_id": "etsy_oauth"}, {"_id": 0})) or {}).get(st["n"])
            if not rec or time.time() - float(rec.get("t") or 0) > 900:
                return page("Bağlantı isteği bulunamadı veya süresi doldu; panelden yeniden deneyin.", False)
            await db.app_settings.update_one({"_id": "etsy_oauth"}, {"$unset": {st["n"]: ""}})
            c = await shop_sync.market_cfg(db, "etsy")
            redir = f"{PANEL_URL}/api/public/etsy/oauth/callback"
            cd, data = await shop_sync.http("POST", "https://api.etsy.com/v3/public/oauth/token", {"Content-Type": "application/x-www-form-urlencoded"},
                                            {"__form__": {"grant_type": "authorization_code", "client_id": c.get("api_key"), "redirect_uri": redir, "code": code, "code_verifier": rec["v"]}})
            data = data if isinstance(data, dict) else {}
            rt, at = data.get("refresh_token"), data.get("access_token")
            if cd >= 300 or not rt or not at:
                return page("Etsy yetkilendirmesi tamamlanamadı: " + str(data)[:140], False)
            uid = str(at).split(".")[0]
            c2 = dict(c, refresh_token=rt, access_token=at)
            hdr = {"x-api-key": f"{c.get('api_key')}:{c.get('api_secret') or ''}", "Authorization": "Bearer " + at}
            sc, sd = await shop_sync.http("GET", f"{ETSY}/users/{uid}/shops", hdr, None)
            sid = str((sd or {}).get("shop_id") or ((sd or {}).get("results") or [{}])[0].get("shop_id") or "") if isinstance(sd, dict) else ""
            if not sid:
                sid = str(c.get("shop_id") or "")
            fields = {"refresh_token": rt, **({"shop_id": sid} if sid else {})}
            row = await db.yp_integrations.find_one({"id": "etsy"}, {"_id": 0, "keys": 1})
            sp = await db.app_settings.find_one({"_id": "sp_modules", "config.etsy": {"$exists": True}}, {"_id": 1})
            if sp:
                await db.app_settings.update_one({"_id": "sp_modules"}, {"$set": {f"config.etsy.{k}": v for k, v in fields.items()}})
            if row is not None:
                await db.yp_integrations.update_one({"id": "etsy"}, {"$set": {f"keys.{k}": v for k, v in fields.items()}})
            if not sp and row is None:
                await db.app_settings.update_one({"_id": "sp_modules"}, {"$set": {f"config.etsy.{k}": v for k, v in {**c, **fields}.items()}}, upsert=True)
            _ETOK.pop((c.get("api_key"), c.get("shop_id")), None)
            return page("Etsy dükkânınız bağlandı ✓" + ("" if sid else " (dükkân numarasını elle girin)"), True)
        except Exception as e:                                         # noqa: BLE001
            return page("Etsy bağlantı hatası: " + str(e)[:140], False)
        finally:
            _t.reset(tk)

    @api_router.get("/admin/market/status")
    async def status(_: dict = adm):
        d = await db.app_settings.find_one({"_id": "sp_modules"}, {"_id": 0}) or {}
        cfgs, flags, st = d.get("config") or {}, d.get("flags") or {}, await _state(db)
        out = []
        for mk in ALL:
            c = cfgs.get(mk) or {}
            s = st.get(mk) or {}
            out.append({"id": mk, "name": _name(mk), "connected": connected(mk, c), "enabled": flags.get(mk) is not False and connected(mk, c),
                        "verified": VERIFIED[mk], "last": s.get("last") or "", "error": s.get("error") or "", "imported": int(s.get("imported") or 0), "since": s.get("since") or ""})
        return {"markets": out, "auto_every_min": max(1, INTERVAL // 60)}
