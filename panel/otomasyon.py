# -*- coding: utf-8 -*-
"""Platform otomasyonu: sistemi tek bir otomatik akış olarak çalıştırır.

1. Otomatik yayın: GitHub'daki dal izlenir; yeni commit gelince değişen dosyalar (site/, panel/, themes/)
   sunucuya yazılır. Python dosyaları yazılmadan önce derlenir; biri bozuksa hiçbir dosya yazılmaz.
2. Alan adı otomasyonu: DNS sunucuya yönlenince alan adı cPanel'e takma alan adı olarak eklenir,
   AutoSSL başlatılır, sertifika gelince "Yayında" olur. cPanel bilgisi yoksa sahibe ne yapacağı bildirilir.
3. Sağlık takibi: platform sitesi, API ve yayındaki müşteri alan adları; erişim ve SSL süresi. Değişimde bildirim.
4. Firma yedekleri: her firmanın veritabanı günde bir kez ayrı yedeklenir (ana veritabanı governance'ta yedekleniyor).
5. Firma taramaları: anket, randevu hatırlatma, satış sonrası hatırlatma ve Google yorum isteği her firmada çalışır
   (zamanlayıcı yalnız ana veritabanında çalışıyordu).
6. Demo → satış: demo açanlara 3., 6. ve son gün SMS; süresi bitince bir kez daha. Bağlantı demo hesabını satın almaya çevirir.
7. Lisans yenileme: süre bitimine 30/14/7/3/1 gün kala ve bittiği gün firmaya SMS + e-posta.
8. Müşteri siteleri için IndexNow (Bing/Yandex) bildirimi.

Tüm ayarlar ana veritabanında app_settings {_id: "otomasyon"}; gizli değerler okunurken maskelenir.
"""
import asyncio
import gzip
import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import socket
import ssl
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from pathlib import Path

import requests
from bson import json_util
from fastapi import Depends, HTTPException, Request
from fastapi.responses import PlainTextResponse

import governance
import notify
import tenant

log = logging.getLogger("otomasyon")
HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://onlinekaydet.com"
SID = "otomasyon"

try:
    from zoneinfo import ZoneInfo
    TR = ZoneInfo("Europe/Istanbul")
except Exception:                                   # noqa: BLE001
    TR = timezone(timedelta(hours=3))

VARSAYILAN = {
    "anahtar": "",
    "yayin": {"acik": True, "repo": "ibrahimservis-hub/onlinekaydet", "dal": "main", "token": "",
              "son_sha": "1082c6be30df68526ced5af0bcf07fa80665598e", "son_kontrol": "", "son_sonuc": {}, "son_hata": "", "kilit": ""},
    "cpanel": {"host": "127.0.0.1", "port": 2083, "kullanici": "", "token": ""},
    "saglik": {"acik": True, "son": {}, "son_kontrol": ""},
    "yedek": {"acik": True, "sakla": 7, "son": ""},
    "firma_tarama": {"acik": True, "son": ""},
    "demo": {"acik": True},
    "lisans": {"acik": True},
    "indexnow": {"acik": True, "anahtar": "", "son": "", "ana_acik": True, "ana_alan": "onlinekaydet.com", "ana_son": {}},
}
GIZLI = (("yayin", "token"), ("cpanel", "token"))


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _dt(s):
    try:
        d = datetime.fromisoformat(str(s))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except Exception:                               # noqa: BLE001
        return None


def _gecti(s, saniye):
    d = _dt(s)
    return (not d) or (datetime.now(timezone.utc) - d).total_seconds() >= saniye


def _merge(a, b):
    out = dict(a)
    for k, v in (b or {}).items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


async def ayar(db):
    d = await db.main().app_settings.find_one({"_id": SID}, {"_id": 0}) or {}
    a = _merge(VARSAYILAN, d)
    degisti = {}
    if not a["anahtar"]:
        degisti["anahtar"] = a["anahtar"] = secrets.token_hex(24)
    if not a["indexnow"]["anahtar"]:
        degisti["indexnow.anahtar"] = a["indexnow"]["anahtar"] = secrets.token_hex(16)
    if degisti:
        await db.main().app_settings.update_one({"_id": SID}, {"$set": degisti}, upsert=True)
    return a


async def kaydet(db, yol, deger):
    await db.main().app_settings.update_one({"_id": SID}, {"$set": {yol: deger}}, upsert=True)


def maskeli(a):
    a = json.loads(json.dumps(a, default=str))
    a.pop("anahtar", None)
    for g, k in GIZLI:
        a[g][k] = ("••••" + a[g][k][-4:]) if a[g].get(k) else ""
    a["yayin"].pop("kilit", None)
    return a


def imza(anahtar, metin):
    return hmac.new(anahtar.encode(), str(metin).encode(), hashlib.sha256).hexdigest()[:20]


async def hesap_baglantisi(db, firma_id, sektor=""):
    """Satın alma sayfasına bu firmanın hesabıyla giden bağlantı (demo → satış, yenileme)."""
    a = await ayar(db)
    u = "%s/satin-al.html?h=%s.%s" % (SITE, firma_id, imza(a["anahtar"], firma_id))
    return u + ("&sektor=" + sektor if sektor else "")


async def hesap_coz(db, h):
    """h = firma_id.imza → firma_id (geçersizse boş)."""
    m = re.fullmatch(r"([A-Za-z0-9_-]{3,40})\.([a-f0-9]{20})", str(h or ""))
    if not m:
        return ""
    a = await ayar(db)
    return m.group(1) if hmac.compare_digest(imza(a["anahtar"], m.group(1)), m.group(2)) else ""


# ====================================================================== 1. OTOMATİK YAYIN
KOKLER = {"site": "docroot", "panel": "app", "themes": "themes"}
UZANTI = (".py", ".js", ".html", ".json", ".css", ".txt", ".svg", ".xml", ".webp", ".png", ".jpg", ".jpeg", ".woff2", ".mp4", ".webm", ".ico", ".webmanifest", ".b64")
HARIC = re.compile(r"^(panel/(backups|__pycache__|tmp|kariyer_cv)/|panel/firm_domains\.json$|.*\.bak-deploy$|.*/\.)")


def _hedef_kokler():
    return {"app": HERE, "themes": os.path.normpath(os.path.join(HERE, "..", "themes")),
            "docroot": os.path.normpath(os.path.join(HERE, "..", "onlinekaydet.com"))}


def yerel_yol(git_yol):
    """Depodaki yolu sunucudaki dosya yoluna çevirir; yayınlanmayacaksa None."""
    if HARIC.match(git_yol) or not git_yol.lower().endswith(UZANTI):
        return None
    ust, _, kalan = git_yol.partition("/")
    if ust not in KOKLER or not kalan or ".." in kalan.split("/"):
        return None
    kok = _hedef_kokler()[KOKLER[ust]]
    p = os.path.normpath(os.path.join(kok, *kalan.split("/")))
    return p if p.startswith(kok + os.sep) else None


