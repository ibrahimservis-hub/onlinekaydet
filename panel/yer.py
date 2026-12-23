# -*- coding: utf-8 -*-
"""Veritabanı yeri: Atlas ücretsiz/Flex kümede toplam 500 koleksiyon ve 100 veritabanı sınırı vardır; her firma ayrı veritabanı açar.

Sınır dolunca yeni firma açılamaz. `yer_ac` yalnız içinde veri OLMAYAN şeyleri kaldırır:
  1) firma veritabanlarındaki boş koleksiyonlar (gerektiğinde ilk kayıtla kendiliğinden yeniden açılır),
  2) yarıda kalmış demo açılışından artan veritabanları (firms kaydı yok, iş/müşteri/kasa kaydı yok, en çok 1 kullanıcı, 1 saatten eski).
Süresi dolmuş ya da silinmiş firmaların verisine dokunmaz; onları sahip panelden siler."""
import asyncio
import logging
from datetime import datetime, timedelta, timezone

log = logging.getLogger("yer")
SINIR_KOL, SINIR_DB = 500, 100
# Aynı anda kayıt gelebilecek ana koleksiyonlar boş olsa da kaldırılmaz (sayım ile silme arasında kayıt kaybolmasın)
KORU = {"users", "customers", "devices", "service_jobs", "cash_transactions", "app_settings", "bookings", "shop_orders", "yp_orders",
        "yp_cash", "yp_customers", "invoices", "contact_messages", "support_tickets"}
VERI = ("service_jobs", "customers", "cash_transactions", "bookings", "shop_orders", "yp_orders", "yp_customers", "invoices")
_KILIT = asyncio.Lock()


def sinir_hatasi(e):
    """Hata, veritabanında yer (koleksiyon/veritabanı/alan) kalmadığı için mi?"""
    m = str(e).lower()
    return any(k in m for k in ("cannot create a new collection", "cannot create new collection", "already using", "too many collections",
                                "space quota", "over your space", "too many namespaces"))


async def _firma_dbleri(db):
    on = db._main + "_f_"
    return [n for n in await db._client.list_database_names() if n.startswith(on)]


async def durum(db):
    """Kullanılan koleksiyon ve veritabanı sayısı (sistem ekranı için)."""
    kol = 0
    adlar = [n for n in await db._client.list_database_names() if n not in ("admin", "local", "config")]
    for n in adlar:
        kol += len([c for c in await db._client[n].list_collection_names() if not c.startswith("system.")])
    return {"koleksiyon": kol, "koleksiyon_sinir": SINIR_KOL, "veritabani": len(adlar), "veritabani_sinir": SINIR_DB}


async def _yarim_mi(d, kollar):
    for c in VERI:
        if c in kollar and await d[c].find_one({}, {"_id": 1}):
            return False
    if "users" not in kollar:
        return False
    us = await d.users.find({}, {"_id": 0, "created_at": 1, "firm_owner": 1}).to_list(3)
    esik = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    return len(us) == 1 and bool(us[0].get("firm_owner")) and "0" < str(us[0].get("created_at") or "") < esik


async def yer_ac(db):
    async with _KILIT:
        kayitli = {f.get("db") async for f in db.main().firms.find({}, {"_id": 0, "db": 1})}
        bos = yarim = 0
        for ad in await _firma_dbleri(db):
            try:
                d = db._client[ad]
                kollar = [c for c in await d.list_collection_names() if not c.startswith("system.")]
                if kayitli and ad not in kayitli and await _yarim_mi(d, kollar):
                    await db._client.drop_database(ad)
                    yarim += 1
                    continue
                for c in kollar:
                    if c not in KORU and not await d[c].find_one({}, {"_id": 1}):
                        await d.drop_collection(c)
                        bos += 1
            except Exception as e:                                 # noqa: BLE001
                log.warning("yer açma atlandı %s: %s", ad, e)
        log.warning("yer açıldı: %s boş koleksiyon, %s yarım kalmış demo", bos, yarim)
        return {"bos_koleksiyon": bos, "yarim_demo": yarim}
