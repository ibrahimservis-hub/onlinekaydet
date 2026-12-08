# -*- coding: utf-8 -*-
"""Depo ve fulfillment (3PL) bağlantıları: Oplog.

Pazaryerinden farkı: sipariş ÇEKİLMEZ, depoya GÖNDERİLİR. Mağazadan gelen onaylı sipariş depoya iletilir, depo toplayıp paketleyip
kargoya verdikçe sipariş durumu ve takip numarası panele yazılır; depo stoğu isteğe bağlı olarak ürün stoğuna işlenir.

Oplog belgeleri (developer.oplog.one): üç başlık her istekte gider (X-Tenant-Id, Authorization: Bearer <StaticToken>), uçlar /openapi/v1/...
Canlı ve deneme adresleri: api.oplog.one, api.staging.oplog.one.
Gerçek hesapla denenmedi: sahte HTTP ile sınanmıştır. HepsiLojistik'in uç noktaları doğrulanamadığı için yalnız kataloğa girer (entegrasyon.py).
"""
import logging
import re
from datetime import datetime, timezone

import shop_sync

log = logging.getLogger("depo")

LIVE = {"oplog": "Oplog"}
BASE = {"canli": "https://api.oplog.one", "staging": "https://api.staging.oplog.one"}
HOOK = {"set": None}                      # shop.py kaydı: (sipariş_id, {status, tracking_no, carrier}) -> sipariş yazar (stok iadesi ve müşteri bildirimleri dahil)
MAX_DENEME = 3
SON = {"Delivered", "Cancelled"}
# Oplog durumu -> mağaza sipariş durumu. Created: depo aldı, mağazada değişiklik yok.
DURUM = {"Picked": "hazirlaniyor", "Packed": "hazirlaniyor", "ReadyToBeShipped": "hazirlaniyor", "Shipped": "kargoda",
         "Delivered": "teslim_edildi", "Cancelled": "iptal"}
