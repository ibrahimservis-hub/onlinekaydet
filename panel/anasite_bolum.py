# -*- coding: utf-8 -*-
"""onlinekaydet.com tanıtım sitesi: bölüm bölüm düzenleyici (yalnız platform sahibi).

Düzenlenebilenler
- Ortak bölümler (tüm sayfalarda aynı ayardan beslenir): üst kampanya şeridi, logo ve üst menü, mobil menü,
  alt bilgi, mobil alt çubuk, "Sizi arayalım" penceresi.
- Ana sayfanın her bölümü: giriş, sektör şeridi, videolar, temalar, paketler, sorular ...; gizle/göster ve sıralama.
- Her bölümde: tüm yazılar, bağlantılar ve düğme adresleri, görseller (yükle ya da adres), videolar, kutu ipuçları,
  yazı tipi, başlık yazı tipi, yazı/başlık/zemin rengi.
- Genel: tüm sitenin yazı tipi ve başlık yazı tipi. Diğer sayfalar: sayfanın kendi içeriği + arama başlığı.

Nasıl yayına çıkar
- Ayarlar anasite_ozel/bolumler.json'da tutulur (veri; HTML kopyası değil).
- Kaydedince ayar sitenin yayın klasöründeki sayfalara "pişirilir": sayfanın asıl hali anasite_ozel/asil/'de saklanır,
  ayar asıl halin üzerine uygulanıp sayfa yazılır. Yeni sürüm yayınlanıp sayfa değişince (yayın hattı üzerine yazar)
  bir sonraki açılışta yeni asıl alınır ve ayar yeniden uygulanır. Sunucu statik dosyayı doğrudan verdiği için
  yalnız uygulamanın kendi klasörüne yazmak yetmez.
- Her alan asıl yazıyla (o) birlikte saklanır; sayfa yenilenip sıra kayarsa alan yazısından bulunur, bulunamazsa atlanır.
"""
import copy
import hashlib
import json
import os
import re
import shutil
import threading
import time
from datetime import datetime, timezone

from bs4 import BeautifulSoup, NavigableString
from bs4.formatter import HTMLFormatter


_BOOL = {"defer", "async", "required", "crossorigin", "hidden", "disabled", "checked", "selected", "multiple", "autoplay",
         "muted", "loop", "playsinline", "controls", "open", "novalidate", "readonly", "autofocus", "nomodule", "inert",
         "itemscope", "reversed", "download", "allowfullscreen", "default", "formnovalidate", "ismap"}


class _Bicim(HTMLFormatter):
    """Sayfayı olduğu gibi yaz: öznitelik sırası korunur, boş etiketlerde "/>" yok."""
    def __init__(self):
        super().__init__(entity_substitution=HTMLFormatter.REGISTRY["minimal"].entity_substitution,
                         void_element_close_prefix=None, empty_attributes_are_booleans=True)

    def attributes(self, tag):
        return [(k, None if v == "" and (k in _BOOL or k.startswith("data-")) else v) for k, v in tag.attrs.items()] if tag.attrs else []


_FMT = _Bicim()


_SVG_BOS = re.compile(r"<(path|circle|rect|line|polyline|polygon|ellipse|use|stop|animate|animateTransform|feGaussianBlur|feOffset|feBlend|feColorMatrix|feFlood|feMergeNode|feDropShadow)(\s[^<>]*)?></\1>")


_SVG_AD = ["viewBox", "preserveAspectRatio", "gradientUnits", "gradientTransform", "stdDeviation", "patternUnits",
           "patternTransform", "clipPathUnits", "markerWidth", "markerHeight", "refX", "refY", "textLength",
           "lengthAdjust", "spreadMethod", "startOffset", "maskUnits", "pathLength", "attributeName", "repeatCount",
           "keyTimes", "keySplines", "calcMode", "baseFrequency", "numOctaves", "tableValues", "filterUnits"]
_SVG_ETK = ["linearGradient", "radialGradient", "clipPath", "foreignObject", "textPath", "animateTransform",
            "feGaussianBlur", "feOffset", "feBlend", "feColorMatrix", "feMerge", "feMergeNode", "feFlood",
            "feComposite", "feTurbulence", "feDropShadow"]
_SVG_AD_RE = re.compile(r"(?<=\s)(%s)(?==)" % "|".join(x.lower() for x in _SVG_AD))
_SVG_ETK_RE = re.compile(r"(?<=<)(/?)(%s)(?=[\s/>])" % "|".join(x.lower() for x in _SVG_ETK))
_SVG_AD_M = {x.lower(): x for x in _SVG_AD}
_SVG_ETK_M = {x.lower(): x for x in _SVG_ETK}


def _yaz(soup):
    """html.parser SVG'deki büyük harfli adları küçültür ve <path .../> etiketlerini <path ...></path> yazar;
    tarayıcı ikisini de düzeltir ama sayfa ilk haliyle aynı kalsın diye geri çevrilir."""
    out = soup.decode(formatter=_FMT)
    out = _SVG_AD_RE.sub(lambda m: _SVG_AD_M[m.group(1)], out)
    out = _SVG_ETK_RE.sub(lambda m: m.group(1) + _SVG_ETK_M[m.group(2)], out)
    return _SVG_BOS.sub(lambda m: "<%s%s/>" % (m.group(1), m.group(2) or ""), out)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
_LOCK = threading.RLock()

# ------------------------------------------------------------------ klasörler

def site_dir():
    for c in (os.environ.get("SITE_DIR"), os.path.join(ROOT, "onlinekaydet.com"), os.path.join(ROOT, "site")):
        if c and os.path.isdir(c):
            return c
    return os.path.join(ROOT, "site")


def ovr_dir():
    d = os.environ.get("ANASITE_DIR") or os.path.join(HERE, "anasite_ozel")
    for sub in ("img", "asil", "gecmis"):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    return d


def yayin_dir():
    """Pişmiş sayfaların yazılacağı yer: sunucuda yayın klasörü (docroot). Geliştirmede depodaki site/ klasörüne
    dokunulmaz; pişmiş sayfa anasite_ozel/ içine yazılır ve uygulama onu önce verir."""
    d = site_dir()
    if os.environ.get("SITE_DIR") or os.path.basename(os.path.normpath(d)) != "site":
        return d
    return ovr_dir()


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _md5(s):
    return hashlib.md5(s.encode("utf-8") if isinstance(s, str) else s).hexdigest()


# ------------------------------------------------------------------ bölümler

ORTAK = [
    {"id": "serit", "ad": "Üst kampanya şeridi", "sel": ".uw-ann", "tag": "div", "bul": {"class_": "uw-ann"},
     "acik": "Sayfanın en üstündeki kampanya yazısı, sayaçlar, Üye girişi ve WhatsApp bağlantıları. Tüm sayfalarda aynı."},
    {"id": "ust", "ad": "Logo ve üst menü", "sel": "#uw", "tag": "header", "bul": {"id": "uw"},
     "acik": "Logo, ana menü başlıkları, açılır menülerdeki yazı ve bağlantılar, sağdaki düğmeler. Tüm sayfalarda aynı."},
    {"id": "mobilmenu", "ad": "Mobil menü", "sel": "#uwsh", "tag": "div", "bul": {"id": "uwsh"},
     "acik": "Telefonda menü düğmesine basınca açılan çekmece. Tüm sayfalarda aynı."},
    {"id": "altbilgi", "ad": "Alt bilgi (footer)", "sel": "footer.ft", "tag": "footer", "bul": {"name": "footer", "class_": "ft"},
     "acik": "Sayfa altındaki logo, açıklama, sütun başlıkları, bağlantılar, uygulama rozetleri ve telif yazısı. Tüm sayfalarda aynı."},
    {"id": "mobilcubuk", "ad": "Mobil alt çubuk", "sel": "nav.mbn", "tag": "nav", "bul": {"name": "nav", "class_": "mbn"},
     "acik": "Telefonda ekranın altında sabit duran düğmeler. Tüm sayfalarda aynı."},
    {"id": "arayalim", "ad": "Sizi arayalım penceresi", "sel": "#arayalim", "tag": "dialog", "bul": {"id": "arayalim"},
     "acik": "Sizi arayalım düğmesiyle açılan form penceresi. Tüm sayfalarda aynı."},
]
ORTAK_ID = {b["id"]: b for b in ORTAK}

