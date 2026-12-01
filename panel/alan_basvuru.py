"""Alan adı başvurusu: firma taahhütnameyi indirir, imzalayıp vergi levhası ve kimlik fotokopisiyle yükler, sahip inceler.

Akış:  taslak -> (firma gönderir) inceleme -> (sahip onaylar) onay | (sahip reddeder) red -> firma düzeltir -> taslak -> inceleme
Onayda yüklenen üç evrak firmanın "Evraklar" bölümüne (firm_docs) otomatik kopyalanır; firma yalnız başvurduğu alan adını ekleyebilir (domains.fd_add).
Dosyalar ana veritabanında (domain_basvuru_evrak) tutulur; indirme yalnız platform sahibine açıktır, her zaman 'attachment' ve nosniff."""
import base64
import io
import re
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException
from fastapi.responses import Response

import tenant

SURUM = "2026-12"
KANIT = ("imzali_sozlesme", "vergi_levhasi", "kimlik")
AD = {"imzali_sozlesme": "İmzalı taahhütname", "vergi_levhasi": "Vergi levhası", "kimlik": "Kimlik fotokopisi (yetkili)"}
DURUM = {"taslak": "Hazırlanıyor", "inceleme": "İncelemede", "onay": "Onaylandı", "red": "Düzeltme gerekli"}
MAKS = 6 * 1024 * 1024
TIPLER = {"pdf": ("application/pdf", b"%PDF"), "png": ("image/png", b"\x89PNG"), "jpg": ("image/jpeg", b"\xff\xd8\xff"),
          "jpeg": ("image/jpeg", b"\xff\xd8\xff"), "webp": ("image/webp", b"RIFF")}


def _t(v, n=300):
    return " ".join(str(v or "").split())[:n]


def _now():
    return datetime.now(timezone(timedelta(hours=3))).replace(tzinfo=None).isoformat(timespec="seconds")


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


BOS = "_" * 28


def _v(x):
    x = _t(x)
    return _esc(x) if x else BOS


