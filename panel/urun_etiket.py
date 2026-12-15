# -*- coding: utf-8 -*-
"""Ürün etiketleri: ürün görselinin üstünde görünen kısa etiketler (Fırsat, Yeni, İndirimli, Çok satan…).

Etiketler panelde "Pazarlama › Ürün etiketleri" ekranından yönetilir. İki tür vardır:
- elle: firma ürün kaydında etiketi seçer (ör. Fırsat, Yerli üretim).
- kendiliğinden: kurala göre görünür; yeni (son N günde eklenen), indirim (indirimli fiyatı olan, yüzdesiyle),
  son (stokta az kalan), kargo (ücretsiz kargolu), cok (en az N satılan).

Bir üründe en fazla 3 etiket görünür; sıra, listedeki sıradır. Ürünün eski tek satırlık "badge" yazısı da
elle seçilmiş bir etiket gibi en başta gösterilir. Hesap tek yerde (hesap) yapılır; mağaza listesi, ürün sayfası,
tema vitrinleri ve bölüm motoru aynı sonucu kullanır.
"""
import asyncio
import re
import time
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException

import tenant

TURLER = ("elle", "yeni", "indirim", "son", "kargo", "cok")
DEF = [
    {"id": "firsat", "ad": "Fırsat", "renk": "#f27a1a", "tur": "elle", "on": True, "deger": 0},
    {"id": "yeni", "ad": "Yeni", "renk": "#00265b", "tur": "yeni", "on": True, "deger": 30},
    {"id": "indirim", "ad": "İndirimli", "renk": "#d6312b", "tur": "indirim", "on": True, "deger": 0},
    {"id": "cok", "ad": "Çok satan", "renk": "#1f7a4d", "tur": "cok", "on": True, "deger": 20},
    {"id": "son", "ad": "Son adetler", "renk": "#6b3fa0", "tur": "son", "on": True, "deger": 5},
    {"id": "kargo", "ad": "Kargo bedava", "renk": "#0b6aa8", "tur": "kargo", "on": False, "deger": 0},
    {"id": "yerli", "ad": "Yerli üretim", "renk": "#8a5a00", "tur": "elle", "on": True, "deger": 0},
]
EN_FAZLA = 3
_RENK = re.compile(r"^#[0-9a-fA-F]{6}$")
_CACHE = {}                 # firma -> (zaman, liste)
_TTL = 30.0
_DB = None


def _t(v, n):
    return " ".join(str(v or "").split())[:n]


def temizle(liste):
    out, ids = [], set()
    for x in (liste or [])[:20]:
        if not isinstance(x, dict):
            continue
        ad = _t(x.get("ad"), 22)
        if not ad:
            continue
        tur = x.get("tur") if x.get("tur") in TURLER else "elle"
        i = re.sub(r"[^a-z0-9_-]", "", str(x.get("id") or "").lower())[:20] or uuid.uuid4().hex[:6]
        if i in ids:
            i = uuid.uuid4().hex[:6]
        ids.add(i)
        renk = str(x.get("renk") or "")
        try:
            deger = int(float(x.get("deger") or 0))
        except (TypeError, ValueError):
            deger = 0
        out.append({"id": i, "ad": ad, "renk": renk if _RENK.match(renk) else "#00265b", "tur": tur,
                    "on": x.get("on") is not False, "deger": max(0, min(deger, 100000))})
    if not out:
        raise HTTPException(422, "En az bir etiket bırakın")
    return out


async def oku(db):
    d = await db.app_settings.find_one({"_id": "urun_etiket"}, {"_id": 0}) or {}
    liste = d.get("liste")
    return liste if isinstance(liste, list) and liste else [dict(x) for x in DEF]


async def isit(db=None):
    db = db or _DB
    if db is None:
        return
    try:
        _CACHE[tenant.current() or ""] = (time.time(), await oku(db))
    except Exception:                                              # noqa: BLE001
        pass


def liste():
    """Bu firmanın etiket listesi (önbellekten). Eskiyse arka planda tazelenir."""
    k = tenant.current() or ""
    c = _CACHE.get(k)
    if not c or time.time() - c[0] > _TTL:
        try:
            asyncio.get_running_loop().create_task(isit())
        except RuntimeError:
            pass
    return c[1] if c else DEF


