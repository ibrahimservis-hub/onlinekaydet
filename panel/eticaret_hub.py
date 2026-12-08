# -*- coding: utf-8 -*-
"""E-ticaret altyapısı bağlantıları: Shopify, WooCommerce, ikas.

Müşterinin zaten çalışan bir e-ticaret sitesi varsa sipariş buradan çekilir, stok/fiyat buraya gönderilir; böylece kendi mağazasını
bırakmadan OnlineKaydet panelinden yönetir. Ortak sipariş biçimine (markets_hub.normalize) dönüştürülür; stok havuzu tektir.

Ticimax (SOAP) ve T-Soft (IP kısıtlı REST) için bağlantı bilgileri kaydedilir, otomatik bağlantı henüz açık değildir (entegrasyon.py).
Gerçek hesapla denenmedi: sahte HTTP ile sınanmıştır (VERIFIED=False).
"""
import base64
import json
import re
import time

import shop_sync
import shop_channels as ch

LIVE = {"shopify": "Shopify", "woocommerce": "WooCommerce", "ikas": "ikas", "ozon": "Ozon"}
PREFIX = {"shopify": "SH", "woocommerce": "WC", "ikas": "IK", "ozon": "OZ"}
SHOPIFY_VER = "2026-01"
_TOK = {}                      # ikas erişim anahtarı önbelleği
_SKU = {}                      # (platform, site) -> (bitiş, {sku: kayıt})


