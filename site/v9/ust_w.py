# -*- coding: utf-8 -*-
"""Ana site üst alanı (Wesiva düzeni, OnlineKaydet markası):
duyuru şeridi + beyaz sabit menü + sekmeli büyük açılır menü + mobil sağ çekmece
+ 'Sizi arayalım' formu + yüzen çağrı düğmesi. Tüm site sayfalarına uygulanır.
Tekrar çalıştırılabilir: <!--nxh--> ... <!--/nxh--> arası yeniden yazılır.
Kullanım: python3 site/v9/ust_w.py"""
import os, re, glob

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = 'w8'
TEL = '+905444444004'
WA = 'https://wa.me/905444444004?text=' + 'Merhaba%2C%20OnlineKaydet%20hakk%C4%B1nda%20bilgi%20almak%20istiyorum.'

# 24'lük çizgi ikonlar
P = {
 'info': '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
 'star': '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
 'grid': '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
 'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
 'layout': '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M9 9v11"/>',
 'pen': '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="m13.5 6.5 4 4"/>',
 'link': '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
 'cart': '<circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M2.5 3h2.6l2.4 12h11l2-8H6.2"/>',
 'box': '<path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="m3 8 9 5 9-5M12 13v8"/>',
 'list': '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h4"/>',
 'tag': '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.3"/>',
 'mega': '<path d="M3 10v4l11 5V5z"/><path d="M14 8a4 4 0 0 1 0 8M7 15v4"/>',
 'search': '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
 'cal': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
 'wrench': '<path d="M14.7 6.3a4 4 0 0 0 5 5L21 13l-8 8-3-3 1.3-1.3a4 4 0 0 0-5-5L3 14l-1-1 8-8 1 1z" transform="translate(0 -1)"/>',
 'wallet': '<rect x="3" y="6" width="18" height="14" rx="2"/><path d="M3 10h18M16 15h2"/><path d="M6 6V4h11v2"/>',
 'barcode': '<path d="M4 5v14M7 5v14M11 5v14M14 5v14M17 5v14M20 5v14"/>',
 'receipt': '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/>',
 'store': '<path d="M4 9h16l-1-5H5z"/><path d="M5 9v11h14V9M9 20v-6h6v6"/>',
 'card': '<rect x="2.5" y="5" width="19" height="14" rx="2"/><path d="M2.5 10h19M6 15h4"/>',
 'truck': '<path d="M3 6h11v10H3zM14 10h4l3 3v3h-7"/><circle cx="7" cy="18" r="1.8"/><circle cx="17" cy="18" r="1.8"/>',
 'plug': '<path d="M9 3v5M15 3v5M6 8h12v3a6 6 0 0 1-12 0zM12 17v4"/>',
 'chat': '<path d="M4 5h16v11H9l-5 4z"/>',
 'chart': '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
 'users': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6"/>',
 'swap': '<path d="M4 8h15l-4-4M20 16H5l4 4"/>',
 'book': '<path d="M4 4h6a3 3 0 0 1 3 3v13a2.5 2.5 0 0 0-2.5-2.5H4zM20 4h-5a2 2 0 0 0-2 2"/><path d="M20 4v13.5h-6"/>',
 'help': '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.6 2.6 0 0 1 5 1c0 1.7-2.5 2-2.5 3.5M12 17h.01"/>',
 'calc': '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 11h.01M12 11h.01M16 11h.01M8 15h.01M12 15h.01M16 15h.01M8 18h8"/>',
 'tool': '<path d="m14 7 3-3 3 3-3 3M17 4 9 12M4 20l5-5M7 13l4 4"/>',
 'head': '<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="14" width="4" height="6" rx="1.5"/><rect x="17" y="14" width="4" height="6" rx="1.5"/>',
 'build': '<path d="M4 21V5l8-2v18M12 9h8v12M8 8h.01M8 12h.01M8 16h.01M16 13h.01M16 17h.01M2 21h20"/>',
 'brief': '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V4h6v3M3 12h18"/>',
 'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 'server': '<rect x="3" y="4" width="18" height="7" rx="1.5"/><rect x="3" y="13" width="18" height="7" rx="1.5"/><path d="M7 7.5h.01M7 16.5h.01"/>',
 'scis': '<circle cx="6" cy="7" r="3"/><circle cx="6" cy="17" r="3"/><path d="M8.5 8.5 20 19M8.5 15.5 20 5"/>',
 'car': '<path d="M5 16V11l2-5h10l2 5v5M3 16h18v3H3z"/><circle cx="7.5" cy="13.5" r=".9"/><circle cx="16.5" cy="13.5" r=".9"/>',
 'phone': '<rect x="7" y="2.5" width="10" height="19" rx="2"/><path d="M11 18h2"/>',
 'drop': '<path d="M12 3s7 7.5 7 12a7 7 0 0 1-14 0c0-4.5 7-12 7-12z"/>',
 'heart': '<path d="M12 20s-8-4.6-8-10.5A4.5 4.5 0 0 1 12 7a4.5 4.5 0 0 1 8 2.5C20 15.4 12 20 12 20z"/><path d="M7 12h3l1.5-2 2 4 1.5-2H17"/>',
 'paw': '<circle cx="6.5" cy="10" r="1.8"/><circle cx="10" cy="6" r="1.8"/><circle cx="14" cy="6" r="1.8"/><circle cx="17.5" cy="10" r="1.8"/><path d="M8 17c0-3 2-5 4-5s4 2 4 5a2.5 2.5 0 0 1-4 2 2.5 2.5 0 0 1-4-2z"/>',
 'run': '<circle cx="14" cy="4.5" r="1.8"/><path d="m6 21 3-6 3 2 1-5-4-1-2 3M13 12l3 3h4"/>',
 'shirt': '<path d="M8 3 3 6l2 5 2-1v11h10V10l2 1 2-5-5-3a4 4 0 0 1-8 0z"/>',
 'flower': '<circle cx="12" cy="9" r="2.4"/><path d="M12 6.6V3.5M14.3 8.3 17 6.5M14.3 9.7 17 11.5M9.7 9.7 7 11.5M9.7 8.3 7 6.5M12 11.4V21M12 17c-2.5 0-4-1.5-4-3.5 2.5 0 4 1.5 4 3.5z"/>',
 'food': '<path d="M7 3v8M4 3v5a3 3 0 0 0 6 0V3M7 11v10M17 3c-2 2-3 5-3 8h3v10"/>',
 'home': '<path d="M3 11 12 4l9 7M5 10v10h14V10M10 20v-6h4v6"/>',
 'tel': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
 'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
 'x': '<path d="M6 6l12 12M18 6 6 18"/>',
 'down': '<path d="m6 9 6 6 6-6"/>',
 'right': '<path d="m9 6 6 6-6 6"/>',
 'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
 'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
 'callin': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/><path d="M15 3v5h5M21 3l-6 5"/>',
 'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
}
WA_SVG = ('<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="#25D366" d="M16 3C9 3 3.3 8.6 3.3 15.6c0 2.4.7 4.7 1.9 6.7L3 29l6.9-2.2a12.8 12.8 0 0 0 6.1 1.6c7 0 12.7-5.7 12.7-12.7S23 3 16 3z"/>'
          '<path fill="#fff" d="M23.3 19.4c-.3.9-1.8 1.8-2.5 1.8-.7.1-1.5.4-5-1-4.2-1.7-6.9-6-7.1-6.3-.2-.3-1.7-2.2-1.7-4.2s1-3 1.4-3.4c.4-.4.8-.5 1.1-.5h.8c.3 0 .6-.1.9.7l1.2 2.9c.1.2.2.5 0 .8l-.5.8-.6.7c-.2.2-.4.4-.2.8.2.4 1 1.7 2.2 2.7 1.5 1.3 2.7 1.7 3.1 1.9.4.2.6.2.8-.1l1.2-1.4c.3-.4.6-.3.9-.2l2.8 1.3c.4.2.7.3.8.5.1.2.1.9-.2 1.7z"/></svg>')


