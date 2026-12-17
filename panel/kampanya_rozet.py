"""Ana sayfa kampanya rozetleri: her biri tek parça SVG çizimi.

svg(gorunum, ust, buyuk, alt, halka, oran) -> "<svg ...>...</svg>"
  ust/buyuk/alt : rozetin üç satırı ("İlk" / "6 ay" / "ücretsiz")
  halka         : kavisli yazılarda kullanılan uzun cümle ("İLK 6 AY ÜCRETSİZ · KART ...")
  oran          : 0-100, dolan halka gibi görünümlerin doluluk oranı

Hareketler site/v9/kmp-gorunum.css içindeki kr-* sınıflarıyla verilir.
Kimlikler (id) görünüm adıyla başlar; galeride her görünüm bir kez bulunduğu için çakışmaz.
"""
import math
from html import escape

L1, L2 = "#00173d", "#002a66"          # lacivert
T1, T2, T3 = "#ff6b00", "#ff9a4d", "#d65a00"   # turuncu, açık, koyu
INK = "#16161a"
FONT = "Archivo,'IBM Plex Sans',system-ui,sans-serif"
MONO = "'IBM Plex Mono',ui-monospace,Menlo,monospace"


def _e(s):
    return escape(str(s), quote=True)


def tr_buyuk(s):
    return str(s).replace("i", "İ").replace("ı", "I").upper()


def _fs(text, genislik, taban, k=0.56):
    """Metin genişliğe sığsın diye yazı boyu (Archivo kalın, dar)."""
    n = max(1, len(str(text)))
    return round(min(taban, genislik / (k * n)), 1)


def _t(x, y, text, size, fill, w=800, ls=0, anchor="middle", fam=FONT, stil=""):
    return ('<text x="%s" y="%s" text-anchor="%s" font-family="%s" font-weight="%d" font-size="%s" letter-spacing="%s" fill="%s" '
            'style="font-stretch:86%%%s">%s</text>') % (x, y, anchor, fam, w, size, ls, fill, (";" + stil) if stil else "", _e(text))


def _uc(ust, buyuk, alt, cy=100, renk_u=INK, renk_b=INK, renk_a=INK, gen=118, tb=50, tu=15, aralik=None):
    """Üst küçük satır, büyük rakam, alt küçük satır."""
    fb = _fs(buyuk, gen, tb)
    fu = _fs(tr_buyuk(ust), gen * .95, tu, .66)
    fa = _fs(tr_buyuk(alt), gen * .95, tu, .66)
    a = aralik or fb * .62
    return (_t(100, cy - a - 2, tr_buyuk(ust), fu, renk_u, 700, 1.6) +
            _t(100, cy + fb * .35, buyuk, fb, renk_b, 900, -.5) +
            _t(100, cy + a + fa * .85, tr_buyuk(alt), fa, renk_a, 700, 1.6))


def _dalga(cx, cy, r, a, n, adim=720):
    """Kenarı dalgalı (tırtıklı) daire yolu."""
    p = []
    for i in range(adim + 1):
        t = 2 * math.pi * i / adim
        rr = r + a * math.cos(n * t)
        p.append("%.2f %.2f" % (cx + rr * math.sin(t), cy - rr * math.cos(t)))
    return "M" + " L".join(p) + "Z"


def _yildiz(cx, cy, r1, r2, n, rot=0):
    p = []
    for i in range(2 * n):
        t = math.pi * i / n + rot
        rr = r1 if i % 2 == 0 else r2
        p.append("%.2f,%.2f" % (cx + rr * math.sin(t), cy - rr * math.cos(t)))
    return " ".join(p)


def _cember_yazi(uid, r, text, size, fill, cx=100, cy=100, w=700, ls=2.2):
    """Bütün çember boyunca yazı."""
    yol = '<path id="%s" d="M%s %s m-%s 0a%s %s 0 1 1 %s 0a%s %s 0 1 1 -%s 0" fill="none"/>' % (uid, cx, cy, r, r, r, 2 * r, r, r, 2 * r)
    uz = 2 * math.pi * r * .985
    return yol + ('<text font-family="%s" font-weight="%d" font-size="%s" letter-spacing="%s" fill="%s" style="font-stretch:86%%">'
                  '<textPath href="#%s" textLength="%.0f" lengthAdjust="spacing">%s</textPath></text>') % (FONT, w, size, ls, fill, uid, uz, _e(text))


