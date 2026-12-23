"""Ortak tablo: yeni firmalar tek koleksiyonda, birbirinin verisini görmeden; motor davranışı ayrı veritabanıyla aynı."""
import sys, os, asyncio
sys.path.insert(0, os.path.dirname(__file__)); import boot
import mongomock_motor, tenant, ortak_db
async def main():
    cl = mongomock_motor.AsyncMongoMockClient(); T = tenant.TenantDB(cl, "ana")
    a, b = T.firm(T.firm_db_name("aaaaaaaaaaaa")), T.firm(T.firm_db_name("bbbbbbbbbbbb"))
    ayri = cl["ana_f_cccccccccccc"]
    async def senaryo(d):
        o = []
        await d.app_settings.update_one({"_id": "global"}, {"$set": {"x": 1, "y.z": 2}}, upsert=True)
        await d.app_settings.update_one({"_id": "global"}, {"$inc": {"x": 4}}, upsert=True)
        o.append(await d.app_settings.find_one({"_id": "global"})); o.append(await d.app_settings.find_one("global", {"_id": 0}))
        for m in (3, 7): await d.qr.update_one({"_id": "yp_qr"}, {"$set": {"_id": "yp_qr", "masa": m}}, upsert=True)
        await d.qr.update_one({"_id": "bos"}, {"$set": {"_id": "bos"}}, upsert=True); await d.qr.update_one({"_id": "bos"}, {"$set": {"_id": "bos"}}, upsert=True)
        o.append(await d.qr.find({}).sort("_id", 1).to_list(9))
        doc = {"id": "1", "s": "yeni", "t": 5}; r = await d.isler.insert_one(doc); assert doc["_id"] == r.inserted_id
        await d.isler.insert_many([{"_id": "k%d" % i, "id": str(i), "s": "yeni" if i % 2 else "bitti", "t": i} for i in range(2, 7)])
        o.append(await d.isler.find({"s": "yeni"}, {"_id": 0}).sort("t", -1).skip(1).limit(2).to_list(10))
        o.append([x["id"] async for x in d.isler.find({"$or": [{"_id": "k2"}, {"_id": {"$in": ["k3", "yok"]}}]}).sort([("t", 1)])])
        o.append([x["_id"] async for x in d.isler.find({"_id": {"$regex": "^k"}}, {"_id": 1}).sort("_id", -1)])
        o.append(sorted((x["_id"], x["n"]) for x in await d.isler.aggregate([{"$match": {"t": {"$gt": 1}}}, {"$group": {"_id": "$s", "n": {"$sum": 1}}}]).to_list(None)))
        o.append(await d.isler.aggregate([{"$match": {"_id": "k4"}}]).to_list(5))
        r = await d.isler.update_one({"id": "99"}, {"$set": {"s": "u"}, "$setOnInsert": {"q": 1}}, upsert=True); assert r.upserted_id is not None
        o.append(await d.isler.find_one({"id": "99"}, {"_id": 0}))
        from pymongo import ReturnDocument
        o.append(await d.sayac.find_one_and_update({"_id": "no"}, {"$inc": {"n": 1}}, upsert=True, return_document=ReturnDocument.AFTER))
        o.append(await d.isler.find_one_and_update({"id": "3"}, {"$set": {"s": "z"}}, projection={"_id": 0}, return_document=ReturnDocument.AFTER))
        o.append(sorted(await d.isler.distinct("s"))); o.append(await d.isler.count_documents({})); o.append(await d.isler.estimated_document_count())
        o.append((await d.isler.update_many({"s": "yeni"}, {"$set": {"w": 1}})).modified_count)
        await d.isler.delete_one({"id": "99"}); o.append((await d.isler.delete_one({"_id": "k2"})).deleted_count); o.append((await d.isler.delete_many({"s": "bitti"})).deleted_count)
        o.append(await d.isler.find_one({"id": "5", "$expr": {"$gt": ["$t", 4]}}, {"_id": 0})); o.append(sorted(await d.list_collection_names()))
        try: await d.isler.insert_one({"_id": "k5"}); o.append("çift")
        except Exception as e: o.append(type(e).__name__)
        return o
    x, y = await senaryo(a), await senaryo(ayri)
    for i, (p, q) in enumerate(zip(x, y)): assert p == q, (i, p, q)
    # yalıtım: b boş; aynı _id iki firmada ayrı durur; b'nin silmesi a'yı etkilemez
    assert await b.isler.count_documents({}) == 0 and await b.app_settings.find_one({"_id": "global"}) is None
    await b.app_settings.insert_one({"_id": "global", "x": 9}); await b.isler.insert_one({"id": "1"})
    n = await a.isler.count_documents({}); await b.isler.delete_many({}); assert await a.isler.count_documents({}) == n > 0
    for kotu in ({"_f": "aaaaaaaaaaaa"}, {"$or": [{"_f": "aaaaaaaaaaaa"}]}, {"_id.f": "a"}):
        try: await b.isler.find_one(kotu); assert 0, kotu
        except ValueError: pass
    try: await b.isler.update_one({"id": "1"}, {"$set": {"_f": "aaaaaaaaaaaa"}}); assert 0
    except ValueError: pass
    await b.isler.insert_one({"_f": "aaaaaaaaaaaa", "id": "sahte"}); assert await a.isler.find_one({"id": "sahte"}) is None
    try: b.isler.bilinmeyen_islem; assert 0
    except AttributeError: pass
    assert await cl["ana_ortak"].list_collection_names() == ["kayit"]
    await T.firma_sil("ana_o_f_bbbbbbbbbbbb"); assert await b.list_collection_names() == [] and await a.isler.count_documents({}) == n
    for ad in ("ana", "ana_ortak", ""):
        try: await T.firma_sil(ad); assert 0
        except ValueError: pass
asyncio.run(main()); print("GEÇTİ")
