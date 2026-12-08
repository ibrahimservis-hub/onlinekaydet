# -*- coding: utf-8 -*-
"""Entegrasyon merkezinin gerçek bağlantı denemesi.

Yalnız okuyan, ücret doğurmayan uçlar kullanılır: bakiye sorgusu, hesap bilgisi, adres listesi.
Hiçbir SMS gönderilmez, hiçbir kayıt değiştirilmez. Doğrulanmış ucu olmayan sağlayıcıda
uydurma adres kullanmak yerine açıkça "canlı doğrulama yok" denir; alan denetimi yine yapılır.

Uçlar:
  verimor      GET  https://sms.verimor.com.tr/v2/balance          (notify.py ile aynı API)
  iletimerkezi POST https://api.iletimerkezi.com/v1/get-balance/json
  trendyol     GET  https://apigw.trendyol.com/integration/sellers/{sellerId}/addresses
  smtp         SMTP STARTTLS + oturum açma
  whatsapp     GET  https://graph.facebook.com/{phone_id}
"""
import asyncio
import base64
import json
import smtplib
import ssl

ZAMAN = 15


def _istek(yontem, url, **kw):
    """Ağ çağrısı. Testler bu işlevi değiştirir."""
    import requests
    kw.setdefault("timeout", ZAMAN)
    return requests.request(yontem, url, **kw)


def _a(row, k):
    return str(((row.get("keys") or {}).get(k) or "")).strip()


# ---------------------------------------------------------------- sağlayıcılar
def _verimor(row):
    r = _istek("GET", "https://sms.verimor.com.tr/v2/balance",
               params={"username": _a(row, "user"), "password": _a(row, "pass")})
    if r.status_code == 401:
        return False, "Kullanıcı adı ya da parola kabul edilmedi.", ""
    if r.status_code >= 400:
        return False, "Verimor yanıt vermedi (kod %s)." % r.status_code, ""
    try:
        d = r.json()
        bak = d.get("balance", d.get("credit", ""))
    except Exception:                                              # noqa: BLE001
        bak = (r.text or "").strip()[:40]
    return True, "", "Bağlantı çalışıyor. Bakiye: %s" % (bak if bak != "" else "okunamadı")


def _iletimerkezi(row):
    body = {"request": {"authentication": {"key": _a(row, "user"), "hash": _a(row, "pass")}}}
    r = _istek("POST", "https://api.iletimerkezi.com/v1/get-balance/json", json=body)
    try:
        d = r.json()["response"]
        st = d.get("status") or {}
    except Exception:                                              # noqa: BLE001
        return False, "İleti Merkezi yanıtı okunamadı: %s" % (r.text or "")[:80], ""
    if str(st.get("code")) != "200":
        return False, "İleti Merkezi: %s (kod %s)" % (st.get("message") or "kabul edilmedi", st.get("code")), ""
    b = d.get("balance") or {}
    return True, "", "Bağlantı çalışıyor. Bakiye: %s TL · %s SMS" % (b.get("amount", "?"), b.get("sms", "?"))


def _trendyol(row):
    sid = _a(row, "seller_id")
    tok = base64.b64encode(("%s:%s" % (_a(row, "api_key"), _a(row, "api_secret"))).encode()).decode()
    r = _istek("GET", "https://apigw.trendyol.com/integration/sellers/%s/addresses" % sid,
               headers={"Authorization": "Basic " + tok, "User-Agent": "%s - SelfIntegration" % sid,
                        "Accept": "application/json"})
    if r.status_code in (401, 403):
        return False, "Trendyol anahtarlarını kabul etmedi. API Key, Secret ve Satıcı No'yu kontrol edin.", ""
    if r.status_code == 404:
        return False, "Trendyol bu satıcı numarasını bulamadı.", ""
    if r.status_code >= 400:
        return False, "Trendyol yanıt vermedi (kod %s)." % r.status_code, ""
    try:
        n = len((r.json() or {}).get("supplierAddresses") or [])
    except Exception:                                              # noqa: BLE001
        n = 0
    return True, "", "Bağlantı çalışıyor. Tanımlı adres: %d" % n


