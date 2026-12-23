# -*- coding: utf-8 -*-
"""Ortak tablo: yeni firmaların bütün kayıtları tek MongoDB koleksiyonunda, firma ve tablo adıyla ayrılmış tutulur.

Neden: Atlas ücretsiz/Flex kümede toplam 500 koleksiyon sınırı var; firma başına ayrı veritabanı 9-14 (kullandıkça daha çok) koleksiyon
açtığı için sınır doluyor, yeni hesap açılamıyordu. Burada kaç firma olursa olsun yalnız BİR koleksiyon kullanılır.

Sarmalayıcı, uygulamanın kullandığı motor işlemlerini aynen sunar. Her kayıt şöyle saklanır:
    _id = {"f": firma, "c": tablo, "i": asıl _id},  _f = firma,  _c = tablo,  ...asıl alanlar
Her sorguya firma ve tablo koşulu BURADA eklenir; dışarıya _f/_c çıkmaz, _id asıl değerine çevrilir. Desteklenmeyen bir işlem
sessizce yanlış veriye gitmesin diye AttributeError verir."""
import asyncio

from bson import ObjectId

EK = "_o_f_"                     # ortak tablodaki firmanın sanal veritabanı adı: <ana>_o_f_<firma_id>
KOL = "kayit"
_INDEKS = set()


def ortak_mi(ad):
    return EK in str(ad or "")


def _fiziksel(client, ad):
    return client[str(ad).split(EK, 1)[0] + "_ortak"][KOL]


async def _indeks(kol):
    k = kol.full_name
    if k in _INDEKS:
        return
    _INDEKS.add(k)
    for ix in ([("_f", 1), ("_c", 1), ("id", 1)], [("_f", 1), ("_c", 1), ("created_at", -1)]):
        try:
            await kol.create_index(ix)
        except Exception:                                          # noqa: BLE001
            _INDEKS.discard(k)


class _Sonuc:
    """insert sonucu: asıl _id değerleriyle."""

    def __init__(self, ids):
        self.inserted_ids = ids
        self.inserted_id = ids[0] if ids else None
        self.acknowledged = True


class _Guncel:
    """update sonucu: upserted_id asıl _id'ye çevrilir."""

    def __init__(self, r):
        self.matched_count, self.modified_count, self.acknowledged = r.matched_count, r.modified_count, r.acknowledged
        u = r.upserted_id
        self.upserted_id = u["i"] if isinstance(u, dict) and "i" in u else u


class OrtakImlec:
    def __init__(self, cur, cev):
        self._cur, self._cev = cur, cev

    def _zincir(ad):                                               # noqa: N805
        def f(self, *a, **k):
            self._cur = getattr(self._cur, ad)(*a, **k)
            return self
        return f
    sort, skip, limit, batch_size, max_time_ms, allow_disk_use = map(_zincir, ("sort", "skip", "limit", "batch_size", "max_time_ms", "allow_disk_use"))

    async def to_list(self, length=None):
        return [self._cev(d) for d in await self._cur.to_list(length)]

    def __aiter__(self):
        return self

    async def __anext__(self):
        return self._cev(await self._cur.__anext__())

    async def close(self):
        await self._cur.close()


