# -*- coding: utf-8 -*-
"""Blok sayfa düzenleyicisindeki formların (randevu, iletişim, geri arama, bülten, rezervasyon,
bilet, teklif, stok haberi) karşılandığı uçlar.

Bu formlar firmanın sitesinde düz HTML <form method=post> olarak duruyordu ama gönderildikleri
adreslerin hiçbiri yoktu; ziyaretçi bir hata sayfası görüyor, talep kayboluyordu. Burada hepsi tek
yerde karşılanır:

* Gelenler firmanın kendi veritabanındaki ``contact_messages`` listesine yazılır. Bu liste panelde
  "Gelen talepler" ekranında, tema iletişim formlarından gelenlerle birlikte görünür.
* Randevu / rezervasyon formları ayrıca ``bookings`` içine "bekliyor" durumunda düşer; böylece
  Bugün ekranındaki onay bekleyen talepler kutusunda da çıkar.
* Form JSON ya da klasik form verisiyle gelebilir. Klasik gönderimde ziyaretçi kısa bir teşekkür
  sayfası görür ve geldiği sayfaya geri döner; JSON'da {"ok": true} döner.
"""
import html
import re
import time
import uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

from fastapi import HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse

try:
    from zoneinfo import ZoneInfo
    TR = ZoneInfo("Europe/Istanbul")
except Exception:                                                  # noqa: BLE001
    TR = timezone(timedelta(hours=3))

# form adı -> (kayıt türü, başlık)
TURLER = {
    "randevu": ("randevu", "Randevu talebi"),
    "rezervasyon": ("randevu", "Rezervasyon talebi"),
    "bilet": ("randevu", "Bilet / kayıt talebi"),
    "iletisim": ("bilgi", "İletişim mesajı"),
    "geri-arama": ("geri_arama", "Geri arama talebi"),
    "bulten": ("bulten", "Bülten kaydı"),
    "teklif": ("teklif", "Teklif talebi"),
    "stok-haber": ("stok_haber", "Stok gelince haber ver"),
}
_RATE = {}


def _now():
    return datetime.now(timezone.utc).isoformat()


def _t(v, n):
    return " ".join(str(v or "").split())[:n]


def _phone(v):
    d = re.sub(r"\D", "", str(v or ""))
    if d.startswith("90") and len(d) == 12:
        d = d[2:]
    if d.startswith("0"):
        d = d[1:]
    return d


def _ip(request):
    return (request.client.host if request.client else "") or ""


def _limit(request, kind, n=10, win=900):
    now = time.monotonic()
    k = "%s:%s" % (kind, _ip(request))
    q = [x for x in _RATE.get(k, []) if now - x < win]
    if len(q) >= n:
        raise HTTPException(429, "Çok fazla deneme yapıldı. Lütfen biraz sonra tekrar deneyin.")
    q.append(now)
    _RATE[k] = q
    if len(_RATE) > 5000:                                            # bellek sınırsız büyümesin
        for kk in list(_RATE)[:2500]:
            _RATE.pop(kk, None)


def _tesekkur(request, mesaj, hata=False):
    """Klasik form gönderiminde gösterilen kısa sayfa; aynı sitedeki sayfaya geri döner."""
    ref = request.headers.get("referer") or "/"
    try:
        u = urlparse(ref)
        host = (request.headers.get("host") or "").split(":")[0]
        if u.netloc and u.netloc.split(":")[0] != host:
            ref = "/"
    except Exception:                                              # noqa: BLE001
        ref = "/"
    renk = "#b42318" if hata else "#16794a"
    sayfa = ("<!doctype html><html lang=tr><head><meta charset=utf-8>"
             "<meta name=viewport content='width=device-width,initial-scale=1'><meta name=robots content=noindex>"
             "%s<title>%s</title><style>body{font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;"
             "background:#f4f5f7;color:#141820;display:grid;place-items:center;min-height:100vh;margin:0;padding:20px}"
             "div{background:#fff;border:1px solid #e1e4e9;border-radius:8px;padding:28px 26px;max-width:420px;text-align:center}"
             "b{display:block;font-size:18px;color:%s;margin-bottom:8px}a{color:#1650b0;font-weight:600}</style></head>"
             "<body><div><b>%s</b><p>%s</p><p><a href='%s'>Sayfaya dön</a></p></div></body></html>") % (
        "" if hata else "<meta http-equiv=refresh content='4;url=%s'>" % html.escape(ref, quote=True),
        "Hata" if hata else "Teşekkürler", renk, "Gönderilemedi" if hata else "Teşekkürler",
        html.escape(mesaj), html.escape(ref, quote=True))
    return HTMLResponse(sayfa, status_code=422 if hata else 200)