def _f(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def _host(s: str) -> str:
    s = re.sub(r"^https?://", "", str(s or "").strip()).split("/")[0].strip()
    return s


def shopify_host(c: dict) -> str:
    h = _host(c.get("shop_domain") or c.get("store") or "")
    return h if "." in h else (h + ".myshopify.com" if h else "")


def woo_base(c: dict) -> str:
    return "https://" + _host(c.get("site_url") or c.get("store") or "") + "/wp-json/wc/v3"


def ikas_store(c: dict) -> str:
    h = _host(c.get("store") or c.get("store_name") or "")
    return h.split(".")[0]


def connected(mk: str, c: dict) -> bool:
    if mk == "shopify":
        return bool(shopify_host(c) and c.get("access_token"))
    if mk == "woocommerce":
        return bool(_host(c.get("site_url") or "") and c.get("api_key") and c.get("api_secret"))
    if mk == "ikas":
        return bool(ikas_store(c) and c.get("client_id") and c.get("client_secret"))
    if mk == "ozon":
        return bool(c.get("client_id") and c.get("api_key"))
    return False


# ---------------------------------------------------------------- Shopify (GraphQL Admin API)
async def _shopify_gql(c: dict, query: str, variables=None):
    url = f"https://{shopify_host(c)}/admin/api/{c.get('api_version') or SHOPIFY_VER}/graphql.json"
    hdr = {"X-Shopify-Access-Token": c["access_token"], "Content-Type": "application/json"}
    code, data = await shop_sync.http("POST", url, hdr, {"query": query, "variables": variables or {}})
    if code >= 300:
        raise RuntimeError(f"Shopify yanıtı {code}: {str(data)[:200]}")
    if isinstance(data, dict) and data.get("errors"):
        raise RuntimeError(f"Shopify hatası: {str(data['errors'])[:200]}")
    return (data or {}).get("data") or {}


_SH_ORDERS = """query($n:Int!){orders(first:$n,sortKey:CREATED_AT,reverse:true){nodes{id name createdAt cancelledAt displayFinancialStatus displayFulfillmentStatus
 email phone totalPriceSet{shopMoney{amount}} customer{firstName lastName email phone}
 shippingAddress{name address1 address2 city province phone}
 lineItems(first:50){nodes{sku title quantity originalUnitPriceSet{shopMoney{amount}}}}}}}"""


def _shopify_flat(o: dict) -> dict:
    fin, ful = str(o.get("displayFinancialStatus") or "").upper(), str(o.get("displayFulfillmentStatus") or "").upper()
    if o.get("cancelledAt") or fin in ("REFUNDED", "VOIDED"):
        st = "cancelled"
    elif ful == "FULFILLED":
        st = "shipped"
    else:
        st = "paid"
    cu = o.get("customer") or {}
    sa = o.get("shippingAddress") or {}
    lines = [{"sku": ln.get("sku") or "", "title": ln.get("title") or "", "quantity": ln.get("quantity") or 1,
              "price": _f(((ln.get("originalUnitPriceSet") or {}).get("shopMoney") or {}).get("amount"))}
             for ln in ((o.get("lineItems") or {}).get("nodes") or [])]
    name = sa.get("name") or (str(cu.get("firstName") or "") + " " + str(cu.get("lastName") or "")).strip()
    return {"orderNumber": o.get("name") or o.get("id"), "status": st, "lines": lines,
            "totalPrice": _f(((o.get("totalPriceSet") or {}).get("shopMoney") or {}).get("amount")),
            "customerName": name, "customerEmail": o.get("email") or cu.get("email") or "",
            "customerPhone": sa.get("phone") or o.get("phone") or cu.get("phone") or "",
            "shippingAddress": {"fullAddress": ", ".join(x for x in (sa.get("address1"), sa.get("address2")) if x), "city": sa.get("province") or "",
                                "district": sa.get("city") or ""},
            "orderDate": o.get("createdAt")}


async def _shopify_variants(c: dict, skus: list) -> dict:
    out = {}
    for i in range(0, len(skus), 20):
        part = skus[i:i + 20]
        q = " OR ".join("sku:" + json.dumps(s) for s in part)
        d = await _shopify_gql(c, "query($q:String!){productVariants(first:100,query:$q){nodes{id sku product{id} inventoryItem{id}}}}", {"q": q})
        for v in ((d.get("productVariants") or {}).get("nodes")) or []:
            if v.get("sku"):
                out[str(v["sku"])] = v
    return out


async def _shopify_location(c: dict) -> str:
    if c.get("location_id"):
        lid = str(c["location_id"])
        return lid if lid.startswith("gid://") else f"gid://shopify/Location/{lid}"
    d = await _shopify_gql(c, "{locations(first:1){nodes{id}}}")
    nodes = (d.get("locations") or {}).get("nodes") or []
    if not nodes:
        raise RuntimeError("Shopify'da stok konumu (location) bulunamadı")
    return nodes[0]["id"]


async def _shopify_push(c: dict, prods: list) -> tuple:
    want = {str(p.get("sku") or p.get("barcode") or ""): p for p in prods if (p.get("sku") or p.get("barcode"))}
    vs = await _shopify_variants(c, list(want))
    loc = await _shopify_location(c)
    quantities, prices = [], {}
    send_price = str(c.get("fiyat_gonder") or "").lower() in ("1", "true", "evet", "on")
    for s, p in want.items():
        v = vs.get(s)
        if not v:
            continue
        quantities.append({"inventoryItemId": v["inventoryItem"]["id"], "locationId": loc, "quantity": int(ch.channel_stock(p, "shopify"))})
        if send_price:
            prices.setdefault(v["product"]["id"], []).append({"id": v["id"], "price": f"{ch.channel_price(p, 'shopify'):.2f}"})
    if quantities:
        d = await _shopify_gql(c, "mutation($i:InventorySetQuantitiesInput!){inventorySetQuantities(input:$i){userErrors{field message}}}",
                               {"i": {"name": "available", "reason": "correction", "ignoreCompareQuantity": True, "quantities": quantities}})
        errs = ((d.get("inventorySetQuantities") or {}).get("userErrors")) or []
        if errs:
            return 422, {"errors": errs}
    for pid, variants in prices.items():
        d = await _shopify_gql(c, "mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{field message}}}",
                               {"p": pid, "v": variants})
        errs = ((d.get("productVariantsBulkUpdate") or {}).get("userErrors")) or []
        if errs:
            return 422, {"errors": errs}
    return 200, {"updated": len(quantities), "not_found": [s for s in want if s not in vs]}


# ---------------------------------------------------------------- WooCommerce (REST v3)
def _woo_headers(c: dict) -> dict:
    return {"Authorization": "Basic " + base64.b64encode(f"{c['api_key']}:{c['api_secret']}".encode()).decode(), "Content-Type": "application/json"}


def _woo_flat(o: dict) -> dict:
    st = str(o.get("status") or "").lower()
    status = "cancelled" if st in ("cancelled", "refunded", "failed", "trash") else ("delivered" if st == "completed" else ("paid" if st in ("processing", "on-hold", "pending") else st))
    b, s = o.get("billing") or {}, o.get("shipping") or {}
    sh = s if (s.get("address_1") or s.get("city")) else b
    lines = [{"sku": ln.get("sku") or "", "title": ln.get("name") or "", "quantity": ln.get("quantity") or 1, "price": _f(ln.get("price"))}
             for ln in (o.get("line_items") or []) if isinstance(ln, dict)]
    name = (str(sh.get("first_name") or b.get("first_name") or "") + " " + str(sh.get("last_name") or b.get("last_name") or "")).strip()
    return {"orderNumber": o.get("number") or o.get("id"), "status": status, "lines": lines, "totalPrice": _f(o.get("total")),
            "customerName": name, "customerEmail": b.get("email") or "", "customerPhone": b.get("phone") or sh.get("phone") or "",
            "shippingAddress": {"fullAddress": ", ".join(x for x in (sh.get("address_1"), sh.get("address_2")) if x), "city": sh.get("state") or "",
                                "district": sh.get("city") or ""},
            "orderDate": o.get("date_created_gmt") and (str(o["date_created_gmt"]) + "Z") or o.get("date_created")}


async def _woo_find(c: dict, sku: str):
    key = ("woo", _host(c.get("site_url")))
    hit = _SKU.get(key)
    if not hit or hit[0] < time.time():
        hit = (time.time() + 3600, {})
        _SKU[key] = hit
    if sku in hit[1]:
        return hit[1][sku]
    from urllib.parse import quote
    code, data = await shop_sync.http("GET", f"{woo_base(c)}/products?sku={quote(sku)}&per_page=1", _woo_headers(c), None)
    if code >= 300:
        raise RuntimeError(f"WooCommerce yanıtı {code}: {str(data)[:200]}")
    rec = data[0] if isinstance(data, list) and data else None
    hit[1][sku] = rec and {"id": rec.get("id"), "parent": rec.get("parent_id") or 0}
    return hit[1][sku]


async def _woo_push(c: dict, prods: list) -> tuple:
    send_price = str(c.get("fiyat_gonder") or "").lower() in ("1", "true", "evet", "on")
    done, miss = 0, []
    for p in prods:
        s = str(p.get("sku") or p.get("barcode") or "")
        if not s:
            continue
        rec = await _woo_find(c, s)
        if not rec:
            miss.append(s)
            continue
        body = {"manage_stock": True, "stock_quantity": int(ch.channel_stock(p, "woocommerce"))}
        if send_price:
            body["regular_price"] = f"{ch.channel_price(p, 'woocommerce'):.2f}"
        url = f"{woo_base(c)}/products/{rec['parent']}/variations/{rec['id']}" if rec["parent"] else f"{woo_base(c)}/products/{rec['id']}"
        code, data = await shop_sync.http("PUT", url, _woo_headers(c), body)
        if code >= 300:
            return code, data
        done += 1
    return 200, {"updated": done, "not_found": miss}


# ---------------------------------------------------------------- ikas (GraphQL Admin API)
IKAS_GQL = "https://api.myikas.com/api/v1/admin/graphql"


async def _ikas_token(c: dict) -> str:
    key = (ikas_store(c), c.get("client_id"))
    hit = _TOK.get(key)
    if hit and hit[1] > time.time():
        return hit[0]
    code, data = await shop_sync.http("POST", f"https://{ikas_store(c)}.myikas.com/api/admin/oauth/token",
                                      {"Content-Type": "application/x-www-form-urlencoded"},
                                      {"__form__": {"grant_type": "client_credentials", "client_id": c["client_id"], "client_secret": c["client_secret"]}})
    tok = (data or {}).get("access_token") if isinstance(data, dict) else None
    if code >= 300 or not tok:
        raise RuntimeError(f"ikas anahtarı alınamadı ({code}): {str(data)[:120]}")
    _TOK[key] = (tok, time.time() + min(int(_f((data or {}).get("expires_in"), 3600)), 3600) - 120)
    return tok


_IK_ORDERS = """{listOrder(pagination:{limit:50}){data{id orderNumber status orderPackageStatus orderPaymentStatus orderedAt totalFinalPrice
 customer{firstName lastName email phone}
 shippingAddress{firstName lastName phone addressLine1 addressLine2 city{name} district{name}}
 orderLineItems{quantity finalPrice variant{sku name}}}}}"""


def _ikas_flat(o: dict) -> dict:
    raw = f"{o.get('status') or ''} {o.get('orderPackageStatus') or ''}".upper()
    if "CANCEL" in raw or "REFUND" in raw:
        st = "cancelled"
    elif "DELIVERED" in raw:
        st = "delivered"
    elif "SHIPPED" in raw or "FULFILLED" in raw:
        st = "shipped"
    else:
        st = "paid"
    cu = o.get("customer") or {}
    sa = o.get("shippingAddress") or {}
    lines = [{"sku": ((ln.get("variant") or {}).get("sku")) or "", "title": ((ln.get("variant") or {}).get("name")) or "",
              "quantity": ln.get("quantity") or 1, "price": _f(ln.get("finalPrice"))} for ln in (o.get("orderLineItems") or [])]
    name = (str(sa.get("firstName") or cu.get("firstName") or "") + " " + str(sa.get("lastName") or cu.get("lastName") or "")).strip()
    return {"orderNumber": o.get("orderNumber") or o.get("id"), "status": st, "lines": lines, "totalPrice": _f(o.get("totalFinalPrice")),
            "customerName": name, "customerEmail": cu.get("email") or "", "customerPhone": sa.get("phone") or cu.get("phone") or "",
            "shippingAddress": {"fullAddress": ", ".join(x for x in (sa.get("addressLine1"), sa.get("addressLine2")) if x),
                                "city": ((sa.get("city") or {}).get("name")) or "", "district": ((sa.get("district") or {}).get("name")) or ""},
            "orderDate": o.get("orderedAt")}


# ---------------------------------------------------------------- Ozon (Seller API)
OZON = "https://api-seller.ozon.ru"


def _ozon_headers(c: dict) -> dict:
    return {"Client-Id": str(c["client_id"]).strip(), "Api-Key": str(c["api_key"]).strip(), "Content-Type": "application/json"}


def _ozon_flat(p: dict, kur: float = 1.0) -> dict:
    st = str(p.get("status") or "").lower()
    status = "cancelled" if "cancel" in st else ("delivered" if st == "delivered" else ("shipped" if st in ("delivering", "driver_pickup", "sent_by_seller") else "paid"))
    cu = p.get("customer") or {}
    ad = p.get("addressee") or {}
    addr = cu.get("address") or {}
    lines = [{"sku": ln.get("offer_id") or "", "title": ln.get("name") or "", "quantity": ln.get("quantity") or 1, "price": round(_f(ln.get("price")) * kur, 2)}
             for ln in (p.get("products") or [])]
    return {"orderNumber": p.get("posting_number"), "status": status, "lines": lines,
            "totalPrice": round(sum(x["price"] * x["quantity"] for x in lines), 2),
            "customerName": cu.get("name") or ad.get("name") or "", "customerPhone": cu.get("phone") or ad.get("phone") or "",
            "shippingAddress": {"fullAddress": addr.get("address_tail") or "", "city": addr.get("city") or "", "district": addr.get("district") or ""},
            "orderDate": p.get("in_process_at") or p.get("created_at")}


async def _ozon_warehouse(c: dict) -> int:
    if c.get("warehouse_id"):
        return int(c["warehouse_id"])
    code, data = await shop_sync.http("POST", f"{OZON}/v1/warehouse/list", _ozon_headers(c), {})
    rows = ((data or {}).get("result") if isinstance(data, dict) else None) or []
    if code >= 300 or not rows:
        raise RuntimeError(f"Ozon depo listesi alınamadı ({code}): {str(data)[:160]}")
    return int(rows[0]["warehouse_id"])


async def _ozon_fetch(c: dict) -> list:
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc)
    body = {"dir": "DESC", "filter": {"since": (now - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ"), "to": (now + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")},
            "limit": 50, "offset": 0, "with": {"analytics_data": False, "financial_data": False}}
    code, data = await shop_sync.http("POST", f"{OZON}/v3/posting/fbs/list", _ozon_headers(c), body)
    if code >= 300:
        raise RuntimeError(f"Ozon yanıtı {code}: {str(data)[:200]}")
    kur = _f(c.get("kur"), 1.0) or 1.0
    return [_ozon_flat(p, kur) for p in (((data or {}).get("result") or {}).get("postings")) or [] if isinstance(p, dict)]


