#!/usr/bin/env python3
"""Statik tema önizlemelerine (site/tema-onizleme/**.html) çift alt çubuk / çift menü temizleyicisini ekler
ve kanıtlanamayan rakamları (canlı durum kartı, puan, yıl deneyimi) uygulamadaki gibi kaldırır.

Uygulama üzerinden açılan önizlemelerde ve firma sitelerinde bu iş panel/themefix.py içinde yapılır;
statik dosyalar oradan geçmediği için aynı betik dosyalara yazılır. Tekrar çalıştırmak bir şey değiştirmez.
Çalıştır: python3 site/v9/onizleme_tekil.py"""
import glob
import os
import sys

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(KOK, "panel"))
import themefix  # noqa: E402


def main():
    n = 0
    for f in sorted(glob.glob(os.path.join(KOK, "site", "tema-onizleme", "**", "*.html"), recursive=True)):
        h = open(f, encoding="utf-8").read()
        y = themefix.dedup(themefix.clean_claims(h))
        if y != h:
            open(f, "w", encoding="utf-8").write(y)
            n += 1
    print("güncellenen önizleme:", n)


if __name__ == "__main__":
    main()
