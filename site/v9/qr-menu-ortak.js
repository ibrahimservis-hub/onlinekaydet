/* QR menü: paylaşılan kodlama ve görünüm. Menü sunucuda saklanmaz; bağlantının # kısmına sıkıştırılarak yazılır.
   Bağlantı biçimi: /m.html#[t<masa>.]<s><veri>  s = '1' deflate-raw + base64url, '0' sıkıştırmasız base64url. */
(function (g) {
  var RENK = { bordo: '#8a1c2b', zeytin: '#4b5a27', lacivert: '#1d2f5a', kahve: '#6b3e1f', siyah: '#16181d' };
  function b64(u8) { var s = ''; for (var i = 0; i < u8.length; i++) s += String.fromCharCode(u8[i]); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
  function unb64(s) { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '='; var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  function akis(u8, ad, ac) {
    var S = ac ? new DecompressionStream(ad) : new CompressionStream(ad);
    return new Response(new Blob([u8]).stream().pipeThrough(S)).arrayBuffer().then(function (b) { return new Uint8Array(b); });
  }
  var sikVar = typeof CompressionStream !== 'undefined' && typeof DecompressionStream !== 'undefined';
  // menü -> dizi: [1, ad, alt, renk, [[bölüm, [[ürün, fiyat, açıklama], ...]], ...]]
  function dizi(m) {
    return [1, m.ad || '', m.alt || '', m.renk || 'bordo', (m.bolumler || []).map(function (b) {
      return [b.ad || '', (b.urunler || []).filter(function (u) { return (u.ad || '').trim(); }).map(function (u) {
        var x = [u.ad.trim(), (u.fiyat || '').trim()]; if ((u.not || '').trim()) x.push(u.not.trim()); return x;
      })];
    }).filter(function (b) { return b[0].trim() || b[1].length; })];
  }
  function nesne(d) {
    return { ad: d[1], alt: d[2], renk: d[3], bolumler: (d[4] || []).map(function (b) {
      return { ad: b[0], urunler: (b[1] || []).map(function (u) { return { ad: u[0], fiyat: u[1] || '', not: u[2] || '' }; }) };
    }) };
  }
  function kodla(m) {
    var u8 = new TextEncoder().encode(JSON.stringify(dizi(m)));
    if (!sikVar) return Promise.resolve('0' + b64(u8));
    return akis(u8, 'deflate-raw').then(function (z) { return '1' + b64(z); });
  }
  function coz(h) {
    h = String(h || '').replace(/^#/, '');
    var masa = '', mm = /^t(\d{1,3})\./.exec(h);
    if (mm) { masa = mm[1]; h = h.slice(mm[0].length); }
    var tur = h.charAt(0), v = h.slice(1);
    if (!v || (tur !== '0' && tur !== '1')) return Promise.reject(new Error('bos'));
    var p = tur === '1' ? (sikVar ? akis(unb64(v), 'deflate-raw', true) : Promise.reject(new Error('tarayici'))) : Promise.resolve(unb64(v));
    return p.then(function (u8) { var m = nesne(JSON.parse(new TextDecoder().decode(u8))); m.masa = masa; return m; });
  }
  function e(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function fiyat(f) { f = String(f || '').trim(); if (!f) return ''; return /[₺$€a-zA-Z]/.test(f) ? f : f + ' ₺'; }
  // Menünün telefondaki görünümü (önizleme ve /m.html aynı işlevi kullanır)
  function ciz(m) {
    var renk = RENK[m.renk] || RENK.bordo;
    var bl = (m.bolumler || []).filter(function (b) { return b.urunler && b.urunler.length; });
    var ch = bl.length > 1 ? '<nav class="qm-ch" aria-label="Bölümler">' + bl.map(function (b, i) { return '<a href="#qm-b' + i + '">' + e(b.ad || 'Bölüm') + '</a>'; }).join('') + '</nav>' : '';
    var gv = bl.map(function (b, i) {
      return '<section class="qm-b" id="qm-b' + i + '"><h2>' + e(b.ad || 'Menü') + '</h2><ul>' + b.urunler.map(function (u) {
        return '<li><div class="qm-u"><b>' + e(u.ad) + '</b>' + (u.fiyat ? '<span>' + e(fiyat(u.fiyat)) + '</span>' : '') + '</div>' + (u.not ? '<p>' + e(u.not) + '</p>' : '') + '</li>';
      }).join('') + '</ul></section>';
    }).join('');
    return '<div class="qm" style="--qm:' + renk + '"><header class="qm-h">' + (m.masa ? '<em>Masa ' + e(m.masa) + '</em>' : '') + '<h1>' + e(m.ad || 'Menü') + '</h1>' + (m.alt ? '<p>' + e(m.alt) + '</p>' : '') + '</header>' + ch +
      (gv || '<p class="qm-bos">Menüye ürün eklenmemiş.</p>') + '</div>';
  }
  g.QRMenu = { RENK: RENK, kodla: kodla, coz: coz, ciz: ciz, fiyat: fiyat, e: e, sikVar: sikVar };
})(window);
