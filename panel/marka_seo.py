# -*- coding: utf-8 -*-
"""Marka sayfaları (/magaza/marka/<adres>) ve SEO şablonları.

SEO şablonu: "{urun} | {kategori} | {firma}" gibi bir kalıp. Ürüne elle yazılmış başlık/açıklama varsa o kullanılır,
yoksa şablon, şablon da boşsa eski davranış (ad · firma) sürer. Değişkenler: {urun} {kategori} {marka} {model} {fiyat} {firma}.
Marka sayfasının içeriği (açıklama, logo, SEO) panelden düzenlenir; sayfa adresi markanın adından üretilir."""
import re
import time

from fastapi import Depends, HTTPException

TPL_KEYS = ("product_title", "product_desc", "category_title", "category_desc", "brand_title", "brand_desc")
TPL_DEFAULT = {
    "product_title": "{urun} | {kategori} | {firma}",
    "product_desc": "{urun} {marka} ürününü {firma} güvencesiyle inceleyin, fiyat ve stok bilgisini görün.",
    "category_title": "{kategori} Modelleri ve Fiyatları | {firma}",
    "category_desc": "{kategori} kategorisindeki ürünleri {firma} mağazasında inceleyin.",
    "brand_title": "{marka} Ürünleri | {firma}",
    "brand_desc": "{marka} markasının tüm ürünleri {firma} mağazasında. Güncel fiyat ve stok bilgisi.",
}
_TR = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")


def slugify(s, n=70):
    s = str(s or "").translate(_TR).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:n]


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def tl(v):
    try:
        n = float(v)
    except (TypeError, ValueError):
        return ""
    if n <= 0:
        return ""
    s = ("%.2f" % n).rstrip("0").rstrip(".")
    a, _, b = s.partition(".")
    a = "{:,}".format(int(a)).replace(",", ".")
    return a + ("," + b if b else "") + " TL"


def render(tpl, vars_, limit):
    """Şablondaki {değişken}leri doldurur. Değişken boşsa o parça ve yanındaki ayraç ('|', ' - ', ' · ') atılır:
    "{urun} | {kategori} | {firma}" + kategori boş → "Ürün | Firma"."""
    parts = re.split(r"(\s*\|\s*|\s+[-–—·]\s+)", str(tpl or ""))
    out, first = "", True
    for i in range(0, len(parts), 2):
        seg = parts[i]
        for k, v in vars_.items():
            seg = seg.replace("{" + k + "}", str(v or ""))
        seg = re.sub(r"\{[a-z_]+\}", "", seg)
        seg = re.sub(r"\s{2,}", " ", seg).strip(" ,:")
        if not seg:
            continue
        sep = parts[i - 1] if i > 0 else ""
        out += ("" if first else (sep if sep.strip() else " ")) + seg
        first = False
    return out[:limit].strip()


async def templates(db):
    d = await db.app_settings.find_one({"_id": "shop_seo_tpl"}, {"_id": 0}) or {}
    return {k: str(d.get(k, "") or "").strip()[:200] for k in TPL_KEYS}


async def firma_adi(db):
    g = await db.app_settings.find_one({"_id": "global"}, {"company_name": 1}) or {}
    n = (g.get("company_name") or "").strip()
    if n:
        return n
    s = await db.app_settings.find_one({"_id": "shop_settings"}, {"title": 1}) or {}
    return (s.get("title") or "").strip()


def urun_degiskenleri(p, firma):
    return {"urun": p.get("name", ""), "kategori": p.get("category", ""), "marka": p.get("brand", ""), "model": p.get("model", ""),
            "fiyat": tl(p.get("price")), "firma": firma}


def urun_seo(p, tpl, firma):
    """Elle yazılmış değer önce; yoksa şablon; yoksa boş (çağıran eski davranışa döner)."""
    v = urun_degiskenleri(p, firma)
    title = (p.get("seo_title") or "").strip() or (render(tpl["product_title"], v, 70) if tpl["product_title"] else "")
    desc = (p.get("seo_desc") or "").strip() or (render(tpl["product_desc"], v, 170) if tpl["product_desc"] else "")
    return title, desc


async def marka_listesi(db):
    """Aktif ürünlerden marka adı → {slug, name, count}; adres benzersizdir."""
    out, seen = {}, {}
    async for r in db.shop_products.find({"active": True}, {"_id": 0, "brand": 1}):
        b = (r.get("brand") or "").strip()
        if not b:
            continue
        s = slugify(b)
        if not s:
            continue
        if s in seen and seen[s] != b:
            s = s + "-" + str(len(out))
        seen.setdefault(s, b)
        o = out.setdefault(s, {"slug": s, "name": b, "count": 0})
        o["count"] += 1
    return out