def i(k, c='uw-i'):
    return '<svg class="%s" viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % (c, P[k])


# ---- içerik ----
URUN = [  # sol sekme, ikon, [(ad, açıklama, link, ikon)]
 ('OnlineKaydet', 'star', [
   ('Neden OnlineKaydet?', 'İddialı olduğumuz alanlar', '/neden-onlinekaydet.html', 'star'),
   ('Tüm özellikler', 'Paket paket karşılaştırma', '/ozellikler.html', 'grid'),
   ('Tüm çözümler', 'İşinize göre hazır çözümler', '/cozumler.html', 'layout'),
   ('Altyapı ve teknoloji', 'Sunucu, yedek, güvenlik', '/altyapi-ve-teknoloji.html', 'server'),
   ('Özel projeler ve otomasyon', 'Entegrasyon, bot, rapor, portal', '/ozel-projeler-ve-otomasyon.html', 'link')]),
 ('Web sitesi', 'globe', [
   ('Web sitesi', 'Tema ve bölüm editörü, kod yazmadan', '/web-sitesi.html', 'globe'),
   ('Temalar', '20 canlı tema, sektörünüze göre', '/temalar.html', 'layout'),
   ('Site kur', 'İsteğinizi yazın, önizlemesini görün', '/site-olustur.html', 'pen'),
   ('Alan adı bağlama', 'Kendi adresinizle yayına çıkın', '/bilgi-alan-adi.html', 'link')]),
 ('Mağaza yönetimi', 'cart', [
   ('E-ticaret sitesi', 'Ürün, sepet, ödeme ve kargo', '/e-ticaret.html', 'cart'),
   ('Ürün yönetimi', 'Varyant, barkod, kategori, stok', '/urun-yonetimi.html', 'box'),
   ('Sipariş yönetimi', 'Site ve pazaryeri siparişleri tek listede', '/siparis-yonetimi.html', 'list'),
   ('Sipariş risk puanı', 'Sahte ve riskli siparişi önceden görün', '/siparis-risk-puani.html', 'info'),
   ('Buybox ve otomatik fiyat', 'Rakip fiyatına göre, sınırlarınız içinde', '/buybox-otomatik-fiyat.html', 'chart'),
   ('E-ticaret SEO', 'Google ve görsel arama ayarları', '/e-ticaret-seo.html', 'search')]),
 ('Pazarlama', 'mega', [
   ('Kampanya ve kupon', 'X al Y öde, sepet indirimi, kupon', '/kampanya-ve-kupon.html', 'tag'),
   ('Sepet hatırlatma', 'Yarım kalan siparişe WhatsApp ve SMS', '/terk-edilen-sepet-hatirlatma.html', 'cart'),
   ('Gelince haber ver', 'Stoğa girince, fiyat düşünce mesaj', '/stoga-gelince-haber-ver.html', 'chat'),
   ('Popup ve duyuru', 'Ürün vitrini, duyuru bandı ve penceresi', '/popup-ve-duyuru.html', 'layout'),
   ('Benzer ürün önerileri', 'Birlikte alınanlar ve benzerleri', '/benzer-urun-onerileri.html', 'grid'),
   ('Çarkıfelek', 'Ziyaretçi çevirsin, kupon kazansın', '/carkifelek-kupon.html', 'star'),
   ('Pazarlama araçları', 'Bülten, bildirim, sadakat', '/e-ticaret-pazarlama-araclari.html', 'mega')]),
 ('Randevu ve servis', 'cal', [
   ('Randevu ve iş takibi', 'Takvim, görev, hatırlatma', '/is-takibi.html', 'cal'),
   ('Servis takip programı', 'İş emri, servis formu, imza', '/servis-takip-programi.html', 'wrench'),
   ('Müşteri yönetimi', 'Müşteri ve cihaz geçmişi', '/bilgi-musteri-yonetimi.html', 'users'),
   ('Personel ve prim', 'Usta, ekip ve prim takibi', '/bilgi-personel-ve-prim.html', 'brief')]),
 ('Muhasebe ve stok', 'wallet', [
   ('Muhasebe ve stok', 'Kasa, cari, gün sonu', '/muhasebe-ve-stok.html', 'wallet'),
   ('Barkodlu hızlı satış', 'Kasada barkodla satış', '/barkodlu-hizli-satis-programi.html', 'barcode'),
   ('E-fatura ve e-arşiv', 'Faturayı panelden kesin', '/e-fatura-e-arsiv-entegrasyonu.html', 'receipt')]),
 ('Entegrasyonlar', 'plug', [
   ('Pazaryerleri', 'Trendyol, Hepsiburada, N11', '/pazaryeri-entegrasyonu.html', 'store'),
   ('Sanal POS', 'Kartla ödeme ve ödeme linki', '/sanal-pos-entegrasyonu.html', 'card'),
   ('Kargo', 'Gönderi ve takip numarası', '/kargo-entegrasyonu.html', 'truck'),
   ('Muhasebe ve ERP', 'Ön muhasebe bağlantıları', '/muhasebe-erp-entegrasyonu.html', 'wallet'),
   ('SMS, WhatsApp, e-posta', 'Bildirim ve hatırlatma', '/sms-whatsapp-eposta-entegrasyonu.html', 'chat'),
   ('Akakçe ve Cimri', 'Fiyat karşılaştırma XML beslemesi', '/akakce-cimri-entegrasyonu.html', 'search'),
   ('Ölçüm ve reklam', 'Analytics, Meta, Google Ads', '/olcum-reklam-entegrasyonu.html', 'chart'),
   ('Açık API', 'Kendi yazılımınızı bağlayın', '/acik-api-ve-entegrasyon.html', 'plug'),
   ('Tüm entegrasyonlar', 'Hepsini bir arada görün', '/entegrasyonlar.html', 'grid')]),
 ('B2B', 'users', [
   ('Bayi (B2B) sipariş', 'Bayilerinize özel fiyat ve sipariş', '/b2b-bayi-siparis-sistemi.html', 'users'),
   ('Bayilik programı', 'OnlineKaydet satın, kazanın', '/bayilik.html', 'brief')]),
 ('Sitenizi taşıyın', 'swap', [
   ('Altyapı geçişi', 'Excel, XML ve bağlantıdan aktarma', '/e-ticaret-altyapi-gecisi.html', 'swap'),
   ("Shopify'dan geçiş", 'Ürün CSV, varyantlar, adresler', '/shopify-dan-gecis.html', 'store'),
   ("WooCommerce'ten geçiş", 'Eklenti ve sunucu derdi olmadan', '/woocommerce-ten-gecis.html', 'store'),
   ("OpenCart'tan geçiş", 'Eklenti dosyası ya da XML', '/opencart-tan-gecis.html', 'store'),
   ("PrestaShop'tan geçiş", 'CSV ve kombinasyonlar', '/prestashop-tan-gecis.html', 'store'),
   ('IdeaSoft, ikas, Ticimax', 'T-Soft, QukaSoft, SoftTR ve diğerleri', '/turk-e-ticaret-altyapilarindan-gecis.html', 'store'),
   ('XML ile ürün aktarma', 'Adım adım rehber', '/bilgi-xml-ile-urun-aktarma.html', 'box'),
   ('Alan adı bağlama', 'Adresiniz aynı kalır', '/bilgi-alan-adi.html', 'link')]),
]
SEKTOR = [
 ('Tüm sektörler', '78 sektöre özel sayfa', '/tum-sektorler.html', 'grid'),
 ('Tüm temalar', '20 canlı tema', '/temalar.html', 'layout'),
 ('Teknik servis', 'Kombi, beyaz eşya, elektrik · 3 tema', '/sektor-kombi.html', 'wrench'),
 ('Oto servis', 'Bakım, lastik, yıkama · 1 tema', '/sektor-oto-servis.html', 'car'),
 ('Telefon ve elektronik', 'Tamir, aksesuar · 1 tema', '/sektor-telefon-tamir.html', 'phone'),
 ('Ev hizmetleri', 'Temizlik, nakliyat · 2 tema', '/sektor-temizlik.html', 'drop'),
 ('Kuaför ve güzellik', 'Kuaför, berber, spa · 2 tema', '/sektor-kuafor.html', 'scis'),
 ('Sağlık', 'Diş, diyetisyen, psikolog · 3 tema', '/sektor-dis-klinigi.html', 'heart'),
 ('Veteriner ve pet', 'Klinik, pet shop · 1 tema', '/sektor-veteriner.html', 'paw'),
 ('Spor ve eğitim', 'Stüdyo, sürücü kursu · 2 tema', '/sektor-spor-salonu.html', 'run'),
 ('Moda ve butik', 'Giyim, aksesuar · 1 tema', '/sektor-tekstil.html', 'shirt'),
 ('Çiçekçi', 'Buket, online sipariş · 1 tema', '/sektor-cicekci.html', 'flower'),
 ('Yeme içme', 'Restoran, pastane · 2 tema', '/sektor-lokanta.html', 'food'),
 ('Emlak', 'İlan, danışman · 1 tema', '/sektor-emlakci.html', 'home'),
]
KAYNAK = [
 ('Blog', 'Sektör rehberleri ve ipuçları', '/blog.html', 'book'),
 ('Bilgi bankası', 'Adım adım kullanım', '/bilgi-bankasi.html', 'help'),
 ('E-ticaret rehberleri', 'Satışa başlamadan önce', '/e-ticaret-bilgi-bankasi.html', 'cart'),
 ('Hesaplama araçları', 'Komisyon, KDV, kâr marjı, desi', '/hesaplama-araclari.html', 'calc'),
 ('Pazaryeri komisyonları', 'Trendyol, Hepsiburada, n11, Etsy', '/pazaryeri-komisyon-oranlari.html', 'chart'),
 ('Ücretsiz araçlar', 'QR kod, WhatsApp linki, barkod', '/ucretsiz-araclar.html', 'tool'),
 ('Yasal metin oluşturucu', 'Mesafeli satış, iade, KVKK', '/yasal-metin-olusturucu.html', 'receipt'),
 ('Destek', 'Sorunuz mu var?', '/destek.html', 'head'),
]
KURUM = [
 ('Neden OnlineKaydet?', 'İddialı olduğumuz alanlar', '/neden-onlinekaydet.html', 'star'),
 ('Hakkımızda', 'Biz kimiz', '/hakkimizda.html', 'build'),
 ('Bayilik', 'Bölgenizde OnlineKaydet satın', '/bayilik.html', 'users'),
 ('Kariyer', 'Açık pozisyonlar', '/kariyer.html', 'brief'),
 ('İletişim', 'Bize yazın', '/iletisim.html', 'mail'),
 ('Altyapı ve teknoloji', 'Sunucu, yedek, güvenlik', '/altyapi-ve-teknoloji.html', 'server'),
]


