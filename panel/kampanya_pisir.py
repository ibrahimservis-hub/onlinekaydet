# -*- coding: utf-8 -*-
"""Sitedeki kampanya yazılarını ve kampanya bölümlerinin görünümünü panelden gelen ayara göre yeniler.

Sitenin ~530 sayfasında "İlk 6 ay ücretsiz" kampanyası düz metin olarak yazılı (üst şerit, mobil menü kartı, mega menü,
alt bilgi, sektör sayfaları, SSS, Google için JSON-LD, başlık ve açıklama etiketleri). Sahip panelinde site kampanyası
değişince (ör. "1 yıl al 1 yıl bedava", "%20 indirim", farklı ay sayısı ya da pasif) bütün bu yazılar ve bölümler birlikte
değişmeli. Yöntem fiyat_pisir ile aynı:
- Sayfalar her zaman varsayılan kampanyayla (ilk 6 ay ücretsiz, varsayılan görünümler) yazılıdır.
- Güncel ayar anasite_ozel/kampanya.json'a yazılır (panelden kayıtta ve açılışta).
- Pişirme sırasında (anasite_bolum.uygula_sayfa) kampanya bölümleri seçilen görünümle yeniden üretilir, metinler kurallarla
  değiştirilir. Varsayılan ayarda sayfa hiç değişmez.
"""
import kampanya_rozet
import json
import threading
import os
import re
from datetime import date, datetime, timedelta, timezone

TR = timezone(timedelta(hours=3))

SERITLER = [  # üst şerit (duyuru çubuğu) görünümleri
    ("sayac", "Sayaçlı kutular", "Başlık, dönen kısa yazılar ve sayan kutular"),
    ("geri", "Geri sayım", "Bitiş tarihine gün, saat, dakika, saniye"),
    ("takvim", "Bitiş tarihi", "Turuncu başlıklı takvim sayfası, zıplar"),
    ("ilerleme", "Ay çubuğu", "12 ayın kaçının ücretsiz olduğunu gösteren çubuk"),
    ("kayan", "Kayan yazı", "Kampanya cümleleri şerit boyunca akar"),
    ("kupon", "Kupon", "Delikli kenarlı kupon görünümü"),
    ("vurgu", "Turuncu vurgu", "Açık renkli, turuncu zeminli şerit"),
    ("sade", "Tek satır", "Ortada tek satır, sakin görünüm"),
]
ROZETLER = [  # ana sayfa kampanya rozeti ve mobil menü kartı (çizimler: kampanya_rozet.py)
    ("daire", "Dönen daire", "Etrafında dönen yazılı yuvarlak rozet"),
    ("damga", "Mühür", "Tırtıklı kenarlı turuncu mühür, kenarı yavaşça döner"),
    ("daire2", "Yazılı mühür", "Çevresinde kampanya yazısı dönen klasik mühür"),
    ("rozet3", "Kademeli rozet", "İki kat tırtıklı kenar, ters yönlere döner"),
    ("etiket", "Fiyat etiketi", "İpe asılı etiket, sallanır ve üzerinden ışık geçer"),
    ("takvim", "Takvim yaprağı", "Halkalı takvim sayfası, arada bir zıplar"),
    ("kart", "Lacivert kart", "Çipli koyu kart, süzülür ve ışık geçer"),
    ("kurdele", "Kurdele rozeti", "Pilili turuncu rozet ve kurdeleler, hafifçe sallanır"),
    ("patlama", "Patlama yıldızı", "Sivri uçlu yıldız döner, rakam nabız gibi atar"),
    ("madalya", "Madalya", "Boyun kurdeleli madalya, sarkaç gibi sallanır"),
    ("kalkan", "Kalkan", "Lacivert kalkan, turuncu başlık, nabız ve ışık"),
    ("altigen", "Altıgen", "Turuncu altıgen, arada bir kendi etrafında döner"),
    ("bilet", "Bilet", "Koçanlı bilet, titreyerek dikkat çeker"),
    ("balon", "Konuşma balonu", "Turuncu konuşma balonu, zıplar"),
    ("pul", "Posta pulu", "Tırtıklı kenarlı, damgalı pul, süzülür"),
    ("elmas", "Elmas", "Turuncu elmas, nabız gibi atar ve ışık geçer"),
    ("cerceve", "Işıklı çerçeve", "Kenarındaki ampuller sırayla yanıp söner"),
    ("lastik", "Lastik damga", "Eğik turuncu damga, kâğıda basılır gibi vurur"),
    ("kose", "Kıvrık köşe", "Köşesi kıvrık etiket, hafifçe sallanır"),
    ("cip", "Yatay çip", "Lacivert hap, rakam yuvarlağı dalga yayar"),
    ("yildizli", "Yıldızlı mühür", "Lacivert mühür, çevresindeki yıldızlar sırayla parlar"),
    ("gunes", "Güneş", "Işınları dönen turuncu güneş"),
    ("fis", "Fiş", "Barkodlu kasa fişi, hafifçe süzülür"),
    ("yatay", "Bagaj etiketi", "Delikli lacivert etiket, deliğinden sallanır"),
    ("halka", "Dolan halka", "Kampanya oranı kadar tekrar tekrar dolar"),
    ("ekran", "Dijital ekran", "Noktalı ekranda parlayan turuncu rakamlar"),
    ("katman", "Sinyal", "Turuncu rozetten dışa doğru dalgalar yayılır"),
]
SAYACLAR = [  # fiyatlar sayfasındaki kampanya sayacı
    ("cubuk", "Ay çubuğu", "12 kutulu yıl çubuğu"),
    ("takvim", "Aylar takvimi", "Bu aydan başlayan 12 aylık takvim"),
    ("halka", "Halka", "Dolan halka ve gün sayısı"),
    ("sade", "Sade", "Büyük rakam ve düğme"),
]
TURLER = ("ay", "yil", "indirim")
VARSAYILAN = {"aktif": True, "tur": "ay", "n": 6, "x": 1, "y": 1, "p": 20, "bitis": "", "serit": "sayac", "rozet": "daire", "sayac": "cubuk"}
SURUM = 6                                   # kmp-gorunum.css / .js sürümü (değişince artır)
_SNAP = None


# ------------------------------------------------------------------ ayar

def _dosya():
    import anasite_bolum
    return os.path.join(anasite_bolum.ovr_dir(), "kampanya.json")


