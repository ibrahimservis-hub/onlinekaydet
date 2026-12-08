"""Demo/yeni hesapta ilk girişte çıkan "Hoş geldiniz: şifrenizi belirleyin" penceresini testte kapatır (kullanıcı yerine "Sonra")."""

def ilk_giris_kapat(pg):
    pg.wait_for_timeout(400)
    pg.evaluate("(function(){var o=document.getElementById('ov');if(o&&!o.hidden){var b=o.querySelector('[data-a=close]');if(b)b.click()}})()")
    pg.wait_for_timeout(200)


def gercek_firma(c):
    """Demo firmayı gerçek firmaya çevirir (dışa aktarım gibi demo kilitli uçlar için). Son demo firması alınır."""
    A = {"Authorization": "Bearer " + c.post("/api/auth/login", json={"email": "admin@servis.com", "password": "admin123"}).json()["token"]}
    fid = [f for f in c.get("/api/admin/firms", headers=A).json()["firms"] if f.get("demo")][-1]["id"]
    assert c.post("/api/admin/firms/%s/demo-donustur" % fid, headers=A, json={"temizle": False}).status_code == 200
