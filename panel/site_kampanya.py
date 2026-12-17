"""Ana sayfa ve fiyat sayfasındaki kampanya şeridi/sayacı.

- Kampanyalar ana veritabanında (campaigns) tutulur; sahip panelinden düzenlenir.
- /public/campaign o an geçerli kampanyayı döndürür; süre dolunca bir sonraki otomatik gelir.
- Hiçbiri geçerli değilse sürekli (always) kampanya gösterilir.
"""
import re
import uuid
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, Depends

TR = timezone(timedelta(hours=3))
OFFER = "İlk 6 ay ücretsiz, kurulum ücreti yok"
ALANLAR = ("name", "strip", "l1", "l2", "em", "lead", "badge_top", "badge_big", "badge_sub", "accent", "cta", "start", "end")
SURELER = ("alti_ay", "yillik", "iki_yil")
SUSLER = ("", "kar", "konfeti", "kalp", "lale", "hilal", "balon", "yildiz", "bayrak", "hediye", "cicek", "agac", "kep")
GOSTER0 = {"serit": True, "popup": False, "sayac": True, "fiyat": True}
UCRETSIZ_AY = 6          # yeni hesaplara verilen ücretsiz kullanım (ay); kampanya kaydındaki ucretsiz_ay ile değiştirilir
HEX = "0123456789abcdefABCDEF"
TURLER = ("ay", "yil", "indirim")


def _d(y, m, d, h=0):
    return datetime(y, m, d, h, 0, tzinfo=TR).isoformat()


def _k(i, name, s, e, strip, l1, l2, em, lead, big="2 YIL AL", sub="1 YIL HEDİYE", accent="#7D4A78", yearly=False):
    return {"id": i, "name": name, "start": s, "end": e, "strip": strip, "l1": l1, "l2": l2, "em": em, "lead": lead,
            "badge_top": "KAMPANYA", "badge_big": big, "badge_sub": sub, "accent": accent, "cta": "Kampanyayı yakalayın",
            "active": True, "yearly": yearly, "always": False, "gift": True}