async def liste_logosu(db, ad):
    """Panelin marka listesinde (Ürünler › Markalar) yüklenen logo; marka sayfasına logo konmadıysa bu kullanılır."""
    ad = str(ad or "").strip()
    if not ad:
        return ""
    b = await db.brands.find_one({"name": {"$regex": "^" + re.escape(ad) + "$", "$options": "i"}}, {"_id": 0, "logo_url": 1})
    return str((b or {}).get("logo_url") or "")


async def liste_logolari(db):
    """{marka adı (küçük harf): logo} — panelin marka listesinden."""
    out = {}
    async for b in db.brands.find({}, {"_id": 0, "name": 1, "logo_url": 1}):
        if b.get("name") and b.get("logo_url"):
            out[str(b["name"]).strip().lower()] = b["logo_url"]
    return out


async def marka_sayfasi(db, slug):
    """Herkese açık marka bilgisi (içerik + SEO). Bulunamazsa None."""
    m = (await marka_listesi(db)).get(slug)
    if not m:
        return None
    pg = await db.shop_brand_pages.find_one({"slug": slug}, {"_id": 0}) or {}
    if pg.get("hidden"):
        return None
    tpl, firma = await templates(db), await firma_adi(db)
    v = {"marka": m["name"], "firma": firma, "kategori": "", "urun": "", "model": "", "fiyat": ""}
    title = (pg.get("seo_title") or "").strip() or (render(tpl["brand_title"], v, 70) if tpl["brand_title"] else "")
    desc = (pg.get("seo_desc") or "").strip() or (render(tpl["brand_desc"], v, 170) if tpl["brand_desc"] else "")
    logo = pg.get("logo", "") or await liste_logosu(db, m["name"])
    return {"slug": slug, "name": m["name"], "count": m["count"], "desc": pg.get("desc", ""), "logo": logo,
            "seo_title": title or (m["name"] + " Ürünleri · " + firma).strip(" ·"), "seo_desc": desc or (pg.get("desc", "")[:160]),
            "noindex": bool(pg.get("noindex"))}


def register(api_router, db, deps):
    adm = deps["require_admin"]

    @api_router.get("/shop/seo-templates")
    async def seo_get(_: dict = Depends(adm)):
        return {"values": await templates(db), "defaults": TPL_DEFAULT,
                "vars": ["urun", "kategori", "marka", "model", "fiyat", "firma"], "firma": await firma_adi(db)}

    @api_router.put("/shop/seo-templates")
    async def seo_put(payload: dict, _: dict = Depends(adm)):
        v = {}
        for k in TPL_KEYS:
            t = str((payload.get("values") or payload).get(k, "") or "").strip()[:200]
            bad = [x for x in re.findall(r"\{([^{}]*)\}", t) if x not in ("urun", "kategori", "marka", "model", "fiyat", "firma")]
            if bad:
                raise HTTPException(422, "Bilinmeyen değişken: {" + bad[0] + "}. Kullanılabilir: {urun} {kategori} {marka} {model} {fiyat} {firma}")
            v[k] = t
        await db.app_settings.update_one({"_id": "shop_seo_tpl"}, {"$set": {**v, "updated_at": _now()}}, upsert=True)
        return {"values": v}

    @api_router.get("/shop/brand-pages")
    async def bp_list(_: dict = Depends(adm)):
        brands = await marka_listesi(db)
        pages = {p["slug"]: p async for p in db.shop_brand_pages.find({}, {"_id": 0})}
        rows = []
        for s, m in sorted(brands.items(), key=lambda x: x[1]["name"].lower()):
            p = pages.get(s, {})
            rows.append({"slug": s, "name": m["name"], "count": m["count"], "desc": p.get("desc", ""), "logo": p.get("logo", ""),
                         "seo_title": p.get("seo_title", ""), "seo_desc": p.get("seo_desc", ""), "noindex": bool(p.get("noindex")),
                         "hidden": bool(p.get("hidden"))})
        return rows

    @api_router.put("/shop/brand-pages/{slug}")
    async def bp_put(slug: str, payload: dict, _: dict = Depends(adm)):
        if slug not in await marka_listesi(db):
            raise HTTPException(404, "Marka bulunamadı")
        doc = {"desc": str(payload.get("desc", "") or "").strip()[:3000], "logo": str(payload.get("logo", "") or "").strip()[:500],
               "seo_title": str(payload.get("seo_title", "") or "").strip()[:70], "seo_desc": str(payload.get("seo_desc", "") or "").strip()[:170],
               "noindex": bool(payload.get("noindex")), "hidden": bool(payload.get("hidden")), "updated_at": _now()}
        if doc["logo"] and not re.match(r"^(https://|/)", doc["logo"]):
            raise HTTPException(422, "Logo adresi https:// ile başlamalı")
        await db.shop_brand_pages.update_one({"slug": slug}, {"$set": {"slug": slug, **doc}}, upsert=True)
        return {"ok": True, **doc, "slug": slug}

    @api_router.get("/public/shop/brands")
    async def pub_brands():
        brands = await marka_listesi(db)
        pages = {p["slug"]: p async for p in db.shop_brand_pages.find({}, {"_id": 0})}
        lg = await liste_logolari(db)
        return [{"slug": s, "name": m["name"], "count": m["count"], "logo": (pages.get(s) or {}).get("logo", "") or lg.get(m["name"].strip().lower(), "")}
                for s, m in sorted(brands.items(), key=lambda x: x[1]["name"].lower()) if not (pages.get(s) or {}).get("hidden")]

    @api_router.get("/public/shop/brands/{slug}")
    async def pub_brand(slug: str):
        r = await marka_sayfasi(db, slug)
        if not r:
            raise HTTPException(404, "Marka bulunamadı")
        return r


