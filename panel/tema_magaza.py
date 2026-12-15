# -*- coding: utf-8 -*-
"""Temadaki mağaza bölümünü firmanın gerçek mağazasına bağlar (yayındaki site).

Temalar örnek ürünlerle üretilir (window.__SHOP). Mağaza açık bir firmanın sitesinde bu liste firmanın kendi
ürünleriyle (shop_products) değiştirilir; kartlarda ürünün fotoğrafı görünür, karta tıklayınca gerçek ürün sayfası
(/magaza/urun/<adres>) açılır, "Sepete ekle" ürünü mağazanın sepetine koyar ve sepet düğmesi mağazanın sepet ve
ödeme adımlarına gider. Böylece sipariş, stok düşümü, ödeme ve muhasebe tek yerden yürür.
Tema dosyaları değişmez; dönüşüm yayın anında yapılır ve tekrar uygulanmaz.
Firmanın henüz ürünü yoksa temanın örnek ürünleri kalır (ornekle)."""
import json
import re

_SHOP = re.compile(r"window\.__SHOP=(\[.*?\]);(?=window\.__SHOPIC|\s*</script>|\s*\n)", re.S)
_ISARET = "window.__OKLIVE=1;"
LIMIT = 48

# temanın mağaza betiğindeki parçalar (tüm üretilmiş temalarda aynı metin)
_YAMALAR = [
    ("function okPimg(n,c){",
     "function okImg(p){return p&&p[6]?'<img src=\"'+String(p[6]).replace(/\"/g,'&quot;')+'\" alt=\"'+String(p[1]||'').replace(/\"/g,'&quot;')+'\" loading=\"lazy\" style=\"width:100%;height:100%;object-fit:cover;display:block\">':okPimg(p[1],p[3])}function okPimg(n,c){"),
    ("okPimg(p[1],p[3])+'</div><span class=\"cd1\">", "okImg(p)+'</div><span class=\"cd1\">"),
    ("<div class=\"pim\">'+okPimg(p[1],p[3])", "<div class=\"pim\">'+okImg(p)"),
    ("'<button data-pr=\"'+D.indexOf(x)+'\"><span>'+okPimg(x[1],x[3])", "'<button data-pr=\"'+D.indexOf(x)+'\"><span>'+okImg(x)"),
    ("else openP(+c.dataset.v)}", "else if(window.__OKLIVE&&pp&&pp[7])location.href='/magaza/urun/'+encodeURIComponent(pp[7]);else openP(+c.dataset.v)}"),
    ("function cnt(){return C.reduce(",
     "function okLC(){try{return JSON.parse(localStorage.getItem('okcart-live')||'[]')}catch(e){return[]}}"
     "function okLiveAdd(i,n){var p=D[i];if(!p)return;if(p[10]&&p[7]){location.href='/magaza/urun/'+encodeURIComponent(p[7]);return}"
     "var L=okLC(),f=L.filter(function(x){return x.id===p[8]&&!x.v})[0];if(f)f.q=Math.min(20,f.q+(n||1));"
     "else L.push({id:p[8],name:p[1],price:p[4],img:p[6]||'',q:n||1,v:'',vl:'',cz:{},zk:'{}'});"
     "try{localStorage.setItem('okcart-live',JSON.stringify(L))}catch(e){}badge();okTst(p[1])}"
     "function okTst(n){var d=document.createElement('div');d.setAttribute('role','status');d.innerHTML='<span>Sepete eklendi</span><a href=\"/magaza#sepet\">Sepete git</a>';"
     "d.style.cssText='position:fixed;left:50%;bottom:88px;transform:translateX(-50%);display:flex;gap:14px;align-items:center;background:#111;color:#fff;padding:12px 16px;border-radius:12px;z-index:9999;font:600 .9rem system-ui,sans-serif;box-shadow:0 12px 30px -10px #0008';"
     "d.querySelector('a').style.cssText='color:#fff;text-decoration:underline';document.body.appendChild(d);setTimeout(function(){d.remove()},3200)}"
     "function cnt(){if(window.__OKLIVE)return okLC().reduce(function(a,x){return a+(x.q||0)},0);return C.reduce("),
    # ürün etiketleri (Fırsat, Yeni, İndirimli…): satırın 12. alanı [[ad, renk], ...]
    ("<span class=\"cd1\">'+p[0]+'</span></div><div class=\"in\">",
     "'+okEt(p)+'</div><div class=\"in\">"),
    ("function okImg(p){",
     "function okEt(p){var l=p[11]||[];if(!l.length)return '<span class=\"cd1\">'+p[0]+'</span>';return '<span style=\"position:absolute;left:10px;top:10px;display:flex;flex-direction:column;gap:4px;align-items:flex-start;z-index:2\">'+l.map(function(e){return '<b style=\"background:'+String(e[1]).replace(/[^#0-9a-fA-F]/g,'')+';color:#fff;font:700 .72rem/1 inherit;padding:5px 8px;border-radius:5px\">'+String(e[0]).replace(/[&<>\"]/g,'')+'</b>'}).join('')+'</span>'}function okImg(p){"),
    # yeni e-ticaret temaları (eshop_js): etiket alanı ve kart rozeti
    ("old:+r[9]||0,v:!!r[10]||!!(x.o&&x.o.length),x:x}", "old:+r[9]||0,v:!!r[10]||!!(x.o&&x.o.length),x:x,et:r[11]||null}"),
    ("if(p.s===0)tg='<b class=\"bd bd-o\">Tükendi</b>';else if(d)",
     "if(p.s===0)tg='<b class=\"bd bd-o\">Tükendi</b>';else if(p.et&&p.et.length)tg='<span style=\"position:absolute;left:10px;top:10px;display:flex;flex-direction:column;gap:4px;align-items:flex-start\">'+p.et.map(function(e){return '<b class=\"bd\" style=\"position:static;background:'+esc(e[1])+';color:#fff\">'+esc(e[0])+'</b>'}).join('')+'</span>';else if(d)"),
    ("<div class=\"uy\">Uyumlu: '+p[2]+'</div>", "'+(p[2]?'<div class=\"uy\">'+(window.__OKLIVE?'':'Uyumlu: ')+p[2]+'</div>':'')+'"),
    ("<div class=\"pr\"><b>'+tl(p[4])+'</b>", "<div class=\"pr\"><b>'+tl(p[4])+'</b>'+(p[9]>p[4]?' <s style=\"opacity:.6;font-size:.85em\">'+tl(p[9])+'</s>':'')+'"),
    ("function add(i){var p=D[i],", "function add(i){if(window.__OKLIVE)return okLiveAdd(i);var p=D[i],"),
    ("$('[data-padd]',m).onclick=function(){for(var k=0;k<PQ;k++)add(i);closeP()}",
     "$('[data-padd]',m).onclick=function(){if(window.__OKLIVE){okLiveAdd(i,PQ)}else{for(var k=0;k<PQ;k++)add(i)}closeP()}"),
]