SEED = [
    {"id": "surekli", "name": "Sürekli kampanya: ilk 6 ay ücretsiz", "start": "", "end": "",
     "strip": "İlk 6 ay ücretsiz · Kurulum ücreti yok · Kart bilgisi gerekmez",
     "l1": "Online mağazanızı açın,", "l2": "siparişleri tek yerden yönetin,", "em": "ilk 6 ay ücretsiz.",
     "lead": "E-ticaret sitesi, pazaryeri siparişleri, stok ve kasa tek panelde. Kurulum ücreti yok; ilk 6 ay ücretsiz, sonraki 6 ay paket fiyatıyla.",
     "badge_top": "KAMPANYA", "badge_big": "6 AY", "badge_sub": "ücretsiz", "accent": "#7D4A78", "cta": "6 ay ücretsiz başlayın",
     "active": True, "yearly": False, "always": True, "ucretsiz_ay": UCRETSIZ_AY},
    _k("efsane-kasim-2026", "Efsane Kasım 2026", _d(2026, 11, 1), _d(2026, 12, 1), "Efsane Kasım: 2 yıllık lisans alana 1 yıl hediye",
       "Efsane Kasım'da", "işinizi dijitale taşıyın,", "2 yıl al, 1 yıl hediye.", "Kasım'a özel fırsatla sitenizi, siparişinizi ve randevularınızı tek panelde toplayın.", accent="#A56B9F"),
    _k("yilbasi-2026", "Yılbaşı kampanyası", _d(2026, 12, 1), _d(2027, 1, 1), "Yeni yıla özel: 2 yıllık lisans alana 1 yıl hediye",
       "Yeni yıla", "yeni bir düzenle girin,", "2 yıl al, 1 yıl hediye.", "Yıla hazır başlayın: sitenizi kurun, siparişleri ve işleri aynı yerden yönetin.", accent="#c8352f", yearly=True),
    _k("yeni-duzen-2027", "Yeni yıl, yeni düzen", _d(2027, 1, 1), _d(2027, 2, 8), "Yeni yıl düzeni: 2 yıllık lisans alana 1 yıl hediye",
       "Yeni yıl,", "yeni düzen:", "2 yıl al, 1 yıl hediye.", "Defteri, Excel'i ve dağınık notları bırakın; kayıtlarınız tek panelde düzenli dursun.", accent="#0e8a8a"),
    _k("ramazan-2027", "Ramazan'a hoş geldin", _d(2027, 2, 8), _d(2027, 3, 9), "Hoş geldin Ramazan: 2 yıllık lisans alana 1 yıl hediye",
       "Hoş geldin Ramazan,", "işiniz kolay ilerlesin,", "2 yıl al, 1 yıl hediye.", "Yoğun dönemde siparişleriniz ve randevularınız karışmasın; hepsi tek panelde.", accent="#7a5cc4"),
    _k("ramazan-bayrami-2027", "Ramazan Bayramı", _d(2027, 3, 9), _d(2027, 3, 12), "Bayramınız mübarek olsun: 2 yıl al, 1 yıl hediye",
       "Bayramınız", "mübarek olsun,", "2 yıl al, 1 yıl hediye.", "Bayram sonrası düzenli bir başlangıç için kampanya bu günlerde de geçerli.", accent="#c27a1b"),
    _k("bahar-2027", "Bahar kampanyası", _d(2027, 3, 12), _d(2027, 4, 16), "Bahar kampanyası: 2 yıllık lisans alana 1 yıl hediye",
       "Baharda işinizi", "yeniden kurun,", "2 yıl al, 1 yıl hediye.", "Yeni sezona hazır bir site ve düzenli bir iş takibiyle başlayın.", accent="#2e9e5b"),
    _k("23-nisan-2027", "23 Nisan", _d(2027, 4, 16), _d(2027, 4, 24), "23 Nisan'a özel: 2 yıllık lisans alana 1 yıl hediye",
       "23 Nisan", "coşkusuna özel,", "2 yıl al, 1 yıl hediye.", "Çocuk Bayramı haftasına özel kampanya: sitenizi bugün kurun.", accent="#d4382c", yearly=True),
    _k("anneler-gunu-2027", "Anneler Günü", _d(2027, 4, 24), _d(2027, 5, 10), "Anneler Günü'ne özel: 2 yıl al, 1 yıl hediye",
       "Anneler Günü'ne", "özel fırsat,", "2 yıl al, 1 yıl hediye.", "Çiçekçi, butik ve hediyelik işletmeler için sezonun en yoğun günlerine hazır olun.", accent="#d6498a"),
    _k("kurban-bayrami-2027", "Kurban Bayramı ve 19 Mayıs", _d(2027, 5, 10), _d(2027, 5, 20), "Bayram ve 19 Mayıs'a özel: 2 yıl al, 1 yıl hediye",
       "Bayramınız mübarek,", "19 Mayıs kutlu olsun,", "2 yıl al, 1 yıl hediye.", "Bayram dönemi kampanyasıyla işinizi dijitale taşıyın.", accent="#b3472f"),
    _k("yaz-2027", "Yaz sezonu", _d(2027, 5, 20), _d(2027, 6, 14), "Yaz sezonu kampanyası: 2 yıllık lisans alana 1 yıl hediye",
       "Yaz sezonuna", "hazır girin,", "2 yıl al, 1 yıl hediye.", "Sezon yoğunluğu başlamadan sitenizi ve randevu düzeninizi kurun.", accent="#e0861a"),
    _k("babalar-gunu-2027", "Babalar Günü", _d(2027, 6, 14), _d(2027, 6, 21), "Babalar Günü'ne özel: 2 yıl al, 1 yıl hediye",
       "Babalar Günü'ne", "özel fırsat,", "2 yıl al, 1 yıl hediye.", "Hediye ve hizmet satan işletmeler için haftaya özel kampanya.", accent="#1f5fa8"),
    _k("yaz-ortasi-2027", "Yaz ortası", _d(2027, 6, 21), _d(2027, 9, 1), "Yaz kampanyası: 2 yıllık lisans alana 1 yıl hediye",
       "Yazın işinizi", "yavaşlatmayın,", "2 yıl al, 1 yıl hediye.", "Tatil sezonunda da siparişleriniz ve randevularınız panelden takipte olsun.", accent="#1aa0b8"),
    _k("yeni-sezon-2027", "Yeni sezon", _d(2027, 9, 1), _d(2027, 10, 20), "Yeni sezon kampanyası: 2 yıllık lisans alana 1 yıl hediye",
       "Yeni sezona", "düzenli başlayın,", "2 yıl al, 1 yıl hediye.", "Okul, iş ve sezon açılışında sitenizi ve kayıtlarınızı toparlayın.", accent="#7a4fd0"),
    _k("29-ekim-2027", "29 Ekim Cumhuriyet Bayramı", _d(2027, 10, 20), _d(2027, 10, 30), "Cumhuriyet Bayramı'na özel: 2 yıl al, 1 yıl hediye",
       "Cumhuriyet", "Bayramı kutlu olsun,", "2 yıl al, 1 yıl hediye.", "Bayram haftasına özel kampanyayla işinizi dijitale taşıyın.", accent="#c8312b", yearly=True),
    _k("ogretmenler-gunu-2027", "Öğretmenler Günü", _d(2027, 11, 22), _d(2027, 11, 25), "Öğretmenler Günü'ne özel: 2 yıl al, 1 yıl hediye",
       "Öğretmenler Günü'ne", "özel fırsat,", "2 yıl al, 1 yıl hediye.", "Kurs, etüt ve özel ders veren işletmeler için randevu ve kayıt düzeni.", accent="#2a6fd6", yearly=True),
]


# 1 Aralık 2026'dan beri sürekli kampanya "ilk 6 ay ücretsiz"; tarihli hediye kampanyaları varsayılanda kapalı
for _x in SEED[1:]:
    _x["active"] = False


def _parse(s):
    try:
        d = datetime.fromisoformat(str(s))
        return d if d.tzinfo else d.replace(tzinfo=TR)
    except (TypeError, ValueError):
        return None


def _at(c, now):
    """Kampanyanın şimdiye göre geçerli penceresini döndürür (yıllık tekrar varsa en yakın yıl)."""
    s, e = _parse(c.get("start")), _parse(c.get("end"))
    if not s or not e or e <= s:
        return None
    if c.get("yearly"):
        for dy in (0, -1, 1):
            try:
                s2, e2 = s.replace(year=s.year + dy), e.replace(year=e.year + dy)
            except ValueError:
                continue
            if s2 <= now < e2:
                return s2, e2
        return None
    return (s, e) if s <= now < e else None


def pick(rows, now=None):
    now = now or datetime.now(TR)
    best = None
    for c in rows:
        if not c.get("active", True) or c.get("always") or c.get("kupon"):
            continue
        w = _at(c, now)
        if w and (best is None or w[0] > best[1][0]):
            best = (c, w)
    if best:
        return best[0], best[1][1]
    alw = next((c for c in rows if c.get("always") and c.get("active", True) and not _bitti(c, now)), None)
    return alw, None