def _yay_yazi(uid, r, text, size, fill, ust=True, cx=100, cy=100, w=700, ls=2):
    """Üst ya da alt yay üzerinde ortalanmış yazı."""
    if ust:
        d = "M%s %s A%s %s 0 0 1 %s %s" % (cx - r, cy, r, r, cx + r, cy)
    else:
        d = "M%s %s A%s %s 0 0 0 %s %s" % (cx - r, cy, r, r, cx + r, cy)
    return ('<path id="%s" d="%s" fill="none"/><text font-family="%s" font-weight="%d" font-size="%s" letter-spacing="%s" fill="%s" style="font-stretch:86%%">'
            '<textPath href="#%s" startOffset="50%%" text-anchor="middle">%s</textPath></text>') % (uid, d, FONT, w, size, ls, fill, uid, _e(text))


def _grad(uid, a, b, x2="0", y2="1"):
    return '<linearGradient id="%s" x1="0" y1="0" x2="%s" y2="%s"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (uid, x2, y2, a, b)


def _rgrad(uid, a, b, cx=".38", cy=".32"):
    return '<radialGradient id="%s" cx="%s" cy="%s" r=".78"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></radialGradient>' % (uid, cx, cy, a, b)


def _isik(uid, sekil):
    """Üzerinden geçen yumuşak ışık (sekil: kırpma yolu içeriği)."""
    return ('<clipPath id="%s-k">%s</clipPath><g clip-path="url(#%s-k)"><g transform="skewX(-18)"><rect class="kr-isik" x="-120" y="-20" width="70" height="240" '
            'fill="url(#%s-i)"/></g></g>'
            '<linearGradient id="%s-i" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".42"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>') % (uid, sekil, uid, uid, uid)


# ------------------------------------------------------------------ görünümler
# Her fonksiyon (ust, buyuk, alt, halka, oran) alır, SVG içeriği döndürür.

def r_damga(u, b, a, h, o):
    k = "kr-damga"
    return (_rgrad(k + "-g", T2, T3) +
            '<g class="kr-don-y"><path d="%s" fill="url(#%s-g)"/></g>' % (_dalga(100, 100, 92, 4.2, 30), k) +
            '<circle cx="100" cy="100" r="78" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="2"/>'
            '<circle cx="100" cy="100" r="73" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1"/>'
            '<circle cx="100" cy="100" r="52" fill="%s"/><circle cx="100" cy="100" r="47" fill="none" stroke="%s" stroke-width="1.2" stroke-dasharray="2 3"/>' % (L1, T2) +
            _yay_yazi(k + "-u", 60, tr_buyuk(u + " " + a), 11, "#fff", True, ls=3) +
            '<g fill="#fff">%s</g>' % "".join('<polygon points="%s"/>' % _yildiz(100 + 64 * math.sin(math.radians(a)), 100 + 64 * math.cos(math.radians(a)), 4.6, 1.9, 5) for a in (-22, 0, 22)) +
            _t(100, 100 + _fs(b, 80, 34) * .36, b, _fs(b, 80, 34), "#fff", 900, -.5) +
            _t(100, 128, tr_buyuk(a), 8.5, T2, 700, 1.6))


def r_etiket(u, b, a, h, o):
    k = "kr-etiket"
    return ('<g class="kr-sallan" style="transform-origin:100px 14px">'
            '<path d="M100 14 C 92 30, 108 40, 100 52" fill="none" stroke="#c9ccd6" stroke-width="2"/>'
            '<path d="M58 56 L100 34 L142 56 L142 178 Q142 188 132 188 L68 188 Q58 188 58 178 Z" fill="#fff"/>'
            '<path d="M58 56 L100 34 L142 56 L142 78 L58 78 Z" fill="%s"/>' % T1 +
            '<circle cx="100" cy="52" r="7" fill="%s"/><circle cx="100" cy="52" r="4" fill="#fff"/>' % L1 +
            _t(100, 74, tr_buyuk(u), _fs(tr_buyuk(u), 70, 12, .7), "#fff", 800, 1.5) +
            _t(100, 126, b, _fs(b, 74, 38), L1, 900, -.5) +
            '<line x1="72" y1="142" x2="128" y2="142" stroke="%s" stroke-width="1.4" stroke-dasharray="3 3"/>' % T2 +
            _t(100, 165, tr_buyuk(a), _fs(tr_buyuk(a), 74, 12, .66), T3, 800, 1.4) +
            _isik(k, '<path d="M58 56 L100 34 L142 56 L142 178 Q142 188 132 188 L68 188 Q58 188 58 178 Z"/>') + '</g>')


