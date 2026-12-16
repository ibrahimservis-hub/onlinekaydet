"""onlinekaydet.com bölüm düzenleyicisi: ayar -> 544 sayfaya pişirme, sıfırlama, açılışta yeniden pişirme.
Sadece bs4 gerekir; sunucu ya da tarayıcı açmaz."""
import os, sys, tempfile, shutil, hashlib, re
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(); SITE = os.path.join(TMP, "site"); OVR = os.path.join(TMP, "ovr")
shutil.copytree(os.path.join(KOK, "site"), SITE)
os.environ["SITE_DIR"] = SITE; os.environ["ANASITE_DIR"] = OVR
sys.path.insert(0, os.path.join(KOK, "panel"))
import anasite_bolum as A
ok, bad = [], []
def t(n, f):
    try: f(); ok.append(n); print("  +", n)
    except Exception:
        import traceback; bad.append((n, traceback.format_exc()[-900:])); print("  -", n)
md = lambda f: hashlib.md5(open(f, "rb").read()).hexdigest()
ilk = {f: md(os.path.join(SITE, f)) for f in A.sayfa_listesi()}
oku = lambda f: open(os.path.join(SITE, f), encoding="utf-8").read()

def bos():
    A.pisir(); assert all(md(os.path.join(SITE, f)) == h for f, h in ilk.items())
t("boş ayar hiçbir sayfayı değiştirmez", bos)
E = A.ekran()
def al(bid): return next(b for b in E["ortak"] + E["ana"] if b["id"] == bid)["alanlar"]
def ekr():
    ids = {b["id"] for b in E["ortak"]}
    assert {"serit", "ust", "mobilmenu", "altbilgi", "mobilcubuk", "arayalim"} <= ids, ids
    assert len(E["ana"]) >= 10 and any(a["tip"] == "gorsel" for a in al("ust"))
t("ortak bölümler ve ana sayfa bölümleri listelenir", ekr)
s, f, k = al("serit"), al("altbilgi"), al("ana-ay-kamp")
sayi = next(a for a in s if a["tip"] == "metin" and a["o"].strip() == "6")
logo = next(a for a in al("ust") if a["tip"] == "gorsel")
g = {"bolumler": {
    "serit": {"alan": {s[0]["k"]: {"v": "DENEME SERIT", "o": s[0]["o"]}, sayi["k"]: {"v": "3", "o": sayi["o"]}}},
    "ust": {"alan": {logo["k"]: {"v": "/yeni-logo.png", "o": logo["o"], "alt": "Yeni logo"}}},
    "altbilgi": {"alan": {f[0]["k"]: {"v": "DENEME FOOTER", "o": f[0]["o"]}}, "stil": {"zemin": "#112233"}},
    "ana-ay-kamp": {"alan": {k[0]["k"]: {"v": "DENEME BASLIK", "o": k[0]["o"]}}, "stil": {"hfont": "Poppins"}},
    "ana-ay-son": {"gizli": True}},
    "genel": {"font": "Inter"}}
A.kaydet(g, "test")
def ortak():
    for p in ("index.html", "fiyatlar.html"):
        h = oku(p)
        for x in ("DENEME SERIT", "/yeni-logo.png", "DENEME FOOTER", 'data-n="3"'): assert x in h, (p, x)
t("ortak bölüm değişikliği tüm sayfalara yayılır", ortak)
def ana():
    h, o = oku("index.html"), oku("fiyatlar.html")
    assert "DENEME BASLIK" in h and "DENEME BASLIK" not in o
    assert "family=Poppins" in h and "ay-son{display:none" in h and "ay-son{display" not in o
t("ana sayfa bölümü yalnız ana sayfayı etkiler", ana)
def telefon():
    for p in ("index.html", "fiyatlar.html"):
        txt = re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", oku(p)))
        assert not re.search(r"0\s?\(?[2-5]\d\d\)?\s?\d{3}\s?\d{2}\s?\d{2}", txt), p
t("telefon numarası yazı olarak görünmez", telefon)
def deploy():
    shutil.copy(os.path.join(KOK, "site", "fiyatlar.html"), os.path.join(SITE, "fiyatlar.html"))
    A.acilista_pisir(); assert "DENEME FOOTER" in oku("fiyatlar.html")