def it(ad, ac, href, ik):
    return ('<li><a class="uw-it" href="%s"><span class="uw-ic">%s</span><span class="uw-t"><b>%s</b><small>%s</small></span></a></li>'
            % (href, i(ik), ad, ac))


def kart(baslik='Hemen başlayın', metin='Hesabınızı açın, ilk 6 ay hiçbir ücret ödemeden kullanın. Kurulumda yanınızdayız.'):
    return ('<aside class="uw-cta-k"><p class="uw-cta-h">%s</p><p>%s</p>'
            '<a class="uw-b uw-b-dk" href="/demo.html">Ücretsiz başlayın %s</a>'
            '<button class="uw-cb" type="button" data-uw-ara>%s Sizi arayalım</button></aside>') % (baslik, metin, i('arrow'), i('callin'))


def mega_urun():
    tabs, pans = [], []
    for n, (ad, ik, items) in enumerate(URUN):
        sel = 'true' if n == 0 else 'false'
        tabs.append('<button class="uw-tab" type="button" role="tab" id="uwt%d" aria-controls="uwp%d" aria-selected="%s" tabindex="%d">%s<span>%s</span>%s</button>'
                    % (n, n, sel, 0 if n == 0 else -1, i(ik), ad, i('right', 'uw-i uw-ch')))
        pans.append('<section class="uw-grp" id="uwp%d" role="tabpanel" aria-labelledby="uwt%d"%s><p class="uw-gh">%s</p><ul class="uw-grid">%s</ul></section>'
                    % (n, n, '' if n == 0 else ' hidden', ad, ''.join(it(*x) for x in items)))
    return ('<div class="uw-mm uw-mm-mega" id="uwm1"><div class="uw-w uw-mm-in">'
            '<div class="uw-side" role="tablist" aria-orientation="vertical" aria-label="Ürün kategorileri">%s</div>'
            '<div class="uw-body">%s</div>%s</div></div>') % (''.join(tabs), ''.join(pans), kart())