def r_takvim(u, b, a, h, o):
    k = "kr-takvim"
    return ('<g class="kr-zipla">'
            '<rect x="34" y="40" width="132" height="134" rx="14" fill="#fff"/>'
            '<path d="M34 54 Q34 40 48 40 L152 40 Q166 40 166 54 L166 80 L34 80 Z" fill="%s"/>' % T1 +
            '<rect x="62" y="28" width="9" height="26" rx="4.5" fill="%s"/><rect x="129" y="28" width="9" height="26" rx="4.5" fill="%s"/>' % (L1, L1) +
            _t(100, 70, tr_buyuk(u), _fs(tr_buyuk(u), 100, 15, .66), "#fff", 800, 2) +
            _t(100, 132, b, _fs(b, 108, 44), L1, 900, -1) +
            _t(100, 158, tr_buyuk(a), _fs(tr_buyuk(a), 100, 12.5, .66), "#5b6173", 700, 1.8) +
            '<path d="M166 150 L166 160 Q166 174 152 174 L142 174 Z" fill="#e6e8ee"/><path d="M142 174 L166 150 L146 154 Z" fill="#cfd3dd"/></g>')


def r_kart(u, b, a, h, o):
    k = "kr-kart"
    return (_grad(k + "-g", L2, L1, "1", "1") +
            '<g class="kr-suz"><g transform="rotate(-8 100 100)">'
            '<rect x="28" y="50" width="144" height="100" rx="14" fill="url(#%s-g)" stroke="#ffffff" stroke-opacity=".14"/>' % k +
            '<rect x="42" y="64" width="24" height="18" rx="4" fill="%s"/><path d="M42 73 H66 M54 64 V82" stroke="%s" stroke-width="1"/>' % (T2, T3) +
            _t(158, 78, tr_buyuk(u), _fs(tr_buyuk(u), 70, 11, .68), T2, 700, 1.5, "end") +
            _t(100, 122, b, _fs(b, 110, 40), "#fff", 900, -.5) +
            '<rect x="42" y="132" width="116" height="3" rx="1.5" fill="%s"/>' % T1 +
            _t(100, 146, tr_buyuk(a), 8.5, "#c8cfdc", 700, 2.4) +
            _isik(k, '<rect x="28" y="50" width="144" height="100" rx="14"/>') + '</g></g>')


def r_kurdele(u, b, a, h, o):
    k = "kr-kurdele"
    return (_rgrad(k + "-g", T2, T1) +
            '<g class="kr-sallan" style="transform-origin:100px 92px">'
            '<path d="M74 118 L54 192 L72 180 L84 196 L100 130 Z" fill="%s"/><path d="M126 118 L146 192 L128 180 L116 196 L100 130 Z" fill="%s"/>' % (L2, L1) +
            '<path d="M74 118 L54 192 L60 188 L80 120 Z" fill="%s"/><path d="M126 118 L146 192 L140 188 L120 120 Z" fill="%s"/>' % (T1, T1) +
            '<path d="%s" fill="%s"/>' % (_dalga(100, 92, 80, 5, 32), T3) +
            '<path d="%s" fill="%s"/>' % (_dalga(100, 92, 70, 4, 32), T1) +
            '<circle cx="100" cy="92" r="58" fill="url(#%s-g)"/><circle cx="100" cy="92" r="52" fill="none" stroke="#fff" stroke-width="1.6" stroke-dasharray="1 3.4"/>' % k +
            _uc(u, b, a, 92, INK, INK, INK, 84, 36, 11) + '</g>')


def r_patlama(u, b, a, h, o):
    k = "kr-patlama"
    return ('<g class="kr-don"><polygon points="%s" fill="%s"/></g>' % (_yildiz(100, 100, 96, 80, 22), T1) +
            '<polygon points="%s" fill="#fff"/>' % _yildiz(100, 100, 80, 70, 22, math.pi / 22) +
            '<g class="kr-nabiz">' + _uc(u, b, a, 100, L1, T1, L1, 100, 44, 13) + '</g>')


