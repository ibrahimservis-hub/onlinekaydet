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
SUSLER = ("bayrak", "kar", "konfeti", "kalp", "lale", "hilal", "balon", "yildiz", "hediye", "cicek", "agac", "kep")
EFEKT = ("", "kar", "konfeti", "kalp")         # sayfa üstünde hafif efekt (kar yağışı, bir kez konfeti, uçuşan kalpler)
VARSAYILAN = {"gunler": {k[0]: True for k in GUNLER},
              "kapsam": {"site": True, "panel": True, "musteri": True},
              "yas": {"acik": False, "ust": "Başımız sağ olsun", "alt": "", "bitis": ""}}

# Sahibin kendi eklediği günler için hazır öneriler (dinî günler Diyanet 2027 takvimine göre; tarihler değiştirilebilir)
ONERILER = [
    {"ad": "Yılbaşı", "bas": "12-24", "bit": "01-01", "yillik": True, "sus": "agac", "efekt": "kar", "ust": "Mutlu yıllar", "alt": "Yeni yılınız kutlu olsun"},
    {"ad": "Kış (kar yağışı)", "bas": "12-15", "bit": "01-15", "yillik": True, "sus": "kar", "efekt": "kar", "ust": "", "alt": ""},
    {"ad": "Sevgililer Günü", "bas": "02-14", "bit": "02-14", "yillik": True, "sus": "kalp", "efekt": "kalp", "ust": "14 Şubat", "alt": "Sevgililer Günü kutlu olsun"},
    {"ad": "Ramazan", "bas": "2027-02-08", "bit": "2027-03-08", "yillik": False, "sus": "hilal", "efekt": "", "ust": "Hoş geldin Ramazan", "alt": "On bir ayın sultanı"},
    {"ad": "8 Mart Dünya Kadınlar Günü", "bas": "03-08", "bit": "03-08", "yillik": True, "sus": "lale", "efekt": "", "ust": "8 Mart", "alt": "Dünya Kadınlar Günü kutlu olsun"},
    {"ad": "Ramazan Bayramı", "bas": "2027-03-09", "bit": "2027-03-11", "yillik": False, "sus": "hilal", "efekt": "", "ust": "Bayramınız mübarek olsun", "alt": "Ramazan Bayramı"},
    {"ad": "18 Mart Çanakkale Zaferi", "bas": "03-18", "bit": "03-18", "yillik": True, "sus": "bayrak", "efekt": "", "ust": "18 Mart", "alt": "Çanakkale Zaferi ve Şehitleri Anma Günü"},
    {"ad": "Anneler Günü", "bas": "2027-05-09", "bit": "2027-05-09", "yillik": False, "sus": "cicek", "efekt": "", "ust": "Anneler Günü", "alt": "Tüm annelerin günü kutlu olsun"},
    {"ad": "Kurban Bayramı", "bas": "2027-05-16", "bit": "2027-05-19", "yillik": False, "sus": "hilal", "efekt": "", "ust": "Bayramınız mübarek olsun", "alt": "Kurban Bayramı"},
    {"ad": "Babalar Günü", "bas": "2027-06-20", "bit": "2027-06-20", "yillik": False, "sus": "hediye", "efekt": "", "ust": "Babalar Günü", "alt": "Tüm babaların günü kutlu olsun"},
    {"ad": "Mevlid Kandili", "bas": "2027-08-13", "bit": "2027-08-13", "yillik": False, "sus": "hilal", "efekt": "", "ust": "Kandiliniz mübarek olsun", "alt": "Mevlid Kandili"},
    {"ad": "Öğretmenler Günü", "bas": "11-24", "bit": "11-24", "yillik": True, "sus": "kep", "efekt": "", "ust": "24 Kasım", "alt": "Öğretmenler Günü kutlu olsun"},
    {"ad": "Efsane Kasım / 11.11", "bas": "11-11", "bit": "11-11", "yillik": True, "sus": "konfeti", "efekt": "konfeti", "ust": "11.11", "alt": "Efsane indirim günü"},
]
_GUN = re.compile(r"^(\d{4}-)?\d{2}-\d{2}$")
_CACHE = {}


def bugun():
    return datetime.now(TR).date()


