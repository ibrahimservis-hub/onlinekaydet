# -*- coding: utf-8 -*-
"""Müşterinin panele kaç kez girdiği: firms.giris_sayisi / son_giris (kullanıcı adı ve şifreyle giriş), acilis_sayisi / son_gorulme (paneli açma).

Oturum açık kaldığı için müşteri her gün kullandığı halde bir kez giriş yapmış görünebilir; bu yüzden panel açılışı ayrıca sayılır.
Platform sahibinin "Firmaya gir" destek girişleri ve usta girişleri sayılmaz."""
import asyncio
import time
from datetime import datetime, timezone

from fastapi import Depends, HTTPException

import tenant

_SON = {}
_ARKA = set()


def _now():
    return datetime.now(timezone.utc).isoformat()


_SAYILAN = {"success": True, "role": {"$ne": "technician"}}


async def giris(db, dbname, user):
    """Başarılı girişten sonra çağrılır (login_events kaydı yazılmış olur). Hata girişi engellemez."""
    if (user or {}).get("role") == "technician":
        return
    try:
        F = db.main().firms
        r = await F.update_one({"db": dbname, "giris_sayisi": {"$exists": True}}, {"$inc": {"giris_sayisi": 1}, "$set": {"son_giris": _now()}})
        if not r.matched_count:                                    # ilk sayım: geçmiş girişler de dahil
            n = await db.firm(dbname).login_events.count_documents(_SAYILAN)
            await F.update_one({"db": dbname}, {"$set": {"giris_sayisi": max(1, n), "son_giris": _now()}})
    except Exception:                                              # noqa: BLE001
        pass


def acilis(db, request):
    """Panel açılışı: yanıtı bekletmeden, aynı süreçte 10 dakikada bir sayılır."""
    ad = tenant.current()
    if not ad or getattr(request.state, "sup", False) or time.time() - _SON.get(ad, 0) < 600:
        return
    _SON[ad] = time.time()

    async def yaz():
        try:
            esik = datetime.fromtimestamp(time.time() - 600, timezone.utc).isoformat()   # başka süreç az önce saydıysa yeniden sayma
            await db.main().firms.update_one({"db": ad, "$or": [{"son_gorulme": {"$exists": False}}, {"son_gorulme": {"$lt": esik}}]},
                                             {"$inc": {"acilis_sayisi": 1}, "$set": {"son_gorulme": _now()}})
        except Exception:                                          # noqa: BLE001
            pass
    t = asyncio.get_running_loop().create_task(yaz())
    _ARKA.add(t)
    t.add_done_callback(_ARKA.discard)


async def gecmisi_say(db):
    """Sayacı olmayan firmalar için geçmiş girişleri bir kez sayar (zamanlayıcı kancası)."""
    async for f in db.main().firms.find({"giris_sayisi": {"$exists": False}, "status": {"$ne": "silindi"}}, {"_id": 0, "id": 1, "db": 1}).limit(40):
        E = db.firm(f["db"]).login_events
        n = await E.count_documents(_SAYILAN)
        son = await E.find(_SAYILAN, {"_id": 0, "at": 1}).sort("at", -1).limit(1).to_list(1) if n else []
        await db.main().firms.update_one({"id": f["id"], "giris_sayisi": {"$exists": False}}, {"$set": {"giris_sayisi": n, "son_giris": son[0]["at"] if son else ""}})


def register(api_router, db, deps):
    @api_router.get("/admin/firms/{fid}/girisler")
    async def girisler(fid: str, _: dict = Depends(deps["require_admin"])):
        if tenant.current():
            raise HTTPException(403, "Yalnızca platform sahibi")
        f = await db.main().firms.find_one({"id": fid}, {"_id": 0, "db": 1, "giris_sayisi": 1, "son_giris": 1, "acilis_sayisi": 1, "son_gorulme": 1})
        if not f:
            raise HTTPException(404, "Firma bulunamadı")
        E = db.firm(f.pop("db")).login_events
        if "giris_sayisi" not in f:
            f["giris_sayisi"] = await E.count_documents(_SAYILAN)
        f["liste"] = await E.find({"success": True}, {"_id": 0, "at": 1, "name": 1, "email": 1, "role": 1, "device_label": 1}).sort("at", -1).to_list(30)
        return f

    import governance
    governance.HOOKS.append(gecmisi_say)