def r_madalya(u, b, a, h, o):
    k = "kr-madalya"
    nok = "".join('<circle cx="%.1f" cy="%.1f" r="2.3" fill="#fff" fill-opacity=".85"/>' % (100 + 60 * math.sin(i * math.pi / 12), 118 - 60 * math.cos(i * math.pi / 12)) for i in range(24))
    return (_rgrad(k + "-g", T2, T3) +
            '<g class="kr-sallan" style="transform-origin:100px 0px">'
            '<path d="M62 0 L94 58 L80 64 L48 0 Z" fill="%s"/><path d="M138 0 L106 58 L120 64 L152 0 Z" fill="%s"/>' % (L2, L1) +
            '<path d="M62 0 L70 0 L98 54 L94 58 Z" fill="%s"/><path d="M138 0 L130 0 L102 54 L106 58 Z" fill="%s"/>' % (T1, T1) +
            '<rect x="86" y="50" width="28" height="16" rx="3" fill="%s"/>' % T3 +
            '<circle cx="100" cy="118" r="70" fill="url(#%s-g)"/><circle cx="100" cy="118" r="70" fill="none" stroke="%s" stroke-width="3"/>' % (k, T3) + nok +
            '<circle cx="100" cy="118" r="50" fill="%s"/>' % L1 +
            _uc(u, b, a, 118, T2, "#fff", T2, 80, 34, 10) +
            _isik(k, '<circle cx="100" cy="118" r="70"/>') + '</g>')


def r_kalkan(u, b, a, h, o):
    k = "kr-kalkan"
    yol = "M100 10 L172 32 L172 98 Q172 158 100 192 Q28 158 28 98 L28 32 Z"
    return (_grad(k + "-g", L2, L1) +
            '<g class="kr-nabiz"><path d="%s" fill="url(#%s-g)"/>' % (yol, k) +
            '<path d="M100 22 L162 41 L162 98 Q162 150 100 180 Q38 150 38 98 L38 41 Z" fill="none" stroke="%s" stroke-width="2"/>' % T1 +
            '<path d="M38 41 L100 22 L162 41 L162 70 L38 70 Z" fill="%s"/>' % T1 +
            _t(100, 58, tr_buyuk(u), _fs(tr_buyuk(u), 100, 14, .66), INK, 800, 2) +
            _t(100, 120, b, _fs(b, 100, 42), "#fff", 900, -.5) +
            _t(100, 146, tr_buyuk(a), _fs(tr_buyuk(a), 84, 12, .66), T2, 800, 2) +
            '<polygon points="%s" fill="%s"/>' % (_yildiz(100, 164, 6, 2.6, 5), T2) +
            _isik(k, '<path d="%s"/>' % yol) + '</g>')


def r_altigen(u, b, a, h, o):
    k = "kr-altigen"

    def hx(r):
        return " ".join("%.1f,%.1f" % (100 + r * math.cos(math.pi / 3 * i), 100 + r * math.sin(math.pi / 3 * i)) for i in range(6))
    return (_rgrad(k + "-g", T2, T1) +
            '<g class="kr-cevir"><polygon points="%s" fill="%s"/>' % (hx(94), L1) +
            '<polygon points="%s" fill="url(#%s-g)"/>' % (hx(84), k) +
            '<polygon points="%s" fill="none" stroke="%s" stroke-width="1.4"/>' % (hx(72), L1) +
            _uc(u, b, a, 100, L1, INK, L1, 104, 44, 13) + '</g>')


def r_bilet(u, b, a, h, o):
    k = "kr-bilet"
    yol = "M20 62 H180 V88 A12 12 0 0 0 180 112 V138 H20 V112 A12 12 0 0 0 20 88 Z"
    return ('<g class="kr-titre"><g transform="rotate(-7 100 100)"><path d="%s" fill="#fff"/>' % yol +
            '<path d="M20 62 H64 V138 H20 V112 A12 12 0 0 0 20 88 Z" fill="%s"/>' % T1 +
            '<line x1="64" y1="66" x2="64" y2="134" stroke="#fff" stroke-width="2" stroke-dasharray="4 4"/>' +
            '<text x="42" y="100" text-anchor="middle" font-family="%s" font-weight="800" font-size="11" letter-spacing="2" fill="#fff" style="font-stretch:86%%" '
            'transform="rotate(-90 42 100)" dominant-baseline="middle">%s</text>' % (FONT, _e(tr_buyuk(u))) +
            _t(122, 112, b, _fs(b, 96, 40), L1, 900, -.5) +
            _t(122, 128, tr_buyuk(a), _fs(tr_buyuk(a), 96, 11, .66), T3, 800, 2) +
            _t(122, 82, "KAMPANYA", 8, "#8a90a0", 700, 2.4) + '</g></g>')