def mega_liste(mid, liste, cls=''):
    return ('<div class="uw-mm uw-mm-drop %s" id="%s"><div class="uw-drop-in"><ul class="uw-grid">%s</ul></div></div>'
            % (cls, mid, ''.join(it(*x) for x in liste)))


def dd(mid, ad, ic):
    return ('<div class="uw-dd"><button class="uw-top" type="button" aria-expanded="false" aria-controls="%s">%s%s</button>%s</div>'
            % (mid, ad, i('down', 'uw-i uw-cv'), ic))


ANN = ('<div class="uw-ann" role="region" aria-label="Duyuru"><div class="uw-w uw-ann-in">'
       '<p class="uw-ann-m"><b>İlk 6 ay ücretsiz</b><span class="uw-ann-x"> · Kurulum ücreti yok, kart bilgisi istenmez</span> <a href="/fiyatlar.html#paketler">Tüm paketleri görün</a></p>'
       '<div class="uw-ann-r"><a href="/uye-girisi">%s Üye girişi</a><span class="uw-sep" aria-hidden="true"></span>'
       '<a href="%s" target="_blank" rel="noopener">%s WhatsApp</a><span class="uw-sep" aria-hidden="true"></span>'
       '<button type="button" class="uw-ann-cb" data-uw-ara>%s Sizi arayalım</button></div></div></div>') % (i('user'), WA, WA_SVG, i('head'))