ANA_AD = {"ay-kamp": "Giriş (ilk ekran)", "ay-serit": "Kayan sektör şeridi", "ay-ornek": "Sektöre göre panel ve site",
          "ay-tnt": "Tanıtım videoları", "ay-gun": "Bir iş günü", "temalar": "Tema vitrini", "ay-mozaik": "Sektörler",
          "ay-modb": "Panelde neler var", "ay-fotobant": "Başlangıç adımları", "ay-fiyatb": "Paketler",
          "ay-sssb": "Sık sorulan sorular", "ay-son": "Son çağrı"}
_GENEL_SINIF = {"ay-bol", "an-bol", "tv", "ay-w", "sec", "w"}

SKIP = {"script", "style", "noscript", "svg", "template", "select", "option", "textarea", "code", "pre"}
BASLIK = {"h1", "h2", "h3", "h4", "h5", "h6", "summary", "legend"}
_ETK = {"h1": "Büyük başlık", "h2": "Başlık", "h3": "Ara başlık", "h4": "Küçük başlık", "h5": "Küçük başlık", "h6": "Küçük başlık",
        "p": "Paragraf", "a": "Bağlantı yazısı", "button": "Düğme yazısı", "li": "Madde", "b": "Kalın yazı", "strong": "Kalın yazı",
        "i": "Yazı", "em": "Vurgulu yazı", "span": "Yazı", "label": "Kutu etiketi", "summary": "Soru", "dt": "Terim", "dd": "Açıklama",
        "figcaption": "Görsel yazısı", "blockquote": "Alıntı", "small": "Küçük yazı", "td": "Tablo hücresi", "th": "Tablo başlığı",
        "div": "Yazı", "time": "Tarih", "mark": "İşaretli yazı", "cite": "Kaynak"}

_LINK_OK = re.compile(r"^(/[\w\-./%?=&#~+:,]{0,240}|#[\w-]{1,60}|https://[^\s\"'<>]{4,400}|tel:\+?[\d]{5,20}|mailto:[^\s\"'<>]{3,120})$")
_IMG_OK = re.compile(r"^(/[\w\-./%~+]{1,240}(\?[\w=&.\-]{0,60})?|https://[^\s\"'<>]{4,400})$")
_RENK = re.compile(r"^#[0-9a-fA-F]{3}([0-9a-fA-F]{3})?$")
_SAY = ("data-n", "data-count", "data-to", "data-say", "data-sayi")

# yazı tipleri: sitede barınan (dosyası var) + Google Fonts (seçilince bağlantısı eklenir)
FONTLAR = {
    "IBM Plex Sans": {"yerel": [("/v9/fonts/plex-latin.woff2", "100 700"), ("/v9/fonts/plex-latin-ext.woff2", "100 700")]},
    "Manrope": {"yerel": [("/v9/fonts/manrope-latin-wght-normal.woff2", "200 800"), ("/v9/fonts/manrope-latin-ext-wght-normal.woff2", "200 800")]},
    "Inter": {"yerel": [("/v9/fonts/inter-latin-wght.woff2", "100 900"), ("/v9/fonts/inter-latin-ext-wght.woff2", "100 900")]},
    "Space Grotesk": {"yerel": [("/v9/fonts/spacegrotesk-latin.woff2", "300 700"), ("/v9/fonts/spacegrotesk-latin-ext.woff2", "300 700")]},
    "Jost": {"yerel": [("/v9/fonts/jost-latin.woff2", "100 900"), ("/v9/fonts/jost-latin-ext.woff2", "100 900")]},
    "Bricolage Grotesque": {"yerel": [("/v9/fonts/bricolage-latin.woff2", "200 800"), ("/v9/fonts/bricolage-latin-ext.woff2", "200 800")]},
    "Archivo": {"yerel": [("/fonts/archivo-latin-wdth-normal.woff2", "100 900"), ("/fonts/archivo-latin-ext-wdth-normal.woff2", "100 900")]},
    "Poppins": {"g": "Poppins:wght@400;500;600;700;800"},
    "Montserrat": {"g": "Montserrat:wght@400;500;600;700;800"},
    "Nunito": {"g": "Nunito:wght@400;600;700;800"},
    "Roboto": {"g": "Roboto:wght@400;500;700;900"},
    "Open Sans": {"g": "Open+Sans:wght@400;600;700;800"},
    "Lato": {"g": "Lato:wght@400;700;900"},
    "Raleway": {"g": "Raleway:wght@400;500;600;700;800"},
    "DM Sans": {"g": "DM+Sans:wght@400;500;700"},
    "Plus Jakarta Sans": {"g": "Plus+Jakarta+Sans:wght@400;500;600;700;800"},
    "Rubik": {"g": "Rubik:wght@400;500;600;700"},
    "Outfit": {"g": "Outfit:wght@400;500;600;700;800"},
    "Sora": {"g": "Sora:wght@400;500;600;700"},
    "Work Sans": {"g": "Work+Sans:wght@400;500;600;700"},
    "Playfair Display": {"g": "Playfair+Display:wght@500;600;700;800"},
    "Merriweather": {"g": "Merriweather:wght@400;700;900"},
    "Lora": {"g": "Lora:wght@400;500;600;700"},
}
_UNI = ("U+0000-00FF,U+2000-206F,U+2190-21FF", "U+0100-02AF,U+1E00-1EFF,U+20A0-20CF")
STIL_ALAN = ("font", "hfont", "renk", "hrenk", "zemin")


# ------------------------------------------------------------------ ayar dosyası

def _bos():
    return {"surum": 2, "genel": {}, "bolumler": {}, "sira": [], "sayfalar": {}, "guncel": "", "kim": ""}


def ayar_oku():
    fp = os.path.join(ovr_dir(), "bolumler.json")
    try:
        d = json.load(open(fp, encoding="utf-8"))
        b = _bos()
        b.update(d if isinstance(d, dict) else {})
        return b
    except Exception:
        return _bos()


def ayar_yaz(d, kim=""):
    o = ovr_dir()
    fp = os.path.join(o, "bolumler.json")
    if os.path.isfile(fp):                       # geçmiş: son 30 sürüm
        g = os.path.join(o, "gecmis")
        shutil.copyfile(fp, os.path.join(g, time.strftime("%Y%m%d-%H%M%S") + "-%04d.json" % (int(time.time() * 1000) % 10000)))
        eski = sorted(os.listdir(g))
        for f in eski[:-30]:
            try:
                os.remove(os.path.join(g, f))
            except OSError:
                pass
    else:                                        # ilk kayıt: sitenin bugünkü hali geçmişe girer
        ilk = _bos()
        ilk["guncel"], ilk["kim"] = _now(), "Sitenin ilk hali"
        with open(os.path.join(o, "gecmis", time.strftime("%Y%m%d-%H%M%S") + "-ilk.json"), "w", encoding="utf-8") as f:
            json.dump(ilk, f, ensure_ascii=False)
    d = dict(d)
    d["guncel"], d["kim"] = _now(), kim or d.get("kim", "")
    tmp = fp + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, fp)
    return d


def gecmis_liste():
    g = os.path.join(ovr_dir(), "gecmis")
    out = []
    for f in sorted(os.listdir(g), reverse=True):
        if not f.endswith(".json"):
            continue
        try:
            d = json.load(open(os.path.join(g, f), encoding="utf-8"))
            n = sum(len((b or {}).get("alan") or {}) + len((b or {}).get("stil") or {}) + bool((b or {}).get("gizli")) for b in (d.get("bolumler") or {}).values())
            out.append({"id": f[:-5], "guncel": d.get("guncel", ""), "kim": d.get("kim", ""), "degisiklik": n})
        except Exception:
            continue
    return out


def gecmis_oku(gid):
    if not re.fullmatch(r"[\d\-]{10,40}", gid or ""):
        raise ValueError("Geçersiz sürüm")
    fp = os.path.join(ovr_dir(), "gecmis", gid + ".json")
    if not os.path.isfile(fp):
        raise ValueError("Sürüm bulunamadı")
    d = _bos()
    d.update(json.load(open(fp, encoding="utf-8")))
    return d


# ------------------------------------------------------------------ asıl (yayınlanmış, düzenlenmemiş) sayfa

NAME = re.compile(r"^[a-z0-9][a-z0-9\-_.]{0,80}\.html$")


def _durum():
    fp = os.path.join(ovr_dir(), "pisirme.json")
    try:
        return json.load(open(fp, encoding="utf-8"))
    except Exception:
        return {}


def _durum_yaz(d):
    fp = os.path.join(ovr_dir(), "pisirme.json")
    tmp = fp + ".tmp"
    json.dump(d, open(tmp, "w", encoding="utf-8"))
    os.replace(tmp, fp)


