#!/usr/bin/env python3
"""20 tema ana sayfasını sıfırdan yeni 'dünya' tasarımıyla üretir.
Kaynak içerik: themes/kaynak_yeni/NN.html (metin, görsel, form, ürün verisi korunur).
Çıktı: site/tema-onizleme/yeni/NN/index.html
"""
import re, copy, sys, os
from bs4 import BeautifulSoup

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(KOK, 'themes', 'kaynak_yeni')
OUT = os.path.join(KOK, 'site', 'tema-onizleme', 'yeni')

def ch(name, items, into='', show='', extra=''):
    """items: (etiket, v, f, d, disabled)"""
    b = []
    for it in items:
        lab, v, f, dd, dis = (list(it) + [None] * 5)[:5]
        a = ' data-v="%s"' % (v or lab)
        if f: a += ' data-f="%s"' % f
        if dd: a += ' data-d="%s"' % dd.replace('"', '&quot;')
        if dis: a += ' disabled'
        b.append('<button type="button" aria-pressed="false"%s>%s</button>' % (a, lab))
    at = ' data-ch="%s"' % name
    if into != '': at += ' data-into="%s"' % into
    if show: at += ' data-show="%s"' % show
    return '<div class="ch"%s%s role="group" aria-label="%s">%s</div>' % (at, extra, name, ''.join(b))

# ---------- 20 dünya ----------
W = {}
W['01'] = dict(
    fonts=['Barlow+Condensed:wght@600;700;800', 'Barlow:wght@400;500;600', 'Share+Tech+Mono'],
    fh='"Barlow Condensed",sans-serif', fb='Barlow,sans-serif', fx='"Share Tech Mono",monospace',
    v='--bg:#eef1f3;--ink:#0f1720;--mut:#4d5965;--line:#cfd6dc;--sf:#ffffff;--ac:#ff5a1f;--onac:#fff;--dk:#0f1720;--ondk:#eef1f3;--ac2:#ff8a5c;--hw:800;--ht:-.01em;--rad:6px;--hg:#ff5a1f;--hbtn:#0f1720;--onhbtn:#fff;--hink:#0f1720;--hmut:#3a1607;--flab:#3a1607;--fline:transparent',
    hero='A', hdr='', rec=dict(cards='k-ledger', why='y-rule', whyb='sf', st='s-line', gl='g-film', ab='a-bleed'),
    wg='''<div class="wg wg01"><div class="wg-t">Ekrandaki kod ne diyor?<small>Örnek hata kodları</small></div>
<div class="g01"><svg class="gau" viewBox="0 0 120 70" aria-hidden="true"><path d="M10 64a50 50 0 0 1 100 0" fill="none" stroke="currentColor" stroke-opacity=".18" stroke-width="8"/><path d="M10 64a50 50 0 0 1 72-45" fill="none" stroke="var(--ac)" stroke-width="8"/><line class="ndl" x1="60" y1="64" x2="60" y2="22" stroke="currentColor" stroke-width="3" stroke-linecap="round"/><circle cx="60" cy="64" r="5" fill="currentColor"/></svg><div class="lcd ou" id="k01">Kodu seçin, anlamı burada görünür.</div></div>
''' + ch('marka', [('Vaillant',), ('Demirdöküm',), ('Bosch',), ('ECA',), ('Baymak',)], into='0') +
    ch('kod', [('F28', 'F28 · ateşleme yok', None, '<b>F28</b> Ateşleme yok. Gaz vanası açık mı, faturası ödenmiş mi bakın; açıksa elektrot ya da gaz valfi.'),
               ('F22', 'F22 · düşük basınç', None, '<b>F22</b> Su basıncı düşük. İbre 1–1,5 bar arasında olmalı; dolum musluğundan tamamlayın.'),
               ('F75', 'F75 · basınç sensörü', None, '<b>F75</b> Basınç sensörü ya da sirkülasyon pompası. Usta gerektirir.'),
               ('E10', 'E10 · su yok', None, '<b>E10</b> Tesisatta su yok ya da kaçak var. Kombiyi kapatıp bize yazın.'),
               ('F61', 'F61 · kart', None, '<b>F61</b> Gaz valfi kontrol hatası, çoğunlukla elektronik kart.')], into='1', show='k01') + '</div>',
    css='.wg01{background:#0f1720;color:#eef1f3;--wmut:#9fb0bf;--wline:#34414d}.g01{display:grid;grid-template-columns:120px 1fr;gap:16px;align-items:center}.gau{color:#eef1f3}.ndl{transform-origin:60px 64px;rotate:-20deg;animation:ndl 3.5s cubic-bezier(.3,1.6,.5,1) infinite alternate}@keyframes ndl{to{rotate:8deg}}.lcd{background:#9db88a;color:#14210f;border-radius:6px;padding:12px 14px;min-height:76px;font-size:15px;line-height:1.35;box-shadow:inset 0 2px 6px rgba(0,0,0,.35)}.lcd b{font-size:22px;display:block;font-family:inherit}')