def maddeler(sat, mus, b, no, bugun):
    """Taahhütname maddeleri: [(başlık, [paragraf, ...])]. Metin örnek mevzuat listesi içerir; bağlayıcı olan yürürlükteki mevzuattır."""
    alan = _esc(b.get("alan_adi") or "") or BOS
    faal = _esc(b.get("faaliyet") or "") or BOS
    return [
        ("1. TARAFLAR", [
            "<b>HİZMET SAĞLAYICI:</b> %s — VKN: %s, Vergi Dairesi: %s — Adres: %s — E-posta: %s (bundan sonra “OnlineKaydet” denir)." % (
                _v(sat.get("unvan") or "OnlineKaydet"), _v(sat.get("vkn")), _v(sat.get("vergi_dairesi")), _v(sat.get("adres")), _v(sat.get("eposta"))),
            "<b>MÜŞTERİ:</b> %s — Yetkili: %s — Vergi No / TCKN: %s, Vergi Dairesi: %s — Adres: %s — Telefon: %s — E-posta: %s (bundan sonra “Müşteri” denir)." % (
                _v(mus["unvan"]), _v(mus["yetkili"]), _v(mus["vkn"]), _v(mus["vd"]), _v(mus["adres"]), _v(mus["telefon"]), _v(mus["email"])),
        ]),
        ("2. KONU", [
            "İşbu taahhütname, Müşteri'nin <b>%s</b> alan adını OnlineKaydet üzerinde çalışan web sitesine/online mağazasına bağlama talebine ilişkindir. "
            "Müşteri'nin faaliyet ve satış konusu: <b>%s</b>." % (alan, faal),
            "Alan adı bağlantısı, başvuru evraklarının OnlineKaydet tarafından incelenip onaylanmasından sonra açılır. Onay, Müşteri'nin faaliyetinin hukuka uygun olduğunun "
            "OnlineKaydet tarafından garanti edildiği anlamına gelmez.",
        ]),
        ("3. YASAK ÜRÜN VE FAALİYETLER", [
            "Müşteri; Türkiye Cumhuriyeti mevzuatına göre satışı, tanıtımı veya aracılığı yasak olan ya da özel izin, lisans veya belgeye bağlı olup bunlara sahip olmadığı "
            "hiçbir ürün ve hizmeti, bağlanan alan adı üzerinden veya OnlineKaydet altyapısıyla satmayacağını, reklam etmeyeceğini ve yönlendirmeyeceğini kabul ve taahhüt eder. "
            "Örnek olarak ve sınırlı olmamak üzere:",
            "a) Uyuşturucu ve uyarıcı maddeler, psikotrop maddeler ve bunların ön maddeleri; b) Ruhsatsız ateşli silah, bıçak türü kesici-delici silah, mühimmat, patlayıcı ve "
            "bunların parçaları; c) Reçeteye tabi ilaçlar, ruhsatsız ilaç ve takviye edici ürünler, sahte veya izinsiz tıbbi ürünler; d) Sahte, taklit veya korsan ürünler ve "
            "marka, patent, telif hakkı ihlali içeren her türlü ürün; e) Yasa dışı bahis ve şans oyunları, bunlara yönlendirme ve ödeme aracılığı; f) Kaçak veya izinsiz "
            "tütün, tütün mamulleri, alkollü içkiler ve bunların izinsiz satışı; g) Çalıntı mallar, kaçak eşya, korunan canlı türleri ve kültür varlıkları; h) Kişisel verilerin "
            "satışı, hak sahibinin rızası olmayan içerik, çocuk istismarı veya müstehcenlik içeren her türlü içerik; i) Sahte belge, kimlik, sertifika veya diploma; "
            "j) Dolandırıcılık, kara para aklama ve terörün finansmanına hizmet edebilecek her türlü faaliyet.",
            "Bu liste örnek niteliğindedir; yürürlükteki mevzuat, özellikle Türk Ceza Kanunu, 2313 sayılı Uyuşturucu Maddelerin Murakabesi Hakkında Kanun, 6136 sayılı Ateşli "
            "Silahlar ve Bıçaklar Hakkında Kanun, 1262 sayılı İspençiyari ve Tıbbi Müstahzarlar Kanunu, 4207 sayılı Tütün Ürünlerinin Zararlarının Önlenmesi Kanunu, 5846 sayılı "
            "Fikir ve Sanat Eserleri Kanunu, 6769 sayılı Sınai Mülkiyet Kanunu, 6502 sayılı Tüketicinin Korunması Hakkında Kanun, 6563 sayılı Elektronik Ticaretin Düzenlenmesi "
            "Hakkında Kanun, 5651 sayılı Kanun ve 7258 sayılı Kanun hükümleri esastır.",
        ]),
        ("4. MÜŞTERİ'NİN BEYAN VE TAAHHÜTLERİ", [
            "Müşteri; (a) başvuruda verdiği bilgi ve evrakın doğru, güncel ve kendisine ait olduğunu, (b) alan adının kendisine ait olduğunu veya alan adı sahibinin yazılı iznine "
            "sahip olduğunu, (c) satışa sunacağı ürün ve hizmetler için gerekli tüm izin, ruhsat ve belgelere sahip olduğunu ve OnlineKaydet'in talebi üzerine bunları "
            "ibraz edeceğini, (d) 6563 sayılı Kanun ve ilgili yönetmelikler uyarınca satıcı kimliği ve iletişim bilgilerini sitede açıkça göstereceğini, (e) sitesindeki içerikten "
            "ve satışlardan tek başına sorumlu olduğunu kabul eder.",
            "Müşteri, faaliyet konusunu veya satışa sunduğu ürün gruplarını sonradan değiştirecekse bunu önceden yazılı olarak OnlineKaydet'e bildirir.",
        ]),
        ("5. DENETİM, ÖNLEM VE ASKIYA ALMA", [
            "OnlineKaydet; şikâyet, resmî merci talebi veya makul şüphe halinde Müşteri'nin site içeriğini ve ürünlerini inceleme, ek belge isteme, ilgili içeriği veya ürünü "
            "yayından kaldırma, siteyi ve alan adı bağlantısını önceden bildirimsiz askıya alma veya sonlandırma hakkına sahiptir. Bu halde ödenen bedelin iadesi talep edilemez.",
            "OnlineKaydet, yetkili makamlarca istenmesi halinde Müşteri'ye ait kayıtları, başvuru evraklarını ve erişim bilgilerini mevzuatın izin verdiği ölçüde bu makamlarla paylaşabilir.",
        ]),
        ("6. SORUMLULUK VE TAZMİNAT", [
            "Müşteri'nin işbu taahhütnameye veya mevzuata aykırı faaliyetinden doğan her türlü idarî para cezası, tazminat, dava ve talepten Müşteri sorumludur. OnlineKaydet'in "
            "bu sebeple üçüncü kişilere veya kamu kurumlarına ödemek zorunda kaldığı tutarlar, yargılama giderleri ve avukatlık ücreti dahil, ilk talepte Müşteri tarafından "
            "OnlineKaydet'e ödenir; OnlineKaydet'in rücu hakkı saklıdır.",
        ]),
        ("7. ALAN ADI VE DNS", [
            "Alan adı Müşteri'ye aittir. OnlineKaydet yalnızca Müşteri'nin kendi alan adı sağlayıcısında girdiği DNS kayıtları doğrultusunda siteyi yayınlar. Alan adının yenilenmesi, "
            "süresinin takibi ve alan adı sağlayıcısına karşı yükümlülükler Müşteri'ye aittir.",
        ]),
        ("8. KİŞİSEL VERİLER", [
            "Başvuruda verilen vergi levhası ve kimlik fotokopisi; yalnızca Müşteri'nin kimlik ve yetkisinin doğrulanması, yasal yükümlülüklerin yerine getirilmesi ve olası "
            "uyuşmazlıkların çözümü amacıyla, 6698 sayılı KVKK'ya uygun olarak işlenir; üçüncü kişilerle paylaşılmaz (yasal zorunluluklar saklıdır) ve hizmet ilişkisi sona "
            "erdikten sonra yasal saklama süresi boyunca tutulur. Müşteri, kimlik fotokopisinin üzerine “Yalnızca OnlineKaydet alan adı başvurusu için verilmiştir” ibaresini "
            "yazıp tarih atmasını tavsiye eder. Müşteri, KVKK madde 11 haklarını OnlineKaydet'e başvurarak kullanabilir.",
        ]),
        ("9. YÜRÜRLÜK VE UYUŞMAZLIK", [
            "İşbu taahhütname imza tarihinde yürürlüğe girer; alan adı bağlantısı sürdüğü müddetçe geçerlidir ve OnlineKaydet Hizmet (Abonelik) Sözleşmesi'nin ayrılmaz parçasıdır. "
            "Uyuşmazlıklarda %s mahkemeleri ve icra daireleri yetkilidir." % _v(sat.get("mahkeme") or "Ankara"),
        ]),
    ]


