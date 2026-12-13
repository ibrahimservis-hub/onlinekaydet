# Ana sayfadaki tema vitrinini (site/index.html <!--tema-vitrin--> ... <!--/tema-vitrin-->) panel/themes.json'dan üretir.
# Çalıştırma: python3 site/build_anasayfa_temalar.py   (depo kökünden)
import json, html as H, os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
T = {t['slug']: t for t in json.load(open(os.path.join(ROOT, 'panel', 'themes.json'), encoding='utf-8'))}
GRUP = [
 ('magaza', 'Mağaza ve e-ticaret', 'Ürün araması girişte, sepet ve ödeme hazır. Panelden girdiğiniz ürünler sitede satışa çıkar.',
  ['n31-neon-eticaret', 'n36-lux-eticaret', 'k9-butik-giyim-vitrin', 'k10-mobilya-forma']),
 ('servis', 'Teknik servis', 'Arıza kaydı, randevu ve servis takibi sitenin içinde. Müşteri kaydının durumunu kendisi görür.',
  ['1-kombi', '10-klima-buz', 'n01-neon-oto-servis', 'n133-lux-telefon-tamir']),
 ('guzellik', 'Kuaför ve güzellik', 'Uzman ve saat seçerek online randevu. Hizmet ve fiyat listesi panelden güncellenir.',
  ['n13-lux-kuafor', 'k6-butik-kuafor', 'n181-lux-estetik-merkezi', 'n187-lux-tirnak-studyo']),
 ('ofis', 'Klinik ve büro', 'Görüşme talebi, uzman tanıtımı ve sık sorulan sorular. Gelen talepler panele kayıt olarak düşer.',
  ['n79-lux-dis-klinigi', 'n91-lux-avukat', 'n97-lux-muhasebe', 'n121-lux-emlakci']),
 ('yemek', 'Yeme içme ve etkinlik', 'Menü, sipariş ve rezervasyon talebi. Özel gün paketleri tek sayfada.',
  ['n217-cine-pastane', 'n109-cine-lokanta', 'n229-cine-dugun-salonu', 'n223-cine-catering']),
]
SEKTOR = {'eticaret': 'E-ticaret', 'mobilya': 'Mobilya', 'kombi': 'Kombi servisi', 'klima': 'Klima servisi', 'oto_servis': 'Oto servis', 'telefon_tamir': 'Telefon tamiri',
          'kuafor': 'Kuaför', 'estetik_merkezi': 'Estetik merkezi', 'tirnak_studyo': 'Tırnak stüdyosu', 'dis_klinigi': 'Diş kliniği', 'avukat': 'Hukuk bürosu',
          'muhasebe': 'Mali müşavir', 'emlakci': 'Emlak ofisi', 'pastane': 'Pastane', 'lokanta': 'Lokanta', 'dugun_salonu': 'Düğün salonu', 'catering': 'Catering'}


def kart(s, ilk):
    t = T[s]; ad = H.escape(t.get('name') or s); sk = SEKTOR.get(t.get('sector'), (t.get('sector') or '').replace('_', ' ').capitalize())
    yuk = '' if ilk else ' loading="lazy"'
    return (f'<li class="tv-k"><a href="/tema-onizleme/{s}.html" target="_blank" rel="noopener" aria-label="{ad} temasını yeni sekmede önizleyin">'
            f'<span class="tv-ekran"><span class="tv-bar" aria-hidden="true"><i></i><i></i><i></i></span><img src="/v9/img/tema-{s}-d.webp" width="1280" height="800" alt="{ad} teması, bilgisayar görünümü"{yuk} decoding="async"></span>'
            f'<span class="tv-tel"><img src="/v9/img/tema-{s}-m.webp" width="390" height="780" alt=""{yuk} decoding="async"></span>'
            f'<span class="tv-alt"><b>{ad}</b><small>{H.escape(sk)}</small><em>Önizle</em></span></a></li>')


TABX = ' tabindex="-1"'
sekme = ''.join(f'<button type="button" role="tab" id="tv-s-{k}" aria-controls="tv-p-{k}" aria-selected="{"true" if i == 0 else "false"}"{"" if i == 0 else TABX}>{H.escape(ad)}</button>' for i, (k, ad, _, _) in enumerate(GRUP))
pano = ''.join(f'<div class="tv-p" role="tabpanel" id="tv-p-{k}" aria-labelledby="tv-s-{k}"{"" if i == 0 else " hidden"}><p class="tv-not">{H.escape(nt)}</p><ul class="tv-l">{"".join(kart(s, i == 0) for s in L)}</ul></div>'
               for i, (k, _, nt, L) in enumerate(GRUP))
n = len(T)
blok = (f'<!--tema-vitrin--><section class="an-bol tv" id="temalar"><div class="an-w">'
        f'<div class="an-bas-sat"><div class="an-bas"><h2>Sitenizin teması hazır</h2><p>{n} tema, her sektörün kendi bölümleriyle gelir. Birini seçin; yazıyı, resmi ve renkleri panelden değiştirin. Aşağıdaki temalar canlı açılır, gezip deneyebilirsiniz.</p></div>'
        f'<a class="an-bag" href="/temalar.html">{n} temanın tamamını görün</a></div>'
        f'<div class="tv-sekme" role="tablist" aria-label="Tema grupları">{sekme}</div>{pano}'
        f'<script>(function(){{var b=document.querySelectorAll(".tv-sekme [role=tab]");b.forEach(function(x,i){{x.addEventListener("click",function(){{sec(i)}});x.addEventListener("keydown",function(e){{if(e.key==="ArrowRight"||e.key==="ArrowLeft"){{e.preventDefault();var j=(i+(e.key==="ArrowRight"?1:b.length-1))%b.length;sec(j);b[j].focus()}}}})}});'
        f'function sec(i){{b.forEach(function(x,j){{var p=document.getElementById(x.getAttribute("aria-controls"));x.setAttribute("aria-selected",i===j?"true":"false");x.tabIndex=i===j?0:-1;p.hidden=i!==j;if(i===j)p.querySelectorAll("img[loading=lazy]").forEach(function(m){{m.loading="eager"}})}})}}}})();</script>'
        f'</div></section><!--/tema-vitrin-->')
P = os.path.join(ROOT, 'site', 'index.html')
s = open(P, encoding='utf-8').read()
if '<!--tema-vitrin-->' in s:
    s = re.sub(r'<!--tema-vitrin-->.*?<!--/tema-vitrin-->', lambda m: blok, s, flags=re.S)
else:
    i = s.index('<section class="an-bol"><div class="an-w">\n<div class="an-bas"><h2>Nasıl başlarsınız?</h2>')
    s = s[:i] + blok + '\n\n' + s[i:]
open(P, 'w', encoding='utf-8').write(s)
print('tema vitrini yazıldı:', sum(len(g[3]) for g in GRUP), 'tema')
