"""Entegrasyon ve kargo firmalarının logo adresi (/salon/logo/<slug>.png).

Anahtar, katalogdaki kimlik (ör. "kolaygelsin"); dosya adı farklıysa ALIAS ile eşlenir.
Dosyası olmayan firma için boş metin döner, arayüz baş harf rozetine düşer.
"""
from pathlib import Path

LOGO_DIR = Path(__file__).resolve().parent / "logolar"

ALIAS = {
    "kolaygelsin": "kolay-gelsin", "basitkargo": "basit-kargo", "bizimhesap": "bizim-hesap",
    "qnb_efinans": "qnb-efinans", "moka": "moka-united", "iletimerkezi": "ileti-merkezi",
    "tiktok_pixel": "tiktok", "google_merchant": "merchant", "google_isletme": "business-profile",
    "google_takvim": "takvim", "google_login": "google", "facebook_catalog": "facebook",
    "facebook_login": "facebook", "zoom_meet": "zoom", "logo_isbasi": "logo",
    "trendyol_express": "trendyol",
}


def slug_of(key):
    return ALIAS.get(key, (key or "").replace("_", "-"))


def logo_url(key):
    """Logo varsa /salon/logo/<slug>.png adresi, yoksa boş metin."""
    slug = slug_of(key)
    if not slug or not all(c.isalnum() or c == "-" for c in slug):
        return ""
    return "/salon/logo/%s.png" % slug if (LOGO_DIR / (slug + ".png")).is_file() else ""
