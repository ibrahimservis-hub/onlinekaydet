# -*- coding: utf-8 -*-
"""Kargo aracı bağlantıları: Navlungo (iç piyasa, domestic-docs.navlungo.com, v2.1).

Onaylanan mağaza siparişi için gönderi açılır; takip numarası ve takip bağlantısı siparişe yazılır, taşıyıcı durumu sipariş durumuna döner,
mağazada iptal edilen sipariş için gönderi iptal edilir. Depoya (Oplog) giden siparişlere dokunmaz: onların kargosunu depo yönetir.

Belgeler: token POST {taban}/auth/api (8 saat), gönderi POST post/create, durum GET post/check/{no|referans}, iptal POST post/cancel.
Gerçek hesapla denenmedi: sahte HTTP ile sınanmıştır.
"""
import logging
import re
import time
from datetime import datetime, timezone

import shop_sync
import depo_hub

log = logging.getLogger("kargo")

LIVE = {"navlungo": "Navlungo"}
BASE = {"canli": "https://domestic-api.navlungo.com/v2.1", "test": "https://domestic-api-qa.navlungo.com/v2.1"}
_TOK = {}                                  # (kullanıcı, ortam) -> (bitiş, token)
# Navlungo durum kodu -> mağaza sipariş durumu (belge: 16 alındı, 17 yolda, 4 dağıtımda, 2 teslim edildi)
DURUM = {16: "kargoda", 17: "kargoda", 18: "kargoda", 3: "kargoda", 4: "kargoda", 5: "kargoda", 6: "kargoda", 2: "teslim_edildi"}
SON = {2, 9, 10, 21}                       # teslim edildi, iade edildi, iptal, depoya döndü: yoklama biter
MAX_DENEME = 3


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def connected(mk: str, c: dict) -> bool:
    return mk == "navlungo" and all(str(c.get(k) or "").strip() for k in ("user", "pass", "carrier_id", "adres_id"))


def base(c: dict) -> str:
    return BASE["test"] if str(c.get("ortam") or "").strip().lower() in ("test", "staging", "deneme", "qa") else BASE["canli"]


async def token(c: dict) -> str:
    anahtar = (str(c["user"]), base(c))
    t = _TOK.get(anahtar)
    if t and t[0] > time.time():
        return t[1]
    code, d = await shop_sync.http("POST", base(c) + "/auth/api", {"Content-Type": "application/json"}, {"username": str(c["user"]).strip(), "password": str(c["pass"]).strip()})
    tk = ((d or {}).get("data") or {}).get("access_token") if isinstance(d, dict) else None
    if code >= 300 or not tk:
        raise RuntimeError(f"Navlungo oturum açılamadı ({code}): {str((d or {}).get('error') or (d or {}).get('message') or d)[:140]}")
    _TOK[anahtar] = (time.time() + 7 * 3600, tk)          # belge: 8 saat; bir saat pay
    return tk


async def _req(c: dict, method: str, yol: str, body=None):
    h = {"Authorization": "Bearer " + await token(c), "Content-Type": "application/json", "X-localization": "tr"}
    code, d = await shop_sync.http(method, base(c) + "/" + yol, h, body)
    if code == 401:                                        # süresi dolmuş olabilir: bir kez yenile
        _TOK.pop((str(c["user"]), base(c)), None)
        h["Authorization"] = "Bearer " + await token(c)
        code, d = await shop_sync.http(method, base(c) + "/" + yol, h, body)
    return code, d


def referans(order_no: str) -> str:
    return re.sub(r"[^A-Za-z0-9\-]", "-", str(order_no or "")).strip("-")[:40]


