"""Stok sayım oturumları: sistem stoğu dondurulur, sayım iki kişiyle doğrulanır, uyuşmazlık gerekçeyle çözülür,
kapanışta stok düzeltilir ve fark değeri (maliyet üzerinden) raporlanır. Her düzeltme stok hareketi olarak kaydedilir."""
import asyncio
import csv
import io
import uuid
from datetime import datetime, timezone

from fastapi import Depends, HTTPException
from fastapi.responses import Response

from stok_ek import _urun_bul, _stok_log

MAX_LINES = 10000


def _id():
    return uuid.uuid4().hex


def _now():
    return datetime.now(timezone.utc).isoformat()


def _i(v):
    try:
        return int(float(str(v).strip().replace(",", ".")))
    except (TypeError, ValueError):
        return None


def _f(v):
    try:
        return float(v or 0)
    except (TypeError, ValueError):
        return 0.0


def _totals(lines):
    eksik = fazla = eksik_deger = fazla_deger = 0.0
    adet_say = 0
    for ln in lines:
        if ln.get("nihai") is None:
            continue
        adet_say += 1
        fark = ln["nihai"] - ln.get("defter", ln["sistem"])
        deger = fark * _f(ln.get("maliyet"))
        if fark < 0:
            eksik += -fark; eksik_deger += -deger
        elif fark > 0:
            fazla += fark; fazla_deger += deger
    return {"sayilan_urun": adet_say, "eksik_adet": eksik, "fazla_adet": fazla,
            "eksik_deger": round(eksik_deger, 2), "fazla_deger": round(fazla_deger, 2), "net_deger": round(fazla_deger - eksik_deger, 2)}


def _durum(ln):
    s = ln["sayimlar"]
    if not s:
        return "bekliyor"
    if len(s) == 1:
        return "sayildi"
    if s[-1]["miktar"] == s[-2]["miktar"] and s[-1]["sayan"] != s[-2]["sayan"]:
        return "dogrulandi"
    return "uyusmazlik"