def asil(name, durum=None):
    """Sayfanın düzenlenmemiş hali. Yayın klasöründeki dosya bizim son pişirdiğimizse saklanan asıl kopya kullanılır;
    değilse (yeni sürüm yayınlandı ya da hiç pişmedi) dosyanın kendisi asıldır."""
    if not NAME.match(name or ""):
        raise ValueError("Geçersiz sayfa adı")
    durum = _durum() if durum is None else durum
    src = os.path.join(site_dir(), name)
    ac = os.path.join(ovr_dir(), "asil", name)
    yd = yayin_dir()
    cur_fp = os.path.join(yd, name) if os.path.isfile(os.path.join(yd, name)) else src
    if not os.path.isfile(cur_fp):
        raise FileNotFoundError(name)
    cur = open(cur_fp, encoding="utf-8").read()
    st = durum.get(name) or {}
    if yd != site_dir():                       # geliştirme: asıl her zaman depodaki dosya
        return open(src, encoding="utf-8").read()
    if st.get("pis") and st["pis"] == _md5(cur) and os.path.isfile(ac):
        return open(ac, encoding="utf-8").read()
    return cur


# ------------------------------------------------------------------ bölüm bulma

def _bolum_el(soup, b):
    return soup.find(b.get("bul", {}).get("name") or True, **{k: v for k, v in b["bul"].items() if k != "name"})


def ana_bolumler(soup):
    """Ana sayfa <main> içindeki bölümler (sırasıyla): [(id, ad, el)]."""
    m = soup.find("main") or soup.body
    out, gor = [], set()
    if not m:
        return out
    for c in m.find_all(recursive=False):
        if c.name not in ("section", "div", "aside", "article", "nav", "form"):
            continue
        bid = c.get("id") or next((x for x in reversed(c.get("class") or []) if x not in _GENEL_SINIF), "") or ""
        if not bid or bid in gor:
            bid = "b%d" % (len(out) + 1)
        gor.add(bid)
        ad = ANA_AD.get(bid)
        if not ad:
            h = c.find(["h1", "h2", "h3"])
            ad = (h.get_text(" ", strip=True)[:48] if h else "") or "Bölüm %d" % (len(out) + 1)
        out.append((bid, ad, c))
    return out


def _ana_sel(bid, el):
    if el.get("id"):
        return "#" + el["id"]
    cl = [x for x in (el.get("class") or []) if re.fullmatch(r"[\w-]+", x)]
    return "main > " + el.name + "".join("." + x for x in cl) if cl else "main > " + el.name


# ------------------------------------------------------------------ alanlar

def _metinler(sec):
    out, grup = [], ""
    for x in sec.descendants:
        if getattr(x, "name", None) in BASLIK or (getattr(x, "name", None) == "button" and "uw-top" in (x.get("class") or [])):
            if not any(p.name in SKIP for p in x.parents):
                grup = x.get_text(" ", strip=True)[:60] or grup
        if type(x) is not NavigableString or not x.strip():
            continue
        if any(p.name in SKIP for p in x.parents):
            continue
        out.append((x, grup))
    return out


def _etiket(node):
    p = node.parent
    for a in [p] + list(p.parents)[:3]:
        if a is None or a.name is None:
            break
        if a.name in ("a", "button"):
            return _ETK[a.name]
        if a.name in _ETK and a.name not in ("span", "div", "i", "b", "strong", "em"):
            return _ETK[a.name]
    return _ETK.get(p.name, "Yazı")


def _logo_mu(el):
    for a in [el] + list(el.parents)[:3]:
        if a is not None and any("logo" in c for c in (a.get("class") or [])):
            return True
    return False


def _ve_kendi(sec, ad, **kw):
    """find_all + öğenin kendisi (öğe bir bağlantı ya da görselse)."""
    lst = sec.find_all(ad, **kw)
    if sec.name == ad and all(sec.has_attr(k) for k in kw):
        lst.insert(0, sec)
    return lst


def alanlar(sec):
    """Bölümün düzenlenebilir alanları (sayfadaki sırasıyla)."""
    res = []
    for i, (t, g) in enumerate(_metinler(sec)):
        v = t.strip()
        res.append({"k": "m%d" % i, "tip": "metin", "ad": _etiket(t), "grup": g, "v": v, "uzun": len(v) > 70})
    grup, hrefs = "", ([(sec, "")] if sec.name == "a" and sec.get("href") is not None else [])
    for x in sec.descendants:
        if getattr(x, "name", None) in BASLIK and not any(p.name in SKIP for p in x.parents):
            grup = x.get_text(" ", strip=True)[:60] or grup
        if getattr(x, "name", None) == "a" and x.get("href") is not None:
            hrefs.append((x, grup))
    for i, (a, g) in enumerate(hrefs):
        ad = a.get_text(" ", strip=True)[:60] or a.get("aria-label") or ("Logo bağlantısı" if _logo_mu(a) else "Bağlantı")
        res.append({"k": "a%d" % i, "tip": "baglanti", "ad": ad, "grup": g, "v": a.get("href") or "", "yeni": a.get("target") == "_blank"})
    for i, im in enumerate(_ve_kendi(sec, "img")):
        s = im.get("src") or im.get("data-src") or ""
        res.append({"k": "g%d" % i, "tip": "gorsel", "ad": "Logo" if _logo_mu(im) else (im.get("alt") or "Görsel"),
                    "v": s if not s.startswith("data:") else "", "gomulu": s.startswith("data:"), "alt": im.get("alt") or "",
                    "w": im.get("width") or "", "h": im.get("height") or ""})
    for i, vd in enumerate(_ve_kendi(sec, "video")):
        s = vd.get("src") or (vd.find("source") or {}).get("src", "") if vd.find("source") or vd.get("src") else ""
        res.append({"k": "v%d" % i, "tip": "video", "ad": vd.get("aria-label") or vd.get("title") or "Video %d" % (i + 1),
                    "v": s or "", "poster": vd.get("poster") or ""})
    for i, ph in enumerate(sec.find_all(attrs={"placeholder": True})):
        res.append({"k": "p%d" % i, "tip": "ipucu", "ad": "Kutu ipucu", "v": ph.get("placeholder") or ""})
    return res


def _uygula_bolum(sec, alan):
    """alan: {anahtar: {"v": yeni, "o": asıl}}; asıl değer kaydıysa yazısından bulunur, bulunamazsa atlanır."""
    if not alan:
        return 0
    n = 0
    mets = [t for t, _ in _metinler(sec)]
    kul = set()

    def bul(lst, i, o, get):
        if 0 <= i < len(lst) and get(lst[i]) == o and i not in kul:
            return i
        for j, x in enumerate(lst):
            if j not in kul and get(x) == o:
                return j
        return None

    for k, d in alan.items():
        if not isinstance(d, dict) or not re.fullmatch(r"m\d+", k):
            continue
        j = bul(mets, int(k[1:]), (d.get("o") or "").strip(), lambda t: t.strip())
        if j is None:
            continue
        kul.add(j)
        t = mets[j]
        v = str(d.get("v") or "")[:4000]
        lead = t[:len(t) - len(t.lstrip())]
        tail = t[len(t.rstrip()):]
        par = t.parent
        yeni = NavigableString(lead + v.strip() + tail)
        t.replace_with(yeni)
        mets[j] = yeni
        if par is not None:
            for at in _SAY:
                if par.has_attr(at):
                    dg = re.sub(r"[^\d.,]", "", v).replace(".", "").replace(",", ".")
                    if dg:
                        par[at] = dg
        n += 1
    hrefs = _ve_kendi(sec, "a", href=True)
    kul = set()
    for k, d in alan.items():
        if not isinstance(d, dict) or not re.fullmatch(r"a\d+", k):
            continue
        v = str(d.get("v") or "").strip()
        if not _LINK_OK.match(v):
            continue
        j = bul(hrefs, int(k[1:]), d.get("o") or "", lambda a: a.get("href") or "")
        if j is None:
            continue
        kul.add(j)
        hrefs[j]["href"] = v
        if "yeni" in d:
            if d["yeni"]:
                hrefs[j]["target"] = "_blank"
                hrefs[j]["rel"] = "noopener"
            elif hrefs[j].get("target") == "_blank":
                del hrefs[j]["target"]
        n += 1
    imgs = _ve_kendi(sec, "img")
    kul = set()
    for k, d in alan.items():
        if not isinstance(d, dict) or not re.fullmatch(r"g\d+", k):
            continue
        j = bul(imgs, int(k[1:]), d.get("o") or "", lambda im: im.get("src") or im.get("data-src") or "")
        if j is None:
            continue
        kul.add(j)
        im = imgs[j]
        v = str(d.get("v") or "").strip()
        if v and v != (d.get("o") or "") and _IMG_OK.match(v):
            im["src"] = v
            for at in ("srcset", "data-src", "data-srcset", "sizes"):
                if im.has_attr(at):
                    del im[at]
            if im.parent is not None and im.parent.name == "picture":
                for s in im.parent.find_all("source"):
                    s.decompose()
            n += 1
        if "alt" in d:
            im["alt"] = str(d["alt"])[:200]
        for at in ("w", "h"):
            if str(d.get(at) or "").isdigit():
                im["width" if at == "w" else "height"] = str(d[at])
    vids = _ve_kendi(sec, "video")
    for k, d in alan.items():
        if not isinstance(d, dict) or not re.fullmatch(r"v\d+", k) or int(k[1:]) >= len(vids):
            continue
        vd = vids[int(k[1:])]
        v = str(d.get("v") or "").strip()
        if v and _IMG_OK.match(v):
            for s in vd.find_all("source"):
                s.decompose()
            vd["src"] = v
            n += 1
        p = str(d.get("poster") or "").strip()
        if p and _IMG_OK.match(p):
            vd["poster"] = p
            n += 1
    phs = sec.find_all(attrs={"placeholder": True})
    for k, d in alan.items():
        if isinstance(d, dict) and re.fullmatch(r"p\d+", k) and int(k[1:]) < len(phs):
            phs[int(k[1:])]["placeholder"] = str(d.get("v") or "")[:160]
            n += 1
    return n