def temizle(d):
    """Kampanya kaydından ya da panelden gelen sözlükten geçerli ayar."""
    d = d or {}
    o = dict(VARSAYILAN)

    def sayi(k, a, b, v):
        try:
            return max(a, min(b, int(float(d.get(k, v)))))
        except (TypeError, ValueError):
            return v
    o["aktif"] = bool(d.get("aktif", d.get("active", True)))
    o["tur"] = d.get("tur") if d.get("tur") in TURLER else "ay"
    o["n"] = sayi("n", 1, 12, sayi("ucretsiz_ay", 1, 12, 6))
    o["x"] = sayi("x", 1, 2, sayi("al_yil", 1, 2, 1))
    o["y"] = sayi("y", 1, 3, sayi("bedava_yil", 1, 3, 1))
    o["p"] = sayi("p", 5, 90, sayi("indirim", 5, 90, 20))
    b = str(d.get("bitis") or "")[:10]
    o["bitis"] = b if re.fullmatch(r"\d{4}-\d{2}-\d{2}", b) else ""
    for k, lst in (("serit", SERITLER), ("rozet", ROZETLER), ("sayac", SAYACLAR)):
        v = d.get(k) or d.get("gorunum_" + k)
        o[k] = v if v in [x[0] for x in lst] else VARSAYILAN[k]
    if o["tur"] == "ay" and o["n"] == 6 and "n" not in d and "ucretsiz_ay" not in d:
        o["n"] = 6
    return o


_MT = [None]


_ONIZ = threading.local()


def onizle(html, name, c):
    """Önizleme: kayıtlı ayarı değiştirmeden sayfayı verilen ayarla pişirir (anasite_bolum.uygula_sayfa içinden)."""
    import anasite_bolum
    _ONIZ.c = temizle(c)
    try:
        return anasite_bolum.uygula_sayfa(name, html, anasite_bolum.ayar_oku())
    finally:
        _ONIZ.c = None


def galeri(html, c, sec=""):
    """Bütün rozetler tek sayfada, hareketleriyle (panelde "hepsini görün"). html: kampanya uygulanmış ana sayfa."""
    c = temizle(c)
    m = metin(c)
    bas = re.search(r"<head[^>]*>.*?</head>", html, re.S)
    bas = bas.group(0) if bas else "<head></head>"
    bas = re.sub(r"<title>.*?</title>", "<title>Kampanya rozetleri</title>", bas, flags=re.S)
    bas = bas.replace("</head>", """<style>
:root{--ay-ink:#16161a;--ay-d:"Archivo","IBM Plex Sans",system-ui,sans-serif;--ay-m:"IBM Plex Mono",ui-monospace,Menlo,monospace}
html,html body{margin:0;background:#00173d!important;color:#fff;font-family:"IBM Plex Sans",system-ui,sans-serif}
html body main.ay.rzg{display:block;max-width:1240px;margin:0 auto;padding:34px 22px 60px;background:none}
.rzg h1{font:800 30px/1.15 "Archivo","IBM Plex Sans",system-ui,sans-serif;margin:0 0 6px;color:#fff}
.rzg>p{margin:0 0 26px;color:rgba(255,255,255,.7);font-size:15px}
.rzg ol{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px}
.rzg li{background:radial-gradient(120% 90% at 50% 0,#0c3577,#002a66 55%,#00173d);border:1px solid rgba(255,255,255,.1);border-radius:18px;padding:0 0 16px;text-align:center;overflow:hidden}
.rzg li.on{border-color:#ff6b00;box-shadow:inset 0 0 0 1px #ff6b00}
html body main.ay.rzg .ay-kamp{position:relative;height:236px;display:grid;place-items:center}
html body main.ay.rzg .ay-kamp .ay-rozet{position:relative!important;inset:auto!important;margin:0!important;translate:none!important;rotate:none!important;scale:none!important;transform:none!important;flex:none}
html body main.ay.rzg .ay-kamp{padding:22px 0 0!important;box-sizing:border-box!important;margin:0!important;width:auto!important;height:258px!important;min-height:0!important;display:flex!important;align-items:center;justify-content:center;overflow:visible}
.rzg .no{display:inline-block;min-width:22px;padding:2px 6px;margin-right:6px;border-radius:6px;background:rgba(255,255,255,.12);font:700 12px/1.4 system-ui}
.rzg li b{font:700 15px/1.3 "Archivo","IBM Plex Sans",system-ui,sans-serif}
.rzg li small{display:block;margin:5px 14px 0;color:rgba(255,255,255,.66);font-size:13px;line-height:1.4}
.rzg li em{display:inline-block;margin-top:8px;font:600 11px/1 system-ui;letter-spacing:.08em;text-transform:uppercase;color:#ff6b00;font-style:normal}
</style></head>""")
    kut = []
    for i, (k, ad, ac) in enumerate(ROZETLER, 1):
        c2 = dict(c, rozet=k)
        r = blok_rozet(c2, m)
        if k == "daire":
            r = r.replace('class="ay-rozet"', 'class="ay-rozet ay-rozet-d"')
        kut.append('<li class="%s"><div class="ay-kamp">%s</div><b><span class="no">%d</span>%s</b><small>%s</small>%s</li>' % (
            "on" if k == sec else "", r, i, _e(ad), _e(ac), "<em>Şu an seçili</em>" if k == sec else ""))
    return ('<!doctype html><html lang="tr">%s<body><main class="ay rzg"><h1>Ana sayfa kampanya rozetleri</h1>'
            '<p>%s kampanyasıyla %d rozet. Panelde birini seçip kaydedince ana sayfada ve telefon menüsünde o görünür.</p><ol>%s</ol></main></body></html>') % (
        bas, _e(m["baslik"]), len(ROZETLER), "".join(kut))


def guncel():
    """Kayıtlı ayar. Birden çok uygulama süreci aynı dosyayı paylaşır; dosya değiştiyse yeniden okunur."""
    global _SNAP
    oz = getattr(_ONIZ, "c", None)
    if oz:
        return oz
    try:
        mt = os.path.getmtime(_dosya())
    except OSError:
        mt = None
    if _SNAP is None or mt != _MT[0]:
        try:
            _SNAP = temizle(json.load(open(_dosya(), encoding="utf-8")))
        except Exception:                                      # noqa: BLE001
            _SNAP = dict(VARSAYILAN)
        _MT[0] = mt
    return _SNAP


