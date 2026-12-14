"""Ana sayfanın hareketli parçaları: kendi çizilmiş hareketli simgeler,
giriş videosu, canlı bildirim kartları, kayan sektör şeridi ve betik.
tools/ana_yeni.py tarafından kullanılır. Görünüş: site/v9/ana-canli.css.
Videolar Pexels'in ücretsiz videolarıdır (pexels.com lisansı)."""

def pv(vid, dosya):
    return "https://videos.pexels.com/video-files/%s/%s" % (vid, dosya)


# Giriş videosu: kuaförde saçını kestirirken telefonundan bakan müşteri
GIRIS_VIDEO = (pv(8830231, "8830231-hd_1280_720_25fps.mp4"), pv(8830231, "8830231-sd_960_540_25fps.mp4"))

# Sektör mozaiğinde oynayan kısa videolar (slug -> dosya)
MOZAIK_VIDEO = {
    "oto-servis": pv(33129031, "14120041_640_360_25fps.mp4"),
    "eticaret": pv(7855142, "7855142-sd_640_360_25fps.mp4"),
    "lokanta": pv(4253352, "4253352-sd_338_640_25fps.mp4"),
}

_S = '<svg class="ik ik-%s" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">%s</svg>'

IKON = {
    "takvim": '<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 9.5h17M8 3v4M16 3v4"/><path class="a" pathLength="1" d="M8.5 14.6l2.3 2.3 4.7-4.6"/>',
    "sepet": '<g class="a"><path d="M2.5 4h2.6l2.2 10.5h10.6l2-7.5H6.3"/><circle class="t" cx="9" cy="19" r="1.6"/><circle class="t" cx="17" cy="19" r="1.6"/></g>',
    "kasa": '<path d="M5 14.5c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5M5 14.5c0-1.4 3.1-2.5 7-2.5s7 1.1 7 2.5M5 14.5v4c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5v-4"/><ellipse class="a" cx="12" cy="6" rx="4.5" ry="1.6"/>',
    "grafik": '<path d="M3.5 20.5h17"/><rect class="b b1" x="5.5" y="12" width="3" height="8.5" rx=".5"/><rect class="b b2" x="10.5" y="8" width="3" height="12.5" rx=".5"/><rect class="b b3" x="15.5" y="4.5" width="3" height="16" rx=".5"/>',
    "fis": '<path d="M6 3h12v18l-2-1.4-2 1.4-2-1.4-2 1.4-2-1.4L6 21z"/><path class="a" pathLength="1" d="M9 8h6M9 11.5h6M9 15h3.5"/>',
    "anahtar": '<path class="a" d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
    "site": '<rect x="2.5" y="4" width="19" height="16" rx="2"/><path d="M2.5 8.5h19"/><path class="a" pathLength="1" d="M6.5 12.5h7M6.5 15.5h4.5"/><path class="k" d="M16.5 11.8v4.4"/>',
    "mesaj": '<path d="M4 5h16v11H9l-5 4z"/><circle class="d d1" cx="8.5" cy="10.5" r=".9" fill="currentColor"/><circle class="d d2" cx="12" cy="10.5" r=".9" fill="currentColor"/><circle class="d d3" cx="15.5" cy="10.5" r=".9" fill="currentColor"/>',
    "fatura": '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M9.5 11h6M9.5 14h3.5"/><circle class="a" cx="15.2" cy="17.6" r="2.3"/>',
    "kisi": '<circle cx="9" cy="8" r="3"/><path d="M3.5 19.5c.6-3.2 2.8-5 5.5-5s4.9 1.8 5.5 5"/><g class="a"><circle cx="17" cy="9" r="2.3"/><path d="M15.8 14.6c2.3-.4 4.2 1 4.7 4"/></g>',
    "liste": '<path d="M10 6h10M10 12h10M10 18h10"/><path class="a" pathLength="1" d="M3.5 6l1.4 1.4L7.3 5M3.5 12l1.4 1.4L7.3 11"/><circle cx="5.2" cy="18" r="1"/>',
    "magaza": '<path d="M4.5 11v9.5h15V11"/><path class="a" d="M3 10l2-6h14l2 6c0 1.4-1.1 2.5-2.5 2.5S16 11.4 16 10c0 1.4-1.1 2.5-2.5 2.5h-3C9.1 12.5 8 11.4 8 10c0 1.4-1.1 2.5-2.5 2.5S3 11.4 3 10z"/><path d="M10 20.5v-5h4v5"/>',
    "zil": '<g class="a"><path d="M6 16v-5a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/></g>',
}


