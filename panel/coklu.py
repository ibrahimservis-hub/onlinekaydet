# -*- coding: utf-8 -*-
"""POST /api/coklu: panelin aynı anda istediği okumaları TEK istekte toplar.

Sunucu aynı anda gelen her istek için ayrı süreç açıyor; ekran 4-6 istek birden gönderince her biri yeni süreç açılışını bekliyordu.
Her alt istek uygulamanın kendi katmanlarından (yetki, firma yönlendirme, kısıtlar) aynen geçer; yalnız GET ve yalnız /api/ altı."""
import asyncio
import json
from urllib.parse import unquote

from fastapi import HTTPException, Request
from fastapi.responses import Response

EN_COK = 12
_GEC = {b"authorization", b"cookie", b"host", b"user-agent", b"x-forwarded-for", b"x-forwarded-proto", b"x-forwarded-host", b"x-real-ip",
        b"cf-connecting-ip", b"origin", b"referer", b"accept-language"}


def register(app, api_router):
    @api_router.post("/coklu")
    async def coklu(payload: dict, request: Request):
        yollar = payload.get("y")
        if not isinstance(yollar, list) or not 1 <= len(yollar) <= EN_COK or not all(isinstance(y, str) and y.startswith("/") and len(y) < 1500 for y in yollar):
            raise HTTPException(422, "Geçersiz istek listesi")
        basliklar = [(k, v) for k, v in request.scope["headers"] if k in _GEC]

        async def biri(y):
            yol, _, sorgu = y.partition("?")
            tam = "/api" + yol
            if ".." in unquote(yol) or yol.rstrip("/") == "/coklu":
                return {"s": 400, "b": {"detail": "Geçersiz yol"}}
            sc = {"type": "http", "asgi": request.scope.get("asgi", {"version": "3.0"}), "http_version": "1.1", "method": "GET", "scheme": request.scope.get("scheme", "https"),
                  "path": unquote(tam), "raw_path": tam.encode(), "query_string": sorgu.encode(), "root_path": "", "headers": basliklar,
                  "client": request.scope.get("client"), "server": request.scope.get("server"), "state": {}}
            durum, tur, govde, verildi = [500], [""], [], [False]

            async def al():
                if not verildi[0]:
                    verildi[0] = True
                    return {"type": "http.request", "body": b"", "more_body": False}
                await asyncio.sleep(3600)

            async def ver(m):
                if m["type"] == "http.response.start":
                    durum[0] = m["status"]
                    tur[0] = next((v.decode("latin-1") for k, v in m.get("headers", []) if k.lower() == b"content-type"), "")
                elif m["type"] == "http.response.body":
                    govde.append(m.get("body", b""))
            try:
                await app(sc, al, ver)
            except Exception:                                      # noqa: BLE001  (hata katmanı günlüğe yazdı)
                return {"s": 500, "b": {"detail": "Sunucu hatası"}}
            ham = b"".join(govde)
            if "json" not in tur[0]:
                return {"s": durum[0], "b": None}
            return {"s": durum[0], "ham": ham.decode("utf-8")}
        rs = await asyncio.gather(*[biri(y) for y in yollar])
        # gövdeler yeniden çözülmeden olduğu gibi birleştirilir
        ic = ",".join('{"s":%d,"b":%s}' % (r["s"], r["ham"] if r.get("ham") else json.dumps(r.get("b"), ensure_ascii=False)) for r in rs)
        return Response('{"r":[%s]}' % ic, media_type="application/json", headers={"Cache-Control": "no-store"})