async def _ozon_push(c: dict, prods: list) -> tuple:
    wh = await _ozon_warehouse(c)
    stocks = [{"offer_id": str(p.get("sku") or p.get("barcode")), "stock": int(ch.channel_stock(p, "ozon")), "warehouse_id": wh} for p in prods if (p.get("sku") or p.get("barcode"))]
    done, errs = 0, []
    for i in range(0, len(stocks), 100):                    # Ozon: istek başına en çok 100 kayıt
        code, data = await shop_sync.http("POST", f"{OZON}/v2/products/stocks", _ozon_headers(c), {"stocks": stocks[i:i + 100]})
        if code >= 300:
            return code, data
        for r in ((data or {}).get("result") or []) if isinstance(data, dict) else []:
            if r.get("updated"):
                done += 1
            else:
                errs.append({"offer_id": r.get("offer_id"), "errors": r.get("errors")})
    return 200, {"updated": done, "errors": errs}


# ---------------------------------------------------------------- dış arayüz
async def fetch(mk: str, c: dict) -> list:
    """Son siparişler, ortak biçimde."""
    if mk == "shopify":
        d = await _shopify_gql(c, _SH_ORDERS, {"n": 50})
        return [_shopify_flat(o) for o in ((d.get("orders") or {}).get("nodes")) or [] if isinstance(o, dict)]
    if mk == "woocommerce":
        code, data = await shop_sync.http("GET", f"{woo_base(c)}/orders?per_page=50&orderby=date&order=desc", _woo_headers(c), None)
        if code >= 300:
            raise RuntimeError(f"WooCommerce yanıtı {code}: {str(data)[:200]}")
        return [_woo_flat(o) for o in (data if isinstance(data, list) else []) if isinstance(o, dict)]
    if mk == "ozon":
        return await _ozon_fetch(c)
    if mk == "ikas":
        hdr = {"Authorization": "Bearer " + await _ikas_token(c), "Content-Type": "application/json"}
        code, data = await shop_sync.http("POST", IKAS_GQL, hdr, {"query": _IK_ORDERS})
        if code >= 300 or (isinstance(data, dict) and data.get("errors")):
            raise RuntimeError(f"ikas yanıtı {code}: {str(data)[:200]}")
        return [_ikas_flat(o) for o in (((data or {}).get("data") or {}).get("listOrder") or {}).get("data") or [] if isinstance(o, dict)]
    return []


async def push(mk: str, c: dict, prods: list) -> tuple:
    """Stok (ve istenirse fiyat) gönderimi. ikas'ta stok yazımı bu sürümde yoktur; yalnız sipariş çekilir."""
    if mk == "shopify":
        return await _shopify_push(c, prods)
    if mk == "woocommerce":
        return await _woo_push(c, prods)
    if mk == "ozon":
        return await _ozon_push(c, prods)
    return 200, {"skipped": "bu platformda stok gönderimi henüz açık değil"}