def r_balon(u, b, a, h, o):
    k = "kr-balon"
    return ('<g class="kr-zipla"><path d="M100 18 C150 18 184 48 184 92 C184 136 150 164 102 164 C92 164 84 163 76 161 L44 184 L52 150 C30 138 16 118 16 92 C16 48 50 18 100 18 Z" fill="%s"/>' % T1 +
            '<path d="M100 28 C144 28 174 54 174 92" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="3" stroke-linecap="round"/>' +
            _uc(u, b, a, 92, "#fff", INK, "#fff", 120, 46, 14) + '</g>')


def r_pul(u, b, a, h, o):
    k = "kr-pul"
    dis = 18
    del_ = "".join('<circle cx="%d" cy="%d" r="5.2"/>' % (x, y) for x in range(dis, 201 - dis + 1, 14) for y in (dis, 200 - dis)) + \
        "".join('<circle cx="%d" cy="%d" r="5.2"/>' % (x, y) for y in range(dis, 201 - dis + 1, 14) for x in (dis, 200 - dis))
    return ('<mask id="%s-m"><rect width="200" height="200" fill="#fff"/><g fill="#000">%s</g></mask>' % (k, del_) +
            '<g class="kr-suz"><g transform="rotate(5 100 100)"><rect x="18" y="18" width="164" height="164" fill="#fff" mask="url(#%s-m)"/>' % k +
            '<rect x="32" y="32" width="136" height="136" fill="%s"/>' % L1 +
            '<rect x="38" y="38" width="124" height="124" fill="none" stroke="%s" stroke-width="1.4"/>' % T1 +
            _uc(u, b, a, 98, T2, "#fff", T2, 104, 44, 13) +
            '<g fill="none" stroke="%s" stroke-width="1.6" stroke-opacity=".55" class="kr-damga-iz">' % "#c3c8d4" +
            '<circle cx="166" cy="34" r="20"/><path d="M128 26 q8 -5 16 0 t16 0 t16 0 t16 0 M128 35 q8 -5 16 0 t16 0 t16 0 t16 0"/></g></g></g>')


def r_elmas(u, b, a, h, o):
    k = "kr-elmas"
    return (_rgrad(k + "-g", T2, T1) +
            '<g class="kr-nabiz"><polygon points="100,6 194,100 100,194 6,100" fill="%s"/>' % L1 +
            '<polygon points="100,18 182,100 100,182 18,100" fill="url(#%s-g)"/>' % k +
            '<polygon points="100,32 168,100 100,168 32,100" fill="none" stroke="%s" stroke-width="1.3"/>' % L1 +
            _uc(u, b, a, 100, L1, INK, L1, 90, 40, 11.5) +
            _isik(k, '<polygon points="100,18 182,100 100,182 18,100"/>') + '</g>')


def r_cerceve(u, b, a, h, o):
    k = "kr-cerceve"
    n = 24
    lamba = "".join('<circle class="kr-lamba" style="animation-delay:%.2fs" cx="%.1f" cy="%.1f" r="4.6"/>' % (
        -i * 1.6 / n, 100 + 84 * math.sin(2 * math.pi * i / n), 100 - 84 * math.cos(2 * math.pi * i / n)) for i in range(n))
    return (_grad(k + "-g", L2, L1) +
            '<circle cx="100" cy="100" r="96" fill="url(#%s-g)"/><circle cx="100" cy="100" r="96" fill="none" stroke="%s" stroke-width="3"/>' % (k, T1) +
            '<g fill="%s">%s</g>' % (T2, lamba) +
            '<circle cx="100" cy="100" r="70" fill="none" stroke="#fff" stroke-opacity=".18"/>' +
            _uc(u, b, a, 100, T2, "#fff", T2, 108, 46, 13))