W['02'] = dict(
    fonts=['Urbanist:wght@500;700;800', 'Figtree:wght@400;500;600'],
    fh='Urbanist,sans-serif', fb='Figtree,sans-serif',
    v='--bg:#e9ecef;--ink:#101418;--mut:#55606b;--line:#cdd3d9;--sf:#f7f8f9;--ac:#2b59ff;--onac:#fff;--dk:#101418;--ondk:#eef1f4;--ac2:#ffb000;--hw:800;--rad:18px;--hg:#e9ecef',
    hero='E', hdr='hp', rec=dict(cards='k-rail', why='y-side', whyb='', st='s-big', gl='g-mos', ab=''),
    wg='''<div class="wg wg02"><div class="wg-t">Hangi cihaz?<small>Düğmeyi çevirin</small></div>
<div class="dial"><div class="knob" aria-hidden="true"><i></i></div>''' + ch('cihaz', [('Çamaşır',), ('Bulaşık',), ('Buzdolabı',), ('Fırın',), ('Kurutma',), ('Ocak',)], into='0', show='d02') + '''</div>
<p class="wg-n" id="d02">Seçtiğiniz cihaz servis formuna yazılır.</p>''' + ch('marka', [('Arçelik',), ('Beko',), ('Bosch',), ('Siemens',), ('Vestel',)], into='1') + '</div>',
    css='.wg02{background:#f7f8f9}.dial{position:relative;aspect-ratio:1;max-width:330px;width:100%;margin:6px auto}.dial .ch{position:absolute;inset:0;display:block}.dial .ch button{position:absolute;left:50%;top:50%;translate:-50% -50%;transform:rotate(calc(var(--i)*60deg - 90deg)) translate(132px) rotate(calc(var(--i)*-60deg + 90deg));min-height:38px;padding:0 12px;font-size:14px;background:#fff}.dial .ch button:nth-child(1){--i:0}.dial .ch button:nth-child(2){--i:1}.dial .ch button:nth-child(3){--i:2}.dial .ch button:nth-child(4){--i:3}.dial .ch button:nth-child(5){--i:4}.dial .ch button:nth-child(6){--i:5}.knob{position:absolute;inset:27%;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff,#d9dee3 60%,#b9c1c8);box-shadow:0 18px 30px -12px rgba(0,0,0,.35),inset 0 -6px 12px rgba(0,0,0,.08);transition:rotate .6s cubic-bezier(.3,1.4,.5,1);rotate:var(--kr,-90deg)}.knob i{position:absolute;left:50%;top:8%;width:6px;height:26%;margin-left:-3px;border-radius:3px;background:var(--ac)}.wg02[data-cihaz="Çamaşır"]{--kr:-90deg}.wg02[data-cihaz="Bulaşık"]{--kr:-30deg}.wg02[data-cihaz="Buzdolabı"]{--kr:30deg}.wg02[data-cihaz="Fırın"]{--kr:90deg}.wg02[data-cihaz="Kurutma"]{--kr:150deg}.wg02[data-cihaz="Ocak"]{--kr:210deg}@media(max-width:700px){.dial .ch button{transform:rotate(calc(var(--i)*60deg - 90deg)) translate(118px) rotate(calc(var(--i)*-60deg + 90deg))}}')

W['03'] = dict(
    fonts=['Chakra+Petch:wght@600;700', 'Rubik:wght@400;500;600'],
    fh='"Chakra Petch",sans-serif', fb='Rubik,sans-serif',
    v='--bg:#16191c;--ink:#e9ecef;--mut:#a3adb6;--line:#2f353b;--sf:#1e2226;--ac:#ffd400;--onac:#16191c;--dk:#0d0f11;--ondk:#e9ecef;--ac2:#34b6ff;--hw:700;--rad:4px;--fbg:#ffffff;--fink:#111',
    hero='B', hdr='hd2', rec=dict(cards='k-bento', why='y-rule', whyb='', st='s-line', gl='g-film', ab=''),
    wg='''<div class="wg wg03"><div class="wg-t">Pano<small>Sorunu indirin</small></div><div class="pano">''' +
    ch('ariza', [('Sigorta atıyor', None, None, 'Kaçak akım rölesi ya da aşırı yük. Ortalama varış 45 dk.'), ('Su kaçağı', None, None, 'Cihazla kırmadan tespit. Vanayı kapatın.'), ('Tıkanıklık', None, None, 'Lavabo, gider, rögar. Makineyle açılır.'), ('Priz / aydınlatma', None, None, 'Yanmayan priz, kısa devre, armatür.'), ('Pano yenileme', None, None, 'Eski sigortalar otomatiğe çevrilir.'), ('Musluk / batarya', None, None, 'Damlatan musluk, batarya değişimi.')], into='0', show='d03') +
    '''</div><p class="wg-n" id="d03">Bir şalteri indirin, form doldurulsun.</p></div>''',
    css='.wg03{background:#23282d;color:#e9ecef;border:1px solid #3a4148;--wline:#4a525a;--wmut:#a3adb6}.pano .ch{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.pano .ch button{border-radius:6px;min-height:92px;display:grid;align-content:end;justify-items:start;padding:10px;text-align:left;font-size:13.5px;background:linear-gradient(#2d3338,#262b30);position:relative}.pano .ch button::before{content:"";position:absolute;left:10px;right:10px;top:10px;height:30px;border-radius:4px;background:#11151a;box-shadow:inset 0 2px 4px rgba(0,0,0,.6)}.pano .ch button::after{content:"";position:absolute;left:50%;top:12px;width:22px;height:13px;margin-left:-11px;border-radius:3px;background:#e9ecef;transition:top .25s cubic-bezier(.3,1.4,.5,1)}.pano .ch button[aria-pressed=true]{background:linear-gradient(#3a3200,#2a2400);border-color:#ffd400;color:#ffd400}.pano .ch button[aria-pressed=true]::after{top:25px;background:#ffd400}.hB .wg03{color:#e9ecef}')

W['04'] = dict(
    fonts=['Saira+Condensed:wght@600;700;800', 'Saira:wght@400;500;600'],
    fh='"Saira Condensed",sans-serif', fb='Saira,sans-serif',
    v='--bg:#f1eee9;--ink:#1c1a18;--mut:#5c5650;--line:#d8d1c8;--sf:#e6e0d7;--ac:#d7301a;--onac:#fff;--dk:#24211e;--ondk:#f1eee9;--ac2:#f2b705;--hw:800;--ht:-.01em;--rad:4px;--hg:#24211e;--hink:#f1eee9;--hmut:#c9c0b4;--flab:#c9c0b4;--fline:#45403a;--fbg:#f1eee9;--fink:#1c1a18',
    hero='A', hdr='hd2', rec=dict(cards='k-ledger', why='y-side', whyb='sf', st='s-big', gl='g-mos', ab='a-bleed'),
    wg='''<div class="wg wg04"><div class="wg-t">Plakanız, bakımınız<small>Fiyat önceden</small></div>
<label class="plk"><i>TR</i><input data-into="0" placeholder="35 ABC 123" aria-label="Plaka" maxlength="11"></label>''' +
    ch('km', [('10.000 km', '10.000 km bakımı', '2900'), ('20.000 km', '20.000 km bakımı', '4200'), ('40.000 km', '40.000 km bakımı', '6800'), ('Fren', 'Fren bakımı', '1900'), ('Lastik', 'Lastik değişimi', '800')], into='1') +
    '''<div class="ou"><span class="wg-n">Başlangıç fiyatı</span><br><b data-calc="1,0">0 ₺</b></div></div>''',
    css='.wg04{background:#f1eee9;color:#1c1a18}.plk{display:flex;align-items:stretch;border:2.5px solid #1c1a18;border-radius:7px;overflow:hidden;background:#fff;height:62px}.plk i{font-style:normal;background:#0b3fa8;color:#fff;font:700 15px/1 Saira,sans-serif;display:grid;place-items:end center;padding:0 9px 9px;width:44px}.plk input{border:0;flex:1;min-width:0;font:700 30px/1 "Saira Condensed",sans-serif;letter-spacing:.06em;text-transform:uppercase;padding:0 14px;background:transparent}.plk input:focus{outline:0}.plk:focus-within{box-shadow:0 0 0 4px rgba(215,48,26,.25)}')

