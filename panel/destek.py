# -*- coding: utf-8 -*-
"""Destek talepleri: işletmeden OnlineKaydet'e açılan kayıtlar.

Telefonla destek, yazıya dökülmediği için iki kez anlatılır. Burada her talep
numaralı, ekran görüntülü ve zaman damgalı tutuluyor; hangi ekranda olduğu
kayıttan belli oluyor, aynı soru ikinci kez sorulduğunda geçmişi açılıyor.

Durum akışı zorlanır: kapanmış talep yeniden açılmaz, yerine yeni talep açılır
ve eskisine bağlanır — böylece "şu talebi tekrar açtım" karmaşası olmaz.
"""
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException
from pymongo import ReturnDocument

import tenant

try:
    from zoneinfo import ZoneInfo
    TR = ZoneInfo("Europe/Istanbul")
except Exception:                                                  # noqa: BLE001
    TR = timezone(timedelta(hours=3))

KONULAR = [("hata", "Bir şey çalışmıyor"), ("soru", "Nasıl yapılır?"),
           ("entegrasyon", "Entegrasyon / bağlantı"), ("fatura", "Abonelik ve fatura"),
           ("istek", "Yeni özellik isteği"), ("diger", "Diğer")]
ONCELIK = [("normal", "Normal"), ("yuksek", "İşim duruyor")]
DURUM = {"acik": "Açık", "yanit": "Yanıtlandı", "bekliyor": "Sizden yanıt bekliyor",
         "kapandi": "Kapandı"}
EKRANLAR = ["Bugün", "Takvim", "Randevular", "Müşteriler", "Kasa", "Ürünler", "Siparişler",
            "Kampanyalar", "İçerikler", "Bildirimler", "Entegrasyonlar", "Ekip", "Raporlar",
            "Web Sitem", "Ayarlar", "Site (müşteri tarafı)"]


def _now():
    return datetime.now(TR).replace(tzinfo=None).isoformat(timespec="seconds")


def _t(v, n):
    return " ".join(str(v or "").split())[:n]


def _long(v, n):
    return str(v or "").replace("\r", "")[:n].strip()


def dosyalar(v):
    """Ekler yalnız kendi yükleme ucumuzdan gelebilir; dışarıdan bağlantı kabul edilmez."""
    out = []
    for f in (v or [])[:8]:
        u = _t((f or {}).get("url") if isinstance(f, dict) else f, 400)
        if u.startswith("/api/files/") or u.startswith("/uploads/"):
            out.append({"url": u, "name": _t((f or {}).get("name") if isinstance(f, dict) else "", 120)})
    return out


def view(t):
    t = dict(t)
    t["state_name"] = DURUM.get(t.get("state"), t.get("state", ""))
    t["n_mesaj"] = len(t.get("messages") or [])
    son = (t.get("messages") or [{}])[-1]
    t["last_by"] = son.get("by", "")
    t["last_at"] = son.get("at", t.get("at", ""))
    return t


def _puan(v):
    try:
        return max(min(int(float(v or 0)), 5), 0)
    except (TypeError, ValueError):
        return 0