def _clean(p, cur=None):
    out = {}
    for k in ALANLAR:
        if k in p:
            v = str(p[k] or "").strip()
            out[k] = v[:160] if k not in ("lead",) else v[:260]
    if "accent" in out and not (len(out["accent"]) == 7 and out["accent"][0] == "#" and all(c in HEX for c in out["accent"][1:])):
        raise HTTPException(422, "Renk #rrggbb biçiminde olmalı")
    for k in ("start", "end"):
        if k in out and out[k] and not _parse(out[k]):
            raise HTTPException(422, "Tarih biçimi geçersiz")
    for k in ("active", "yearly", "gift"):
        if k in p:
            out[k] = bool(p[k])
    if "ucretsiz_ay" in p:
        try:
            out["ucretsiz_ay"] = max(0, min(12, int(p["ucretsiz_ay"] or 0)))
        except (TypeError, ValueError):
            raise HTTPException(422, "Ücretsiz ay 0 ile 12 arasında olmalı")
    if "indirim" in p:
        try:
            out["indirim"] = max(0, min(90, int(float(p["indirim"] or 0))))
        except (TypeError, ValueError):
            raise HTTPException(422, "İndirim 0 ile 90 arasında bir yüzde olmalı")
    if "indirim_sureler" in p:
        out["indirim_sureler"] = [x for x in SURELER if x in (p["indirim_sureler"] or [])]
    if "paketler" in p:
        out["paketler"] = [str(x)[:40] for x in (p["paketler"] or [])][:12]
    if "kupon" in p:
        k = re.sub(r"[^A-Z0-9-]", "", str(p["kupon"] or "").upper().replace("İ", "I"))[:24]
        if p["kupon"] and len(k) < 3:
            raise HTTPException(422, "Kupon kodu en az 3 harf ya da rakam olmalı")
        out["kupon"] = k
    if "kupon_limit" in p:
        try:
            out["kupon_limit"] = max(0, min(100000, int(p["kupon_limit"] or 0)))
        except (TypeError, ValueError):
            raise HTTPException(422, "Kullanım sınırı sayı olmalı")
    if "tur" in p:                                   # sürekli kampanyanın türü: ilk N ay ücretsiz, X yıl al Y yıl bedava, % indirim
        out["tur"] = p["tur"] if p["tur"] in TURLER else "ay"
    for k, lo, hi in (("al_yil", 1, 2), ("bedava_yil", 1, 3), ("kamp_indirim", 1, 90)):
        if k in p:
            try:
                out[k] = max(lo, min(hi, int(float(p[k] or lo))))
            except (TypeError, ValueError):
                raise HTTPException(422, "Kampanya değeri sayı olmalı")
    if "bitis" in p:
        b = str(p["bitis"] or "").strip()[:10]
        if b and not re.match(r"^\d{4}-\d{2}-\d{2}$", b):
            raise HTTPException(422, "Bitiş tarihi gg.aa.yyyy biçiminde olmalı")
        out["bitis"] = b
    for k, izin in (("gorunum_serit", "SERITLER"), ("gorunum_rozet", "ROZETLER"), ("gorunum_sayac", "SAYACLAR")):
        if k in p:
            import kampanya_pisir as _kp
            ids = [x[0] for x in getattr(_kp, izin)]
            out[k] = p[k] if p[k] in ids else ids[0]
    if "goster" in p and isinstance(p["goster"], dict):
        out["goster"] = {k: bool(p["goster"].get(k, v)) for k, v in GOSTER0.items()}
    if "sus" in p:
        out["sus"] = p["sus"] if p["sus"] in SUSLER else ""
    return out


def kupon_gecerli(c, now=None):
    """Kupon kampanyası şu an kullanılabilir mi (açık, tarih aralığında, sınır dolmamış)."""
    now = now or datetime.now(TR)
    if not c.get("kupon") or not c.get("active", True):
        return False
    if c.get("start") or c.get("end"):
        if not _at(c, now):
            return False
    lim = int(c.get("kupon_limit") or 0)
    return not lim or int(c.get("kullanim") or 0) < lim


def _uyar(c, paket, sure):
    """Kampanyanın indirimi bu paket ve süreye uygulanır mı."""
    if int(c.get("indirim") or 0) <= 0:
        return False
    if c.get("paketler") and paket not in c["paketler"]:
        return False
    return sure in (c.get("indirim_sureler") or ["yillik", "iki_yil"])


async def indirim(db, paket, sure, kupon=""):
    """Bu paket ve süreye uygulanacak en iyi indirim (yayındaki kampanya ya da geçerli kupon; üst üste binmez).
    Döner: {"oran", "kampanya_id", "ad", "kupon"} ya da None. kupon verilip geçersizse {"hata": ...}."""
    rs = await _satirlar(db)
    now = datetime.now(TR)
    adaylar = []
    c, _ = pick(rs, now)
    if c and _uyar(c, paket, sure):
        adaylar.append({"oran": int(c["indirim"]), "kampanya_id": c.get("id"), "ad": c.get("name", ""), "kupon": ""})
    hata = None
    kupon = re.sub(r"[^A-Z0-9-]", "", str(kupon or "").upper().replace("İ", "I"))[:24]
    if kupon:
        k = next((x for x in rs if x.get("kupon") == kupon), None)
        if not k or not kupon_gecerli(k, now):
            hata = "Bu kupon kodu geçerli değil ya da süresi doldu"
        elif not _uyar(k, paket, sure):
            hata = "Bu kupon seçtiğiniz paket ya da süre için geçerli değil"
        else:
            adaylar.append({"oran": int(k["indirim"]), "kampanya_id": k.get("id"), "ad": k.get("name", ""), "kupon": kupon})
    en = max(adaylar, key=lambda x: x["oran"]) if adaylar else None
    if hata and not (en and en["kupon"]):
        return {"hata": hata, **({"en": en} if en else {})}
    return en