# ------------------------------------------------------------------ öğeler (tekrar eden parçalar)
# Bir bölümde aynı biçimde tekrar eden parçalar (menü bağlantıları, alt bilgi satırları, kartlar, sorular ...)
# "öğe grubu" sayılır. Her öğe gizlenebilir, silinebilir, kopyalanabilir ve sırası değiştirilebilir.
# Ayar: bolumler[id]["oge"][gid] = {"n": asıl öğe sayısı, "sira": [jeton], "gizli": [jeton],
#        "kopya": {"k1": {"kaynak": asıl sıra no, "alan": {kopyanın kendi alanları}}}}
# Jeton: asıl öğe için sıra numarası ("0", "1" ...), kopya için kopya adı ("k1"). Sırada olmayan öğe silinmiştir.

_DURUM_SINIF = {"on", "active", "acik", "aktif", "current", "sel", "secili", "open", "is-active", "is-open",
                "show", "selected", "act"}
_OGE_ETK = {"li", "a", "article", "figure", "details", "div", "button", "tr", "img", "section", "dl"}
_OGE_TUR = {"li": "Liste öğeleri", "a": "Bağlantılar", "button": "Düğmeler", "article": "Kartlar", "figure": "Görseller",
            "img": "Görseller", "details": "Sorular", "tr": "Satırlar", "div": "Kutular", "section": "Bloklar", "dl": "Bloklar"}
_GID = re.compile(r"^(k|\d{1,3}(\.\d{1,3}){0,14}):[\w.\-*]{1,160}$")
_OGE_EN = 40   # bir grupta en çok kopya


def _imza(el):
    return el.name + "".join("." + c for c in sorted(set(el.get("class") or []) - _DURUM_SINIF) if re.fullmatch(r"[\w-]+", c))


def _yol(sec, el):
    yol = []
    while el is not sec and el is not None:
        p = el.parent
        if p is None:
            return None
        yol.append(next(i for i, c in enumerate(p.find_all(recursive=False)) if c is el))
        el = p
    return ".".join(map(str, reversed(yol))) or "k"


def ogeler_bul(sec):
    """Bölümdeki tekrar eden öğe grupları (belge sırasıyla): [{"gid", "p", "items"}]."""
    out = []
    if sec is None:
        return out
    adaylar = [sec] + [x for x in sec.find_all(True) if x.name not in SKIP and not any(p.name in SKIP for p in x.parents)]
    for p in adaylar:
        ch = p.find_all(recursive=False)
        if len(ch) < 2:
            continue
        gr = {}
        for c in ch:
            if c.name in _OGE_ETK:
                gr.setdefault(_imza(c), []).append(c)
        if not any(len(v) > 1 for v in gr.values()) and len({c.name for c in ch}) == 1 and ch[0].name in _OGE_ETK:
            gr = {ch[0].name + ".*": ch}          # aynı etiket, farklı sınıflar (ör. mobil alt çubuk düğmeleri)
        for im, its in gr.items():
            if len(its) < 2 or not all(it.get_text(strip=True) or it.name == "img" or it.find(["img", "video"]) for it in its):
                continue
            yol = _yol(sec, p)
            if yol is None:
                continue
            gid = (yol + ":" + im)[:200]
            if _GID.match(gid):
                out.append({"gid": gid, "p": p, "items": its})
    return out


def _oge_etiket(it, i):
    t = it.get_text(" ", strip=True)
    if t:
        return t[:60]
    im = it if it.name == "img" else it.find("img")
    if im is not None and im.get("alt"):
        return im["alt"][:60]
    a = it if it.name == "a" else it.find("a")
    if a is not None and a.get("href"):
        return a["href"][:60]
    return "Öğe %d" % (i + 1)


def _grup_ad(sec, g):
    its = g["items"]
    tag = its[0].name
    tur = _OGE_TUR.get(tag, "Öğeler")
    if tag == "li" and all(it.find("a") is not None for it in its):
        tur = "Bağlantılar"
    elif tag in ("div", "figure") and all(not it.get_text(strip=True) for it in its):
        tur = "Görseller"
    elif tag in ("div", "li") and all(it.find("details") is not None for it in its):
        tur = "Sorular"
    if tag == "details" and not all((it.find("summary") or it).get_text(strip=True).endswith("?") for it in its):
        tur = "Açılır bloklar"
    yer = g["p"].get("aria-label") or ""
    if not yer:
        for x in sec.descendants:
            if x is g["p"]:
                break
            if getattr(x, "name", None) in BASLIK and not any(q.name in SKIP for q in x.parents) and \
                    not any(q.name in ("details", "li", "article") and not any(r is q for r in g["p"].parents) for q in x.parents):
                yer = x.get_text(" ", strip=True)[:50] or yer
    return tur + (" · " + yer if yer else "")


def _dugumler(sec):
    """alanlar() ile aynı sırada düğümler: {tip_harfi: [düğüm]}"""
    return {"m": [t for t, _ in _metinler(sec)],
            "a": ([sec] if sec.name == "a" and sec.get("href") is not None else []) +
                 [x for x in sec.descendants if getattr(x, "name", None) == "a" and x.get("href") is not None],
            "g": _ve_kendi(sec, "img"), "v": _ve_kendi(sec, "video"), "p": sec.find_all(attrs={"placeholder": True})}


def oge_ekran(sec, kayit=None):
    """Ekran için gruplar: her öğenin etiketi, kendi alanları (kopya şablonu) ve bölümdeki karşılık anahtarları."""
    kayit = kayit or {}
    gruplar = ogeler_bul(sec)
    if not gruplar:
        return []
    sd = _dugumler(sec)
    ix = {h: {id(n): i for i, n in enumerate(lst)} for h, lst in sd.items()}
    out = []
    for g in gruplar:
        items = []
        for i, it in enumerate(g["items"]):
            rel = alanlar(it)
            idd = _dugumler(it)
            for a in rel:
                h, j = a["k"][0], int(a["k"][1:])
                n = idd[h][j] if j < len(idd[h]) else None
                a["sk"] = "%s%d" % (h, ix[h][id(n)]) if n is not None and id(n) in ix[h] else ""
            items.append({"i": i, "ad": _oge_etiket(it, i), "alanlar": rel})
        k = kayit.get(g["gid"]) if isinstance(kayit.get(g["gid"]), dict) else None
        if k and int(k.get("n") or 0) != len(items):
            k = None
        out.append({"gid": g["gid"], "ad": _grup_ad(sec, g), "n": len(items), "items": items,
                    "ayar": k or None})
    return out


