# -*- coding: utf-8 -*-
# Bismillahirrahmanirrahim
"""temalar.html sayfasını üretir: son eklenen temalar, bütün temaların aranabilir kataloğu ve canlı önizleme penceresi.

Katalog panel/themes.json'dan gelir; her temanın eklenme (ya da yenilenme) tarihi git geçmişinden bulunur.
Sayfanın <main> dışı (üst menü, mobil alt çubuk, alt bilgi, SEO etiketleri) olduğu gibi kalır.
Yayından sonra panelde eklenen temalar /api/public/tema-katalog üzerinden sayfaya kendiliğinden düşer;
yine de yeni tema eklenince bu betiği çalıştırmak, tarihleri ve sayıları günceller:

    python3 site/v9/sayfa_temalar.py
"""
import html
import json
import os
import re
import subprocess
import sys

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAYFA = os.path.join(KOK, "site", "temalar.html")
TEMALAR = os.path.join(KOK, "panel", "themes.json")
SURUM = "2"
YENI_ESIK = "2026-11-20"           # bu tarihten sonra eklenen ya da yenilenen temalar "Yeni" rozeti alır

SEKTOR = {
    "aile_danisman": "Aile danışmanlığı", "anaokulu": "Anaokulu", "arac_kiralama": "Araç kiralama", "asansor": "Asansör servisi",
    "avukat": "Hukuk bürosu", "ayakkabi_tamir": "Ayakkabı tamiri", "beyaz_esya": "Beyaz eşya servisi", "bilgisayar": "Bilgisayar servisi",
    "bilgisayar_kursu": "Bilgisayar kursu", "bocek_ilaclama": "Böcek ilaçlama", "cam_dograma": "Cam ve doğrama", "catering": "Catering",
    "cicekci": "Çiçekçi", "cilingir": "Çilingir", "dil_okulu": "Dil okulu", "dis_klinigi": "Diş kliniği", "diyetisyen": "Diyetisyen",
    "dj_muzik": "DJ ve müzik", "dovme_studyo": "Dövme stüdyosu", "dugun_salonu": "Düğün salonu", "elektrik": "Elektrik servisi",
    "elektronik": "Elektronik servisi", "emlakci": "Emlak ofisi", "estetik_merkezi": "Estetik merkezi", "eticaret": "E-ticaret mağazası",
    "etut_merkezi": "Etüt merkezi", "evcil_hayvan": "Evcil hayvan bakımı", "fizyoterapi": "Fizyoterapi", "fotografci": "Fotoğrafçı",
    "gunes_enerjisi": "Güneş enerjisi", "guvenlik": "Güvenlik ve kamera", "guzellik": "Güzellik salonu", "hali_yikama": "Halı yıkama",
    "havuz_bakim": "Havuz bakımı", "jenerator": "Jeneratör servisi", "klima": "Klima servisi", "kombi": "Kombi servisi", "kuafor": "Kuaför ve berber",
    "kuru_temizleme": "Kuru temizleme", "kurye": "Kurye", "kuyumcu_saat": "Kuyumcu ve saat", "lastikci": "Lastikçi", "lokanta": "Restoran ve kafe",
    "market": "Market", "matbaa": "Matbaa", "mimar": "Mimarlık ofisi", "mobilya": "Mobilya", "muhasebe": "Muhasebe bürosu",
    "muzik_kursu": "Müzik kursu", "nakliye": "Nakliye", "optik": "Optik", "oto_cekici": "Oto çekici", "oto_kaplama": "Oto kaplama",
    "oto_servis": "Oto servis", "oto_yikama": "Oto yıkama", "ozel_ders": "Özel ders", "pastane": "Pastane ve fırın", "peyzaj": "Peyzaj",
    "psikolog": "Psikolog", "spa_hamam": "Spa ve masaj", "spor_salonu": "Spor salonu", "src_kursu": "SRC kursu", "su_aritma": "Su arıtma",
    "surucu_kursu": "Sürücü kursu", "tadilat": "Tadilat", "tekstil": "Giyim mağazası", "telefon_tamir": "Telefon tamiri",
    "temizlik": "Temizlik şirketi", "tercume": "Tercüme bürosu", "terzi": "Terzi", "tesisat": "Tesisat", "tirnak_studyo": "Tırnak stüdyosu",
    "transfer": "Transfer", "tur_organizasyon": "Tur organizasyonu", "veteriner": "Veteriner", "yazici_servis": "Yazıcı servisi",
    "yoga_dans": "Yoga ve dans", "yuzme_kursu": "Yüzme kursu",
}
AILE = [
    ("servis", "Teknik servis", "kombi klima beyaz_esya elektronik tesisat elektrik guvenlik bilgisayar telefon_tamir yazici_servis su_aritma gunes_enerjisi jenerator asansor havuz_bakim"),
    ("magaza", "Mağaza ve e-ticaret", "eticaret market cicekci pastane mobilya tekstil optik kuyumcu_saat"),
    ("guzellik", "Kuaför ve güzellik", "kuafor guzellik estetik_merkezi tirnak_studyo spa_hamam dovme_studyo"),
    ("saglik", "Sağlık", "dis_klinigi diyetisyen psikolog fizyoterapi aile_danisman veteriner evcil_hayvan"),
    ("yeme", "Yeme içme ve etkinlik", "lokanta catering dugun_salonu dj_muzik fotografci tur_organizasyon"),
    ("oto", "Oto ve ulaşım", "oto_servis oto_cekici oto_yikama lastikci arac_kiralama oto_kaplama transfer kurye nakliye"),
    ("egitim", "Eğitim ve spor", "surucu_kursu src_kursu etut_merkezi dil_okulu muzik_kursu anaokulu ozel_ders bilgisayar_kursu spor_salonu yoga_dans yuzme_kursu"),
    ("ev", "Ev ve yapı hizmetleri", "temizlik tadilat cilingir cam_dograma hali_yikama peyzaj bocek_ilaclama terzi kuru_temizleme ayakkabi_tamir matbaa"),
    ("ofis", "Ofis ve danışmanlık", "avukat muhasebe tercume mimar emlakci"),
]
# Son eklenenler vitrini: ilk kart büyük (bilgisayar + telefon görüntüsü), sonrakiler gerçek ekran görüntüleriyle
VITRIN = [
    ("r01-taze-market", "Reyonlar, haftanın indirimleri, sepet ve kapıya teslim saati tek sayfada."),
    ("r02-lale-cicekci", ""), ("r03-tarcin-pastane", ""),
    ("c01-makas", ""), ("c08-sofra", ""), ("c10-gulus", ""), ("c04-pati", ""),
    ("n36-lux-eticaret", ""), ("k7-butik-giyim", ""),
]
HIZLI = ["Kuaför", "Kombi", "Pastane", "Diş kliniği", "Avukat", "Oto servis", "Market"]


