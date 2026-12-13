# -*- coding: utf-8 -*-
"""Pazaryeri ve yemek platformlarından çekilen siparişi müşteri panelinin Siparişler listesine (yp_orders) yazar.

Stok burada düşülmez: markets_hub.apply_market_order zaten tek havuzdan bir kez düşer.
Aynı sipariş ikinci kez gelirse yeni kayıt açılmaz, yalnızca durumu güncellenir.
"""
import uuid
from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
    TR = ZoneInfo("Europe/Istanbul")
except Exception:                                                  # noqa: BLE001
    TR = timezone(timedelta(hours=3))

ON = {"yemeksepeti": "YS", "trendyol_yemek": "TYY", "getir_yemek": "GY", "migros_yemek": "MY", "trendyol": "TY", "hepsiburada": "HB",
      "n11": "N11", "ciceksepeti": "CS", "pazarama": "PZ", "pttavm": "PTT", "etsy": "ET", "beymen": "BY", "shopify": "SH", "woocommerce": "WC", "ikas": "IK", "ozon": "OZ", "site": "SP"}
DURUM = {"onaylandi": "onaylandi", "hazirlaniyor": "hazirlaniyor", "kargoda": "kargoda", "teslim_edildi": "teslim", "iptal": "iptal"}


def _now():
    return datetime.now(TR).replace(tzinfo=None).isoformat(timespec="seconds")


async def yaz(db, mk, n, mapped, comm=None):
    """n: markets_hub.normalize çıktısı. Döner: True = yeni kayıt açıldı."""
    st = DURUM.get(mapped, "yeni")
    cur = await db.yp_orders.find_one({"channel": mk, "market_no": n["key"]}, {"_id": 0, "id": 1, "status": 1})
    if cur:
        if cur.get("status") != st:
            await db.yp_orders.update_one({"id": cur["id"]}, {"$set": {"status": st}, "$push": {"timeline": {"at": _now(), "by": mk, "state": st, "note": "platformdan güncellendi"}}})
            await kasaya_isle(db, cur["id"])
            if st == "iptal":
                await kasadan_geri(db, cur["id"], "platformda iptal/iade")
        return False
    items = []
    for ln in n["lines"]:
        pid, cost, vat = "", 0, 20.0
        if ln.get("barcode"):
            p = await db.yp_products.find_one({"$or": [{"barcode": ln["barcode"]}, {"sku": ln["barcode"]}]}, {"_id": 0, "id": 1, "cost": 1, "vat": 1})
            pid = (p or {}).get("id", "")
            try:                                           # kâr hesabı için ürün kartındaki alış maliyeti ve KDV oranı
                cost = float((p or {}).get("cost") or 0)
                vat = float((p or {}).get("vat") or 20.0)
            except (TypeError, ValueError):
                cost, vat = 0, 20.0
        items.append({"product": pid, "name": ln["name"], "sku": ln["barcode"], "qty": ln["quantity"], "price": ln["price"], "discount": 0, "cost": cost, "vat": vat})
    cu = n["customer"]
    cnt = await db.yp_orders.count_documents({})
    at = (n["created"].astimezone(TR).replace(tzinfo=None).isoformat(timespec="seconds") if n.get("created") else _now())
    o = {"id": uuid.uuid4().hex[:12], "no": ("%s-%s" % (ON.get(mk, mk[:3].upper()), n["key"]))[:30], "channel": mk, "at": at, "seq": cnt + 1, "status": st,
         "customer": {"name": cu.get("name") or "Platform müşterisi", "phone": "".join(c for c in cu.get("phone", "") if c.isdigit())[-11:], "email": cu.get("email", ""),
                      "city": cu.get("city", ""), "district": cu.get("district", ""), "address": cu.get("address", ""), "group": "", "tckn": "", "note": ""},
         "items": items, "subtotal": n["total"], "discount": 0, "camps": [], "coupon": "", "ship_fee": 0, "ship_cost": 0, "free_ship": False, "gifts": [],
         "total": n["total"], "payment": "pazaryeri", "paid": True, "market_no": n["key"],
         "cargo": {"firm": "", "code": "", "barcode": "", "label": ""}, "invoice": {"no": "", "uuid": "", "state": ""}, "note": "",
         "external": True, "timeline": [{"at": _now(), "by": mk, "state": st, "note": "platformdan alındı"}]}
    if comm is not None:
        o["comm"] = comm
    await db.yp_orders.insert_one(o)
    await kasaya_isle(db, o["id"])
    return True


KASA_YONT = {"nakit": "Nakit", "kart": "Kart", "havale": "Havale", "kapida_nakit": "Nakit", "kapida_kart": "Kart"}


