"""Aynı IP'den tek demo, 'daha önce kullanım' → hatırlama, ilk giriş şifresi, SMS ile şifre/kullanıcı adı kurtarma, firma adı kilidi."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
import notify, demo
s = boot.server; ok = []; bad = []; sent = []
async def fake_send(db, channel, to, text, **kw):
    sent.append((to, text)); return {"status": "sent"}
def t(n, f):
    try: f(); ok.append(n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-700:]))
demo.GUNLUK_LIMIT = 10 ** 6
import time as _real; OFF = [0]
class _FT:
    time = staticmethod(lambda: _real.time() + OFF[0])
demo.time = _FT          # 45 sn bekleme süresini beklemeden denemek için saat ileri alınır
IPA = {"X-Forwarded-For": "10.7.0.1"}; IPB = {"X-Forwarded-For": "10.7.0.2"}
PH1, PH2 = "05321110001", "05321110002"
with TestClient(s.app) as c:
    A = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": "admin@servis.com", "password": "admin123"}).json()["token"]}
    assert c.put("/api/governance/notify-settings", headers=A, json={"provider": "iletimerkezi", "iletimerkezi": {"key": "k", "hash": "x", "sender": "ONLINEKYDT"}}).status_code == 200
    notify.send = fake_send
    def kod(phone, ip):
        OFF[0] += 60
        assert c.post("/api/public/demo/kod", json={"phone": phone}, headers=ip).status_code == 200
        return sent[-1][1].split(": ")[1][:6]
    R = {}
    def ilk():
        code = kod(PH1, IPA)
        r = c.post("/api/public/demo", json={"name": "Ilk Kisi", "phone": PH1, "sector": "kuafor", "code": code}, headers=IPA); assert r.status_code == 200, r.text
        R.update(r.json())
    t("ilk demo açılır", ilk)
    def ikinci():
        r = c.post("/api/public/demo/kod", json={"phone": PH2, "yeni": 1}, headers=IPA); assert r.status_code == 409 and r.json()["var"] is True, r.text
        r = c.post("/api/public/demo", json={"name": "Ikinci", "phone": PH2, "sector": "kuafor", "code": "123456"}, headers=IPA); assert r.status_code == 409 and r.json()["var"] is True and "daha önce" in r.json()["detail"], r.text
    t("aynı IP ikinci demo: uyarı (409)", ikinci)
    def baska_ip():
        code = kod(PH2, IPB)
        r = c.post("/api/public/demo", json={"name": "Ikinci", "phone": PH2, "sector": "kuafor", "code": code}, headers=IPB); assert r.status_code == 200, r.text
    t("başka IP'den demo açılır", baska_ip)
    def giris(email, pw):
        r = c.post("/api/auth/login", json={"email": email, "password": pw}); return r
    def ilk_sifre():
        tk = giris(R["email"], R["password"]).json()["token"]; H = {"Authorization": "Bearer " + tk}
        assert c.get("/api/auth/me", headers=H).json().get("must_change") is True
        assert c.post("/api/auth/first-password", headers=H, json={"new_password": "kisa"}).status_code == 422
        assert c.post("/api/auth/first-password", headers=H, json={"new_password": "YeniSifre123"}).status_code == 200
        assert not c.get("/api/auth/me", headers=H).json().get("must_change")
        assert c.post("/api/auth/first-password", headers=H, json={"new_password": "BaskaSifre123"}).status_code == 400
        assert giris(R["email"], R["password"]).status_code == 401 and giris(R["email"], "YeniSifre123").status_code == 200
    t("ilk girişte şifre belirlenir, ikinci kez reddedilir", ilk_sifre)
    def kurtar():
        r = c.post("/api/public/hesap/kurtar", json={"phone": PH1, "code": "000000", "password": "Kurtarma1234"}); assert r.status_code == 422, r.text
        code = kod(PH1, IPA)
        assert c.post("/api/public/hesap/kurtar", json={"phone": PH1, "code": code, "password": "kisa"}).status_code == 422
        code = kod(PH1, IPB) if False else code
        r = c.post("/api/public/hesap/kurtar", json={"phone": PH1, "code": code, "password": "Kurtarma1234"}); assert r.status_code == 200 and r.json()["email"] == R["email"], r.text
        assert giris(R["email"], "Kurtarma1234").status_code == 200 and giris(R["email"], "YeniSifre123").status_code == 401
        r = c.post("/api/public/hesap/kurtar", json={"phone": PH1, "code": code, "password": "Kurtarma1234"}); assert r.status_code == 422, "kod tek kullanımlık"
    t("SMS kodu ile kullanıcı adı + yeni şifre", kurtar)
    def ad_kilit():
        H = {"Authorization": "Bearer " + giris(R["email"], "Kurtarma1234").json()["token"]}
        st = c.get("/api/settings", headers=H).json(); assert st["company_name"].startswith("Demo ") and st["name_locked"] is False, st
        assert c.put("/api/settings", headers=H, json={"company_name": "Güzel Kuaför"}).json()["company_name"] == "Güzel Kuaför"
        assert c.put("/api/settings", headers=H, json={"company_name": "Başka Ad", "company_phone": "05320000000"}).json()["company_name"] == "Güzel Kuaför"
        st = c.get("/api/settings", headers=H).json(); assert st["name_locked"] is True and st["company_phone"] == "05320000000", st
        r = c.put("/api/firm/me", headers=H, json={"name": "Yine Başka"}); assert r.status_code == 403, r.text
    t("firma adı bir kez yazılır, sonra kilitli", ad_kilit)
print("OK" if not bad else "BAŞARISIZ", len(ok), ok if not bad else bad)
