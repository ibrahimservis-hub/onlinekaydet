# -*- coding: utf-8 -*-
"""Tek lider süreç: sunucu aynı anda gelen her istek için ayrı süreç açar. Bakım döngüleri (zamanlayıcı, yedek, kampanya) hepsinde birden
çalışınca paylaşılan veritabanının saniyelik işlem kotasını ve işlemciyi tüketip paneli yavaşlatıyordu. Artık yalnız biri çalıştırır.

Kilit değil "nabız" kullanılır: lider dosyaya 15 sn'de bir zaman yazar; durursa (süreç kapanır ya da dondurulur) 75 sn sonra başka süreç
devralır. Böylece otomatik yayın hiçbir durumda sahipsiz kalmaz. Dosyaya erişilemezse süreç kendini lider sayar (eski davranış)."""
import asyncio
import hashlib
import json
import os
import tempfile
import time

_YOL = os.path.join(tempfile.gettempdir(), "ok-lider-%s.json" % hashlib.sha1(
    (os.path.dirname(os.path.abspath(__file__)) + os.environ.get("DB_NAME", "")).encode()).hexdigest()[:12])
SURE = 75
_nabiz = {"t": None, "pid": 0}


def _oku():
    try:
        with open(_YOL, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:                                              # noqa: BLE001
        return {}


def _yaz():
    gec = "%s.%s" % (_YOL, os.getpid())
    with open(gec, "w", encoding="utf-8") as fh:
        json.dump({"pid": os.getpid(), "t": time.time()}, fh)
    os.replace(gec, _YOL)


def _yasiyor(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except Exception:                                              # noqa: BLE001
        return False


def dene():
    """Bu süreç lider mi / olabilir mi?"""
    try:
        d = _oku()
        baska = d.get("pid") and d["pid"] != os.getpid() and time.time() - float(d.get("t") or 0) < SURE and _yasiyor(d["pid"])
        if baska:
            return False
        _yaz()
        return True
    except Exception:                                              # noqa: BLE001
        return True


async def _nabiz_at():
    while True:
        await asyncio.sleep(15)
        dene()


async def bekle(aralik=20):
    """Lider olana kadar bekler; olunca nabzı başlatır."""
    while not dene():
        await asyncio.sleep(aralik)
    if _nabiz["pid"] != os.getpid() or _nabiz["t"] is None or _nabiz["t"].done():
        _nabiz["pid"], _nabiz["t"] = os.getpid(), asyncio.get_running_loop().create_task(_nabiz_at())