W['05'] = dict(
    fonts=['Lexend:wght@300;500;700'], fh='Lexend,sans-serif', fb='Lexend,sans-serif',
    v='--bg:#f2f7fb;--ink:#0b2545;--mut:#4b6382;--line:#d3e0ec;--sf:#ffffff;--ac:#00a37a;--onac:#fff;--dk:#0b2545;--ondk:#eaf3fa;--ac2:#7fe0c4;--hw:700;--ht:-.03em;--rad:22px;--hg:#f2f7fb',
    hero='E', hdr='hc', rec=dict(cards='k-stick', why='y-rule', whyb='dkb', st='s-line', gl='g-mos', ab=''),
    wg='''<div class="wg wg05"><div class="wg-t">Fiyatı şimdi görün<small>Malzeme bizden</small></div>
<div><div class="lb"><span>Alan</span><span data-rv></span></div><input type="range" min="40" max="300" step="5" value="110" data-into="0" data-u=" m²" aria-label="Metrekare"></div>''' +
    ch('oda', [('1+1', None, '1'), ('2+1', None, '1.1'), ('3+1', None, '1.2'), ('4+1', None, '1.35')], into='1') +
    ch('tur', [('Ev', None, '1'), ('Ofis', None, '1.15'), ('İnşaat sonrası', None, '1.6')]) +
    '''<div class="ou"><span class="wg-n">Tahmini tutar</span><br><b data-calc="600,12">0 ₺</b></div></div>''',
    css='.wg05{background:#fff;box-shadow:0 40px 80px -50px rgba(11,37,69,.55)}.wg05 b[data-calc]{color:#00a37a}')

W['06'] = dict(
    fonts=['Big+Shoulders+Display:wght@700;800;900', 'Big+Shoulders+Stencil+Display:wght@800', 'Archivo:wght@400;500;600'],
    fh='"Big Shoulders Display",sans-serif', fb='Archivo,sans-serif', fx='"Big Shoulders Stencil Display",sans-serif',
    v='--bg:#f4ede3;--ink:#1d1a16;--mut:#5e5446;--line:#dccfbd;--sf:#e9dccb;--ac:#ff6a00;--onac:#1d1a16;--dk:#1d1a16;--ondk:#f4ede3;--ac2:#ff9a4d;--hw:900;--ht:-.01em;--rad:4px;--hg:#f4ede3;--h1s:clamp(52px,7.4vw,116px);--h1l:.98',
    hero='C', hdr='', rec=dict(cards='k-rail', why='y-rule', whyb='dkb', st='s-line', gl='g-film', ab='a-bleed'),
    wg='''<div class="wg wg06"><div class="lbl"><span class="stn">KIRILACAK</span><span class="stn s2">BU TARAF ÜSTE</span></div>
<div class="rt"><label><span>Nereden</span><input data-into="0" placeholder="Bornova"></label><svg viewBox="0 0 80 20" aria-hidden="true"><path d="M2 10h70" stroke="currentColor" stroke-width="2" stroke-dasharray="5 5" class="ys"/><path d="M68 4l8 6-8 6" fill="none" stroke="currentColor" stroke-width="2"/></svg><label><span>Nereye</span><input data-into="1" placeholder="Karşıyaka"></label></div>''' +
    ch('ev', [('1+1', None, '9000'), ('2+1', None, '13500'), ('3+1', None, '18500'), ('4+1', None, '24000')]) +
    ch('kat', [('Asansörlü', None, '1'), ('Merdiven', None, '1.15')]) +
    '''<div class="ou"><span class="wg-n">Sabit fiyat, sigortalı taşıma</span><br><b data-calc="1,0">0 ₺</b></div></div>''',
    css='.wg06{background:#c9a77c;color:#1d1a16;border-radius:4px;--wline:#1d1a16;--wmut:#3d3122;background-image:linear-gradient(90deg,transparent 47%,rgba(0,0,0,.08) 47% 53%,transparent 53%);box-shadow:0 40px 70px -40px rgba(29,26,22,.7)}.lbl{display:flex;gap:10px;flex-wrap:wrap}.stn{font:800 26px/1 "Big Shoulders Stencil Display",sans-serif;color:#b3261e;border:3px solid #b3261e;padding:6px 10px 3px;rotate:-3deg;opacity:.85}.stn.s2{rotate:2deg;color:#1d1a16;border-color:#1d1a16;font-size:18px}.rt{display:grid;grid-template-columns:1fr 70px 1fr;gap:10px;align-items:end}.rt label{display:grid;gap:4px}.rt span{font-size:13px;font-weight:600}.rt input{height:48px;border:2px solid #1d1a16;background:#f4ede3;border-radius:4px;padding:0 10px;min-width:0;font-weight:600}.rt svg{height:20px;margin-bottom:14px}.ys{animation:ys 1.2s linear infinite}@keyframes ys{to{stroke-dashoffset:-10}}.wg06 .ch button{border-radius:4px}')

W['07'] = dict(
    fonts=['Bodoni+Moda:opsz,wght@6..96,500;6..96,700', 'Jost:wght@400;500;600'],
    fh='"Bodoni Moda",serif', fb='Jost,sans-serif',
    v='--bg:#f7f5f0;--ink:#151515;--mut:#5a5650;--line:#ddd8cf;--sf:#efebe3;--ac:#b3261e;--onac:#fff;--dk:#151515;--ondk:#f7f5f0;--ac2:#1d4e89;--hw:700;--ht:-.025em;--rad:2px;--hg:#f7f5f0;--hbg:#151515;--hink2:#f7f5f0',
    hero='F', hdr='hc', rec=dict(cards='k-ledger', why='y-side', whyb='', st='s-big', gl='g-mos', ab=''),
    wg='''<div class="wg wg07"><div class="wg-t">Bugünün defteri<small>Boş saatler açık</small></div>''' +
    ch('usta', [('Elif',), ('Murat',), ('Selin',), ('Can',)], into='1') +
    ch('hizmet', [('Saç kesimi',), ('Sakal',), ('Fön',), ('Boya',)], into='0') +
    '<div class="slt">' + ch('saat', [('10:00', 'Bugün 10:00', None, None, 1), ('10:45', 'Bugün 10:45'), ('11:30', 'Bugün 11:30', None, None, 1), ('13:00', 'Bugün 13:00'), ('14:15', 'Bugün 14:15'), ('15:00', 'Bugün 15:00', None, None, 1), ('16:30', 'Bugün 16:30'), ('17:15', 'Bugün 17:15'), ('18:45', 'Bugün 18:45', None, None, 1)], into='2') + '</div></div>',
    css='.wg07{background:#fff;border:1px solid #ddd8cf;box-shadow:none;border-radius:2px;background-image:linear-gradient(#ddd8cf 1px,transparent 1px);background-size:100% 44px;background-position:0 62px}.slt .ch{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.slt .ch button{border-radius:2px;font-variant-numeric:tabular-nums}.wg07 .ch button{border-radius:2px}.hF .wg07{margin-top:6px}')