class OrtakKoleksiyon:
    def __init__(self, vt, ad):
        self._vt, self.name = vt, ad
        self._k = vt._k

    # ---- çeviri
    def _kid(self, i):
        return {"f": self._vt._f, "c": self.name, "i": i}

    def _kosul(self, q):
        """_id koşullarını ortak biçime çevirir ($and/$or/$nor içinde de)."""
        out = {}
        for k, v in (q or {}).items():
            if k == "_id":
                if isinstance(v, dict) and any(str(x).startswith("$") for x in v):
                    out["_id.i"] = v
                else:
                    out["_id"] = self._kid(v)
            elif k in ("$and", "$or", "$nor"):
                out[k] = [self._kosul(x) for x in v]
            elif k in ("_f", "_c") or k.startswith(("_id.", "$where")):
                raise ValueError("ortak tabloda bu koşul kullanılamaz: %s" % k)
            else:
                out[k] = v
        return out

    def _s(self, q):
        if q is not None and not isinstance(q, dict):              # find_one(kimlik) kısa yazımı
            q = {"_id": q}
        return {"_f": self._vt._f, "_c": self.name, **self._kosul(q)}

    def _yaz(self, d):
        if "_id" not in d:
            d["_id"] = ObjectId()                                  # pymongo gibi: verilen sözlüğe _id eklenir
        x = {k: v for k, v in d.items() if k not in ("_id", "_f", "_c")}
        return {"_id": self._kid(d["_id"]), "_f": self._vt._f, "_c": self.name, **x}

    @staticmethod
    def _cev(d):
        if isinstance(d, dict):
            d.pop("_f", None)
            d.pop("_c", None)
            i = d.get("_id")
            if isinstance(i, dict) and set(i) == {"f", "c", "i"}:
                d["_id"] = i["i"]
        return d

    def _gunc(self, s, u, upsert):
        if isinstance(u, list):
            if upsert:
                raise NotImplementedError("ortak tabloda boru hattı güncellemesiyle upsert yok")
            return u
        yeni, kid = {}, None
        for op, al in u.items():
            if isinstance(al, dict):
                if "_f" in al or "_c" in al:
                    raise ValueError("ortak tabloda firma/tablo alanı güncellenemez")
                if "_id" in al:
                    # MongoDB gibi: süzgeçtekiyle aynı _id'yi yazmak serbesttir, farklısı hatadır
                    kid = self._kid(al["_id"])
                    if op not in ("$set", "$setOnInsert") or (s.get("_id", kid) != kid) or ("_id" not in s and not upsert):
                        raise ValueError("ortak tabloda _id değiştirilemez")
                    al = {k: v for k, v in al.items() if k != "_id"}
                    if not al:
                        continue
            yeni[op] = al
        if upsert and "_id" not in s:
            yeni["$setOnInsert"] = {**yeni.get("$setOnInsert", {}), "_id": kid or self._kid(ObjectId())}
        elif not yeni:
            yeni = {"$set": {"_c": self.name}}                     # yalnız _id yazılmıştı: değişiklik yok
        return yeni

    # ---- okuma
    def find(self, filter=None, projection=None, *a, **k):         # noqa: A002
        return OrtakImlec(self._k.find(self._s(filter), projection, *a, **k), self._cev)

    async def find_one(self, filter=None, projection=None, *a, **k):   # noqa: A002
        return self._cev(await self._k.find_one(self._s(filter), projection, *a, **k))

    async def count_documents(self, filter=None, **k):             # noqa: A002
        return await self._k.count_documents(self._s(filter), **k)

    async def estimated_document_count(self, **k):
        return await self._k.count_documents(self._s({}))

    async def distinct(self, key, filter=None, **k):               # noqa: A002
        return await self._k.distinct("_id.i" if key == "_id" else key, self._s(filter), **k)

    def aggregate(self, boru, **k):
        for a in boru:
            if any(x in a for x in ("$lookup", "$unionWith", "$graphLookup", "$out", "$merge", "$geoNear", "$collStats", "$indexStats")):
                raise NotImplementedError("ortak tabloda desteklenmeyen aşama: %s" % list(a))
        on = [{"$match": {"_f": self._vt._f, "_c": self.name}}]
        kalan = list(boru)
        while kalan and "$match" in kalan[0]:                      # baştaki süzgeçler indeksten yararlansın
            on.append({"$match": self._kosul(kalan.pop(0)["$match"])})
        return OrtakImlec(self._k.aggregate(on + [{"$addFields": {"_id": "$_id.i"}}, {"$project": {"_f": 0, "_c": 0}}] + kalan, **k), lambda d: d)

    # ---- yazma
    async def insert_one(self, d, **k):
        await _indeks(self._k)
        await self._k.insert_one(self._yaz(d), **k)
        return _Sonuc([d["_id"]])

    async def insert_many(self, docs, **k):
        docs = list(docs)
        await _indeks(self._k)
        await self._k.insert_many([self._yaz(d) for d in docs], **k)
        return _Sonuc([d["_id"] for d in docs])

    async def update_one(self, filter, update, upsert=False, **k):     # noqa: A002
        s = self._s(filter)
        return _Guncel(await self._k.update_one(s, self._gunc(s, update, upsert), upsert=upsert, **k))

    async def update_many(self, filter, update, upsert=False, **k):    # noqa: A002
        s = self._s(filter)
        return _Guncel(await self._k.update_many(s, self._gunc(s, update, upsert), upsert=upsert, **k))

    async def delete_one(self, filter, **k):                       # noqa: A002
        return await self._k.delete_one(self._s(filter), **k)

    async def delete_many(self, filter, **k):                      # noqa: A002
        return await self._k.delete_many(self._s(filter), **k)

    async def find_one_and_update(self, filter, update, projection=None, sort=None, upsert=False, **k):   # noqa: A002
        s = self._s(filter)
        return self._cev(await self._k.find_one_and_update(s, self._gunc(s, update, upsert), projection=projection, sort=sort, upsert=upsert, **k))

    async def find_one_and_delete(self, filter, projection=None, sort=None, **k):   # noqa: A002
        return self._cev(await self._k.find_one_and_delete(self._s(filter), projection=projection, sort=sort, **k))

    async def drop(self):
        await self._k.delete_many({"_f": self._vt._f, "_c": self.name})

    async def create_index(self, *a, **k):
        return ""                                                  # firmaya özel indeks yok; ortak indeks _indeks() ile kurulur


class OrtakVeritabani:
    """Tek firmanın motor veritabanı gibi davranan görünümü."""

    def __init__(self, client, ad):
        self._istemci, self.name = client, ad
        self._f = str(ad).split(EK, 1)[1]
        if not self._f:
            raise ValueError("firma kimliği yok")
        self._k = _fiziksel(client, ad)

    def __getattr__(self, n):
        if n.startswith("_"):
            raise AttributeError(n)
        return OrtakKoleksiyon(self, n)

    def __getitem__(self, n):
        return OrtakKoleksiyon(self, n)

    async def list_collection_names(self, *a, **k):
        return sorted(await self._k.distinct("_c", {"_f": self._f}))

    async def drop_collection(self, n):
        await OrtakKoleksiyon(self, n).drop()

    async def command(self, *a, **k):
        return await self._istemci[self.name.split(EK, 1)[0]].command(*a, **k)


async def sil(client, ad):
    """Firmanın tüm verisini siler: ortak tabloda kayıtları, ayrı veritabanında veritabanını."""
    if ortak_mi(ad):
        f = str(ad).split(EK, 1)[1]
        if f:
            await _fiziksel(client, ad).delete_many({"_f": f})
    else:
        await client.drop_database(ad)
