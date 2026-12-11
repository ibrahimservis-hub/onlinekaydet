"""kanonik_htaccess: blok ekleme/çıkarma, doğrulama ve geri alma."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "panel"))
import kanonik_htaccess as kh

PASS = "# DO NOT REMOVE. CLOUDLINUX PASSENGER CONFIGURATION BEGIN\nPassengerAppRoot \"/home/x/panel\"\n# END\n"
gecti = kaldi = 0
def ok(ad, k):
    global gecti, kaldi
    if k: gecti += 1
    else: kaldi += 1; print("KALDI:", ad)

def kur(icerik):
    d = tempfile.mkdtemp(); dr = os.path.join(d, "site"); os.makedirs(dr)
    if icerik is not None:
        open(os.path.join(dr, ".htaccess"), "w").write(icerik)
    return dr, os.path.join(d, "tmp", "durum.json")

iyi = lambda url: (200, "") if url.startswith("https") else (301, "https://onlinekaydet.com/fiyatlar.html")
# ekleme
dr, du = kur(PASS)
ok("eklendi", kh.uygula(dr, du, get=iyi, bekle=0) == "eklendi")
m = open(os.path.join(dr, ".htaccess")).read()
ok("blok başta", m.startswith(kh.BAS) and m.endswith(PASS))
ok("passenger korundu", PASS in m)
ok("yedek", open(os.path.join(dr, ".htaccess.kanonik-yedek")).read() == PASS)
ok("ikinci kez değişiklik yok", kh.uygula(dr, du, get=iyi, bekle=0) == "degisiklik-yok")
ok("tek blok", open(os.path.join(dr, ".htaccess")).read().count(kh.BAS) == 1)
# 5xx → geri al
dr, du = kur(PASS)
ok("5xx geri", kh.uygula(dr, du, get=lambda u: (500, ""), bekle=0) == "geri-alindi")
ok("5xx içerik eski", open(os.path.join(dr, ".htaccess")).read() == PASS)
ok("aynı sürüm tekrar denenmez", kh.uygula(dr, du, get=iyi, bekle=0) == "onceden-geri-alindi")
# döngü → geri al
dr, du = kur(PASS)
ok("döngü geri", kh.uygula(dr, du, get=lambda u: (301, "https://onlinekaydet.com/"), bekle=0) == "geri-alindi")
# doğrulanamadı → geri al
def hata(u): raise OSError("x")
dr, du = kur(PASS)
ok("doğrulanamadı geri", kh.uygula(dr, du, get=hata, bekle=0) == "geri-alindi")
ok("doğrulanamadı içerik", open(os.path.join(dr, ".htaccess")).read() == PASS)
# dosya yoksa oluştur, bozulursa sil
dr, du = kur(None)
ok("yoksa eklendi", kh.uygula(dr, du, get=iyi, bekle=0) == "eklendi")
dr, du = kur(None)
kh.uygula(dr, du, get=lambda u: (503, ""), bekle=0)
ok("yoksa geri alınca silindi", not os.path.exists(os.path.join(dr, ".htaccess")))
# kapatma
dr, du = kur(PASS); kh.uygula(dr, du, get=iyi, bekle=0)
kh.AKTIF = False
ok("kaldırıldı", kh.uygula(dr, du, get=iyi, bekle=0) == "kaldirildi")
ok("kaldırınca eski hali", open(os.path.join(dr, ".htaccess")).read() == PASS)
kh.AKTIF = True
# kural içeriği: yalnız ana alan adı, api ve well-known hariç
ok("müşteri alanı etkilenmez", "^onlinekaydet\\.com$" in kh.BLOK and "^www\\.onlinekaydet\\.com$" in kh.BLOK and "HTTP_HOST} .*" not in kh.BLOK)
ok("api hariç", kh.BLOK.count("!^/api(/|$)") == 2 and kh.BLOK.count("well-known") == 2)
print("%d geçti %d kaldı" % (gecti, kaldi)); sys.exit(1 if kaldi else 0)
