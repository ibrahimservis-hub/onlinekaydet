# -*- coding: utf-8 -*-
"""Ürün görseli stüdyosu: düz zeminde çekilmiş ürün fotoğrafının zeminini temizler, ürünü kareye ortalar,
istenen zemini ve yumuşak gölgeyi ekler.

Dürüst sınır: bu bir yapay zekâ modeli değil, kenardan başlayan renk benzerliği ile çalışır. Beyaz, açık gri
ya da tek renk zeminde iyi sonuç verir; kalabalık ya da desenli zeminde ürünü seçemez ve bunu söyler.
Yalnız Pillow kullanır (sunucuya ek paket ya da model indirmek gerekmez).
"""
import io
import ipaddress
import socket
from statistics import median
from urllib.parse import urlparse

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

CALISMA = 900                     # maske bu boyutta hesaplanır (hız); çıktı özgün çözünürlükten üretilir
SENT = (255, 0, 254)
ZEMIN = {"beyaz": (255, 255, 255), "gri": (243, 244, 246), "krem": (250, 246, 238), "siyah": (17, 24, 39)}
BOYUT = (800, 1000, 1200, 1600, 2000)


class Hata(ValueError):
    pass


def _renk(v):
    v = str(v or "").strip().lstrip("#")
    if v.lower() in ZEMIN:
        return ZEMIN[v.lower()]
    if len(v) == 6:
        try:
            return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))
        except ValueError:
            pass
    raise Hata("Zemin rengi anlaşılamadı")


def _kenar_renk(im):
    w, h = im.size
    px = im.load()
    adim = max(1, min(w, h) // 60)
    pts = [px[x, 0] for x in range(0, w, adim)] + [px[x, h - 1] for x in range(0, w, adim)] \
        + [px[0, y] for y in range(0, h, adim)] + [px[w - 1, y] for y in range(0, h, adim)]
    med = tuple(int(median(p[i] for p in pts)) for i in range(3))
    sapma = sum(sum(abs(p[i] - med[i]) for i in range(3)) for p in pts) / (len(pts) * 3.0)
    return med, sapma, pts


def maske(im, hassasiyet=30):
    """(maske L, uyarı) — ürün 255, zemin 0. im: RGB."""
    w, h = im.size
    k = min(1.0, CALISMA / float(max(w, h)))
    kucuk = im.resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS) if k < 1 else im.copy()
    kucuk = kucuk.filter(ImageFilter.GaussianBlur(0.8))
    med, sapma, _ = _kenar_renk(kucuk)
    uyari = ""
    if sapma > 22:
        uyari = "Fotoğrafın kenarları düz bir zemin değil; sonuç kötü olabilir. Beyaz ya da tek renk zeminde çekilmiş fotoğraf kullanın."
    tol = int(max(8, min(80, hassasiyet))) * 3
    w2, h2 = kucuk.size
    px = kucuk.load()
    adim = max(1, min(w2, h2) // 50)
    tohum = [(x, 0) for x in range(0, w2, adim)] + [(x, h2 - 1) for x in range(0, w2, adim)] \
        + [(0, y) for y in range(0, h2, adim)] + [(w2 - 1, y) for y in range(0, h2, adim)]
    for xy in tohum:
        if px[xy] == SENT:
            continue
        if sum(abs(px[xy][i] - med[i]) for i in range(3)) <= tol:
            ImageDraw.floodfill(kucuk, xy, SENT, thresh=tol)
    r, g, b = kucuk.split()
    zemin = ImageChops.multiply(ImageChops.multiply(r.point(lambda v: 255 if v == SENT[0] else 0),
                                                    g.point(lambda v: 255 if v == SENT[1] else 0)),
                                b.point(lambda v: 255 if v == SENT[2] else 0))
    urun = ImageOps.invert(zemin)
    oran = sum(1 for v in urun.resize((64, 64)).getdata() if v > 127) / 4096.0
    if oran < 0.02:
        raise Hata("Ürün seçilemedi: görselin neredeyse tamamı zemin rengi. Hassasiyeti düşürün.")
    if oran > 0.985:
        raise Hata("Zemin ayrılamadı: ürün ile zemin birbirine çok yakın ya da zemin düz değil. Hassasiyeti artırın.")
    urun = urun.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.1))
    urun = urun.point(lambda v: 0 if v < 70 else (255 if v > 190 else int((v - 70) * 255 / 120)))
    if k < 1:
        urun = urun.resize((w, h), Image.LANCZOS)
    return urun, uyari