t("yayın dosyaları ezince açılışta yeniden pişirilir", deploy)
def gecmis():
    assert A.gecmis_liste()
t("geçmiş kaydı tutulur", gecmis)
def ogeler():
    from bs4 import BeautifulSoup
    E2 = A.ekran()
    ab = next(b for b in E2["ortak"] if b["id"] == "altbilgi")
    gr = next(x for x in ab["ogeler"] if x["ad"].startswith("Bağlantılar · Ürün"))
    ad = [i["ad"] for i in gr["items"]]
    sb = next(b for b in E2["ana"] if b["id"] == "ana-ay-sssb")
    sg = sb["ogeler"][0]
    m0 = next(a for a in gr["items"][0]["alanlar"] if a["tip"] == "metin")
    h0 = next(a for a in gr["items"][0]["alanlar"] if a["tip"] == "baglanti")
    gr_kopya = {"kaynak": 0, "alan": {m0["k"]: {"v": "KOPYA LINK", "o": m0["v"]}, h0["k"]: {"v": "/kopya.html", "o": h0["v"]}}}
    A.kaydet({"bolumler": {
        "altbilgi": {"oge": {gr["gid"]: {"sira": ["k1", "0", "1", "3", "5", "4"], "gizli": ["1"], "kopya": {"k1": gr_kopya}}}},
        "ana-ay-sssb": {"oge": {sg["gid"]: {"sira": [str(i) for i in range(1, sg["n"])]}}},
        "mobilcubuk": {"oge": {"k:a.*": {"sira": ["1", "0"]}}}}}, "test")
    bek = ["KOPYA LINK", ad[0], ad[3], ad[5], ad[4]]
    for p in ("index.html", "fiyatlar.html", "blog.html"):
        if not os.path.isfile(os.path.join(SITE, p)): continue
        so = BeautifulSoup(oku(p), "html.parser")
        ft = so.find("footer", class_="ft")
        grup = [d for d in ft.find_all("details") if d.find("summary") and d.find("summary").get_text(strip=True).startswith("Ürün")][0]
        linkler = [a.get_text(" ", strip=True) for a in grup.find_all("a")]
        assert linkler == bek, (p, linkler, bek)
        assert grup.find("a", href="/kopya.html") is not None
        assert "DENEME FOOTER" in oku(p)
        nav = so.find("nav", class_="mbn")
        assert nav.find_all("a")[0].get("href") == "/demo.html", p
    ih = oku("index.html")
    sss = BeautifulSoup(ih, "html.parser").find(class_="ay-sssb").get_text(" ", strip=True)
    assert sg["items"][0]["ad"][:20] not in sss and sg["items"][1]["ad"][:20] in sss
    E3 = A.ekran()
    ab3 = next(b for b in E3["ortak"] if b["id"] == "altbilgi")
    g3 = next(x for x in ab3["ogeler"] if x["gid"] == gr["gid"])
    assert g3["ayar"]["sira"][0] == "k1" and g3["ayar"]["gizli"] == ["1"] and "k1" in g3["ayar"]["kopya"]
    A.kaydet({"bolumler": {"altbilgi": {"oge": {gr["gid"]: {"sira": ["xx", "0", "0", "9"], "kopya": {"bad": {"kaynak": 99}}}}}}}, "test")
    g4 = A.ayar_oku()["bolumler"]["altbilgi"]["oge"][gr["gid"]]
    assert g4["sira"] == ["0"] and g4["kopya"] == {}, g4
t("öğeler gizlenir, silinir, kopyalanır ve sırası değişir", ogeler)
def sifir():
    A.ayar_yaz(A._bos()); A.pisir()
    fark = [p for p, h in ilk.items() if md(os.path.join(SITE, p)) != h]; assert not fark, fark[:5]
t("ilk haline dönünce bütün sayfalar bayt bayt eski haline döner", sifir)
print("OK", len(ok), "FAIL", len(bad))
for n, e in bad: print(n, e)
shutil.rmtree(TMP, ignore_errors=True)
sys.exit(1 if bad else 0)