def govde(o: dict, c: dict) -> tuple:
    cu = o.get("customer") or {}
    tel = depo_hub.phone(cu.get("phone"))
    if not tel:
        return None, "Müşteri telefonu yok"
    if not (cu.get("city") and cu.get("district") and cu.get("address")):
        return None, "Teslimat adresi (il, ilçe, adres) eksik"
    kapida = (o.get("payment") or {}).get("status") == "kapida_tahsil"
    try:
        desi = float(str(c.get("desi") or "1").replace(",", "."))
    except ValueError:
        desi = 1.0
    post = {"reference_id": referans(o.get("order_no")), "carrier_id": int(str(c["carrier_id"]).strip()), "post_type": 1 if str(c.get("tur") or "").strip() == "1" else 2,
            "cod_payment_type": 1 if kapida else "", "sender": {"addressId": int(str(c["adres_id"]).strip())},
            "recipient": {"name": str(cu.get("name") or "Müşteri")[:80], "phone": tel, "address": str(cu["address"])[:300], "country": str(c.get("ulke") or "Türkiye"),
                          "city": str(cu["city"])[:60], "district": str(cu["district"])[:60]},
            "post": {"desi": max(desi, 1.0), "package_count": 1, "note": ("Sipariş " + str(o.get("order_no")))[:100]}}
    if cu.get("email"):
        post["recipient"]["email"] = str(cu["email"])[:120]
    if kapida:
        post["post"]["price"] = round(float(o.get("total") or 0), 2)
    return {"platform": "OnlineKaydet", "posts": [post]}, ""


async def _durum(db) -> dict:
    return await db.sp_depo_state.find_one({"_id": "navlungo"}, {"_id": 0}) or {}


async def _set(db, **kw):
    await db.sp_depo_state.update_one({"_id": "navlungo"}, {"$set": kw}, upsert=True)


async def gonderi_ac(db, c: dict) -> dict:
    st = await _durum(db)
    if not st.get("since"):                                # bağlantıdan önceki siparişler dokunulmaz
        st["since"] = _now()
        await _set(db, since=st["since"])
    ac = hata = 0
    q = {"external": {"$ne": True}, "status": {"$in": ["onaylandi", "hazirlaniyor"]}, "fulfillment.navlungo": {"$exists": False}, "fulfillment.oplog": {"$exists": False},
         "created_at": {"$gte": st["since"]}}
    for o in await db.shop_orders.find(q, {"_id": 0}).sort("created_at", 1).to_list(50):
        deneme = int(((o.get("fulfillment") or {}).get("navlungo_err") or {}).get("attempts") or 0)
        if deneme >= MAX_DENEME:
            continue
        b, err = govde(o, c)
        res = None
        if not err:
            try:
                code, d = await _req(c, "POST", "post/create", b)
                if code < 300 and isinstance(d, dict):
                    res = d.get("data") if isinstance(d.get("data"), dict) else d
                elif code == 422 and "reference" in str(d).lower():          # aynı referansla açılmış: mevcut gönderiyi bul
                    code2, d2 = await _req(c, "GET", "post/check/" + b["posts"][0]["reference_id"])
                    res = (d2 or {}).get("data") if code2 < 300 and isinstance(d2, dict) else None
                    err = "" if res else f"Navlungo yanıtı {code}: {str(d)[:140]}"
                else:
                    err = f"Navlungo yanıtı {code}: {str(d)[:140]}"
            except Exception as e:                           # noqa: BLE001
                err = f"Bağlantı hatası: {str(e)[:120]}"
        if err or not res:
            hata += 1
            deneme += 1
            await db.shop_orders.update_one({"id": o["id"]}, {"$set": {"fulfillment.navlungo_err": {"error": err or "Yanıt boş", "attempts": deneme, "at": _now()}}})
            if deneme >= MAX_DENEME:
                try:
                    import notify
                    await notify.notify_owner_t(db, f"Sipariş {o.get('order_no')} için Navlungo gönderisi açılamadı: {err}", kind="shop_order")
                except Exception:                            # noqa: BLE001
                    pass
            continue
        pn = str(res.get("post_number") or "").strip()
        if not pn:                                           # numarasız yanıt kabul edilmez: takip yazılamaz
            hata += 1
            await db.shop_orders.update_one({"id": o["id"]}, {"$set": {"fulfillment.navlungo_err": {"error": "Yanıtta gönderi numarası yok", "attempts": MAX_DENEME, "at": _now()}}})
            continue
        ac += 1
        await db.shop_orders.update_one({"id": o["id"]}, {"$set": {"fulfillment.navlungo": {"post_number": pn, "tracking_url": res.get("tracking_url") or "", "barcode_url": res.get("barcode_url") or "",
                                                                                                   "state": 0, "sent_at": _now()}},
                                                          "$unset": {"fulfillment.navlungo_err": ""}})
        await _yaz(db, o, None, pn, "Navlungo")
    return {"created": ac, "failed": hata}


