/* Mağaza temaları ortak betiği: liste, detay, sepet, sipariş (demo). window.SHOP ile beslenir. */
(function () {
  'use strict';
  var S = window.SHOP; if (!S) return;
  var KEY = 'okcart_' + S.key, mem = null, toastT = 0;
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return [].slice.call((r || document).querySelectorAll(s)); }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function fmt(n) { return n.toLocaleString('tr-TR') + ' ₺'; }
  function img(p, w) { return 'https://images.pexels.com/photos/' + p.i + '/pexels-photo-' + p.i + '.jpeg?auto=compress&cs=tinysrgb&w=' + (w || 700); }
  function url(k, id) { return S.base + '/' + k + '.html' + (id ? '?id=' + id : ''); }
  function prod(id) { id = +id; for (var i = 0; i < S.p.length; i++) if (S.p[i].id === id) return S.p[i]; return null; }
  function load() { if (mem) return mem; try { mem = JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (e) { mem = []; } return mem; }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(mem)); } catch (e) { } badge(); }
  function count() { return load().reduce(function (a, i) { return a + i.q; }, 0); }
  function badge() { var n = count(); $$('.sepet i,.sepet b').forEach(function (e) { e.textContent = n; e.style.display = n ? '' : 'none'; }); }
  function defOpt(p) { var o = {}; (p.o || []).forEach(function (g) { o[g.n] = typeof g.v[0] === 'string' ? g.v[0] : g.v[0].t; }); return o; }
  function same(a, b) { return JSON.stringify(a) === JSON.stringify(b); }
  function toast(msg) {
    var t = $('.s-toast'); if (!t) { t = document.createElement('div'); t.className = 's-toast'; document.body.appendChild(t); }
    t.innerHTML = esc(msg) + ' <a href="' + url('sepet') + '">Sepeti gör</a>'; t.classList.add('on');
    clearTimeout(toastT); toastT = setTimeout(function () { t.classList.remove('on'); }, 3200);
  }
  function add(id, opt, q) {
    var p = prod(id); if (!p) return; opt = opt || defOpt(p); q = q || 1;
    var c = load(), f = c.filter(function (i) { return i.id === p.id && same(i.o, opt); })[0];
    if (f) f.q += q; else c.push({ id: p.id, o: opt, q: q });
    save(); toast(p.n + ' sepete eklendi');
  }
  function card(p) {
    var u = url('urun', p.id);
    return '<article class="s-card" data-id="' + p.id + '"><a class="s-im" href="' + u + '"><img loading="lazy" src="' + img(p, 700) + '" alt="' + esc(p.n) + '" style="object-position:' + (p.pos || '50% 30%') + '">' + (p.t ? '<span class="s-tag">' + esc(p.t) + '</span>' : '') + '</a>' +
      '<div class="s-b"><h3><a href="' + u + '">' + esc(p.n) + '</a></h3><p>' + esc(p.s) + '</p><div class="s-pr">' + fmt(p.f) + (p.old ? '<s>' + fmt(p.old) + '</s>' : '') + '</div></div>' +
      '<button class="s-btn o" type="button" data-add="' + p.id + '">Sepete ekle</button></article>';
  }
  function catLabel(k) { for (var i = 0; i < S.c.length; i++) if (S.c[i].k === k) return S.c[i].l; return ''; }

  function viewList(m) {
    var q = new URLSearchParams(location.search), kat = q.get('kat') || '', sirala = q.get('sirala') || 'onerilen', ara = '';
    var chips = '<a href="' + url('urunler') + '"' + (kat ? '' : ' class="on"') + '>Tümü</a>' + S.c.map(function (c) { return '<a href="' + url('urunler') + '?kat=' + c.k + '"' + (kat === c.k ? ' class="on"' : '') + '>' + esc(c.l) + '</a>'; }).join('');
    m.innerHTML = '<div class="w s-wrap"><div class="s-head"><div><h1>' + esc(kat ? catLabel(kat) : 'Tüm ürünler') + '</h1><p id="s-n"></p></div><div class="s-tools"><input id="s-q" type="search" placeholder="Ürün ara" aria-label="Ürün ara"><select id="s-s" aria-label="Sırala"><option value="onerilen">Önerilen</option><option value="artan">Fiyat: artan</option><option value="azalan">Fiyat: azalan</option><option value="yeni">Yeni gelenler</option></select></div></div><div class="s-chips">' + chips + '</div><div class="s-grid" id="s-g"></div></div>';
    var sel = $('#s-s', m); sel.value = sirala;
    function draw() {
      var l = S.p.filter(function (p) { return (!kat || p.k === kat) && (!ara || p.n.toLowerCase().indexOf(ara) > -1); });
      if (sel.value === 'artan') l.sort(function (a, b) { return a.f - b.f; });
      else if (sel.value === 'azalan') l.sort(function (a, b) { return b.f - a.f; });
      else if (sel.value === 'yeni') l.sort(function (a, b) { return b.id - a.id; });
      $('#s-n', m).textContent = l.length + ' ürün';
      $('#s-g', m).innerHTML = l.length ? l.map(card).join('') : '<p class="s-empty">Aramanıza uygun ürün bulunamadı.</p>';
    }
    sel.onchange = draw; $('#s-q', m).oninput = function () { ara = this.value.trim().toLowerCase(); draw(); };
    draw();
  }

  function viewDetail(m) {
    var id = new URLSearchParams(location.search).get('id'), p = prod(id) || S.p[0], sel = defOpt(p), qn = 1;
    var views = [{ pos: p.pos || '50% 30%', z: 1 }, { pos: '20% 25%', z: 1.7 }, { pos: '80% 80%', z: 1.7 }];
    var opts = (p.o || []).map(function (g) {
      return '<div class="s-og" data-g="' + esc(g.n) + '"><b>' + esc(g.n) + ': <span>' + esc(sel[g.n]) + '</span></b><div class="s-sw">' + g.v.map(function (v, i) {
        var t = typeof v === 'string' ? v : v.t;
        return typeof v === 'string' ? '<button type="button" data-v="' + esc(t) + '"' + (i ? '' : ' class="on"') + '>' + esc(t) + '</button>' : '<button type="button" class="c' + (i ? '' : ' on') + '" data-v="' + esc(t) + '" aria-label="' + esc(t) + '"><i style="background:' + v.c + '"></i></button>';
      }).join('') + '</div></div>';
    }).join('');
    var rel = S.p.filter(function (x) { return x.k === p.k && x.id !== p.id; }).concat(S.p.filter(function (x) { return x.k !== p.k; })).slice(0, 4);
    m.innerHTML = '<div class="w s-wrap"><nav class="s-bc" aria-label="Sayfa yolu"><a href="' + S.home + '">Ana sayfa</a> / <a href="' + url('urunler') + '">Ürünler</a> / <a href="' + url('urunler') + '?kat=' + p.k + '">' + esc(catLabel(p.k)) + '</a> / ' + esc(p.n) + '</nav>' +
      '<div class="s-dt"><div class="s-gal"><div class="s-th">' + views.map(function (v, i) { return '<button type="button" class="' + (i ? '' : 'on') + '" data-vi="' + i + '" aria-label="Görsel ' + (i + 1) + '" style="background-image:url(' + img(p, 300) + ');background-position:' + v.pos + '"></button>'; }).join('') + '</div>' +
      '<div class="s-main"><img id="s-mi" src="' + img(p, 1100) + '" alt="' + esc(p.n) + '" style="object-position:' + views[0].pos + '"></div></div>' +
      '<div class="s-info"><h1>' + esc(p.n) + '</h1><div class="s-pr">' + fmt(p.f) + (p.old ? '<s>' + fmt(p.old) + '</s>' : '') + '</div><p class="s-ds">' + esc(p.d) + '</p>' + opts +
      '<div class="s-og"><b>Adet</b><div class="s-qty"><button type="button" id="s-mn" aria-label="Azalt">−</button><span id="s-qn">1</span><button type="button" id="s-pl" aria-label="Artır">+</button></div></div>' +
      '<div class="s-act"><button class="s-btn" type="button" id="s-ad">Sepete ekle</button><a class="s-btn o" href="' + url('sepet') + '" id="s-by">Hemen al</a></div><ul class="s-ft">' + S.ft.map(function (f) { return '<li>' + esc(f) + '</li>'; }).join('') + '</ul></div></div>' +
      '<section class="s-sec"><h2>Bunları da beğenebilirsiniz</h2><div class="s-grid">' + rel.map(card).join('') + '</div></section></div>';
    document.title = p.n + ' · ' + S.brand;
    $$('.s-th button', m).forEach(function (b) { b.onclick = function () { var v = views[+b.getAttribute('data-vi')], i = $('#s-mi', m); i.style.objectPosition = v.pos; i.style.transform = 'scale(' + v.z + ')'; $$('.s-th button', m).forEach(function (x) { x.classList.toggle('on', x === b); }); }; });
    $$('.s-og[data-g]', m).forEach(function (g) { $$('.s-sw button', g).forEach(function (b) { b.onclick = function () { sel[g.getAttribute('data-g')] = b.getAttribute('data-v'); $('b span', g).textContent = b.getAttribute('data-v'); $$('.s-sw button', g).forEach(function (x) { x.classList.toggle('on', x === b); }); }; }); });
    $('#s-mn', m).onclick = function () { qn = Math.max(1, qn - 1); $('#s-qn', m).textContent = qn; };
    $('#s-pl', m).onclick = function () { qn = Math.min(9, qn + 1); $('#s-qn', m).textContent = qn; };
    $('#s-ad', m).onclick = function () { add(p.id, JSON.parse(JSON.stringify(sel)), qn); };
    $('#s-by', m).onclick = function () { add(p.id, JSON.parse(JSON.stringify(sel)), qn); };
  }

  function totals() {
    var sub = load().reduce(function (a, i) { var p = prod(i.id); return a + (p ? p.f * i.q : 0); }, 0);
    var ship = !sub || sub >= S.free ? 0 : S.fee; return { sub: sub, ship: ship, tot: sub + ship };
  }
  function viewCart(m) {
    function draw() {
      var c = load();
      if (!c.length) { m.innerHTML = '<div class="w s-wrap"><div class="s-empty"><h2>Sepetiniz boş</h2><p>Beğendiğiniz ürünleri sepete ekleyerek buradan sipariş verebilirsiniz.</p><a class="s-btn" href="' + url('urunler') + '">Alışverişe başla</a></div></div>'; badge(); return; }
      var t = totals();
      m.innerHTML = '<div class="w s-wrap"><div class="s-head"><div><h1>Sepetiniz</h1><p>' + count() + ' ürün</p></div></div><div class="s-cart"><div>' + c.map(function (i, n) {
        var p = prod(i.id); if (!p) return '';
        return '<div class="s-it"><a href="' + url('urun', p.id) + '"><img src="' + img(p, 300) + '" alt="' + esc(p.n) + '" style="object-position:' + (p.pos || '50% 30%') + '"></a><div><h3>' + esc(p.n) + '</h3><small>' + esc(Object.keys(i.o).map(function (k) { return k + ': ' + i.o[k]; }).join(' · ')) + '</small><div class="s-qty"><button type="button" data-q="-1" data-n="' + n + '" aria-label="Azalt">−</button><span>' + i.q + '</span><button type="button" data-q="1" data-n="' + n + '" aria-label="Artır">+</button></div></div><div class="r"><b>' + fmt(p.f * i.q) + '</b><button class="rm" type="button" data-rm="' + n + '">Kaldır</button></div></div>';
      }).join('') + '</div><aside class="s-sum" id="s-sum"><h3>Sipariş özeti</h3><div class="s-row"><span>Ara toplam</span><span>' + fmt(t.sub) + '</span></div><div class="s-row"><span>Kargo</span><span>' + (t.ship ? fmt(t.ship) : 'Ücretsiz') + '</span></div><div class="s-row t"><span>Toplam</span><span>' + fmt(t.tot) + '</span></div><button class="s-btn" type="button" id="s-go">Siparişi tamamla</button><p class="s-note">' + fmt(S.free) + ' üzeri siparişlerde kargo ücretsiz.</p></aside></div></div>';
      $$('[data-q]', m).forEach(function (b) { b.onclick = function () { var i = load()[+b.getAttribute('data-n')]; i.q = Math.max(1, Math.min(9, i.q + (+b.getAttribute('data-q')))); save(); draw(); }; });
      $$('[data-rm]', m).forEach(function (b) { b.onclick = function () { load().splice(+b.getAttribute('data-rm'), 1); save(); draw(); }; });
      $('#s-go', m).onclick = checkout;
    }
    function checkout() {
      var t = totals();
      $('#s-sum', m).innerHTML = '<h3>Teslimat ve ödeme</h3><form class="s-f" id="s-fm"><input required name="ad" placeholder="Ad soyad" autocomplete="name"><input required name="tel" type="tel" placeholder="Telefon" autocomplete="tel"><input required name="adr" placeholder="İlçe, mahalle, adres" autocomplete="street-address"><label class="rd"><input type="radio" name="od" checked> Kapıda ödeme</label><label class="rd"><input type="radio" name="od"> Havale / EFT</label><div class="s-row t"><span>Toplam</span><span>' + fmt(t.tot) + '</span></div><button class="s-btn" type="submit">Siparişi onayla</button><p class="s-note">Bu bir tema önizlemesidir; sipariş gerçek olarak işlenmez, kart bilgisi alınmaz.</p></form>';
      $('#s-fm', m).onsubmit = function (e) {
        e.preventDefault(); var no = 'S' + Math.floor(100000 + Math.random() * 899999); mem = []; save();
        m.innerHTML = '<div class="w s-wrap"><div class="s-ok"><h2>Siparişiniz alındı</h2><p>Sipariş numaranız ' + no + '. Hazırlandığında size haber verilecek.</p><a class="s-btn" href="' + url('urunler') + '">Alışverişe devam et</a></div></div>';
        window.scrollTo(0, 0);
      };
    }
    draw();
  }

  function init() {
    var m = $('#shop-main'), v = m && m.getAttribute('data-view');
    if (v === 'list') viewList(m); else if (v === 'detail') viewDetail(m); else if (v === 'cart') viewCart(m);
    var f = $('#s-contact'); if (f) f.onsubmit = function (e) { e.preventDefault(); f.innerHTML = '<p><b>Mesajınız alındı.</b> En kısa sürede dönüş yapacağız.</p>'; };
    badge();
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest('[data-add]');
    if (a) { e.preventDefault(); add(a.getAttribute('data-add')); return; }
    var c = e.target.closest('[data-id]');
    if (c && !e.target.closest('a,button,select,input')) location.href = url('urun', c.getAttribute('data-id'));
  });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