def _get_dene(url, h, timeout, etiket):
    """GitHub isteği: geçici hatalarda (bağlantı, 5xx, zaman aşımı) en fazla 3 kez dener."""
    son = None
    for deneme in range(3):
        try:
            r = requests.get(url, headers=h, timeout=timeout)
        except requests.RequestException as e:
            son = RuntimeError("%s: bağlantı hatası (%s)" % (etiket, type(e).__name__))
        else:
            if r.status_code == 200:
                return r
            if r.status_code in (403, 429) and "rate limit" in r.text.lower():
                raise RuntimeError("GitHub istek sınırına takıldı. Ayarlar > Otomasyon'da GitHub erişim anahtarı (token) girin, ya da birkaç dakika bekleyin.")
            if r.status_code < 500 and r.status_code != 429:
                raise RuntimeError("%s: GitHub %s — %s" % (etiket, r.status_code, r.text[:160]))
            son = RuntimeError("%s: GitHub %s, yeniden denendi" % (etiket, r.status_code))
        if deneme < 2:
            time.sleep(2 * (deneme + 1))
    raise son


def _gh(a, yol, **kw):
    h = {"Accept": "application/vnd.github+json", "User-Agent": "onlinekaydet-yayin"}
    if a["yayin"].get("token"):
        h["Authorization"] = "Bearer " + a["yayin"]["token"]
    return _get_dene("https://api.github.com/repos/%s/%s" % (a["yayin"]["repo"], yol), h, 30, "GitHub").json()


def _agac(a, sha):
    t = _gh(a, "git/trees/%s?recursive=1" % sha)
    if t.get("truncated"):
        raise RuntimeError("Depo ağacı çok büyük (GitHub kısalttı)")
    return {x["path"]: x["sha"] for x in t.get("tree", []) if x.get("type") == "blob"}


def _ham(a, sha, yol):
    h = {"User-Agent": "onlinekaydet-yayin"}
    if a["yayin"].get("token"):
        h["Authorization"] = "Bearer " + a["yayin"]["token"]
    from urllib.parse import quote
    r = _get_dene("https://raw.githubusercontent.com/%s/%s/%s" % (a["yayin"]["repo"], sha, quote(yol)), h, 90, yol)
    return r.content


GORSEL = (".webp", ".png", ".jpg", ".jpeg", ".woff2", ".ico", ".mp4", ".webm")


def _eksik_gorsel(git_yol):
    """Depoda olup sunucuda bulunmayan görsel/yazı tipi dosyası: önceki bir yayında yazılamadıysa bir sonraki yayında tamamlanır."""
    if not git_yol.lower().endswith(GORSEL):
        return False
    lp = yerel_yol(git_yol)
    return bool(lp) and not os.path.isfile(lp)


def yayin_plani(a, eski, yeni):
    """İki commit arasında değişen, sunucuya yazılacak dosyalar: [(git_yol, yerel_yol)], silinenler."""
    e, y = _agac(a, eski), _agac(a, yeni)
    yaz = [(p, yerel_yol(p)) for p, s in y.items() if e.get(p) != s or _eksik_gorsel(p)]
    sil = [p for p in e if p not in y and yerel_yol(p)]
    return [(p, l) for p, l in yaz if l], sil


def _arsiv(a, sha, yollar):
    """Yayınlanacak dosyaları indirir: {depo_yolu: bayt}.
    Az dosya (<=150): her biri raw adresinden, 6 paralel istekle (hızlı; depo 400 MB olduğundan tümünü indirmek yavaş ve bellek yer).
    Çok dosya: depo arşivi akıtılır, yalnızca istenen dosyalar belleğe alınır."""
    yollar = list(dict.fromkeys(yollar))
    if len(yollar) <= 150:
        with ThreadPoolExecutor(6) as ex:
            return dict(zip(yollar, ex.map(lambda y: _ham(a, sha, y), yollar)))
    import tarfile
    h = {"Accept": "application/vnd.github+json", "User-Agent": "onlinekaydet-yayin"}
    if a["yayin"].get("token"):
        h["Authorization"] = "Bearer " + a["yayin"]["token"]
    istenen, dosyalar = set(yollar), {}
    r = requests.get("https://api.github.com/repos/%s/tarball/%s" % (a["yayin"]["repo"], sha), headers=h, stream=True, timeout=(15, 120))
    if r.status_code != 200:
        raise RuntimeError("GitHub arşivi: %s" % r.status_code)
    r.raw.decode_content = True
    with tarfile.open(fileobj=r.raw, mode="r|gz") as tf:
        for m in tf:
            if m.isfile():
                yol = m.name.partition("/")[2]          # GitHub: <sahip-depo-sha>/<yol>
                if yol in istenen:
                    dosyalar[yol] = tf.extractfile(m).read()
    return dosyalar


def yayin_uygula(a, sha, plan):
    """Dosyaları indirir, denetler, sonra hepsini yazar. Hata olursa hiçbir dosya yazılmaz."""
    paket = _arsiv(a, sha, [gp for gp, _ in plan])
    icerik = []
    for gp, lp in plan:
        if gp not in paket:
            raise RuntimeError("Arşivde dosya yok: %s" % gp)
        icerik.append(paket[gp])
    for (gp, lp), b in zip(plan, icerik):
        if lp.endswith(".py"):
            try:
                compile(b.decode("utf-8"), lp, "exec")
            except SyntaxError as ex:
                raise RuntimeError("Söz dizimi hatası %s: %s" % (gp, ex))
        elif lp.endswith(".json"):
            json.loads(b.decode("utf-8"))
    import shutil
    yazilan, yeniden = [], False
    for (gp, lp), b in zip(plan, icerik):
        os.makedirs(os.path.dirname(lp), exist_ok=True)
        if os.path.isfile(lp):
            with open(lp, "rb") as fh:
                if fh.read() == b:
                    continue
            yedek_dir = os.path.join(HERE, "backups", "yayin")
            os.makedirs(yedek_dir, exist_ok=True)
            shutil.copyfile(lp, os.path.join(yedek_dir, gp.replace("/", "__") + "." + time.strftime("%Y%m%d%H%M%S") + ".bak"))
        tmp = lp + ".tmp-yayin"
        with open(tmp, "wb") as fh:
            fh.write(b)
        os.replace(tmp, lp)
        yazilan.append(gp)
        if gp.startswith("panel/") and (gp.endswith(".py") or gp == "panel/themes.json"):
            yeniden = True
    if any(g.startswith("themes/") and g.endswith((".py", ".json")) for g in yazilan):
        try:                                        # tema üreticisi değişti: n* temalar arka planda yeniden üretilir
            import threading
            import tema_uret
            threading.Thread(target=tema_uret.uret, daemon=True).start()
        except Exception as ex:                     # noqa: BLE001
            log.warning("tema yeniden uretim: %s", ex)
    if yeniden:
        os.makedirs(os.path.join(HERE, "tmp"), exist_ok=True)
        with open(os.path.join(HERE, "tmp", "restart.txt"), "w") as fh:
            fh.write(_now())
    return yazilan, yeniden