# ---------------------------------------------------------------- hazır kampanya şablonları
# Türkiye'de e-ticaret ve işletme yazılımlarının yıl boyu kullandığı dönemler. Dinî bayramlar Diyanet 2027 takvimine göre;
# hareketli günler (Anneler, Babalar, Kara Cuma) her yıl hesaplanır. Tarihler şablondur, kampanya açılırken değiştirilebilir.
DINI_2027 = {"ramazan": ((2, 8), (3, 8)), "ramazan_bayrami": ((3, 8), (3, 12)), "kurban_bayrami": ((5, 15), (5, 20))}


def _pazar(y, ay, kacinci):
    """Ayın kaçıncı pazarı (1'den başlar)."""
    from datetime import date
    d = date(y, ay, 1)
    d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(days=7 * (kacinci - 1))


def _kara_cuma(y):
    from datetime import date
    d = date(y, 11, 1)
    d += timedelta(days=(3 - d.weekday()) % 7)          # ilk perşembe
    return d + timedelta(days=22)                       # dördüncü perşembenin ertesi cuma


def sablonlar(now=None):
    from datetime import date
    now = now or datetime.now(TR)
    bugun = now.date()

    def sabit(ay1, g1, ay2, g2):
        for y in (bugun.year, bugun.year + 1):
            s, e = date(y, ay1, g1), date(y if (ay2, g2) >= (ay1, g1) else y + 1, ay2, g2)
            if e > bugun:
                return s, e
        return s, e

    def hareketli(f):
        for y in (bugun.year, bugun.year + 1):
            s, e = f(y)
            if e > bugun:
                return s, e
        return s, e

    def dini(k):
        (a1, g1), (a2, g2) = DINI_2027[k]
        return date(2027, a1, g1), date(2027, a2, g2)

    T = [
        # anahtar, ad, (başlangıç, bitiş), süs, renk, indirim, şerit, başlık 1, başlık 2, vurgu, açıklama, kategori, yıllık
        ("yilbasi", "Yılbaşı kampanyası", sabit(12, 20, 1, 2), "kar", "#c8352f", 20, "Yeni yıla özel: yıllık paketlerde %{i} indirim",
         "Yeni yıla", "yeni bir düzenle girin,", "yıllık paketlerde %{i} indirim.", "Yıla hazır başlayın: siteniz, siparişleriniz ve randevularınız tek panelde.", "Yılbaşı ve yeni yıl", True),
        ("yeni-yil-duzen", "Yeni yıl, yeni düzen", sabit(1, 2, 1, 31), "yildiz", "#0e8a8a", 15, "Yeni yıl düzeni: yıllık paketlerde %{i} indirim",
         "Yeni yıl,", "yeni düzen:", "%{i} indirimle başlayın.", "Defteri ve dağınık Excel dosyalarını bırakın; kayıtlarınız tek panelde düzenli dursun.", "Yılbaşı ve yeni yıl", True),
        ("sevgililer", "Sevgililer Günü", sabit(2, 7, 2, 15), "kalp", "#d6336c", 14, "Sevgililer Günü'ne özel: %{i} indirim",
         "Sevgililer Günü'ne", "özel fırsat,", "yıllık paketlerde %{i} indirim.", "Çiçekçi, butik, kuyumcu ve hediyelik işletmeler için yoğun haftaya hazır olun.", "Özel günler", True),
        ("ramazan", "Hoş geldin Ramazan", dini("ramazan"), "hilal", "#5b4bb7", 15, "Hoş geldin Ramazan: yıllık paketlerde %{i} indirim",
         "Hoş geldin Ramazan,", "işiniz kolay ilerlesin,", "%{i} indirim.", "Yoğun dönemde siparişleriniz ve randevularınız karışmasın; hepsi tek panelde.", "Dinî günler", False),
        ("kadinlar-gunu", "8 Mart Dünya Kadınlar Günü", sabit(3, 1, 3, 9), "lale", "#9b3fb5", 15, "8 Mart'a özel: kadın girişimcilere %{i} indirim",
         "8 Mart'ta", "kadın girişimcilere,", "%{i} indirim.", "İşini kuran ve büyüten kadın girişimcilere özel kampanya.", "Özel günler", True),
        ("ramazan-bayrami", "Ramazan Bayramı", dini("ramazan_bayrami"), "hilal", "#c27a1b", 20, "Bayramınız mübarek olsun: %{i} indirim",
         "Bayramınız", "mübarek olsun,", "yıllık paketlerde %{i} indirim.", "Bayram sonrası düzenli bir başlangıç için kampanya bayram boyunca geçerli.", "Dinî günler", False),
        ("bahar", "Bahar kampanyası", sabit(3, 21, 4, 15), "cicek", "#2e9e5b", 15, "Bahar kampanyası: yıllık paketlerde %{i} indirim",
         "Baharda işinizi", "yeniden kurun,", "%{i} indirim.", "Yeni sezona hazır bir site ve düzenli bir iş takibiyle başlayın.", "Sezonlar", True),
        ("23-nisan", "23 Nisan", sabit(4, 18, 4, 24), "balon", "#d4382c", 23, "23 Nisan'a özel: %{i} indirim",
         "23 Nisan", "coşkusuna özel,", "%{i} indirim.", "Ulusal Egemenlik ve Çocuk Bayramı haftasına özel kampanya.", "Millî bayramlar", True),
        ("anneler-gunu", "Anneler Günü", hareketli(lambda y: (_pazar(y, 5, 2) - timedelta(days=10), _pazar(y, 5, 2) + timedelta(days=1))), "cicek", "#d6498a", 15,
         "Anneler Günü'ne özel: %{i} indirim", "Anneler Günü'ne", "özel fırsat,", "%{i} indirim.", "Çiçekçi, butik ve hediyelik işletmeler için sezonun en yoğun günlerine hazır olun.", "Özel günler", False),
        ("kurban-bayrami", "Kurban Bayramı", dini("kurban_bayrami"), "hilal", "#b3472f", 20, "Kurban Bayramı'na özel: %{i} indirim",
         "Bayramınız", "mübarek olsun,", "%{i} indirim.", "Bayram dönemi kampanyasıyla işinizi dijitale taşıyın.", "Dinî günler", False),
        ("19-mayis", "19 Mayıs", sabit(5, 15, 5, 20), "bayrak", "#d60a17", 19, "19 Mayıs'a özel: %{i} indirim",
         "19 Mayıs", "kutlu olsun,", "gençlere ve yeni işletmelere %{i} indirim.", "Gençlik ve Spor Bayramı haftasına özel kampanya.", "Millî bayramlar", True),
        ("babalar-gunu", "Babalar Günü", hareketli(lambda y: (_pazar(y, 6, 3) - timedelta(days=7), _pazar(y, 6, 3) + timedelta(days=1))), "hediye", "#1f5fa8", 15,
         "Babalar Günü'ne özel: %{i} indirim", "Babalar Günü'ne", "özel fırsat,", "%{i} indirim.", "Hediye ve hizmet satan işletmeler için haftaya özel kampanya.", "Özel günler", False),
        ("kobi-gunu", "Dünya KOBİ Günü", sabit(6, 23, 6, 28), "yildiz", "#00265b", 20, "Dünya KOBİ Günü: işletmelere %{i} indirim",
         "Dünya KOBİ Günü'nde", "işletmenizi büyütün,", "%{i} indirim.", "27 Haziran'a özel: küçük ve orta ölçekli işletmelere yıllık paket indirimi.", "İş dünyası", True),
        ("yaz", "Yaz sezonu", sabit(6, 1, 6, 30), "", "#e0861a", 10, "Yaz sezonu kampanyası: %{i} indirim",
         "Yaz sezonuna", "hazır girin,", "%{i} indirim.", "Sezon yoğunluğu başlamadan sitenizi ve randevu düzeninizi kurun.", "Sezonlar", True),
        ("30-agustos", "30 Ağustos Zafer Bayramı", sabit(8, 26, 8, 31), "bayrak", "#c8312b", 30, "Zafer Bayramı'na özel: %{i} indirim",
         "Zafer Bayramı", "kutlu olsun,", "%{i} indirim.", "30 Ağustos haftasına özel kampanya.", "Millî bayramlar", True),
        ("yeni-sezon", "Okula ve yeni sezona dönüş", sabit(9, 1, 9, 21), "", "#7a4fd0", 15, "Yeni sezon kampanyası: %{i} indirim",
         "Yeni sezona", "düzenli başlayın,", "%{i} indirim.", "Okul, kurs ve sezon açılışında kayıtlarınızı ve sitenizi toparlayın.", "Sezonlar", True),
        ("ahilik", "Ahilik Haftası", sabit(9, 14, 9, 21), "yildiz", "#8a5a14", 15, "Ahilik Haftası'na özel: esnafa %{i} indirim",
         "Ahilik Haftası'nda", "esnafımıza özel,", "%{i} indirim.", "Esnaf ve sanatkârlara özel kampanya. Haftanın tarihi her yıl ilan edilir; başlangıcı kontrol edin.", "İş dünyası", True),
        ("29-ekim", "29 Ekim Cumhuriyet Bayramı", sabit(10, 25, 10, 30), "bayrak", "#c8312b", 29, "Cumhuriyet Bayramı'na özel: %{i} indirim",
         "Cumhuriyet", "Bayramı kutlu olsun,", "%{i} indirim.", "Bayram haftasına özel kampanyayla işinizi dijitale taşıyın.", "Millî bayramlar", True),
        ("efsane-kasim", "Efsane Kasım / 11.11", sabit(11, 1, 11, 12), "konfeti", "#A56B9F", 25, "Efsane Kasım: yıllık paketlerde %{i} indirim",
         "Efsane Kasım'da", "işinizi dijitale taşıyın,", "%{i} indirim.", "Yılın en yoğun alışveriş dönemine hazır bir siteyle girin.", "Alışveriş dönemleri", True),
        ("kadin-girisimci", "Kadın Girişimciler Günü", sabit(11, 17, 11, 20), "lale", "#9b3fb5", 19, "Kadın Girişimciler Günü: %{i} indirim",
         "Kadın girişimcilere", "özel fırsat,", "%{i} indirim.", "19 Kasım Dünya Kadın Girişimciler Günü'ne özel kampanya.", "İş dünyası", True),
        ("ogretmenler", "Öğretmenler Günü", sabit(11, 20, 11, 25), "", "#2a6fd6", 24, "Öğretmenler Günü'ne özel: %{i} indirim",
         "Öğretmenler Günü'ne", "özel fırsat,", "%{i} indirim.", "Kurs, etüt ve özel ders veren işletmeler için randevu ve kayıt düzeni.", "Özel günler", True),
        ("kara-cuma", "Kara Cuma (Black Friday)", hareketli(lambda y: (_kara_cuma(y), _kara_cuma(y) + timedelta(days=4))), "konfeti", "#111827", 30,
         "Kara Cuma: yıllık paketlerde %{i} indirim", "Kara Cuma'ya", "özel,", "%{i} indirim.", "Yalnız dört gün: cuma'dan siber pazartesiye yıllık paket indirimi.", "Alışveriş dönemleri", False),
        ("yil-sonu", "Yıl sonu kampanyası", sabit(12, 1, 12, 20), "hediye", "#00265b", 15, "Yıl sonuna özel: %{i} indirim",
         "Yıl bitmeden", "düzeninizi kurun,", "%{i} indirim.", "Yeni yıla hazır başlamak isteyen işletmelere yıl sonu fırsatı.", "Alışveriş dönemleri", True),
    ]
    out = []
    for k, ad, (s, e), sus, renk, i, serit, l1, l2, em, lead, kat, yillik in T:
        f = lambda x: x.replace("{i}", str(i))
        out.append({"sablon": k, "name": ad, "kategori": kat, "start": datetime(s.year, s.month, s.day, tzinfo=TR).isoformat(),
                    "end": datetime(e.year, e.month, e.day, tzinfo=TR).isoformat(), "sus": sus, "accent": renk, "indirim": i,
                    "indirim_sureler": ["yillik", "iki_yil"], "strip": f(serit), "l1": l1, "l2": l2, "em": f(em), "lead": lead,
                    "badge_top": "KAMPANYA", "badge_big": "%%%d" % i, "badge_sub": "indirim", "cta": "Kampanyayı yakalayın",
                    "yearly": yillik, "gift": False, "goster": dict(GOSTER0)})
    out.sort(key=lambda x: x["start"])
    return out


