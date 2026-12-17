# -*- coding: utf-8 -*-
"""Paket fiyatı değişince sitedeki sabit fiyat yazılarını yeniler.

Sitenin ~100 sayfasında paket fiyatları düz metin olarak yazılı (ana sayfa kartları, sektör sayfaları, SSS, Google için
JSON-LD). Sahip panelinde fiyat değişince bu yazılar da değişmeli. Yöntem:
- Sayfalardaki fiyatlar her zaman varsayılan paket fiyatlarıyla (firms.DEFAULT_PACKAGES) yazılıdır.
- Güncel fiyatlar anasite_ozel/fiyatlar.json'a yazılır (panelden kayıtta ve açılışta).
- Pişirme sırasında (anasite_bolum.uygula_sayfa) varsayılan tutar, ardından ₺/TL geliyorsa ya da JSON-LD fiyat alanıysa
  güncel tutarla değiştirilir. Tek geçişte yapılır, zincirleme değişim olmaz.
"""
import asyncio
import json
import os
import re

_SNAP = None
_MT = [None]
_TUTAR = re.compile(r"(?<![\d.,])(\d{1,3}(?:\.\d{3})+|\d{3,6})((?:\s|&nbsp;| )?)(₺|TL\b)")
_LD = re.compile(r'("(?:price|lowPrice|highPrice)"\s*:\s*")(\d+(?:\.\d+)?)(")')


def _dosya():
    import anasite_bolum
    return os.path.join(anasite_bolum.ovr_dir(), "fiyatlar.json")


def _varsayilan():
    from firms import DEFAULT_PACKAGES
    return {k: {"price": float(v["price"]), "yearly": float(v.get("yearly") or v["price"] * 12)} for k, v in DEFAULT_PACKAGES.items()}


def guncel():
    """Kayıtlı güncel fiyatlar (yoksa varsayılan)."""
    global _SNAP
    try:
        mt = os.path.getmtime(_dosya())
    except OSError:
        mt = None
    if _SNAP is None or mt != _MT[0]:                          # başka bir uygulama süreci değiştirmiş olabilir
        try:
            _SNAP = json.load(open(_dosya(), encoding="utf-8"))
        except Exception:                                      # noqa: BLE001
            _SNAP = {}
        _MT[0] = mt
    return _SNAP


def harita():
    """{eski tutar: yeni tutar} — yalnız değişenler."""
    v, g = _varsayilan(), guncel()
    out = {}
    for k, d in v.items():
        n = g.get(k)
        if not n:
            continue
        for alan in ("price", "yearly"):
            yeni = float(n.get(alan) or 0)
            if yeni > 0 and abs(yeni - d[alan]) > 0.001:
                out[d[alan]] = yeni
    return out


def degisik():
    return bool(harita())


def bicim(x, noktali=True):
    """1990 -> '1.990'; 1499.9 -> '1.499,90'."""
    tam = int(round(x * 100)) // 100
    kurus = int(round(x * 100)) % 100
    s = "{:,}".format(tam).replace(",", ".") if noktali else str(tam)
    return s + ("," + "%02d" % kurus if kurus else "")


def uygula(html, h=None):
    h = harita() if h is None else h
    if not h or not html:
        return html

    def tutar(m):
        n = float(m.group(1).replace(".", ""))
        if n not in h:
            return m.group(0)
        return bicim(h[n], "." in m.group(1) or h[n] >= 1000) + m.group(2) + m.group(3)

    def ld(m):
        n = float(m.group(2))
        if n not in h:
            return m.group(0)
        y = h[n]
        return m.group(1) + (str(int(y)) if y == int(y) else "%.2f" % y) + m.group(3)

    return _LD.sub(ld, _TUTAR.sub(tutar, html))


def kaydet(items):
    """Panelden gelen paketlerin fiyatlarını yazar; değiştiyse True."""
    global _SNAP
    yeni = {k: {"price": float(v.get("price") or 0), "yearly": float(v.get("yearly") or 0) or float(v.get("price") or 0) * 12}
            for k, v in (items or {}).items() if k in _varsayilan()}
    eski = guncel()
    if yeni == eski:
        return False
    fp = _dosya()
    tmp = fp + ".tmp"
    json.dump(yeni, open(tmp, "w", encoding="utf-8"))
    os.replace(tmp, fp)
    _SNAP = yeni
    _MT[0] = os.path.getmtime(fp)
    return True


async def yenile(db, items=None):
    """Fiyatları kaydedip sayfaları yeniden pişirir. Dönüş: pişirme sonucu ya da {'degisiklik': False}."""
    if items is None:
        d = await db.main().app_settings.find_one({"_id": "packages"}, {"_id": 0}) or {}
        items = d.get("items")
        if not items:
            return {"degisiklik": False}
    if not kaydet(items):
        return {"degisiklik": False}
    import anasite_bolum
    return await asyncio.get_event_loop().run_in_executor(None, anasite_bolum.pisir)
