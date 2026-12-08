# -*- coding: utf-8 -*-
"""Ekip bildirimi: Slack ve Microsoft Teams kanalına sipariş, düşük stok ve hata mesajı.

Müşterinin gelen web kancası (incoming webhook) adresi panelden girilir. Personel bildirimlerinin tek çıkışı olan
notify.notify_owner ve notify.push_admins bu modülü çağırır; böylece yeni sipariş, düşük stok, pazaryeri siparişi ve sistem hataları
ayrıca kodlanmadan kanala düşer. Adres yalnızca Slack ve Teams'in kendi alan adlarına izin verir (SSRF koruması).
Gerçek kanalla denenmedi: sahte HTTP ile sınanmıştır.
"""
import logging
import re
from urllib.parse import urlparse

import shop_sync

log = logging.getLogger("ekip_bildirim")

PLATFORMS = {"slack": "Slack", "teams": "Microsoft Teams"}
HOSTS = {"slack": ("hooks.slack.com",),
         "teams": ("webhook.office.com", "logic.azure.com", "api.powerplatform.com", "office.com")}
# bildirim türü -> olay grubu (olaylar alanında seçilir; boş = hepsi)
GRUP = {"shop_order": "siparis", "shop_payment": "siparis", "payment": "siparis", "quote": "siparis", "booking": "siparis", "customer_request": "siparis",
        "siparis": "siparis", "low_stock": "stok", "stok": "stok",
        "error": "hata", "backup": "hata", "scheduler": "hata", "system": "hata", "gsc_error": "hata", "mkt_alert": "hata",
        "basvuru": "basvuru", "dealer_lead": "basvuru", "customer_signup": "basvuru", "qr_request": "basvuru", "alan_basvuru": "basvuru"}


def valid_url(mk: str, url: str) -> bool:
    try:
        u = urlparse(str(url or "").strip())
    except ValueError:
        return False
    h = (u.hostname or "").lower()
    return u.scheme == "https" and bool(h) and any(h == d or h.endswith("." + d) for d in HOSTS.get(mk, ()))


def payload(mk: str, text: str, title: str = "OnlineKaydet") -> dict:
    text = str(text or "")[:2800]
    if mk == "slack":
        return {"text": f"*{title}*\n{text}" if title else text}
    return {"type": "message", "attachments": [{"contentType": "application/vnd.microsoft.card.adaptive", "contentUrl": None, "content": {
        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json", "type": "AdaptiveCard", "version": "1.4",
        "body": [{"type": "TextBlock", "text": title, "weight": "Bolder", "wrap": True}, {"type": "TextBlock", "text": text, "wrap": True}]}}]}


def wants(c: dict, kind: str) -> bool:
    sel = [x for x in re.split(r"[,\s;]+", str(c.get("olaylar") or "").lower()) if x]
    return not sel or GRUP.get(kind, "diger") in sel


async def send(mk: str, url: str, text: str, title: str = "OnlineKaydet") -> tuple:
    if not valid_url(mk, url):
        return 422, {"error": "Adres geçersiz: yalnız Slack veya Teams web kancası adresi kabul edilir"}
    return await shop_sync.http("POST", url.strip(), {"Content-Type": "application/json"}, payload(mk, text, title))


async def post(db, text: str, kind: str = "system", title: str = "OnlineKaydet") -> int:
    """Bağlı her ekip kanalına gönderir; kaç kanala gittiğini döndürür. Asla istisna fırlatmaz."""
    n = 0
    for mk in PLATFORMS:
        try:
            c = await shop_sync.market_cfg(db, mk)
            if not c.get("webhook_url") or not wants(c, kind):
                continue
            code, data = await send(mk, c["webhook_url"], text, title)
            if code < 300:
                n += 1
            else:
                log.warning("%s bildirimi %s: %s", mk, code, str(data)[:120])
        except Exception as e:                                   # noqa: BLE001
            log.warning("%s bildirimi: %s", mk, e)
    return n