def register(api_router, db, deps):
    adm = Depends(deps["require_admin"])
    verify = deps.get("verify_password")

    async def _kilitli(oid):
        o = await db.stok_oturum.find_one({"id": oid}, {"_id": 0, "kilit": 1})
        return bool(o and o.get("kilit"))

    async def _acik():
        return await db.stok_oturum.find_one({"status": "acik"}, {"_id": 0})

    @api_router.post("/yp/stok/sayim-oturum")
    async def oturum_ac(payload: dict, user: dict = adm):
        if await _acik():
            raise HTTPException(409, "Açık bir sayım oturumu var. Önce onu tamamlayın veya iptal edin.")
        ad = str(payload.get("name") or "").strip()[:120] or "Stok sayımı " + datetime.now().strftime("%d.%m.%Y")
        prods = await db.yp_products.find({}, {"_id": 0, "id": 1, "name": 1, "sku": 1, "barcode": 1, "stock": 1, "cost": 1}).to_list(MAX_LINES + 1)
        if not prods:
            raise HTTPException(422, "Sayılacak ürün yok")
        if len(prods) > MAX_LINES:
            raise HTTPException(422, "Tek oturumda en fazla %d ürün sayılabilir; kategoriye göre bölün" % MAX_LINES)
        lines = [{"product": p["id"], "ad": p.get("name", ""), "kod": p.get("barcode") or p.get("sku") or "",
                  "sistem": _i(p.get("stock")) or 0, "maliyet": _f(p.get("cost")), "sayimlar": [], "nihai": None, "neden": "", "durum": "bekliyor"}
                 for p in prods]
        doc = {"id": _id(), "name": ad, "status": "acik", "created_at": _now(), "created_by": user.get("id"), "created_name": user.get("name") or user.get("email", ""),
               "closed_at": "", "closed_by": "", "lines": lines, "totals": _totals(lines)}
        await db.stok_oturum.insert_one(dict(doc))
        return {"id": doc["id"], "name": ad, "satir": len(lines)}

    @api_router.get("/yp/stok/sayim-oturum")
    async def oturum_liste(_: dict = adm):
        rows = await db.stok_oturum.find({}, {"_id": 0, "lines": 0}).sort("created_at", -1).to_list(100)
        return {"rows": rows}

    @api_router.get("/yp/stok/sayim-oturum/{oid}")
    async def oturum_detay(oid: str, _: dict = adm):
        o = await db.stok_oturum.find_one({"id": oid}, {"_id": 0})
        if not o:
            raise HTTPException(404, "Oturum bulunamadı")
        order = {"uyusmazlik": 0, "sayildi": 1, "bekliyor": 2, "dogrulandi": 3, "cozuldu": 4}
        o["lines"].sort(key=lambda ln: (order.get(ln.get("durum"), 9), ln.get("ad", "")))
        return o

    @api_router.post("/yp/stok/sayim-oturum/{oid}/say")
    async def oturum_say(oid: str, payload: dict, user: dict = adm):
        o = await db.stok_oturum.find_one({"id": oid}, {"_id": 0, "status": 1, "lines": 1})
        if not o or o.get("status") != "acik":
            raise HTTPException(409, "Oturum açık değil")
        sayan = str(payload.get("sayan") or user.get("name") or user.get("email") or "").strip()[:80]
        if not sayan:
            raise HTTPException(422, "Sayanın adını girin")
        if await _kilitli(oid):
            raise HTTPException(409, "Sayım kilitli. Devam etmek için yönetici şifresi gerekir.")
        items = payload.get("items") or []
        if not isinstance(items, list) or not items:
            raise HTTPException(422, "Sayılan satır yok")
        idx = {ln["product"]: i for i, ln in enumerate(o["lines"])}
        hatalar, kaydedilen = [], 0
        for it in items[:2000]:
            p = await _urun_bul(db, it.get("product") or it.get("barcode") or it.get("kod"))
            miktar = _i(it.get("miktar") if it.get("miktar") is not None else it.get("sayilan"))
            kod = str(it.get("product") or it.get("barcode") or it.get("kod") or "")
            if not p or p["id"] not in idx:
                hatalar.append({"kod": kod, "hata": "Ürün bu sayım oturumunda yok"}); continue
            if miktar is None or miktar < 0:
                hatalar.append({"kod": kod, "hata": "Geçersiz miktar"}); continue
            ln = o["lines"][idx[p["id"]]]
            if len(ln["sayimlar"]) == 1 and ln["sayimlar"][0]["sayan"] == sayan:
                hatalar.append({"kod": kod, "hata": "Doğrulama için farklı bir sayan gerekir"}); continue
            if ln["durum"] == "cozuldu":
                hatalar.append({"kod": kod, "hata": "Çözülmüş satır yeniden sayılamaz"}); continue
            ln["sayimlar"].append({"sayan": sayan, "miktar": miktar, "at": _now()})
            ln["sayim_zaman"] = ln["sayimlar"][-1]["at"]
            ln["durum"] = _durum(ln)
            ln["nihai"] = miktar if ln["durum"] == "dogrulandi" else None
            kaydedilen += 1
        await db.stok_oturum.update_one({"id": oid}, {"$set": {"lines": o["lines"], "totals": _totals(o["lines"])}})
        return {"kaydedilen": kaydedilen, "hatalar": hatalar[:200]}

    @api_router.post("/yp/stok/sayim-oturum/{oid}/coz")
    async def oturum_coz(oid: str, payload: dict, user: dict = adm):
        o = await db.stok_oturum.find_one({"id": oid}, {"_id": 0, "status": 1, "lines": 1})
        if not o or o.get("status") != "acik":
            raise HTTPException(409, "Oturum açık değil")
        neden = str(payload.get("neden") or "").strip()
        if not neden:
            raise HTTPException(422, "Uyuşmazlık çözümü için gerekçe zorunlu")
        nihai = _i(payload.get("nihai"))
        if nihai is None or nihai < 0:
            raise HTTPException(422, "Geçerli nihai miktar girin")
        p = await _urun_bul(db, payload.get("product"))
        ln = next((x for x in o["lines"] if p and x["product"] == p["id"]), None)
        if not ln:
            raise HTTPException(404, "Ürün bu oturumda yok")
        if ln["durum"] != "uyusmazlik":
            raise HTTPException(409, "Yalnızca uyuşmazlık durumundaki satır çözülebilir")
        ln.update({"nihai": nihai, "neden": neden, "durum": "cozuldu", "cozen": user.get("name") or user.get("email", ""), "cozum_at": _now()})
        await db.stok_oturum.update_one({"id": oid}, {"$set": {"lines": o["lines"], "totals": _totals(o["lines"])}})
        return {"ok": True}

    @api_router.post("/yp/stok/sayim-oturum/{oid}/tamamla")
    async def oturum_tamamla(oid: str, payload: dict = None, user: dict = adm):
        payload = payload or {}
        o = await db.stok_oturum.find_one({"id": oid}, {"_id": 0})
        if not o or o.get("status") != "acik":
            raise HTTPException(409, "Oturum açık değil")
        if payload.get("sadece_sayilanlar"):
            # kısmi sayım: hiç sayılmamış ürünler oturumdan çıkarılır, stokları değişmez
            o["lines"] = [ln for ln in o["lines"] if ln["sayimlar"]]
        bekleyen = [ln for ln in o["lines"] if ln["durum"] not in ("dogrulandi", "cozuldu")]
        if bekleyen:
            raise HTTPException(422, "%d satır henüz doğrulanmadı veya çözülmedi (ör. %s)" % (len(bekleyen), bekleyen[0].get("ad", "")))
        duzeltilen, satis_sirasinda = 0, 0
        basla = o.get("created_at") or ""
        sayilan_ids = [ln["product"] for ln in o["lines"] if ln["nihai"] is not None]
        hareketler = await db.yp_stock_log.find({"product": {"$in": sayilan_ids}, "source": {"$ne": "sayim"}},
                                                {"_id": 0, "product": 1, "delta": 1, "at": 1}).to_list(500000) if sayilan_ids else []
        for ln in o["lines"]:
            if ln["nihai"] is None:
                continue
            zaman = ln.get("sayim_zaman") or basla
            # sayım anındaki defter stoğu: açılış anlık görüntüsü + sayımdan önceki hareketler
            ln["defter"] = ln["sistem"] + sum(h["delta"] for h in hareketler if h["product"] == ln["product"] and basla < h.get("at", "") <= zaman)
            if any(h["product"] == ln["product"] and h.get("at", "") > zaman for h in hareketler):
                satis_sirasinda += 1   # sayım sonrasında yapılan satışlar korunur, yalnız sayım farkı uygulanır
            fark = ln["nihai"] - ln["defter"]
            if fark:
                p = await db.yp_products.find_one({"id": ln["product"]}, {"_id": 0, "stock": 1})
                if not p:
                    continue
                current = _i(p.get("stock")) or 0
                await db.yp_products.update_one({"id": ln["product"]}, {"$inc": {"stock": fark}})
                await _stok_log(db, ln["product"], fark, current, current + fark, "sayim", oid)
                duzeltilen += 1
        t = _totals(o["lines"])
        await db.stok_tarama.delete_many({"oid": oid})
        await db.stok_oturum.update_one({"id": oid}, {"$set": {"status": "tamamlandi", "closed_at": _now(), "closed_by": user.get("name") or user.get("email", ""), "totals": t, "lines": o["lines"], "kapsam": "kismi" if payload.get("sadece_sayilanlar") else "tam"}})
        return {"ok": True, "duzeltilen": duzeltilen, "totals": t, "satis_sirasinda": satis_sirasinda}

    @api_router.post("/yp/stok/sayim-oturum/{oid}/iptal")
    async def oturum_iptal(oid: str, _: dict = adm):
        r = await db.stok_oturum.update_one({"id": oid, "status": "acik"}, {"$set": {"status": "iptal", "closed_at": _now()}})
        if not r.matched_count:
            raise HTTPException(409, "Yalnızca açık oturum iptal edilebilir; stok değiştirilmez")
        await db.stok_tarama.delete_many({"oid": oid})
        return {"ok": True}

    # ---- barkod okutma: okutulanlar kişi ve ürün bazında biriken sayaçlara yazılır, toplu gönderilir
    @api_router.post("/yp/stok/sayim-oturum/{oid}/tara")
    async def oturum_tara(oid: str, payload: dict, user: dict = adm):
        o = await db.stok_oturum.find_one({"id": oid}, {"_id": 0, "status": 1, "kilit": 1, "lines": 1})
        if not o or o.get("status") != "acik":
            raise HTTPException(409, "Oturum açık değil")
        if o.get("kilit"):
            raise HTTPException(409, "Sayım kilitli. Devam etmek için yönetici şifresi gerekir.")
        kod = str(payload.get("barkod") or payload.get("kod") or "").strip()[:80]
        if not kod:
            raise HTTPException(422, "Barkod okutun")
        adet = _i(payload.get("adet"))
        adet = 1 if adet is None else adet                      # negatif değer: son okutmayı geri al
        if adet == 0:
            raise HTTPException(422, "Adet 0 olamaz")
        sayan = str(payload.get("sayan") or user.get("name") or user.get("email") or "").strip()[:80]
        if not sayan:
            raise HTTPException(422, "Sayanın adını girin")
        ln = next((x for x in o["lines"] if x.get("kod") == kod or x.get("product") == kod), None)
        if not ln:
            raise HTTPException(422, "Bu barkod sayımdaki ürünlerde yok: %s" % kod)
        key = {"oid": oid, "sayan": sayan, "product": ln["product"]}
        if adet < 0:
            cur = await db.stok_tarama.find_one(key, {"_id": 0, "adet": 1}) or {}
            adet = max(adet, -int(cur.get("adet") or 0))
            if adet == 0:
                raise HTTPException(422, "Geri alınacak okutma yok")
        await db.stok_tarama.update_one(key, {"$inc": {"adet": adet}, "$set": {"at": _now()}}, upsert=True)
        toplam = int((await db.stok_tarama.find_one(key, {"_id": 0, "adet": 1}) or {}).get("adet") or 0)
        return {"ok": True, "urun": ln.get("ad", ""), "product": ln["product"], "okunan": toplam, "sayan": sayan}

    @api_router.get("/yp/stok/sayim-oturum/{oid}/tara")
    async def oturum_tara_liste(oid: str, sayan: str = "", _: dict = adm):
        o = await db.stok_oturum.find_one({"id": oid}, {"_id": 0, "lines": 1, "kilit": 1, "status": 1})
        if not o:
            raise HTTPException(404, "Oturum bulunamadı")
        q = {"oid": oid}
        if sayan:
            q["sayan"] = sayan[:80]
        rows = await db.stok_tarama.find(q, {"_id": 0}).to_list(MAX_LINES * 5)
        ad = {ln["product"]: (ln.get("ad", ""), ln.get("kod", "")) for ln in o.get("lines") or []}
        out = [{"product": r["product"], "sayan": r["sayan"], "adet": r["adet"], "ad": ad.get(r["product"], ("", ""))[0],
                "kod": ad.get(r["product"], ("", ""))[1]} for r in rows if r.get("adet")]
        out.sort(key=lambda x: (x["sayan"], x["ad"]))
        return {"rows": out, "toplam": sum(x["adet"] for x in out), "kilit": bool(o.get("kilit")), "status": o.get("status")}

    @api_router.post("/yp/stok/sayim-oturum/{oid}/tara/gonder")
    async def oturum_tara_gonder(oid: str, payload: dict, user: dict = adm):
        if await _kilitli(oid):
            raise HTTPException(409, "Sayım kilitli. Devam etmek için yönetici şifresi gerekir.")
        sayan = str(payload.get("sayan") or user.get("name") or user.get("email") or "").strip()[:80]
        rows = await db.stok_tarama.find({"oid": oid, "sayan": sayan, "adet": {"$gt": 0}}, {"_id": 0}).to_list(MAX_LINES)
        if not rows:
            raise HTTPException(422, "Gönderilecek okutma yok")
        items = [{"product": r["product"], "miktar": int(r["adet"])} for r in rows]
        res = await oturum_say(oid, {"sayan": sayan, "items": items}, user)
        if res.get("kaydedilen") and not res.get("hatalar"):
            await db.stok_tarama.delete_many({"oid": oid, "sayan": sayan})
        return res

    @api_router.post("/yp/stok/sayim-oturum/{oid}/kilit")
    async def oturum_kilit(oid: str, _: dict = adm):
        r = await db.stok_oturum.update_one({"id": oid, "status": "acik"}, {"$set": {"kilit": True, "kilit_at": _now()}})
        if not r.matched_count:
            raise HTTPException(409, "Oturum açık değil")
        return {"ok": True, "kilit": True}

    @api_router.post("/yp/stok/sayim-oturum/{oid}/kilit/ac")
    async def oturum_kilit_ac(oid: str, payload: dict, user: dict = adm):
        sifre = str(payload.get("sifre") or "")
        if not sifre:
            raise HTTPException(422, "Yönetici şifresini girin")
        u = await db.users.find_one({"id": user.get("id")}, {"_id": 0, "password_hash": 1})
        ok = bool(u and verify and await asyncio.to_thread(verify, sifre, u.get("password_hash") or ""))
        if not ok:
            raise HTTPException(403, "Şifre hatalı")
        await db.stok_oturum.update_one({"id": oid, "status": "acik"}, {"$set": {"kilit": False}, "$unset": {"kilit_at": ""}})
        return {"ok": True, "kilit": False}

    @api_router.get("/yp/stok/sayim-oturum/{oid}/tutanak.csv")
    async def oturum_tutanak(oid: str, _: dict = adm):
        o = await db.stok_oturum.find_one({"id": oid}, {"_id": 0})
        if not o:
            raise HTTPException(404, "Oturum bulunamadı")
        buf = io.StringIO(); w = csv.writer(buf, delimiter=";")
        w.writerow(["Ürün", "Kod", "Sistem (donuk)", "Nihai", "Fark", "Maliyet", "Fark değeri", "Durum", "Sayımlar", "Çözüm gerekçesi"])
        for ln in o["lines"]:
            nihai = ln["nihai"]
            fark = (nihai - ln["sistem"]) if nihai is not None else ""
            deger = round(fark * _f(ln["maliyet"]), 2) if fark != "" else ""
            sayim = " | ".join("%s: %s" % (s["sayan"], s["miktar"]) for s in ln["sayimlar"])
            w.writerow([ln["ad"], ln["kod"], ln["sistem"], "" if nihai is None else nihai, fark, str(ln["maliyet"]).replace(".", ","),
                        str(deger).replace(".", ",") if deger != "" else "", ln["durum"], sayim, ln.get("neden", "")])
        return Response(buf.getvalue().encode("utf-8-sig"), media_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": 'attachment; filename="sayim-tutanak-%s.csv"' % oid[:8], "Cache-Control": "no-store"})