def ay_ekle(d, ay):
    """Takvim ayı ekler (31 Ocak + 1 ay = 28/29 Şubat)."""
    y, m = divmod(d.month - 1 + ay, 12)
    y, m = d.year + y, m + 1
    import calendar
    return d.replace(year=y, month=m, day=min(d.day, calendar.monthrange(y, m)[1]))


async def _satirlar(db):
    return await db.main().site_campaigns.find({}, {"_id": 0}).to_list(500) or [dict(x) for x in SEED]


async def ucretsiz_ay(db):
    """Yeni hesaplara verilecek ücretsiz ay. Yayındaki kampanyada yoksa sürekli kampanyadaki değer; ikisinde de yoksa 0."""
    try:
        rs = await _satirlar(db)
    except Exception:                               # noqa: BLE001
        return UCRETSIZ_AY
    c, _ = pick(rs)
    if c and c.get("ucretsiz_ay") is not None:
        return int(c.get("ucretsiz_ay") or 0)
    alw = next((x for x in rs if x.get("always") and x.get("active", True)), None)
    if alw and (_bitti(alw) or alw.get("tur", "ay") != "ay"):
        return 0
    return int((alw or {}).get("ucretsiz_ay", UCRETSIZ_AY if alw else 0) or 0)


def _bitti(c, now=None):
    """Sürekli kampanyanın bitiş günü geçti mi."""
    b = str(c.get("bitis") or "")[:10]
    return bool(b) and (now or datetime.now(TR)).date().isoformat() > b