def indexnow_ana(a, yazilan, docroot=None, post=None):
    """Yayında değişen sayfaları IndexNow ile Bing/Yandex'e hemen bildirir (platformun kendi alan adı).
    Yalnızca haritada (sitemap-*.xml) yer alan, yani dizinlenebilir sayfalar gider; önizleme/noindex sayfalar gitmez.
    Doğrulama dosyası (<anahtar>.txt) sitenin kök klasörüne yazılır."""
    from urllib.parse import urlparse
    ix = a["indexnow"]
    if not ix.get("acik") or not ix.get("ana_acik", True) or not ix.get("anahtar"):
        return {"durum": "kapali"}
    alan = ix.get("ana_alan") or "onlinekaydet.com"
    docroot = docroot or _hedef_kokler()["docroot"]
    if not os.path.isdir(docroot):
        return {"durum": "kok_yok"}
    anahtar = ix["anahtar"]
    kf = os.path.join(docroot, anahtar + ".txt")
    try:
        mevcut = open(kf, encoding="utf-8").read().strip() if os.path.isfile(kf) else ""
    except OSError:
        mevcut = ""
    if mevcut != anahtar:
        with open(kf, "w", encoding="utf-8") as fh:
            fh.write(anahtar)
    izinli = set()
    import glob as _glob
    for f in _glob.glob(os.path.join(docroot, "sitemap-*.xml")):
        if f.endswith(("-gorsel.xml", "-video.xml")):
            continue
        try:
            txt = open(f, encoding="utf-8").read()
        except OSError:
            continue
        for u in re.findall(r"<url><loc>([^<]+)</loc>", txt):
            izinli.add(urlparse(u).path or "/")
    urls = []
    for gp in yazilan:
        if gp.startswith("site/") and gp.endswith(".html") and "/" not in gp[5:]:
            yol = "/" if gp == "site/index.html" else "/" + gp[5:]
            if yol in izinli:
                urls.append("https://%s%s" % (alan, yol))
    if not urls:
        return {"durum": "degisen_yok"}
    body = {"host": alan, "key": anahtar, "keyLocation": "https://%s/%s.txt" % (alan, anahtar), "urlList": urls[:500]}
    r = (post or requests.post)("https://api.indexnow.org/indexnow", json=body, timeout=20)
    return {"durum": "gitti" if r.status_code in (200, 202) else "hata", "kod": r.status_code, "adet": len(body["urlList"])}


async def yayin_calistir(db, zorla=False):
    a = await ayar(db)
    y = a["yayin"]
    if not (y["acik"] or zorla):
        return {"durum": "kapali"}
    r = await db.main().app_settings.find_one_and_update(
        {"_id": SID, "$or": [{"yayin.kilit": {"$in": ["", None]}}, {"yayin.kilit": {"$lt": (datetime.now(timezone.utc) - timedelta(minutes=20)).isoformat()}},
                              {"yayin.kilit": {"$exists": False}}]},
        {"$set": {"yayin.kilit": _now(), "yayin.son_kontrol": _now()}})
    if not r:
        return {"durum": "baska_islem_suruyor"}
    try:
        bas = await asyncio.to_thread(_gh, a, "commits/" + y["dal"])
        sha = bas["sha"]
        if sha == y["son_sha"]:
            return {"durum": "guncel", "sha": sha[:8]}
        plan, sil = await asyncio.to_thread(yayin_plani, a, y["son_sha"], sha)
        yazilan, yeniden = await asyncio.to_thread(yayin_uygula, a, sha, plan)
        sonuc = {"sha": sha[:8], "mesaj": (bas.get("commit") or {}).get("message", "")[:140], "at": _now(),
                 "yazilan": len(yazilan), "ornek": yazilan[:12], "silinen_depoda": sil[:12], "yeniden_baslatma": yeniden}
        await db.main().app_settings.update_one({"_id": SID}, {"$set": {"yayin.son_sha": sha, "yayin.son_sonuc": sonuc, "yayin.son_hata": ""}})
        if yazilan:
            try:                                    # Google'a yayın bildirimi: sitemap + değişen sayfaların denetimi (arka planda)
                import gsc_auto
                kanca = getattr(gsc_auto, "YAYIN_SONRASI", None)
                if kanca:
                    asyncio.create_task(kanca(list(yazilan)))
            except Exception as ex:                 # noqa: BLE001
                log.warning("yayin sonrasi gsc: %s", ex)
            try:                                    # Bing/Yandex: değişen sayfalar IndexNow ile hemen bildirilir
                ixs = await asyncio.to_thread(indexnow_ana, a, list(yazilan))
                await kaydet(db, "indexnow.ana_son", {"at": _now(), **ixs})
            except Exception as ex:                 # noqa: BLE001
                log.warning("yayin sonrasi indexnow: %s", ex)
            await notify.notify_owner(db.main(), "Yayın tamam: %s · %d dosya%s" % (sha[:8], len(yazilan), " · uygulama yeniden başlıyor" if yeniden else ""), "yayin")
        return {"durum": "yayinlandi", **sonuc}
    except Exception as e:                          # noqa: BLE001
        msg = (str(e) or type(e).__name__)[:300]
        onceki = (await ayar(db))["yayin"].get("son_hata")
        await kaydet(db, "yayin.son_hata", msg)
        if onceki != msg:
            await notify.notify_owner(db.main(), "Otomatik yayın durdu: " + msg[:160], "yayin")
        return {"durum": "hata", "hata": msg}
    finally:
        await kaydet(db, "yayin.kilit", "")


# ====================================================================== 2. ALAN ADI OTOMASYONU (cPanel)
def _cp(a, yol, params=None):
    c = a["cpanel"]
    if not (c.get("kullanici") and c.get("token")):
        raise RuntimeError("cPanel bilgisi girilmemiş")
    host = c.get("host") or "127.0.0.1"
    yerel = host in ("127.0.0.1", "localhost")
    r = requests.get("https://%s:%s/%s" % (host, int(c.get("port") or 2083), yol), params=params or {},
                     headers={"Authorization": "cpanel %s:%s" % (c["kullanici"], c["token"])}, timeout=40, verify=not yerel)
    if r.status_code != 200:
        raise RuntimeError("cPanel %s" % r.status_code)
    return r.json()


def cp_uapi(a, modul, islev, **p):
    j = _cp(a, "execute/%s/%s" % (modul, islev), p)
    if not j.get("status"):
        raise RuntimeError("; ".join(j.get("errors") or ["cPanel hatası"])[:200])
    return j.get("data")