W['08'] = dict(
    fonts=['Marcellus', 'Mulish:wght@400;500;700'], fh='Marcellus,serif', fb='Mulish,sans-serif',
    v='--bg:#eef0f4;--ink:#2a2433;--mut:#625a6d;--line:#d9dbe3;--sf:#ffffff;--ac:#c76b7e;--onac:#fff;--dk:#2a2433;--ondk:#f3eef3;--ac2:#e7a8b5;--hw:400;--ht:-.01em;--rad:20px;--hg:#eef0f4',
    hero='D', hdr='hp', rec=dict(cards='k-stick', why='y-side', whyb='sf', st='s-line', gl='g-mos', ab=''),
    wg='''<div class="wg wg08"><div class="wg-t">Uygulama menüsü<small>Seans başı</small></div>''' +
    ch('uyg', [('Cilt bakımı', None, '1400'), ('Lazer epilasyon', None, '1900'), ('Kalıcı makyaj', None, '3500'), ('Hydrafacial', None, '2200')], into='0') +
    '''<div class="lb"><span>Seans sayısı</span></div><div style="display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap"><div class="stp" data-min="1" data-max="12"><button type="button" data-s="-1" aria-label="Azalt">−</button><span>6</span><button type="button" data-s="1" aria-label="Artır">+</button></div><div class="ou"><b data-calc="0,1">0 ₺</b></div></div></div>''',
    css='.wg08{background:#fff}.wg08 b[data-calc]{color:#c76b7e}')

W['09'] = dict(
    fonts=['Plus+Jakarta+Sans:wght@400;500;700;800', 'DM+Mono:wght@500'], fh='"Plus Jakarta Sans",sans-serif', fb='"Plus Jakarta Sans",sans-serif', fx='"DM Mono",monospace',
    v='--bg:#f5f9fb;--ink:#0d2b3e;--mut:#4c6577;--line:#d5e3eb;--sf:#e8f2f7;--ac:#0077c8;--onac:#fff;--dk:#0d2b3e;--ondk:#eef6fa;--ac2:#5fc3ff;--hw:800;--ht:-.035em;--rad:14px;--hg:#f5f9fb',
    hero='E', hdr='', rec=dict(cards='k-bento', why='y-rule', whyb='sf', st='s-line', gl='g-film', ab='a-bleed'),
    wg='''<div class="wg wg09"><div class="wg-t">Açık muayene saatleri<small>Bu hafta</small></div>''' +
    ch('tedavi', [('Kontrol',), ('Dolgu',), ('Diş taşı',), ('Implant',), ('Ortodonti',)], into='0') +
    '<div class="wk"><span>Salı</span><span>Çarşamba</span><span>Perşembe</span>' +
    ch('saat', [('09:30', 'Salı 09:30', None, None, 1), ('09:30', 'Çarşamba 09:30'), ('09:30', 'Perşembe 09:30'), ('11:00', 'Salı 11:00'), ('11:00', 'Çarşamba 11:00', None, None, 1), ('11:00', 'Perşembe 11:00'), ('14:30', 'Salı 14:30'), ('14:30', 'Çarşamba 14:30'), ('14:30', 'Perşembe 14:30', None, None, 1), ('16:00', 'Salı 16:00', None, None, 1), ('16:00', 'Çarşamba 16:00'), ('16:00', 'Perşembe 16:00')], into='2') + '</div></div>',
    css='.wg09{background:#fff}.wk{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.wk>span{font-size:13px;font-weight:700;color:#4c6577;text-align:center}.wk .ch{grid-column:1/-1;display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.wk .ch button{border-radius:10px;font-family:"DM Mono",monospace}')

W['10'] = dict(
    fonts=['Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800'], fh='"Bricolage Grotesque",sans-serif', fb='"Bricolage Grotesque",sans-serif',
    v='--bg:#e7f0e8;--ink:#1c281d;--mut:#4d5d4e;--line:#c9d8ca;--sf:#f6faf5;--ac:#ff7a3d;--onac:#1c281d;--dk:#1c281d;--ondk:#eef5ee;--ac2:#ffb08a;--hw:800;--ht:-.035em;--rad:24px;--hg:#e7f0e8',
    hero='E', hdr='hp', rec=dict(cards='k-rail', why='y-rule', whyb='dkb', st='s-big', gl='g-mos', ab=''),
    wg='''<div class="wg wg10"><div class="wg-t">Dostunuz kim?<small>Size uygun randevu</small></div>''' +
    ch('tur', [('Kedi',), ('Köpek',), ('Kuş',), ('Tavşan',)]) +
    ch('ihtiyac', [('Aşı', None, None, 'Aşı karnesine işlenir, bir sonraki aşı tarihi SMS ile hatırlatılır.'), ('Muayene', None, None, 'Genel muayene, kilo ve diş kontrolü; ortalama 20 dakika.'), ('Kısırlaştırma', None, None, 'Ameliyat öncesi kan tahlili ve aynı gün taburcu.'), ('Tıraş', None, None, 'Banyo, tarama ve tırnak bakımı dahil.')], show='d10') +
    '<p class="wg-n" id="d10">Bir ihtiyaç seçin.</p><a class="b p go" href="randevu.html">Randevu al</a></div>',
    css='.wg10{background:#fff;border-radius:28px}.wg10 .ch button{min-height:52px;font-size:16px}')