SIRA = ["odeme_bekliyor", "odeme_bildirildi", "onaylandi", "hazirlaniyor", "kargoda", "teslim_edildi"]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _f(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def connected(mk: str, c: dict) -> bool:
    return mk == "oplog" and bool(str(c.get("tenant_id") or "").strip() and str(c.get("token") or "").strip())


def base(c: dict) -> str:
    return BASE["staging"] if str(c.get("ortam") or "").strip().lower() in ("staging", "test", "deneme") else BASE["canli"]


def headers(c: dict) -> dict:
    return {"X-Tenant-Id": str(c["tenant_id"]).strip(), "Authorization": "Bearer " + str(c["token"]).strip(), "Content-Type": "application/json"}


def phone(v) -> str:
    """Oplog telefonun ülke koduyla başlamasını ister."""
    d = re.sub(r"\D", "", str(v or ""))
    if not d:
        return ""
    if d.startswith("00"):
        d = d[2:]
    if d.startswith("0") and len(d) == 11:
        d = "90" + d[1:]
    elif len(d) == 10:
        d = "90" + d
    return "+" + d


def referans(order_no: str) -> str:
    """En fazla 30 karakter, alt çizgi yok, benzersiz."""
    return re.sub(r"[^A-Za-z0-9\-]", "-", str(order_no or "")).strip("-")[:30]


def ad_soyad(name: str):
    p = str(name or "").strip().split()
    if not p:
        return "Müşteri", "-"
    return " ".join(p[:-1]) or p[0], (p[-1] if len(p) > 1 else "-")


# ---------------------------------------------------------------- gövde kurucular
def urun_govde(p: dict, sku: str) -> dict:
    """Oplog ürünü: yalnız belgelenen alanlar (ek alan kabul edilmez)."""
    barkod = str(p.get("barcode") or "").strip() or sku
    d = {"sku": sku, "name": str(p.get("name") or sku)[:200], "barcodes": [barkod], "type": "Product", "currency": "TRY"}
    if _f(p.get("price")) > 0:
        d["price"] = round(_f(p.get("price")), 2)
    if _f(p.get("kdv")) > 0:
        d["taxRatio"] = _f(p.get("kdv"))
    img = (p.get("images") or [""])[0]
    if isinstance(img, str) and img.startswith("https://"):
        d["imageUrl"] = img
    return d


def siparis_govde(o: dict, c: dict) -> tuple:
    """(gövde, hata). Eksik zorunlu alan varsa hata metni döner; sipariş gönderilmez."""
    cu = o.get("customer") or {}
    email = str(cu.get("email") or "").strip() or str(c.get("varsayilan_eposta") or "").strip()
    if not email:
        return None, "Müşteri e-postası yok: ayarlardan 'e-posta yoksa kullanılacak adres' girin"
    tel = phone(cu.get("phone"))
    if not tel:
        return None, "Müşteri telefonu yok"
    if not (cu.get("city") and cu.get("address")):
        return None, "Teslimat adresi (il ve adres) eksik"
    ad, soyad = ad_soyad(cu.get("name"))
    ulke = str(c.get("ulke") or "").strip() or "Turkey"
    adres = {"addressFirstName": ad[:60], "addressLastName": soyad[:60], "addressOne": str(cu.get("address"))[:300], "city": str(cu.get("city"))[:60],
             "district": str(cu.get("district") or cu.get("city"))[:60], "country": ulke, "addressPhone": tel}
    kalem = []
    for it in o.get("items") or []:
        sku = str(it.get("sku") or "").strip()
        if not sku or int(_f(it.get("qty"))) < 1:
            return None, "Siparişte stok kodu (SKU) olmayan satır var"
        kalem.append({"amountInOrder": int(_f(it.get("qty"))), "sku": sku, "productSalePrice": round(_f(it.get("price")), 2), "currency": "TRY"})
    if not kalem:
        return None, "Siparişte ürün yok"
    pay = o.get("payment") or {}
    secenek = "Cash" if pay.get("status") == "kapida_tahsil" else "Paid"
    return {"referenceNumber": referans(o.get("order_no")), "salesChannel": str(c.get("kanal") or "onlinekaydet")[:60], "orderCreatedAt": _utc(o.get("created_at")),
            "customer": {"email": email, "firstName": ad[:60], "lastName": soyad[:60], "phone": tel},
            "shippingAddress": adres, "billingAddress": dict(adres), "lineItems": kalem,
            "payment": {"paymentOption": secenek, "totalPaymentAmount": round(_f(o.get("total")), 2), "currency": "TRY"},
            "cargo": {"cargoType": "RegularDelivery"}}, ""


def _utc(v) -> str:
    try:
        d = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    except (TypeError, ValueError):
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


# ---------------------------------------------------------------- Oplog uçları
async def _req(c: dict, method: str, yol: str, body=None):
    return await shop_sync.http(method, base(c) + "/openapi/v1" + yol, headers(c), body)


async def urun_gonder(c: dict, prods: list) -> tuple:
    """Ürünleri toplu ekle/güncelle (BulkUpsert): gövde ürün dizisidir."""
    if not prods:
        return 200, {}
    return await _req(c, "POST", "/Products/BulkUpsert", prods)


async def siparis_gonder(c: dict, govde: dict) -> tuple:
    return await _req(c, "POST", "/SalesOrders", govde)


async def siparis_getir(c: dict, ref: str) -> tuple:
    return await _req(c, "GET", "/SalesOrders/" + ref)


async def siparis_iptal(c: dict, ref: str) -> tuple:
    return await _req(c, "PUT", "/SalesOrders/" + ref + ":cancel")


async def stoklar(c: dict) -> tuple:
    """(satırlar, toplam). Sayfalama girdisi belgelenmediği için varsayılan ilk sayfa okunur; toplam, kalan olup olmadığını söyler."""
    code, data = await _req(c, "GET", "/Stocks")
    if code >= 300:
        raise RuntimeError(f"Oplog stok yanıtı {code}: {str(data)[:160]}")
    d = data if isinstance(data, dict) else {}
    return (d.get("items") or []), int(_f(d.get("dataSetCount"), len(d.get("items") or [])))


# ---------------------------------------------------------------- akış
async def _durum_doc(db) -> dict:
    return await db.sp_depo_state.find_one({"_id": "oplog"}, {"_id": 0}) or {}


async def _set_durum(db, **kw):
    await db.sp_depo_state.update_one({"_id": "oplog"}, {"$set": kw}, upsert=True)


async def baslangic(db, c: dict) -> str:
    """Bağlantı açıldığı an sayaç başlar: ondan ÖNCE verilmiş siparişler depoya gönderilmez."""
    st = await _durum_doc(db)
    if not st.get("since"):
        await _set_durum(db, since=_now())
        return _now()
    return st["since"]


async def siparisleri_gonder(db, c: dict) -> dict:
    since = await baslangic(db, c)
    gitti = hata = 0
    adaylar = await db.shop_orders.find({"external": {"$ne": True}, "status": "onaylandi", "fulfillment.oplog": {"$exists": False},
                                         "created_at": {"$gte": since}}, {"_id": 0}).sort("created_at", 1).to_list(50)
    for o in adaylar:
        deneme = int(((o.get("fulfillment") or {}).get("oplog_err") or {}).get("attempts") or 0)
        if deneme >= MAX_DENEME:
            continue
        govde, err = siparis_govde(o, c)
        code, data = 0, None
        if not err:
            urunler = []
            for it in o["items"]:
                p = await db.shop_products.find_one({"id": it.get("product_id")}, {"_id": 0, "name": 1, "barcode": 1, "price": 1, "kdv": 1, "images": 1}) or {"name": it.get("name")}
                urunler.append(urun_govde(p, str(it["sku"]).strip()))
            try:
                code, data = await urun_gonder(c, urunler)
                if code >= 300:
                    err = f"Oplog ürün yanıtı {code}: {str(data)[:160]}"
                else:
                    code, data = await siparis_gonder(c, govde)
                    if code >= 300:
                        err = f"Oplog sipariş yanıtı {code}: {str(data)[:160]}"
            except Exception as e:                                 # noqa: BLE001
                err = f"Bağlantı hatası: {str(e)[:120]}"
        if err:
            hata += 1
            deneme += 1
            await db.shop_orders.update_one({"id": o["id"]}, {"$set": {"fulfillment.oplog_err": {"error": err, "attempts": deneme, "at": _now()}}})
            if deneme >= MAX_DENEME:                               # bırakılır; sahibine bir kez haber verilir
                try:
                    import notify
                    await notify.notify_owner_t(db, f"Sipariş {o.get('order_no')} Oplog'a gönderilemedi: {err}", kind="shop_order")
                except Exception:                                  # noqa: BLE001
                    pass
            continue
        gitti += 1
        await db.shop_orders.update_one({"id": o["id"]}, {"$set": {"fulfillment.oplog": {"ref": govde["referenceNumber"], "state": "Created", "sent_at": _now()}},
                                                          "$unset": {"fulfillment.oplog_err": ""}, "$push": {"history": {"status": o["status"], "at": _now(), "by": "oplog", "note": "Depoya iletildi"}}})
    return {"sent": gitti, "failed": hata}


async def _yaz(db, o: dict, durum: str, takip: str, firma: str):
    hedef = DURUM.get(durum)
    payload = {}
    if hedef and hedef != o.get("status"):
        # geriye gitme: depo bildirimi mağazada ilerlemiş (ör. kargoda) bir siparişi geri almasın; iptal her zaman geçer
        if hedef == "iptal" or (hedef in SIRA and o.get("status") in SIRA and SIRA.index(hedef) > SIRA.index(o["status"])):
            payload["status"] = hedef
    if takip and takip != o.get("tracking_no"):
        payload["tracking_no"] = takip
    if firma and firma != o.get("carrier"):
        payload["carrier"] = firma
    if payload and HOOK["set"]:
        await HOOK["set"](o["id"], payload)
    elif payload:                                                  # kanca yoksa (test dışı) doğrudan yaz
        await db.shop_orders.update_one({"id": o["id"]}, {"$set": payload})


async def durumlari_cek(db, c: dict) -> dict:
    guncel = 0
    liste = await db.shop_orders.find({"fulfillment.oplog.ref": {"$exists": True}, "fulfillment.oplog.state": {"$nin": list(SON)}}, {"_id": 0}).to_list(100)
    for o in liste:
        ref = o["fulfillment"]["oplog"]["ref"]
        try:
            code, d = await siparis_getir(c, ref)
        except Exception as e:                                     # noqa: BLE001
            log.warning("Oplog durum (%s): %s", ref, e)
            continue
        if code >= 300 or not isinstance(d, dict):
            continue
        durum = str(d.get("state") or "")
        sh = d.get("shippingInfo") or {}
        takip = str(sh.get("shippingTrackingId") or "").strip()
        firma = str(sh.get("shippingCompany") or (d.get("cargo") or {}).get("requestedCargoCarrier") or "").strip()
        if durum and durum != o["fulfillment"]["oplog"].get("state"):
            await db.shop_orders.update_one({"id": o["id"]}, {"$set": {"fulfillment.oplog.state": durum, "fulfillment.oplog.at": _now()}})
            guncel += 1
        await _yaz(db, o, durum, takip, firma)
    return {"updated": guncel, "checked": len(liste)}


async def iptalleri_ilet(db, c: dict) -> int:
    """Mağazada iptal edilen sipariş depoda henüz sevk edilmediyse depoya da iptal edilir."""
    n = 0
    async for o in db.shop_orders.find({"status": "iptal", "fulfillment.oplog.ref": {"$exists": True}, "fulfillment.oplog.cancel_sent": {"$ne": True},
                                        "fulfillment.oplog.state": {"$nin": list(SON) + ["Shipped"]}}, {"_id": 0}):
        ref = o["fulfillment"]["oplog"]["ref"]
        try:
            code, _ = await siparis_iptal(c, ref)
        except Exception as e:                                     # noqa: BLE001
            log.warning("Oplog iptal (%s): %s", ref, e)
            continue
        if code < 300:
            n += 1
            await db.shop_orders.update_one({"id": o["id"]}, {"$set": {"fulfillment.oplog.cancel_sent": True, "fulfillment.oplog.state": "Cancelled"}})
    return n


async def stok_isle(db, c: dict) -> dict:
    """Ayar açıksa (stok_cek = 1) depodaki satılabilir stok ürün stoğuna yazılır. Depo stoğu tek doğrudur; yazılan ürünler diğer kanallara da yansır."""
    if str(c.get("stok_cek") or "").strip() not in ("1", "evet", "true"):
        return {"skipped": True}
    satirlar, toplam = await stoklar(c)
    degisen = []
    for r in satirlar:
        sku = str(r.get("sku") or "").strip()
        if not sku or r.get("availableStock") is None:
            continue
        qty = max(0, int(_f(r.get("availableStock"))))
        p = await db.shop_products.find_one({"variants": {"$elemMatch": {"sku": sku}}}, {"_id": 0, "id": 1, "variants": 1})
        if p:
            v = next(x for x in p["variants"] if x.get("sku") == sku)
            if int(v.get("stock") or 0) != qty:
                await db.shop_products.update_one({"id": p["id"], "variants.id": v["id"]}, {"$set": {"variants.$.stock": qty}})
                d = await db.shop_products.find_one({"id": p["id"]}, {"_id": 0, "variants": 1})
                await db.shop_products.update_one({"id": p["id"]}, {"$set": {"stock": sum(int(x.get("stock") or 0) for x in d["variants"] if x.get("active", True))}})
                degisen.append(p["id"])
            continue
        p = await db.shop_products.find_one({"sku": sku}, {"_id": 0, "id": 1, "stock": 1})
        if p and int(p.get("stock") or 0) != qty:
            await db.shop_products.update_one({"id": p["id"]}, {"$set": {"stock": qty}})
            degisen.append(p["id"])
    if degisen:
        await shop_sync._enqueue(db, list(dict.fromkeys(degisen)))        # diğer kanallara yansıt
    kalan = max(0, toplam - len(satirlar))
    await _set_durum(db, stock_at=_now(), stock_total=toplam, stock_read=len(satirlar), stock_partial=bool(kalan))
    return {"updated": len(set(degisen)), "read": len(satirlar), "remaining": kalan}


async def cevrim(db, mk: str = "oplog") -> dict:
    """Bir firma için tam tur: siparişleri gönder, durumları çek, iptalleri ilet, (ayar açıksa) stoğu işle."""
    c = await shop_sync.market_cfg(db, mk)
    if not connected(mk, c):
        return {"skipped": True}
    sonuc = {}
    try:
        sonuc["orders"] = await siparisleri_gonder(db, c)
        sonuc["states"] = await durumlari_cek(db, c)
        sonuc["cancels"] = await iptalleri_ilet(db, c)
        sonuc["stock"] = await stok_isle(db, c)
    except Exception as e:                                         # noqa: BLE001
        await _set_durum(db, last=_now(), error=str(e)[:200])
        raise
    await _set_durum(db, last=_now(), error="")
    return sonuc


async def tum_firma_tur(db) -> int:
    """markets_hub.pull_all içinden çağrılır; modül kapalıysa (flags) atlanır."""
    d = await db.app_settings.find_one({"_id": "sp_modules"}, {"_id": 0, "flags": 1}) or {}
    n = 0
    for mk in LIVE:
        if (d.get("flags") or {}).get(mk) is False:
            continue
        try:
            r = await cevrim(db, mk)
            n += 0 if r.get("skipped") else 1
        except Exception as e:                                     # noqa: BLE001
            log.warning("depo çevrimi %s: %s", mk, e)
    return n
