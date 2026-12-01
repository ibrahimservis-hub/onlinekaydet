# -*- coding: utf-8 -*-
"""Özel günler: millî bayramlarda logonun yanında dalgalanan bayrak, 10 Kasım ve millî yasta gri logo + siyah fular.

Tek kaynak: /api/public/ozel-gun bugünün (Türkiye saati) görünümünü verir; /api/public/ozelgun.js her yerde
(onlinekaydet.com, müşteri paneli, müşteri siteleri) aynı süslemeyi uygular.
Ayarlar ana veritabanında app_settings {_id: "ozel_gun"}: günler tek tek açılıp kapanır, millî yas elle açılır
(bitiş günü gelince kendiliğinden kapanır), kapsam (platform sitesi / panel / müşteri siteleri) seçilir.
Firma kendi sitesinde süslemeyi kapatabilir (firms.ozelgun_kapali).
Görseller: Microsoft Fluent Emoji 3D (MIT lisansı) — Türk bayrağı, balon, kurdele (kurdele siyaha çevrildi).
"""
import os
import re
import time
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, Request
from fastapi.responses import FileResponse, Response

import tenant

TR = timezone(timedelta(hours=3))
HERE = os.path.dirname(os.path.abspath(__file__))
VARLIK = os.path.join(HERE, "ozelgun")

# anahtar, ay, gün, tür, başlangıç yılı (yıl sayısı için) ya da None, üst yazı (yıl yoksa), alt yazı, ek süs
GUNLER = [
    ("23nisan", 4, 23, "bayram", 1920, "", "Ulusal Egemenlik ve Çocuk Bayramı kutlu olsun", "balon"),
    ("19mayis", 5, 19, "bayram", 1919, "", "Atatürk'ü Anma, Gençlik ve Spor Bayramı kutlu olsun", ""),
    ("15temmuz", 7, 15, "bayram", None, "15 Temmuz", "Demokrasi ve Millî Birlik Günü", ""),
    ("30agustos", 8, 30, "bayram", 1922, "", "Zafer Bayramımız kutlu olsun", ""),
    ("29ekim", 10, 29, "bayram", 1923, "", "Cumhuriyet Bayramımız kutlu olsun", ""),
    ("10kasim", 11, 10, "yas", None, "10 Kasım 1938", "Saygı, minnet ve özlemle anıyoruz", ""),
]
ADLAR = {"23nisan": "23 Nisan", "19mayis": "19 Mayıs", "15temmuz": "15 Temmuz", "30agustos": "30 Ağustos",
         "29ekim": "29 Ekim", "10kasim": "10 Kasım"}
VARSAYILAN = {"gunler": {k[0]: True for k in GUNLER},
              "kapsam": {"site": True, "panel": True, "musteri": True},
              "yas": {"acik": False, "ust": "Başımız sağ olsun", "alt": "", "bitis": ""}}
_CACHE = {}


def bugun():
    return datetime.now(TR).date()


async def ayar(db):
    d = await db.main().app_settings.find_one({"_id": "ozel_gun"}, {"_id": 0}) or {}
    out = {k: dict(v) for k, v in VARSAYILAN.items()}
    for k in out:
        out[k].update(d.get(k) or {})
    return out


def gorunum(key, gun=None):
    g = next((x for x in GUNLER if x[0] == key), None)
    if not g:
        return None
    gun = gun or bugun()
    ust = g[5] or ("%d. yıl" % (gun.year - g[4]))
    return {"anahtar": key, "tip": g[3], "ust": ust, "alt": g[6], "ek": g[7]}


def yas_acik(y, gun):
    if not y.get("acik"):
        return False
    b = str(y.get("bitis") or "")
    return not b or b >= gun.isoformat()


def aktif(a, gun=None):
    gun = gun or bugun()
    y = a["yas"]
    if yas_acik(y, gun):
        return {"anahtar": "yas", "tip": "yas", "ust": (y.get("ust") or "Başımız sağ olsun")[:60], "alt": (y.get("alt") or "")[:90], "ek": ""}
    for g in GUNLER:
        if g[1] == gun.month and g[2] == gun.day and a["gunler"].get(g[0], True):
            return gorunum(g[0], gun)
    return None


def _host(request):
    h = (request.headers.get("x-forwarded-host") or request.headers.get("host") or "").split(",")[0].strip().lower()
    h = h.split(":")[0]
    return h[4:] if h.startswith("www.") else h