W['11'] = dict(
    fonts=['Young+Serif', 'Instrument+Sans:wght@400;500;600'], fh='"Young Serif",serif', fb='"Instrument Sans",sans-serif',
    v='--bg:#f3f5ec;--ink:#1d2b1f;--mut:#516052;--line:#d6dccb;--sf:#e8eddc;--ac:#3f7d20;--onac:#fff;--dk:#1d2b1f;--ondk:#eef2e6;--ac2:#e2a33c;--hw:400;--ht:-.02em;--rad:14px;--hg:#f3f5ec',
    hero='C', hdr='hc', rec=dict(cards='k-stick', why='y-side', whyb='', st='s-line', gl='g-mos', ab='a-bleed'),
    wg='''<div class="wg wg11"><div class="wg-t">Tabağınız nasıl olsun?<small>Hedefe göre oran</small></div><div class="tb11"><div class="tbk" aria-hidden="true"></div><ul class="lg11"><li><i class="c1"></i>Sebze</li><li><i class="c2"></i>Protein</li><li><i class="c3"></i>Tahıl</li><li><i class="c4"></i>Yağ</li></ul></div>''' +
    ch('hedef', [('Kilo vermek',), ('Kilo almak',), ('Dengeli beslenmek',), ('Sporcu',)], into='0') +
    ch('bicim', [('Online',), ('Yüz yüze',)], into='1') + '</div>',
    css='.wg11{background:#fff}.tb11{display:grid;grid-template-columns:150px 1fr;gap:18px;align-items:center}.tbk{aspect-ratio:1;border-radius:50%;--a:45%;--b:70%;--c:92%;background:conic-gradient(#6aa84f 0 var(--a),#c0504d 0 var(--b),#e2a33c 0 var(--c),#7d6b5d 0);box-shadow:0 0 0 10px #fff,0 0 0 12px #d6dccb,0 20px 30px -14px rgba(0,0,0,.35);transition:--a .6s,--b .6s,--c .6s}@property --a{syntax:"<percentage>";inherits:false;initial-value:45%}@property --b{syntax:"<percentage>";inherits:false;initial-value:70%}@property --c{syntax:"<percentage>";inherits:false;initial-value:92%}.wg11[data-hedef="Kilo vermek"] .tbk{--a:55%;--b:82%;--c:95%}.wg11[data-hedef="Kilo almak"] .tbk{--a:30%;--b:58%;--c:88%}.wg11[data-hedef="Sporcu"] .tbk{--a:35%;--b:70%;--c:93%}.lg11{list-style:none;margin:0;padding:0;display:grid;gap:8px}.lg11 i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:8px}.c1{background:#6aa84f}.c2{background:#c0504d}.c3{background:#e2a33c}.c4{background:#7d6b5d}')

W['12'] = dict(
    fonts=['Instrument+Serif:ital@0;1', 'Instrument+Sans:wght@400;500;600'], fh='"Instrument Serif",serif', fb='"Instrument Sans",sans-serif',
    v='--bg:#e8edee;--ink:#1e2a33;--mut:#55636d;--line:#cfd8db;--sf:#f4f6f6;--ac:#3f6e7f;--onac:#fff;--dk:#1e2a33;--ondk:#edf1f2;--ac2:#9cc3cf;--hw:400;--ht:-.015em;--rad:18px;--hg:#e8edee;--h1s:clamp(48px,6.6vw,104px);--h1l:1',
    hero='D', hdr='hc', rec=dict(cards='k-ledger', why='y-side', whyb='sf', st='s-big', gl='g-film', ab=''),
    wg='''<div class="wg wg12"><div class="nf" data-nefes><b>Nefes al</b></div>''' +
    ch('tur', [('Bireysel',), ('Çift',), ('Ergen',), ('Online',)], into='0') + '<p class="wg-n">Önce bir nefes. Sonra görüşme türünü seçin.</p></div>',
    css='.wg12{background:transparent;box-shadow:none;padding:0;justify-items:start}.nf{width:150px;aspect-ratio:1;border-radius:50%;display:grid;place-items:center;background:radial-gradient(circle,#9cc3cf,#3f6e7f);color:#fff;font:400 22px/1 "Instrument Serif",serif;transition:scale 4s ease-in-out;scale:.8}.nf[data-f="0"]{scale:1.08}.nf[data-f="1"]{scale:1.08}.nf[data-f="2"]{scale:.8;transition-duration:6s}')

W['13'] = dict(
    fonts=['Anton', 'Work+Sans:wght@400;500;600'], fh='Anton,sans-serif', fb='"Work Sans",sans-serif',
    v='--bg:#1b1d1f;--ink:#f1f0ec;--mut:#a9a8a2;--line:#33363a;--sf:#232629;--ac:#ff3b30;--onac:#fff;--dk:#111214;--ondk:#f1f0ec;--ac2:#ffcc00;--hw:400;--ht:0;--rad:6px;--fbg:#ffffff;--fink:#111;--h1s:clamp(64px,10vw,172px);--h1l:1',
    hero='B', hdr='hd2', rec=dict(cards='k-bento', why='y-rule', whyb='', st='s-line', gl='g-film', ab='a-bleed'),
    wg='''<div class="wg wg13"><div class="wg-t">Haftalık program<small>Bir derse dokunun</small></div><div class="tt"><span></span><span>Pzt</span><span>Çar</span><span>Cum</span>''' +
    ch('ders', [('<s>07:30</s>Reformer', 'Reformer', None, None), ('<s>07:30</s>Mat', 'Mat pilates'), ('<s>07:30</s>Reformer', 'Reformer'), ('<s>18:00</s>Fonksiyonel', 'Fonksiyonel'), ('<s>18:00</s>Reformer', 'Reformer', None, None, 1), ('<s>18:00</s>Mobilite', 'Mobilite'), ('<s>19:30</s>Mat', 'Mat pilates'), ('<s>19:30</s>Fonksiyonel', 'Fonksiyonel'), ('<s>19:30</s>Reformer', 'Reformer')], into='0') + '</div></div>',
    css='.wg13{background:#f1f0ec;color:#1b1d1f;--wline:#cfcdc6;--wmut:#5f5e59}.tt{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.tt>span{font:400 18px/1 Anton,sans-serif;text-align:center}.tt>span:first-child{display:none}.tt .ch{grid-column:1/-1;display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.tt .ch button{border-radius:4px;min-height:60px;display:grid;align-content:center;font-size:14px;line-height:1.1;padding:6px}.tt .ch button s{text-decoration:none;font-size:12px;opacity:.7;display:block}.wg13 .ch button[aria-pressed=true]{background:#ff3b30;border-color:#ff3b30}')