# ------------------------------------------------------------------ marka listesi (panel: Ürün ve stok › Markalar)
def _logo_ok(v):
    v = str(v or "").strip()[:500]
    if v and not re.match(r"^(https://|/)", v):
        raise HTTPException(422, "Logo adresi https:// ile başlamalı ya da logoyu yükleyin")
    return v


def _ad(v):
    return re.sub(r"\s+", " ", str(v or "")).strip()[:60]


def register_liste(api_router, db, deps):
    """Tek marka listesi: elle eklenen markalar (brands) + ürünlerde yazan markalar + marka sayfası bilgisi.
    Ad değişince ürünlerdeki marka da değişir; silmede ürünü olan marka başka markaya aktarılır ya da ürünlerden kaldırılır."""
    import uuid
    adm = deps["require_admin"]

    async def _yansit(ids):
        try:
            import urun_ayna
            for i in ids:
                await urun_ayna.ayna(db, i)
        except Exception:                                          # noqa: BLE001
            pass

    async def _urun_ad_degistir(eski, yeni):
        """Paneldeki ürünlerde marka adını değiştir (yeni boşsa kaldır) ve mağazaya yansıt."""
        ids = [p["id"] async for p in db.yp_products.find({"brand": eski}, {"_id": 0, "id": 1})]
        if ids:
            await db.yp_products.update_many({"brand": eski}, {"$set": {"brand": yeni, "updated_at": _now()}})
            await _yansit(ids)
        await db.shop_products.update_many({"brand": eski, "src.panel": {"$ne": True}}, {"$set": {"brand": yeni}})
        return len(ids)

    @api_router.get("/shop/brands-admin")
    async def bl_list(_: dict = Depends(adm)):
        say, canli = {}, {}
        async for p in db.yp_products.find({}, {"_id": 0, "brand": 1, "status": 1}):
            b = _ad(p.get("brand"))
            if b:
                say[b] = say.get(b, 0) + 1
        for m in (await marka_listesi(db)).values():
            canli[m["name"]] = m["count"]
            say.setdefault(m["name"], m["count"])
        pages = {p["slug"]: p async for p in db.shop_brand_pages.find({}, {"_id": 0})}
        rows, gor = [], set()
        async for b in db.brands.find({}, {"_id": 0}):
            ad = _ad(b.get("name"))
            if not ad or ad.lower() in gor:
                continue
            gor.add(ad.lower())
            n = next((v for k, v in say.items() if k.lower() == ad.lower()), 0)
            rows.append({"id": b.get("id", ""), "name": ad, "logo_list": b.get("logo_url", ""), "count": n,
                         "live": next((v for k, v in canli.items() if k.lower() == ad.lower()), 0)})
        for ad, n in say.items():
            if ad.lower() not in gor:
                gor.add(ad.lower())
                rows.append({"id": "", "name": ad, "logo_list": "", "count": n, "live": canli.get(ad, 0)})
        for r in rows:
            sl = slugify(r["name"])
            pg = pages.get(sl) or {}
            r.update({"slug": sl, "logo": pg.get("logo") or r["logo_list"], "desc": pg.get("desc", ""), "hidden": bool(pg.get("hidden")),
                      "noindex": bool(pg.get("noindex")), "seo_title": pg.get("seo_title", ""), "seo_desc": pg.get("seo_desc", "")})
        rows.sort(key=lambda r: r["name"].lower())
        return rows

    @api_router.post("/shop/brands-admin")
    async def bl_add(payload: dict, _: dict = Depends(adm)):
        ad = _ad(payload.get("name"))
        if len(ad) < 2:
            raise HTTPException(422, "Marka adını yazın")
        if await db.brands.find_one({"name": {"$regex": "^" + re.escape(ad) + "$", "$options": "i"}}, {"_id": 1}):
            raise HTTPException(409, "Bu marka listede zaten var")
        doc = {"id": str(uuid.uuid4()), "name": ad, "logo_url": _logo_ok(payload.get("logo")), "is_active": True, "created_at": _now()}
        await db.brands.insert_one(dict(doc))
        return doc

    @api_router.put("/shop/brands-admin")
    async def bl_put(payload: dict, _: dict = Depends(adm)):
        eski, yeni = _ad(payload.get("old_name")), _ad(payload.get("name"))
        if not eski:
            raise HTTPException(422, "Marka seçin")
        if len(yeni) < 2:
            raise HTTPException(422, "Marka adını yazın")
        logo = _logo_ok(payload.get("logo"))
        rx = {"$regex": "^" + re.escape(eski) + "$", "$options": "i"}
        if yeni.lower() != eski.lower() and await db.brands.find_one({"name": {"$regex": "^" + re.escape(yeni) + "$", "$options": "i"}}, {"_id": 1}):
            raise HTTPException(409, "Bu adda başka bir marka var. İkisini birleştirmek için eski markayı silip ürünlerini bu markaya aktarın.")
        b = await db.brands.find_one({"name": rx}, {"_id": 0, "id": 1})
        if b:
            await db.brands.update_one({"id": b["id"]}, {"$set": {"name": yeni, "logo_url": logo}})
        else:
            await db.brands.insert_one({"id": str(uuid.uuid4()), "name": yeni, "logo_url": logo, "is_active": True, "created_at": _now()})
        n = await _urun_ad_degistir(eski, yeni) if yeni != eski else 0
        s0, s1 = slugify(eski), slugify(yeni)
        pg = await db.shop_brand_pages.find_one({"slug": s0}, {"_id": 0}) or {}
        up = {k: pg.get(k) for k in ("desc", "seo_title", "seo_desc", "noindex") if k in pg}
        up.update({"slug": s1, "logo": logo, "hidden": bool(payload.get("hidden")), "updated_at": _now()})
        if "desc" in payload:
            up["desc"] = str(payload.get("desc") or "").strip()[:3000]
        if s0 != s1:
            await db.shop_brand_pages.delete_one({"slug": s0})
        await db.shop_brand_pages.update_one({"slug": s1}, {"$set": up}, upsert=True)
        return {"ok": True, "products": n, "slug": s1}

    @api_router.post("/shop/brands-admin/sil")
    async def bl_del(payload: dict, _: dict = Depends(adm)):
        ad = _ad(payload.get("name"))
        if not ad:
            raise HTTPException(422, "Marka seçin")
        hedef = _ad(payload.get("target"))
        n = await db.yp_products.count_documents({"brand": ad}) + await db.shop_products.count_documents({"brand": ad, "src.panel": {"$ne": True}})
        if n and not hedef and not payload.get("clear"):
            raise HTTPException(409, {"urunlu": n, "msg": "Bu markada %d ürün var. Ürünleri başka markaya aktarın ya da ürünlerden markayı kaldırın." % n})
        if hedef and hedef.lower() == ad.lower():
            raise HTTPException(422, "Hedef marka silinen markayla aynı olamaz")
        aktarilan = await _urun_ad_degistir(ad, hedef) if n else 0
        await db.brands.delete_many({"name": {"$regex": "^" + re.escape(ad) + "$", "$options": "i"}})
        if not hedef:
            await db.shop_brand_pages.delete_one({"slug": slugify(ad)})
        return {"ok": True, "aktarilan": aktarilan}