async def ayar(db):
    d = await db.main().app_settings.find_one({"_id": "ozel_gun"}, {"_id": 0}) or {}
    out = {k: dict(v) for k, v in VARSAYILAN.items()}
    for k in out:
        out[k].update(d.get(k) or {})
    out["ozel"] = [x for x in (d.get("ozel") or []) if isinstance(x, dict)]
    return out


def _tarih(v, yil):
    from datetime import date
    v = str(v or "")
    try:
        if len(v) == 10:
            return date(int(v[:4]), int(v[5:7]), int(v[8:10]))
        return date(yil, int(v[:2]), int(v[3:5]))
    except ValueError:
        return None


def ozel_aralik(g, gun):
    """Özel günün bugünü kapsayan aralığı (yıllık tekrarda yılbaşını aşan aralıklar da olur)."""
    for y in ((gun.year - 1, gun.year) if g.get("yillik") else (gun.year,)):
        b, e = _tarih(g.get("bas"), y), _tarih(g.get("bit") or g.get("bas"), y)
        if not b or not e:
            return None
        if e < b:
            from datetime import date
            e = _tarih(g.get("bit"), y + 1) if g.get("yillik") else None
            if not e:
                continue
        if b <= gun <= e:
            return b, e
    return None


def ozel_gorunum(g):
    return {"anahtar": "ozel-" + str(g.get("id", "")), "tip": "ozel", "ust": str(g.get("ust") or "")[:40],
            "alt": str(g.get("alt") or "")[:90], "ek": g.get("sus") if g.get("sus") in SUSLER else "",
            "efekt": g.get("efekt") if g.get("efekt") in EFEKT else ""}


def _temiz_ozel(x):
    bas, bit = str(x.get("bas") or "").strip(), str(x.get("bit") or x.get("bas") or "").strip()
    if not _GUN.match(bas) or not _GUN.match(bit):
        raise HTTPException(422, "Tarihler AA-GG (her yıl) ya da YYYY-AA-GG olmalı")
    yillik = bool(x.get("yillik"))
    if yillik:
        bas, bit = bas[-5:], bit[-5:]
    elif len(bas) == 5 or len(bit) == 5:
        raise HTTPException(422, "Tek seferlik günde yıl da yazılmalı")
    if not _tarih(bas, 2028) or not _tarih(bit, 2028):
        raise HTTPException(422, "Tarih geçersiz")
    ad = str(x.get("ad") or "").strip()[:50]
    if not ad:
        raise HTTPException(422, "Özel günün adını yazın")
    import uuid
    i = re.sub(r"[^a-z0-9]", "", str(x.get("id") or ""))[:12] or uuid.uuid4().hex[:8]
    return {"id": i, "ad": ad, "bas": bas, "bit": bit, "yillik": yillik, "acik": bool(x.get("acik", True)),
            "sus": x.get("sus") if x.get("sus") in SUSLER else "yildiz", "efekt": x.get("efekt") if x.get("efekt") in EFEKT else "",
            "ust": str(x.get("ust") or "").strip()[:40], "alt": str(x.get("alt") or "").strip()[:90]}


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
    for g in a.get("ozel") or []:
        if g.get("acik", True) and ozel_aralik(g, gun):
            return ozel_gorunum(g)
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
            if onizle.startswith("ozel-"):
                g = next((x for x in (await ayar(db))["ozel"] if "ozel-" + str(x.get("id")) == onizle), None)
                return {"aktif": ozel_gorunum(g) if g else None}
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
        if not re.fullmatch(r"(bayrak|balon|kurdele|kar|konfeti|kalp|lale|hilal|yildiz|hediye|cicek|agac|kep)\.webp", ad):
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
        for g in a["ozel"]:
            r = ozel_aralik(g, gun)
            g["durum"] = "yayinda" if r and g.get("acik", True) else "kapali" if not g.get("acik", True) else "bekliyor"
        return {"ayar": a, "gunler": liste, "bugun": aktif(a, gun), "tarih": gun.isoformat(), "oneriler": ONERILER,
                "susler": list(SUSLER), "efektler": list(EFEKT)}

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
        if isinstance(payload.get("ozel"), list):
            a["ozel"] = [_temiz_ozel(x) for x in payload["ozel"][:60] if isinstance(x, dict)]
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