def register(api_router, db, deps):
    adm = deps["require_admin"]

    def need_main():
        if tenant.current():
            raise HTTPException(403, "Bu işlem yalnız ana yönetim içindir")

    async def firma():
        """İsteği yapan firmanın ana veritabanındaki kaydı (ad ve id)."""
        d = tenant.current()
        if not d:
            return {}
        return await db.main().firms.find_one({"db": d}, {"_id": 0, "id": 1, "name": 1, "db": 1, "phone": 1}) or {}

    async def sayac(anahtar):
        r = await db.app_settings.find_one_and_update({"_id": anahtar}, {"$inc": {"n": 1}}, upsert=True,
                                                     return_document=ReturnDocument.AFTER)
        return int((r or {}).get("n") or 1)

    async def dizin(t, f, olay="", okundu=None):
        """Sahip panelinin tüm firmaların taleplerini tek listede görmesi için ana veritabanındaki özet satır.
        Firmadan gelen her hareket (olay) talebi sahip için yeniden "okunmamış" yapar; menüdeki rozet buna göre sayar."""
        if not f.get("id"):
            return
        v = view(t)
        st = {"firm_id": f["id"], "firm_name": f.get("name", ""), "tid": t["id"], "no": t.get("no", ""),
              "subject": t.get("subject", ""), "category": t.get("category", ""), "priority": t.get("priority", ""),
              "state": t.get("state", ""), "at": t.get("at", ""), "last_at": v.get("last_at", ""),
              "last_by": v.get("last_by", ""), "n_mesaj": v.get("n_mesaj", 0), "screen": t.get("screen", "")}
        if okundu is not None:
            st["sahip_okundu"] = bool(okundu)
        elif olay:
            st["sahip_okundu"] = False
        try:
            await db.main().support_tickets.update_one({"firm_id": f["id"], "tid": t["id"]}, {"$set": st}, upsert=True)
        except Exception:                                          # noqa: BLE001
            pass
        if olay:
            metin = "%s: %s · %s (%s)" % (olay, f.get("name", ""), t.get("subject", ""), t.get("no", ""))
            try:
                import notify
                await notify.notify_owner_t(db.main(), metin, "destek")
            except Exception:                                      # noqa: BLE001
                pass
            try:
                import baglanti
                await baglanti.bildir(db.main(), "destek", metin, {"firma": f.get("name", ""), "no": t.get("no", ""), "konu": t.get("subject", "")})
            except Exception:                                      # noqa: BLE001
                pass

    async def yedekler():
        """Firmanın kaydına yazılamayıp ana veritabanına yedeklenen talepleri (varsa) firmanın kendi listesine katar."""
        try:
            f = await firma()
            fid = f.get("id") or tenant.current() or "ana"
            out = [y["ticket"] async for y in db.main().support_tickets.find({"firm_id": fid, "yedek": True}, {"_id": 0, "ticket": 1})
                   if y.get("ticket")]
            out += [y["ticket"] async for y in db.main().app_settings.find({"firm_id": fid, "yedek": True}, {"_id": 0, "ticket": 1})
                    if y.get("ticket")]
            return out
        except Exception:                                          # noqa: BLE001
            return []

    async def yedek_yaz(t, okundu=None):
        """Yedekte duran (firmanın kaydına yazılamamış) talebi yerinde günceller; özet alanlar da tazelenir."""
        v = view(t)
        st = {"ticket": t, "state": t.get("state", ""), "last_at": v.get("last_at", ""), "last_by": v.get("last_by", ""),
              "n_mesaj": v.get("n_mesaj", 0)}
        if okundu is not None:
            st["sahip_okundu"] = bool(okundu)
        n = 0
        for col in (db.main().support_tickets, db.main().app_settings):
            try:
                r = await col.update_one({"tid": t["id"], "yedek": True}, {"$set": st})
                n += r.matched_count
            except Exception:                                      # noqa: BLE001
                pass
        return n

    async def yedek_bul(tid):
        return next((y for y in await yedekler() if y.get("id") == _t(tid, 24)), None)

    @api_router.get("/yp/destek")
    async def liste(state: str = "", q: str = "", _: dict = Depends(adm)):
        rows = await db.yp_tickets.find({}, {"_id": 0}).to_list(2000)
        ydk = await yedekler()
        if ydk:
            var = {r.get("id") for r in rows}
            rows += [y for y in ydk if y.get("id") not in var]
        qq = _t(q, 60).lower()
        if qq:
            rows = [r for r in rows if qq in (r.get("subject", "") + " " + r.get("no", "")).lower()]
        if state == "acik":
            rows = [r for r in rows if r.get("state") != "kapandi"]
        elif state in DURUM:
            rows = [r for r in rows if r.get("state") == state]
        rows.sort(key=lambda r: r.get("last_at") or r.get("at") or "", reverse=True)
        allr = await db.yp_tickets.find({}, {"_id": 0, "state": 1}).to_list(2000) + [{"state": y.get("state")} for y in ydk]
        return {"items": [view(r) for r in rows],
                "counts": dict({k: len([x for x in allr if x.get("state") == k]) for k in DURUM},
                               hepsi=len(allr), acik=len([x for x in allr if x.get("state") != "kapandi"])),
                "konular": [{"id": k, "name": n} for k, n in KONULAR],
                "oncelik": [{"id": k, "name": n} for k, n in ONCELIK],
                "ekranlar": list(EKRANLAR), "states": [{"id": k, "name": v} for k, v in DURUM.items()]}

    @api_router.get("/yp/destek/{tid}")
    async def tek(tid: str, _: dict = Depends(adm)):
        t = await db.yp_tickets.find_one({"id": _t(tid, 24)}, {"_id": 0})
        if not t:
            t = next((y for y in await yedekler() if y.get("id") == _t(tid, 24)), None)
        if not t:
            raise HTTPException(404, "Talep bulunamadı")
        return {"item": view(t)}

    @api_router.post("/yp/destek")
    async def ac(payload: dict, user: dict = Depends(adm)):
        konu = _t(payload.get("subject"), 140)
        if len(konu) < 5:
            raise HTTPException(422, "Konuyu birkaç kelimeyle yazın")
        body = _long(payload.get("body"), 6000)
        if len(body) < 10:
            raise HTTPException(422, "Sorunu biraz daha anlatın; ne yaptınız, ne bekliyordunuz?")
        kat = _t(payload.get("category"), 20)
        if kat not in dict(KONULAR):
            raise HTTPException(422, "Konu başlığı seçin")
        onc = _t(payload.get("priority"), 20) or "normal"
        if onc not in dict(ONCELIK):
            raise HTTPException(422, "Öncelik geçersiz")
        try:
            n = await sayac("destek_sayac") - 1
            var = await db.yp_tickets.count_documents({})
            if n < var:                                            # eski kayıtlarla çakışmasın
                n = var
                await db.app_settings.update_one({"_id": "destek_sayac"}, {"$set": {"n": n + 1}}, upsert=True)
        except Exception:                                          # noqa: BLE001
            n = int(datetime.now(TR).strftime("%m%d%H%M")) % 10000  # sayaç yazılamasa da talep numarasız kalmasın
        ek = dosyalar(payload.get("files"))
        t = {"id": uuid.uuid4().hex[:12], "no": "DT-%s-%04d" % (_now()[:4], n + 1),
             "subject": konu, "category": kat, "priority": onc,
             "screen": _t(payload.get("screen"), 60), "state": "acik",
             "at": _now(), "last_at": _now(), "by": user.get("email") or "panel",
             "parent": _t(payload.get("parent"), 24),
             "messages": [{"at": _now(), "by": "isletme", "text": body, "files": ek}]}
        try:
            await db.yp_tickets.insert_one(dict(t))
        except Exception as e:                                     # noqa: BLE001
            # Talep firmanın kaydına yazılamadıysa ana veritabanına tam haliyle yedeklenir; OnlineKaydet destek listesinde görünür.
            f = {}
            try:
                f = await firma()
            except Exception:                                      # noqa: BLE001
                f = {}
            fid = f.get("id") or tenant.current() or "ana"
            ozet = dict({k: t.get(k, "") for k in ("no", "subject", "category", "priority", "state", "at", "last_at", "screen")},
                        firm_id=fid, firm_name=f.get("name", ""), tid=t["id"], last_by="isletme", n_mesaj=1, yedek=True, ticket=t,
                        yazilamadi="%s: %s" % (type(e).__name__, str(e)[:200]))
            try:
                await db.main().support_tickets.update_one({"firm_id": fid, "tid": t["id"]}, {"$set": ozet}, upsert=True)
            except Exception:                                      # noqa: BLE001
                # Yeni koleksiyon açılamıyorsa (veritabanı koleksiyon sınırı) her kurulumda var olan ayar koleksiyonuna yazılır.
                await db.main().app_settings.update_one({"_id": "destek_yedek_%s" % t["id"]}, {"$set": ozet}, upsert=True)
            try:
                import notify
                await notify.notify_owner_t(db.main(), "Destek talebi firmanın kaydına yazılamadı, yedeğe alındı: %s · %s (%s) — %s"
                                            % (f.get("name", ""), konu, t["no"], type(e).__name__), "destek")
            except Exception:                                      # noqa: BLE001
                pass
            return {"ok": True, "item": view(t), "yedek": True}
        try:
            await dizin(t, await firma(), "Yeni destek talebi" + (" (işim duruyor)" if onc == "yuksek" else ""))
        except Exception:                                          # noqa: BLE001
            pass
        return {"ok": True, "item": view(t)}

    @api_router.post("/yp/destek/{tid}/mesaj")
    async def mesaj(tid: str, payload: dict, _: dict = Depends(adm)):
        t = await db.yp_tickets.find_one({"id": _t(tid, 24)}, {"_id": 0})
        ydk = None if t else await yedek_bul(tid)
        if not t and not ydk:
            raise HTTPException(404, "Talep bulunamadı")
        if ydk:
            if ydk.get("state") == "kapandi":
                raise HTTPException(422, "Bu talep kapandı. Aynı konu sürüyorsa yeni talep açın, eskisine bağlanır.")
            text = _long(payload.get("text"), 6000)
            ek = dosyalar(payload.get("files"))
            if not text and not ek:
                raise HTTPException(422, "Mesaj yazın ya da ekran görüntüsü ekleyin")
            yeni = dict(ydk, messages=list(ydk.get("messages") or []) + [{"at": _now(), "by": "isletme", "text": text, "files": ek}],
                        state="acik", last_at=_now())
            await yedek_yaz(yeni, okundu=False)
            try:
                import notify
                f = await firma()
                await notify.notify_owner_t(db.main(), "Destek talebine yanıt: %s · %s (%s)" % (f.get("name", ""), yeni.get("subject", ""), yeni.get("no", "")), "destek")
            except Exception:                                      # noqa: BLE001
                pass
            return {"ok": True, "item": view(yeni)}
        if t.get("state") == "kapandi":
            raise HTTPException(422, "Bu talep kapandı. Aynı konu sürüyorsa yeni talep açın, eskisine bağlanır.")
        text = _long(payload.get("text"), 6000)
        ek = dosyalar(payload.get("files"))
        if not text and not ek:
            raise HTTPException(422, "Mesaj yazın ya da ekran görüntüsü ekleyin")
        m = {"at": _now(), "by": "isletme", "text": text, "files": ek}
        await db.yp_tickets.update_one({"id": t["id"]}, {"$push": {"messages": m},
                                                         "$set": {"state": "acik", "last_at": _now()}})
        yeni = await db.yp_tickets.find_one({"id": t["id"]}, {"_id": 0})
        await dizin(yeni, await firma(), "Destek talebine yanıt")
        return {"ok": True, "item": view(yeni)}

    @api_router.post("/yp/destek/{tid}/kapat")
    async def kapat(tid: str, payload: dict, _: dict = Depends(adm)):
        t = await db.yp_tickets.find_one({"id": _t(tid, 24)}, {"_id": 0})
        if not t:
            ydk = await yedek_bul(tid)
            if not ydk:
                raise HTTPException(404, "Talep bulunamadı")
            if ydk.get("state") != "kapandi":
                ydk = dict(ydk, state="kapandi", closed_at=_now(), last_at=_now(), rating=_puan(payload.get("rating")))
                await yedek_yaz(ydk)
            return {"ok": True, "item": view(ydk)}
        if t.get("state") == "kapandi":
            return {"ok": True, "item": view(t)}
        st = {"state": "kapandi", "closed_at": _now(), "last_at": _now(), "rating": _puan(payload.get("rating"))}
        await db.yp_tickets.update_one({"id": t["id"]}, {"$set": st})
        await dizin(dict(t, **st), await firma())
        return {"ok": True, "item": view(dict(t, **st))}

    # ------------------------------------------------------------------ sahip (OnlineKaydet) tarafı
    async def firma_db(fid):
        """Talebin firması ve veritabanı. Kimlik ya da (yedek kayıtlardaki gibi) veritabanı adıyla bulunur.
        Firma kaydı bulunamazsa yalnız yedekteki talep açılabilir; veritabanı None döner."""
        fid = _t(fid, 80)
        f = await db.main().firms.find_one({"$or": [{"id": fid}, {"db": fid}]}, {"_id": 0, "id": 1, "name": 1, "db": 1})
        if not f and "_f_" in fid:
            f = await db.main().firms.find_one({"id": fid.rsplit("_f_", 1)[1]}, {"_id": 0, "id": 1, "name": 1, "db": 1})
        if f and f.get("db"):
            try:
                return f, db.firm(f["db"])
            except ValueError:
                return f, None
        if fid in ("", "ana"):
            return {"id": "ana", "name": "OnlineKaydet (ana hesap)", "db": ""}, db.main()
        return (f or {"id": fid, "name": fid, "db": ""}), None

    async def bul(fid, tid):
        """(firma, firma_db, talep, yedek_mi). Talep firmanın kaydında yoksa ana veritabanındaki yedekten gelir."""
        tid = _t(tid, 24)
        f, fdb = await firma_db(fid)
        if fdb is not None:
            try:
                t = await fdb.yp_tickets.find_one({"id": tid}, {"_id": 0})
            except Exception:                                      # noqa: BLE001
                t = None
            if t:
                return f, fdb, t, False
        ids = list({_t(fid, 80), f.get("id") or "", f.get("db") or ""} - {""})
        for col in (db.main().support_tickets, db.main().app_settings):
            try:
                y = await col.find_one({"tid": tid, "yedek": True, "firm_id": {"$in": ids}}, {"_id": 0})
            except Exception:                                      # noqa: BLE001
                y = None
            if y and y.get("ticket"):
                return dict(f, name=f.get("name") or y.get("firm_name") or ""), fdb, y["ticket"], True
        raise HTTPException(404, "Talep bulunamadı. Liste yenilendi; talep silinmiş ya da taşınmış olabilir.")

    async def okundu_isaretle(fid, tid):
        for col in (db.main().support_tickets, db.main().app_settings):
            try:
                await col.update_many({"tid": _t(tid, 24), "firm_id": _t(fid, 80)}, {"$set": {"sahip_okundu": True}})
            except Exception:                                      # noqa: BLE001
                pass

    async def dosya_paylas(kaynak, hedef, ekler):
        """Ek dosyanın kaydını diğer tarafın veritabanına da yazar; böylece hem firma hem OnlineKaydet aynı görseli açabilir."""
        if kaynak is None or hedef is None:
            return
        for e in ekler or []:
            try:
                u = str((e or {}).get("url") or "")
                if not u.startswith("/api/files/"):
                    continue
                yol = u[len("/api/files/"):]
                if await hedef.files.find_one({"storage_path": yol}, {"_id": 1}):
                    continue
                rec = await kaynak.files.find_one({"storage_path": yol, "is_deleted": False}, {"_id": 0})
                if rec:
                    await hedef.files.insert_one(dict(rec, paylasim="destek"))
            except Exception:                                      # noqa: BLE001
                continue                                           # görsel paylaşılamasa da talep açılır

    @api_router.get("/admin/destek")
    async def sahip_liste(state: str = "", q: str = "", _: dict = Depends(adm)):
        need_main()
        rows = await db.main().support_tickets.find({}, {"_id": 0, "ticket": 0}).to_list(5000)
        rows += await db.main().app_settings.find({"yedek": True, "tid": {"$exists": True}}, {"_id": 0, "ticket": 0}).to_list(500)
        allr = list(rows)
        qq = _t(q, 60).lower()
        if qq:
            rows = [r for r in rows if qq in ("%s %s %s" % (r.get("subject", ""), r.get("no", ""), r.get("firm_name", ""))).lower()]
        if state == "acik":
            rows = [r for r in rows if r.get("state") != "kapandi"]
        elif state in DURUM:
            rows = [r for r in rows if r.get("state") == state]
        for r in rows:
            r["state_name"] = DURUM.get(r.get("state"), r.get("state", ""))
            r["bekleyen"] = r.get("state") == "acik"                 # son söz firmada, yanıt bizden bekleniyor
            r["okunmadi"] = r["bekleyen"] and not r.get("sahip_okundu")
        rows.sort(key=lambda r: r.get("last_at") or "", reverse=True)
        rows.sort(key=lambda r: (0 if r["bekleyen"] and r.get("priority") == "yuksek" else 1 if r["bekleyen"] else 2))
        return {"items": rows[:1000],
                "counts": dict({k: len([x for x in allr if x.get("state") == k]) for k in DURUM},
                               hepsi=len(allr), acik=len([x for x in allr if x.get("state") != "kapandi"])),
                "konular": [{"id": k, "name": n} for k, n in KONULAR], "states": [{"id": k, "name": v} for k, v in DURUM.items()]}

    @api_router.get("/admin/destek/{fid}/{tid}")
    async def sahip_tek(fid: str, tid: str, _: dict = Depends(adm)):
        need_main()
        f, fdb, t, yedek = await bul(fid, tid)
        for m in t.get("messages") or []:
            if m.get("by") != "destek":
                await dosya_paylas(fdb, db.main(), m.get("files"))
        await okundu_isaretle(fid, tid)
        out = {"item": view(t), "firm": {"id": f.get("id", ""), "name": f.get("name", "")}}
        if yedek:
            out["yedek"] = True
        return out

    @api_router.post("/admin/destek/{fid}/{tid}/yanit")
    async def sahip_yanit(fid: str, tid: str, payload: dict, user: dict = Depends(adm)):
        need_main()
        f, fdb, t, yedek = await bul(fid, tid)
        if t.get("state") == "kapandi":
            raise HTTPException(422, "Bu talep kapandı")
        text = _long(payload.get("text"), 6000)
        ek = dosyalar(payload.get("files"))
        if not text and not ek:
            raise HTTPException(422, "Yanıt yazın")
        durum = "bekliyor" if payload.get("bekle") else "yanit"
        m = {"at": _now(), "by": "destek", "text": text, "files": ek, "kim": _t(user.get("name") or user.get("email"), 60)}
        if yedek:
            yeni = dict(t, messages=list(t.get("messages") or []) + [m], state=durum, last_at=_now())
            await yedek_yaz(yeni, okundu=True)
        else:
            await dosya_paylas(db.main(), fdb, ek)
            await fdb.yp_tickets.update_one({"id": t["id"]}, {"$push": {"messages": m}, "$set": {"state": durum, "last_at": _now()}})
            yeni = await fdb.yp_tickets.find_one({"id": t["id"]}, {"_id": 0})
            await dizin(yeni, f, okundu=True)
        if fdb is not None:
            try:                                                   # firmanın panelinde bildirim
                import notify
                await notify.push_admins_t(fdb, "Destek talebiniz yanıtlandı", "%s · %s" % (t.get("no", ""), t.get("subject", "")), "/salon#destek")
            except Exception:                                      # noqa: BLE001
                pass
        return {"ok": True, "item": view(yeni)}

    @api_router.post("/admin/destek/{fid}/{tid}/kapat")
    async def sahip_kapat(fid: str, tid: str, _: dict = Depends(adm)):
        need_main()
        f, fdb, t, yedek = await bul(fid, tid)
        st = {"state": "kapandi", "closed_at": _now(), "last_at": _now()}
        if yedek:
            await yedek_yaz(dict(t, **st), okundu=True)
        else:
            await fdb.yp_tickets.update_one({"id": t["id"]}, {"$set": st})
            await dizin(dict(t, **st), f, okundu=True)
        return {"ok": True}

    return api_router