def _anahtar(c):
    """Sayfa çıktısını etkileyen alanlar (kullanılmayan değerler karşılaştırmaya girmez)."""
    k = {"aktif": c["aktif"]}
    if c["aktif"]:
        k.update({"tur": c["tur"], "serit": c["serit"], "rozet": c["rozet"], "sayac": c["sayac"], "bitis": c["bitis"]})
        k.update({"ay": {"n": c["n"]}, "yil": {"x": c["x"], "y": c["y"]}, "indirim": {"p": c["p"]}}[c["tur"]])
    return k


def degisik(c=None):
    return _anahtar(c or guncel()) != _anahtar(VARSAYILAN)


def kaydet(c):
    """Ayarı yazar; sayfa çıktısı değişecekse True."""
    global _SNAP
    yeni = temizle(c)
    eski = guncel()
    if yeni == eski:
        return False
    fp = _dosya()
    json.dump(yeni, open(fp + ".tmp", "w", encoding="utf-8"), ensure_ascii=False)
    os.replace(fp + ".tmp", fp)
    _SNAP = yeni
    _MT[0] = os.path.getmtime(fp)
    return _anahtar(yeni) != _anahtar(eski)


# ------------------------------------------------------------------ metinler

def _ay_ekle(d, ay):
    import calendar
    y, m = divmod(d.month - 1 + ay, 12)
    y, m = d.year + y, m + 1
    return d.replace(year=y, month=m, day=min(d.day, calendar.monthrange(y, m)[1]))


AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def tarih(d):
    return "%d %s %d" % (d.day, AYLAR[d.month - 1], d.year)


def metin(c):
    """Görünümlerin ve metin kurallarının kullandığı kampanya yazıları."""
    n, x, y, p = c["n"], c["x"], c["y"], c["p"]
    bugun = datetime.now(TR).date()
    if not c["aktif"]:
        return {"tur": "kapali", "baslik": "", "kisa": "", "alt": "", "cta": "Ücretsiz deneyin", "buyuk": "", "birim": "", "cip": ""}
    if c["tur"] == "yil":
        bit = _ay_ekle(bugun, 12 * (x + y))
        return {"tur": "yil", "baslik": "%d yıl al, %d yıl bedava" % (x, y), "kisa": "%d yıl alana %d yıl bedava" % (x, y),
                "baslik_t": "%d Yıl Al %d Yıl Bedava" % (x, y), "buyuk": "+%d" % y, "birim": "yıl bedava", "cip": "+%d yıl" % y,
                "alt": "%s pakete %d yıl hediye." % ("Yıllık" if x == 1 else "%d yıllık" % x, y), "cta": "Ücretsiz deneyin",
                "ust": "%d yıl" % x, "ust2": "öde", "bitis": bit, "bitis_s": tarih(bit), "bit_on": "Bugün alana"}
    if c["tur"] == "indirim":
        return {"tur": "indirim", "baslik": "Yıllık paketlerde %%%d indirim" % p, "kisa": "yıllık paketlerde %%%d indirim" % p,
                "baslik_t": "Yıllık Paketlerde %%%d İndirim" % p, "buyuk": "%%%d" % p, "birim": "indirim", "cip": "%%%d" % p,
                "alt": "1 ve 2 yıllık alımlarda geçerli.", "cta": "Ücretsiz deneyin", "ust": "Yıllık", "ust2": "paket"}
    bit = _ay_ekle(bugun, n)
    return {"tur": "ay", "baslik": "İlk %d ay ücretsiz" % n, "kisa": "ilk %d ay ücretsiz" % n, "baslik_t": "İlk %d Ay Ücretsiz" % n,
            "buyuk": str(n), "birim": "ay ücretsiz", "cip": "%d ay" % n, "alt": "Kart bilgisi istenmez.", "cta": "%d ay ücretsiz başlayın" % n,
            "ust": "İlk", "ust2": "", "bitis": bit, "bitis_s": tarih(bit), "bit_on": "Bugün başlayana", "gun": (bit - bugun).days, "kalan": 12 - n}