def _smtp(row):
    host, kul, sif = _a(row, "host"), _a(row, "user"), _a(row, "pass")
    try:
        port = int(_a(row, "port") or 587)
    except ValueError:
        return False, "Port bir sayı olmalı (çoğu sunucuda 587).", ""
    try:
        if port == 465:
            s = smtplib.SMTP_SSL(host, port, timeout=ZAMAN, context=ssl.create_default_context())
        else:
            s = smtplib.SMTP(host, port, timeout=ZAMAN)
            s.ehlo()
            try:
                s.starttls(context=ssl.create_default_context())
                s.ehlo()
            except smtplib.SMTPNotSupportedError:
                pass
        try:
            if kul:
                s.login(kul, sif)
        finally:
            try:
                s.quit()
            except Exception:                                      # noqa: BLE001
                pass
    except smtplib.SMTPAuthenticationError:
        return False, "E-posta sunucusu kullanıcı adı ya da parolayı kabul etmedi.", ""
    except (OSError, smtplib.SMTPException) as e:
        return False, "E-posta sunucusuna bağlanılamadı: %s" % str(e)[:120], ""
    return True, "", "Bağlantı çalışıyor, oturum açıldı."


def _whatsapp(row):
    r = _istek("GET", "https://graph.facebook.com/%s" % _a(row, "phone_id"),
               params={"access_token": _a(row, "token"), "fields": "display_phone_number,verified_name"})
    if r.status_code >= 400:
        try:
            m = (r.json().get("error") or {}).get("message") or ""
        except Exception:                                          # noqa: BLE001
            m = ""
        return False, "WhatsApp kabul etmedi: %s" % (m or "kod %s" % r.status_code)[:140], ""
    try:
        d = r.json()
        ad = d.get("verified_name") or d.get("display_phone_number") or ""
    except Exception:                                              # noqa: BLE001
        ad = ""
    return True, "", "Bağlantı çalışıyor.%s" % ((" Numara: " + ad) if ad else "")


def _meta_pixel(row):
    if not _a(row, "token"):
        return True, "", "Piksel kimliği kaydedildi. Dönüşüm API anahtarı girilmediği için siparişler yalnız tarayıcıdan ölçülür."
    r = _istek("GET", "https://graph.facebook.com/v21.0/%s" % _a(row, "id"), params={"access_token": _a(row, "token"), "fields": "name"})
    if r.status_code >= 400:
        try:
            m = (r.json().get("error") or {}).get("message") or ""
        except Exception:                                          # noqa: BLE001
            m = ""
        return False, "Meta kabul etmedi: %s" % (m or "kod %s" % r.status_code)[:140], ""
    try:
        ad = r.json().get("name") or ""
    except Exception:                                              # noqa: BLE001
        ad = ""
    return True, "", "Bağlantı çalışıyor.%s Siparişler sunucudan da bildirilecek." % ((" Piksel: " + ad + ".") if ad else "")


def _facebook_catalog(row):
    if not _a(row, "token"):
        return True, "", "Katalog kimliği kaydedildi. Ürün akışı adresi hazır; erişim anahtarı yalnız bağlantıyı denemek için gerekir."
    r = _istek("GET", "https://graph.facebook.com/v21.0/%s" % _a(row, "catalog_id"), params={"access_token": _a(row, "token"), "fields": "name,product_count"})
    if r.status_code >= 400:
        try:
            m = (r.json().get("error") or {}).get("message") or ""
        except Exception:                                          # noqa: BLE001
            m = ""
        return False, "Meta kabul etmedi: %s" % (m or "kod %s" % r.status_code)[:140], ""
    try:
        d = r.json()
        ek = " Katalog: %s, %s ürün." % (d.get("name") or "", d.get("product_count", 0))
    except Exception:                                              # noqa: BLE001
        ek = ""
    return True, "", "Bağlantı çalışıyor.%s" % ek