def r_lastik(u, b, a, h, o):
    k = "kr-lastik"
    return ('<filter id="%s-f" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7"/>'
            '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.4 1.55"/><feComposite in="SourceGraphic" operator="in"/></filter>' % k +
            '<g class="kr-bas"><g transform="rotate(-12 100 100)" filter="url(#%s-f)">' % k +
            '<rect x="18" y="52" width="164" height="96" rx="10" fill="none" stroke="%s" stroke-width="5"/>' % T1 +
            '<rect x="27" y="61" width="146" height="78" rx="5" fill="none" stroke="%s" stroke-width="1.6"/>' % T1 +
            _t(100, 82, tr_buyuk(u), _fs(tr_buyuk(u), 120, 13, .7), T1, 800, 3) +
            _t(100, 116, b, _fs(b, 130, 34), T1, 900, 0) +
            _t(100, 132, tr_buyuk(a), _fs(tr_buyuk(a), 120, 11, .7), T1, 800, 3) + '</g></g>')


def r_kose(u, b, a, h, o):
    k = "kr-kose"
    return ('<g class="kr-sallan" style="transform-origin:100px 190px"><g transform="rotate(-5 100 100)">'
            '<path d="M24 24 H142 L176 58 V176 H24 Z" fill="#fff"/>'
            '<path d="M142 24 L176 58 H150 Q142 58 142 50 Z" fill="%s"/>' % T1 +
            '<path d="M142 24 L176 58 L172 60 Z" fill="#000" fill-opacity=".12"/>'
            '<rect x="24" y="150" width="152" height="26" fill="%s"/>' % L1 +
            _t(100, 68, tr_buyuk(u), _fs(tr_buyuk(u), 96, 14, .66), T1, 800, 2) +
            _t(100, 124, b, _fs(b, 124, 48), L1, 900, -1) +
            _t(100, 168, tr_buyuk(a), _fs(tr_buyuk(a), 130, 12, .66), "#fff", 800, 2.4) + '</g></g>')


def r_cip(u, b, a, h, o):
    k = "kr-cip"
    fb = _fs(b, 58, 26)
    return ('<g class="kr-suz"><rect x="6" y="64" width="188" height="72" rx="36" fill="%s"/>' % L1 +
            '<rect x="6" y="64" width="188" height="72" rx="36" fill="none" stroke="#fff" stroke-opacity=".15"/>'
            '<circle class="kr-dalga" cx="42" cy="100" r="30" fill="none" stroke="%s" stroke-width="3"/>' % T1 +
            '<circle cx="42" cy="100" r="30" fill="%s"/>' % T1 +
            _t(42, 100 + fb * .36, b, fb, INK, 900, -.6) +
            _t(84, 96, tr_buyuk(u), _fs(tr_buyuk(u), 96, 13, .66), "#fff", 800, 1.6, "start") +
            _t(84, 116, tr_buyuk(a), _fs(tr_buyuk(a), 96, 13, .66), T2, 800, 1.6, "start") + '</g>')


def r_yildizli(u, b, a, h, o):
    k = "kr-yildizli"
    yl = "".join('<polygon class="kr-parla" style="animation-delay:%.2fs" points="%s"/>' % (
        i * .18, _yildiz(100 + 80 * math.sin(2 * math.pi * i / 16), 100 - 80 * math.cos(2 * math.pi * i / 16), 6, 2.5, 5)) for i in range(16))
    return (_grad(k + "-g", L2, L1) +
            '<circle cx="100" cy="100" r="96" fill="url(#%s-g)"/>' % k +
            '<circle cx="100" cy="100" r="91" fill="none" stroke="%s" stroke-width="2"/>' % T1 +
            '<circle cx="100" cy="100" r="68" fill="none" stroke="%s" stroke-width="1.2"/>' % T1 +
            '<g fill="%s">%s</g>' % (T2, yl) +
            '<g class="kr-nabiz">' + _uc(u, b, a, 100, T2, "#fff", T2, 100, 44, 13) + '</g>')


def r_gunes(u, b, a, h, o):
    k = "kr-gunes"
    isin = "".join('<path d="M100 2 L106 26 L94 26 Z" transform="rotate(%d 100 100)"/>' % (i * 15) for i in range(24))
    return (_rgrad(k + "-g", T2, T1) +
            '<g class="kr-don" fill="%s">%s</g>' % (T1, isin) +
            '<circle cx="100" cy="100" r="72" fill="%s"/><circle cx="100" cy="100" r="66" fill="url(#%s-g)"/>' % (L1, k) +
            '<g class="kr-nabiz">' + _uc(u, b, a, 100, INK, INK, INK, 98, 42, 12) + '</g>')