def pdf_olustur(mus, sat, b, no):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    import satin_al
    R, B = satin_al._font()
    try:
        pdfmetrics.registerFontFamily(R, normal=R, bold=B, italic=R, boldItalic=B)
    except Exception:                                              # noqa: BLE001
        pass
    bugun = datetime.now(timezone(timedelta(hours=3))).strftime("%d.%m.%Y")
    ink = colors.HexColor("#1d2433")
    st_b = ParagraphStyle("b", fontName=R, fontSize=9.2, leading=13.2, textColor=ink, spaceAfter=4)
    st_h = ParagraphStyle("h", fontName=B, fontSize=10, leading=14, textColor=colors.HexColor("#b4244a"), spaceBefore=8, spaceAfter=3)
    st_t = ParagraphStyle("t", fontName=B, fontSize=14.5, leading=19, textColor=ink, alignment=1, spaceAfter=2)
    st_s = ParagraphStyle("s", fontName=R, fontSize=9, leading=12, textColor=colors.HexColor("#555b6b"), alignment=1, spaceAfter=10)
    st_c = ParagraphStyle("c", fontName=R, fontSize=9, leading=13, textColor=ink, alignment=1)

    def sayfa(c, d):
        c.saveState()
        c.setFont(R, 7.5)
        c.setFillColor(colors.HexColor("#777e8c"))
        c.drawString(18 * mm, 10 * mm, "Taahhütname No: %s · Sürüm %s" % (no, SURUM))
        c.drawRightString(A4[0] - 18 * mm, 10 * mm, "Sayfa %d" % d.page)
        c.setStrokeColor(colors.HexColor("#e8456e"))
        c.setLineWidth(1.6)
        c.line(18 * mm, A4[1] - 12 * mm, A4[0] - 18 * mm, A4[1] - 12 * mm)
        c.restoreState()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=20 * mm, bottomMargin=18 * mm,
                            title="Alan Adı Bağlama ve Yasaklı Ürün Taahhütnamesi %s" % no, author="OnlineKaydet")
    el = [Paragraph("ALAN ADI BAĞLAMA VE YASAKLI ÜRÜN / FAALİYET TAAHHÜTNAMESİ", st_t),
          Paragraph("Taahhütname No: %s · Tarih: %s" % (no, bugun), st_s)]
    for baslik, paras in maddeler(sat, mus, b, no, bugun):
        el.append(Paragraph(baslik, st_h))
        for p in paras:
            el.append(Paragraph(p, st_b))
    ek = Paragraph("<b>Başvuruya eklenecek evraklar:</b> (1) Bu taahhütnamenin tüm sayfalarının imzalı ve kaşeli (gerçek kişide imzalı) hâli, (2) güncel vergi levhası, "
                   "(3) yetkilinin kimlik fotokopisi (ön ve arka yüz). Evraklar OnlineKaydet panelindeki “Alan adı” sayfasından yüklenir.", st_b)
    sag = [[Paragraph("<b>HİZMET SAĞLAYICI</b><br/>%s" % _v(sat.get("unvan") or "OnlineKaydet"), st_c), Paragraph("<b>MÜŞTERİ</b><br/>%s" % _v(mus["unvan"]), st_c)],
           [Paragraph("<br/><br/>Kaşe / İmza", st_c), Paragraph("<br/><br/>Kaşe / İmza", st_c)],
           [Paragraph("Ad Soyad: ______________________", st_c), Paragraph("Ad Soyad: %s" % (_esc(mus["yetkili"]) if mus["yetkili"] else "______________________"), st_c)],
           [Paragraph("Tarih: ____ / ____ / ________", st_c), Paragraph("Tarih: ____ / ____ / ________", st_c)]]
    tb = Table(sag, colWidths=[87 * mm, 87 * mm], rowHeights=[None, 26 * mm, None, None])
    tb.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), .6, colors.HexColor("#c9ccd6")), ("INNERGRID", (0, 0), (-1, -1), .4, colors.HexColor("#dfe1e8")),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    el += [Spacer(1, 8), ek, Spacer(1, 6), KeepTogether([Paragraph("İMZALAR", st_h), tb])]
    doc.build(el, onFirstPage=sayfa, onLaterPages=sayfa)
    return buf.getvalue()