def _oge_hazir(sec, oge):
    """Alan düzenlemelerinden önce: grupları asıl halde bul, kopyalar için asıl öğeyi klonla."""
    if not oge:
        return None
    plan = []
    gruplar = {g["gid"]: g for g in ogeler_bul(sec)}
    for gid, o in oge.items():
        g = gruplar.get(gid)
        if g is None or not isinstance(o, dict):
            continue
        try:
            if int(o.get("n") or 0) != len(g["items"]):
                continue
        except (TypeError, ValueError):
            continue
        kl = {}
        for kid, k in (o.get("kopya") or {}).items():
            i = k.get("kaynak") if isinstance(k, dict) else None
            if isinstance(i, int) and 0 <= i < len(g["items"]):
                kl[str(kid)] = (copy.copy(g["items"][i]), k.get("alan") or {})
        plan.append((g, o, kl))
    return plan


def _oge_bitir(plan):
    for g, o, kl in plan:
        its = g["items"]
        n = len(its)
        for c, al in kl.values():
            _uygula_bolum(c, al)
        sira = o.get("sira") if isinstance(o.get("sira"), list) else [str(i) for i in range(n)]
        giz = {str(x) for x in (o.get("gizli") or [])}
        yeni = []
        for t in sira:
            t = str(t)
            if t in giz:
                continue
            el = its[int(t)] if t.isdigit() and int(t) < n else (kl[t][0] if t in kl else None)
            if el is None or any(el is x for x in yeni):
                continue
            yeni.append(el)
        if [id(x) for x in yeni] == [id(x) for x in its]:
            continue
        nx = its[0].next_sibling
        sep = str(nx) if isinstance(nx, NavigableString) and not nx.strip() and len(its) > 1 else ""
        yer = NavigableString("")
        its[0].insert_before(yer)
        for el in its:
            el.extract()
        for j, el in enumerate(yeni):
            if j and sep:
                yer.insert_before(NavigableString(sep))
            yer.insert_before(el)
        yer.extract()


def _bolum_isle(el, d):
    """Bölüme alan düzenlemelerini ve öğe ayarlarını uygula."""
    plan = _oge_hazir(el, d.get("oge"))
    _uygula_bolum(el, d.get("alan") or {})
    if plan:
        _oge_bitir(plan)


def _temiz_oge(gelen, mevcut, sec):
    """Ekrandan gelen öğe ayarı: {gid: {sira, gizli, kopya} | {sifirla: true}}. Geçersiz olan atlanır."""
    out = dict(mevcut or {})
    gr = {g["gid"]: len(g["items"]) for g in ogeler_bul(sec)}
    for gid, o in (gelen or {}).items():
        gid = str(gid)
        if gid not in gr:
            continue
        n = gr[gid]
        if not isinstance(o, dict) or o.get("sifirla"):
            out.pop(gid, None)
            continue
        kop = {}
        for kid, k in list((o.get("kopya") or {}).items())[:_OGE_EN]:
            if not re.fullmatch(r"k\d{1,4}", str(kid)) or not isinstance(k, dict):
                continue
            try:
                i = int(k.get("kaynak"))
            except (TypeError, ValueError):
                continue
            if 0 <= i < n:
                kop[str(kid)] = {"kaynak": i, "alan": _temiz_alan(k.get("alan") or {}, {})}
        gecerli = {str(i) for i in range(n)} | set(kop)
        ham = o.get("sira") if isinstance(o.get("sira"), list) else [str(i) for i in range(n)] + list(kop)
        sira = []
        for t in ham:
            t = str(t)
            if t in gecerli and t not in sira:
                sira.append(t)
        kop = {k: v for k, v in kop.items() if k in sira}
        giz = sorted({str(t) for t in (o.get("gizli") or []) if str(t) in sira})
        if sira == [str(i) for i in range(n)] and not giz and not kop:
            out.pop(gid, None)
            continue
        out[gid] = {"n": n, "sira": sira, "gizli": giz, "kopya": kop}
    return out


# ------------------------------------------------------------------ görünüm (CSS)

def _f(ad):
    ad = re.sub(r"[^\w \-]", "", str(ad or ""))[:40]
    return ad if ad in FONTLAR else ""


def _fontface(ad):
    f = FONTLAR.get(ad) or {}
    return "".join('@font-face{font-family:"%s";src:url(%s) format("woff2");font-weight:%s;font-display:swap;unicode-range:%s}' % (ad, u, w, _UNI[i % 2])
                   for i, (u, w) in enumerate(f.get("yerel") or []))


def css_ve_font(ayar, sayfa):
    """Bu sayfa için eklenecek CSS ve Google Fonts adresi."""
    css, fonts = [], set()
    g = ayar.get("genel") or {}
    gf, gh = _f(g.get("font")), _f(g.get("hfont"))
    if gf:
        fonts.add(gf)
        css.append('html:root{--ay-b:"%s",system-ui,sans-serif;--fb:"%s",system-ui,sans-serif;--uw-f:"%s",system-ui,sans-serif}'
                   'body,body :where(p,li,a,span,button,input,label,small,dd,dt,td,th,summary,figcaption,blockquote){font-family:"%s",system-ui,sans-serif}' % (gf, gf, gf, gf))
    if gh:
        fonts.add(gh)
        css.append('html:root{--ay-d:"%s",system-ui,sans-serif;--fd:"%s",system-ui,sans-serif}body :is(h1,h2,h3,h4,h5,h6){font-family:"%s",system-ui,sans-serif!important}' % (gh, gh, gh))
    bl = ayar.get("bolumler") or {}
    secs = [(b["sel"], bl.get(b["id"]) or {}) for b in ORTAK]
    if sayfa == "index.html":
        secs += [(d.get("_sel"), d) for k, d in bl.items() if k.startswith("ana-") and d.get("_sel")]
    for sel, d in secs:
        if not sel or not re.fullmatch(r"[\w#.\-> ]{1,120}", sel):
            continue
        if d.get("gizli"):
            css.append("%s{display:none!important}" % sel)
            continue
        st = d.get("stil") or {}
        f, hf = _f(st.get("font")), _f(st.get("hfont"))
        if f:
            fonts.add(f)
            css.append('%s,%s :where(*:not(code,pre,kbd,samp)){font-family:"%s",system-ui,sans-serif!important}' % (sel, sel, f))
        if hf:
            fonts.add(hf)
            css.append('%s :is(h1,h2,h3,h4,h5,h6){font-family:"%s",system-ui,sans-serif!important}' % (sel, hf))
        if _RENK.match(st.get("renk") or ""):
            css.append("%s,%s :where(p,li,dd,dt,small,figcaption,blockquote,label){color:%s!important}" % (sel, sel, st["renk"]))
        if _RENK.match(st.get("hrenk") or ""):
            css.append("%s :is(h1,h2,h3,h4,h5,h6){color:%s!important}" % (sel, st["hrenk"]))
        if _RENK.match(st.get("zemin") or ""):
            css.append("%s{background:%s!important}" % (sel, st["zemin"]))
    ff = "".join(_fontface(x) for x in sorted(fonts) if FONTLAR[x].get("yerel"))
    gl = [FONTLAR[x]["g"] for x in sorted(fonts) if FONTLAR[x].get("g")]
    gurl = ("https://fonts.googleapis.com/css2?" + "&".join("family=" + x for x in gl) + "&display=swap") if gl else ""
    return ff + "".join(css), gurl


_BLOK_CSS = re.compile(r"\n?<!--ok-as-->.*?<!--/ok-as-->", re.S)


def _css_ekle(html, css, gurl):
    html = _BLOK_CSS.sub("", html)
    if not css and not gurl:
        return html
    parca = "<!--ok-as-->"
    if gurl:
        parca += '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="%s">' % gurl.replace("&", "&amp;")
    if css:
        parca += '<style id="ok-as">%s</style>' % css.replace("</", "<\\/")
    parca += "<!--/ok-as-->"
    m = None
    for m in re.finditer(r"(?i)</head\s*>", html):
        break
    i = m.start() if m else -1
    return html[:i] + parca + "\n" + html[i:] if i >= 0 else parca + html


# ------------------------------------------------------------------ parça bazlı hızlı uygulama (530 sayfa)

def _blok_bul(html, b):
    """Ortak bölümün sayfadaki başlangıç/bitiş konumu (aynı adlı etiketleri sayarak)."""
    tag = b["tag"]
    if "id" in b["bul"]:
        m = re.search(r'<%s\b[^>]*\bid="%s"[^>]*>' % (tag, re.escape(b["bul"]["id"])), html)
    else:
        m = re.search(r'<%s\b[^>]*\bclass="(?:[^"]*\s)?%s(?:\s[^"]*)?"[^>]*>' % (tag, re.escape(b["bul"]["class_"])), html)
    if not m:
        return None
    acp = re.compile(r"<(/?)%s\b[^>]*>" % tag, re.I)
    d, pos = 0, m.start()
    for x in acp.finditer(html, pos):
        d += -1 if x.group(1) else 1
        if d == 0:
            return m.start(), x.end()
    return None


