# -*- coding: utf-8 -*-
"""Veritabanı yeri: Atlas ücretsiz/Flex kümede toplam 500 koleksiyon ve 100 veritabanı sınırı vardır; her firma ayrı veritabanı açar.

Sınır dolunca yeni firma açılamaz. `yer_ac` yalnız içinde veri OLMAYAN şeyleri kaldırır:
  1) firma veritabanlarındaki ve ana veritabanındaki boş koleksiyonlar (gerektiğinde ilk kayıtla kendiliğinden yeniden açılır),
  2) yarıda kalmış demo açılışından artan veritabanları (firms kaydı yok, iş/müşteri/kasa kaydı yok, en çok 1 kullanıcı, 1 saatten eski).
Süresi dolmuş ya da silinmiş firmaların verisine dokunmaz; onları sahip panelden siler."""
import asyncio
import logging
import time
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
    adlar = [n for n in await db._client.list_database_names() if n not in ("admin", "local", "config")]
    sem = asyncio.Semaphore(8)

    async def say(n):
        async with sem:
            return len([c for c in await db._client[n].list_collection_names() if not c.startswith("system.")])
    kol = sum(await asyncio.gather(*(say(n) for n in adlar)))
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
        for ad in [db._main] + await _firma_dbleri(db):
            try:
                d = db._client[ad]
                kollar = [c for c in await d.list_collection_names() if not c.startswith("system.")]
                if ad != db._main and kayitli and ad not in kayitli and await _yarim_mi(d, kollar):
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


class IndeksKapisi:
    """Açılışta indeks kurarken: olmayan koleksiyona indeks kurmak onu boş olarak açar ve sınırı doldurur (56 boş koleksiyon).
    Yalnız var olan koleksiyonlara kurar; koleksiyon sonradan oluşursa indeksi bir sonraki açılışta kurulur."""

    def __init__(self, db, var):
        self._db, self._var = db, var

    def main(self):
        return self

    def __getattr__(self, n):
        if n.startswith("_"):
            raise AttributeError(n)
        return self[n]

    def __getitem__(self, n):
        return self._db[n] if n in self._var else _Bos(self._db[n])


class _Bos:
    def __init__(self, k):
        self._k = k

    async def create_index(self, *a, **k):
        return ""

    def __getattr__(self, n):
        return getattr(self._k, n)


_SONRAKI = [0.0]


async def acilis_temizligi(db):
    """Zamanlayıcı kancası, 6 saatte bir: sınıra 30'dan az kaldıysa boşları temizler: mevcut firmaların da yeni tablo açacak yeri olsun."""
    if time.time() < _SONRAKI[0]:
        return
    _SONRAKI[0] = time.time() + 6 * 3600
    try:
        d = await durum(db)
        if d["koleksiyon"] > SINIR_KOL - 30 or d["veritabani"] > SINIR_DB - 3:
            await yer_ac(db)
    except Exception as e:                                         # noqa: BLE001
        log.warning("açılış temizliği atlandı: %s", e)