def E(s):
    return html.escape(s, quote=True)


def tarihler():
    """Her tema için panel/themes.json'a girdiği ya da en son değiştiği gün (git geçmişinden)."""
    try:
        log = subprocess.check_output(["git", "-C", KOK, "log", "--reverse", "--format=%H %cs", "--", "panel/themes.json"], text=True).split()
    except Exception:                                                # noqa: BLE001
        return {}
    once, son = {}, {}
    for h, d in zip(log[::2], log[1::2]):
        try:
            veri = json.loads(subprocess.check_output(["git", "-C", KOK, "show", "%s:panel/themes.json" % h], text=True))
        except Exception:                                            # noqa: BLE001
            continue
        for t in veri:
            if once.get(t["slug"]) != t:
                son[t["slug"]] = d
            once[t["slug"]] = t
    return son


def katalog():
    temalar = json.load(open(TEMALAR, encoding="utf-8"))
    tar = tarihler()
    aile_kod = {k for _, _, ks in AILE for k in ks.split()}
    eksik = sorted({t["sector"] for t in temalar} - aile_kod - set())
    assert not eksik, "Gruba girmemiş sektör: %s" % eksik
    eksik = sorted({t["sector"] for t in temalar} - set(SEKTOR))
    assert not eksik, "Adı yazılmamış sektör: %s" % eksik
    liste = [{"s": t["slug"], "a": html.unescape(t["name"]), "k": t["sector"], "t": tar.get(t["slug"], "2026-11-01")} for t in temalar]
    return liste