def studyo(veri, zemin="beyaz", boyut=1200, bosluk=8, golge=True, hassasiyet=30, seffaf=False):
    """veri: görsel baytı. (çıktı baytı, içerik türü, uyarı) döner."""
    try:
        im = Image.open(io.BytesIO(veri))
        im = ImageOps.exif_transpose(im)
        if im.mode in ("RGBA", "LA", "P"):
            arka = Image.new("RGB", im.size, (255, 255, 255))
            arka.paste(im.convert("RGBA"), mask=im.convert("RGBA").split()[-1])
            im = arka
        im = im.convert("RGB")
    except Exception:                                              # noqa: BLE001
        raise Hata("Görsel okunamadı; JPG, PNG ya da WebP yükleyin")
    if max(im.size) > 4000:
        im.thumbnail((4000, 4000), Image.LANCZOS)
    boyut = int(boyut) if int(boyut) in BOYUT else 1200
    bosluk = max(0, min(25, int(bosluk)))
    renk = None if seffaf else _renk(zemin)
    m, uyari = maske(im, hassasiyet)
    kutu = m.point(lambda v: 255 if v > 127 else 0).getbbox()
    if not kutu:
        raise Hata("Ürün seçilemedi")
    nesne = im.crop(kutu)
    nm = m.crop(kutu)
    ic = int(boyut * (1 - 2 * bosluk / 100.0))
    nesne.thumbnail((ic, ic), Image.LANCZOS)
    nm = nm.resize(nesne.size, Image.LANCZOS)
    zem = Image.new("RGBA", (boyut, boyut), (0, 0, 0, 0) if seffaf else renk + (255,))
    x, y = (boyut - nesne.width) // 2, (boyut - nesne.height) // 2
    if golge:
        g = Image.new("L", (boyut, boyut), 0)
        g.paste(nm.point(lambda v: int(v * 0.30)), (x, min(boyut - nesne.height, y + max(4, boyut // 60))))
        g = g.filter(ImageFilter.GaussianBlur(max(6, boyut // 45)))
        kara = Image.new("RGBA", (boyut, boyut), (0, 0, 0, 255))
        kara.putalpha(g)
        zem = Image.alpha_composite(zem, kara)
    on = nesne.convert("RGBA")
    on.putalpha(nm)
    zem.alpha_composite(on, (x, y))
    cikti = io.BytesIO()
    if seffaf:
        zem.save(cikti, "PNG", optimize=True)
        return cikti.getvalue(), "image/png", uyari
    zem.convert("RGB").save(cikti, "JPEG", quality=90, optimize=True)
    return cikti.getvalue(), "image/jpeg", uyari


def disaridan_indir(url, limit=8 * 1024 * 1024):
    """Dış adresten görsel indirir; yerel ve özel ağ adreslerini reddeder."""
    import requests
    u = urlparse(str(url or ""))
    if u.scheme not in ("http", "https") or not u.hostname:
        raise Hata("Görsel adresi geçersiz")
    try:
        for ai in socket.getaddrinfo(u.hostname, u.port or (443 if u.scheme == "https" else 80)):
            ip = ipaddress.ip_address(ai[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                raise Hata("Bu adrese erişilemez")
    except socket.gaierror:
        raise Hata("Adres bulunamadı")
    r = requests.get(url, timeout=15, stream=True, allow_redirects=False, headers={"User-Agent": "OnlineKaydet/1.0"})
    if r.status_code != 200 or not str(r.headers.get("content-type", "")).startswith("image/"):
        raise Hata("Adres bir görsel döndürmedi")
    veri = b""
    for parca in r.iter_content(65536):
        veri += parca
        if len(veri) > limit:
            raise Hata("Görsel 8 MB'tan büyük")
    return veri


def register(api_router, db, deps):
    import asyncio
    import base64
    import uuid
    from datetime import datetime, timezone

    from fastapi import Depends, HTTPException
    adm = deps["require_admin"]

    @api_router.post("/yp/gorsel/studyo")
    async def studyo_uc(payload: dict, user: dict = Depends(adm)):
        url = str(payload.get("url") or "").strip()
        if not url:
            raise HTTPException(422, "Görsel seçilmedi")
        try:
            if url.startswith("/api/files/"):
                yol = url[len("/api/files/"):].split("?")[0]
                if not await db.files.find_one({"storage_path": yol}, {"_id": 1}):
                    raise HTTPException(404, "Görsel bulunamadı")
                veri, _t = await asyncio.to_thread(deps["get_object"], yol)
            else:
                veri = await asyncio.to_thread(disaridan_indir, url)
            cikti, tur, uyari = await asyncio.to_thread(
                studyo, veri, payload.get("zemin") or "beyaz", payload.get("boyut") or 1200, payload.get("bosluk", 8),
                payload.get("golge", True) is not False, payload.get("hassasiyet") or 30, bool(payload.get("seffaf")))
        except Hata as e:
            raise HTTPException(422, str(e))
        out = {"ok": True, "uyari": uyari, "tur": tur, "boyut": len(cikti)}
        if payload.get("kaydet"):
            ext = "png" if tur == "image/png" else "jpg"
            yol = "%s/uploads/%s/%s.%s" % (deps["app_name"], user["id"], uuid.uuid4(), ext)
            r = await asyncio.to_thread(deps["put_object"], yol, cikti, tur)
            await db.files.insert_one({"id": str(uuid.uuid4()), "storage_path": r["path"], "original_filename": "studyo." + ext,
                                       "content_type": tur, "size": r["size"], "uploaded_by": user["id"], "is_deleted": False,
                                       "created_at": datetime.now(timezone.utc).isoformat()})
            out["url"] = "/api/files/" + r["path"]
        else:
            from PIL import Image
            im = Image.open(io.BytesIO(cikti))
            im.thumbnail((640, 640))
            b = io.BytesIO()
            im.save(b, "PNG" if tur == "image/png" else "JPEG", **({} if tur == "image/png" else {"quality": 82}))
            out["onizleme"] = "data:%s;base64,%s" % (tur, base64.b64encode(b.getvalue()).decode("ascii"))
        return out

    return api_router
