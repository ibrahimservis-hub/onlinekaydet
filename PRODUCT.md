# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Türkiye'deki küçük işletme sahipleri (kombi/klima servisi, kuaför, çiçekçi, emlakçı, diş kliniği, nakliyat, oto servis, restoran ve 78 sektörün diğerleri). Telefondan bakarlar, "bana böyle bir site olur mu" sorusuna cevap ararlar. Bu temalar onların müşterilerine (mahalle sakinleri, randevu ya da servis isteyen kişiler) gösterilecek sitelerin örnekleridir.

## Product Purpose
OnlineKaydet, işletmeye hazır web sitesi + yönetim paneli (servis kaydı, randevu, sipariş, e-ticaret) verir; ilk 6 ay ücretsiz. Tema önizlemeleri (site/tema-onizleme/yeni/01-20) satışın vitrini: işletme sahibi kendi sektörünün temasını görür, "Bu siteyi kuralım" der. Başarı: önizleyen kişinin siteyi kendi işi gibi hissedip talep bırakması.

## Positioning
Şablon değil, çalışan bir işletme sitesi: randevu/servis talebi, takip numarası, sepet, sektöre özel araçlar (hata kodu sorgulama, fiyat hesaplama) ve panelden her bölümün düzenlenebilmesi.

## Operating Context
Önizleme sayfası (site-onizleme.html) temayı iframe içinde açar ve site-kur.js ile firma adı, ilçe/il, sektör metni, renk, versiyon (1/2/3), stil ve tasarım dili uygular. Temalar statik HTML; ortak OK betiği sepet, form ve takip kaydını tarayıcıda tutar.

## Capabilities and Constraints
- Her temada: mobil alt çubuk, mobil menü, footer; her bölüm panelden düzenlenebilir (metin, yazı tipi, görsel).
- Telefon numarası görünür metin olarak yazılmaz; arama düğmeleri numarayı taşır.
- Görseller gerçek ücretsiz fotoğraflardır (Pexels); üretilmiş görsel ya da ikon/vektör illüstrasyon yerine konmaz.
- Temalar birbirinden farklı olmalı; aynı iskelet tekrar edilmemeli.
- site-kur.js'in kullandığı kancalar korunur: section.h ve h1, .lead, .cards > .card, .prg > .pc, .cat > a, .zn-g .zn-c, svg.lgo, .nm b[data-n], .br.
- Tasarım yapay zekâ yapımı gibi görünmemeli.

## Brand Commitments
Her temanın kendi örnek markası var (Isı Usta, Beyaz Servis, Volt & Su, Motor Atölye, Pırıl Temizlik, Yük Nakliyat, Makas, Lumi Estetik, Gülüş Diş, Anahtar Emlak, Denge Diyet, İç Ses, Form Stüdyo, Atlas Butik, Bahar Çiçek, Fırın 1923, Teknofix, Sofra, Direksiyon ve diğerleri). Arayüz dili Türkçe.

## Evidence on Hand
Sahte yorum, sahte müşteri sayısı ya da uydurma istatistik eklenmez; mevcut örnek metinler "örnek" niteliğindedir ve müşteri kendi bilgisiyle değiştirir.
