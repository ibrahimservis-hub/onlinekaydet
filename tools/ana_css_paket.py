#!/usr/bin/env python3
"""Ana sayfanın (site/index.html) stil dosyalarını tek dosyada birleştirir; görünüm değişmez.

Ana sayfa 16 ayrı /v9/*.css dosyası yüklüyordu; her biri sayfanın çizilmesini bekletiyordu.
Bu araç onları aynı sırayla site/v9/ana-paket.css içinde birleştirir ve index.html'de tek
<link> bırakır. Asıl dosyalar yerinde durur; düzenleme yine onlarda yapılır, sonra bu araç
yeniden çalıştırılır (sürüm parametresi içerikten üretilir, önbellek kendiliğinden yenilenir).

Birleştirilen dosyaların listesi index.html içinde <!--css-paket:...--> işaretinde saklanır.
  python3 tools/ana_css_paket.py          birleştir (tekrar çalıştırmak güvenli)
  python3 tools/ana_css_paket.py --geri   ayrı dosyalara geri dön
  python3 tools/ana_css_paket.py --kontrol paket güncel mi?
renk.css bilerek dışarıda: yalnızca renk tercihi olan ziyaretçide document.write ile eklenir.
Aradaki iki küçük <style> etiketi yalnız kampanya şeridinin görünürlüğünü yönetir; paketteki
hiçbir kural o seçicilere dokunmaz, sıra değişikliği sonucu etkilemez.
"""
import hashlib
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
SITE = KOK / "site"
INDEX = SITE / "index.html"
PAKET = SITE / "v9" / "ana-paket.css"
LINK = re.compile(r'<link rel="stylesheet" href="/v9/([a-z0-9-]+\.css)(\?[^"]*)?">')
ISARET = re.compile(r'<!--css-paket:([^>]*)-->(<link rel="stylesheet" href="/v9/ana-paket\.css[^"]*">)')
DIS = {"renk.css", "ana-paket.css"}


def bas(s):
    return s[:s.find("</head>")]


def geri(s):
    m = ISARET.search(s)
    if not m:
        return s
    linkler = "".join('<link rel="stylesheet" href="/v9/%s">' % x for x in m.group(1).split())
    return s[:m.start()] + linkler + s[m.end():]


def paket_icerik(dosyalar):
    parcalar = []
    for d in dosyalar:
        parcalar.append("/* ==== %s ==== */\n" % d + (SITE / "v9" / d).read_text(encoding="utf-8"))
    return ("/* Otomatik: tools/ana_css_paket.py üretir; elle düzenlemeyin. */\n" + "\n".join(parcalar))


def paketle(s):
    s = geri(s)
    h = bas(s)
    bulunan = [(m.start(), m.end(), m.group(1), m.group(2) or "") for m in LINK.finditer(h)
               if m.group(1) not in DIS]
    if not bulunan:
        return s, None
    icerik = paket_icerik([b[2] for b in bulunan])
    v = hashlib.sha1(icerik.encode("utf-8")).hexdigest()[:8]
    liste = " ".join(b[2] + b[3] for b in bulunan)
    yeni = '<!--css-paket:%s--><link rel="stylesheet" href="/v9/ana-paket.css?v=%s">' % (liste, v)
    ilk = bulunan[0]
    # sondan başa sil, sonra ilk yerine paketi koy
    for b in reversed(bulunan[1:]):
        s = s[:b[0]] + s[b[1]:]
        if s[b[0]:b[0] + 1] == "\n" and s[b[0] - 1:b[0]] == "\n":
            s = s[:b[0]] + s[b[0] + 1:]
    s = s[:ilk[0]] + yeni + s[ilk[1]:]
    return s, icerik


def main():
    s = INDEX.read_text(encoding="utf-8")
    if "--geri" in sys.argv:
        INDEX.write_text(geri(s), encoding="utf-8")
        print("ayrı dosyalara dönüldü")
        return
    y, icerik = paketle(s)
    if icerik is None:
        print("birleştirilecek stil bulunamadı")
        return
    if "--kontrol" in sys.argv:
        guncel = y == s and PAKET.exists() and PAKET.read_text(encoding="utf-8") == icerik
        print("güncel" if guncel else "GÜNCEL DEĞİL: python3 tools/ana_css_paket.py çalıştırın")
        sys.exit(0 if guncel else 1)
    PAKET.write_text(icerik, encoding="utf-8")
    INDEX.write_text(y, encoding="utf-8")
    print("paket:", PAKET.relative_to(KOK), len(icerik) // 1024, "KB,", ISARET.search(y).group(1).count(".css"), "dosya")


if __name__ == "__main__":
    main()