def _e(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


# ------------------------------------------------------------------ bölümler

def _veri(c, m):
    """İstemcideki kmp-gorunum.js'in kullandığı veri öznitelikleri."""
    a = 'data-kg-tur="%s"' % m["tur"]
    if m["tur"] == "ay":
        a += ' data-kg-ay="%d"' % c["n"]
    elif m["tur"] == "yil":
        a += ' data-kg-ay="%d"' % (12 * (c["x"] + c["y"]))
    if c.get("bitis"):
        a += ' data-kg-bitis="%sT23:59:59+03:00"' % c["bitis"]
    return a


SATIRLAR = ("78 sektöre göre hazır panel.", "550 hazır site teması.")


def blok_kmp(c, m):
    """Üst şerit (<!--kmp-->…<!--/kmp-->) içeriği."""
    if m["tur"] == "kapali":
        return ('<div class="ay-kmp ay-kmp--kapali"><p class="ay-kmp-m"><b>Sektörünüze hazır panel ve site</b>'
                '<span>78 sektör · 550 hazır tema · kurulum desteği</span></p></div>')
    h, alt, look = _e(m["baslik"]), _e(m["alt"]), c["serit"]
    if look == "geri" and not c["bitis"]:
        look = "takvim"
    cta = '<a class="ay-kmp-a" href="/fiyatlar.html#paketler">Paketleri görün</a>'
    if look == "sayac":
        b1 = ('<b data-n="%s">%s</b>' % (m["buyuk"], m["buyuk"])) if m["buyuk"].isdigit() else "<b>%s</b>" % _e(m["buyuk"])
        return ('<div class="ay-kmp"><p class="ay-kmp-m"><b>%s</b><span class="ay-kmp-r" aria-live="off"><i>%s</i><i>%s</i><i>%s</i></span></p>'
                '<ul class="ay-kmp-s" aria-label="Kampanya özeti"><li class="ay-kmp-1">%s<span>%s</span></li><li><b data-n="78">78</b><span>sektör</span></li>'
                '<li><b data-n="550">550</b><span>tema</span></li></ul>%s</div>') % (h, alt, SATIRLAR[0], SATIRLAR[1], b1, _e(m["birim"]), cta)
    v = _veri(c, m)
    bas = '<div class="ay-kmp ay-kmp--%s" %s>' % (look, v)
    if look == "geri":
        kutu = "".join('<span><b data-kg-%s>00</b><small>%s</small></span>' % (k, l) for k, l in (("g", "gün"), ("s", "saat"), ("d", "dakika"), ("n", "saniye")))
        bt = datetime.fromisoformat(c["bitis"]).date()
        return bas + ('<p class="kg-m"><b>%s</b><span>Kampanya %s tarihinde biter.</span></p><p class="kg-geri" aria-label="Kampanyanın bitmesine kalan süre">%s</p>%s</div>'
                      % (h, tarih(bt), kutu, cta))
    if look == "takvim":
        if m["tur"] == "indirim":
            tile = '<span class="kg-yap kg-yap--y"><small>Yıllık</small><b>%s</b><small>indirim</small></span>' % _e(m["buyuk"])
            yazi = '<span>%s</span>' % alt
        else:
            bt = m["bitis"]
            tile = ('<span class="kg-yap" data-kg-yap><small data-kg-ayad>%s</small><b data-kg-gun>%d</b><small data-kg-yil>%d</small></span>'
                    % (AYLAR[bt.month - 1], bt.day, bt.year))
            yazi = '<span>%s <b data-kg-tarih>%s</b> tarihine kadar %s.</span>' % (m["bit_on"], m["bitis_s"], "ücretsiz" if m["tur"] == "ay" else "kullanır")
        return bas + '%s<p class="kg-m"><b>%s</b>%s</p>%s</div>' % (tile, h, yazi, cta)
    if look == "ilerleme":
        if m["tur"] == "ay":
            bar = "".join('<i%s></i>' % (' class="on"' if i < c["n"] else "") for i in range(12))
            et = '<small>12 ayın %d’i ücretsiz</small>' % c["n"] if c["n"] in (1, 5, 8, 11, 12) else '<small>12 ayın %d’%s ücretsiz</small>' % (c["n"], _ek_i(c["n"]))
        elif m["tur"] == "yil":
            bar = "".join('<i class="kg-od"><em>%d. yıl</em></i>' % (i + 1) for i in range(c["x"])) + "".join('<i class="on"><em>%d. yıl</em></i>' % (c["x"] + i + 1) for i in range(c["y"]))
            et = '<small>%d yıl ödersiniz, %d yıl kullanırsınız</small>' % (c["x"], c["x"] + c["y"])
        else:
            bar = '<i class="kg-tam"></i><i class="on" style="--kg-p:%d%%"></i>' % (100 - c["p"])
            et = '<small>Yıllık pakette %%%d daha az ödersiniz</small>' % c["p"]
        return bas + '<p class="kg-m"><b>%s</b>%s</p><span class="kg-bar kg-bar--%s" aria-hidden="true">%s</span>%s</div>' % (h, et, m["tur"], bar, cta)
    if look == "kayan":
        ogeler = [m["baslik"], m["alt"].rstrip("."), "Kurulum ücreti yok", "78 sektöre hazır panel", "550 hazır site teması"]
        tek = "".join("<span>%s</span>" % _e(x) for x in ogeler)
        return bas + '<p class="kg-kay" aria-label="%s"><span class="kg-kay-i" aria-hidden="true">%s%s</span></p>%s</div>' % (h + ". " + alt, tek, tek, cta)
    if look == "kupon":
        return bas + ('<p class="kg-kup"><span class="kg-kup-s"><b>%s</b><small>%s</small></span><span class="kg-kup-g"><b>%s</b><small>%s Kurulum ücreti yok.</small></span></p>%s</div>'
                      % (_e(m["buyuk"]), _e(m["birim"]), h, alt, cta))
    if look == "vurgu":
        return bas + '<p class="kg-m"><em>Kampanya</em><b>%s</b><span>%s</span></p>%s</div>' % (h, alt, cta.replace("ay-kmp-a", "ay-kmp-a kg-koyu"))
    # sade
    return bas + '<p class="kg-m"><b>%s</b><span>%s Kurulum ücreti yok.</span></p>%s</div>' % (h, alt, cta.replace("Paketleri görün", "Paketler"))


def _ek_i(n):
    """12 ayın N'i/ı/u/ü (Türkçe iyelik eki, sayının okunuşuna göre)."""
    return {1: "i", 2: "si", 3: "ü", 4: "ü", 5: "i", 6: "sı", 7: "si", 8: "i", 9: "u", 10: "u", 11: "i", 12: "si"}[n]


def blok_shk(c, m):
    """Mobil menüdeki kampanya kartı."""
    if m["tur"] == "kapali":
        return ""
    cls = "ay-shk" + ("" if c["rozet"] == "daire" and m["tur"] == "ay" and c["n"] == 6 else " ay-shk--%s" % c["rozet"])
    return '<a class="%s" href="/fiyatlar.html#paketler"><span class="ay-shk-r">%s</span><span><b>%s</b><small>%s</small></span></a>' % (
        cls, _e(m["cip"]), _e(m["baslik"]), _e(m["alt"].rstrip(".")))


def blok_rozet(c, m):
    """Ana sayfa giriş bölümündeki kampanya rozeti."""
    if m["tur"] == "kapali":
        return ""
    look = c["rozet"]
    ust = {"ay": "İlk", "yil": "%d yıl al" % c["x"], "indirim": "Yıllık"}[m["tur"]]
    buyuk = {"ay": "%d ay" % c["n"], "yil": "+%d yıl" % c["y"], "indirim": "%%%d" % c["p"]}[m["tur"]]
    alt = {"ay": "ücretsiz", "yil": "bedava", "indirim": "indirim"}[m["tur"]]
    if look == "daire":
        hal = (m["baslik"] + " · " + m["alt"].rstrip(".")) + " · "
        hal = hal.replace("i", "İ") if False else hal
        uz = 388                                   # çemberin tamamı (2πr ≈ 389)
        return ('<div class="ay-rozet" aria-hidden="true"><svg class="ay-rozet-h" viewBox="0 0 160 160"><defs><path id="ay-rz" d="M80 80m-62 0a62 62 0 1 1 124 0a62 62 0 1 1-124 0"/></defs>'
                '<text><textPath href="#ay-rz" textLength="%d">%s</textPath></text></svg><span>%s</span><b>%s</b><span>%s</span></div>') % (uz, _e(_buyuk_tr(hal)), _e(ust), _e(buyuk), _e(alt))
    o = {"ay": c["n"] * 100 // 12, "yil": c["y"] * 100 // max(1, c["x"] + c["y"]), "indirim": c["p"]}[m["tur"]]
    hal = m["baslik"] + " · " + m["alt"].rstrip(".") + " · "
    cizim = kampanya_rozet.svg(look, ust, buyuk, alt, hal, max(8, min(100, o)))
    return '<div class="ay-rozet ay-rozet--%s ay-rozet--svg" aria-hidden="true">%s</div>' % (look, cizim)


def _buyuk_tr(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def blok_kmsay(c, m, btc="fy-btn fy-p km-bt", kuyruk="Fiyatlar aşağıdaki gibi, değişmedi."):
    """Kampanya sayacı (fiyatlar ve "ücretsiz ..." sayfaları). btc: sayfadaki düğme sınıfı, kuyruk: alt cümlenin sonu."""
    if m["tur"] == "kapali":
        return ""
    look = c["sayac"]
    bt = '<a class="%s" href="/demo.html">%s</a>' % (btc, _e(m["cta"]))
    if m["tur"] == "ay":
        n = c["n"]
        top = ('<div class="km-top"><span class="km-n"><b data-kmay>%d</b><small>ay<br>ücretsiz</small></span><span class="km-d"><b data-kmgun>%d</b>'
               '<small>gün ücretsiz · kurulum ücreti yok</small></span>%s</div>') % (n, m["gun"], bt)
        bit = '<p class="km-bit">Bugün başlarsanız ücretsiz kullanımınız <b data-kmbit>%s</b> tarihine kadar sürer. %s</p>' % (m["bitis_s"], kuyruk)
        if look == "cubuk":
            bar = '<div class="km-bar" aria-hidden="true">%s</div>' % "".join('<i%s>%d</i>' % (' class="on"' if i < n else "", i + 1) for i in range(12))
            lj = '<div class="km-lj"><span data-kmlj>1–%d. ay ücretsiz</span><span data-kmlj2>%s</span></div>' % (n, ("%d–12. ay paket fiyatı" % (n + 1)) if n < 12 else "1 yıl boyunca ücretsiz")
            ic = top + bar + lj + bit
            return '<div class="km-say km-fy" data-kmsay data-ay="%d" aria-label="Ücretsiz kullanım sayacı">%s</div>' % (n, ic)
        if look == "takvim":
            simdi = datetime.now(TR).date()
            hucre = "".join('<i%s><b>%s</b><small>%s</small></i>' % (' class="on"' if i < n else "", AYLAR[(simdi.month - 1 + i) % 12][:3],
                                                                    "ücretsiz" if i < n else "paket") for i in range(12))
            ic = top + '<div class="kg-tk" data-kg-tk aria-hidden="true">%s</div>' % hucre + bit
        elif look == "halka":
            ic = ('<div class="kg-hl"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52" class="kg-hl-a"/><circle cx="60" cy="60" r="52" class="kg-hl-b" '
                  'style="--kg-o:%.1f"/></svg><span><b>%d</b><small>ay ücretsiz</small></span></div><div class="kg-hl-y"><p class="kg-hl-g"><b data-kmgun>%d</b> gün ücretsiz kullanım, '
                  'kurulum ücreti yok.</p>%s%s</div>') % (326.7 * (1 - n / 12.0), n, m["gun"], bit, bt)
        else:
            ic = top + bit
        return '<div class="km-say km-fy kg-say kg-say--%s" %s aria-label="Kampanya">%s</div>' % (look, _veri(c, m), ic)
    # yıl ve indirim
    h = _e(m["baslik"])
    if m["tur"] == "yil":
        x, y = c["x"], c["y"]
        top = ('<div class="km-top"><span class="km-n"><b>+%d</b><small>yıl<br>bedava</small></span><span class="km-d"><b>%d yıl</b><small>öde, %d yıl kullan · kurulum ücreti yok</small></span>%s</div>'
               % (y, x, x + y, '<a class="%s" href="/satin-al.html?sure=%s">Kampanyalı satın alın</a>' % (btc, "yillik" if x == 1 else "iki_yil")))
        bit = '<p class="km-bit">Bugün alırsanız lisansınız <b data-kg-tarih>%s</b> tarihine kadar geçerli olur. %s</p>' % (m["bitis_s"], kuyruk)
        if look in ("cubuk", "takvim"):
            hucre = "".join('<i class="kg-od"><b>%d. yıl</b><small>ödersiniz</small></i>' % (i + 1) for i in range(x)) + \
                "".join('<i class="on"><b>%d. yıl</b><small>bedava</small></i>' % (x + i + 1) for i in range(y))
            ic = top + '<div class="kg-tk kg-tk--yil" style="--kg-n:%d" aria-hidden="true">%s</div>' % (x + y, hucre) + bit
        elif look == "halka":
            ic = ('<div class="kg-hl"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52" class="kg-hl-a"/><circle cx="60" cy="60" r="52" class="kg-hl-b" '
                  'style="--kg-o:%.1f"/></svg><span><b>+%d</b><small>yıl bedava</small></span></div><div class="kg-hl-y"><p class="kg-hl-g"><b>%d yıl</b> ödersiniz, <b>%d yıl</b> kullanırsınız.</p>%s%s</div>'
                  % (326.7 * (1 - y / float(x + y)), y, x, x + y, bit, top[top.find('<a class="fy-btn'):top.rfind("</div>")]))
        else:
            ic = top + bit
    else:
        p = c["p"]
        top = ('<div class="km-top"><span class="km-n"><b>%%%d</b><small>yıllık<br>indirim</small></span><span class="km-d"><b>1 ve 2 yıllık</b><small>alımlarda geçerli · kurulum ücreti yok</small></span>%s</div>'
               % (p, '<a class="%s" href="/satin-al.html?sure=yillik">İndirimli satın alın</a>' % btc))
        bit = '<p class="km-bit">İndirim satın alma sayfasında otomatik uygulanır. Aşağıdaki aylık fiyatlar indirimsiz liste fiyatıdır.</p>'
        if look in ("cubuk", "takvim"):
            ic = top + ('<div class="kg-ib" aria-hidden="true"><span class="kg-ib-l"><i></i><small>Liste fiyatı</small></span><span class="kg-ib-k" style="--kg-p:%d%%"><i></i>'
                        '<small>Kampanyalı · %%%d daha az</small></span></div>' % (100 - p, p)) + bit
        elif look == "halka":
            ic = ('<div class="kg-hl"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52" class="kg-hl-a"/><circle cx="60" cy="60" r="52" class="kg-hl-b" '
                  'style="--kg-o:%.1f"/></svg><span><b>%%%d</b><small>indirim</small></span></div><div class="kg-hl-y"><p class="kg-hl-g">Yıllık ve 2 yıllık paketlerde <b>%%%d</b> daha az ödersiniz.</p>%s%s</div>'
                  % (326.7 * (1 - p / 100.0), p, p, bit, top[top.find('<a class="fy-btn'):top.rfind("</div>")]))
        else:
            ic = top + bit
    return '<div class="km-say km-fy kg-say kg-say--%s" %s aria-label="%s">%s</div>' % (look, _veri(c, m), h, ic)


# ------------------------------------------------------------------ metin kuralları

def _bas(s):
    return ("İ" + s[1:]) if s and s[0] == "i" else s[:1].upper() + s[1:]


def _kural_listesi(c, m):
    """(desen, değiştirme) çiftleri; sırayla uygulanır. Değiştirme fonksiyon ya da metin olabilir."""
    t = m["tur"]
    K = []
    if t == "ay":
        n, kalan = c["n"], m["kalan"]
        sonraki = ("Sonraki %d ay" % kalan) if kalan else ""
        # "sonraki 6 ay" yılın kalanı
        if kalan:
            K += [(r"([Ss])onraki 6 ay", lambda mm: mm.group(1) + "onraki %d ay" % kalan)]
        else:
            K += [(r"[;,]\s*sonraki 6 ay[^.;\"<]*", ""), (r"\s?(?:Bitmeden hatırlatırız; )?[Ss]onraki 6 ay[^.;\"<]*[.;]", "")]
        K += [(r"(?<![\d.,+])6 ay(?!lık|lar)\b", "%d ay" % n), (r"İlk 6 Ay", "İlk %d Ay" % n), (r"İLK 6 AY", "İLK %d AY" % n),
              (r"\+6 ay ücretsiz", "+%d ay ücretsiz" % n), (r"6–12\. ay", "%d–12. ay" % (n + 1))]
        return K
    kapali = t == "kapali"
    S, s = m["baslik"], m["kisa"]
    # yılın kalanından söz eden cümleler: kampanya ay değilse anlamsız
    K += [
        (r"\s?Bitmeden hatırlatırız; sonraki 6 ay bugünkü fiyatla\.", ""),
        (r"\s?Sonraki 6 ay [^.;\"<]*(?:;[^.\"<]*)?\.", ""),
        (r"\s?Ücretsiz dönem bitmeden size hatırlatırız\.", ""),
        (r"\s?Ücretsiz dönem bitmeden size hatırlatırız; sonra (\w)", lambda mm: " " + mm.group(1).upper()),
        (r"[;,]\s*sonraki 6 ay [^.;\"<]*", ""),
        (r"(<h2 id=\"ay-fiyat-b\"[^>]*>)İlk 6 ay ücretsiz\.(</h2><p>)Sonra seçtiğiniz paketin fiyatı\. ",
         lambda mm: mm.group(1) + ("Paketler ve fiyatlar." if kapali else _e(S) + ".") + mm.group(2)),
        (r"İlk 6 ay ücretsiz, sonra seçtiğiniz paketin fiyatı\.", "Paketler ve fiyatlar." if kapali else S + "."),
        (r"İlk 6 ay ücretsiz, sonra paket fiyatı", "Paketler ve fiyatlar" if kapali else S),
        (r"ilk 6 ay ücretsiz, kendi işinizle deneyin", "ücretsiz deneyin, kendi işinizle görün"),
        # örnek/deneme hesabı her durumda ücretsizdir (kampanya yoksa 7 gün)
        (r"([Öö]rnek|[Dd]emo) hesabı ilk 6 ay ücretsizdir", r"\1 hesabı ücretsizdir"),
        (r"örnek ilk 6 ay ücretsiz", "örnek hesap ücretsiz"),
        (r"[İi]lk 6 ay ücretsiz (dene(?:me|yin|yebilirsiniz|nebilir|yerek))", lambda mm: ("Ü" if mm.group(0)[0] == "İ" else "ü") + "cretsiz " + mm.group(1)),
        (r"ilk 6 ay ücretsiz deneme", "ücretsiz deneme"),
        # çağrı düğmeleri
        (r"(?<![İi]lk )6 ay ücretsiz başlayın", "Ücretsiz deneyin"),
        (r"(?<=[,;] )Ücretsiz deneyin", "ücretsiz deneyin"),
        (r"(?<![İi]lk )6 ay ücretsiz kullanın", "Ücretsiz deneyin"),
        (r"İlk 6 ay ücretsiz başlayın", "Ücretsiz deneyin"),
        (r"İlk 6 ay ücretsiz kullanın", "Ücretsiz deneyin"),
        (r"Mağazanızı 6 ay ücretsiz açın", "Mağazanızı hemen açın"),
        (r"sitenizi ilk 6 ay ücretsiz açın", "sitenizi hemen açın"),
        (r"Aynı tema ile 6 ay ücretsiz sitenizi kurun", "Aynı tema ile sitenizi kurun"),
        (r"ilk 6 ay ücretsiz kurun", "hemen kurun"),
        # "hiçbir ücret ödemeden"
        (r"ilk 6 ay hiçbir ücret ödemeden kullanın", "hemen kullanmaya başlayın" if kapali else
         ("%d yıl alın, %d yıl bedava kullanın" % (c["x"], c["y"]) if t == "yil" else "yıllık paketlerde %%%d indirimle başlayın" % c["p"])),
        (r"İlk 6 ay hiçbir ücret ödemeden (\w)", lambda mm: (mm.group(1).upper() if kapali else S + " kampanyasıyla " + mm.group(1))),
        # SSS: ücretsiz dönemi anlatan sorular kampanya ay değilse kaldırılır (sayfa ve JSON-LD)
        ("__SSS__", None),
        (r"6 ay sonra (\w)", lambda mm: mm.group(1).upper()),
        (r"(\w) 6 ay sonra ", lambda mm: mm.group(1) + " "),
        (r"İlk 6 ay bizden\.", "" if kapali else ("%d yıl bizden." % c["y"] if t == "yil" else "%%%d indirim bizden." % c["p"])),
        (r", ilk 6 ay(?=</h1>)", ""),
        (r"(?<=te )[İi]lk 6 ay ücretsizdir", "ücretsiz deneme hesabı açabilirsiniz" if kapali else s + " kampanyası geçerlidir"),
        (r"(?<=te )[İi]lk 6 ay ücretsiz(?=\.)", "ücretsiz deneme var" if kapali else s),
        (r"[İi]lk 6 ay ücretsiz denersiniz", "ücretsiz denersiniz"),
        (r": ilk 6 ay ücretsiz paket(?=</h1>)", ": hazır paket" if kapali else ": " + s),
        (r": ilk 6 ay (?:yasal ve )?ücretsiz kullanın", ": ücretsiz deneme hesabıyla başlayın"),
        (r"([:,]) ilk 6 ay ücretsiz(?=</h1>)", lambda mm: "" if kapali else mm.group(1) + " " + s),
        (r"(?<=[a-zçğıöşü]) ilk 6 ay ücretsiz\.", " tek panelde." if kapali else " tek panelde; " + s + "."),
        (r" için [İi]lk 6 ay ücretsizdir", " için de ücretsiz deneme hesabı açabilirsiniz" if kapali else " için " + s + " kampanyası geçerlidir"),
        (r"ilk 6 ay bizden", "kurulum bizden" if kapali else ("%d yıl bizden" % c["y"] if t == "yil" else "%%%d indirim bizden" % c["p"])),
    ]
    # başlık ve açıklama etiketleri (Baş Harfleri Büyük)
    if kapali:
        K += [(r" · İlk 6 Ay Ücretsiz", ""), (r", İlk 6 Ay \|", " |"), (r"İlk 6 Ay Ücretsiz \| ", "Fiyatlar | "), (r"İlk 6 Ay Ücretsiz (\w)", r"\1"),
              (r"İlk 6 Ay, ", ""), (r"İlk 6 Ay \|", "Hemen Başlayın |")]
    else:
        K += [(r"İlk 6 Ay Ücretsiz", m["baslik_t"]), (r"İlk 6 Ay\b", m["baslik_t"])]
    K += [(r"İLK 6 AY ÜCRETSİZ", _buyuk_tr(S) if S else "")]
    # çekirdek: "yeni hesaplar ilk 6 ay ücretsizdir", "ilk 6 ay ücretsiz(dir)", "ilk 6 ay ücret alınmaz/ödemezsiniz"
    cek = [r"[Yy]eni hesaplar(?:da)? ilk 6 ay ücretsizdir", r"[Tt]üm paketlerde yeni hesaplar ilk 6 ay ücretsizdir",
           r"[Hh]esabınız ilk 6 ay ücretsiz açık kalır", r"[İi]lk 6 ay ücret alınmaz", r"[İi]lk 6 ay ücret ödemezsiniz",
           r"[İi]lk 6 ay cari ve alacak takibi, çek-senet ve ödeme hatırlatma dahil her ekran ücretsiz açıktır",
           r"[İi]lk 6 ay (?:yasal olarak |yasal ve )?ücretsiz(?:dir)?", r"6 ay ücretsiz"]
    for i, k in enumerate(cek):
        if kapali or i in (3, 4, 5):
            K += _sil_kurali(k)
        elif i in (0, 1):
            yer = ("yeni hesaplarda %s" % s) if t == "yil" else "yeni hesaplarda yıllık paketler %%%d indirimli" % c["p"]
            K += [(k, lambda mm, yer=yer: _harf(mm.group(0), yer))]
        elif i == 2:
            K += [(k, lambda mm: _harf(mm.group(0), "hesabınız hemen açılır"))]
        else:
            K += [(r"(?<=>)" + k + r"(?=<)", S), (r"(?<=\")" + k + r"(?=\")", S),
                  (k, lambda mm: _harf(mm.group(0), s + (" kampanyası geçerlidir" if mm.group(0).endswith("dir") else "")))]
    K += [(r"Burada (?:ilk )?6 ay (?:boyunca )?(?:sınır yoktur|bütün ekranlar açık)\.", "Burada bütün ekranlar açık." if not kapali else "Bütün ekranlar açık.")]
    K += [(r"\s{2,}(?=[^<>]*<)", " ")] if False else []
    return K


def _harf(orj, yeni):
    return _bas(yeni) if orj[:1].isupper() else yeni


def _sil_kurali(k):
    """Çekirdek ifadeyi noktalamasıyla birlikte siler."""
    return [
        (r"[,;]\s*" + k + r"(?=[.!\"<])", ""),                                     # "..., ilk 6 ay ücretsiz."
        (r"[,;]\s*" + k + r"(?=[,;])", ""),                                       # "..., ilk 6 ay ücretsiz, kurulum ..."
        (k + r"\s*[,;]\s*(?:ve\s+)?(\w)", lambda mm: mm.group(1).upper() if mm.group(0)[0].isupper() else mm.group(1)),
        (k + r" ve (\w)", lambda mm: mm.group(1).upper() if mm.group(0)[0].isupper() else mm.group(1)),
        (r"(?:(?<=[>\"])|(?<=\. )|(?<=; ))" + k + r"\.\s?", ""),               # tek başına cümle
        (r"(?<=[>\"])" + k + r"(?=[<\"])", "Kurulum ücreti yok"),                  # tek başına başlık / çip
        (r"(?:,\s*)?" + k, ""),
    ]


SSS_SIL = (r"İlk 6 ay gerçekten ücretsiz mi\?", r"6 ay bitince ne olur\?", r"İlk 6 ay ücretsiz kampanyası nasıl işler\?", r"6 ay sonra sitem kapanır mı\?",
           r"6 ay sonra hangi paket gerekir\?")


def _sss_sil(html):
    for q in SSS_SIL:
        html = re.sub(r"<details[^>]*>\s*<summary[^>]*>" + q + r"</summary>.*?</details>", "", html, flags=re.S)
        jq = r"\{\"@type\": \"Question\", \"name\": \"" + q + r"\", \"acceptedAnswer\": \{\"@type\": \"Answer\", \"text\": \"(?:[^\"\\]|\\.)*\"\}\}"
        html = re.sub(r", " + jq, "", html)
        html = re.sub(jq + r", ", "", html)
        html = re.sub(r"\"mainEntity\": \[" + jq + r"\]", "\"mainEntity\": []", html)
    return html


def metin_uygula(html, c, m):
    for d, r in _kural_listesi(c, m):
        if d == "__SSS__":
            html = _sss_sil(html)
            continue
        html = re.sub(d, r, html)
    return html


# ------------------------------------------------------------------ sayfa

_KMP = re.compile(r"<!--kmp-->.*?<!--/kmp-->", re.S)
_SHK = re.compile(r"<!--shk-->.*?<!--/shk-->", re.S)
_ROZ = re.compile(r'<div class="ay-rozet" aria-hidden="true">.*?</div>', re.S)
_SAY = re.compile(r'<div class="km-say[^"]*" data-kmsay[^>]*>')


def _div_sonu(html, i):
    """i konumunda başlayan <div>'in kapanışının sonu."""
    d = 0
    for t in re.finditer(r"<(/?)div\b[^>]*>", html[i:]):
        d += -1 if t.group(1) else 1
        if d == 0:
            return i + t.end()
    return -1


def _kmsay_degistir(html, c, m):
    out, pos = [], 0
    for t in _SAY.finditer(html):
        if t.start() < pos:
            continue
        son = _div_sonu(html, t.start())
        if son < 0:
            break
        eski = html[t.start():son]
        b = re.search(r'<a class="([^"]*km-bt[^"]*)"', eski)
        k = re.search(r"tarihine kadar sürer\. ([^<]*)</p>", eski)
        out.append(html[pos:t.start()])
        kuy = k.group(1) if k else ""
        if m["tur"] != "ay":   # satın almada kart istenir; bu cümle yalnızca ücretsiz ay kampanyasında doğru
            kuy = re.sub(r"\s*Kart bilgisi istenmez\.", "", kuy).strip()
        out.append(blok_kmsay(c, m, b.group(1) if b else "fy-btn fy-p km-bt", kuy))
        pos = son
    out.append(html[pos:])
    html = "".join(out)
    if m["tur"] == "kapali":
        html = re.sub(r'<section class="[^"]*"><div class="(?:w|fy-o)"></div></section>', "", html)
    return html
_FYK = re.compile(r'<p class="fy-kmp">İlk 6 ay ücretsiz</p>')


HARIC = re.compile(r"^tasarim-.*\.html$")
_KORU = re.compile(r'<label for="su-6"[^>]*>.*?</label>', re.S)


def uygula(html, c=None, ad=""):
    c = temizle(c) if c is not None else guncel()
    if not html or (ad and HARIC.match(ad)) or not degisik(c) or "6 ay" not in html and "6 Ay" not in html and "<!--kmp-->" not in html:
        return html
    m = metin(c)
    html = _KMP.sub(lambda _x: "<!--kmp-->" + blok_kmp(c, m) + "<!--/kmp-->", html)
    html = _SHK.sub(lambda _x: "<!--shk-->" + blok_shk(c, m) + "<!--/shk-->", html)
    html = _ROZ.sub(lambda _x: blok_rozet(c, m), html, count=1)
    html = _kmsay_degistir(html, c, m)
    if m["tur"] == "kapali":
        html = _FYK.sub("", html)
    else:
        html = _FYK.sub('<p class="fy-kmp">%s</p>' % _e(m["baslik"]), html)
    korunan = []
    html = _KORU.sub(lambda x: korunan.append(x.group(0)) or "\x00K%d\x00" % (len(korunan) - 1), html)
    html = metin_uygula(html, c, m)
    html = re.sub("\x00K(\\d+)\x00", lambda x: korunan[int(x.group(1))], html)
    html = re.sub(r'<link rel="stylesheet" href="/v9/kmp-gorunum\.css\?v=\d+"><script src="/v9/kmp-gorunum\.js\?v=\d+" defer></script>', "", html)
    if (c["serit"] != "sayac" or c["rozet"] != "daire" or c["sayac"] != "cubuk" or m["tur"] != "ay") and "</head>" in html:
        html = html.replace("</head>", '<link rel="stylesheet" href="/v9/kmp-gorunum.css?v=%d"><script src="/v9/kmp-gorunum.js?v=%d" defer></script></head>' % (SURUM, SURUM), 1)
    return html


# ------------------------------------------------------------------ yayın

async def yenile(db=None, kayit=None):
    """Sürekli kampanya kaydını ayara çevirip kaydeder; çıktı değiştiyse sayfaları yeniden pişirir."""
    import asyncio
    if kayit is None and db is not None:
        kayit = await db.main().site_campaigns.find_one({"always": True}, {"_id": 0})
        if kayit is not None and not kayit.get("rozet_secim_1"):
            # 17 Aralık: sahibinin seçtiği "Mühür" rozeti bir kez yayına alınır; sonra panelden ne seçilirse o kalır
            if kayit.get("gorunum_rozet") in (None, "", "daire"):
                kayit["gorunum_rozet"] = "damga"
            kayit["rozet_secim_1"] = True
            await db.main().site_campaigns.update_one({"always": True}, {"$set": {"gorunum_rozet": kayit["gorunum_rozet"], "rozet_secim_1": True}})
    if kayit is None:
        return {"degisiklik": False}
    if not kaydet(ayar_kayittan(kayit)):
        return {"degisiklik": False}
    import anasite_bolum
    return await asyncio.get_event_loop().run_in_executor(None, anasite_bolum.pisir)


def ayar_kayittan(k):
    """site_campaigns'deki sürekli kampanya kaydından pişirme ayarı."""
    k = k or {}
    bitis = str(k.get("bitis") or "")[:10]
    aktif = bool(k.get("active", True))
    if aktif and bitis:                            # bitiş günü geçtiyse kampanya kendiliğinden kapanır
        try:
            from datetime import datetime, timedelta, timezone
            if datetime.now(timezone(timedelta(hours=3))).date().isoformat() > bitis:
                aktif = False
        except Exception:                          # noqa: BLE001
            pass
    return temizle({"aktif": aktif, "tur": k.get("tur") or "ay", "n": k.get("ucretsiz_ay") or k.get("n") or 6,
                    "x": k.get("al_yil", 1), "y": k.get("bedava_yil", 1), "p": k.get("kamp_indirim") or k.get("indirim") or 20,
                    "bitis": k.get("bitis") or "", "serit": k.get("gorunum_serit"), "rozet": k.get("gorunum_rozet"), "sayac": k.get("gorunum_sayac")})