def cp_takma_ekle(a, alan):
    j = _cp(a, "json-api/cpanel", {"cpanel_jsonapi_user": a["cpanel"]["kullanici"], "cpanel_jsonapi_apiversion": 2,
                                   "cpanel_jsonapi_module": "Park", "cpanel_jsonapi_func": "park", "domain": alan})
    res = (j.get("cpanelresult") or {})
    d = (res.get("data") or [{}])[0]
    if res.get("error") or not int(d.get("result") or 0):
        raise RuntimeError((res.get("error") or d.get("reason") or "takma alan adı eklenemedi")[:200])


def cp_alanlar(a):
    d = cp_uapi(a, "DomainInfo", "list_domains") or {}
    return set([d.get("main_domain") or ""] + list(d.get("addon_domains") or []) + list(d.get("parked_domains") or []) + list(d.get("sub_domains") or []))


def cp_ssl(a):
    """alan adı → sertifika bitiş (epoch)"""
    out = {}
    for x in cp_uapi(a, "SSL", "installed_hosts") or []:
        bit = ((x.get("certificate") or {}).get("not_after")) or 0
        for d in (x.get("certificate") or {}).get("domains") or x.get("domains") or []:
            out[str(d).lower()] = max(int(bit or 0), out.get(str(d).lower(), 0))
    return out