NAV = ('<nav class="uw-links" aria-label="Ana menü">'
       + dd('uwm1', 'Ürün', mega_urun())
       + '<a class="uw-l" href="/neden-onlinekaydet.html">Farkımız ne?</a>'
       + '<a class="uw-l" href="/temalar.html">Temalar</a>'
       + '<a class="uw-l uw-pk" href="/fiyatlar.html">Paketler</a>'
       + dd('uwm2', 'Sektörler', mega_liste('uwm2', SEKTOR, 'uw-cols2'))
       + dd('uwm3', 'Kaynaklar', mega_liste('uwm3', KAYNAK, 'uw-cols2'))
       + dd('uwm4', 'Kurumsal', mega_liste('uwm4', KURUM, 'uw-cols2'))
       + '</nav>')

HDR = ('<header class="uw" id="uw"><div class="uw-w uw-in">'
       '<a class="uw-logo" href="/" aria-label="OnlineKaydet ana sayfa"><img src="/logo-renkli-s.png" alt="OnlineKaydet" width="160" height="31"></a>'
       + NAV +
       '<div class="uw-cta"><a class="uw-b uw-b-ac" href="/e-ticaret-altyapi-gecisi.html">Sitenizi taşıyın</a>'
       '<a class="uw-b uw-b-dk" href="/demo.html">Ücretsiz başlayın</a></div>'
       '<a class="uw-sq uw-ph" href="tel:%s" aria-label="Bizi arayın">%s</a>'
       '<button class="uw-sq uw-bur" type="button" aria-label="Menüyü aç" aria-expanded="false" aria-controls="uwsh">%s</button>'
       '</div></header>') % (TEL, i('tel'), i('menu'))


def sh_grp(ad, liste):
    return ('<details class="uw-sg"><summary>%s%s</summary><div>%s</div></details>'
            % (ad, i('down', 'uw-i uw-cv'), ''.join('<a href="%s">%s<span>%s</span></a>' % (h, i(k), a) for a, _, h, k in liste)))


