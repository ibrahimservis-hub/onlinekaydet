"""Firma veritabanlarında sık kullanılan alanlara indeks.

Ana veritabanının indeksleri açılışta kurulur; firma veritabanlarında ise ürün ve sipariş koleksiyonlarında indeks yoktu.
Her ürün açılışı, sipariş araması ve sıralama bütün koleksiyonu baştan sona tarıyordu. Bu modül her firma veritabanı için
süreç başına bir kez, arka planda eksik indeksleri kurar (var olan indekse dokunmaz, isteği bekletmez)."""
import asyncio
import logging
import time

log = logging.getLogger("hiz")

INDEKSLER = (
    ("yp_products", [("id", 1)]),
    ("yp_products", [("created_at", -1)]),
    ("yp_products", [("cat", 1)]),
    ("yp_products", [("brand", 1)]),
    ("yp_orders", [("id", 1)]),
    ("yp_orders", [("no", 1)]),
    ("yp_orders", [("seq", -1)]),
    ("yp_orders", [("status", 1), ("seq", -1)]),
    ("yp_orders", [("at", -1)]),
    ("yp_orders", [("channel", 1)]),
    ("yp_orders", [("customer.phone", 1)]),
    ("yp_returns", [("order", 1)]),
    ("shop_products", [("id", 1)]),
    ("yp_cash", [("at", -1)]),
    ("yp_customers", [("phone", 1)]),
    ("bookings", [("date", 1), ("time", 1)]),
    ("bookings", [("phone", 1)]),
)

_YAPILDI = set()
_SONRA = {}                                                        # eksik koleksiyonlu veritabanı: en erken yeniden bakma zamanı


def _somut(db):
    """tenant vekilinin o anki gerçek veritabanı nesnesi."""
    cur = getattr(db, "_cur", None)
    return cur() if callable(cur) else db


async def _kur(d):
    # İndeks kurmak olmayan koleksiyonu boş olarak açar; veritabanındaki koleksiyon sınırını doldurmasın diye yalnız var olanlara kurulur.
    try:
        var = set(await d.list_collection_names())
    except Exception:                                              # noqa: BLE001
        return
    if any(c not in var for c, _ in INDEKSLER):
        _YAPILDI.discard(getattr(d, "name", None))                 # sonradan açılan koleksiyon da indekslensin
        _SONRA[getattr(d, "name", None)] = time.time() + 1800
    for col, keys in INDEKSLER:
        if col not in var:
            continue
        try:
            await d[col].create_index(keys)
        except Exception as e:                                     # noqa: BLE001  (aynı anahtarda farklı seçenekli indeks varsa)
            log.debug("indeks atlandı %s %s: %s", col, keys, e)


def indeksle(db):
    """İstek içinden çağrılır; bu veritabanı için daha önce yapılmadıysa indeks kurulumunu arka plana atar."""
    try:
        d = _somut(db)
        ad = getattr(d, "name", None)
        if not ad or ad in _YAPILDI or time.time() < _SONRA.get(ad, 0):
            return
        _YAPILDI.add(ad)
        asyncio.get_running_loop().create_task(_kur(d))
    except Exception:                                              # noqa: BLE001
        pass
