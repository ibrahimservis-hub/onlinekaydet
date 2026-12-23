"""Ortak IP (mobil operatör): SMS kapalıyken farklı telefonlar aynı IP'den hesap açabilir; aynı telefon açamaz; günlük IP sınırı var."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import boot
os.environ["BACKGROUND_JOBS"] = "0"
import logging; logging.disable(logging.CRITICAL)
from starlette.testclient import TestClient
import demo, security
security.client_ip = lambda r: "88.1.2.3"
with TestClient(boot.server.app) as c:
    def p(i):
        demo._RATE.clear(); return c.post("/api/public/demo", json={"name": "Kişi Bir", "phone": "0532000%04d" % i, "sector": "kombi"})
    for i in range(demo.IP_GUNLUK): assert p(i).status_code == 200, i
    r = p(0); assert r.status_code == 409 and r.json()["neden"] == "telefon"
    r = p(99); assert r.status_code == 409 and r.json()["neden"] == "ip"
    r = c.post("/api/public/demo/kod", json={"phone": "05320000001", "yeni": 1}); assert r.json()["neden"] == "telefon"
print("GEÇTİ")
