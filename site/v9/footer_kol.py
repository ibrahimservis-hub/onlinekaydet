# -*- coding: utf-8 -*-
"""Footer bağlantı sütunları (tek kaynak). nx_kabuk.py ve footer_uygula.py kullanır."""
SUT = [
 ('Ürün', [('Çözümler', '/cozumler.html'), ('Web sitesi', '/web-sitesi.html'), ('E-ticaret', '/e-ticaret.html'),
           ('Randevu ve iş takibi', '/is-takibi.html'), ('Muhasebe ve stok', '/muhasebe-ve-stok.html'),
           ('Özel projeler', '/ozel-projeler-ve-otomasyon.html'), ('Temalar', '/temalar.html'), ('Paketler', '/fiyatlar.html')]),
 ('E-ticaret özellikleri', [('Sepet hatırlatma', '/terk-edilen-sepet-hatirlatma.html'), ('Gelince haber ver', '/stoga-gelince-haber-ver.html'),
           ('Popup ve duyuru', '/popup-ve-duyuru.html'), ('Benzer ürün önerileri', '/benzer-urun-onerileri.html'),
           ('Çarkıfelek', '/carkifelek-kupon.html'), ('Akakçe ve Cimri', '/akakce-cimri-entegrasyonu.html'),
           ('Buybox ve otomatik fiyat', '/buybox-otomatik-fiyat.html'), ('Sipariş risk puanı', '/siparis-risk-puani.html')]),
 ('Sektörler', [('Teknik servis', '/sektor-kombi.html'), ('Kuaför', '/sektor-kuafor.html'), ('Oto servis', '/sektor-oto-servis.html'),
           ('Klima servisi', '/sektor-klima.html'), ('Diş kliniği', '/sektor-dis-klinigi.html'), ('Lokanta', '/sektor-lokanta.html'),
           ('Emlakçı', '/sektor-emlakci.html'), ('Tüm sektörler', '/tum-sektorler.html')]),
 ('Sitenizi taşıyın', [("Shopify'dan geçiş", '/shopify-dan-gecis.html'), ("WooCommerce'ten geçiş", '/woocommerce-ten-gecis.html'),
           ("OpenCart'tan geçiş", '/opencart-tan-gecis.html'), ("PrestaShop'tan geçiş", '/prestashop-tan-gecis.html'),
           ('IdeaSoft, ikas, Ticimax', '/turk-e-ticaret-altyapilarindan-gecis.html')]),
 ('Kaynaklar', [('Blog', '/blog.html'), ('Bilgi bankası', '/bilgi-bankasi.html'), ('E-ticaret rehberleri', '/e-ticaret-bilgi-bankasi.html'),
           ('Entegrasyonlar', '/entegrasyonlar.html'), ('Sözlük', '/sozluk.html'), ('Hesaplama araçları', '/hesaplama-araclari.html'),
           ('Pazaryeri komisyonları', '/pazaryeri-komisyon-oranlari.html'), ('Destek', '/destek.html')]),
 ('Kurumsal', [('Hakkımızda', '/hakkimizda.html'), ('Kariyer', '/kariyer.html'), ('İletişim', '/iletisim.html'), ('Bayilik', '/bayilik.html'),
           ('Altyapı ve teknoloji', '/altyapi-ve-teknoloji.html'), ('Veri güvenliği', '/bilgi-ve-veri-guvenligi.html'),
           ('KVKK ve gizlilik', '/kvkk.html')]),
]
KOL2 = '<div class="kol2" data-kol2>' + ''.join(
    '<div><h3>%s</h3>%s</div>' % (b, ''.join('<a href="%s">%s</a>' % (u, t) for t, u in L)) for b, L in SUT) + '</div>'