_CACHE = {}


def _parca_uygula(frag, b, d):
    key = (b["id"], _md5(frag), _md5(json.dumps([d.get("alan") or {}, d.get("oge") or {}], sort_keys=True, ensure_ascii=False)))
    if key in _CACHE:
        return _CACHE[key]
    s = BeautifulSoup(frag, "html.parser")
    el = s.find(True)
    _bolum_isle(el, d)
    out = _yaz(s)
    if len(_CACHE) > 400:
        _CACHE.clear()
    _CACHE[key] = out
    return out


def _sayfa_bolum(soup):
    """Diğer sayfalarda sayfanın kendi içeriği: <main> (yoksa gövde)."""
    return soup.find("main") or soup.body


def _seo_uygula(soup, d):
    al = d.get("alan") or {}
    if "title" in al and soup.title is not None:
        v = str(al["title"].get("v") or "").strip()[:200]
        if v:
            soup.title.string = v
            for m in soup.find_all("meta", attrs={"property": "og:title"}) + soup.find_all("meta", attrs={"name": "twitter:title"}):
                m["content"] = v
    if "desc" in al:
        v = str(al["desc"].get("v") or "").strip()[:400]
        if v:
            for m in soup.find_all("meta", attrs={"name": "description"}) + soup.find_all("meta", attrs={"property": "og:description"}) + soup.find_all("meta", attrs={"name": "twitter:description"}):
                m["content"] = v


def uygula_sayfa(name, html, ayar):
    """Asıl sayfaya tüm ayarları uygula."""
    bl = ayar.get("bolumler") or {}
    sd = (ayar.get("sayfalar") or {}).get(name) or {}
    ana = name == "index.html"
    ana_var = ana and any(k.startswith("ana-") for k in bl) or (ana and ayar.get("sira")) or (ana and bl.get("seo"))
    if ana_var or sd:
        soup = BeautifulSoup(html, "html.parser")
        for b in ORTAK:
            d = bl.get(b["id"]) or {}
            el = _bolum_el(soup, b) if d.get("alan") or d.get("oge") else None
            if el is not None:
                _bolum_isle(el, d)
        if ana:
            secs = ana_bolumler(soup)
            for bid, _ad, el in secs:
                d = bl.get("ana-" + bid) or {}
                if d.get("alan") or d.get("oge"):
                    _bolum_isle(el, d)
            sira = [x for x in (ayar.get("sira") or []) if isinstance(x, str)]
            if sira:
                m = soup.find("main") or soup.body
                by = {bid: el for bid, _ad, el in secs}
                sirali = [by[x] for x in sira if x in by] + [el for bid, _a, el in secs if bid not in sira]
                if [id(e) for e in sirali] != [id(e) for _b, _a, e in secs]:
                    ilk = secs[0][2]
                    yer = soup.new_tag("i")
                    ilk.insert_before(yer)
                    for el in sirali:
                        el.extract()
                    for el in sirali:
                        yer.insert_before(el)
                    yer.decompose()
            if bl.get("seo"):
                _seo_uygula(soup, bl["seo"])
        if sd:
            el = _sayfa_bolum(soup)
            if el is not None:
                _uygula_bolum(el, sd.get("alan") or {})
            _seo_uygula(soup, sd)
        out = _yaz(soup)
        if re.match(r"(?i)\s*<!doctype", html) and out.startswith("<!DOCTYPE"):
            dm = re.search(r"(?i)<!doctype", html)
            out = html[:dm.end()] + out[9:]
    else:
        out = html
        for b in ORTAK:
            d = bl.get(b["id"]) or {}
            if not (d.get("alan") or d.get("oge")):
                continue
            r = _blok_bul(out, b)
            if r:
                out = out[:r[0]] + _parca_uygula(out[r[0]:r[1]], b, d) + out[r[1]:]
    try:                                           # site kampanyası (tür, süre, aç/kapat, görünüm)
        import kampanya_pisir
        out = kampanya_pisir.uygula(out, None, name)
    except Exception:                              # noqa: BLE001
        pass
    try:                                           # panelden değişen paket fiyatları (sabit fiyat yazıları)
        import fiyat_pisir
        out = fiyat_pisir.uygula(out)
    except Exception:                              # noqa: BLE001
        pass
    css, gurl = css_ve_font(ayar, name)
    return _css_ekle(out, css, gurl)


# ------------------------------------------------------------------ pişirme

def sayfa_listesi():
    d = site_dir()
    return sorted(f for f in os.listdir(d) if f.endswith(".html") and NAME.match(f))


def pisir(ayar=None, sadece=None):
    """Ayarları yayın klasöründeki sayfalara uygula. Dönüş: {yazilan, ayni, hata}."""
    with _LOCK:
        ayar = ayar or ayar_oku()
        durum = _durum()
        yd, sd, o = yayin_dir(), site_dir(), ovr_dir()
        gelis = yd != sd
        res = {"yazilan": 0, "ayni": 0, "hata": 0}
        for name in (sadece or sayfa_listesi()):
            try:
                a = asil(name, durum)
                out = uygula_sayfa(name, a, ayar)
                hedef = os.path.join(yd, name)
                if gelis:
                    if out == a:
                        if os.path.isfile(hedef):
                            os.remove(hedef)
                        res["ayni"] += 1
                    else:
                        open(hedef, "w", encoding="utf-8").write(out)
                        res["yazilan"] += 1
                    continue
                cur = open(hedef, encoding="utf-8").read() if os.path.isfile(hedef) else ""
                if out == a:
                    if cur != a:
                        open(hedef, "w", encoding="utf-8").write(a)
                        res["yazilan"] += 1
                    else:
                        res["ayni"] += 1
                    durum.pop(name, None)
                    ac = os.path.join(o, "asil", name)
                    if os.path.isfile(ac):
                        os.remove(ac)
                    continue
                ac = os.path.join(o, "asil", name)
                if not os.path.isfile(ac) or open(ac, encoding="utf-8").read() != a:
                    open(ac, "w", encoding="utf-8").write(a)
                if cur != out:
                    tmp = hedef + ".ok-tmp"
                    open(tmp, "w", encoding="utf-8").write(out)
                    os.replace(tmp, hedef)
                    res["yazilan"] += 1
                else:
                    res["ayni"] += 1
                durum[name] = {"pis": _md5(out), "asil": _md5(a)}
            except Exception:
                res["hata"] += 1
        _durum_yaz(durum)
        return res


def acilista_pisir():
    """Uygulama açılırken (yeni sürüm yayınlanınca yayın hattı sayfaların üzerine yazar) ayarları yeniden uygula.
    Eski düzenleyicinin tam sayfa kopyalarını da bir kez veriye çevirir."""
    try:
        _eski_kopyalari_cevir()
        a = ayar_oku()
        try:
            import fiyat_pisir
            fd = fiyat_pisir.degisik()
        except Exception:                          # noqa: BLE001
            fd = False
        try:
            import kampanya_pisir
            kd = kampanya_pisir.degisik()
        except Exception:                          # noqa: BLE001
            kd = False
        if a.get("bolumler") or a.get("sayfalar") or a.get("genel") or a.get("sira") or _durum() or fd or kd:
            return pisir(a)
    except Exception:
        return None
    return None