def gorsel(slug, tur):
    p = os.path.join(KOK, "site", "v9", "img", "tema-%s-%s.webp" % (slug, tur))
    return "/v9/img/tema-%s-%s.webp" % (slug, tur) if os.path.exists(p) else None


IK_GOZ = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>'
IK_YENI = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 4h6v6"/><path d="M20 4l-9 9"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>'
IK_ARA = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>'
IK_MAS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/></svg>'
IK_TEL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/></svg>'
IK_X = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'


def vitrin_html(by):
    kartlar = []
    for i, (slug, aciklama) in enumerate(VITRIN):
        t = by[slug]
        ad, sk, u = E(t["a"]), E(SEKTOR[t["k"]]), "/tema-onizleme/%s.html" % slug
        d, m = gorsel(slug, "d"), gorsel(slug, "m")
        assert d, "Vitrin teması için ekran görüntüsü yok: " + slug
        tel = ('<span class="mt"><img src="%s" width="390" height="760" alt="%s teması, telefonda" loading="lazy" decoding="async"></span>' % (m, ad)) if (i == 0 and m) else ""
        ac = ('<p class="ac">%s</p>' % E(aciklama)) if aciklama else ""
        kartlar.append(
            '<article class="tg-vk%s"><figure><img src="%s" width="1280" height="800" alt="%s teması, bilgisayarda" loading="%s" decoding="async">%s<span class="tg-roz">Yeni</span></figure>'
            '<div class="yz"><h3>%s</h3><p class="sk">%s</p>%s<div class="dg">'
            '<a class="tg-dg dol" href="%s" target="_blank" rel="noopener" data-onizle="%s" data-ad="%s" data-sk="%s">%sCanlı önizle</a>'
            '<a class="tg-dg" href="%s" target="_blank" rel="noopener">%sYeni sekmede</a></div></div></article>'
            % (" byk" if i == 0 else "", d, ad, "eager" if i == 0 else "lazy", tel, ad, sk, ac, u, slug, ad, sk, IK_GOZ, u, IK_YENI))
    return "".join(kartlar)