async def hediye(db):
    """Satın almada verilecek hediye süre: {'gun','ad','bitis','sure','yil'} ya da None.
    - Yayında tarihli bir hediye kampanyası varsa: 2 yıllık lisansa 1 yıl.
    - Sürekli kampanya "X yıl al, Y yıl bedava" ise: X yıllık lisansa Y yıl."""
    rs = await _satirlar(db)
    c, end = pick(rs)
    if not c or not c.get("active", True):
        return None
    if c.get("always"):
        if c.get("tur") != "yil" or _bitti(c):
            return None
        x, y = int(c.get("al_yil") or 1), int(c.get("bedava_yil") or 1)
        return {"gun": 365 * y, "yil": y, "sure": "yillik" if x == 1 else "iki_yil", "ad": "%d yıl al, %d yıl bedava" % (x, y),
                "bitis": c.get("bitis") or ""}
    if not c.get("gift", True):
        return None
    return {"gun": 365, "yil": 1, "sure": "iki_yil", "ad": c.get("name", ""), "bitis": end.isoformat() if end else ""}


def _surekli_turet(k):
    """Sürekli kampanyanın türüne göre satın alma ve kayıt tarafının kullandığı alanlar (tek yerden yönetim)."""
    import kampanya_pisir
    c = kampanya_pisir.ayar_kayittan(k)
    m = kampanya_pisir.metin(c)
    t = c["tur"]
    d = {"ucretsiz_ay": c["n"] if t == "ay" else 0,
         "indirim": c["p"] if t == "indirim" else 0,
         "indirim_sureler": ["yillik", "iki_yil"]}
    if c["aktif"]:
        d.update({"name": "Sürekli kampanya: " + m["kisa"], "strip": m["baslik"] + " · Kurulum ücreti yok", "em": m["kisa"] + ".",
                  "badge_big": m["buyuk"] + (" " + m["birim"].split()[0].upper() if t != "indirim" else ""),
                  "badge_sub": m["birim"].split()[-1] if t != "indirim" else "indirim", "cta": m["cta"],
                  "lead": "Siteniz, siparişleriniz, servis kayıtlarınız ve kasanız tek panelde. " + kampanya_pisir._bas(m["kisa"]) + ", kurulum ücreti yok."})
    return d