SHEET = ('<div class="uw-sh" id="uwsh" hidden><div class="uw-sh-bg" data-uw-kapat></div>'
         '<div class="uw-sh-p" role="dialog" aria-modal="true" aria-label="Menü">'
         '<div class="uw-sh-top"><a href="/" aria-label="OnlineKaydet ana sayfa"><img src="/logo-renkli-s.png" alt="OnlineKaydet" width="140" height="27"></a>'
         '<button class="uw-sq" type="button" data-uw-kapat aria-label="Menüyü kapat">%s</button></div>'
         '<nav aria-label="Mobil menü">%s%s'
         '<a class="uw-sl" href="/neden-onlinekaydet.html">Farkımız ne?%s</a>'
         '<a class="uw-sl" href="/temalar.html">Temalar%s</a>'
         '<a class="uw-sl" href="/fiyatlar.html">Paketler ve fiyatlar%s</a>%s%s</nav>'
         '<div class="uw-sh-bt"><a class="uw-b uw-b-dk" href="/demo.html">Ücretsiz başlayın</a><a class="uw-b uw-b-ac" href="/e-ticaret-altyapi-gecisi.html">Sitenizi taşıyın</a>'
         '<a class="uw-b uw-b-ln" href="/uye-girisi">%s Üye girişi</a></div>'
         '<div class="uw-sh-tel"><span class="uw-ic">%s</span><div><b>Bir sorunuz mu var?</b><span>Numaranızı bırakın, sizi arayalım.</span></div>'
         '<button type="button" data-uw-ara>Sizi arayalım</button></div>'
         '<div class="uw-sh-c"><a href="tel:%s">%s Hemen arayın</a><a href="%s" target="_blank" rel="noopener">%s WhatsApp</a></div>'
         '</div></div>') % (
    i('x'),
    sh_grp('Ürün', [x for g in URUN for x in g[2][:2]]), sh_grp('Sektörler', SEKTOR),
    i('right'), i('right'), i('right'),
    sh_grp('Kaynaklar', KAYNAK), sh_grp('Kurumsal', KURUM),
    i('user'), i('callin'), TEL, i('tel'), WA, WA_SVG)

MODAL = ('<dialog class="uw-md" id="arayalim" aria-labelledby="uw-md-h">'
         '<form class="uw-md-f" novalidate><button class="uw-sq uw-md-x" type="button" data-uw-mx aria-label="Kapat">%s</button>'
         '<p class="uw-md-k">%s Sizi arayalım</p>'
         '<h2 id="uw-md-h">Numaranızı bırakın, uzmanımız sizi arasın</h2>'
         '<p class="uw-md-s">Paketler, kurulum ve sitenizi taşıma hakkındaki sorularınızı mesai saatlerinde telefonla yanıtlıyoruz.</p>'
         '<label class="uw-fl"><span>Adınız</span><input name="name" autocomplete="name" required minlength="2" placeholder="Ad soyad"></label>'
         '<label class="uw-fl"><span>Telefonunuz</span><span class="uw-tel"><em>+90</em><input name="phone" type="tel" inputmode="tel" autocomplete="tel-national" required placeholder="5xx xxx xx xx"></span></label>'
         '<label class="uw-fl"><span>Konu</span><select name="konu"><option>Paketler ve fiyat</option><option>Sitemi taşımak istiyorum</option><option>E-ticaret ve pazaryeri</option><option>Randevu ve servis takibi</option><option>Diğer</option></select></label>'
         '<input name="website" tabindex="-1" autocomplete="off" aria-hidden="true" class="uw-hp">'
         '<label class="uw-ok"><input type="checkbox" name="kvkk" required><span><a href="/kvkk.html" target="_blank">Aydınlatma metnini</a> okudum; bu bilgilerle aranmayı kabul ediyorum.</span></label>'
         '<button class="uw-b uw-b-dk uw-md-go" type="submit">Beni arayın</button>'
         '<p class="uw-md-n">%s Hafta içi 09:00–18:00 arası dönüş yapıyoruz</p>'
         '<p class="uw-md-r" role="status" aria-live="polite"></p>'
         '</form></dialog>') % (i('x'), i('callin'), i('clock'))

FAB = ('<div class="uw-fab" id="uwfab"><button type="button" class="uw-fab-m" data-uw-ara><span class="uw-fab-ic">%s</span>'
       '<span class="uw-fab-t"><b>Sizi arayalım</b><small>Numaranızı bırakın</small></span></button>'
       '<div class="uw-fab-s"><a href="tel:%s" aria-label="Bizi arayın">%s</a><a href="%s" target="_blank" rel="noopener" aria-label="WhatsApp ile yazın">%s</a></div></div>'
       ) % (i('callin'), TEL, i('tel'), WA, WA_SVG)

BLOK = '<!--nxh-->' + ANN + HDR + SHEET + '<!--/nxh-->'
# Bilgi, blog ve destek sayfaları bilgi almak için açılır: satış şeridi (ücretsiz dene / teklif al) gösterilmez
BLOK_BILGI = '<!--nxh-->' + HDR + SHEET + '<!--/nxh-->'
BILGI_SAYFA = {'bilgi-bankasi.html', 'sss.html', 'destek.html', 'sozluk.html', 'hata-kodlari.html', 'gizlilik.html',
               'kvkk.html', 'kullanim-kosullari.html', 'cerez-politikasi.html', 'mesafeli-satis-iade.html',
               'e-ticaret-bilgi-bankasi.html', 'site-haritasi.html', 'blog.html'}