def ikon(ad):
    return _S % (ad, IKON[ad])


# Modül listesi için simgeler (ana_yeni.MODUL sırasıyla)
MODUL_IKON = ["site", "takvim", "anahtar", "liste", "sepet", "magaza", "grafik", "fatura", "mesaj", "kisi"]

# Örnek hesaptan akan bildirimler (örnek veriler)
BILDIRIM = [
    ("takvim", "Yeni randevu", "Saç kesimi · bugün 14:30", "siteden"),
    ("sepet", "Siteden sipariş", "2 ürün · 1.240 ₺", "şimdi"),
    ("kasa", "Ödeme alındı", "Kartla · 850 ₺", "1 dk"),
    ("anahtar", "Servis fişi imzalandı", "Kombi bakımı · Usta Mert", "3 dk"),
    ("mesaj", "Hatırlatma gönderildi", "Yarınki randevu için SMS", "5 dk"),
    ("magaza", "Trendyol siparişi", "Stoktan 1 adet düştü", "8 dk"),
]


def video_html():
    d, m = GIRIS_VIDEO
    return ('<video class="ay-vid" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1" '
            'data-src="%s" data-src-m="%s"></video>' % (d, m))


def canli_html():
    li = []
    for n, (ik, bas, alt, zaman) in enumerate(BILDIRIM):
        li.append('<li class="ay-bil"%s>%s<div><b>%s</b><span>%s</span></div><time>%s</time></li>'
                  % (' data-on="1"' if n < 3 else "", ikon(ik), bas, alt, zaman))
    return ('<div class="ay-canli" aria-hidden="true"><p class="ay-canli-b"><i></i>Örnek hesapta son hareketler</p>'
            '<ul>' + "".join(li) + '</ul></div>')


def serit_html(adlar):
    tek = "".join('<li>%s</li>' % a for a in adlar)
    return ('<div class="ay-serit" aria-hidden="true"><div class="ay-serit-i">'
            '<ul>' + tek + '</ul><ul>' + tek + '</ul></div></div>')


def rozet_html():
    yazi = "İLK 6 AY ÜCRETSİZ · KART BİLGİSİ İSTENMEZ · "
    return ('<div class="ay-rozet" aria-hidden="true">'
            '<svg class="ay-rozet-h" viewBox="0 0 160 160"><defs><path id="ay-rz" d="M80 80m-62 0a62 62 0 1 1 124 0a62 62 0 1 1-124 0"/></defs>'
            '<text><textPath href="#ay-rz" textLength="388">' + yazi + '</textPath></text></svg>'
            '<span>İlk</span><b>6 ay</b><span>ücretsiz</span></div>')


