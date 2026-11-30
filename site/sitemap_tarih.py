#!/usr/bin/env python3
"""sitemap.xml içindeki <lastmod> tarihlerini her dosyanın gerçek son değişiklik tarihine (git) çeker.
Kullanım: python3 site/sitemap_tarih.py   (commit öncesi çalışır; .git/hooks/pre-commit bunu otomatik çağırır)"""
import re, subprocess, os, sys
KOK = os.path.dirname(os.path.abspath(__file__))
SM = os.path.join(KOK, "sitemap.xml")
xml = open(SM, encoding="utf-8").read()

def tarih(yol):
    f = os.path.join(KOK, yol)
    if not os.path.exists(f):
        return None
    r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", f], cwd=KOK, capture_output=True, text=True)
    t = r.stdout.strip()
    # çalışma ağacında değişmiş (henüz commit edilmemiş) dosya bugünün tarihini alır
    d = subprocess.run(["git", "status", "--porcelain", "--", f], cwd=KOK, capture_output=True, text=True).stdout.strip()
    if d:
        import datetime
        return datetime.date.today().isoformat()
    return t or None

def yerles(m):
    url = m.group(1)
    yol = url.split("onlinekaydet.com/", 1)[1] or "index.html"
    yol = yol.split("?")[0].split("#")[0] or "index.html"
    if yol.endswith("/"):
        yol += "index.html"
    t = tarih(yol)
    return m.group(0) if not t else re.sub(r"<lastmod>[^<]*</lastmod>", "<lastmod>%s</lastmod>" % t, m.group(0))

yeni = re.sub(r"<url><loc>(https://onlinekaydet\.com/[^<]*)</loc>.*?</url>", yerles, xml, flags=re.S)
if yeni != xml:
    open(SM, "w", encoding="utf-8").write(yeni)
    print("sitemap.xml tarihleri güncellendi")