def r_fis(u, b, a, h, o):
    k = "kr-fis"
    zz = " ".join("%d,%d" % (40 + i * 8, 186 if i % 2 == 0 else 178) for i in range(16))
    return ('<g class="kr-suz"><g transform="rotate(4 100 100)">'
            '<polygon points="40,14 160,14 160,182 %s 40,182" fill="#fff"/>' % zz +
            _t(100, 38, "KAMPANYA FİŞİ", 9, "#8a90a0", 600, 1.6, fam=MONO) +
            '<line x1="52" y1="50" x2="148" y2="50" stroke="#cfd3dd" stroke-width="1.4" stroke-dasharray="3 3"/>' +
            _t(100, 72, tr_buyuk(u), _fs(tr_buyuk(u), 96, 14, .66), L1, 700, 1.2, fam=MONO) +
            _t(100, 118, b, _fs(b, 104, 42), T1, 900, -.5) +
            _t(100, 142, tr_buyuk(a), _fs(tr_buyuk(a), 96, 13, .66), L1, 700, 1.2, fam=MONO) +
            '<line x1="52" y1="154" x2="148" y2="154" stroke="#cfd3dd" stroke-width="1.4" stroke-dasharray="3 3"/>' +
            "".join('<rect x="%d" y="160" width="%d" height="12" fill="%s"/>' % (56 + i * 6, 2 if i % 3 else 3, L1) for i in range(15)) + '</g></g>')


def r_yatay(u, b, a, h, o):
    k = "kr-yatay"
    yol = "M48 54 H178 Q188 54 188 64 V136 Q188 146 178 146 H48 L14 100 Z"
    return (_grad(k + "-g", L2, L1) +
            '<g class="kr-sallan" style="transform-origin:34px 100px"><g transform="rotate(-9 100 100)">'
            '<path d="%s" fill="url(#%s-g)"/>' % (yol, k) +
            '<circle cx="38" cy="100" r="7" fill="#fff"/><circle cx="38" cy="100" r="7" fill="none" stroke="%s" stroke-width="2.4"/>' % T1 +
            '<line x1="58" y1="64" x2="58" y2="136" stroke="%s" stroke-width="2"/>' % T1 +
            _t(122, 84, tr_buyuk(u), _fs(tr_buyuk(u), 100, 13, .66), T2, 800, 2) +
            _t(122, 120, b, _fs(b, 106, 40), "#fff", 900, -.5) +
            _t(122, 136, tr_buyuk(a), _fs(tr_buyuk(a), 100, 10.5, .66), "#c8cfdc", 700, 2) +
            _isik(k, '<path d="%s"/>' % yol) + '</g></g>')


def r_halka(u, b, a, h, o):
    k = "kr-halka"
    r = 82
    c = 2 * math.pi * r
    dolu = c * max(.05, min(1, o / 100.0))
    return ('<circle cx="100" cy="100" r="96" fill="%s"/>' % L1 +
            '<circle cx="100" cy="100" r="%d" fill="none" stroke="#ffffff" stroke-opacity=".14" stroke-width="12"/>' % r +
            '<g transform="rotate(-90 100 100)"><circle class="kr-dol" cx="100" cy="100" r="%d" fill="none" stroke="%s" stroke-width="12" stroke-linecap="round" '
            'stroke-dasharray="%.1f %.1f" style="--kr-c:%.1f"/></g>' % (r, T1, dolu, c, dolu) +
            _uc(u, b, a, 100, T2, "#fff", T2, 106, 46, 13))