def register(api_router, db, deps):
    require_admin = deps["require_admin"]
    cur = deps["get_current_user"]

    @api_router.get("/public/ozel-gun")
    async def p_durum(request: Request, k: str = "site", onizle: str = ""):
        k = k if k in ("site", "panel", "musteri") else "site"
        if onizle:                                             # ?ozelgun=29ekim ile önizleme (herkese açık, zararsız)
            if onizle == "yas":
                return {"aktif": {"anahtar": "yas", "tip": "yas", "ust": "Başımız sağ olsun", "alt": "", "ek": ""}}
            return {"aktif": gorunum(onizle)}
        host = _host(request) if k == "musteri" else ""
        ck = (k, host, bugun().isoformat())
        c = _CACHE.get(ck)
        if c and time.monotonic() - c[0] < 120:
            return c[1]
        a = await ayar(db)
        sonuc = None if not a["kapsam"].get(k, True) else aktif(a)
        if sonuc and k == "musteri" and host:
            fd = await db.main().firm_domains.find_one({"domain": host}, {"_id": 0, "firm_id": 1})
            if fd:
                f = await db.main().firms.find_one({"id": fd["firm_id"]}, {"_id": 0, "ozelgun_kapali": 1})
                if (f or {}).get("ozelgun_kapali"):
                    sonuc = None
        out = {"aktif": sonuc}
        _CACHE.clear() if len(_CACHE) > 500 else None
        _CACHE[ck] = (time.monotonic(), out)
        return out

    @api_router.get("/public/ozelgun.js")
    async def p_js():
        return FileResponse(os.path.join(VARLIK, "ozelgun.js"), media_type="application/javascript",
                            headers={"Cache-Control": "public, max-age=3600"})

    @api_router.get("/public/ozelgun/{ad}")
    async def p_varlik(ad: str):
        if not re.fullmatch(r"(bayrak|balon|kurdele)\.webp", ad):
            raise HTTPException(404, "Yok")
        return FileResponse(os.path.join(VARLIK, ad), media_type="image/webp",
                            headers={"Cache-Control": "public, max-age=2592000, immutable"})

    # ------------------------------------------------------------ sahip
    def sahip():
        if tenant.current():
            raise HTTPException(403, "Yalnız platform yönetimi")

    @api_router.get("/admin/ozel-gun")
    async def s_get(_: dict = Depends(require_admin)):
        sahip()
        a = await ayar(db)
        gun = bugun()
        liste = [{"anahtar": g[0], "ad": ADLAR[g[0]], "tip": g[3], "acik": a["gunler"].get(g[0], True),
                  "ornek": gorunum(g[0], gun)} for g in GUNLER]
        return {"ayar": a, "gunler": liste, "bugun": aktif(a, gun), "tarih": gun.isoformat()}

    @api_router.put("/admin/ozel-gun")
    async def s_put(payload: dict, _: dict = Depends(require_admin)):
        sahip()
        a = await ayar(db)
        for k, v in (payload.get("gunler") or {}).items():
            if k in a["gunler"]:
                a["gunler"][k] = bool(v)
        for k, v in (payload.get("kapsam") or {}).items():
            if k in a["kapsam"]:
                a["kapsam"][k] = bool(v)
        y = payload.get("yas")
        if isinstance(y, dict):
            b = str(y.get("bitis") or "").strip()
            if b and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", b):
                raise HTTPException(422, "Bitiş tarihi YYYY-AA-GG olmalı")
            a["yas"] = {"acik": bool(y.get("acik")), "ust": str(y.get("ust") or "Başımız sağ olsun").strip()[:60],
                        "alt": str(y.get("alt") or "").strip()[:90], "bitis": b}
        await db.main().app_settings.update_one({"_id": "ozel_gun"}, {"$set": a}, upsert=True)
        _CACHE.clear()
        return await s_get(_)

    # ------------------------------------------------------------ firma: kendi sitesinde kapatma
    async def firmam(user):
        dbn = tenant.current()
        if not dbn or user.get("role") != "admin":
            raise HTTPException(403, "Yalnız firma yöneticisi")
        f = await db.main().firms.find_one({"db": dbn}, {"_id": 0, "id": 1, "ozelgun_kapali": 1})
        if not f:
            raise HTTPException(404, "Firma yok")
        return f

    @api_router.get("/firm/ozel-gun")
    async def f_get(user: dict = Depends(cur)):
        f = await firmam(user)
        return {"acik": not f.get("ozelgun_kapali")}

    @api_router.put("/firm/ozel-gun")
    async def f_put(payload: dict, user: dict = Depends(cur)):
        f = await firmam(user)
        await db.main().firms.update_one({"id": f["id"]}, {"$set": {"ozelgun_kapali": not bool(payload.get("acik"))}})
        _CACHE.clear()
        return {"acik": bool(payload.get("acik"))}