BILGI_TEMIZ = [
    (r'<a class="uw-b uw-b-dk" href="/demo\.html">Ücretsiz başlayın(?: <svg.*?</svg>)?</a>', '<a class="uw-b uw-b-dk" href="/bilgi-bankasi.html">Bilgi bankası</a>'),
    (r'<a class="btn fil" href="/demo\.html">Ücretsiz deneyin</a><a class="btn bos" href="#teklif">Teklif alın</a>', ''),
    (r'<a class="btn bos" href="#teklif">Teklif alın</a>', ''),
    (r'<a class="btn fil" href="/demo\.html">Ücretsiz deneyin</a>', ''),
    (r'<section class="sec"><div class="w"><div class="yz"><h2 style="margin-top:0">Hemen deneyin</h2>.*?</section>', ''),
    (r'<section class="son" id="teklif">.*?</section>', ''),
]
ARAMA_KUTU = ('<form action="/bilgi-bankasi.html" class="araf" role="search" style="margin:14px 0">'
              '<input type="search" name="q" placeholder="Bilgi bankasında ara" aria-label="Bilgi bankasında ara">'
              '<button class="btn dolu" type="submit">Ara</button></form>')
TOC_JS = ('<script>(function(){var h=[].slice.call(document.querySelectorAll("main h2")).filter(function(x){return !/Diğer rehberler|İlgili sayfalar|Sık sorulan|Teklif|Hemen|Bu rehber/.test(x.textContent)});if(h.length<3)return;'
          'var n=document.createElement("nav");n.className="bbtoc";n.setAttribute("aria-label","Bu sayfada");'
          'n.innerHTML="<b>Bu sayfada</b>";var ul=document.createElement("ol");h.forEach(function(x,i){'
          'if(!x.id)x.id="adim-"+(i+1);var li=document.createElement("li"),a=document.createElement("a");'
          'a.href="#"+x.id;a.textContent=x.textContent;li.appendChild(a);ul.appendChild(li)});n.appendChild(ul);'
          'var k=document.querySelector("main h1");if(k)k.insertAdjacentElement("afterend",n)})();</script>')

def bilgi_temizle(s, name):
    # bilgi sayfalarında satış çağrıları (ücretsiz başla, teklif, satış bandı) yer almaz
    for a, b in BILGI_TEMIZ:
        s = re.sub(a, b, s, flags=re.S)
    if name.startswith('bilgi-') and name != 'bilgi-bankasi.html' and 'class="araf" role="search" style="margin:14px 0"' not in s:
        s = re.sub(r'(</h1>)', lambda m: m.group(1) + ARAMA_KUTU, s, count=1)
    if name.startswith('bilgi-') and name != 'bilgi-bankasi.html' and 'class="rhoy"' not in s:
        slug = name[:-5]
        kutu = ('<section class="sec"><div class="w"><div class="rhoy" data-slug="%s" style="margin:8px 0 28px;padding:18px 20px;border-radius:14px;background:var(--p-f6ecf6,#f6ecf6)">'
                '<p style="margin:0 0 10px"><b>Bu rehber yardımcı oldu mu?</b></p><div style="display:flex;gap:8px;flex-wrap:wrap">'
                '<button type="button" class="btn bos" data-v="1">Evet</button><button type="button" class="btn bos" data-v="0">Hayır</button></div>'
                '<p class="rhoy-m" aria-live="polite" style="margin:10px 0 0;font-size:14px"></p></div></div></section>') % slug
        js = ('<script>(function(){var k=document.querySelector(".rhoy");if(!k)return;k.addEventListener("click",function(e){'
              'var b=e.target.closest("[data-v]");if(!b)return;var m=k.querySelector(".rhoy-m");'
              'k.querySelectorAll("[data-v]").forEach(function(x){x.disabled=true});'
              'fetch((window.OK_API||"")+"/api/public/rehber-oy",{method:"POST",headers:{"Content-Type":"application/json"},'
              'body:JSON.stringify({slug:k.dataset.slug,yardimci:b.dataset.v==="1"})}).then(function(r){if(!r.ok)throw 0;'
              'm.textContent="Teşekkürler, geri bildiriminiz kaydedildi."}).catch(function(){m.textContent="Kaydedilemedi, lütfen tekrar deneyin.";'
              'k.querySelectorAll("[data-v]").forEach(function(x){x.disabled=false})})})})();</script>')
        anc = '<section class="sec"><div class="w"><h2 style="margin-top:0">Diğer rehberler'
        if anc in s:
            s = s.replace(anc, kutu + anc, 1)
        s = s.replace('</body>', js + '</body>', 1)
    if name.startswith('bilgi-') and name != 'bilgi-bankasi.html':
        s = re.sub(r'<script>\(function\(\)\{var h=\[\]\.slice\.call\(document\.querySelectorAll\("main h2"\)\).*?</script>', '', s, flags=re.S)
        s = s.replace('</body>', TOC_JS + '</body>', 1)
    return s