def ssl_kalan_gun(host, port=443):
    """Canlı sertifikanın bitimine kalan gün; bağlanılamazsa None."""
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, port), timeout=10) as s:
            with ctx.wrap_socket(s, server_hostname=host) as ss:
                na = ss.getpeercert().get("notAfter")
        return int((ssl.cert_time_to_seconds(na) - time.time()) // 86400)
    except Exception:                               # noqa: BLE001
        return None


ASAMA = {"dns": "DNS bekleniyor", "alias": "Alan adı ekleniyor", "ssl": "SSL bekleniyor", "tamam": "Yayında", "elle": "cPanel'de eklenmeli"}


async def alan_adi_ilerlet(db, d, a=None, cp=None):
    """Tek alan adını bir adım ilerletir; firm_domains.oto alanına yazar."""
    import domains as _dm
    a = a or await ayar(db)
    oto = dict(d.get("oto") or {})
    st = await asyncio.to_thread(_dm.dns_state, d["domain"])
    oto["dns"] = bool(st["root"]["ok"])
    yeni_durum = d.get("status")
    if not oto["dns"]:
        oto["asama"] = "dns"
    else:
        if yeni_durum == "beklemede":
            yeni_durum = "yayinda"
        cp_var = bool(a["cpanel"].get("kullanici") and a["cpanel"].get("token"))
        if cp_var:
            try:
                if cp is None:
                    cp = {"alanlar": await asyncio.to_thread(cp_alanlar, a), "ssl": await asyncio.to_thread(cp_ssl, a)}
                if d["domain"] not in cp["alanlar"]:
                    await asyncio.to_thread(cp_takma_ekle, a, d["domain"])
                    cp["alanlar"].add(d["domain"])
                    oto["alias_at"] = _now()
                    try:
                        await asyncio.to_thread(cp_uapi, a, "SSL", "start_autossl_check")
                        oto["autossl_at"] = _now()
                    except Exception as e:          # noqa: BLE001
                        oto["hata"] = "AutoSSL: " + str(e)[:120]
                oto["alias"] = True
                bit = cp["ssl"].get(d["domain"]) or cp["ssl"].get("www." + d["domain"])
                if bit:
                    oto["ssl"], oto["ssl_bitis"] = True, datetime.fromtimestamp(bit, timezone.utc).isoformat()
                    oto["asama"] = "tamam"
                else:
                    oto["ssl"], oto["asama"] = False, "ssl"
                    if _gecti(oto.get("autossl_at"), 6 * 3600):
                        try:
                            await asyncio.to_thread(cp_uapi, a, "SSL", "start_autossl_check")
                            oto["autossl_at"] = _now()
                        except Exception:           # noqa: BLE001
                            pass
                oto.pop("hata", None) if oto.get("asama") == "tamam" else None
            except Exception as e:                  # noqa: BLE001
                oto["hata"] = str(e)[:200]
                oto["asama"] = oto.get("asama") or "alias"
        else:
            kalan = await asyncio.to_thread(ssl_kalan_gun, d["domain"])
            if kalan is not None and kalan > 0:
                oto["ssl"], oto["asama"] = True, "tamam"
            else:
                oto["asama"] = "elle"
                if not oto.get("elle_bildirim"):
                    oto["elle_bildirim"] = _now()
                    await notify.notify_owner(db.main(), "%s DNS'i sunucuya yönlendi. cPanel > Alan Adları'na takma alan adı olarak ekleyin "
                                                         "ya da Sahip paneli > Otomasyon'a cPanel bilgisini girin, gerisi kendiliğinden yapılır." % d["domain"], "alanadi")
    if oto.get("asama") == "tamam" and (d.get("oto") or {}).get("asama") != "tamam":
        await notify.notify_owner(db.main(), "%s yayında (https hazır) · %s" % (d["domain"], d.get("firm_name", "")), "alanadi")
    oto["kontrol"] = _now()
    await db.main().firm_domains.update_one({"domain": d["domain"]}, {"$set": {"oto": oto, "status": yeni_durum, "checked_at": _now(), "dns": st}})
    if yeni_durum != d.get("status"):
        await _dm.write_map(db)
    return {**d, "oto": oto, "status": yeni_durum}


async def alan_adlari_tara(db):
    a = await ayar(db)
    rows = await db.main().firm_domains.find({"status": {"$ne": "kapali"}}, {"_id": 0}).to_list(500)
    bekleyen = [r for r in rows if (r.get("oto") or {}).get("asama") != "tamam" or _gecti((r.get("oto") or {}).get("kontrol"), 12 * 3600)]
    if not bekleyen:
        return 0
    cp = None
    if a["cpanel"].get("kullanici") and a["cpanel"].get("token"):
        try:
            cp = {"alanlar": await asyncio.to_thread(cp_alanlar, a), "ssl": await asyncio.to_thread(cp_ssl, a)}
        except Exception as e:                      # noqa: BLE001
            log.warning("cPanel: %s", e)
    for d in bekleyen[:40]:
        if (d.get("oto") or {}).get("asama") != "tamam" and not _gecti((d.get("oto") or {}).get("kontrol"), 240):
            continue
        try:
            await alan_adi_ilerlet(db, d, a, cp)
        except Exception as e:                      # noqa: BLE001
            log.warning("alan adı %s: %s", d.get("domain"), e)
    return len(bekleyen)


# ====================================================================== 3. SAĞLIK TAKİBİ
def _http_kontrol(url):
    t = time.time()
    try:
        r = requests.get(url, timeout=20, allow_redirects=True, headers={"User-Agent": "onlinekaydet-saglik"})
        return {"ok": r.status_code < 400, "kod": r.status_code, "ms": int((time.time() - t) * 1000)}
    except Exception as e:                          # noqa: BLE001
        return {"ok": False, "kod": 0, "hata": str(e)[:120], "ms": int((time.time() - t) * 1000)}


async def saglik_calistir(db, zorla=False):
    a = await ayar(db)
    s = a["saglik"]
    if not (s["acik"] or zorla) or (not zorla and not _gecti(s.get("son_kontrol"), 15 * 60)):
        return None
    await kaydet(db, "saglik.son_kontrol", _now())
    hedef = {"onlinekaydet.com": SITE + "/", "API": SITE + "/api/public/campaign"}
    async for d in db.main().firm_domains.find({"status": "yayinda"}, {"_id": 0, "domain": 1}):
        hedef[d["domain"]] = "https://%s/" % d["domain"]
    eski = s.get("son") or {}
    yeni, uyari = {}, []
    for ad, url in list(hedef.items())[:120]:
        r = await asyncio.to_thread(_http_kontrol, url)
        host = url.split("/")[2]
        r["ssl_gun"] = await asyncio.to_thread(ssl_kalan_gun, host)
        o = eski.get(ad.replace(".", "·")) or {}
        r["ardisik_hata"] = 0 if r["ok"] else int(o.get("ardisik_hata") or 0) + 1
        r["at"] = _now()
        r["url"] = url
        if r["ardisik_hata"] == 2:
            uyari.append("ERİŞİLEMİYOR: %s (%s)" % (ad, r.get("kod") or r.get("hata", "")))
        if r["ok"] and int(o.get("ardisik_hata") or 0) >= 2:
            uyari.append("Yeniden açıldı: %s" % ad)
        if r["ssl_gun"] is not None and r["ssl_gun"] <= 10 and _gecti(o.get("ssl_uyari"), 86400):
            r["ssl_uyari"] = _now()
            uyari.append("SSL bitiyor: %s · %d gün kaldı" % (ad, r["ssl_gun"]))
        else:
            r["ssl_uyari"] = o.get("ssl_uyari", "")
        yeni[ad.replace(".", "·")] = r
    await kaydet(db, "saglik.son", yeni)
    for u in uyari:
        await notify.notify_owner(db.main(), u, "saglik")
    return yeni


# ====================================================================== 4. FİRMA YEDEKLERİ
def yedek_klasor(dbname):
    return Path(governance.BACKUP_DIR) / "firmalar" / re.sub(r"[^A-Za-z0-9_]", "", dbname)


async def firma_yedekle(fdb, dbname, tur="oto"):
    k = yedek_klasor(dbname)
    k.mkdir(parents=True, exist_ok=True)
    ad = "backup-%s-%s.ndjson.gz" % (datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S"), tur)
    tmp = k / (ad + ".tmp")
    f = gzip.open(tmp, "wt", encoding="utf-8", compresslevel=5)
    say = {}
    try:
        await asyncio.to_thread(f.write, json.dumps({"meta": {"version": 1, "created_at": _now(), "kind": tur, "db": dbname}}) + "\n")
        for c in sorted(await fdb.list_collection_names()):
            if c.startswith("system."):
                continue
            n, cur = 0, fdb[c].find({})
            while True:
                docs = await cur.to_list(300)
                if not docs:
                    break
                await asyncio.to_thread(lambda docs=docs, c=c: f.write("".join(json_util.dumps({"c": c, "d": x}) + "\n" for x in docs)))
                n += len(docs)
            say[c] = n
    finally:
        await asyncio.to_thread(f.close)
    tmp.replace(k / ad)
    return {"ad": ad, "koleksiyon": say}


def firma_yedekleri(dbname):
    k = yedek_klasor(dbname)
    if not k.exists():
        return []
    return [{"ad": p.name, "boyut": p.stat().st_size, "at": datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).isoformat()}
            for p in sorted(k.glob("backup-*.ndjson.gz"), reverse=True)]


async def yedekler_calistir(db):
    a = await ayar(db)
    y = a["yedek"]
    if not y["acik"] or not _gecti(y.get("son"), 20 * 3600):
        return None
    await kaydet(db, "yedek.son", _now())
    n = 0
    async for f in db.main().firms.find({"status": {"$ne": "silindi"}, "demo": {"$ne": True}}, {"_id": 0, "db": 1, "name": 1}):
        try:
            await firma_yedekle(db.firm(f["db"]), f["db"])
            for eski in firma_yedekleri(f["db"])[int(y.get("sakla") or 7):]:
                if "-oto." in eski["ad"]:
                    (yedek_klasor(f["db"]) / eski["ad"]).unlink(missing_ok=True)
            n += 1
        except Exception as e:                      # noqa: BLE001
            await notify.notify_owner(db.main(), "Firma yedeği alınamadı (%s): %s" % (f.get("name", ""), str(e)[:120]), "backup")
        await asyncio.sleep(0)
    return n


async def firma_geri_yukle(db, dbname, ad):
    if not re.fullmatch(r"backup-[0-9A-Za-z_\-]+\.ndjson\.gz", ad):
        raise HTTPException(400, "Geçersiz yedek adı")
    p = yedek_klasor(dbname) / ad
    if not p.exists():
        raise HTTPException(404, "Yedek yok")
    fdb = db.firm(dbname)
    oncesi = await firma_yedekle(fdb, dbname, "geri-yukleme-oncesi")
    gruplar = {}
    with gzip.open(p, "rt", encoding="utf-8") as fh:
        for line in fh:
            o = json_util.loads(line)
            if "meta" not in o:
                gruplar.setdefault(o["c"], []).append(o["d"])
    for c, docs in gruplar.items():
        await fdb[c].delete_many({})
        if docs:
            await fdb[c].insert_many(docs)
    return {"ok": True, "geri_yuklenen": {c: len(d) for c, d in gruplar.items()}, "oncesi": oncesi["ad"]}


# ====================================================================== 5. FİRMA TARAMALARI (anket, hatırlatma, yorum)
async def _yorum_iste(db):
    """Firma ankete kapalıysa: biten işin müşterisine Google yorum bağlantısı (bir kez). Firma ayarı: growth.google_review_url + reminders.kinds.review."""
    g = await db.app_settings.find_one({"_id": "growth"}, {"_id": 0}) or {}
    url = (g.get("google_review_url") or "").strip()
    if not url or not ((g.get("reminders") or {}).get("kinds") or {}).get("review", True) or g.get("yorum_iste") is False:
        return 0
    cfg = await notify.get_settings(db)
    if cfg.get("provider") == "none" and not cfg.get("wa_cloud"):
        return 0
    c = cfg["customer"]
    if c.get("enabled") and (c.get("events") or {}).get("survey"):
        return 0                                     # anket açık: yorum bağlantısı anketten sonra gidiyor
    glb = await db.app_settings.find_one({"_id": "global"}, {"_id": 0, "company_name": 1}) or {}
    firma = glb.get("company_name") or ""
    now = datetime.now(timezone.utc)
    n = 0
    q = {"status": {"$in": ["tamamlandi", "faturalandi"]}, "yorum_istendi": {"$exists": False},
         "completed_at": {"$gte": (now - timedelta(days=2)).isoformat(), "$lte": (now - timedelta(hours=3)).isoformat()}}
    yerel = datetime.now(TR)
    if yerel.hour < 10 or yerel.hour >= 21:
        return 0
    isler = await db.service_jobs.find(q, {"_id": 0, "id": 1, "customer_name": 1, "customer_phone": 1, "survey": 1}).limit(30).to_list(30)
    for j in isler:
        await db.service_jobs.update_one({"id": j["id"]}, {"$set": {"yorum_istendi": _now()}})
        if (j.get("survey") or {}).get("rating", 5) < 4 or not notify.norm_msisdn(j.get("customer_phone") or ""):
            continue
        ad = (j.get("customer_name") or "").split(" ")[0]
        metin = "Merhaba %s, %s olarak hizmetimizden memnun kaldıysanız Google'da birkaç kelime yazar mısınız? %s" % (ad, firma or "ekibimiz", url)
        await notify.send(db, c.get("channel") or "sms", j["customer_phone"], metin, kind="yorum_iste", ref=j["id"], cfg=cfg)
        n += 1
    bugun, dun = yerel.date().isoformat(), (yerel.date() - timedelta(days=1)).isoformat()
    for b in await db.bookings.find({"stage": "tamamlandi", "date": {"$in": [bugun, dun]}, "yorum_istendi": {"$exists": False}},
                                    {"_id": 0, "id": 1, "name": 1, "phone": 1, "date": 1}).limit(30).to_list(30):
        if b.get("date") == bugun and yerel.hour < 18:
            continue
        await db.bookings.update_one({"id": b["id"]}, {"$set": {"yorum_istendi": _now()}})
        if not notify.norm_msisdn(b.get("phone") or ""):
            continue
        ad = (b.get("name") or "").split(" ")[0]
        metin = "Merhaba %s, bugün bizi tercih ettiğiniz için teşekkürler. Memnun kaldıysanız Google'da yorum yazar mısınız? %s" % (ad, url)
        await notify.send(db, c.get("channel") or "sms", b["phone"], metin, kind="yorum_iste", ref=b["id"], cfg=cfg)
        n += 1
    return n


async def firma_taramalari(db, router):
    a = await ayar(db)
    ft = a["firma_tarama"]
    if not ft["acik"] or not _gecti(ft.get("son"), 9 * 60):
        return None
    await kaydet(db, "firma_tarama.son", _now())
    simdi = _now()
    tz = governance.notify_tz()
    n = 0
    async for f in db.main().firms.find({"status": {"$nin": ["silindi", "askida"]}}, {"_id": 0, "db": 1, "expires_at": 1}):
        if f.get("expires_at") and f["expires_at"] < simdi:
            continue
        tok = tenant.set_firm(f["db"])
        try:
            await notify.survey_sweep(db)
            await notify.reminder_sweep(db, tz)
            fn = getattr(router, "growth_run_reminders", None)
            if fn:
                await fn()
            await _yorum_iste(db)
            try:
                import bildirim as _bl
                await _bl.otomatik_tara(db)
            except Exception as e:                  # noqa: BLE001
                log.warning("otomatik mesaj %s: %s", f.get("db"), e)
            n += 1
        except Exception as e:                      # noqa: BLE001
            log.warning("firma taraması %s: %s", f.get("db"), e)
        finally:
            tenant.reset(tok)
        await asyncio.sleep(0)
    return n


# ====================================================================== 6–7. DEMO → SATIŞ, LİSANS YENİLEME
async def _sms_ok(db):
    cfg = await notify.get_settings(db.main())
    return cfg if (cfg.get("provider") != "none" or cfg.get("wa_cloud")) else None


async def _bir_kez(db, kind, ref):
    return not await db.main().outbox.find_one({"kind": kind, "ref": ref, "status": "sent"})


async def demo_hatirlat(db):
    a = await ayar(db)
    if not a["demo"]["acik"]:
        return 0
    cfg = await _sms_ok(db)
    if not cfg or not (8 <= datetime.now(TR).hour < 21):
        return 0
    import site_kampanya
    try:
        hediye = await site_kampanya.hediye(db)
    except Exception:                               # noqa: BLE001
        hediye = None
    if isinstance(hediye, dict) and hediye.get("ad"):
        _y = int(hediye.get("yil") or 1)
        kamp = (" %s: yıllık lisansa %d yıl hediye." % (hediye["ad"], _y)) if hediye.get("sure") == "yillik" else (" %s: 2 yıllık lisansa %d yıl hediye." % (hediye["ad"], _y))
    else:
        kamp = ""
    simdi = datetime.now(timezone.utc)
    n = 0
    async for f in db.main().firms.find({"demo": True, "status": {"$ne": "silindi"}, "demo_phone": {"$nin": ["", None]}},
                                        {"_id": 0, "id": 1, "demo_phone": 1, "contact_name": 1, "created_at": 1, "expires_at": 1, "sector": 1}):
        ac, bit = _dt(f.get("created_at")), _dt(f.get("expires_at"))
        if not ac or not bit:
            continue
        gun = (simdi - ac).total_seconds() / 86400
        kalan = (bit - simdi).total_seconds() / 86400
        if kalan < -3:
            continue
        link = await hesap_baglantisi(db, f["id"], f.get("sector") or "")
        ad = (f.get("contact_name") or "").split(" ")[0]
        adim = None
        uzun = (bit - ac).total_seconds() / 86400 > 20          # kampanyalı ücretsiz dönem (aylarca); kısa demo değil
        if uzun:
            tarih = bit.astimezone(TR).strftime("%d.%m.%Y")
            if kalan <= 0:
                adim = ("demo_bitti", "Merhaba %s, OnlineKaydet ücretsiz kullanım döneminiz doldu. Kayıtlarınız duruyor; paketinizi seçip kaldığınız yerden devam edin: %s" % (ad, link))
            elif kalan <= 1:
                adim = ("demo_son", "Merhaba %s, ücretsiz kullanım döneminizin son günü. Kesinti olmaması için paketinizi seçin: %s" % (ad, link))
            elif kalan <= 7:
                adim = ("demo_k7", "Merhaba %s, OnlineKaydet ücretsiz kullanımınız %s tarihinde bitiyor. Sonrası paket fiyatıyla devam eder; paketinizi şimdi seçebilirsiniz: %s" % (ad, tarih, link))
            elif kalan <= 30:
                adim = ("demo_k30", "Merhaba %s, OnlineKaydet ücretsiz kullanımınızın bitmesine 1 ay kaldı (%s). Sorunuz varsa bu mesaja yanıt verin. Paketinizi seçmek için: %s" % (ad, tarih, link))
            elif 3 <= gun < 10:
                adim = ("demo_g3", "Merhaba %s, OnlineKaydet hesabınız %s tarihine kadar ücretsiz açık. Kendi müşteri ve ürünlerinizi ekleyebilirsiniz; örnek kayıtları silmek ve kurulum için bu mesaja yanıt verin." % (ad, tarih))
        elif kalan <= 0:
            adim = ("demo_bitti", "Merhaba %s, OnlineKaydet deneme süreniz doldu. Girdiğiniz kayıtlar duruyor; paket alırsanız kaldığınız yerden devam edersiniz:%s %s" % (ad, kamp, link))
        elif kalan <= 1:
            adim = ("demo_son", "Merhaba %s, deneme sürenizin son günü. Kayıtlarınızı kaybetmeden devam etmek için paketinizi seçin:%s %s" % (ad, kamp, link))
        elif gun >= 6:
            adim = ("demo_g6", "Merhaba %s, deneme sürenizin bitmesine 1 gün kaldı. Sorunuz varsa bu mesaja yanıt verin, kurulumu birlikte yapalım. Devam etmek için: %s" % (ad, link))
        elif gun >= 3:
            adim = ("demo_g3", "Merhaba %s, OnlineKaydet denemeniz nasıl gidiyor? Müşteri ve servis kayıtlarını ekleyip sitenizi önizleyebilirsiniz. Yardım için bu mesaja yanıt verin." % ad)
        if adim and await _bir_kez(db, adim[0], f["id"]):
            await notify.send(db.main(), "sms", f["demo_phone"], adim[1], kind=adim[0], ref=f["id"], cfg=cfg)
            n += 1
    return n


LISANS_GUN = (30, 14, 7, 3, 1)


async def lisans_hatirlat(db):
    a = await ayar(db)
    if not a["lisans"]["acik"] or not (9 <= datetime.now(TR).hour < 20):
        return 0
    cfg = await notify.get_settings(db.main())
    sms = cfg.get("provider") != "none"
    simdi = datetime.now(timezone.utc)
    n = 0
    async for f in db.main().firms.find({"demo": {"$ne": True}, "status": {"$nin": ["silindi"]}, "expires_at": {"$nin": ["", None]}},
                                        {"_id": 0, "id": 1, "name": 1, "phone": 1, "login_email": 1, "expires_at": 1, "sector": 1}):
        bit = _dt(f["expires_at"])
        if not bit:
            continue
        kalan = (bit - simdi).total_seconds() / 86400
        hedef = next((g for g in LISANS_GUN if g - 1 < kalan <= g), None)
        if kalan <= 0 and kalan > -2:
            hedef = 0
        if hedef is None:
            continue
        kind, ref = "lisans_%d" % hedef, "%s:%s" % (f["id"], f["expires_at"][:10])
        if not await _bir_kez(db, kind, ref):
            continue
        link = await hesap_baglantisi(db, f["id"], f.get("sector") or "")
        tarih = bit.astimezone(TR).strftime("%d.%m.%Y")
        metin = ("OnlineKaydet lisansınızın süresi bugün doldu. Panel ve siteniz kapanmadan yenilemek için: %s" % link) if hedef == 0 else \
                ("OnlineKaydet lisansınız %s tarihinde bitiyor (%d gün). Kesinti olmaması için şimdi yenileyebilirsiniz: %s" % (tarih, hedef, link))
        gitti = False
        if sms and notify.norm_msisdn(f.get("phone") or ""):
            r = await notify.send(db.main(), "sms", f["phone"], metin, kind=kind, ref=ref, cfg=cfg)
            gitti = gitti or r.get("status") == "sent"
        if f.get("login_email") and "@demo." not in f["login_email"] and (cfg.get("smtp", {}).get("host") or cfg.get("mail_api")):
            r = await notify.send(db.main(), "email", f["login_email"], "Merhaba %s,\n\n%s\n\nOnlineKaydet" % (f.get("name", ""), metin),
                                  subject="Lisans yenileme hatırlatması", kind=kind, ref=ref, cfg=cfg)
            gitti = gitti or r.get("status") == "sent"
        n += 1 if gitti else 0
    return n


# ====================================================================== 8. INDEXNOW (müşteri siteleri)
async def indexnow_calistir(db):
    a = await ayar(db)
    ix = a["indexnow"]
    if not ix["acik"] or not _gecti(ix.get("son"), 24 * 3600):
        return None
    await kaydet(db, "indexnow.son", _now())
    n = 0
    async for d in db.main().firm_domains.find({"status": "yayinda"}, {"_id": 0, "domain": 1}):
        dom = d["domain"]
        try:
            r = await asyncio.to_thread(requests.get, "https://%s/sitemap.xml" % dom, timeout=20)
            urls = re.findall(r"<loc>([^<]+)</loc>", r.text)[:500] if r.status_code == 200 else []
            if not urls:
                continue
            body = {"host": dom, "key": ix["anahtar"], "keyLocation": "https://%s/%s.txt" % (dom, ix["anahtar"]), "urlList": urls}
            await asyncio.to_thread(requests.post, "https://api.indexnow.org/indexnow", json=body, timeout=20)
            n += 1
        except Exception as e:                      # noqa: BLE001
            log.warning("indexnow %s: %s", dom, e)
    return n


# ====================================================================== KAYIT
def register(api_router, db, deps):
    require_admin = deps["require_admin"]

    def sahip_mi():
        if tenant.current():
            raise HTTPException(403, "Yalnızca platform sahibi")

    async def hook(_db):
        for ad, fn in (("yayin", lambda: yayin_calistir(db)), ("alanadi", lambda: alan_adlari_tara(db)), ("saglik", lambda: saglik_calistir(db)),
                       ("yedek", lambda: yedekler_calistir(db)), ("firma", lambda: firma_taramalari(db, api_router)),
                       ("demo", lambda: demo_hatirlat(db)), ("lisans", lambda: lisans_hatirlat(db)), ("indexnow", lambda: indexnow_calistir(db))):
            try:
                await fn()
            except Exception as e:                  # noqa: BLE001
                log.warning("otomasyon %s: %s", ad, e)

    governance.HOOKS.append(hook)
    api_router.otomasyon_hesap_coz = lambda h: hesap_coz(db, h)
    api_router.otomasyon_alan_ilerlet = lambda d: alan_adi_ilerlet(db, d)

    @api_router.get("/admin/otomasyon")
    async def o_get(_: dict = Depends(require_admin)):
        sahip_mi()
        a = await ayar(db)
        return {"ayar": maskeli(a), "asama": ASAMA, "cron_anahtar": imza(a["anahtar"], "cron")}

    @api_router.get("/public/otomasyon/cron")
    async def o_cron(k: str = ""):
        """cPanel Cron'dan 5 dakikada bir çağrılır: uygulamayı uyanık tutar ve yayını (GitHub) kontrol edip uygular.
        Diğer otomatik işler (sağlık, yedek, hatırlatma) arka planda kendi aralıklarıyla çalışır."""
        a = await ayar(db)
        if not hmac.compare_digest(k or "x", imza(a["anahtar"], "cron")):
            raise HTTPException(403, "Yetkisiz")
        try:
            y = await yayin_calistir(db)
        except Exception as e:                      # noqa: BLE001
            y = {"durum": "hata", "hata": str(e)[:160]}
        asyncio.create_task(hook(db))
        return {"ok": True, "yayin": y.get("durum"), "sha": y.get("sha", "")}

    @api_router.put("/admin/otomasyon")
    async def o_put(body: dict, _: dict = Depends(require_admin)):
        sahip_mi()
        a = await ayar(db)
        izin = {"yayin": ("acik", "repo", "dal", "token", "son_sha"), "cpanel": ("host", "port", "kullanici", "token"), "saglik": ("acik",),
                "yedek": ("acik", "sakla"), "firma_tarama": ("acik",), "demo": ("acik",), "lisans": ("acik",), "indexnow": ("acik", "ana_acik")}
        set_ = {}
        for g, alanlar in izin.items():
            for k in alanlar:
                if k not in (body.get(g) or {}):
                    continue
                v = body[g][k]
                if (g, k) in GIZLI and (not v or str(v).startswith("••••")):
                    continue
                if k in ("acik", "ana_acik"):
                    v = bool(v)
                elif k in ("port", "sakla"):
                    v = max(1, min(65535, int(v or 0)))
                elif k == "son_sha":
                    v = str(v).strip()
                    if not re.fullmatch(r"[0-9a-f]{40}", v):
                        raise HTTPException(422, "Commit kimliği 40 karakterlik tam SHA olmalı")
                elif k == "repo":
                    v = str(v).strip()
                    if not re.fullmatch(r"[\w.-]+/[\w.-]+", v):
                        raise HTTPException(422, "Depo sahip/ad biçiminde olmalı")
                else:
                    v = str(v).strip()[:200]
                set_["%s.%s" % (g, k)] = v
        if set_:
            await db.main().app_settings.update_one({"_id": SID}, {"$set": set_}, upsert=True)
        return {"ayar": maskeli(await ayar(db))}

    @api_router.post("/admin/otomasyon/yayin")
    async def o_yayin(_: dict = Depends(require_admin)):
        sahip_mi()
        return await yayin_calistir(db, zorla=True)

    @api_router.post("/admin/otomasyon/saglik")
    async def o_saglik(_: dict = Depends(require_admin)):
        sahip_mi()
        return {"son": await saglik_calistir(db, zorla=True)}

    @api_router.post("/admin/otomasyon/cpanel-test")
    async def o_cptest(_: dict = Depends(require_admin)):
        sahip_mi()
        a = await ayar(db)
        try:
            al = await asyncio.to_thread(cp_alanlar, a)
            sl = await asyncio.to_thread(cp_ssl, a)
            return {"ok": True, "alan_sayisi": len([x for x in al if x]), "ssl_sayisi": len(sl)}
        except Exception as e:                      # noqa: BLE001
            return {"ok": False, "hata": str(e)[:200]}

    @api_router.post("/admin/domains/{domain}/otomatik")
    async def o_alan(domain: str, _: dict = Depends(require_admin)):
        sahip_mi()
        import domains as _dm
        d = await db.main().firm_domains.find_one({"domain": _dm.norm_domain(domain)}, {"_id": 0})
        if not d:
            raise HTTPException(404, "Alan adı kayıtlı değil")
        r = await alan_adi_ilerlet(db, d)
        return {"domain": r["domain"], "status": r["status"], "oto": r["oto"], "asama": ASAMA.get(r["oto"].get("asama"), "")}

    @api_router.post("/admin/otomasyon/calistir/{ne}")
    async def o_calistir(ne: str, _: dict = Depends(require_admin)):
        sahip_mi()
        fn = {"demo": demo_hatirlat, "lisans": lisans_hatirlat, "alanadi": alan_adlari_tara, "indexnow": indexnow_calistir}.get(ne)
        if ne == "firma":
            await kaydet(db, "firma_tarama.son", "")
            return {"sonuc": await firma_taramalari(db, api_router)}
        if ne == "yedek":
            await kaydet(db, "yedek.son", "")
            return {"sonuc": await yedekler_calistir(db)}
        if not fn:
            raise HTTPException(404, "Bilinmeyen iş")
        if ne == "indexnow":
            await kaydet(db, "indexnow.son", "")
        return {"sonuc": await fn(db)}

    @api_router.get("/admin/firms/{fid}/yedekler")
    async def o_yedekler(fid: str, _: dict = Depends(require_admin)):
        sahip_mi()
        f = await db.main().firms.find_one({"id": fid}, {"_id": 0, "db": 1})
        if not f:
            raise HTTPException(404, "Firma yok")
        return {"yedekler": firma_yedekleri(f["db"])}

    @api_router.post("/admin/firms/{fid}/yedekler")
    async def o_yedek_al(fid: str, _: dict = Depends(require_admin)):
        sahip_mi()
        f = await db.main().firms.find_one({"id": fid}, {"_id": 0, "db": 1})
        if not f:
            raise HTTPException(404, "Firma yok")
        return await firma_yedekle(db.firm(f["db"]), f["db"], "elle")

    @api_router.post("/admin/firms/{fid}/yedekler/{ad}/geri-yukle")
    async def o_geri(fid: str, ad: str, body: dict, _: dict = Depends(require_admin)):
        sahip_mi()
        if body.get("onay") != "GERİ YÜKLE":
            raise HTTPException(422, "Onay için GERİ YÜKLE yazın")
        f = await db.main().firms.find_one({"id": fid}, {"_id": 0, "db": 1})
        if not f:
            raise HTTPException(404, "Firma yok")
        return await firma_geri_yukle(db, f["db"], ad)

    @api_router.get("/public/indexnow-key")
    async def o_ix(request: Request):
        """Müşteri alan adından /<anahtar>.txt isteği buraya yönlendirilir (hosted-site)."""
        a = await ayar(db)
        return PlainTextResponse(a["indexnow"]["anahtar"])

    async def indexnow_anahtari():
        return (await ayar(db))["indexnow"]["anahtar"]

    api_router.otomasyon_indexnow_anahtari = indexnow_anahtari