def r_ekran(u, b, a, h, o):
    k = "kr-ekran"
    nok = '<pattern id="%s-p" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="4" fill="#0a1226"/><circle cx="2" cy="2" r=".9" fill="#1c2a4a"/></pattern>' % k
    fb = _fs(b, 116, 44, .6)
    return (nok + '<g class="kr-suz"><g transform="rotate(-4 100 100)">'
            '<rect x="10" y="36" width="180" height="128" rx="16" fill="%s"/>' % L2 +
            '<rect x="22" y="48" width="156" height="104" rx="8" fill="url(#%s-p)"/>' % k +
            _t(100, 70, tr_buyuk(u), _fs(tr_buyuk(u), 130, 12, .7), "#9fb0d6", 600, 2.4, fam=MONO) +
            '<g class="kr-led">' + _t(100, 108 + fb * .36, b, fb, T1, 800, 0, fam=MONO, stil="filter:drop-shadow(0 0 6px rgba(255,107,0,.7));word-spacing:-.38em") + '</g>' +
            _t(100, 144, tr_buyuk(a), _fs(tr_buyuk(a), 130, 11, .7), "#9fb0d6", 600, 2.4, fam=MONO) +
            '<circle cx="176" cy="44" r="2.4" class="kr-lamba" fill="%s"/>' % T1 + '</g></g>')


def r_sinyal(u, b, a, h, o):
    k = "kr-sinyal"
    return (_rgrad(k + "-g", T2, T1) +
            '<circle class="kr-yay" cx="100" cy="100" r="70" fill="none" stroke="%s" stroke-width="3"/>' % T1 +
            '<circle class="kr-yay kr-yay2" cx="100" cy="100" r="70" fill="none" stroke="%s" stroke-width="3"/>' % T1 +
            '<circle cx="100" cy="100" r="90" fill="none" stroke="%s" stroke-opacity=".45" stroke-width="1.4" stroke-dasharray="2 5"/>' % T2 +
            '<circle cx="100" cy="100" r="72" fill="%s"/><circle cx="100" cy="100" r="66" fill="url(#%s-g)"/>' % (L1, k) +
            '<g class="kr-nabiz">' + _uc(u, b, a, 100, INK, INK, INK, 98, 42, 12) + '</g>')


def r_daire2(u, b, a, h, o):
    """Klasik mühür: çevresinde dönen yazı, ortada lacivert göbek."""
    k = "kr-daire2"
    return (_rgrad(k + "-g", T2, T3) +
            '<circle cx="100" cy="100" r="96" fill="url(#%s-g)"/>' % k +
            '<g class="kr-don-y">' + _cember_yazi(k + "-c", 77, tr_buyuk(h) + " ", 10.5, "#fff", ls=1.6) + '</g>' +
            '<circle cx="100" cy="100" r="62" fill="%s"/><circle cx="100" cy="100" r="56" fill="none" stroke="%s" stroke-width="1.2"/>' % (L1, T2) +
            _uc(u, b, a, 100, T2, "#fff", T2, 84, 36, 10.5))


def r_rozet3(u, b, a, h, o):
    """Kademeli rozet: üç kat tırtıklı kenar, ortada beyaz göbek."""
    k = "kr-rozet3"
    return ('<g class="kr-don-y"><path d="%s" fill="%s"/></g>' % (_dalga(100, 100, 93, 4, 16), L1) +
            '<g class="kr-don"><path d="%s" fill="%s"/></g>' % (_dalga(100, 100, 80, 3.4, 24), T1) +
            '<circle cx="100" cy="100" r="64" fill="#fff"/><circle cx="100" cy="100" r="58" fill="none" stroke="%s" stroke-width="1.4" stroke-dasharray="1 3.6"/>' % T1 +
            '<g class="kr-nabiz">' + _uc(u, b, a, 100, L1, T1, L1, 90, 40, 11.5) + '</g>')


CIZ = {
    "damga": r_damga, "etiket": r_etiket, "takvim": r_takvim, "kart": r_kart, "kurdele": r_kurdele,
    "patlama": r_patlama, "madalya": r_madalya, "kalkan": r_kalkan, "altigen": r_altigen, "bilet": r_bilet,
    "balon": r_balon, "pul": r_pul, "elmas": r_elmas, "cerceve": r_cerceve, "lastik": r_lastik,
    "kose": r_kose, "cip": r_cip, "yildizli": r_yildizli, "gunes": r_gunes, "fis": r_fis,
    "yatay": r_yatay, "halka": r_halka, "ekran": r_ekran, "katman": r_sinyal, "daire2": r_daire2, "rozet3": r_rozet3,
}


def svg(look, ust, buyuk, alt, halka="", oran=50):
    f = CIZ.get(look)
    if not f:
        return ""
    return ('<svg class="kr kr--%s" viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg" role="presentation">%s</svg>' % (
        look, f(ust, buyuk, alt, halka or (ust + " " + buyuk + " " + alt), oran)))