W['14'] = dict(
    fonts=['Italiana', 'Hanken+Grotesk:wght@400;500;600'], fh='Italiana,serif', fb='"Hanken Grotesk",sans-serif',
    v='--bg:#ffffff;--ink:#141414;--mut:#5c5c5c;--line:#e3e3e3;--sf:#f4f3f1;--ac:#141414;--onac:#fff;--dk:#141414;--ondk:#f4f3f1;--ac2:#8b5e34;--hw:400;--ht:-.01em;--rad:0px;--hg:#ffffff;--br:0;--h1s:clamp(60px,10.5vw,170px);--h1l:.9',
    hero='F', hdr='hc', rec=dict(cards='k-rail', why='y-rule', whyb='', st='s-line', gl='g-mos', ab='a-bleed'),
    wg='PRODUCT', css='.wg14{background:#f4f3f1;border-radius:0;box-shadow:none}.wg14 .ch button{border-radius:0}.pim{aspect-ratio:4/5;overflow:hidden;background:#e9e7e3}.pim img{width:100%;height:100%;object-fit:cover}')

W['15'] = dict(
    fonts=['Gilda+Display', 'Karla:wght@400;500;700'], fh='"Gilda Display",serif', fb='Karla,sans-serif',
    v='--bg:#f5f1ec;--ink:#14301f;--mut:#4f6356;--line:#ddd5ca;--sf:#ebe4da;--ac:#14301f;--onac:#f5f1ec;--dk:#14301f;--ondk:#f5f1ec;--ac2:#f28cae;--hw:400;--ht:-.015em;--rad:16px;--hg:#f5f1ec',
    hero='D', hdr='', rec=dict(cards='k-stick', why='y-rule', whyb='dkb', st='s-big', gl='g-mos', ab=''),
    wg='''<div class="wg wg15"><div class="wg-t">Buketinizi kurun<small>Dal başı fiyat</small></div>''' +
    ch('cicek', [('Gül', None, '65'), ('Lale', None, '45'), ('Papatya', None, '30'), ('Orkide', None, '220'), ('Şakayık', None, '120')]) +
    '''<div><div class="lb"><span>Dal sayısı</span><span data-rv></span></div><input type="range" min="5" max="51" step="2" value="15" aria-label="Dal sayısı"></div><div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap"><div class="ou"><b data-calc="0,1">0 ₺</b></div><button type="button" class="b p" data-sepet="Özel buket">Sepete ekle</button></div></div>''',
    css='.wg15{background:#fff}.wg15 .ch button[aria-pressed=true]{background:#f28cae;border-color:#f28cae;color:#14301f}')

W['16'] = dict(
    fonts=['Yeseva+One', 'Commissioner:wght@400;500;600', 'Caveat:wght@600'], fh='"Yeseva One",serif', fb='Commissioner,sans-serif', fx='Caveat,cursive',
    v='--bg:#efe4d2;--ink:#2b1a10;--mut:#6a5240;--line:#d8c6ab;--sf:#f7efe2;--ac:#1f4e79;--onac:#fff;--dk:#2b1a10;--ondk:#f7efe2;--ac2:#c8742f;--hw:400;--ht:-.01em;--rad:10px;--hg:#efe4d2',
    hero='C', hdr='', rec=dict(cards='k-rail', why='y-side', whyb='', st='s-line', gl='g-mos', ab='a-bleed'),
    wg='''<div class="wg wg16"><div class="cb"><div class="cbt">Bugün fırından</div><ul><li><span>07:00</span>Simit, açma</li><li><span>08:30</span>Peynirli poğaça</li><li><span>11:00</span>Ekşi mayalı ekmek</li><li><span>15:00</span>Tereyağlı kurabiye</li></ul></div>
<div class="lb"><span>Özel pasta · kişi sayısı</span></div><div style="display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap"><div class="stp" data-min="6" data-max="40" data-into="0" data-u=" kişi"><button type="button" data-s="-2" aria-label="Azalt">−</button><span>12</span><button type="button" data-s="2" aria-label="Artır">+</button></div><div class="ou"><b data-calc="300,95">0 ₺</b></div></div>
<label class="lb" style="display:grid;gap:6px">Pasta üstü yazı<input data-into="2" placeholder="İyi ki doğdun Ece" style="height:46px;border:1.5px solid #d8c6ab;border-radius:10px;padding:0 12px;background:#fff"></label></div>''',
    css='.wg16{background:#f7efe2}.cb{background:#2a2c28;color:#f3efe6;border-radius:8px;padding:18px 20px;border:8px solid #8a5a35;box-shadow:inset 0 0 40px rgba(0,0,0,.5)}.cbt{font:600 30px/1 Caveat,cursive;margin-bottom:10px;color:#ffe9b0}.cb ul{list-style:none;margin:0;padding:0;display:grid;gap:6px;font:600 22px/1.2 Caveat,cursive}.cb li{display:flex;gap:14px}.cb li span{opacity:.7;min-width:54px}')

W['17'] = dict(
    fonts=['Red+Hat+Display:wght@500;700;900', 'Red+Hat+Mono:wght@500'], fh='"Red Hat Display",sans-serif', fb='"Red Hat Display",sans-serif', fx='"Red Hat Mono",monospace',
    v='--bg:#f1f3f5;--ink:#0b0f14;--mut:#4f5a66;--line:#d7dde3;--sf:#ffffff;--ac:#2f5bff;--onac:#fff;--dk:#0b0f14;--ondk:#eef1f5;--ac2:#7d9bff;--hw:900;--ht:-.035em;--rad:14px;--hg:#0b0f14;--hbg:#0b0f14;--hink2:#eef1f5;--hink:#eef1f5;--hmut:#a7b2bf;--flab:#a7b2bf;--fline:#2a323c;--fbg:#151b22;--fink:#eef1f5',
    hero='A', hdr='hp', rec=dict(cards='k-bento', why='y-side', whyb='sf', st='s-line', gl='g-film', ab=''),
    wg='''<div class="wg wg17"><div class="wg-t">Anında fiyat<small>Orijinal parça</small></div>''' +
    ch('marka', [('iPhone', None, '1.35'), ('Samsung', None, '1.1'), ('Xiaomi', None, '.85'), ('Huawei', None, '.9')], into='0') +
    '<label class="lb" style="display:grid;gap:6px">Model<input data-into="1" placeholder="iPhone 13" style="height:46px;border:1.5px solid #d7dde3;border-radius:10px;padding:0 12px;background:#fff"></label>' +
    ch('ariza', [('Ekran', None, '2600', '1 saatte teslim'), ('Batarya', None, '1300', '45 dakikada teslim'), ('Şarj soketi', None, '900', '1 saatte teslim'), ('Kamera', None, '1700', 'Aynı gün teslim')], into='2', show='d17') +
    '''<div style="display:flex;justify-content:space-between;align-items:end;gap:12px"><div class="ou"><b data-calc="1,0">0 ₺</b></div><span class="wg-n ou" id="d17">Arıza seçin</span></div></div>''',
    css='.wg17{background:#fff;color:#0b0f14;--wmut:#4f5a66}')