def _ekip(row, mk):
    import ekip_bildirim
    url = _a(row, "webhook_url")
    if not ekip_bildirim.valid_url(mk, url):
        return False, "Web kancası adresi geçersiz", ""
    r = _istek("POST", url, json=ekip_bildirim.payload(mk, "Bağlantı denemesi: OnlineKaydet bildirimleri bu kanala düşecek."))
    if r.status_code >= 300:
        return False, "%s yanıtı %s" % (ekip_bildirim.PLATFORMS[mk], r.status_code), ""
    return True, "", "Kanala deneme mesajı gönderildi."


def _oplog(row):
    ortam = _a(row, "ortam").lower()
    url = ("https://api.staging.oplog.one" if ortam in ("staging", "test", "deneme") else "https://api.oplog.one") + "/openapi/v1/Stocks"
    r = _istek("GET", url, headers={"X-Tenant-Id": _a(row, "tenant_id"), "Authorization": "Bearer " + _a(row, "token")})
    if r.status_code in (401, 403):
        return False, "Oplog bilgileri kabul etmedi. Tenant kimliği, StaticToken ve ortamı (canlı/staging) kontrol edin.", ""
    if r.status_code >= 400:
        return False, "Oplog yanıt vermedi (kod %s)." % r.status_code, ""
    return True, "", "Oplog bağlantısı doğrulandı."


def _navlungo(row):
    test = _a(row, "ortam").lower() in ("test", "staging", "deneme", "qa")
    url = ("https://domestic-api-qa.navlungo.com/v2.1" if test else "https://domestic-api.navlungo.com/v2.1") + "/auth/api"
    r = _istek("POST", url, json={"username": _a(row, "user"), "password": _a(row, "pass")})
    if r.status_code in (401, 422):
        return False, "Navlungo kullanıcı adı ya da şifreyi kabul etmedi. Ortamı (canlı/test) da kontrol edin.", ""
    if r.status_code >= 400:
        return False, "Navlungo yanıt vermedi (kod %s)." % r.status_code, ""
    return True, "", "Navlungo oturumu açıldı."


def _beymen(row):
    test = _a(row, "env").lower() in ("test", "stage", "deneme")
    base = "https://stage-partner-api.beymen.com" if test else "https://partner-api.beymen.com"
    tok = base64.b64encode(("%s:%s" % (_a(row, "api_key"), _a(row, "api_secret"))).encode()).decode()
    r = _istek("GET", base + "/products", params={"size": 1}, headers={"Authorization": "Basic " + tok, "Accept-Language": "tr"})
    if r.status_code == 401:
        return False, "Beymen API Key ya da API Password kabul edilmedi. Ortamı (canlı/test) da kontrol edin.", ""
    if r.status_code >= 400:
        return False, "Beymen yanıt vermedi (kod %s)." % r.status_code, ""
    return True, "", "Beymen bağlantısı doğrulandı."


PROBES = {"beymen": _beymen, "navlungo": _navlungo, "oplog": _oplog, "slack": lambda row: _ekip(row, "slack"), "teams": lambda row: _ekip(row, "teams"), "meta_pixel": _meta_pixel, "facebook_catalog": _facebook_catalog, "verimor": _verimor, "iletimerkezi": _iletimerkezi, "trendyol": _trendyol,
          "smtp": _smtp, "whatsapp": _whatsapp}

YOK = ("Bilgiler kaydedildi ve alanlar denetlendi. Bu sağlayıcının ücretsiz sorgulanabilen "
       "bir doğrulama ucu olmadığı için canlı deneme yapılmadı; ilk gerçek işlemde doğrulanır.")


async def probe(pid, row):
    """(tamam, hata, mesaj). Ağ çağrısı ayrı iş parçacığında yapılır."""
    fn = PROBES.get(pid)
    if not fn:
        return True, "", YOK
    try:
        return await asyncio.to_thread(fn, row)
    except Exception as e:                                         # noqa: BLE001
        return False, "Bağlantı kurulamadı: %s" % str(e)[:160], ""
