"""Ana sayfadaki site oluşturma alanı: istek çözümleme, önizleme uyarlama, talep gönderme."""
import json, subprocess, sys, time, os
from playwright.sync_api import sync_playwright
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site")
ok, bad = [], []
def t(ad, f):
    try: f(); ok.append(ad); print("  ✓", ad)
    except Exception as e: bad.append(ad); print("  ✗", ad, repr(e)[:300])
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8798", "--bind", "127.0.0.1"], cwd=KOK, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
B = "http://127.0.0.1:8798"
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1280, "height": 900})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/googletagmanager.com/**", lambda r: r.abort())
        pg.goto(B + "/site-olustur.html?renk=erik"); pg.wait_for_function("window.SiteKur")
        coz = lambda s, f="": pg.evaluate("([s,f])=>SiteKur.coz(s,f)", [s, f])
        def c1():
            r = coz("Çankaya'da bir çiçekçi sitesi istiyorum"); assert (r["tema"], r["ilce"], r["il"]) == ("15", "Çankaya", "Ankara"), r
        def c2():
            r = coz("Kadıköy'de kuaför salonu için site"); assert (r["tema"], r["ilce"], r["il"]) == ("07", "Kadıköy", "İstanbul"), r
        def c3():
            r = coz("İzmir'de diş kliniği, adı \"Gülümse Diş\" olsun"); assert r["tema"] == "09" and r["firma"] == "Gülümse Diş" and r["il"] == "İzmir", r
        def c4():
            r = coz("Yenimahalle kombi klima servisi"); assert r["tema"] == "01" and r["il"] == "Ankara", r
        def c5():
            r = coz("bir şey yapsın", "Mavi Ev"); assert r["tema"] == "" and r["firma"] == "Mavi Ev", r
        def c6():
            r = coz("Keçiören'de pastane ve fırın"); assert r["tema"] == "16" and r["ilce"] == "Keçiören", r
        for n, f in [("çiçekçi + Çankaya", c1), ("kuaför + Kadıköy", c2), ("diş kliniği + tırnaklı firma adı", c3), ("kombi + Yenimahalle", c4), ("sektör bulunamazsa tema boş, firma alanı korunur", c5), ("pastane + Keçiören", c6)]: t(n, f)
        def c7():
            ornek = {"Mamak'ta avukat sitesi": ("19","avukat"), "Bornova'da çilingir": ("03","cilingir"), "Çankaya'da yoga ve dans okulu": ("13","yoga-dans"),
                     "Kadıköy'de dövme stüdyosu": ("08","dovme-studyo"), "Etimesgut'ta halı yıkama": ("05","hali-yikama"), "Bursa'da düğün salonu": ("18","dugun-salonu"),
                     "Konya'da veteriner kliniği": ("10","veteriner"), "Sincan'da oto çekici": ("04","oto-cekici"), "Ankara'da tercüme bürosu": ("19","tercume")}
            for m,(tm,sk) in ornek.items():
                r = coz(m); assert (r["tema"], r["sek"]) == (tm, sk), (m, r)
            assert pg.evaluate("SiteKur.SEKTORLER.length") == 78
            import os as _o
            for x in pg.evaluate("SiteKur.SEKTORLER.map(x=>x.s)"): assert _o.path.exists(_o.path.join(KOK, "sektor-"+x+".html")), x
        t("78 sektör çözümleme", c7)
        def c8():
            pg.goto(B + "/site-onizleme.html?t=19&k=avukat&f=&i=Mamak&l=Ankara&m=x&r=&s=sakin&y=guclu"); pg.wait_for_function("document.querySelector('iframe') && document.querySelector('iframe').contentDocument.body.innerText.length>500")
            time.sleep(1.5)
            assert "Avukatlık Bürosu" in pg.inner_text("#bl"), pg.inner_text("#bl")
            assert "Mamak Avukatlık Bürosu" in pg.evaluate("document.querySelector('iframe').contentDocument.body.innerText"), "iframe adı"
            pg.goto(B + "/site-olustur.html?renk=erik"); pg.wait_for_function("window.SiteKur")
        t("sektör adı önizlemede", c8)
        def c9():
            for n in ("01","04","07","15"):
                for v in ("2","3"):
                    pg.goto(B + f"/site-onizleme.html?t={n}&k=&f=&i=Mamak&l=Ankara&m=x&o=&r=&s=sakin&y=&rs=&v={v}")
                    pg.wait_for_function("document.querySelector('iframe').contentDocument.querySelector('section.h[data-sk-v]')", timeout=8000)
                    r = pg.evaluate("(()=>{var h=document.querySelector('iframe').contentDocument.querySelector('section.h');return [h.getAttribute('data-sk-v'),!!h.querySelector('h1'),!!h.querySelector('.b'),document.querySelector('#vv [aria-pressed=true]').dataset.v]})()")
                    assert r == [v, True, True, v], (n, v, r)
            pg.goto(B + "/site-olustur.html?renk=erik"); pg.wait_for_function("window.SiteKur")
        t("versiyon 1-2-3: hero yerleşimi değişir", c9)
        def c10():
            pg.goto(B + "/site-onizleme.html?t=09&k=&f=&i=Mamak&l=Ankara&m=x&o=&r=&s=sakin&y=&rs=&v="); pg.wait_for_selector("#sxl a")
            assert pg.evaluate("document.querySelectorAll('#sxl a').length") == 78
            assert pg.evaluate("document.querySelector('#sxl [aria-selected=true]').textContent") == "Diş Kliniği"
            w = lambda: pg.evaluate("document.querySelector('#fr').getBoundingClientRect().width")
            pg.click("#gt"); time.sleep(.3); assert w() == 390, w()
            pg.click("#gp"); time.sleep(.3); assert w() == 820, w()
            pg.click("#gm"); time.sleep(.3); assert w() > 1000, w()
            pg.click("#sxl a[href*='k=avukat']"); pg.wait_for_url("**k=avukat**"); pg.wait_for_selector("#sxl [aria-selected=true]")
            assert pg.evaluate("document.querySelector('#sxl [aria-selected=true]').textContent") == "Avukatlık Bürosu"
            assert "t=19" in pg.url, pg.url
            pg.goto(B + "/site-olustur.html?renk=erik"); pg.wait_for_function("window.SiteKur")
        t("sektör sekmeleri ve mobil/tablet/masaüstü", c10)
        def c11():
            kotu = []
            for k, t_ in [("yoga-dans", "01"), ("muhasebe", "15"), ("tirnak-studyo", "04"), ("mimar", "07"), ("kurye", "18"), ("market", "19")]:
                pg.goto(B + "/site-onizleme.html?t=%s&k=%s&f=&i=Mamak&l=Ankara&m=x&o=&r=&s=sakin&y=&rs=&v=" % (t_, k)); pg.wait_for_selector("#fr.h", timeout=15000)
                time.sleep(.5)
                V = pg.evaluate("window.SektorVeri['%s']" % k)
                d = pg.frame(url="**/tema-onizleme/**").evaluate("({h:(document.querySelector('h1')||{}).textContent, imgs:[...document.querySelectorAll('img[src*=pexels]')].map(i=>i.src).join(' '), t:document.body.innerText})")
                ids_ok = any(str(i) in d["imgs"] for i in V["f"][1:4])
                if V["h"] not in (d["h"] or "") or V["k"][0][0] not in d["t"] or not ids_ok: kotu.append((k, t_, d["h"], ids_ok))
            assert not kotu, kotu
            pg.goto(B + "/site-olustur.html?renk=erik"); pg.wait_for_function("window.SiteKur")
        t("sektöre özel başlık, hizmet ve gerçek fotoğraflar uygulanır", c11)
        def c12():
            pg.goto(B + "/site-onizleme.html?t=15&k=&f=&i=Mamak&l=Ankara&m=x&o=&r=&s=sakin&y=&g=retro&rs=")
            pg.wait_for_selector("#fr.h", timeout=15000); time.sleep(.6)
            fr = pg.frame(url="**/tema-onizleme/**")
            assert fr.evaluate("document.body.classList.contains('tdl-retro')")
            assert "Shrikhand" in fr.evaluate("getComputedStyle(document.querySelector('h2')).fontFamily")
            assert pg.evaluate("document.querySelectorAll('#gs option').length") == 21
            kotu = []
            for k in pg.evaluate("TasarimDil.LISTE.map(x=>x.k)"):
                pg.select_option("#gs", k); time.sleep(.15)
                if not fr.evaluate("document.body.classList.contains('tdl-%s') && !!document.getElementById('tdl-css')" % k): kotu.append(k)
            pg.select_option("#gs", ""); time.sleep(.15)
            assert not fr.evaluate("document.body.className.includes('tdl')")
            assert not kotu, kotu
            pg.goto(B + "/site-olustur.html?renk=erik"); pg.wait_for_function("window.SiteKur")
            assert pg.evaluate("SiteKur.coz('retro tarzı bir çiçekçi sitesi','',{}).g") == "retro"
        t("20 tasarım dili uygulanır, seçilir, kaldırılır ve metinden algılanır", c12)
        def akis():
            pg.fill("#sk-t", "Çankaya'da bir çiçekçi sitesi istiyorum"); pg.fill("#sk-f", "")
            pg.click("#sk-form button[type=submit]"); pg.wait_for_url("**/site-onizleme.html*")
            assert "t=15" in pg.url and "Çankaya" in pg.url or "%C3%87ankaya" in pg.url, pg.url
            pg.wait_for_selector("#fr.h", timeout=15000)
            fr = pg.frame_locator("#fr"); fr.locator("body").wait_for()
            txt = pg.frame(url="**/tema-onizleme/**").evaluate("document.body.innerText")
            assert "Çankaya Çiçekçilik" in txt and "Çankaya / Ankara" in txt, txt[:300]
            assert "Bahar Çiçek" not in txt and "Bornova" not in txt and "0532" not in txt
            lg = pg.frame(url="**/tema-onizleme/**").evaluate("document.querySelector('svg.lgo text')?.textContent")
            assert lg == "Çankaya Çiçekçilik", lg
        t("form → önizleme sayfası → tema kişiselleştirilir (ad, yer, telefon, logo)", akis)
        def bos():
            pg.goto(B + "/site-olustur.html?renk=erik"); pg.fill("#sk-t", "ab"); pg.click("#sk-form button[type=submit]")
            assert "yazın" in pg.inner_text("#sk-form .sk-er") and "site-onizleme" not in pg.url
        t("çok kısa istek uyarı verir, sayfa değişmez", bos)
        def secici():
            pg.goto(B + "/site-olustur.html?renk=erik"); pg.fill("#sk-t", "bir şey yapsın"); pg.click("#sk-form button[type=submit]"); pg.wait_for_url("**/site-onizleme.html*")
            assert pg.locator("#gr a").count() == 20 and pg.locator("#sec").is_visible()
        t("sektör bulunamazsa 20 temalı seçim ekranı açılır", secici)
        def talep():
            got = {}
            def h(route):
                got["b"] = json.loads(route.request.post_data); route.fulfill(status=200, content_type="application/json", body='{"ok":true,"id":"x"}')
            pg.route("**/api/public/lead", h)
            pg.goto(B + "/site-onizleme.html?t=15&f=&i=%C3%87ankaya&l=Ankara&m=deneme"); pg.wait_for_selector("#fr.h", timeout=15000)
            pg.click("#ac"); pg.fill("#fa", "Ayşe Yılmaz"); pg.fill("#ft", "05321234567"); pg.click("#fg")
            pg.wait_for_selector("#ok")
            d = got["b"]; assert d["form"] == "site-onizleme" and d["city"] == "Ankara" and d["extra"]["tema"] == "Bahar Çiçek" and d["name"] == "Ayşe Yılmaz", d
        t("talep /api/public/lead'e doğru alanlarla gider", talep)
        def yer20():
            kotu = []
            for n in ["01", "07", "18", "19"]:
                pg.goto(B + "/site-onizleme.html?t=%s&f=&i=%%C3%%87ankaya&l=Ankara&m=x&o=randevu,galeri&r=okyanus" % n); pg.wait_for_selector("#fr.h", timeout=15000)
                txt = pg.frame(url="**/tema-onizleme/**").evaluate("document.documentElement.innerText + [...document.querySelectorAll('[data-ilce],option')].map(e=>e.getAttribute('data-ilce')||e.value).join(' ')")
                if "İzmir" in txt or "Bornova" in txt or "Karşıyaka" in txt: kotu.append(n)
            assert not kotu, kotu
        t("İzmir/Bornova sabit yazıları seçilen yere çevrilir (kombi, kuaför, lokanta, emlak)", yer20)
        def renk():
            pg.goto(B + "/site-onizleme.html?t=01&f=&i=%C3%87ankaya&l=Ankara&m=x&r=okyanus"); pg.wait_for_selector("#fr.h", timeout=15000)
            ac = pg.frame(url="**/tema-onizleme/**").evaluate("getComputedStyle(document.documentElement).getPropertyValue('--ac').trim()")
            assert ac == "#0b3d91", ac
            pg.click("#rk button[data-k=dogal-toprak]")
            ac = pg.frame(url="**/tema-onizleme/**").evaluate("getComputedStyle(document.documentElement).getPropertyValue('--ac').trim()")
            assert ac == "#5e7350", ac
        t("renk seçimi temaya uygulanır, canlı değişir", renk)
        def ozel():
            r = coz("Çankaya'da kuaför, online randevu ve galeri olsun"); assert r["o"] == ["randevu", "galeri"], r
            pg.goto(B + "/site-onizleme.html?t=07&f=&i=&l=&m=x&o=randevu,fiyat"); pg.wait_for_selector("#fr.h", timeout=15000); pg.click("#nl")
            assert pg.locator("#drl li").count() == 2 and pg.locator("#drh li").count() == 4
        t("istenen özellikler algılanır ve 'Neler olacak' panelinde listelenir", ozel)
        t("sayfada JavaScript hatası yok", lambda: (_ for _ in ()).throw(AssertionError(errs)) if errs else None)
        b.close()
finally:
    srv.terminate()
print("OK %d FAIL %d" % (len(ok), len(bad))); sys.exit(1 if bad else 0)