W['18'] = dict(
    fonts=['Alfa+Slab+One', 'Zilla+Slab:wght@400;500;700'], fh='"Alfa Slab One",serif', fb='"Zilla Slab",serif',
    v='--bg:#1d1410;--ink:#f3e9dc;--mut:#c2ad96;--line:#3b2c23;--sf:#271b15;--ac:#e4572e;--onac:#fff;--dk:#120c09;--ondk:#f3e9dc;--ac2:#f2b880;--hw:400;--ht:0;--rad:8px;--hg:#1d1410;--fbg:#fff;--fink:#1d1410',
    hero='C', hdr='hd2', rec=dict(cards='k-ledger', why='y-rule', whyb='', st='s-big', gl='g-mos', ab='a-bleed'),
    wg='''<div class="wg wg18"><div class="wg-t">Masanızı ayırın<small>Öğle 11:30 · akşam 23:00</small></div><div class="lb"><span>Kişi</span></div><div class="stp" data-min="1" data-max="20"><button type="button" data-s="-1" aria-label="Azalt">−</button><span>4</span><button type="button" data-s="1" aria-label="Artır">+</button></div>''' +
    ch('saat', [('12:30',), ('13:30',), ('19:00',), ('20:00', None, None, None, 1), ('21:00',)]) + '<a class="b p go" href="rezervasyon.html">Masayı ayır</a></div>',
    css='.wg18{background:#f3e9dc;color:#1d1410;--wline:#cdb9a3;--wmut:#6b5644}')

W['19'] = dict(
    fonts=['Libre+Caslon+Display', 'Libre+Franklin:wght@400;500;600;700'], fh='"Libre Caslon Display",serif', fb='"Libre Franklin",sans-serif',
    v='--bg:#f4f4f2;--ink:#14213d;--mut:#4d5670;--line:#d9dbe0;--sf:#ffffff;--ac:#14213d;--onac:#fff;--dk:#14213d;--ondk:#f4f4f2;--ac2:#e0a100;--hw:400;--ht:-.02em;--rad:6px;--hg:#f4f4f2;--h1s:clamp(56px,8.6vw,140px);--h1l:.95',
    hero='F', hdr='', rec=dict(cards='k-stick', why='y-side', whyb='sf', st='s-line', gl='g-film', ab=''),
    wg='''<div class="wg wg19"><div class="wg-t">Ne arıyorsunuz?</div>''' +
    ch('tip', [('Satılık',), ('Kiralık',)], into='0') + ch('ilce', [('Bornova',), ('Karşıyaka',), ('Buca',), ('Bayraklı',)], into='1') +
    ch('oda', [('1+1',), ('2+1',), ('3+1',), ('4+1',)], into='2') + '<a class="b p go" href="ilanlar.html">İlanları göster</a></div>',
    css='.wg19{background:#fff;border-top:4px solid #e0a100;border-radius:0 0 6px 6px}')

W['20'] = dict(
    fonts=['Overpass:wght@400;600;800;900'], fh='Overpass,sans-serif', fb='Overpass,sans-serif',
    v='--bg:#f2f2f0;--ink:#111;--mut:#555;--line:#d6d6d2;--sf:#ffffff;--ac:#006b3f;--onac:#fff;--dk:#111;--ondk:#f2f2f0;--ac2:#ffcc00;--hw:900;--ht:-.03em;--rad:8px;--fbg:#fff;--h1s:clamp(56px,9vw,150px);--h1l:.9',
    hero='B', hdr='', rec=dict(cards='k-ledger', why='y-rule', whyb='dkb', st='s-line', gl='g-mos', ab='a-bleed'),
    wg='''<div class="wg wg20"><div class="wg-t">Hangi ehliyet?</div>''' +
    ch('sinif', [('B', 'B', None, 'Otomobil · 18 yaş · 16 saat direksiyon'), ('B otomatik', 'B otomatik', None, 'Otomatik vites · 18 yaş · 16 saat'), ('A2', 'A2', None, 'Motosiklet 35 kW · 18 yaş'), ('A', 'A', None, 'Motosiklet · 24 yaş ya da A2 ile 2 yıl'), ('C', 'C', None, 'Kamyon · 21 yaş · B sınıfı gerekli')], into='0', show='d20') +
    '<p class="sg" id="d20">Sınıf seçin</p></div>',
    css='.wg20{background:#006b3f;color:#fff;border:4px solid #fff;outline:2px solid #006b3f;border-radius:12px;--wline:rgba(255,255,255,.5);--wmut:rgba(255,255,255,.8)}.wg20 .ch button{min-width:64px;font-weight:800;font-size:18px}.wg20 .ch button[aria-pressed=true]{background:#ffcc00;border-color:#ffcc00;color:#111}.sg{font-weight:600;font-size:18px}')

CH = {'A': 'hA', 'B': 'hB', 'C': 'hC', 'D': 'hD', 'E': 'hE', 'F': 'hF'}

def font_link(fs):
    return 'https://fonts.googleapis.com/css2?' + '&'.join('family=' + f for f in fs) + '&display=swap'

def urun_wg(s):
    pcs = s.select('.prg .pc')[:3]
    items = []
    for pc in pcs:
        n = pc.get('data-n') or (pc.select_one('h3').get_text(strip=True) if pc.select_one('h3') else 'Ürün')
        p = re.sub(r'\D', '', pc.get('data-p') or '0') or '0'
        im = pc.select_one('img')
        src = im.get('src') if im else ''
        items.append((n, n, p, '<img src="%s" alt="%s">' % (src, n)))
    first = items[0][3] if items else ''
    return ('<div class="wg wg14"><div class="pim" id="p14">%s</div>' % first +
            ch('urun', items, show='p14') + ch('beden', [('S',), ('M',), ('L',), ('XL',)]) +
            '<div style="display:flex;justify-content:space-between;align-items:center;gap:12px"><div class="ou"><b data-calc="1,0">0 ₺</b></div><button type="button" class="b p" data-sepet="Ürün">Sepete ekle</button></div></div>')