# sepet düğmesi ve "#sepet" bağlantıları mağazanın sepetine gider; arama sonucu yoksa mağaza aramasına yönlendirir
_KOPRU = ("<script>(function(){if(!window.__OKLIVE)return;"
          "document.addEventListener('click',function(e){var t=e.target.closest&&e.target.closest('[data-cart],a[href=\"#sepet\"],a[href=\"/#sepet\"]');"
          "if(t){e.preventDefault();e.stopPropagation();location.href='/magaza#sepet'}},true);"
          "var f=document.getElementById('hsq');if(f)f.addEventListener('submit',function(){var i=f.querySelector('input');var v=i?i.value.trim():'';"
          "setTimeout(function(){var g=document.getElementById('pg');if(v&&g&&!g.querySelector('.pc'))location.href='/magaza?q='+encodeURIComponent(v)},60)});"
          "})();</script>")


def _stok(p):
    if p.get("track_stock") is False:
        return 2
    s = p.get("stock")
    if s is None:
        return 2
    try:
        s = float(s)
    except (TypeError, ValueError):
        return 2
    if s <= 0:
        return 0
    return 1 if s <= float(p.get("low_at") or 3) else 2


def satir(p):
    """Tema biçimi: [kod, ad, marka, kategori, fiyat, stok(2/1/0), resim, adres, id, eski fiyat, seçenekli mi]."""
    im = (p.get("images") or [None])[0] or p.get("img") or ""
    vs = [v for v in (p.get("variants") or []) if v.get("active", True)]
    return [str(p.get("sku") or p.get("model") or "")[:40], str(p.get("name") or "")[:140], str(p.get("brand") or "")[:60],
            str(p.get("category") or "Diğer")[:60], float(p.get("price") or 0), _stok(p), str(im)[:400],
            str(p.get("slug") or p.get("id") or ""), str(p.get("id") or ""), float(p.get("old_price") or 0), 1 if vs else 0,
            _etiket(p)]


def _etiket(p):
    try:
        import urun_etiket
        return urun_etiket.hesap(p)
    except Exception:                                              # noqa: BLE001
        return []