async def kasaya_isle(db, oid):
    """Teslim edilen siparişin tahsilatı kasaya, komisyon ve kargo gideri çıkış olarak işlenir. Aynı sipariş bir kez."""
    o = await db.yp_orders.find_one({"id": oid}, {"_id": 0})
    if not o or o.get("status") != "teslim":
        return False
    if await db.yp_cash.find_one({"ref": oid, "kind": "siparis"}, {"_id": 1}):
        return False
    try:
        tot = float(o.get("total") or 0)
    except (TypeError, ValueError):
        tot = 0
    if tot <= 0:
        return False
    # aynı anda gelen iki "teslim" isteği kasaya iki kez yazmasın: siparişi atomik olarak işaretle
    cl = await db.yp_orders.update_one({"id": oid, "kasa_islendi": {"$ne": True}}, {"$set": {"kasa_islendi": True}})
    if not cl.modified_count:
        return False
    at = _now()[:16]
    mt = KASA_YONT.get(o.get("payment"), "Havale")
    no = o.get("no", "")
    rows = [{"type": "in", "amount": round(tot, 2), "method": mt, "desc": "Sipariş %s tahsilat" % no}]
    try:
        kom = round(tot * float(o.get("comm") or 0) / 100.0, 2)
    except (TypeError, ValueError):
        kom = 0
    if kom > 0:
        rows.append({"type": "out", "amount": kom, "method": "Havale", "desc": "Sipariş %s pazaryeri komisyonu" % no})
    try:
        kg = round(float(o.get("ship_cost") or 0), 2)
    except (TypeError, ValueError):
        kg = 0
    if kg > 0:
        rows.append({"type": "out", "amount": kg, "method": "Havale", "desc": "Sipariş %s kargo gideri" % no})
    for r in rows:
        await db.yp_cash.insert_one({"id": uuid.uuid4().hex[:12], "at": at, "kind": "siparis", "ref": oid, "ref_no": no, "staff_id": "", "by": "sistem", **r})
    return True


async def kasadan_geri(db, ref, sebep="iptal", kind="siparis", tutar=None, method=None, anahtar=""):
    """Kasaya işlenmiş bir satış iptal ya da iade edildiğinde ters kayıt (çıkış) yazar. Aynı satış için bir kez.

    tutar verilmezse o satıştan kasaya giren net tutar (giriş - çıkış) geri alınır; kısmi iadede tutar verilir.
    """
    rows = await db.yp_cash.find({"ref": ref, "kind": kind}, {"_id": 0}).to_list(50)
    if not rows:
        return False
    iade_kind = kind + "_iade"
    if tutar is None and await db.yp_cash.find_one({"ref": ref, "kind": iade_kind}, {"_id": 1}):
        return False
    if anahtar and await db.yp_cash.find_one({"iade_key": anahtar}, {"_id": 1}):
        return False
    net = 0.0
    for r in rows:
        try:
            a = float(r.get("amount") or 0)
        except (TypeError, ValueError):
            a = 0
        net += -a if r.get("type") == "out" else a
    try:
        amt = round(float(tutar), 2) if tutar is not None else round(net, 2)
    except (TypeError, ValueError):
        amt = 0
    if amt <= 0:
        return False
    ilk = next((r for r in rows if r.get("type") != "out"), rows[0])
    no = ilk.get("ref_no", "")
    await db.yp_cash.insert_one({"id": uuid.uuid4().hex[:12], "at": _now()[:16], "kind": iade_kind, "ref": ref, "ref_no": no, "staff_id": "",
                                 "by": "sistem", "type": "out", "amount": amt, "method": method or ilk.get("method") or "Havale",
                                 "desc": "%s %s (%s)" % ("Satış" if kind != "siparis" else "Sipariş", no, sebep), "iade_key": anahtar})
    return True


async def eticaret_kasa(db, o, yeni):
    """Site mağazası (shop_orders) siparişi teslim edilince tahsilatı kasaya işler; iptal edilirse geri alır."""
    oid = o.get("id")
    if not oid:
        return False
    if yeni == "teslim_edildi":
        if await db.yp_cash.find_one({"ref": oid, "kind": "eticaret"}, {"_id": 1}):
            return False
        try:
            tot = round(float(o.get("total") or 0), 2)
        except (TypeError, ValueError):
            tot = 0
        if tot <= 0:
            return False
        pm = (o.get("payment") or {})
        if pm.get("method") == "cari":                                 # cari hesaba yazılan satış kasaya girmez
            return False
        met = {"kapida_nakit": "Nakit", "nakit": "Nakit", "kapida_kart": "Kart", "kart": "Kart", "kredi_karti": "Kart", "iyzico": "Kart",
               "paytr": "Kart", "stripe": "Kart"}.get(pm.get("method"), "Havale")
        no = o.get("order_no") or o.get("no") or oid[:8]
        await db.yp_cash.insert_one({"id": uuid.uuid4().hex[:12], "at": _now()[:16], "kind": "eticaret", "ref": oid, "ref_no": str(no), "staff_id": "",
                                     "by": "sistem", "type": "in", "amount": tot, "method": met, "desc": "Site siparişi %s tahsilat" % no})
        return True
    if yeni == "iptal":
        return await kasadan_geri(db, oid, "iptal", kind="eticaret")
    return False