def uret(n):
    w = W[n]
    src = open(os.path.join(SRC, n + '.html'), encoding='utf-8').read()
    s = BeautifulSoup(src, 'html.parser')
    head, body = s.head, s.body
    # head: eski stil ve yazı tipi bağlantılarını çıkar
    for l in head.select('link'):
        h = l.get('href', '')
        if 'fonts.googleapis.com/css' in h or h.endswith('.css') or 'canli' in h or 'fonts.gstatic' in h: l.decompose()
    for st in head.select('style'): st.decompose()
    pre = s.new_tag('link', rel='preconnect', href='https://fonts.gstatic.com'); pre['crossorigin'] = ''
    head.append(pre)
    head.append(s.new_tag('link', rel='stylesheet', href=font_link(w['fonts'])))
    head.append(s.new_tag('link', rel='stylesheet', href='../dunya.css?v=3'))
    stl = s.new_tag('style'); stl.string = 'body[data-w]{%s;--fh:%s;--fb:%s;%s}%s' % (w['v'], w['fh'], w['fb'], ('--fx:' + w['fx']) if w.get('fx') else '', w['css'])
    head.append(stl)
    body['data-w'] = n
    for sc in body.select('script'):
        if 'canli' in (sc.get('src') or ''): sc.decompose()
    # telefon numarası görünür yazılmasın
    for a in body.select('a[href^="tel:"]'):
        t = a.get_text(strip=True)
        if re.search(r'\d{3}\s?\d{3}', t): a.string = 'Hemen arayın'
    # üst menü
    hdr = body.select_one('header.top')
    hdr['class'] = ['top'] + ([w['hdr']] if w['hdr'] else [])
    for sp in hdr.select('.hasm'):
        for t in sp.find_all(string=True, recursive=False):
            t.replace_with(t.replace('▾', '').strip())
    # kahraman
    main = body.select_one('main')
    h = main.select_one('section.h')
    h1 = h.select_one('h1'); lead = h.select_one('.lead')
    form = h.select_one('form.fm'); row = h.select_one('.row')
    act = form or row
    vid = h.select_one('video')
    v = str(vid) if vid else ''
    vid2 = v.replace('class="bgv', 'class="bgv') if v else ''
    wg = urun_wg(s) if w['wg'] == 'PRODUCT' else w['wg']
    H1, LD, AC = str(h1), (str(lead) if lead else ''), (str(act) if act else '')
    k = w['hero']
    if k == 'A':
        inner = '<div class="tx">%s%s%s</div><div class="md">%s</div>%s' % (H1, LD, AC, v, wg)
    elif k == 'B':
        inner = '%s<div class="w">%s<div class="bt"><div>%s%s</div>%s</div></div>' % (v, H1, LD, AC, wg)
    elif k == 'C':
        inner = '<div class="w"><div class="tx">%s%s%s</div><div class="ob">%s<div class="ph">%s</div></div></div>' % (H1, LD, AC, wg, v)
    elif k == 'D':
        inner = '<div class="w"><div class="tx">%s%s%s%s</div><div class="fr">%s</div></div>' % (H1, LD, wg, AC, v)
    elif k == 'E':
        inner = '<div class="w g"><div class="tx">%s%s%s</div>%s</div><div class="strip">%s</div>' % (H1, LD, AC, wg, v)
    else:
        inner = '<div class="w">%s<div class="g"><div class="ins">%s</div><div>%s%s</div>%s</div></div>' % (H1, v, LD, AC, wg)
    yeni = BeautifulSoup('<section class="h %s">%s</section>' % (CH[k], inner), 'html.parser')
    h.replace_with(yeni)
    # bölümler
    rec = w['rec']
    for sec in main.find_all('section', recursive=False):
        cl = sec.get('class', [])
        if 'h' in cl: continue
        for hd in sec.select('.hd'):
            hd['class'] = [c for c in hd['class'] if c not in ('num', 'center')]
        for x in sec.select('.sl1'): x['class'] = [c for c in x['class'] if c != 'sl1']
        ek = []
        if sec.select_one('.cards'):
            ek.append(rec['cards'])
            for c in sec.select('.cards'): c['class'] = ['cards']
        if sec.select_one('.zn-g'):
            ek.append(rec['why'])
            if rec['whyb']: cl = [c for c in cl if c not in ('sf',)]; ek.append(rec['whyb'])
        if sec.select_one('.st'):
            ek.append(rec['st']); st = sec.select_one('.st'); st['style'] = '--n:%d' % len(st.find_all('li', recursive=False))
        if sec.select_one('.gl'): ek.append(rec['gl'])
        if sec.select_one('.zn-ab') and rec['ab']: ek.append(rec['ab'])
        if sec.select_one('details'): ek.append('sss')
        sec['class'] = cl + ek
    # footer
    ft = body.select_one('footer')
    cols = ft.select('.fg > div')
    lg = hdr.select_one('a.lg')
    marka = (lg.get('aria-label') if lg else '') or n
    ilk = '<div><a class="lg" href="index.html" aria-label="%s">%s</a>%s</div>' % (marka, ''.join(str(x) for x in lg.contents) if lg else '', ''.join(str(p) for p in cols[0].select('p')) if cols else '')
    digher = ''
    for c in cols[1:]:
        for a in c.select('a'):
            if re.search(r'\d{3}\s?\d{3}', a.get_text()):
                a.string = 'Bizi arayın'; a['href'] = 'tel:+905320000000'
        digher += str(c)
    cp = ft.select_one('.cp')
    yft = BeautifulSoup('<footer class="dwf"><div class="w fg">%s%s</div><div class="w big" aria-hidden="true">%s</div><div class="w cp">%s</div></footer>' % (ilk, digher, marka, cp.decode_contents() if cp else ''), 'html.parser')
    ft.replace_with(yft)
    # betik
    sc = s.new_tag('script', src='../dunya.js?v=2'); sc['defer'] = ''
    body.append(sc)
    html = '<!doctype html>\n' + str(s).replace('<!DOCTYPE html>', '').replace('<!doctype html>', '').lstrip()
    open(os.path.join(OUT, n, 'index.html'), 'w', encoding='utf-8').write(html)

if __name__ == '__main__':
    ns = sys.argv[1:] or sorted(W)
    for n in ns:
        uret(n); print('ok', n)
