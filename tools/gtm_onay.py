#!/usr/bin/env python3
"""Site sayfalarındaki Google Etiket Yöneticisi (GTM) kodunu çerez onayına bağlı, standart hale getirir.

Eski durum: <head> içinde iki kapsayıcı (GTM-5S96RB9S, GTM-MLZLJPPF) onaydan önce koşulsuz yükleniyordu,
'gtm.js' olayı ise yalnızca izle.js'ten, onaydan sonra ve yalnızca panelde kayıtlı kapsayıcı için geliyordu.
Çerez bandındaki "İstatistik" ve "Pazarlama" ayrımı etiketlere hiç iletilmiyordu.

Yeni durum (Google Consent Mode v2, temel kurulum):
- Varsayılan izinler "denied"; onaydan önce GTM yüklenmez (çerez politikasındaki söz korunur).
- Ziyaretçi daha önce onay verdiyse (localStorage ok_cerez, 12 ay) sayfa açılır açılmaz izinler güncellenir
  ve iki kapsayıcı tek bir 'gtm.js' olayıyla yüklenir.
- Band "Kaydet" ile kapanınca ('ok-cerez' olayı) aynı şey yapılır. İstatistik -> analytics_storage,
  Pazarlama -> ad_storage, ad_user_data, ad_personalization.
- window.__okGtm kapsayıcı listesini tutar; izle.js bu listedekini ikinci kez yüklemez.

Tekrar çalıştırmak güvenlidir (işaret: <!--gtm-onay-->). Kullanım: python3 tools/gtm_onay.py [--kontrol]
"""
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
SITE = KOK / "site"
KAPSAYICILAR = ["GTM-5S96RB9S", "GTM-MLZLJPPF"]

ESKI = re.compile(
    r'<script async src="https://www\.googletagmanager\.com/gtm\.js\?id=GTM-5S96RB9S"></script>\s*'
    r'<script async src="https://www\.googletagmanager\.com/gtm\.js\?id=GTM-MLZLJPPF"></script>\s*'
    r'<script>\s*window\.dataLayer = window\.dataLayer \|\| \[\];\s*'
    r'function gtag\(\)\{dataLayer\.push\(arguments\);\}\s*'
    r"gtag\('js', new Date\(\)\);\s*</script>")
YENI_RE = re.compile(r'<!--gtm-onay-->.*?<!--/gtm-onay-->', re.S)

JS = (
    "window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
    "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',"
    "analytics_storage:'denied',functionality_storage:'granted',security_storage:'granted',wait_for_update:500});"
    "(function(w,d){var K=" + str(KAPSAYICILAR).replace(" ", "") + ";w.__okGtm=K;"
    "function oku(){/* cerez.js ile aynı: 12 ay */try{var c=JSON.parse(localStorage.getItem('ok_cerez')||'null');"
    "if(c&&Date.now()-c.t<12*2592e6)return c}catch(e){}return null}"
    "function izin(c){var o=c.olcum?'granted':'denied',p=c.pazarlama?'granted':'denied';"
    "gtag('consent','update',{analytics_storage:o,ad_storage:p,ad_user_data:p,ad_personalization:p})}"
    "function yukle(){if(w.__okGtmYuklu||navigator.doNotTrack==='1')return;w.__okGtmYuklu=1;"
    "dataLayer.push({'gtm.start':new Date().getTime(),event:'gtm.js'});"
    "K.forEach(function(i){var s=d.createElement('script');s.async=true;"
    "s.src='https://www.googletagmanager.com/gtm.js?id='+i;d.head.appendChild(s)})}"
    "var c=oku();if(c){izin(c);if(c.olcum||c.pazarlama)yukle()}"
    "d.addEventListener('ok-cerez',function(e){var c=e.detail||{};izin(c);if(c.olcum||c.pazarlama)yukle()})"
    "})(window,document);"
)
BLOK = "<!--gtm-onay--><script>" + JS + "</script><!--/gtm-onay-->"


def isle(s):
    if YENI_RE.search(s):
        return YENI_RE.sub(lambda m: BLOK, s, count=1)
    return ESKI.sub(lambda m: BLOK, s, count=1)


def main():
    kontrol = "--kontrol" in sys.argv
    degisen = eski_kalan = 0
    for p in sorted(SITE.rglob("*.html")):
        s = p.read_text(encoding="utf-8", errors="surrogateescape")
        if "googletagmanager.com/gtm.js" not in s and "<!--gtm-onay-->" not in s:
            continue
        y = isle(s)
        if ESKI.search(y):
            eski_kalan += 1
        if y != s:
            degisen += 1
            if not kontrol:
                p.write_text(y, encoding="utf-8", errors="surrogateescape")
    print("değişen:", degisen, "eski kod kalan:", eski_kalan, "(kontrol)" if kontrol else "")


if __name__ == "__main__":
    main()