def _eski_kopyalari_cevir():
    """Eski düzenleyici sayfanın tamamını anasite_ozel/<sayfa>.html olarak yazıyordu. O kopyalardaki yazı ve görsel
    farklarını sayfa ayarına çevirir, kopyayı anasite_ozel/eski/ klasörüne kaldırır (silinmez)."""
    o = ovr_dir()
    kop = [f for f in os.listdir(o) if f.endswith(".html") and NAME.match(f)]
    if not kop or yayin_dir() == o:
        return 0
    ayar = ayar_oku()
    os.makedirs(os.path.join(o, "eski"), exist_ok=True)
    n = 0
    for f in kop:
        try:
            src = os.path.join(site_dir(), f)
            if os.path.isfile(src):
                a = BeautifulSoup(open(src, encoding="utf-8").read(), "html.parser")
                k = BeautifulSoup(open(os.path.join(o, f), encoding="utf-8").read(), "html.parser")
                hedef = ayar["bolumler"].setdefault("ana-" + "x", {}) if False else None
                al = {}
                ea, ek = _sayfa_bolum(a), _sayfa_bolum(k)
                if ea is not None and ek is not None:
                    ma, mk = _metinler(ea), _metinler(ek)
                    if len(ma) == len(mk):
                        for i, ((ta, _g), (tk, _g2)) in enumerate(zip(ma, mk)):
                            if ta.strip() != tk.strip():
                                al["m%d" % i] = {"v": tk.strip(), "o": ta.strip()}
                    ia, ik = ea.find_all("img"), ek.find_all("img")
                    if len(ia) == len(ik):
                        for i, (x, y) in enumerate(zip(ia, ik)):
                            if (x.get("src") or "") != (y.get("src") or ""):
                                al["g%d" % i] = {"v": y.get("src") or "", "o": x.get("src") or ""}
                if a.title and k.title and a.title.get_text().strip() != k.title.get_text().strip():
                    al["title"] = {"v": k.title.get_text().strip(), "o": a.title.get_text().strip()}
                da, dk = a.find("meta", attrs={"name": "description"}), k.find("meta", attrs={"name": "description"})
                if da is not None and dk is not None and da.get("content") != dk.get("content"):
                    al["desc"] = {"v": dk.get("content") or "", "o": da.get("content") or ""}
                if al:
                    if f == "index.html":
                        sd = {kk: vv for kk, vv in al.items() if kk in ("title", "desc")}
                        if sd:
                            ayar["bolumler"].setdefault("seo", {}).setdefault("alan", {}).update(sd)
                    else:
                        ayar["sayfalar"].setdefault(f, {}).setdefault("alan", {}).update(al)
            shutil.move(os.path.join(o, f), os.path.join(o, "eski", f))
            n += 1
        except Exception:
            continue
    if n:
        ayar_yaz(ayar, "eski düzenleyiciden aktarıldı")
    return n


# ------------------------------------------------------------------ ekran verisi

def _stil_bos():
    return {k: "" for k in STIL_ALAN}


def _alan_birlestir(lst, kayit):
    """Asıl alan listesine kaydedilmiş değerleri işle (ekranda güncel değer görünsün, asıl değer ayrıca dursun)."""
    kayit = kayit or {}
    for a in lst:
        a["o"] = a["v"]
        d = kayit.get(a["k"])
        if not isinstance(d, dict):
            continue
        if d.get("o", a["v"]) != a["v"] and a["tip"] in ("metin", "baglanti", "gorsel"):
            a["kaydi"] = True                      # asıl değişmiş: kayıt yazısından eşlenir
        if "v" in d:
            a["v"] = d["v"]
            a["degisti"] = d["v"] != a["o"]
        for x in ("alt", "poster", "yeni", "w", "h"):
            if x in d:
                a[x] = d[x]
                a["degisti"] = True
    return lst


def ekran(ayar=None):
    ayar = ayar or ayar_oku()
    bl = ayar.get("bolumler") or {}
    a = BeautifulSoup(asil("index.html"), "html.parser")
    ortak = []
    for b in ORTAK:
        el = _bolum_el(a, b)
        if el is None:
            continue
        d = bl.get(b["id"]) or {}
        ortak.append({"id": b["id"], "ad": b["ad"], "acik": b["acik"], "gizli": bool(d.get("gizli")),
                      "stil": dict(_stil_bos(), **(d.get("stil") or {})), "alanlar": _alan_birlestir(alanlar(el), d.get("alan")),
                      "ogeler": oge_ekran(el, d.get("oge")), "sayfa_sayisi": None})
    ana = []
    secs = ana_bolumler(a)
    for bid, ad, el in secs:
        d = bl.get("ana-" + bid) or {}
        ana.append({"id": "ana-" + bid, "kisa": bid, "ad": ad, "gizli": bool(d.get("gizli")), "sel": _ana_sel(bid, el),
                    "stil": dict(_stil_bos(), **(d.get("stil") or {})), "alanlar": _alan_birlestir(alanlar(el), d.get("alan")),
                    "ogeler": oge_ekran(el, d.get("oge"))})
    sira = [x for x in (ayar.get("sira") or []) if any(s["kisa"] == x for s in ana)]
    asl = [x["kisa"] for x in ana]
    ana.sort(key=lambda s: sira.index(s["kisa"]) if s["kisa"] in sira else len(sira) + asl.index(s["kisa"]))
    seo_al = [{"k": "title", "tip": "metin", "ad": "Sekme başlığı (Google'da görünen başlık)", "grup": "", "v": a.title.get_text().strip() if a.title else "", "uzun": True},
              {"k": "desc", "tip": "metin", "ad": "Arama sonucu açıklaması", "grup": "", "uzun": True,
               "v": (a.find("meta", attrs={"name": "description"}) or {}).get("content", "") if a.find("meta", attrs={"name": "description"}) else ""}]
    seo = {"id": "seo", "ad": "Google başlığı ve açıklaması", "alanlar": _alan_birlestir(seo_al, (bl.get("seo") or {}).get("alan"))}
    say = {}
    for b in ORTAK:
        say[b["id"]] = 0
    return {"ortak": ortak, "ana": ana, "seo": seo, "genel": dict({"font": "", "hfont": ""}, **(ayar.get("genel") or {})),
            "fontlar": [{"ad": k, "yerel": bool(v.get("yerel"))} for k, v in FONTLAR.items()],
            "guncel": ayar.get("guncel", ""), "kim": ayar.get("kim", ""), "duzenli_sayfa": sorted((ayar.get("sayfalar") or {}).keys())}


def sayfa_ekran(name, ayar=None):
    if name == "index.html":
        raise ValueError("Ana sayfa bölümler sekmesinden düzenlenir")
    ayar = ayar or ayar_oku()
    a = BeautifulSoup(asil(name), "html.parser")
    el = _sayfa_bolum(a)
    sd = (ayar.get("sayfalar") or {}).get(name) or {}
    al = alanlar(el) if el is not None else []
    seo_al = [{"k": "title", "tip": "metin", "ad": "Sekme başlığı (title)", "grup": "Arama", "v": a.title.get_text().strip() if a.title else "", "uzun": True}]
    md = a.find("meta", attrs={"name": "description"})
    if md is not None:
        seo_al.append({"k": "desc", "tip": "metin", "ad": "Arama sonucu açıklaması", "grup": "Arama", "v": md.get("content", ""), "uzun": True})
    return {"name": name, "alanlar": _alan_birlestir(seo_al + al, sd.get("alan")), "duzenli": bool(sd)}


# ------------------------------------------------------------------ kayıt

def _temiz_alan(gelen, mevcut):
    """Ekrandan gelen {k: {v, o, alt, ...}}: yalnız değişenler saklanır; asıla dönen alan silinir."""
    out = dict(mevcut or {})
    for k, d in (gelen or {}).items():
        if not re.fullmatch(r"(m|a|g|v|p)\d{1,5}|title|desc", str(k)) or not isinstance(d, dict):
            continue
        o = str(d.get("o") or "")[:4000]
        x = {"o": o}
        if "v" in d:
            x["v"] = str(d.get("v") or "")[:4000]
        for e in ("alt", "poster", "w", "h"):
            if e in d:
                x[e] = str(d[e] or "")[:400]
        if "yeni" in d:
            x["yeni"] = bool(d["yeni"])
        if d.get("sifirla") or (x.get("v", o) == o and not any(e in x for e in ("alt", "poster", "w", "h", "yeni"))):
            out.pop(k, None)
            continue
        out[k] = x
    return out