def _f(v):
    try:
        return float(v or 0)
    except (TypeError, ValueError):
        return 0.0


def _gun(s):
    try:
        d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - d).days
    except Exception:                                              # noqa: BLE001
        return 10 ** 6


def hesap(p, lst=None):
    """Ürüne göre görünecek etiketler: [[ad, renk], ...] (en fazla 3).

    p mağaza belgesi (price/old_price/stock/free_ship/sold) ya da panel ürünüdür (price/sale_price/ship.ucretsiz)."""
    lst = lst if lst is not None else liste()
    secili = set(p.get("etiketler") or [])
    fiyat, eski = _f(p.get("price")), _f(p.get("old_price"))
    sat = _f(p.get("sale_price"))
    if sat and 0 < sat < fiyat:                     # panel ürünü
        eski, fiyat = fiyat, sat
    oran = round((1 - fiyat / eski) * 100) if eski > fiyat > 0 else 0
    takip = p.get("track_stock", True) is not False
    stok = _f(p.get("stock"))
    kargo = bool(p.get("free_ship") or (p.get("ship") or {}).get("ucretsiz"))
    out = []
    b = _t(p.get("badge"), 24)
    if b:
        out.append([b, "#00265b"])
    for e in lst:
        if len(out) >= EN_FAZLA:
            break
        if not e.get("on", True):
            continue
        tur, d = e.get("tur"), int(e.get("deger") or 0)
        g = False
        if tur == "elle":
            g = e.get("id") in secili
        elif tur == "yeni":
            g = _gun(p.get("created_at")) <= (d or 30)
        elif tur == "indirim":
            g = oran > 0
        elif tur == "son":
            g = takip and 0 < stok <= (d or 5)
        elif tur == "kargo":
            g = kargo
        elif tur == "cok":
            g = _f(p.get("sold")) >= (d or 20)
        if g:
            ad = e["ad"] + (" %%%d" % oran if tur == "indirim" else "")
            if not any(x[0].lower() == ad.lower() for x in out):
                out.append([ad, e.get("renk") or "#00265b"])
    return out


def register(api_router, db, deps):
    global _DB
    _DB = db
    adm = deps["require_admin"]

    @api_router.get("/yp/rozetler")
    async def rozet_get(_: dict = Depends(adm)):
        lst = await oku(db)
        say = {}
        for e in lst:
            if e["tur"] == "elle":
                say[e["id"]] = await db.yp_products.count_documents({"etiketler": e["id"]})
        return {"liste": lst, "elle_sayi": say, "turler": list(TURLER), "en_fazla": EN_FAZLA}

    @api_router.put("/yp/rozetler")
    async def rozet_put(payload: dict, _: dict = Depends(adm)):
        lst = temizle(payload.get("liste"))
        await db.app_settings.update_one({"_id": "urun_etiket"}, {"$set": {"liste": lst}}, upsert=True)
        _CACHE[tenant.current() or ""] = (time.time(), lst)
        return {"ok": True, "liste": lst}

    @api_router.post("/yp/rozetler/ver")
    async def rozet_ver(payload: dict, _: dict = Depends(adm)):
        """Seçili ürünlere elle etiket ekler ya da çıkarır (toplu işlem)."""
        eid = str(payload.get("id") or "")
        ids = [str(i) for i in (payload.get("ids") or [])][:500]
        if not eid or not ids:
            raise HTTPException(422, "Etiket ve ürün seçin")
        if eid not in {e["id"] for e in await oku(db) if e["tur"] == "elle"}:
            raise HTTPException(422, "Bu etiket elle verilemez; kendiliğinden görünür")
        op = "$pull" if payload.get("kaldir") else "$addToSet"
        r = await db.yp_products.update_many({"id": {"$in": ids}}, {op: {"etiketler": eid}})
        try:
            import urun_ayna
            for i in ids:
                await urun_ayna.ayna(db, i)
        except Exception:                                          # noqa: BLE001
            pass
        return {"ok": True, "n": r.modified_count}
