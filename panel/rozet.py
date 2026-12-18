# -*- coding: utf-8 -*-
"""Yönetim paneli rozetleri: menüde, mobil alt çubukta ve açılır menüde talep sayıları.

Her bölüm kendi "yeni / bakılmamış" tanımıyla sayılır:
- destek: firmanın son sözü söylediği ve sahibin henüz açıp okumadığı talepler (açınca, yanıtlayınca ya da kapatınca düşer)
- talepler: siteden gelen, durumu "yeni" olan ve Talepler sayfasında henüz görülmemiş başvurular (demo, bayilik, iletişim…)
- siparis: yeni gelen satışlar (sayfa açılınca düşer) + işlem bekleyenler (havale onayı, kurulum hatası; işlem yapılınca düşer)
- kariyer: henüz görülmemiş yeni iş başvuruları
- alanadlari: incelemeyi bekleyen alan adı başvuruları (onay ya da düzeltme istenince düşer)

"Görüldü" bilgisi kaydın kendisine yazılır (sahip_gordu); böylece telefonda bakılan talep bilgisayarda da düşer.
"""
from fastapi import Depends, HTTPException

import tenant

GOR = "sahip_gordu"
SIP_YENI = ["tamamlandi", "isleniyor"]                 # yeni satış: görülünce düşer
SIP_IS = ["havale_bekliyor", "isleme_hatasi"]          # işlem bekleyen: işlem yapılınca düşer

# sayfa -> (koleksiyon, "yeni" filtresi); sayfa açılınca bu filtreye uyan kayıtlar görüldü sayılır
GORULEN = {
    "talepler": ("leads", {"status": "yeni"}),
    "kariyer": ("kariyer_basvuru", {"status": "yeni"}),
    "siparis": ("satis_siparis", {"durum": {"$in": SIP_YENI}}),
}


def register(api_router, db, deps):
    adm = deps["require_admin"]

    def need_main():
        if tenant.current():
            raise HTTPException(403, "Bu işlem yalnız ana yönetim içindir")

    async def say(col, flt):
        try:
            return await db.main()[col].count_documents(flt)
        except Exception:                                          # noqa: BLE001
            return 0

    async def sayilar():
        destek = (await say("support_tickets", {"state": "acik", "sahip_okundu": {"$ne": True}})
                  + await say("app_settings", {"yedek": True, "tid": {"$exists": True}, "state": "acik", "sahip_okundu": {"$ne": True}}))
        out = {
            "destek": destek,
            "talepler": await say("leads", {"status": "yeni", GOR: {"$ne": True}}),
            "siparis": await say("satis_siparis", {"$or": [{"durum": {"$in": SIP_IS}},
                                                           {"durum": {"$in": SIP_YENI}, GOR: {"$ne": True}}]}),
            "kariyer": await say("kariyer_basvuru", {"status": "yeni", GOR: {"$ne": True}}),
            "alanadlari": await say("domain_basvuru", {"durum": "inceleme"}),
        }
        return {k: int(v) for k, v in out.items() if v}

    @api_router.get("/admin/rozetler")
    async def rozetler(_: dict = Depends(adm)):
        need_main()
        r = await sayilar()
        return {"rozet": r, "toplam": sum(r.values())}

    @api_router.post("/admin/rozetler/gordum")
    async def gordum(payload: dict, _: dict = Depends(adm)):
        """Sayfa açıldığında o sayfadaki yeni kayıtları görüldü işaretler ve güncel sayıları döner."""
        need_main()
        b = str((payload or {}).get("bolum") or "")
        if b in GORULEN:
            col, flt = GORULEN[b]
            try:
                await db.main()[col].update_many(dict(flt, **{GOR: {"$ne": True}}), {"$set": {GOR: True}})
            except Exception:                                      # noqa: BLE001
                pass
        r = await sayilar()
        return {"rozet": r, "toplam": sum(r.values())}

    return api_router