def kaydet(gelen, kim=""):
    """gelen: {genel: {...}, bolumler: {id: {gizli, stil, alan}}, sira: [...], sayfa: {name, alan}}"""
    with _LOCK:
        ayar = ayar_oku()
        bl = ayar.setdefault("bolumler", {})
        if isinstance(gelen.get("genel"), dict):
            g = ayar.setdefault("genel", {})
            for k in ("font", "hfont"):
                if k in gelen["genel"]:
                    v = _f(gelen["genel"][k])
                    if v:
                        g[k] = v
                    else:
                        g.pop(k, None)
        izinli = set(ORTAK_ID) | {"seo"}
        a = BeautifulSoup(asil("index.html"), "html.parser")
        ana_el = {"ana-" + bid: el for bid, _ad, el in ana_bolumler(a)}
        ana = {k: _ana_sel(k[4:], el) for k, el in ana_el.items()}
        for bid, d in (gelen.get("bolumler") or {}).items():
            if not isinstance(d, dict) or (bid not in izinli and bid not in ana):
                continue
            cur = bl.get(bid) or {}
            if isinstance(d.get("oge"), dict) and bid != "seo":
                sec = ana_el.get(bid) if bid in ana_el else _bolum_el(a, ORTAK_ID[bid])
                og = _temiz_oge(d["oge"], cur.get("oge"), sec) if sec is not None else {}
                if og:
                    cur["oge"] = og
                else:
                    cur.pop("oge", None)
            if "gizli" in d and bid != "seo":
                if d["gizli"]:
                    cur["gizli"] = True
                else:
                    cur.pop("gizli", None)
            if isinstance(d.get("stil"), dict) and bid != "seo":
                st = dict(cur.get("stil") or {})
                for k in STIL_ALAN:
                    if k not in d["stil"]:
                        continue
                    v = str(d["stil"][k] or "")
                    ok = _f(v) if k in ("font", "hfont") else (v if _RENK.match(v) else "")
                    if ok:
                        st[k] = ok
                    else:
                        st.pop(k, None)
                if st:
                    cur["stil"] = st
                else:
                    cur.pop("stil", None)
            if isinstance(d.get("alan"), dict):
                al = _temiz_alan(d["alan"], cur.get("alan"))
                if al:
                    cur["alan"] = al
                else:
                    cur.pop("alan", None)
            if d.get("sifirla"):
                cur = {}
            if bid in ana:
                cur["_sel"] = ana[bid]
            if {k for k in cur if k != "_sel"}:
                bl[bid] = cur
            else:
                bl.pop(bid, None)
        if isinstance(gelen.get("sira"), list):
            gecerli = [k[4:] for k in ana]
            s = [str(x) for x in gelen["sira"] if str(x) in gecerli]
            ayar["sira"] = s if s != gecerli[:len(s)] or len(s) != len(gecerli) else []
        sp = gelen.get("sayfa")
        sadece = None
        if isinstance(sp, dict) and NAME.match(str(sp.get("name") or "")) and sp["name"] != "index.html":
            name = sp["name"]
            asil(name)
            sd = (ayar.setdefault("sayfalar", {})).get(name) or {}
            if sp.get("sifirla"):
                sd = {}
            elif isinstance(sp.get("alan"), dict):
                al = _temiz_alan(sp["alan"], sd.get("alan"))
                sd = {"alan": al} if al else {}
            if sd:
                ayar["sayfalar"][name] = sd
            else:
                ayar["sayfalar"].pop(name, None)
            if not gelen.get("bolumler") and not gelen.get("genel") and "sira" not in gelen:
                sadece = [name]
        ayar = ayar_yaz(ayar, kim)
        r = pisir(ayar, sadece)
        return {"ok": True, "pisirme": r, "guncel": ayar["guncel"]}


def geri_al(gid, kim=""):
    with _LOCK:
        d = gecmis_oku(gid)
        d = ayar_yaz(d, kim)
        return {"ok": True, "pisirme": pisir(d), "guncel": d["guncel"]}


def onizle(gelen):
    """Kaydetmeden ana sayfanın yeni halini üret (ekrandaki önizleme için)."""
    ayar = copy.deepcopy(ayar_oku())
    bl = ayar.setdefault("bolumler", {})
    a = BeautifulSoup(asil("index.html"), "html.parser")
    ana_el = {"ana-" + bid: el for bid, _ad, el in ana_bolumler(a)}
    ana = {k: _ana_sel(k[4:], el) for k, el in ana_el.items()}
    for bid, d in (gelen.get("bolumler") or {}).items():
        if not isinstance(d, dict) or (bid not in ORTAK_ID and bid not in ana and bid != "seo"):
            continue
        cur = bl.get(bid) or {}
        if isinstance(d.get("oge"), dict) and bid != "seo":
            sec = ana_el.get(bid) if bid in ana_el else _bolum_el(a, ORTAK_ID[bid])
            if sec is not None:
                cur["oge"] = _temiz_oge(d["oge"], cur.get("oge"), sec)
        if "gizli" in d:
            cur["gizli"] = bool(d["gizli"])
        if isinstance(d.get("stil"), dict):
            cur["stil"] = {k: v for k, v in d["stil"].items() if k in STIL_ALAN and v}
        if isinstance(d.get("alan"), dict):
            cur["alan"] = _temiz_alan(d["alan"], cur.get("alan"))
        if bid in ana:
            cur["_sel"] = ana[bid]
        bl[bid] = cur
    if isinstance(gelen.get("genel"), dict):
        ayar["genel"] = {k: _f(v) for k, v in gelen["genel"].items() if k in ("font", "hfont") and _f(v)}
    if isinstance(gelen.get("sira"), list):
        ayar["sira"] = [str(x) for x in gelen["sira"]]
    html = uygula_sayfa("index.html", asil("index.html"), ayar)
    return html.replace("<head>", '<head><base href="/">', 1) if "<base " not in html else html


# ------------------------------------------------------------------ yollar

def register(api_router, db, deps):
    from fastapi import Depends, HTTPException
    from fastapi.responses import HTMLResponse
    require_admin = deps["require_admin"]

    def yalniz_platform():
        import tenant as _tn
        if _tn.current():
            raise HTTPException(status_code=403, detail="Bu işlem yalnızca platform sahibine açık")

    def hata(e):
        if isinstance(e, FileNotFoundError):
            return HTTPException(404, "Sayfa yok")
        return HTTPException(400, str(e) or "Geçersiz istek")

    @api_router.get("/admin/anasite/bolumler")
    async def bolumler(me: dict = Depends(require_admin)):
        yalniz_platform()
        try:
            return ekran()
        except (ValueError, FileNotFoundError) as e:
            raise hata(e)

    @api_router.put("/admin/anasite/bolumler")
    async def bolumler_kaydet(payload: dict, me: dict = Depends(require_admin)):
        yalniz_platform()
        import asyncio
        try:
            r = await asyncio.get_event_loop().run_in_executor(None, lambda: kaydet(payload or {}, me.get("email", "")))
        except (ValueError, FileNotFoundError) as e:
            raise hata(e)
        try:
            import governance
            await governance.audit(db.main(), me, "ANA SİTE", "Bölüm ayarları kaydedildi: " + ", ".join(sorted((payload.get("bolumler") or {}).keys()))[:300])
        except Exception:
            pass
        return r

    @api_router.post("/admin/anasite/onizle", response_class=HTMLResponse)
    async def bolumler_onizle(payload: dict, me: dict = Depends(require_admin)):
        yalniz_platform()
        try:
            return HTMLResponse(onizle(payload or {}), headers={"Cache-Control": "no-store"})
        except (ValueError, FileNotFoundError) as e:
            raise hata(e)

    @api_router.get("/admin/anasite/gecmis")
    async def gecmis(me: dict = Depends(require_admin)):
        yalniz_platform()
        return {"surumler": gecmis_liste()}

    @api_router.post("/admin/anasite/gecmis/{gid}")
    async def gecmis_don(gid: str, me: dict = Depends(require_admin)):
        yalniz_platform()
        import asyncio
        try:
            return await asyncio.get_event_loop().run_in_executor(None, lambda: geri_al(gid, me.get("email", "")))
        except ValueError as e:
            raise hata(e)

    @api_router.get("/admin/anasite/sayfa")
    async def sayfa(name: str, me: dict = Depends(require_admin)):
        yalniz_platform()
        try:
            return sayfa_ekran(name)
        except (ValueError, FileNotFoundError) as e:
            raise hata(e)

    @api_router.put("/admin/anasite/sayfa")
    async def sayfa_kaydet(payload: dict, me: dict = Depends(require_admin)):
        yalniz_platform()
        import asyncio
        name = str((payload or {}).get("name") or "")
        try:
            return await asyncio.get_event_loop().run_in_executor(None, lambda: kaydet({"sayfa": {"name": name, "alan": payload.get("alan") or {}}}, me.get("email", "")))
        except (ValueError, FileNotFoundError) as e:
            raise hata(e)

    @api_router.delete("/admin/anasite/sayfa")
    async def sayfa_sifirla(name: str, me: dict = Depends(require_admin)):
        yalniz_platform()
        import asyncio
        try:
            return await asyncio.get_event_loop().run_in_executor(None, lambda: kaydet({"sayfa": {"name": name, "sifirla": True}}, me.get("email", "")))
        except (ValueError, FileNotFoundError) as e:
            raise hata(e)
