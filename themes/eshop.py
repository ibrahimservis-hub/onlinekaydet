# -*- coding: utf-8 -*-
"""E-ticaret paketinin hazır temaları (n31–n36). Her tema kendi kataloğu, yazı tipleri, renkleri ve ana görsel
düzeniyle gelir; ortak mağaza akışı (liste, filtre, ürün detayı, sepet, ödeme) eshop_js'tedir.

Bölümler sitegen'in düzenleyicisiyle uyumludur: her bölüm <div class="ed" data-nm="...">, menü ve alt bilgi
sabit, metinler (h1–h4, p, li, blockquote) ve Pexels görselleri panelden değiştirilebilir. Telefon numarası
sayfada görünür yazı olarak yer almaz. Yayındaki sitede window.__SHOP firmanın gerçek ürünleriyle değişir
(tema_magaza.donustur)."""
import json
import re
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import eshop_data as DT                                                     # noqa: E402
from eshop_css import CSS                                                   # noqa: E402
from eshop_js import JS                                                     # noqa: E402


def img(pid, w=900):
    return f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w={w}'


def E(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


IC = {
    'search': '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></svg>',
    'heart': '<svg viewBox="0 0 24 24"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>',
    'user': '<svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="3.6"/><path d="M5 20c1.2-3.6 4-5.2 7-5.2s5.8 1.6 7 5.2"/></svg>',
    'bag': '<svg viewBox="0 0 24 24"><path d="M5 8h14l-1 12H6L5 8z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>',
    'menu': '<svg viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h10"/></svg>',
    'x': '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg>',
    'home': '<svg viewBox="0 0 24 24"><path d="M4 11 12 4l8 7v9h-5v-6H9v6H4z"/></svg>',
    'grid': '<svg viewBox="0 0 24 24"><rect x="4" y="4" width="6.5" height="6.5" rx="1.2"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.2"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.2"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.2"/></svg>',
    'truck': '<svg viewBox="0 0 24 24"><path d="M3 6h11v10H3zM14 10h4l3 3v3h-7z"/><circle cx="7" cy="18" r="1.6"/><circle cx="17" cy="18" r="1.6"/></svg>',
    'ret': '<svg viewBox="0 0 24 24"><path d="M4 9h11a5 5 0 0 1 0 10H8"/><path d="M8 5 4 9l4 4"/></svg>',
    'lock': '<svg viewBox="0 0 24 24"><rect x="5" y="10" width="14" height="10" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/></svg>',
    'cash': '<svg viewBox="0 0 24 24"><rect x="3" y="6" width="18" height="12" rx="2"/><circle cx="12" cy="12" r="2.6"/></svg>',
    'gift': '<svg viewBox="0 0 24 24"><rect x="4" y="9" width="16" height="11" rx="1"/><path d="M4 13h16M12 9v11M12 9c-2-4-6-3-5 0M12 9c2-4 6-3 5 0"/></svg>',
    'clock': '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg>',
    'ok': '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="m8.5 12.2 2.4 2.4 4.6-4.8"/></svg>',
    'leaf': '<svg viewBox="0 0 24 24"><path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15"/><path d="M5 19 13 11"/></svg>',
    'shield': '<svg viewBox="0 0 24 24"><path d="M12 3 5 6v6c0 4 3 7.5 7 9 4-1.5 7-5 7-9V6z"/><path d="m9 12 2 2 4-4"/></svg>',
    'tool': '<svg viewBox="0 0 24 24"><path d="M14 6a4 4 0 0 0 5 5l-8 8a2 2 0 0 1-3-3z"/></svg>',
    'ruler': '<svg viewBox="0 0 24 24"><path d="m4 15 11-11 5 5L9 20z"/><path d="m8 11 2 2M11 8l2 2M14 5l2 2"/></svg>',
}

PERKS = {
    'kargo': ('truck', '{free_txt}', 'Saat 16.00’ya kadar verilen siparişler aynı gün kargoda.'),
    'iade': ('ret', '14 gün içinde iade', 'Kargo kodunu biz gönderiyoruz, ücret ödemezsiniz.'),
    'kapida': ('cash', 'Kapıda ödeme', 'Nakit ya da kartla, teslimatta ödeyin.'),
    'guvenli': ('lock', 'Güvenli ödeme', 'Kart bilgisi 3D Secure sayfasında alınır, bizde saklanmaz.'),
}

T = [
    dict(key='sinyal', name='Sinyal Teknoloji', letter='S', data=DT.TEK, opt=DT.OPT_T,
         gf='family=Archivo:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700', fd="'Archivo',sans-serif", fb="'Inter',sans-serif",
         css=dict(bg='#f3f4f6', sf='#e8eaee', card='#ffffff', ink='#0b0d12', mut='#5b616e', ln='#dcdfe5', ac='#ff5a1f', aci='#ffffff', dk='#0b0d12', dki='#eef0f3',
                  hw='800', ht='-.03em', r='14px', rb='10px', pa='1/1', pib='#ffffff', pfit='contain', pcb='#ffffff', pbp='14px 16px 16px', pcl='1px solid #e3e6eb', sale='#ff5a1f', hrbg='#e9ebef', rh='20px', kta='1/1'),
         extra='.pi{border-radius:var(--r) var(--r) 0 0}.pi img{padding:8%}.kt a{background:#fff}.kt img{object-fit:contain;padding:12%}.kt span{background:none;color:var(--ink);padding:16px}.kt h3{color:var(--ink)}.kt small{color:var(--mut)}'
               '.hr .hri img{object-fit:contain;background:#fff;padding:6%}.hrt h1 em{font-style:normal;color:var(--ac)}.prk{background:#fff}.cmp{background:linear-gradient(110deg,#0b0d12 55%,#1d2230)}',
         head='l', hero='split', hero_img=7772548, hero_img2=33444591,
         ey='Yeni sezon ses ve giyilebilir teknoloji', h1='Gürültüyü kapatın, <em>müziği açın.</em>',
         sub='Kulaklık, akıllı saat ve hoparlörde faturalı, garantili ürünler. Bugün sipariş verin, yarın elinizde olsun.',
         cta=('Ürünleri incele', '#urunler'), cta2=('Kulaklıklar', '#urunler/kulaklik'), tag=('Sinyal ANC', '4.990 TL’den başlayan fiyatla'),
         ann=['2.000 TL üzeri kargo ücretsiz', 'Tüm ürünler 2 yıl garantili', 'Kapıda ödeme seçeneği'],
         cmp=('Yeni üyelere ilk siparişte %10 indirim', 'Kodu sepette yazın; kulaklık, saat ve hoparlörlerin tamamında geçerli.', 'HOSGELDIN10'),
         sto=('Satmadan önce deniyoruz', 'Raflarımıza giren her modeli ekip olarak bir hafta kullanıyoruz: pil süresi, bağlantı kopması, mikrofon kalitesi. Beğenmediğimizi satmıyoruz. Aldığınız ürünle ilgili soruya da kurulumdan sonra bile yanıt veriyoruz.', 3394656, 'Sorunuz olursa ürün sayfasındaki bilgilere bakın; bulamazsanız yazın, aynı gün dönelim.'),
         perks=['kargo', ('shield', '2 yıl garanti', 'Faturalı ve resmi garantili ürünler.'), 'kapida', 'iade'],
         rv=[('Emre K.', 'İstanbul', 5, 'Gürültü engelleme metroda gerçekten işe yarıyor. Kulaklık ertesi gün geldi, kutusu sağlamdı.', '2 hafta önce'),
             ('Selin A.', 'Ankara', 5, 'Saatin pili bir haftayı rahat çıkarıyor. Uyku takibi de oldukça tutarlı.', '1 ay önce'),
             ('Burak T.', 'İzmir', 4, 'Hoparlörün sesi boyutuna göre güçlü. Bas biraz daha dolgun olabilirdi.', '3 hafta önce'),
             ('Deniz Y.', 'Bursa', 5, 'Kulak içi kulaklık spor yaparken düşmüyor, terden de etkilenmedi.', '1 hafta önce'),
             ('Ozan Ç.', 'Eskişehir', 5, 'Faturası kutunun içindeydi, garanti kaydını kendim yapabildim.', '2 ay önce'),
             ('Melis D.', 'Antalya', 4, 'Renk seçeneği fotoğraftakiyle aynı. Kargo bir gün gecikti ama haber verdiler.', '5 gün önce')],
         faq=[('Ürünler garantili mi?', 'Evet. Tüm ürünler faturalıdır ve 2 yıl resmi garanti kapsamındadır. Fatura kutunun içinde gönderilir.'),
              ('Siparişim ne zaman kargoya verilir?', 'Hafta içi saat 16.00’ya kadar verilen siparişler aynı gün kargoya teslim edilir. Teslimat 1–3 iş günü sürer.'),
              ('Ürünü beğenmezsem iade edebilir miyim?', 'Teslimattan sonraki 14 gün içinde, kutusu ve aksesuarları eksiksiz olan ürünleri iade edebilirsiniz. İade kargo kodunu biz göndeririz.'),
              ('Kapıda ödeme var mı?', 'Var. Teslimatta nakit ya da kartla ödeyebilirsiniz; kapıda ödeme için küçük bir hizmet bedeli eklenir.'),
              ('Taksit yapılıyor mu?', 'Kredi kartıyla ödemede taksit seçenekleri ödeme sayfasında, kartınıza göre görünür.')]),
    dict(key='nokta', name='Nokta Butik', letter='N', data=DT.GIY_X, opt=DT.OPT_G,
         gf='family=Bodoni+Moda:opsz,wght@6..96,400..700&family=Jost:wght@400;500;600', fd="'Bodoni Moda',serif", fb="'Jost',sans-serif",
         css=dict(bg='#f6f3ee', sf='#ece6dc', card='#fbf9f5', ink='#1b1814', mut='#6d655b', ln='#ddd5c8', ac='#1b1814', aci='#f6f3ee', dk='#1b1814', dki='#efe9df',
                  hw='500', ht='-.01em', r='0px', rb='0px', rf='0px', rbd='0px', pa='3/4', sale='#8a5a3b', ey='#8a5a3b', hrbg='#e9e2d6', rh='0px', kta='3/4.4', ach='#8a5a3b', achi='#fff', lw='600', bt='.08em', bu='uppercase'),
         extra='.hr .hrg{grid-template-columns:1fr;min-height:min(86vh,780px);position:relative;align-items:end;padding:0}.hr .hri{position:absolute;inset:0;min-height:0;aspect-ratio:auto;order:0}.hr .hri img{border-radius:0;object-position:50% 28%}'
               '.hr .hri::after{content:"";position:absolute;inset:0;background:linear-gradient(to top,rgba(20,16,12,.62),rgba(20,16,12,.05) 55%)}.hr .hrt{position:relative;z-index:1;color:#fff;padding:0 clamp(22px,4vw,56px) clamp(40px,7vw,90px);max-width:760px}'
               '.hr .hrt h1{color:#fff;font-style:italic;font-weight:400;font-size:clamp(2.8rem,7vw,6rem)}.hr .hrt>p{color:rgba(255,255,255,.86)}.hr .ey{color:#fff}.hr .btn{background:#fff;color:#1b1814;border-color:#fff}.hr .btn-o{color:#fff;border-color:#fff}.hr .btn-o:hover{background:#fff;color:#1b1814}.hr .hrf{color:rgba(255,255,255,.8)}.hr .hrf svg{color:#fff}'
               '.sh h2,.sto h2{font-style:italic;font-weight:400}.kt span{flex-direction:column;align-items:flex-start;gap:4px}.pb{text-align:center;align-items:center}.pp{justify-content:center}.qa{width:100%}.cn{text-transform:uppercase;letter-spacing:.12em;font-size:.78rem}'
               '@media(max-width:860px){.hr .hri{order:0}.hr .hrg{min-height:78vh}}',
         head='c', hero='full', hero_img=19129082,
         ey='Sonbahar koleksiyonu', h1='Az parça, uzun yıllar.',
         sub='Doğal kumaşlar, sade kesimler. Her sezon kısa bir seçki hazırlıyoruz; her parça birbiriyle kombinlenir.',
         cta=('Koleksiyonu gör', '#urunler'), cta2=('Dış giyim', '#urunler/dis'),
         ann=['1.500 TL üzeri kargo ücretsiz', '14 gün ücretsiz değişim', 'Kapıda ödeme'],
         cmp=('İlk siparişinize %10 indirim', 'HOSGELDIN10 kodunu sepette kullanın. İndirimli ürünlerde de geçerlidir.', 'HOSGELDIN10'),
         sto=('Küçük atölyelerle çalışıyoruz', 'Koleksiyonu İstanbul ve Denizli’deki üç atölyede, küçük partiler hâlinde diktiriyoruz. Kumaşı kendimiz seçiyor, ilk numuneyi bir sezon boyunca giyip deniyoruz. Bu yüzden her sezon az parça var; ama dolabınızda yıllarca kalıyor.', 4589213, 'Kesimden emin değilseniz ürün sayfasındaki ölçüleri inceleyin; beden değişimi ücretsiz.'),
         perks=['kargo', ('ret', 'Ücretsiz değişim', 'Beden uymazsa değişim kargosu bizden.'), 'kapida', 'guvenli'],
         rv=[('Ayşe B.', 'İstanbul', 5, 'Kazağın kumaşı fotoğraftakinden de güzel. Bedeni tam oturdu.', '1 hafta önce'),
             ('Zeynep K.', 'İzmir', 5, 'Paltoyu değiştirmem gerekti, ertesi gün kargo kodu geldi. Çok kolaydı.', '3 hafta önce'),
             ('Ebru S.', 'Ankara', 4, 'Elbise biraz uzun geldi ama kumaşı ve dikişi çok iyi.', '1 ay önce'),
             ('Gizem T.', 'Bursa', 5, 'Paketleme çok özenliydi, hediye olarak aldım.', '2 hafta önce'),
             ('Nur A.', 'Kocaeli', 5, 'Hırka yıkamadan sonra da formunu korudu.', '2 ay önce'),
             ('Pınar Ö.', 'Muğla', 4, 'Çanta beklediğimden biraz küçük, yine de çok şık.', '4 gün önce')],
         faq=[('Bedenimi nasıl seçerim?', 'Kalıplarımız standarttır. Ürün sayfasındaki beden tablosuna bakın; iki beden arasındaysanız büyük olanı seçin.'),
              ('Değişim ücretli mi?', 'Hayır. 14 gün içinde beden ya da renk değişimi ücretsizdir; kargo kodunu biz göndeririz.'),
              ('Siparişim ne zaman gelir?', 'Saat 16.00’ya kadar verilen siparişler aynı gün kargoya verilir, 1–3 iş gününde teslim edilir.'),
              ('Ürünler nasıl yıkanır?', 'Her ürünün etiketinde ve sayfasındaki açıklamada yıkama talimatı yer alır. Triko ürünleri 30 °C’de, ters çevirerek yıkayın.')]),
    dict(key='avlu', name='Avlu Ev & Yaşam', letter='A', data=DT.MOB_X, opt=DT.OPT_M,
         gf='family=Fraunces:opsz,wght@9..144,400..700&family=Work+Sans:wght@400;500;600', fd="'Fraunces',serif", fb="'Work Sans',sans-serif",
         css=dict(bg='#efe9df', sf='#e4dccd', card='#f7f3ec', ink='#2b2620', mut='#6e665a', ln='#d6cdbd', ac='#5b6347', aci='#f7f3ec', dk='#2b2620', dki='#efe9df',
                  hw='500', ht='-.02em', r='18px', rb='999px', pa='5/4', sale='#a0522d', ey='#5b6347', hrbg='#efe9df', rh='22px', kta='4/5'),
         extra='.hrt h1{font-weight:400}.hrt h1 em{font-style:italic;color:var(--ac)}.hr .hri{min-height:520px}.hr .hri>img{width:78%;right:auto}.hr .hri2{width:46%;right:0;bottom:8%;aspect-ratio:4/5;border-color:var(--bg);border-radius:22px}'
               '.sto{background:var(--sf)}.prk{background:var(--card)}@media(max-width:860px){.hr .hri>img{width:100%}.hr .hri{min-height:0}}',
         head='l', hero='collage', hero_img=4846087, hero_img2=11850174,
         ey='Salon, yemek ve yatak odası', h1='Evinizin en çok oturulan <em>köşesi.</em>',
         sub='Masif ahşap iskelet, leke tutmayan kumaş, yerinde kurulum. Mobilyayı biz getiriyor, biz kuruyoruz.',
         cta=('Ürünleri incele', '#urunler'), cta2=('Kanepe ve koltuklar', '#urunler/salon'), tag=('Ücretsiz kurulum', 'İstanbul, Ankara, İzmir ve Bursa’da'), free_what='teslimat ve kurulum',
         ann=['15.000 TL üzeri ücretsiz teslimat ve kurulum', '5 yıl iskelet garantisi', '14 gün içinde iade'],
         cmp=('Kumaş örneklerini evinize gönderelim', 'Üç kumaş örneğini ücretsiz gönderiyoruz; ilk siparişte HOSGELDIN10 ile %10 indirim.', 'HOSGELDIN10'),
         sto=('Bursa’daki atölyemizde üretiyoruz', 'İskeleti fırınlanmış kayın ve meşeden, döşemesi elle yapılan mobilyalar. Her parçayı sipariş üzerine hazırlıyor, kendi ekibimizle teslim edip kuruyoruz. Ambalajı da geri götürüyoruz.', 6969827, 'Ölçüden emin değilseniz ürün sayfasındaki ölçü tablosuna bakın.'),
         perks=[('truck', 'Yerinde kurulum', 'Teslimatı ve montajı kendi ekibimiz yapar.'), ('shield', '5 yıl garanti', 'İskelet ve döşemede 5 yıl garanti.'), ('ret', '14 gün içinde iade', 'Ürünü kendi ekibimiz adresinizden alır.'), 'guvenli'],
         rv=[('Hande ve Murat', 'İstanbul', 5, 'Kanepe söz verilen günde geldi, ekip kurup ambalajı da götürdü.', '2 hafta önce'),
             ('Serkan D.', 'Bursa', 5, 'Kumaş örneklerini evde görmek seçimi çok kolaylaştırdı.', '1 ay önce'),
             ('Aslı T.', 'Ankara', 4, 'Yemek masası çok sağlam. Teslimat günü bir gün kaydı ama önceden aradılar.', '3 hafta önce'),
             ('Canan Y.', 'İzmir', 5, 'Berjerin oturumu gerçekten derin ve rahat.', '1 hafta önce'),
             ('Okan B.', 'Eskişehir', 5, 'Yatak başlığı fotoğraftaki renkle birebir.', '2 ay önce'),
             ('Derya K.', 'Antalya', 4, 'Kitaplığı duvara sabitleme aparatları kutudan çıktı, iyi düşünülmüş.', '5 gün önce')],
         faq=[('Teslimat ve kurulum ücretli mi?', '15.000 TL üzeri siparişlerde teslimat ve kurulum ücretsizdir. Altındaki siparişlerde sepette teslimat ücreti görünür.'),
              ('Ne kadar sürede teslim edilir?', 'Stoktaki ürünler 3–7 iş gününde, sipariş üzerine üretilenler 3–4 haftada teslim edilir. Teslimattan önce sizi arayıp gün belirleriz.'),
              ('Kumaş örneği alabilir miyim?', 'Evet. Üç kumaş örneğini ücretsiz gönderiyoruz.'),
              ('İade nasıl yapılır?', 'Teslimattan sonraki 14 gün içinde iade edebilirsiniz; ürünü kendi ekibimiz alır.')]),
    dict(key='adim', name='Adım Ayakkabı & Çanta', letter='A', data=DT.AYK, opt=DT.OPT_A,
         gf='family=Anton&family=Barlow:wght@400;500;600;700', fd="'Anton',sans-serif", fb="'Barlow',sans-serif",
         css=dict(bg='#ffffff', sf='#f1f1f1', card='#ffffff', ink='#111111', mut='#5f5f5f', ln='#e2e2e2', ac='#e0301e', aci='#ffffff', dk='#111111', dki='#ffffff',
                  hw='400', ht='.01em', hu='uppercase', r='4px', rb='2px', rf='2px', rbd='2px', pa='1/1', sale='#e0301e', hrbg='#111111', rh='0px', kta='1/1', lw='400', bt='.06em', bu='uppercase'),
         extra='.hr{color:#fff}.hr .hrt h1{color:#fff;font-size:clamp(2.8rem,6.6vw,6.2rem);line-height:1.06;letter-spacing:.005em;margin-bottom:.35em}.hr .hrt h1 em{font-style:normal;color:var(--ac)}.hr .hrt>p{color:#c9c9c9}.hr .ey{color:#fff;opacity:.8}'
               '.hr .btn-o{color:#fff;border-color:#fff}.hr .btn-o:hover{background:#fff;color:#111}.hr .hrf{color:#bdbdbd}.hr .hrf svg{color:#fff}.hr .hri img{border-radius:0;object-position:50% 55%}'
               '.hr .hri::before{content:"";position:absolute;inset:auto -4% -4% auto;width:46%;height:46%;background:var(--ac);z-index:0}.hr .hri img{z-index:1}'
               '.pb h3{text-transform:uppercase;font-weight:600;letter-spacing:.02em;font-size:.9rem}.kt h3{font-size:clamp(1.4rem,2.6vw,2rem)}.cmp{background:var(--ac)}.cmp .btn{background:#111;border-color:#111;color:#fff}',
         head='l', hero='block', hero_img=2529148,
         ey='Yeni gelenler', h1='Her gün <em>yürüdüğün</em> çift.',
         sub='Deri ayakkabı, spor ayakkabı ve çantada sade, uzun ömürlü modeller. Numara uymazsa değişim bizden.',
         cta=('Alışverişe başla', '#urunler'), cta2=('Spor ayakkabı', '#urunler/spor'),
         ann=['1.500 TL üzeri kargo ücretsiz', 'Numara değişimi ücretsiz', 'Kapıda ödeme'],
         cmp=('İlk çiftine %10 indirim', 'HOSGELDIN10 kodunu sepette yaz. Ayakkabı ve çantaların tamamında geçerli.', 'HOSGELDIN10'),
         sto=('Deri kesimden tabana kadar', 'Klasik modellerimiz Gaziantep’teki iki atölyede, hakiki deriden elle kesilip dikiliyor. Tabanları kauçuk, iç astarları deri. Her çifti göndermeden önce tek tek kontrol ediyoruz.', 9327156, 'Numaranı bilmiyorsan ayağının uzunluğunu ölç; ürün sayfasındaki numara tablosuna bak.'),
         perks=['kargo', ('ret', 'Ücretsiz numara değişimi', 'Uymazsa 14 gün içinde değiştir.'), 'kapida', 'guvenli'],
         rv=[('Kerem A.', 'İstanbul', 5, 'Derby ilk gün vurmadı, taban çok rahat.', '1 hafta önce'),
             ('Ece Y.', 'Ankara', 5, 'Numara değişimi iki günde tamamlandı.', '3 hafta önce'),
             ('Mert S.', 'İzmir', 4, 'Spor ayakkabı biraz dar kalıp, yarım numara büyük alın.', '1 ay önce'),
             ('Bade K.', 'Bursa', 5, 'Çantanın derisi fotoğraftakinden de güzel.', '2 hafta önce'),
             ('Tolga E.', 'Konya', 5, 'Kutusu ve toz torbası özenliydi.', '2 ay önce'),
             ('İrem N.', 'Mersin', 4, 'Topuklu rahat ama ilk günlerde biraz alıştırmak gerekti.', '6 gün önce')],
         faq=[('Numaramı nasıl seçerim?', 'Kalıplarımız standarttır. Ayağınızın uzunluğunu santim olarak ölçün ve ürün sayfasındaki numara tablosuna bakın.'),
              ('Numara değişimi ücretli mi?', 'Hayır. 14 gün içinde numara değişimi ücretsizdir; kargo kodunu biz göndeririz.'),
              ('Deri bakımı nasıl yapılır?', 'Ayakkabıları nemli bezle silin, ayda bir deri kremi sürün. Doğrudan güneşte ve kalorifer üstünde kurutmayın.'),
              ('Siparişim ne zaman gelir?', 'Saat 16.00’ya kadar verilen siparişler aynı gün kargoda; teslimat 1–3 iş günü.')]),
    dict(key='ilik', name='Ilık Bakım', letter='I', data=DT.KOZ, opt=DT.OPT_K,
         gf='family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Figtree:wght@400;500;600;700', fd="'Cormorant Garamond',serif", fb="'Figtree',sans-serif",
         css=dict(bg='#f7ece7', sf='#efdfd8', card='#fdf7f4', ink='#3a2a28', mut='#7c6662', ln='#e6d2ca', ac='#b5654f', aci='#ffffff', dk='#3a2a28', dki='#f7ece7',
                  hw='600', ht='-.01em', r='22px', rb='999px', pa='4/5', sale='#b5654f', hrbg='#f2e1da', rh='999px 999px 24px 24px', kta='4/5', star='#b5654f'),
         extra='.hrt h1{font-weight:500}.hrt h1 em{font-style:italic}.hr .hri{max-width:500px;justify-self:center;width:100%;aspect-ratio:4/5;min-height:0}.sh h2,.sto h2{font-weight:500}.kt a{border-radius:999px 999px 22px 22px}'
               '.prk{background:var(--card)}.rvw article{background:var(--card)}@media(max-width:860px){.hr .hri{max-width:none;aspect-ratio:1/1;border-radius:0}}',
         head='c', hero='arch', hero_img=4735932,
         ey='Sade içerik, görünür sonuç', h1='Cildin için az ama <em>doğru</em> adım.',
         sub='Serum, krem ve tonikte kısa içerik listeleri. Hangi ürünün size uygun olduğunu ürün sayfasında açıkça yazıyoruz.',
         cta=('Ürünleri keşfet', '#urunler'), cta2=('Serumlar', '#urunler/serum'),
         ann=['750 TL üzeri kargo ücretsiz', 'Her siparişe 2 deneme boy', 'Kapıda ödeme'],
         cmp=('İlk siparişe %10 indirim', 'HOSGELDIN10 kodunu sepette kullanın. Setlerde de geçerlidir.', 'HOSGELDIN10'),
         sto=('Formülleri küçük partilerle üretiyoruz', 'Ürünlerimizi İzmir’deki laboratuvarımızda, üç ayda bir küçük partiler hâlinde üretiyoruz. Böylece raftaki her şişe taze kalıyor. İçerik listesini kısa tutuyor, her bileşenin ne işe yaradığını açıkça yazıyoruz.', 6167442, 'Cilt tipinizden emin değilseniz önce deneme boyla başlayın.'),
         perks=['kargo', ('leaf', 'Hayvan deneyi yok', 'Hiçbir ürün hayvanlar üzerinde test edilmez.'), ('gift', 'Deneme boy hediye', 'Her siparişe iki deneme boy ekliyoruz.'), 'kapida'],
         rv=[('Elif S.', 'İstanbul', 5, 'C vitamini serumu iki haftada cildimi aydınlattı, yapışkanlık bırakmıyor.', '1 hafta önce'),
             ('Merve A.', 'İzmir', 5, 'Seramid krem kış kuruluğuna çok iyi geldi.', '3 hafta önce'),
             ('Cansu T.', 'Ankara', 4, 'Retinol serumu ilk hafta biraz kızartı yaptı, sıklığı azaltınca geçti.', '1 ay önce'),
             ('Dilan K.', 'Bursa', 5, 'Deneme boylar sayesinde yeni ürünleri risksiz denedim.', '2 hafta önce'),
             ('Seda Y.', 'Antalya', 5, 'Gül suyu tonik alkol kokmuyor, çok ferah.', '2 ay önce'),
             ('Büşra Ç.', 'Kayseri', 4, 'Ruj kalıcı ama biraz kurutuyor, balmla kullanıyorum.', '5 gün önce')],
         faq=[('Hangi serum bana uygun?', 'Mat ve yorgun cilt için C vitamini, kuruluk için hyalüronik asit, yağlanma ve gözenek için niasinamid öneriyoruz. Ürün sayfalarında kullanım sırasını da yazıyoruz.'),
              ('Hassas cilt için uygun mu?', 'Ürünlerimiz dermatolojik olarak test edilmiştir. Yine de yeni bir ürünü önce kulak arkasında deneyin.'),
              ('Açılmış ürünü iade edebilir miyim?', 'Hijyen nedeniyle açılmış ürünler iade alınmaz. Açılmamış ürünleri 14 gün içinde iade edebilirsiniz.'),
              ('Siparişim ne zaman gelir?', 'Saat 16.00’ya kadar verilen siparişler aynı gün kargoya verilir.')]),
    dict(key='kiler', name='Kiler Gurme', letter='K', data=DT.GUR, opt=DT.OPT_GU,
         gf='family=DM+Serif+Display:ital@0;1&family=DM+Sans:opsz,wght@9..40,400..700', fd="'DM Serif Display',serif", fb="'DM Sans',sans-serif",
         css=dict(bg='#f4efe3', sf='#e9e1cf', card='#fbf8f0', ink='#1f2a24', mut='#5f655c', ln='#ddd3bd', ac='#c8932c', aci='#1f3a2e', dk='#1f3a2e', dki='#f4efe3',
                  hw='400', ht='0', r='10px', rb='8px', pa='1/1', sale='#b23a2a', hrbg='#1f3a2e', rh='50%', kta='1/1', ach='#1f3a2e', achi='#f4efe3', ey='#c8932c'),
         extra='.hr{color:var(--dki)}.hr .hrt h1{color:var(--dki)}.hr .hrt h1 em{color:var(--ac)}.hr .hrt>p{color:rgba(244,239,227,.78)}.hr .btn-o{color:var(--dki);border-color:var(--dki)}.hr .btn-o:hover{background:var(--dki);color:var(--dk)}'
               '.hr .hrf{color:rgba(244,239,227,.7)}.hr .hrf svg{color:var(--ac)}.hr .hri{aspect-ratio:1/1;min-height:0;max-width:540px;justify-self:end;width:100%}.hr .hri img{border:10px solid rgba(244,239,227,.12)}'
               '.cmp{background:var(--ac);color:var(--dk)}.cmp .btn{background:var(--dk);border-color:var(--dk);color:var(--dki)}.sto{background:var(--card)}'
               '.kt a{border-radius:0;aspect-ratio:auto}.kt span{position:static;background:none;color:var(--ink);justify-content:center;padding:14px 0 0}.kt h3{color:var(--ink)}.kt small{display:none}.kt{gap:clamp(14px,3vw,40px)}.kt>a{overflow:visible;background:none}.kt img{border-radius:50%;aspect-ratio:1/1;height:auto}'
               '@media(max-width:860px){.hr .hri{max-width:none;justify-self:stretch}}',
         head='l', hero='band', hero_img=11429424,
         ey='Üreticiden sofraya', h1='Kilerinize <em>gerçek</em> tat.',
         sub='Erken hasat zeytinyağı, analizli bal ve her sabah taze kavrulan kahve. Küçük üreticilerden, aracısız.',
         cta=('Ürünleri gör', '#urunler'), cta2=('Zeytinyağları', '#urunler/zeytinyagi'),
         ann=['900 TL üzeri kargo ücretsiz', 'Kahveler her sabah taze kavrulur', 'Kapıda ödeme'],
         cmp=('Kahve ve zeytinyağında %10 hoş geldin indirimi', 'HOSGELDIN10 kodunu sepette kullanın. Tadım setlerinde de geçerli.', 'HOSGELDIN10'),
         sto=('Her ürünün bir üreticisi var', 'Zeytinyağını Ayvalık ve Edremit’teki aile bahçelerinden, balı Karadeniz ve Muğla’daki arıcılardan alıyoruz. Balların analiz raporları, zeytinyağlarının hasat tarihi ürün sayfasında. Kahveyi kendi kavurma makinemizde, her sabah sipariş kadar kavuruyoruz.', 7656594, 'Hangi zeytinyağını seçeceğinizi bilmiyorsanız tadım setiyle başlayın.'),
         perks=['kargo', ('leaf', 'Üreticiden', 'Aracısız, hasat tarihi belli ürünler.'), ('gift', 'Hediye paketi', 'İsteğe göre not kartıyla gönderim.'), 'kapida'],
         rv=[('Nilgün A.', 'İstanbul', 5, 'Erken hasat zeytinyağı boğazı yakan cinsten, tam aradığımdı.', '1 hafta önce'),
             ('Hakan T.', 'Ankara', 5, 'Türk kahvesi gerçekten taze geliyor, köpüğü bambaşka.', '2 hafta önce'),
             ('Sevgi K.', 'İzmir', 4, 'Kestane balı çok kaliteli, kavanoz biraz küçük geldi.', '1 ay önce'),
             ('Fatih Y.', 'Bursa', 5, 'Tadım setini hediye ettim, çok beğenildi.', '3 hafta önce'),
             ('Aylin D.', 'Eskişehir', 5, 'Pralinler özenle paketlenmişti, hiçbiri erimemişti.', '2 ay önce'),
             ('Gökhan B.', 'Trabzon', 4, 'Filtre kahvenin öğütmesi tam istediğim gibi.', '4 gün önce')],
         faq=[('Kahveler ne zaman kavruluyor?', 'Her sabah, o günün siparişleri kadar kavruluyor ve aynı gün kargoya veriliyor.'),
              ('Bal analiz raporu var mı?', 'Evet. Her parti balın analiz raporu ürün sayfasında yer alır, isterseniz kutuya da ekleriz.'),
              ('Zeytinyağı nasıl saklanır?', 'Serin ve ışık almayan bir yerde, kapağı kapalı saklayın. Açıldıktan sonra 3–4 ay içinde tüketmenizi öneririz.'),
              ('Hediye paketi yapıyor musunuz?', 'Evet. Sipariş notuna yazmanız yeterli; not kartıyla birlikte gönderiyoruz.')]),
]


def _rows(t):
    """window.__SHOP satırları ve ürün ayrıntıları."""
    d, opt = t['data'], t['opt']
    cl = {c[0]: c[1] for c in d['cats']}
    rows, det = [], {}
    k = t['key'][:2].upper()
    for p in d['p']:
        pid, nm, cs, fy, old, px, spec, tag, pos, desc, ok = p
        i = f'{t["key"]}{pid}'
        rows.append([f'{k}-{100 + pid}', nm, '', cl[cs], fy, 1 if tag.startswith('Son') else 2, img(px, 900), i, i, old, 1 if ok and opt.get(ok) else 0])
        parts = [x.strip() for x in spec.split('·')]
        sp = [[lbl, v] for lbl, v in zip(d['spl'], parts)] + [['Kategori', cl[cs]]]
        x = {'d': desc, 's': spec, 'r': round(4.5 + ((pid * 7) % 5) / 10, 1), 'rc': 12 + (pid * 37) % 180, 'pos': pos, 'sp': sp, 'u': d['u']}
        if ok and opt.get(ok):
            x['o'] = opt[ok]
        if tag and tag != 'İndirim':
            x['t'] = tag
        if tag in ('Çok satan', 'Yeni', 'Set'):
            x['f'] = 1
        det[i] = x
    return rows, det


def _js(v):
    return json.dumps(v, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def _fmt(n):
    return f'{n:,.0f}'.replace(',', '.')


def jslug(x):
    x = str(x).replace('I', 'ı').replace('İ', 'i').lower()
    for a, b in (('ı', 'i'), ('ğ', 'g'), ('ü', 'u'), ('ş', 's'), ('ö', 'o'), ('ç', 'c')):
        x = x.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', x).strip('-')


# Yerel teslimat yapan perakende sektörleri (market, çiçekçi, pastane): kargo yerine kurye/teslimat saati dili.
LOCAL_JSW = [
    ("'Stokta, hemen kargoya hazır'", "(X.L.ready||'Bugün hazırlanır')"),
    ("(sh.today?'Bugün 16.00’ya kadar verilen siparişler aynı gün kargoda. ':'')+'Tahmini teslim: <b>'+sh.s+'</b>", "X.L.eta+'"),
    ("Bu ürünle kargo <b>ücretsiz</b>", "Bu ürünle teslimat <b>ücretsiz</b>"),
    (" ve üzeri siparişlerde kargo ücretsiz", " ve üzeri siparişlerde teslimat ücretsiz"),
    (">Kargo ve iade<", ">Teslimat ve değişim<"),
    ("'<div><span>Kargo</span>", "'<div><span>Teslimat</span>"),
    (" daha ekleyin, kargonuz ücretsiz olsun.", " daha ekleyin, teslimat ücretsiz olsun."),
    ("Kargonuz <b>ücretsiz</b>.", "Teslimat <b>ücretsiz</b>."),
    ("['Teslimat','Kargo','Ödeme','Onay']", "['Adres','Teslimat saati','Ödeme','Onay']"),
    ("<h2>Kargo seçimi</h2>", "<h2>Teslimat saati</h2>"),
    ("'Standart teslimat','1–3 iş gününde kapınızda'", "X.L.std[0],X.L.std[1]"),
    ("'Hızlı teslimat','Ertesi iş günü teslim (büyük şehirler)'", "X.L.fast[0],X.L.fast[1]"),
    ("'<div><span>Hızlı teslimat</span>", "'<div><span>'+X.L.fast[0]+'</span>"),
    ("<b>Kargoya verildi</b><small>Takip kodu SMS ile gelir</small>", "<b>Yola çıktı</b><small>Kurye yola çıkınca SMS gelir</small>"),
    ("Kargo seçimine geç", "Teslimat saatine geç"),
]


def build(i):
    """i: 0–5 (n31–n36) ya da tema sözlüğü (PERAKENDE). Döner: (html, tema bilgisi)."""
    t = T[i] if isinstance(i, int) else i
    d, c = t['data'], dict(t['css'])
    rows, det = _rows(t)
    nm = t['name']
    cnt = {}
    for p in d['p']:
        cnt[p[2]] = cnt.get(p[2], 0) + 1
    # bağlantılar mağaza motorunun kategori adından ürettiği kısa adla aynı olmalı (#urunler/krem-ve-tonik)
    cnt = {jslug(l): cnt.get(s, 0) for s, l, _ in d['cats']}
    cats = [(jslug(l), l, px) for s, l, px in d['cats']]
    _cm = {s: jslug(l) for s, l, _ in d['cats']}
    t = dict(t, cta2=(t['cta2'][0], re.sub(r'#urunler/([\w-]+)', lambda m: '#urunler/' + _cm.get(m.group(1), m.group(1)), t['cta2'][1]))) if t.get('cta2') else t
    free_txt = f'{_fmt(d["free"])} TL üzeri {t.get("free_what", "kargo")} ücretsiz' if d.get('free') else 'Hızlı kargo'
    root = ';'.join(f'--{k}:{v}' for k, v in c.items())
    root += f";--fd:{t['fd']};--fb:{t['fb']}"
    head_cls = 'hd hd-c' if t['head'] == 'c' else 'hd'
    logo = f'<a class="lg" href="/"><span class="lm">{t["letter"]}</span><span class="ln">{E(nm)}</span></a>'
    catnav = ''.join(f'<a href="#urunler/{s}">{E(l)}</a>' for s, l, _ in cats)
    H = []
    H.append(f'<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
             f'<title>{E(nm)} · Online mağaza</title><meta name="description" content="{E(t["sub"])}"><meta name="theme-color" content="{c["bg"]}">'
             f'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
             f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{t["gf"]}&display=swap"><link rel="preconnect" href="https://images.pexels.com">'
             f'<style>:root{{{root}}}{CSS}{t.get("extra", "")}</style></head><body id="top" class="es es-{t["key"]}">')
    H.append('<div class="ed" data-nm="Duyuru çubuğu"><div class="ann"><div class="w">' + ''.join(f'<p>{E(a)}</p>' for a in t['ann']) + '</div></div></div>')
    H.append(f'<div class="ed" data-nm="Menü"><header class="{head_cls}"><div class="w">'
             f'<button type="button" class="hi mnb" data-menu aria-label="Menüyü aç" aria-expanded="false" aria-controls="mm">{IC["menu"]}</button>'
             f'{logo}<nav class="cn" aria-label="Kategoriler"><a href="#urunler">Tüm ürünler</a>{catnav}</nav>'
             f'<div class="ha"><form id="hsq" class="hsq" role="search"><input type="search" name="q" placeholder="Ürün ara" aria-label="Ürün ara" autocomplete="off"><button type="submit" aria-label="Ara">{IC["search"]}</button></form>'
             f'<button type="button" class="hi hi-s" data-search aria-label="Arama">{IC["search"]}</button>'
             f'<a class="hi hi-a" href="/hesabim" aria-label="Hesabım">{IC["user"]}</a>'
             f'<a class="hi hi-a" href="#favoriler" aria-label="Favorilerim">{IC["heart"]}</a>'
             f'<a class="hi" href="#sepet" data-cart aria-label="Sepetim">{IC["bag"]}<i data-cc>0</i></a></div></div></header></div>')
    H.append(f'<div class="ed" data-nm="Mobil menü"><div class="pm" id="mm" aria-hidden="true"><div class="pmi"><div class="pmh">{logo}<button type="button" class="hi" data-mx aria-label="Menüyü kapat">{IC["x"]}</button></div>'
             f'<div class="dl"><a href="#urunler">Tüm ürünler</a>' + ''.join(f'<a href="#urunler/{s}">{E(l)}</a>' for s, l, _ in cats) + '<a href="#favoriler">Favorilerim</a><a href="#sss">Sık sorulanlar</a></div>'
             f'<div class="pmf"><span>{E(t["ann"][0])}</span><span>{E(t.get("hours", "Hafta içi 08:30–19:00"))}</span></div></div></div></div>')
    # ana görsel
    h1 = t['h1']
    hrf = '<ul class="hrf">' + ''.join(f'<li>{IC[ic]}<span>{E(tx.format(free_txt=free_txt))}</span></li>' for ic, tx in t.get('hrf', [('truck', '{free_txt}'), ('ret', '14 gün iade'), ('cash', 'Kapıda ödeme')])) + '</ul>'
    fig = f'<figure class="hri"><img src="{img(t["hero_img"], 1400)}" alt="{E(nm)}" fetchpriority="high">'
    if t['hero'] == 'collage' and t.get('hero_img2'):
        fig += f'<div class="hri2"><img src="{img(t["hero_img2"], 700)}" alt="" loading="lazy"></div>'
    if t.get('tag'):
        fig += f'<div class="hrtag"><b>{E(t["tag"][0])}</b><span>{E(t["tag"][1])}</span></div>'
    fig += '</figure>'
    H.append(f'<div class="ed" data-nm="Ana görsel"><section class="hr hr-{t["hero"]}"><div class="w hrg"><div class="hrt"><span class="ey">{E(t["ey"])}</span><h1>{h1}</h1><p>{E(t["sub"])}</p>'
             f'<div class="hra"><a class="btn" href="{t["cta"][1]}">{E(t["cta"][0])}</a><a class="btn-o" href="{t["cta2"][1]}">{E(t["cta2"][0])}</a></div>{hrf}</div>{fig}</div></section></div>')
    H.append('<div class="ed" data-nm="Kategoriler"><section class="sec" data-shop><div class="w"><div class="sh"><div><h2>Kategoriler</h2></div><a class="lk" href="#urunler">Tüm ürünler</a></div><div class="kt">'
             + ''.join(f'<a href="#urunler/{s}"><img src="{img(px, 700)}" alt="" loading="lazy"><span><h3>{E(l)}</h3><small>{cnt.get(s, 0)} ürün</small></span></a>' for s, l, px in cats)
             + '</div></div></section></div>')
    H.append('<div class="ed" data-nm="Ürünler"><section class="sec" id="urunler" style="padding-top:0"><div class="w"><div class="sh"><div><h2>Öne çıkanlar</h2><p>Bu hafta en çok bakılan ve yeni gelen ürünler.</p></div>'
             '<div class="tabs" role="tablist"><button type="button" role="tab" class="on" aria-selected="true" data-tab="one">Öne çıkanlar</button><button type="button" role="tab" aria-selected="false" data-tab="yeni">Yeni</button>'
             '<button type="button" role="tab" aria-selected="false" data-tab="ind">İndirimde</button></div></div><div class="pg" id="pg" data-n="8"></div></div></section></div>')
    cm = t['cmp']
    H.append(f'<div class="ed" data-nm="Kampanya"><section class="cmp" data-shop><div class="w"><div><h2>{E(cm[0])}</h2><p>{E(cm[1])}</p></div>'
             f'<div class="cpn"><code>{E(cm[2])}</code><a class="btn" href="#urunler">Alışverişe başla</a></div></div></section></div>')
    st = t['sto']
    H.append(f'<div class="ed" data-nm="Hikâye"><section class="sec sto"><div class="w"><figure><img src="{img(st[2], 1000)}" alt="" loading="lazy"></figure>'
             f'<div><span class="ey">Hakkımızda</span><h2>{E(st[0])}</h2><p>{E(st[1])}</p><blockquote>{E(st[3])}</blockquote></div></div></section></div>')
    pk = []
    for x in t['perks']:
        ic, h3, p = PERKS[x] if isinstance(x, str) else x
        pk.append(f'<li>{IC[ic]}<div><h3>{E(h3.format(free_txt=free_txt))}</h3><p>{E(p)}</p></div></li>')
    H.append('<div class="ed" data-nm="Avantajlar"><section class="prk"><div class="w"><ul>' + ''.join(pk) + '</ul></div></section></div>')
    avg = sum(r[2] for r in t['rv']) / len(t['rv'])
    star = lambda n: '<span class="sr" aria-label="5 üzerinden %d puan">%s</span>' % (n, ''.join('<i class="on"></i>' if k < n else '<i></i>' for k in range(5)))
    H.append(f'<div class="ed" data-nm="Yorumlar"><section class="sec rvw"><div class="w"><div class="sh"><div><h2>Müşterilerimiz ne diyor?</h2></div>'
             f'<div class="rsum"><b>{avg:.1f}</b>{star(5)}<span>Doğrulanmış alışverişlerden</span></div></div><div class="g">'.replace(f'{avg:.1f}', f'{avg:.1f}'.replace('.', ','))
             + ''.join(f'<article>{star(r[2])}<blockquote><p>{E(r[3])}</p></blockquote><div class="rf"><b>{E(r[0])}</b><span>{E(r[1])}</span></div></article>' for r in t['rv'][:3])
             + '</div></div></section></div>')
    H.append(f'<div class="ed" data-nm="Sık sorulanlar"><section class="sec faq" id="sss" style="padding-top:0"><div class="w"><div class="sh" style="display:block"><h2>Sık sorulanlar</h2><p>{E(t.get("faq_sub", "Kargo, iade ve ödeme hakkında merak edilenler."))}</p></div><div>'
             + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in t['faq']) + '</div></div></section></div>')
    H.append(f'<div class="ed" data-nm="Alt bilgi"><footer class="ft"><div class="w"><div class="ftg"><div>{logo}<p>{E(t["sub"])}</p>'
             f'<div class="pay"><span>Kapıda ödeme</span><span>Havale / EFT</span><span>Kredi kartı</span></div></div>'
             '<div><h4>Alışveriş</h4><ul><li><a href="#urunler">Tüm ürünler</a></li>' + ''.join(f'<li><a href="#urunler/{s}">{E(l)}</a></li>' for s, l, _ in cats) + '</ul></div>'
             '<div><h4>Yardım</h4><ul><li><a href="#sss">Sık sorulanlar</a></li><li><a href="#sepet">Sepetim</a></li><li><a href="#favoriler">Favorilerim</a></li></ul></div>'
             f'<div><h4>Mağaza</h4><ul><li>Atatürk Cad. No:12, Kadıköy</li><li>{E(t.get("hours", "Hafta içi 08:30–19:00"))}</li><li>{E(free_txt)}</li><li>{E(t.get("ft_ret", "14 gün içinde kolay iade"))}</li></ul></div></div>'
             f'<div class="fb2"><span>© 2026 {E(nm)} · Bu site OnlineKaydet ile yayınlanır</span><span>Fiyatlara KDV dahildir.</span></div></div></footer></div>')
    H.append(f'<div class="ed" data-nm="Mobil bar"><nav class="mb mb2" id="mb2-bar" aria-label="Alt menü"><a href="#top">{IC["home"]}<span>Ana sayfa</span></a><a href="#urunler">{IC["grid"]}<span>Ürünler</span></a>'
             f'<button type="button" data-search>{IC["search"]}<span>Ara</span></button><a href="#favoriler">{IC["heart"]}<span>Favoriler</span></a><a href="#sepet" data-cart>{IC["bag"]}<span>Sepet</span><i data-cc>0</i></a></nav></div>')
    esx = {'key': t['key'], 'brand': nm, 'home': '#', 'free': d['free'], 'fee': d['fee'], 'fast': d.get('fast', 0), 'cod': d.get('cod', 0), 'cp': {'HOSGELDIN10': 10},
           'size': d.get('size', ''), 'p': det, 'rv': [list(r) for r in t['rv']],
           'ret': '14 gün içinde iade, kargo kodu bizden',
           'shipText': f'Hafta içi saat 16.00’ya kadar verilen siparişler aynı gün kargoya verilir; teslimat 1–3 iş günü sürer. {free_txt}.',
           'retText': 'Ürünü teslim aldıktan sonraki 14 gün içinde iade edebilirsiniz. İade kargo kodunu e-postayla göndeririz; ücret ödemezsiniz. Ödemeniz ürün bize ulaştıktan sonra 3 iş günü içinde iade edilir.'}
    if t.get('loc'):
        esx.update({k: t['loc'][k] for k in ('ret', 'retShort', 'shipText', 'retText') if k in t['loc']})
        esx['L'] = {k: t['loc'][k] for k in ('ready', 'eta', 'std', 'fast')}
    js = JS
    if t.get('loc'):
        for a, b in LOCAL_JSW:
            assert a in js, a
            js = js.replace(a, b)
    H.append(f'<script>window.__SHOP={_js(rows)};\nwindow.__ESX={_js(esx)};</script><script>{js}</script></body></html>')
    html = ''.join(H)
    meta = dict(name=nm, dark=c['dk'], accent=c['ac'], soft=c['sf'], radius=int(c['r'].rstrip('px') or 0))
    return html, meta


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'html')
    os.makedirs(out, exist_ok=True)
    for k in range(len(T)):
        h, m = build(k)
        open(os.path.join(out, f'eshop-{T[k]["key"]}.html'), 'w', encoding='utf-8').write(h)
        print(T[k]['key'], len(h) // 1024, 'KB')