async def _veri(request):
    ct = (request.headers.get("content-type") or "").lower()
    if "application/json" in ct:
        try:
            d = await request.json()
            return (d if isinstance(d, dict) else {}), True
        except Exception:                                          # noqa: BLE001
            return {}, True
    try:
        f = await request.form()
        return {k: f.get(k) for k in f.keys()}, False
    except Exception:                                              # noqa: BLE001
        return {}, False


def register(api_router, db, deps=None):

    async def karsila(kind, request):
        tur, baslik = TURLER[kind]
        d, js = await _veri(request)

        def hata(m):
            if js:
                return JSONResponse({"detail": m}, status_code=422)
            return _tesekkur(request, m, hata=True)

        try:
            _limit(request, "blokform", 12, 900)
        except HTTPException as e:
            return hata(e.detail)
        if _t(d.get("website") or d.get("hp"), 50):                  # bal küpü dolu: robot, sessizce başarılı say
            return {"ok": True} if js else _tesekkur(request, "Talebiniz alındı.")
        ad = _t(d.get("ad") or d.get("name"), 80)
        tel = _phone(d.get("tel") or d.get("phone"))
        eposta = _t(d.get("eposta") or d.get("email"), 120)
        mesaj = str(d.get("mesaj") or d.get("message") or "").replace("\r", "").strip()[:2000]
        if tur in ("bulten", "stok_haber"):
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", eposta) and not re.fullmatch(r"[2-5]\d{9}", tel):
                return hata("Lütfen geçerli bir e-posta adresi yazın.")
        else:
            if len(ad) < 2:
                return hata("Lütfen adınızı yazın.")
            if not re.fullmatch(r"[2-5]\d{9}", tel):
                return hata("Lütfen geçerli bir telefon numarası yazın.")
        if "kvkk" in d and not d.get("kvkk"):
            return hata("Devam etmek için aydınlatma metnini onaylayın.")
        ek = {}
        for k, v in list(d.items())[:30]:
            if k in ("ad", "name", "tel", "phone", "eposta", "email", "mesaj", "message", "website", "hp", "kvkk"):
                continue
            vv = _t(v, 300)
            if vv:
                ek[_t(k, 40)] = vv
        satirlar = ["%s: %s" % (k.replace("ek_", "").replace("_", " ").capitalize(), v) for k, v in ek.items()]
        doc = {"id": uuid.uuid4().hex, "type": tur, "form": kind, "title": baslik,
               "name": ad, "phone": tel, "email": eposta,
               "message": "\n".join([x for x in [mesaj] + satirlar if x])[:3000], "text": mesaj, "fields": ek,
               "status": "yeni", "note": "", "job_id": "", "job_number": "",
               "source": {"channel": "site", "form": kind}, "channel": "site",
               "page": _t(request.headers.get("referer"), 300), "kvkk": bool(d.get("kvkk")),
               "created_at": _now(), "updated_at": _now()}
        await db.contact_messages.insert_one(dict(doc))
        gun = _t(ek.get("tarih") or ek.get("date"), 10)
        if tur == "randevu" and tel and re.fullmatch(r"\d{4}-\d{2}-\d{2}", gun) and gun >= datetime.now(TR).date().isoformat():
            # tarihi olan talep panelde "onay bekleyen randevular" listesine de düşer; tarihsizler yalnız Gelen talepler'de görünür
            hz = _t(ek.get("hizmet") or ek.get("paket") or baslik, 120)
            b = {"id": uuid.uuid4().hex, "name": ad, "phone": tel, "date": gun, "time": _t(ek.get("saat") or ek.get("time"), 5),
                 "status": "bekliyor", "staff_id": "", "items": [], "dur": 30, "discount": 0.0,
                 "note": doc["message"][:600], "device_type": hz, "source": "site", "coupon": "", "job_id": "",
                 "msg_id": doc["id"], "created_at": datetime.now(TR).replace(tzinfo=None).isoformat(timespec="seconds")}
            await db.bookings.insert_one(b)
        try:
            import notify
            await notify.notify_owner_t(db, "%s: %s %s" % (baslik, ad or eposta, tel), kind="booking" if tur == "randevu" else "contact")
            await notify.push_admins_t(db, "Yeni " + baslik.lower(), "%s · %s" % (ad or eposta, tel), "/salon#gelen")
        except Exception:                                          # noqa: BLE001
            pass
        tamam = "Talebiniz alındı. En kısa sürede size dönüş yapılacak." if tur not in ("bulten", "stok_haber") else "Kaydınız alındı, teşekkürler."
        return {"ok": True, "message": tamam} if js else _tesekkur(request, tamam)

    def bagla(kind):
        async def uc(request: Request):
            return await karsila(kind, request)
        uc.__name__ = "blok_form_" + kind.replace("-", "_")
        api_router.add_api_route("/public/yp/" + kind, uc, methods=["POST"], include_in_schema=False)

    for k in TURLER:
        bagla(k)
    return api_router