def _js(v):
    return json.dumps(v, ensure_ascii=False).replace("</", "<\\/")


def baglanir(h):
    return isinstance(h, str) and "window.__SHOP=" in h and _ISARET not in h


def donustur(h, urunler, toplam=None):
    """HTML'deki örnek ürünleri gerçek ürünlerle değiştirir ve mağaza köprüsünü ekler."""
    if not baglanir(h):
        return h
    rows = [satir(p) for p in urunler[:LIMIT]]
    m = _SHOP.search(h)
    if not m:
        return h
    h = h[:m.start()] + _ISARET + "window.__SHOP=" + _js(rows) + ";" + h[m.end():]
    for a, b in _YAMALAR:
        if a in h and b not in h:
            h = h.replace(a, b)
    if not rows:
        h = h.replace("Aradığınız ürün bulunamadı. Ürün adını WhatsApp’tan yazın, bulalım.",
                      "Ürünlerimiz çok yakında burada. Aradığınızı WhatsApp’tan yazın, hemen bilgi verelim.")
    n = toplam if toplam is not None else len(urunler)
    tum = ('<p class="okall" style="text-align:center;margin:22px 0 0"><a class="btn o" href="/magaza">Tüm ürünleri gör%s</a></p>'
           % ((" (%d)" % n) if n > len(rows) else ""))
    h = h.replace('<div class="pg" id="pg"></div>', '<div class="pg" id="pg"></div>' + tum, 1)
    return h.replace("</body>", _KOPRU + "</body>", 1)


# Firma henüz ürün eklemediyse temanın örnek ürünleri yerinde kalır (vitrin boş görünmez; ürün kartı, büyütme ve sepet
# çalışır). Ziyaretçi yanılmasın diye ürünlerin örnek olduğu yazılır ve örnek sepetle sipariş tamamlanmaz.
_ORNEK_ISARET = "window.__OKORNEK=1;"
_ORNEK = ("<script>window.__OKORNEK=1;(function(){function not(){var g=document.getElementById('pg');if(!g||document.getElementById('okornek'))return;"
          "var p=document.createElement('p');p.id='okornek';p.setAttribute('role','note');"
          "p.textContent='Bu bölümdeki ürünler örnektir. Mağazamızın ürünleri yakında burada olacak.';"
          "p.style.cssText='margin:0 0 14px;padding:10px 14px;border-radius:10px;background:rgba(0,0,0,.05);font:600 .9rem system-ui,sans-serif;text-align:center';"
          "g.parentNode.insertBefore(p,g)}"
          "if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',not);else not();"
          "function tst(m){var d=document.createElement('div');d.setAttribute('role','status');d.textContent=m;"
          "d.style.cssText='position:fixed;left:50%;bottom:88px;transform:translateX(-50%);max-width:92%;background:#111;color:#fff;padding:12px 16px;border-radius:12px;z-index:99999;font:600 .9rem system-ui,sans-serif;box-shadow:0 12px 30px -10px #0008';"
          "document.body.appendChild(d);setTimeout(function(){d.remove()},4200)}"
          "document.addEventListener('click',function(e){var t=e.target.closest&&e.target.closest('button,a,input[type=submit]');if(!t)return;"
          "var x=(t.textContent||t.value||'').trim();if(/^Sipari\u015fi (tamamla|onayla)/.test(x)){e.preventDefault();e.stopImmediatePropagation();"
          "tst('Bu ürünler örnek olduğu için sipariş alınmıyor. Bilgi almak için bizimle iletişime geçin.')}},true)})();</script>")


def ornekle(h):
    """Gerçek ürün yokken: örnek ürünler kalır, not ve sipariş koruması eklenir."""
    if not isinstance(h, str) or _ORNEK_ISARET in h or "</body>" not in h:
        return h
    return h.replace("</body>", _ORNEK + "</body>", 1)


async def uygula(db, h):
    """Yayındaki sayfa: mağaza açıksa çağrılır."""
    if not baglanir(h):
        return h
    try:
        flt = {"active": True}
        toplam = await db.shop_products.count_documents(flt)
        if not toplam:
            return ornekle(h)
        urunler = await db.shop_products.find(flt, {"_id": 0, "description": 0, "specs": 0}) \
            .sort([("featured", -1), ("sort", 1), ("created_at", -1)]).limit(LIMIT).to_list(LIMIT)
    except Exception:                                              # noqa: BLE001
        return h
    return donustur(h, urunler, toplam)