def main_html(liste):
    by = {t["s"]: t for t in liste}
    n_tema, n_sek = len(liste), len({t["k"] for t in liste})
    n_yeni = sum(1 for t in liste if t["t"] >= YENI_ESIK)
    r1, r2 = by["r01-taze-market"], by["r02-lale-cicekci"]
    hizli = "".join('<a href="#temalar" data-q="%s">%s</a>' % (E(h.lower()), E(h)) for h in HIZLI)
    veri = {"temalar": liste, "sektor": SEKTOR, "aile": [[a, b, c.split()] for a, b, c in AILE], "yeni": YENI_ESIK}
    veri_js = json.dumps(veri, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    nosc = "".join('<a href="/tema-onizleme/%s.html">%s, %s</a><br>' % (t["s"], E(t["a"]), E(SEKTOR[t["k"]])) for t in liste)
    return f'''<main>
<div class="tg">
<section class="pb tg-gir" id="icerik"><div class="w">
 <div>
  <p class="kr"><a href="/">Ana sayfa</a> / Temalar</p>
  <h1>Mesleğinize uygun hazır temalar</h1>
  <p class="lead">{n_sek} sektör için {n_tema} tema. Her birinin canlı örneği açık: tıklayın, sayfalarını gezin, telefonda nasıl göründüğüne bakın. Beğendiğinizle başlayın, yazıları ve resimleri sonra panelden değiştirin.</p>
  <form class="tg-ara" id="tg-ara1" role="search" action="/temalar.html" method="get"><label class="gz" for="tg-q">Tema ara</label>{IK_ARA}<input id="tg-q" name="q" type="search" autocomplete="off" placeholder="Mesleğinizi yazın: kuaför, kombi, pastane…"><button type="submit">Ara</button></form>
  <p class="tg-sik">Sık aranan: {hizli}</p>
  <div class="tg-say"><div><b>{n_tema}</b><span>hazır tema</span></div><div><b>{n_sek}</b><span>sektör</span></div><div><b>{n_yeni}</b><span>yeni eklenen</span></div></div>
 </div>
 <div class="tg-sahne">
  <div class="tg-ekran"><div class="tb"><i></i><i></i><i></i><span>tazemarket.com.tr</span></div><img src="{gorsel(r1["s"], "d")}" width="1280" height="800" alt="{E(r1["a"])} teması, bilgisayarda" fetchpriority="high"></div>
  <div class="tg-tel"><img src="{gorsel(r2["s"], "m")}" width="390" height="760" alt="{E(r2["a"])} teması, telefonda"></div>
  <p class="tg-not"><span class="tg-roz">Yeni</span><span>{E(r1["a"])} ve {E(r2["a"])}<small>Son eklenen temalardan</small></span></p>
 </div>
</div></section>

<section class="tg-yeni" id="yeni"><div class="w">
 <div class="tg-bas"><div><p class="et">Son eklenenler</p><h2>En yeni temalar, gerçek ekran görüntüleriyle</h2></div><p>Market, pastane, berber, restoran, diş kliniği ve veteriner için hazırladığımız son temalar. Her kartta temanın kendisini canlı açabilirsiniz.</p></div>
 <div class="tg-vit">{vitrin_html(by)}</div>
 <div class="tg-tum"><a class="btn bos" href="#temalar" data-tg-yeni>Yeni eklenen {n_yeni} temanın hepsi</a></div>
</div></section>

<section class="tg-kat" id="temalar"><div class="w">
 <div class="tg-bas"><div><p class="et">Bütün temalar</p><h2>Sektörünüzü seçin, temaları canlı gezin</h2></div><p>Kartın üstüne tıklayınca tema bu sayfada açılır; bilgisayar ve telefon görünümü arasında geçebilirsiniz. Tema adlarındaki işletmeler örnektir.</p></div>
 <div class="tg-arac">
  <div class="tg-sat">
   <form class="tg-ara" id="tg-ara2" role="search"><label class="gz" for="tg-q2">Temalarda ara</label>{IK_ARA}<input id="tg-q2" type="search" autocomplete="off" placeholder="Tema ya da meslek ara"></form>
   <label class="gz" for="tg-sektor">Sektör</label><select class="tg-sec" id="tg-sektor"><option value="">Bütün sektörler</option></select>
   <label class="gz" for="tg-sira">Sıralama</label><select class="tg-sec" id="tg-sira"><option value="yeni">Önce yeniler</option><option value="sektor">Sektöre göre</option><option value="ad">Ada göre (A–Z)</option></select>
  </div>
  <div class="tg-aile" id="tg-aile" role="group" aria-label="Sektör grubu"></div>
 </div>
 <div class="tg-sonuc" id="tg-sonuc" aria-live="polite"><span><b>{n_tema}</b> tema</span></div>
 <div class="tg-izg" id="tg-izg"></div>
 <div class="tg-daha" id="tg-daha" hidden><button class="btn bos" type="button">Daha fazla tema göster</button><span></span></div>
 <noscript><div class="tg-nosc">{nosc}</div></noscript>
 <dialog class="tg-pen" id="tg-pen" aria-labelledby="tg-pad">
  <div class="tg-pu"><div class="ad"><b id="tg-pad">Tema</b><small id="tg-psk"></small></div>
   <div class="tg-cih" role="group" aria-label="Görünüm"><button type="button" data-m="mas" aria-pressed="true">{IK_MAS}Bilgisayar</button><button type="button" data-m="tel" aria-pressed="false">{IK_TEL}Telefon</button></div>
   <a class="tg-dg yk" id="tg-pyeni" href="/temalar.html" target="_blank" rel="noopener">{IK_YENI}Yeni sekmede aç</a>
   <a class="tg-dg tur" href="/demo.html">Bu temayla başlayın</a>
   <button class="tg-kap" type="button" id="tg-pkap" aria-label="Önizlemeyi kapat">{IK_X}</button></div>
  <div class="tg-pg mas" id="tg-pg"><p class="tg-yuk" id="tg-yuk">Tema açılıyor…</p></div>
 </dialog>
 <script type="application/json" id="tg-veri">{veri_js}</script>
</div></section>

<section class="tg-hazir"><div class="w">
 <div class="tg-hz">
  <div><span>01</span><h3>Panelden düzenleme</h3><p>Yazıyı, yazı tipini ve resimleri kendiniz değiştirirsiniz; kod bilmeniz gerekmez.</p></div>
  <div><span>02</span><h3>Telefona hazır</h3><p>Menü, mobil alt çubuk ve alt bilgi her temada hazır gelir.</p></div>
  <div><span>03</span><h3>Mesleğinize göre sayfalar</h3><p>Hizmetler, süreç, sık sorulanlar ve iletişim sayfaları sektörünüze göre dolu gelir.</p></div>
  <div><span>04</span><h3>Kendi alan adınız</h3><p>Sitenizi kendi alan adınıza bağlar, aynı gün yayına alırsınız.</p></div>
 </div>
</div></section>
</div>
'''


def uret(yaz=True):
    h = open(SAYFA, encoding="utf-8").read()
    i, j = h.index("<main"), h.index("</main>")
    eski = h[i:j]
    sek = eski[eski.rindex("<section", 0, eski.index('id="sektorler"')):eski.index('<section class="pt-sec"')] if 'class="pt-sec"' in eski else None
    if sek is None:                                                  # sayfa daha önce bu betikle üretildiyse sektör ve iletişim bölümleri işaretli
        a = eski.index("<!--tg-sabit-->")
        sek = eski[a + len("<!--tg-sabit-->"):eski.index("<!--/tg-sabit-->")]
    liste = katalog()
    yeni = main_html(liste) + "<!--tg-sabit-->" + sek.strip() + "<!--/tg-sabit-->\n"
    h = h[:i] + yeni + h[j:]
    css = '<link rel="stylesheet" href="/v9/temalar-galeri.css?v=%s">' % SURUM
    js = '<script src="/v9/temalar-galeri.js?v=%s" defer></script>' % SURUM
    h = re.sub(r'<link rel="stylesheet" href="/v9/temalar-galeri\.css[^"]*">', "", h)
    h = re.sub(r'<script src="/v9/temalar-galeri\.js[^"]*" defer></script>', "", h)
    h = h.replace("</head>", css + "</head>", 1)
    h = h.replace("</body>", js + "</body>", 1)
    if yaz:
        open(SAYFA, "w", encoding="utf-8").write(h)
        harita()
    return h, liste


def harita():
    """sitemap-tema.xml'deki temalar.html kaydı: güncel tarih ve son eklenen temaların ekran görüntüleri."""
    import datetime
    p = os.path.join(KOK, "site", "sitemap-tema.xml")
    if not os.path.exists(p):
        return
    x = open(p, encoding="utf-8").read()
    res = "".join("<image:image><image:loc>https://onlinekaydet.com%s</image:loc></image:image>" % g
                  for slug, _ in VITRIN for g in (gorsel(slug, "d"), gorsel(slug, "m")) if g)
    yeni = "<url><loc>https://onlinekaydet.com/temalar.html</loc><lastmod>%s</lastmod>%s</url>" % (datetime.date.today().isoformat(), res)
    x2 = re.sub(r"<url><loc>https://onlinekaydet\.com/temalar\.html</loc>.*?</url>", lambda m: yeni, x, count=1, flags=re.S)
    if x2 != x:
        open(p, "w", encoding="utf-8").write(x2)


def kucuk_resimler(liste):
    """Panel küçük resimlerini satış sitesine kopyalar (site/v9/tt): sayfa, panel sunucusunun durumundan bağımsız açılsın."""
    import shutil
    kaynak = os.path.join(KOK, "panel", "tema_thumb")
    hedef = os.path.join(KOK, "site", "v9", "tt")
    os.makedirs(hedef, exist_ok=True)
    istenen = {t["s"] + ".webp" for t in liste}
    for f in istenen:
        k, h = os.path.join(kaynak, f), os.path.join(hedef, f)
        if os.path.isfile(k) and (not os.path.isfile(h) or open(k, "rb").read() != open(h, "rb").read()):
            shutil.copyfile(k, h)
    for f in os.listdir(hedef):
        if f not in istenen:
            os.remove(os.path.join(hedef, f))


if __name__ == "__main__":
    h, liste = uret()
    kucuk_resimler(liste)
    print("temalar.html yazıldı: %d tema, %d bayt" % (len(liste), len(h)))