BETIK = r'''(function(){var d=document,R=matchMedia("(prefers-reduced-motion: reduce)").matches,
N=navigator.connection,AZ=N&&N.saveData;d.documentElement.classList.add("ay-js");
function io(sec,f,o){if(!("IntersectionObserver" in window)){d.querySelectorAll(sec).forEach(function(e){f(e,true)});return}
var g=new IntersectionObserver(function(es){es.forEach(function(e){f(e.target,e.isIntersecting,g)})},o||{rootMargin:"0px 0px -8% 0px"});
d.querySelectorAll(sec).forEach(function(e){g.observe(e)})}
/* kaydırınca beliren bölümler */
d.querySelectorAll(".ay-bas,.ay-sek li,.ay-mod li,.ay-fiyat a,.ay-adim li,.ay-sss details,.ay-son .ay-w>div,.ay-sahne,.ay-gun-g").forEach(function(e){
var p=e.parentNode,i=Array.prototype.indexOf.call(p.children,e);e.classList.add("ay-r");e.style.setProperty("--g",Math.min(i,8)*70+"ms")});
io(".ay-r",function(e,v,g){if(v){e.classList.add("gor");g&&g.unobserve(e)}});
/* sekme ve tur görselleri önceden yüklenir */
io("[data-ay-sahne],[data-ay-gun]",function(e,v,g){if(!v)return;g&&g.unobserve(e);e.querySelectorAll("img[loading=lazy]").forEach(function(i){i.loading="eager"})},{rootMargin:"600px 0px"});
/* sayaçlar */
io(".ay-olgu b[data-n]",function(e,v,g){if(!v)return;g&&g.unobserve(e);var n=+e.dataset.n;if(R){e.textContent=n;return}
var t0=null;function a(t){t0=t0||t;var k=Math.min(1,(t-t0)/1400);e.textContent=Math.round(n*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(a)}
e.textContent="0";requestAnimationFrame(a)});
/* giriş videosu */
var v=d.querySelector(".ay-vid");if(v&&!R&&!AZ){v.src=innerWidth<700?v.dataset.srcM:v.dataset.src;
v.addEventListener("playing",function(){v.classList.add("oy")});var p=v.play();if(p&&p.catch)p.catch(function(){})}
/* mozaik videoları */
if(!R&&!AZ)io(".ay-sek video",function(e,vv){if(vv){if(!e.src)e.src=e.dataset.src;var p=e.play();if(p&&p.catch)p.catch(function(){})}else if(e.src)e.pause()},{rootMargin:"120px"});
d.querySelectorAll(".ay-sek video").forEach(function(e){e.addEventListener("playing",function(){e.classList.add("oy")})});
/* canlı bildirimler */
var c=d.querySelector(".ay-canli ul");if(c&&!R){setInterval(function(){if(d.hidden)return;var ls=c.children,y=ls[ls.length-1];
c.insertBefore(y,ls[0]);for(var i=0;i<ls.length;i++){if(i<3)ls[i].dataset.on="1";else ls[i].removeAttribute("data-on");ls[i].classList.remove("yeni")}
void y.offsetWidth;y.classList.add("yeni")},3400)}
/* sektör sekmeleri kendiliğinden döner */
var sh=d.querySelector("[data-ay-sahne]");if(sh&&!R){var dur=0,gor=0;sh.addEventListener("pointerdown",function(){dur=1;sh.classList.remove("oto")});
sh.addEventListener("keydown",function(){dur=1;sh.classList.remove("oto")});
io("[data-ay-sahne]",function(e,vv){gor=vv;if(vv&&!dur)sh.classList.add("oto")});
setInterval(function(){if(dur||!gor||d.hidden)return;var bs=sh.querySelectorAll("[role=tab]"),i=0;
bs.forEach(function(b,j){if(b.getAttribute("aria-selected")=="true")i=j});bs[(i+1)%bs.length].click();dur=0;
sh.classList.remove("oto");void sh.offsetWidth;sh.classList.add("oto")},6500)}
/* iş günü turu kendiliğinden ilerler (geniş ekran) */
var gg=d.querySelector("[data-ay-gun]");if(gg&&!R&&innerWidth>980){var gd=0,gv=0;
gg.addEventListener("pointerdown",function(){gd=1;gg.classList.remove("oto")});
io("[data-ay-gun]",function(e,vv){gv=vv;if(vv&&!gd)gg.classList.add("oto")});
setInterval(function(){if(gd||!gv||d.hidden)return;var ls=gg.querySelectorAll("li"),i=0;ls.forEach(function(l,j){if(l.hasAttribute("aria-current"))i=j});
ls[(i+1)%ls.length].querySelector("button").click();gd=0;gg.classList.remove("oto");void gg.offsetWidth;gg.classList.add("oto")},5200)}
})();'''