async def _yaz(db, o: dict, hedef, takip: str, firma: str):
    payload = {}
    if hedef and hedef != o.get("status") and depo_hub.SIRA.index(hedef) > depo_hub.SIRA.index(o["status"] if o.get("status") in depo_hub.SIRA else "onaylandi"):
        payload["status"] = hedef
    if takip and takip != o.get("tracking_no"):
        payload["tracking_no"] = takip
    if firma and firma != o.get("carrier"):
        payload["carrier"] = firma
    if payload and depo_hub.HOOK["set"]:
        await depo_hub.HOOK["set"](o["id"], payload)
    elif payload:
        await db.shop_orders.update_one({"id": o["id"]}, {"$set": payload})


async def durumlari_cek(db, c: dict) -> dict:
    n = 0
    liste = await db.shop_orders.find({"fulfillment.navlungo.post_number": {"$exists": True}, "fulfillment.navlungo.state": {"$nin": list(SON)}, "status": {"$ne": "iptal"}}, {"_id": 0}).to_list(100)
    for o in liste:
        f = o["fulfillment"]["navlungo"]
        try:
            code, d = await _req(c, "GET", "post/check/" + f["post_number"])
        except Exception as e:                               # noqa: BLE001
            log.warning("Navlungo durum (%s): %s", f["post_number"], e)
            continue
        dd = (d or {}).get("data") if code < 300 and isinstance(d, dict) else None
        if not dd:
            continue
        kod = int(((dd.get("status") or {}).get("status_code")) or 0)
        takip = str(dd.get("carrier_tracking_code") or "").strip() or f["post_number"]
        if kod and kod != f.get("state"):
            n += 1
            await db.shop_orders.update_one({"id": o["id"]}, {"$set": {"fulfillment.navlungo.state": kod, "fulfillment.navlungo.at": _now(),
                                                                       "fulfillment.navlungo.carrier_tracking_url": dd.get("carrier_tracking_url") or ""}})
        await _yaz(db, o, DURUM.get(kod), takip, "Navlungo")
    return {"updated": n, "checked": len(liste)}


async def iptalleri_ilet(db, c: dict) -> int:
    n = 0
    async for o in db.shop_orders.find({"status": "iptal", "fulfillment.navlungo.post_number": {"$exists": True}, "fulfillment.navlungo.cancel_sent": {"$ne": True},
                                        "fulfillment.navlungo.state": {"$nin": list(SON)}}, {"_id": 0}):
        pn = o["fulfillment"]["navlungo"]["post_number"]
        try:
            code, _ = await _req(c, "POST", "post/cancel", {"post_number": pn})
        except Exception as e:                               # noqa: BLE001
            log.warning("Navlungo iptal (%s): %s", pn, e)
            continue
        if code < 300:
            n += 1
            await db.shop_orders.update_one({"id": o["id"]}, {"$set": {"fulfillment.navlungo.cancel_sent": True, "fulfillment.navlungo.state": 10}})
    return n


async def cevrim(db, mk: str = "navlungo") -> dict:
    c = await shop_sync.market_cfg(db, mk)
    if not connected(mk, c):
        return {"skipped": True}
    try:
        r = {"shipments": await gonderi_ac(db, c), "states": await durumlari_cek(db, c), "cancels": await iptalleri_ilet(db, c)}
    except Exception as e:                                   # noqa: BLE001
        await _set(db, last=_now(), error=str(e)[:200])
        raise
    await _set(db, last=_now(), error="")
    return r


async def tum_firma_tur(db) -> int:
    d = await db.app_settings.find_one({"_id": "sp_modules"}, {"_id": 0, "flags": 1}) or {}
    n = 0
    for mk in LIVE:
        if (d.get("flags") or {}).get(mk) is False:
            continue
        try:
            r = await cevrim(db, mk)
            n += 0 if r.get("skipped") else 1
        except Exception as e:                               # noqa: BLE001
            log.warning("kargo çevrimi %s: %s", mk, e)
    return n
