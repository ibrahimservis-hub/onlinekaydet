"""Tüm tema sayfalarına mobil alt çubuk ve mobil menü ekler (idempotent).

Üretici (gen4) her sayfayı yazmadan önce apply() ile çağrılır; böylece
yeniden üretilen sayfalar da alt çubuk ve menüyü korur.
"""
import re

BAR_CSS = ('<style id="mb2-bar">@media(min-width:901px){.mb2{display:none!important}}'
           '@media(max-width:900px){body{padding-bottom:92px}'
           ".mb2{display:grid!important;position:fixed;left:0;right:0;bottom:0;z-index:70;grid-template-columns:1fr 1fr 78px 1fr 1fr;align-items:end;background:var(--bg,#fff);border-top:1px solid var(--ln,#0002);padding:8px 4px calc(8px + env(safe-area-inset-bottom));box-shadow:0 -10px 30px -18px #0004}"
           ".mb2 a{display:flex;flex-direction:column;align-items:center;gap:4px;font:600 .66rem/1 var(--fb,inherit);color:var(--mut,#555);padding:6px 0;text-decoration:none}"
           ".mb2 a svg{width:21px;height:21px}"
           ".mb2 a.fab{width:64px;height:64px;margin:-34px auto 0;border-radius:50%;background:var(--ac,#c2410c);color:var(--on-ac,#fff);justify-content:center;border:5px solid var(--bg,#fff)}"
           ".mb2 a.fab svg{width:28px;height:28px}}</style>")

_ICON = {
    'list': '<path d="M4 7h16M4 12h16M4 17h16"/>',
    'wa': '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/>',
    'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    'cal': '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/>',
}


def _ic(k):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + _ICON[k] + '</svg>')


MENU_CSS = ('<style id="mm-bar">@media(max-width:900px){#mmb{position:fixed;top:12px;right:12px;z-index:90;width:44px;height:44px;border-radius:12px;background:var(--bg,#fff);color:var(--ink,#111);border:1px solid var(--ln,#0002);display:grid;place-items:center;cursor:pointer;padding:0}'
            '#mmo{position:fixed;inset:0;z-index:95;background:var(--bg,#fff);display:none;flex-direction:column;padding:72px 24px 32px;gap:0;overflow:auto}'
            '#mmo.on{display:flex}#mmo a{font:600 1.15rem/1.2 var(--fb,inherit);color:var(--ink,#111);text-decoration:none;padding:14px 4px;border-bottom:1px solid var(--ln,#0002)}}'
            '@media(min-width:901px){#mmb,#mmo{display:none!important}}</style>')

MENU_JS = ('<script id="mm-js">(function(){var src=document.querySelector("header nav")||document.querySelector("nav");if(!src)return;'
           'var links=[].slice.call(src.querySelectorAll("a[href]")).filter(function(a){var h=a.getAttribute("href");return h&&h!=="#"});if(!links.length)return;'
           'var b=document.createElement("button");b.id="mmb";b.setAttribute("aria-label","Menü");b.innerHTML=\'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>\';'
           'var o=document.createElement("div");o.id="mmo";links.forEach(function(a){var c=a.cloneNode(true);c.addEventListener("click",function(){o.classList.remove("on")});o.appendChild(c)});'
           'b.onclick=function(){o.classList.toggle("on")};document.body.appendChild(b);document.body.appendChild(o)})();</script>')


def apply(html):
    """Sayfada alt çubuk ve menü yoksa ekler; varsa değiştirmez."""
    if '</body>' not in html:
        return html
    add = ''
    if 'id="mb2-bar"' not in html and 'class="mb mb2' not in html:
        hz = '#hizmet' if 'id="hizmet"' in html else '#'
        rv = '#randevu' if 'id="randevu"' in html else '#'
        add += BAR_CSS + ('<nav class="mb mb2" aria-label="Hızlı iletişim">'
              f'<a href="{hz}">{_ic("list")}<span>Hizmetler</span></a>'
              f'<a href="https://wa.me/905320000000">{_ic("wa")}<span>WhatsApp</span></a>'
              f'<a class="fab" href="tel:+905320000000" aria-label="Ara">{_ic("phone")}</a>'
              f'<a href="{rv}">{_ic("cal")}<span>Randevu</span></a>'
              '<a href="#top"><span>Yukarı</span></a></nav>')
    if 'id="mm-bar"' not in html and 'class="pm' not in html:
        add += MENU_CSS + MENU_JS
    if not add:
        return html
    return html.replace('</body>', add + '</body>', 1)