def musteri_bilgisi(f):
    ky = f.get("kunye") or {}
    return {"unvan": ky.get("unvan") or (f.get("demo_firma") if f.get("demo") and f.get("demo_firma") else f.get("name")) or "",
            "yetkili": ky.get("yetkili") or f.get("contact_name") or "", "vkn": ky.get("vkn") or f.get("tax_no") or "",
            "vd": ky.get("vd") or f.get("tax_office") or "", "adres": ky.get("adres") or f.get("address") or "",
            "telefon": ky.get("telefon") or f.get("phone") or "", "email": ky.get("eposta") or f.get("login_email") or f.get("email") or ""}


def register(api_router, db, deps):
    adm = deps["require_admin"]
    cur = deps["get_current_user"]
    norm_domain = deps["norm_domain"]

    def firma_yonetici(user):
        if not tenant.current():
            raise HTTPException(403, "Yalnızca firma hesabı")
        if user.get("role") != "admin":
            raise HTTPException(403, "Yalnızca firma yöneticisi")

    def sahip():
        if tenant.current():
            raise HTTPException(403, "Yalnızca platform sahibi")

    async def firmam():
        f = await db.main().firms.find_one({"db": tenant.current()}, {"_id": 0})
        if not f:
            raise HTTPException(404, "Firma bulunamadı")
        return f

    async def satis_ayari():
        s = await db.main().app_settings.find_one({"_id": "satis"}, {"_id": 0}) or {}
        return {k: _t(s.get(k)) for k in ("unvan", "vkn", "vergi_dairesi", "adres", "eposta", "mahkeme")}

    def no_uret(f):
        return "AT-%s-%s" % (datetime.now(timezone(timedelta(hours=3))).strftime("%Y%m%d"), re.sub(r"[^A-Za-z0-9]", "", f["id"])[:4].upper())

    async def evrak_meta(fid):
        rows = await db.main().domain_basvuru_evrak.find({"firm_id": fid}, {"_id": 0, "data": 0}).to_list(10)
        return {r["tur"]: {"dosya": r.get("dosya", ""), "boyut": r.get("boyut", 0), "at": r.get("at", "")} for r in rows}

    async def gorunum(f):
        b = await db.main().domain_basvuru.find_one({"firm_id": f["id"]}, {"_id": 0}) or {}
        var = await db.main().firm_domains.count_documents({"firm_id": f["id"]})
        return {"durum": b.get("durum") or "yok", "durum_ad": DURUM.get(b.get("durum"), "Başlanmadı"), "alan_adi": b.get("alan_adi", ""), "faaliyet": b.get("faaliyet", ""),
                "red_nedeni": b.get("red_nedeni", "") if b.get("durum") == "red" else "", "gonderim_at": b.get("gonderim_at", ""), "karar_at": b.get("karar_at", ""),
                "evraklar": await evrak_meta(f["id"]), "turler": AD, "alan_var": bool(var), "surum": SURUM, "maks_mb": MAKS // (1024 * 1024)}

    # ------------------------------------------------------------ firma
    @api_router.get("/firm/domain/basvuru")
    async def fb_get(user: dict = Depends(cur)):
        firma_yonetici(user)
        return await gorunum(await firmam())

    @api_router.put("/firm/domain/basvuru")
    async def fb_kaydet(payload: dict, user: dict = Depends(cur)):
        firma_yonetici(user)
        f = await firmam()
        b = await db.main().domain_basvuru.find_one({"firm_id": f["id"]}, {"_id": 0}) or {}
        if b.get("durum") in ("inceleme", "onay"):
            raise HTTPException(409, "Başvuru incelemede veya onaylı; değiştirilemez")
        alan = norm_domain(payload.get("alan_adi"))
        faal = _t(payload.get("faaliyet"), 300)
        if len(faal) < 5:
            raise HTTPException(422, "Satacağınız ürün veya hizmetleri kısaca yazın")
        if await db.main().firm_domains.find_one({"domain": alan, "firm_id": {"$ne": f["id"]}}, {"_id": 1}):
            raise HTTPException(409, "Bu alan adı başka bir firmaya bağlı")
        upd = {"firm_id": f["id"], "firm_name": f.get("name", ""), "alan_adi": alan, "faaliyet": faal, "durum": "taslak", "red_nedeni": "", "sozlesme_no": b.get("sozlesme_no") or no_uret(f)}
        await db.main().domain_basvuru.update_one({"firm_id": f["id"]}, {"$set": upd, "$setOnInsert": {"id": uuid.uuid4().hex[:12], "created_at": _now()}}, upsert=True)
        return await gorunum(f)

    @api_router.get("/firm/domain/taahhutname.pdf")
    async def fb_pdf(user: dict = Depends(cur)):
        firma_yonetici(user)
        f = await firmam()
        b = await db.main().domain_basvuru.find_one({"firm_id": f["id"]}, {"_id": 0}) or {}
        no = b.get("sozlesme_no") or no_uret(f)
        data = pdf_olustur(musteri_bilgisi(f), await satis_ayari(), b, no)
        return Response(data, media_type="application/pdf", headers={"Content-Disposition": 'attachment; filename="Taahhutname-%s.pdf"' % no, "Cache-Control": "no-store"})

    @api_router.post("/firm/domain/basvuru/evrak")
    async def fb_yukle(payload: dict, user: dict = Depends(cur)):
        firma_yonetici(user)
        f = await firmam()
        b = await db.main().domain_basvuru.find_one({"firm_id": f["id"]}, {"_id": 0})
        if not b:
            raise HTTPException(409, "Önce alan adını ve faaliyet konusunu kaydedin")
        if b.get("durum") in ("inceleme", "onay"):
            raise HTTPException(409, "Başvuru incelemede veya onaylı; evrak değiştirilemez")
        tur = payload.get("tur")
        if tur not in KANIT:
            raise HTTPException(422, "Geçersiz evrak türü")
        dosya = _t(payload.get("dosya"), 120)
        uz = dosya.rsplit(".", 1)[-1].lower() if "." in dosya else ""
        if uz not in TIPLER:
            raise HTTPException(422, "Desteklenen türler: PDF, JPG, PNG, WEBP")
        raw = str(payload.get("data") or "")
        if "," in raw[:80]:
            raw = raw.split(",", 1)[1]
        try:
            blob = base64.b64decode(raw, validate=False)
        except Exception:                                          # noqa: BLE001
            raise HTTPException(422, "Dosya okunamadı")
        if not blob:
            raise HTTPException(422, "Dosya boş")
        if len(blob) > MAKS:
            raise HTTPException(413, "Dosya en fazla %d MB olabilir" % (MAKS // (1024 * 1024)))
        mime, magic = TIPLER[uz]
        if not blob.startswith(magic):
            raise HTTPException(422, "Dosya içeriği uzantısıyla uyuşmuyor")
        await db.main().domain_basvuru_evrak.delete_many({"firm_id": f["id"], "tur": tur})
        await db.main().domain_basvuru_evrak.insert_one({"firm_id": f["id"], "tur": tur, "dosya": re.sub(r"[^\w.\- ]+", "_", dosya), "tip": mime, "boyut": len(blob),
                                                         "data": base64.b64encode(blob).decode(), "at": _now()})
        if b.get("durum") == "red":
            await db.main().domain_basvuru.update_one({"firm_id": f["id"]}, {"$set": {"durum": "taslak"}})
        return await gorunum(f)

    @api_router.delete("/firm/domain/basvuru/evrak/{tur}")
    async def fb_sil(tur: str, user: dict = Depends(cur)):
        firma_yonetici(user)
        f = await firmam()
        b = await db.main().domain_basvuru.find_one({"firm_id": f["id"]}, {"_id": 0}) or {}
        if b.get("durum") in ("inceleme", "onay"):
            raise HTTPException(409, "Başvuru incelemede veya onaylı; evrak silinemez")
        await db.main().domain_basvuru_evrak.delete_many({"firm_id": f["id"], "tur": tur})
        return await gorunum(f)

    @api_router.post("/firm/domain/basvuru/gonder")
    async def fb_gonder(payload: dict, user: dict = Depends(cur)):
        firma_yonetici(user)
        f = await firmam()
        b = await db.main().domain_basvuru.find_one({"firm_id": f["id"]}, {"_id": 0})
        if not b or b.get("durum") not in ("taslak", "red"):
            raise HTTPException(409, "Gönderilecek başvuru yok")
        if not payload.get("okudum"):
            raise HTTPException(422, "Taahhütnameyi okuyup kabul ettiğinizi işaretleyin")
        var = await evrak_meta(f["id"])
        eksik = [AD[k] for k in KANIT if k not in var]
        if eksik:
            raise HTTPException(422, "Eksik evrak: " + ", ".join(eksik))
        await db.main().domain_basvuru.update_one({"firm_id": f["id"]}, {"$set": {"durum": "inceleme", "gonderim_at": _now(), "red_nedeni": ""},
                                                                          "$push": {"log": {"at": _now(), "olay": "gonderildi", "by": user.get("email", "")}}})
        try:                                              # sahibe bildirim: yönetici uyarı kanalları + kayıtlı cihazlar; hata başvuruyu bozmaz
            import notify
            await notify.notify_owner_t(db.main(), "Yeni alan adı başvurusu: %s · %s — evrakları incelemeniz bekleniyor (Yönetim › Alan adları)" % (f.get("name", ""), b.get("alan_adi", "")), kind="alan_basvuru")
        except Exception:                                 # noqa: BLE001
            pass
        return await gorunum(f)

    # ------------------------------------------------------------ sahip
    @api_router.get("/admin/domain-basvuru")
    async def sb_liste(durum: str = "", _: dict = Depends(adm)):
        sahip()
        q = {"durum": durum} if durum in DURUM else {}
        rows = await db.main().domain_basvuru.find(q, {"_id": 0, "log": 0}).to_list(500)
        sira = {"inceleme": 0, "red": 1, "taslak": 2, "onay": 3}
        rows.sort(key=lambda r: (sira.get(r.get("durum"), 9), r.get("gonderim_at") or r.get("created_at") or ""))
        out = []
        for r in rows:
            out.append({**r, "durum_ad": DURUM.get(r.get("durum"), ""), "evraklar": await evrak_meta(r["firm_id"])})
        return {"items": out, "bekleyen": await db.main().domain_basvuru.count_documents({"durum": "inceleme"}), "turler": AD}

    @api_router.get("/admin/domain-basvuru/{fid}/evrak/{tur}/indir")
    async def sb_indir(fid: str, tur: str, _: dict = Depends(adm)):
        sahip()
        d = await db.main().domain_basvuru_evrak.find_one({"firm_id": fid, "tur": tur}, {"_id": 0})
        if not d:
            raise HTTPException(404, "Evrak bulunamadı")
        ad = re.sub(r"[^A-Za-z0-9._-]+", "_", "%s-%s" % (tur, d.get("dosya") or "evrak"))
        return Response(base64.b64decode(d["data"]), media_type=d.get("tip") or "application/octet-stream",
                        headers={"Content-Disposition": 'attachment; filename="%s"' % ad, "X-Content-Type-Options": "nosniff", "Cache-Control": "no-store"})

    @api_router.post("/admin/domain-basvuru/{fid}/onay")
    async def sb_onay(fid: str, payload: dict, me: dict = Depends(adm)):
        sahip()
        b = await db.main().domain_basvuru.find_one({"firm_id": fid}, {"_id": 0})
        if not b:
            raise HTTPException(404, "Başvuru bulunamadı")
        if b.get("durum") != "inceleme":
            raise HTTPException(409, "Yalnızca incelemedeki başvuru onaylanır")
        evr = await db.main().domain_basvuru_evrak.find({"firm_id": fid}, {"_id": 0}).to_list(10)
        var = {e["tur"]: e for e in evr}
        eksik = [AD[k] for k in KANIT if k not in var]
        if eksik:
            raise HTTPException(409, "Eksik evrak: " + ", ".join(eksik))
        simdi = _now()
        if not b.get("evrak_aktarildi"):
            # Onaylanan evraklar firmanın "Evraklar" bölümüne (sahip panelindeki firma kartı) kendiliğinden düşer.
            for k in KANIT:
                e = var[k]
                await db.main().firm_docs.insert_one({
                    "id": uuid.uuid4().hex[:14], "firm_id": fid, "tur": k, "ad": "%s — alan adı başvurusu (%s)" % (AD[k], b.get("alan_adi", "")),
                    "not": "Alan adı başvurusu %s onayıyla otomatik eklendi. Faaliyet: %s" % (b.get("sozlesme_no", ""), b.get("faaliyet", "")),
                    "dosya": e.get("dosya", "evrak"), "tip": e.get("tip", ""), "boyut": e.get("boyut", 0), "data": e["data"], "at": simdi, "by": me.get("email", "")})
        await db.main().domain_basvuru.update_one({"firm_id": fid}, {"$set": {"durum": "onay", "karar_at": simdi, "karar_by": me.get("email", ""), "red_nedeni": "", "evrak_aktarildi": True},
                                                                      "$push": {"log": {"at": simdi, "olay": "onaylandi", "by": me.get("email", "")}}})
        return {"ok": True}

    @api_router.post("/admin/domain-basvuru/{fid}/red")
    async def sb_red(fid: str, payload: dict, me: dict = Depends(adm)):
        sahip()
        neden = _t(payload.get("neden"), 500)
        if len(neden) < 5:
            raise HTTPException(422, "Firmaya gösterilecek red nedenini yazın")
        b = await db.main().domain_basvuru.find_one({"firm_id": fid}, {"_id": 0})
        if not b:
            raise HTTPException(404, "Başvuru bulunamadı")
        if b.get("durum") != "inceleme":
            raise HTTPException(409, "Yalnızca incelemedeki başvuru reddedilir")
        await db.main().domain_basvuru.update_one({"firm_id": fid}, {"$set": {"durum": "red", "red_nedeni": neden, "karar_at": _now(), "karar_by": me.get("email", "")},
                                                                      "$push": {"log": {"at": _now(), "olay": "reddedildi", "by": me.get("email", ""), "neden": neden}}})
        return {"ok": True}

    @api_router.get("/admin/firms/{fid}/taahhutname.pdf")
    async def sb_pdf(fid: str, _: dict = Depends(adm)):
        """Sahip, firma adına boş/dolu taahhütname PDF'i alır (telefonda anlaşılan müşteriye göndermek için)."""
        sahip()
        f = await db.main().firms.find_one({"id": fid}, {"_id": 0})
        if not f:
            raise HTTPException(404, "Firma bulunamadı")
        b = await db.main().domain_basvuru.find_one({"firm_id": fid}, {"_id": 0}) or {}
        no = b.get("sozlesme_no") or no_uret(f)
        return Response(pdf_olustur(musteri_bilgisi(f), await satis_ayari(), b, no), media_type="application/pdf",
                        headers={"Content-Disposition": 'attachment; filename="Taahhutname-%s.pdf"' % no})