# Bilgi amaçlı sayfalar: satış şeridi, teklif ve alt satış barı gösterilmez
BILGI_EK = {'hakkimizda.html', 'iletisim.html', 'kariyer.html', 'ara.html', '404.html', 'm.html', 'sikayet-ve-oneri.html',
            'yasal-metin-olusturucu.html', 'hesaplama-araclari.html', 'ucretsiz-araclar.html', 'desi-hesaplama.html',
            'kdv-hesaplama.html', 'iskonto-hesaplama.html', 'kar-marji-hesaplama.html', 'komisyon-hesaplama.html',
            'yuzde-hesaplama.html', 'barkod-olusturucu.html', 'qr-kod-olusturucu.html', 'qr-menu-olusturucu.html',
            'whatsapp-link-olusturma.html', 'carkifelek-kupon.html', 'kampanya-ve-kupon.html', 'sablonlar.html',
            'fiyat-teklifi-sablonu.html', 'servis-formu-sablonu.html', 'garanti-belgesi-sablonu.html',
            'teslim-tutanagi.html', 'tahsilat-makbuzu.html', 'proforma-fatura.html', 'musteri-mesaj-sablonlari.html',
            'sozluk.html', 'hata-kodlari.html', 'site-haritasi.html', 'sss.html', 'destek.html'}


MBN_YENI = ('<nav class="mbn" aria-label="Hızlı gezinme"><a class="mbn-ara" href="tel:+905444444004" aria-label="Hemen ara"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg><span>Hemen ara</span></a><a class="mbn-cta" href="/demo.html">Ücretsiz deneyin</a></nav>')


def mbn_ayarla(s, name):
    # Ticimax tarzı alt bar: satış sayfalarında tek tam genişlikte düğme; bilgi sayfalarında bar yok
    if bilgi_sayfa(name):
        return re.sub(r'<nav class="mbn".*?</nav>', '', s, flags=re.S)
    return re.sub(r'<nav class="mbn".*?</nav>', lambda m: MBN_YENI, s, flags=re.S)


def bilgi_sayfa(name):
    n = os.path.basename(name or '')
    if n in BILGI_SAYFA or n in BILGI_EK or n.startswith(('bilgi-', 'blog')):
        return True
    return 'hesaplama' in n or 'sablon' in n
SON = '<!--uwx-->' + MODAL + FAB + '<!--/uwx-->'
HEAD = '<link rel="stylesheet" href="/v9/ust-w.css?v=%s"><script src="/v9/ust-w.js?v=%s" defer></script>' % (V, V)

ATLA = {'a-onizleme.html', 'ana-sayfa-astryx.html', 'yeni-ana-sayfa.html', 'temalar-live.html', 'tasarim-kuafor5.html',
        'yon4.html', 'yon5.html', 'yon6.html', 'yon7.html', 'site-onizleme.html', '404.html'}


def isle(s, name=''):
    blok = BLOK_BILGI if bilgi_sayfa(name) else BLOK
    # eski kabuk parçaları
    s = re.sub(r'<!--KST-->\s*<div class="kst2".*?</button></div>', '', s, flags=re.S)
    s = re.sub(r'<div class="kst"[^>]*>.*?</div>(?=\s*<header)', '', s, count=1, flags=re.S)
    s = re.sub(r'<!--nxh-->.*?<!--/nxh-->', '<!--UWYER-->', s, count=1, flags=re.S)
    s = re.sub(r'<header class="ust" id="ust">.*?</header>', '<!--UWYER-->', s, count=1, flags=re.S)
    s = re.sub(r'<div class="mmenu(?: mm)?" id="mmenu">.*?<!--/mm-->\s*</div>', '', s, count=1, flags=re.S)
    if '<!--UWYER-->' not in s:
        return None
    s = s.replace('<!--UWYER-->', blok, 1)
    s = re.sub(r'<!--uwx-->.*?<!--/uwx-->', '', s, flags=re.S)
    s = s.replace('</body>', SON + '</body>', 1)
    s = re.sub(r'<link rel="stylesheet" href="/v9/ust-w\.css[^"]*"><script src="/v9/ust-w\.js[^"]*" defer></script>', '', s)
    s = s.replace('</head>', HEAD + '</head>', 1)
    return s


if __name__ == '__main__':
    n, atl = 0, []
    for f in sorted(glob.glob(os.path.join(S, '*.html'))):
        b = os.path.basename(f)
        if b in ATLA:
            continue
        t = open(f, encoding='utf-8').read()
        y = isle(t, b)
        if y is None:
            atl.append(b); continue
        if bilgi_sayfa(b):
            y = bilgi_temizle(y, b)
        y = mbn_ayarla(y, b)
        if y != t:
            open(f, 'w', encoding='utf-8').write(y); n += 1
    print('güncellendi', n, 'atlandı', atl)