def _pisir_baslat(kayit):
    import asyncio
    import kampanya_pisir

    async def _is():
        try:
            await kampanya_pisir.yenile(None, kayit)
        except Exception:                               # noqa: BLE001
            pass
    asyncio.get_event_loop().create_task(_is())


def register(api_router, db, deps):
    require_admin = deps["require_admin"]

    def main():
        return db.main()

    def need_main():
        from tenant import current
        if current():
            raise HTTPException(403, "Bu işlem yalnız ana yönetim içindir")

    async def rows():
        col = main().site_campaigns
        if not await col.find_one({}):
            await col.insert_many([dict(x) for x in SEED])
        # 1 Aralık 2026: "ilk 6 ay ücretsiz" sürekli kampanya oldu. Tarihli "2 yıl al 1 yıl hediye" kampanyaları pasife alınır
        # (sahip panelinden yeniden açılabilir); sürekli kampanyanın metni bir kez yenilenir.
        if not await col.find_one({"always": True, "kamp6": True}):
            yeni = dict(SEED[0]); yeni.pop("id"); yeni["kamp6"] = True
            await col.update_one({"always": True}, {"$set": yeni})
            await col.update_many({"always": {"$ne": True}, "gift": {"$ne": False}}, {"$set": {"active": False}})
        # eski tohum: Öğretmenler Günü 15 Kasım'da başlıyordu ve Efsane Kasım'ı gölgeliyordu
        await col.update_one({"id": "ogretmenler-gunu-2027", "start": _d(2027, 11, 15)}, {"$set": {"start": _d(2027, 11, 22)}})
        return await col.find({}, {"_id": 0}).to_list(500)

    @api_router.get("/public/campaign")
    async def public_campaign(onizle: str = ""):
        rs = await rows()
        c, end = pick(rs)
        onz = re.sub(r"[^A-Za-z0-9_-]", "", onizle or "")[:40]
        if onz:                                         # yönetim panelindeki "sitede önizle": kayıtlı kampanyayı tarihine bakmadan göster
            o = next((r for r in rs if r.get("id") == onz and not r.get("always")), None)
            if o:
                c = o
                end = _parse(o.get("end"))
                if not end or end <= datetime.now(TR):
                    end = datetime.now(TR) + timedelta(days=3)
        if not c:
            raise HTTPException(404, "Kampanya yok")
        out = {k: c.get(k, "") for k in ("id", "name", "strip", "l1", "l2", "em", "lead", "badge_top", "badge_big", "badge_sub", "accent", "cta")}
        out["always"] = bool(c.get("always"))
        out["end_ms"] = int(end.timestamp() * 1000) if end else 0
        out["now_ms"] = int(datetime.now(TR).timestamp() * 1000)
        out["offer"] = OFFER
        out["indirim"] = int(c.get("indirim") or 0)
        out["indirim_sureler"] = c.get("indirim_sureler") or ["yillik", "iki_yil"]
        out["paketler"] = c.get("paketler") or []
        out["goster"] = {**GOSTER0, **(c.get("goster") or {})}
        out["sus"] = c.get("sus") or ""
        if onz and c.get("id") == onz:
            out["onizle"] = True
        ay = c.get("ucretsiz_ay")
        if ay is None:
            ay = await ucretsiz_ay(db)
        out["ucretsiz_ay"] = int(ay or 0)
        alw = next((r for r in rs if r.get("always")), None) or {}
        out["tur"] = alw.get("tur") or "ay"
        for k in ("al_yil", "bedava_yil", "kamp_indirim", "bitis", "gorunum_serit", "gorunum_rozet", "gorunum_sayac"):
            if alw.get(k) not in (None, ""):
                out[k] = alw[k]
        hd = await hediye(db)
        out["hediye"] = hd or None
        return out

    @api_router.get("/public/kampanya-onizle")
    async def kampanya_onizle(s: str = "index.html", aktif: str = "1", tur: str = "ay", n: int = 6, x: int = 1, y: int = 1, p: int = 20,
                              bitis: str = "", serit: str = "sayac", rozet: str = "daire", sayac: str = "cubuk"):
        """Sahip panelindeki "sitede önizle": seçilen kampanya ve görünüm kaydedilmeden sayfada nasıl duracak."""
        import asyncio
        import anasite_bolum
        import kampanya_pisir
        from fastapi.responses import HTMLResponse
        ad = s if re.match(r"^[a-z0-9][a-z0-9\-_.]{0,80}\.html$", s or "") else "index.html"
        c = {"aktif": aktif not in ("0", "false", ""), "tur": tur, "n": n, "x": x, "y": y, "p": p, "bitis": bitis[:10],
             "serit": serit, "rozet": rozet, "sayac": sayac}

        def _yap():
            h = anasite_bolum.asil(ad)
            return kampanya_pisir.onizle(h, ad, c)
        try:
            h = await asyncio.get_event_loop().run_in_executor(None, _yap)
        except (ValueError, FileNotFoundError):
            raise HTTPException(404, "Sayfa bulunamadı")
        h = re.sub(r"(<head[^>]*>)", r'\1<base href="/"><meta name="robots" content="noindex, nofollow">', h, count=1)
        return HTMLResponse(h, headers={"Cache-Control": "no-store", "X-Robots-Tag": "noindex"})

    @api_router.get("/public/kampanya-rozetler")
    async def kampanya_rozetler(tur: str = "ay", n: int = 6, x: int = 1, y: int = 1, p: int = 20, sec: str = ""):
        """Bütün ana sayfa rozetleri tek sayfada, hareketleriyle (panelde "hepsini görün")."""
        import asyncio
        import anasite_bolum
        import kampanya_pisir
        from fastapi.responses import HTMLResponse
        c = {"aktif": True, "tur": tur, "n": n, "x": x, "y": y, "p": p, "rozet": "damga"}

        def _yap():
            return kampanya_pisir.galeri(kampanya_pisir.onizle(anasite_bolum.asil("index.html"), "index.html", c), c, sec)
        h = await asyncio.get_event_loop().run_in_executor(None, _yap)
        h = re.sub(r"(<head[^>]*>)", r'\1<base href="/"><meta name="robots" content="noindex, nofollow">', h, count=1)
        return HTMLResponse(h, headers={"Cache-Control": "no-store", "X-Robots-Tag": "noindex"})

    @api_router.get("/admin/campaigns")
    async def camp_list(me: dict = Depends(require_admin)):
        need_main()
        rs = await rows()
        c, end = pick(rs)
        now = datetime.now(TR)
        for r in rs:
            w = _at(r, now)
            s = _parse(r.get("start"))
            r["state"] = ("live" if c and r["id"] == c["id"] else "off" if not r.get("active", True) else "always" if r.get("always")
                          else "next" if s and s > now else "past")
        istat = {}
        try:
            async for o in main().satis_siparis.find({"durum": "tamamlandi", "fiyat.kampanya_id": {"$exists": True}}, {"_id": 0, "fiyat": 1}):
                f = o.get("fiyat") or {}
                x = istat.setdefault(f.get("kampanya_id"), {"adet": 0, "ciro": 0.0, "indirim": 0.0})
                x["adet"] += 1
                x["ciro"] += float(f.get("toplam") or 0)
                x["indirim"] += float(f.get("indirim_tutar") or 0)
        except Exception:                               # noqa: BLE001
            pass
        for r in rs:
            if r.get("kupon"):
                r["state"] = "off" if not r.get("active", True) else "coupon" if kupon_gecerli(r, now) else "past"
            r["istat"] = istat.get(r["id"], {"adet": 0, "ciro": 0.0, "indirim": 0.0})
        rs.sort(key=lambda r: (r.get("always", False), r.get("start") or ""))
        return {"campaigns": rs, "live": (c or {}).get("id"), "end": end.isoformat() if end else "", "now": now.isoformat()}

    @api_router.get("/admin/campaigns/sablonlar")
    async def camp_sablon(me: dict = Depends(require_admin)):
        need_main()
        return {"sablonlar": sablonlar()}

    @api_router.post("/admin/campaigns")
    async def camp_new(p: dict, me: dict = Depends(require_admin)):
        need_main()
        d = _clean(p)
        if not d.get("name"):
            raise HTTPException(422, "Kampanya adı gerekli")
        d.setdefault("badge_top", "KAMPANYA")
        if d.get("kupon") and await main().site_campaigns.find_one({"kupon": d["kupon"]}):
            raise HTTPException(422, "Bu kupon kodu başka bir kampanyada kullanılıyor")
        if not d.get("kupon") and (not d.get("start") or not d.get("end")):
            raise HTTPException(422, "Başlangıç ve bitiş gerekli")
        d.update({"id": uuid.uuid4().hex[:10], "active": d.get("active", True), "yearly": d.get("yearly", False), "always": False})
        await main().site_campaigns.insert_one(dict(d))
        d.pop("_id", None)
        return d

    @api_router.put("/admin/campaigns/{cid}")
    async def camp_set(cid: str, p: dict, me: dict = Depends(require_admin)):
        need_main()
        d = _clean(p)
        cur = await main().site_campaigns.find_one({"id": cid})
        if not cur:
            raise HTTPException(404, "Kampanya bulunamadı")
        if cur.get("always"):
            d.pop("start", None)
            d.pop("end", None)
            d.pop("yearly", None)
            d.pop("kupon", None)
        if d.get("kupon") and await main().site_campaigns.find_one({"kupon": d["kupon"], "id": {"$ne": cid}}):
            raise HTTPException(422, "Bu kupon kodu başka bir kampanyada kullanılıyor")
        if cur.get("always"):
            d.update(_surekli_turet({**{k: v for k, v in cur.items() if k != "_id"}, **d}))
        await main().site_campaigns.update_one({"id": cid}, {"$set": d})
        if cur.get("always"):                           # sitedeki bütün kampanya yazıları, sayaç ve bölümler yeniden pişer
            yeni = await main().site_campaigns.find_one({"id": cid}, {"_id": 0})
            _pisir_baslat(yeni)
        return {"ok": True}

    @api_router.delete("/admin/campaigns/{cid}")
    async def camp_del(cid: str, me: dict = Depends(require_admin)):
        need_main()
        cur = await main().site_campaigns.find_one({"id": cid})
        if not cur:
            raise HTTPException(404, "Kampanya bulunamadı")
        if cur.get("always"):
            raise HTTPException(422, "Sürekli kampanya silinemez; pasif yapabilirsiniz")
        await main().site_campaigns.delete_one({"id": cid})
        return {"ok": True}
