"""Sektör dili: her sektör için panelde görünen teknik servis kelimelerinin (usta, teknisyen, cihaz, arıza, servis kaydı, yedek parça,
garanti ...) o işe uygun karşılıkları. Menü etiketleri (terms) ve kelime düzeyi sözlük (lex) buradan üretilir.
Teknik servis sektörleri (kombi, klima, ...) değişmez: orada bu kelimeler zaten doğrudur."""

# alan sırası: kisi (tekil/çoğul), is (tekil/çoğul: panelde 'servis kaydı'), cihaz (tekil/çoğul), sorun (tekil),
#              garanti (tekil), stok, yer, gun, teklif
F = ("kisi", "is", "cihaz", "sorun", "garanti", "stok", "yer", "gun", "teklif")


def _r(kisi, is_, cihaz, sorun, garanti, stok, yer, gun, teklif):
    return dict(zip(F, (kisi, is_, cihaz, sorun, garanti, stok, yer, gun, teklif)))


ROWS = {
    # --- güzellik / bakım
    "kuafor": _r("Uzman/Uzmanlar", "Randevu/Randevu Defteri", "Hizmet/Hizmetler", "Şikâyet", "Memnuniyet", "Ürün ve Sarf Stoku", "Koltuk Takibi", "Günün Randevuları", "Paket Teklifleri"),
    "guzellik": _r("Uzman/Uzmanlar", "Seans/Seans Defteri", "Uygulama/Uygulamalar", "Şikâyet", "Memnuniyet", "Ürün ve Sarf Stoku", "Kabin Takibi", "Günün Seansları", "Paket Teklifleri"),
    "tirnak_studyo": _r("Uzman/Uzmanlar", "Randevu/Randevu Defteri", "Uygulama/Uygulamalar", "Şikâyet", "Memnuniyet", "Ürün ve Sarf Stoku", "Masa Takibi", "Günün Randevuları", "Paket Teklifleri"),
    "estetik_merkezi": _r("Uzman/Uzmanlar", "Randevu/Randevu Defteri", "Hasta/Hastalar", "Şikâyet", "Memnuniyet", "Ürün ve Sarf Stoku", "Oda Takibi", "Günün Randevuları", "Tedavi Paketleri"),
    "spa_hamam": _r("Terapist/Terapistler", "Randevu/Randevu Defteri", "Hizmet/Hizmetler", "Şikâyet", "Memnuniyet", "Ürün ve Sarf Stoku", "Kabin Takibi", "Günün Randevuları", "Paket Teklifleri"),
    "dovme_studyo": _r("Sanatçı/Sanatçılar", "Randevu/Randevu Defteri", "Tasarım/Tasarımlar", "Şikâyet", "Memnuniyet", "Ürün ve Sarf Stoku", "Koltuk Takibi", "Günün Randevuları", "Çalışma Teklifleri"),
    "evcil_hayvan": _r("Bakım Uzmanı/Bakım Uzmanları", "Randevu/Randevu Defteri", "Hayvan/Hayvanlar", "Şikâyet", "Memnuniyet", "Ürün ve Sarf Stoku", "Pansiyon Takibi", "Günün Randevuları", "Paket Teklifleri"),
    # --- sağlık / danışmanlık
    "dis_klinigi": _r("Hekim/Hekimler", "Randevu/Randevu Defteri", "Hasta/Hastalar", "Şikâyet", "Memnuniyet", "Sarf Malzeme Stoku", "Oda Takibi", "Günün Randevuları", "Tedavi Planları"),
    "psikolog": _r("Terapist/Terapistler", "Seans/Seans Defteri", "Danışan/Danışanlar", "Konu", "Memnuniyet", "Sarf Malzeme Stoku", "Oda Takibi", "Günün Seansları", "Seans Paketleri"),
    "diyetisyen": _r("Diyetisyen/Diyetisyenler", "Randevu/Randevu Defteri", "Danışan/Danışanlar", "Konu", "Memnuniyet", "Ürün Stoku", "Görüşme Takibi", "Günün Randevuları", "Program Paketleri"),
    "fizyoterapi": _r("Fizyoterapist/Fizyoterapistler", "Seans/Seans Defteri", "Hasta/Hastalar", "Şikâyet", "Memnuniyet", "Sarf Malzeme Stoku", "Kabin Takibi", "Günün Seansları", "Tedavi Paketleri"),
    "veteriner": _r("Veteriner Hekim/Veteriner Hekimler", "Randevu/Randevu Defteri", "Hasta/Hastalar", "Şikâyet", "Memnuniyet", "İlaç ve Mama Stoku", "Muayene Odası Takibi", "Günün Randevuları", "Tedavi Teklifleri"),
    "aile_danisman": _r("Danışman/Danışmanlar", "Seans/Seans Defteri", "Danışan/Danışanlar", "Konu", "Memnuniyet", "Materyal Stoku", "Oda Takibi", "Günün Seansları", "Seans Paketleri"),
    "optik": _r("Optisyen/Optisyenler", "Randevu/Randevu Defteri", "Müşteri/Müşteriler", "Şikâyet", "Garanti", "Gözlük ve Lens Stoku", "Atölye Takibi", "Günün Randevuları", "Teklifler"),
    # --- hukuk / finans / çeviri
    "avukat": _r("Avukat/Avukatlar", "Dosya/Dosyalar", "Müvekkil/Müvekkiller", "Konu", "Memnuniyet", "Kırtasiye Stoku", "Görüşme Takibi", "Günün Görüşmeleri", "Ücret Teklifleri"),
    "muhasebe": _r("Müşavir/Müşavirler", "Dosya/Dosyalar", "Mükellef/Mükellefler", "Konu", "Memnuniyet", "Kırtasiye Stoku", "Görüşme Takibi", "Günün Görüşmeleri", "Hizmet Teklifleri"),
    "tercume": _r("Tercüman/Tercümanlar", "Çeviri Kaydı/Çeviri Kayıtları", "Belge/Belgeler", "Konu", "Revizyon", "Kırtasiye Stoku", "Teslim Takibi", "Bugünkü Teslimler", "Çeviri Teklifleri"),
    # --- eğitim
    "surucu_kursu": _r("Eğitmen/Eğitmenler", "Kursiyer Kaydı/Kursiyer Kayıtları", "Kursiyer/Kursiyerler", "Konu", "Memnuniyet", "Direksiyon Araç Stoku", "Sınıf ve Araç Takibi", "Günün Dersleri", "Kurs Teklifleri"),
    "src_kursu": _r("Eğitmen/Eğitmenler", "Kursiyer Kaydı/Kursiyer Kayıtları", "Kursiyer/Kursiyerler", "Konu", "Memnuniyet", "Eğitim Materyali Stoku", "Sınıf Takibi", "Günün Dersleri", "Kurs Teklifleri"),
    "etut_merkezi": _r("Eğitmen/Eğitmenler", "Öğrenci Kaydı/Öğrenci Kayıtları", "Öğrenci/Öğrenciler", "Konu", "Memnuniyet", "Kitap ve Materyal Stoku", "Sınıf Takibi", "Günün Dersleri", "Kayıt Teklifleri"),
    "dil_okulu": _r("Eğitmen/Eğitmenler", "Öğrenci Kaydı/Öğrenci Kayıtları", "Öğrenci/Öğrenciler", "Konu", "Memnuniyet", "Kitap ve Materyal Stoku", "Sınıf Takibi", "Günün Dersleri", "Kayıt Teklifleri"),
    "muzik_kursu": _r("Eğitmen/Eğitmenler", "Öğrenci Kaydı/Öğrenci Kayıtları", "Öğrenci/Öğrenciler", "Konu", "Memnuniyet", "Enstrüman ve Materyal Stoku", "Stüdyo Takibi", "Günün Dersleri", "Kayıt Teklifleri"),
    "anaokulu": _r("Öğretmen/Öğretmenler", "Çocuk Kaydı/Çocuk Kayıtları", "Çocuk/Çocuklar", "Konu", "Memnuniyet", "Materyal Stoku", "Sınıf Takibi", "Günün Programı", "Kayıt Teklifleri"),
    "ozel_ders": _r("Eğitmen/Eğitmenler", "Öğrenci Kaydı/Öğrenci Kayıtları", "Öğrenci/Öğrenciler", "Konu", "Memnuniyet", "Materyal Stoku", "Ders Takibi", "Günün Dersleri", "Ders Paketleri"),
    "bilgisayar_kursu": _r("Eğitmen/Eğitmenler", "Kursiyer Kaydı/Kursiyer Kayıtları", "Kursiyer/Kursiyerler", "Konu", "Memnuniyet", "Ekipman Stoku", "Sınıf Takibi", "Günün Dersleri", "Kurs Teklifleri"),
    "yuzme_kursu": _r("Eğitmen/Eğitmenler", "Kursiyer Kaydı/Kursiyer Kayıtları", "Kursiyer/Kursiyerler", "Konu", "Memnuniyet", "Ekipman Stoku", "Havuz Takibi", "Günün Dersleri", "Kurs Teklifleri"),
    "spor_salonu": _r("Antrenör/Antrenörler", "Üye Kaydı/Üye Kayıtları", "Üye/Üyeler", "Konu", "Memnuniyet", "Ekipman ve Ürün Stoku", "Salon Takibi", "Günün Dersleri", "Üyelik Teklifleri"),
    "yoga_dans": _r("Eğitmen/Eğitmenler", "Üye Kaydı/Üye Kayıtları", "Üye/Üyeler", "Konu", "Memnuniyet", "Ekipman Stoku", "Stüdyo Takibi", "Günün Dersleri", "Üyelik Teklifleri"),
    # --- satış / üretim
    "eticaret": _r("Çalışan/Çalışanlar", "Sipariş/Siparişler", "Ürün/Ürünler", "Şikâyet", "İade ve Değişim", "Ürün Stoğu", "Depo ve Paketleme", "Bugünkü Kargolar", "Toplu Alım Teklifleri"),
    "tekstil": _r("Üretim Personeli/Üretim Ekibi", "Sipariş/Siparişler", "Ürün/Ürünler", "Şikâyet", "İade ve Reklamasyon", "Hammadde ve Stok", "Üretim Takibi", "Bugünkü Sevkiyatlar", "Numune ve Teklifler"),
    "market": _r("Personel/Personel", "Sipariş/Siparişler", "Ürün/Ürünler", "Şikâyet", "İade ve Değişim", "Raf ve Depo Stoku", "Hazırlama Takibi", "Bugünkü Teslimatlar", "Toplu Alım Teklifleri"),
    "cicekci": _r("Personel/Personel", "Sipariş/Siparişler", "Ürün/Ürünler", "Şikâyet", "İade ve Değişim", "Çiçek ve Malzeme Stoku", "Hazırlama Takibi", "Bugünkü Teslimatlar", "Organizasyon Teklifleri"),
    "pastane": _r("Personel/Personel", "Sipariş/Siparişler", "Ürün/Ürünler", "Şikâyet", "İade ve Değişim", "Hammadde Stoku", "Fırın ve Üretim Takibi", "Bugünkü Siparişler", "Özel Sipariş Teklifleri"),
    "kuyumcu_saat": _r("Usta/Ustalar", "Tamir Kaydı/Tamir Kayıtları", "Saat ve Takı/Saat ve Takılar", "Sorun", "Garanti", "Parça ve Malzeme Stoku", "Tezgâh Takibi", "Bugünkü Teslimler", "Tamir Teklifleri"),
    "matbaa": _r("Operatör/Operatörler", "İş Emri/İş Emirleri", "Baskı İşi/Baskı İşleri", "Sorun", "Reklamasyon", "Kâğıt ve Mürekkep Stoku", "Üretim Takibi", "Bugünkü Teslimler", "Baskı Teklifleri"),
    "terzi": _r("Terzi/Terziler", "Sipariş/Siparişler", "Kıyafet/Kıyafetler", "Sorun", "Düzeltme", "Kumaş ve Malzeme Stoku", "Prova Takibi", "Bugünkü Provalar", "Dikim Teklifleri"),
    "mimar": _r("Mimar/Mimarlar", "Proje Kaydı/Proje Kayıtları", "Proje/Projeler", "Konu", "Revizyon", "Malzeme Numune Stoku", "Proje Takibi", "Günün Görüşmeleri", "Proje Teklifleri"),
    "mobilya": _r("Usta/Ustalar", "İş Emri/İş Emirleri", "Mobilya/Mobilyalar", "Sorun", "Garanti", "Malzeme Stoku", "Atölye Takibi", "Günün İş Haritası", "Fiyat Teklifleri"),
    # --- yemek / etkinlik
    "lokanta": _r("Personel/Personel", "Sipariş/Siparişler", "Masa/Masalar", "Şikâyet", "Geri Bildirim", "Mutfak Stoku", "Masa Takibi", "Bugünkü Rezervasyonlar", "Grup ve Etkinlik Teklifleri"),
    "catering": _r("Personel/Personel", "Sipariş/Siparişler", "Menü/Menüler", "Şikâyet", "Geri Bildirim", "Mutfak ve Malzeme Stoku", "Organizasyon Takibi", "Bugünkü Organizasyonlar", "Organizasyon Teklifleri"),
    "dugun_salonu": _r("Personel/Personel", "Rezervasyon/Rezervasyonlar", "Salon/Salonlar", "Konu", "Geri Bildirim", "Ekipman ve Malzeme Stoku", "Salon Takibi", "Bugünkü Organizasyonlar", "Organizasyon Teklifleri"),
    "dj_muzik": _r("Teknisyen/Teknisyenler", "Etkinlik Kaydı/Etkinlik Kayıtları", "Ekipman/Ekipmanlar", "Sorun", "Geri Bildirim", "Ekipman Stoku", "Depo Takibi", "Bugünkü Etkinlikler", "Etkinlik Teklifleri"),
    "fotografci": _r("Fotoğrafçı/Fotoğrafçılar", "Çekim Kaydı/Çekim Kayıtları", "Çekim/Çekimler", "Konu", "Revizyon", "Ekipman ve Albüm Stoku", "Stüdyo Takibi", "Bugünkü Çekimler", "Çekim Teklifleri"),
    "tur_organizasyon": _r("Rehber/Rehberler", "Rezervasyon/Rezervasyonlar", "Tur/Turlar", "Konu", "Geri Bildirim", "Ekipman Stoku", "Program Takibi", "Bugünkü Turlar", "Tur Teklifleri"),
    # --- araç / taşıma
    "oto_servis": _r("Usta/Ustalar", "İş Emri/İş Emirleri", "Araç/Araçlar", "Arıza", "Garanti", "Yedek Parça", "Servis Takibi", "Günün İş Haritası", "Fiyat Teklifleri"),
    "oto_cekici": _r("Sürücü/Sürücüler", "Çağrı/Çekici Çağrıları", "Araç/Araçlar", "Arıza", "Memnuniyet", "Ekipman Stoku", "Araç Takibi", "Günün Çağrıları", "Fiyat Teklifleri"),
    "oto_yikama": _r("Uzman/Uzmanlar", "Randevu/Randevu Defteri", "Araç/Araçlar", "Şikâyet", "Memnuniyet", "Ürün ve Sarf Stoku", "Yıkama Alanı Takibi", "Günün Randevuları", "Paket Teklifleri"),
    "oto_kaplama": _r("Uygulayıcı/Uygulayıcılar", "Randevu/Randevu Defteri", "Araç/Araçlar", "Şikâyet", "Garanti", "Kaplama Malzemesi Stoku", "Atölye Takibi", "Günün Randevuları", "Paket Teklifleri"),
    "lastikci": _r("Usta/Ustalar", "İş Emri/İş Emirleri", "Araç/Araçlar", "Sorun", "Garanti", "Lastik ve Jant Stoku", "Atölye Takibi", "Günün İş Haritası", "Fiyat Teklifleri"),
    "arac_kiralama": _r("Danışman/Danışmanlar", "Kiralama/Kiralamalar", "Araç/Araçlar", "Konu", "Memnuniyet", "Araç ve Aksesuar Stoku", "Filo Takibi", "Bugünkü Teslimler", "Kiralama Teklifleri"),
    "transfer": _r("Şoför/Şoförler", "Transfer/Transferler", "Araç/Araçlar", "Konu", "Memnuniyet", "Araç Stoku", "Araç Takibi", "Bugünkü Transferler", "Transfer Teklifleri"),
    "nakliye": _r("Ekip Üyesi/Ekip", "Taşıma İşi/Taşıma İşleri", "Eşya/Eşyalar", "Sorun", "Hasar Talebi", "Malzeme Stoku", "Araç Takibi", "Günün Taşımaları", "Taşıma Teklifleri"),
    "kurye": _r("Kurye/Kuryeler", "Teslimat/Teslimatlar", "Paket/Paketler", "Konu", "Memnuniyet", "Ekipman Stoku", "Dağıtım Takibi", "Bugünkü Teslimatlar", "Teslimat Teklifleri"),
    "emlakci": _r("Danışman/Danışmanlar", "Müşteri Talebi/Müşteri Talepleri", "İlan/İlanlar", "Konu", "Takip Notu", "Tanıtım Malzemeleri", "Portföy Takibi", "Günün Gösterimleri", "Teklifler"),
    # --- ev / saha hizmetleri (usta kavramı doğru kalan işler)
    "temizlik": _r("Temizlik Personeli/Ekip", "Temizlik İşi/Temizlik İşleri", "Adres/Adresler", "Şikâyet", "Memnuniyet", "Malzeme Stoku", "Ekip Takibi", "Günün Temizlikleri", "Fiyat Teklifleri"),
    "hali_yikama": _r("Personel/Personel", "Yıkama İşi/Yıkama İşleri", "Halı/Halılar", "Şikâyet", "Memnuniyet", "Kimyasal ve Malzeme Stoku", "Yıkama ve Kurutma Takibi", "Bugünkü Teslimler", "Fiyat Teklifleri"),
    "kuru_temizleme": _r("Personel/Personel", "Sipariş/Siparişler", "Kıyafet/Kıyafetler", "Şikâyet", "Memnuniyet", "Kimyasal ve Malzeme Stoku", "Üretim Takibi", "Bugünkü Teslimler", "Fiyat Teklifleri"),
    "ayakkabi_tamir": _r("Usta/Ustalar", "Tamir Kaydı/Tamir Kayıtları", "Ayakkabı/Ayakkabılar", "Sorun", "Garanti", "Malzeme Stoku", "Tezgâh Takibi", "Bugünkü Teslimler", "Tamir Teklifleri"),
    "telefon_tamir": _r("Teknisyen/Teknisyenler", "Tamir Kaydı/Tamir Kayıtları", "Cihaz/Cihazlar", "Arıza", "Garanti", "Yedek Parça", "Tezgâh Takibi", "Bugünkü Teslimler", "Fiyat Teklifleri"),
    "peyzaj": _r("Usta/Ustalar", "İş Emri/İş Emirleri", "Proje/Projeler", "Sorun", "Garanti", "Bitki ve Malzeme Stoku", "Saha Takibi", "Günün İş Haritası", "Keşif ve Teklifler"),
    "bocek_ilaclama": _r("Uygulayıcı/Uygulayıcılar", "İlaçlama İşi/İlaçlama İşleri", "Adres/Adresler", "Sorun", "Garanti", "İlaç ve Ekipman Stoku", "Saha Takibi", "Günün İş Haritası", "Keşif ve Teklifler"),
    "tadilat": _r("Usta/Ustalar", "İş Emri/İş Emirleri", "Proje/Projeler", "Sorun", "Garanti", "Malzeme Stoku", "Şantiye Takibi", "Günün İş Haritası", "Keşif ve Teklifler"),
    "cilingir": _r("Çilingir/Çilingirler", "Çağrı/Çağrılar", "Kilit/Kilitler", "Sorun", "Garanti", "Kilit ve Anahtar Stoku", "Araç ve Ekip Takibi", "Günün Çağrıları", "Fiyat Teklifleri"),
    "cam_dograma": _r("Usta/Ustalar", "İş Emri/İş Emirleri", "Ürün/Ürünler", "Sorun", "Garanti", "Profil ve Cam Stoku", "Atölye Takibi", "Günün İş Haritası", "Keşif ve Teklifler"),
    "asansor": _r("Teknisyen/Teknisyenler", "Servis Kaydı/Servis Kayıtları", "Asansör/Asansörler", "Arıza", "Garanti", "Yedek Parça", "Bakım Takibi", "Günün İş Haritası", "Bakım Teklifleri"),
    "su_aritma": _r("Teknisyen/Teknisyenler", "Servis Kaydı/Servis Kayıtları", "Cihaz/Cihazlar", "Arıza", "Garanti", "Filtre ve Yedek Parça", "Servis Takibi", "Günün İş Haritası", "Fiyat Teklifleri"),
    "gunes_enerjisi": _r("Montaj Ekibi/Montaj Ekibi", "İş Emri/İş Emirleri", "Sistem/Sistemler", "Arıza", "Garanti", "Panel ve Ekipman Stoku", "Saha Takibi", "Günün İş Haritası", "Keşif ve Teklifler"),
    "havuz_bakim": _r("Bakım Teknisyeni/Bakım Ekibi", "Bakım Kaydı/Bakım Kayıtları", "Havuz/Havuzlar", "Sorun", "Garanti", "Kimyasal ve Ekipman Stoku", "Saha Takibi", "Günün İş Haritası", "Bakım Teklifleri"),
    "jenerator": _r("Teknisyen/Teknisyenler", "Servis Kaydı/Servis Kayıtları", "Jeneratör/Jeneratörler", "Arıza", "Garanti", "Yedek Parça", "Servis Takibi", "Günün İş Haritası", "Fiyat Teklifleri"),
    "yazici_servis": _r("Teknisyen/Teknisyenler", "Servis Kaydı/Servis Kayıtları", "Cihaz/Cihazlar", "Arıza", "Garanti", "Yedek Parça ve Toner Stoku", "Servis Takibi", "Günün İş Haritası", "Fiyat Teklifleri"),
}
# teknik servis sektörleri: kelimeler olduğu gibi kalır
SADE = ("kombi", "klima", "beyaz_esya", "elektronik", "bilgisayar", "tesisat", "elektrik", "guvenlik")


def _sp(x):
    a, _, b = x.partition("/")
    return a, (b or a)


RDV = {"eticaret": "Müşteri Görüşmeleri", "tekstil": "Numune ve Görüşmeler", "market": "Teslimat Saatleri", "lokanta": "Masa Rezervasyonları", "catering": "Tadım ve Görüşmeler", "dugun_salonu": "Salon Gezme Randevuları",
       "pastane": "Teslim Randevuları", "cicekci": "Teslim Randevuları", "kurye": "Alım Randevuları", "nakliye": "Keşif Randevuları", "emlakci": "Yer Gösterme Randevuları", "arac_kiralama": "Teslim Randevuları",
       "transfer": "Transfer Randevuları", "tur_organizasyon": "Görüşme Randevuları", "mimar": "Görüşme Randevuları", "matbaa": "Baskı Görüşmeleri", "dj_muzik": "Görüşme Randevuları", "fotografci": "Çekim Randevuları"}
GAR = {"İade ve Değişim": "İade ve Değişim", "İade ve Reklamasyon": "İade ve Reklamasyon", "Hasar Talebi": "Hasar Talepleri", "Geri Bildirim": "Geri Bildirimler", "Takip Notu": "Takip Notları"}


def labels(key):
    """Menü etiketi eşlemesi (eski 'terms' biçimi): özgün başlık -> sektöre uygun başlık."""
    r = ROWS.get(key)
    if not r:
        return {}
    ks, kp = _sp(r["kisi"])
    isg, ipl = _sp(r["is"])
    ab = _abl(ks)
    t = {
        "Servis Kayıtları": ipl, "Randevular": RDV.get(key, "Online Randevular"), "Garanti Talepleri": GAR.get(r["garanti"], r["garanti"] + " Talepleri"),
        "Teknisyenler": kp, "Ustalar": kp, "Yedek Parça": r["stok"], "Atölye (Cihaz Teslim)": r["yer"], "Günün İş Haritası": r["gun"], "Fiyat Teklifleri": r["teklif"],
        "Usta Puanlama": ks + " Puanlama", "Usta İş Geçmişi": ks + " Geçmişi", "Ustadan Para Aldım": ks + ab + " Tahsilat",
        "Ustaların Borç Durumu": ks + " Hesapları", "Geciken Usta Borçları": "Geciken " + ks + " Hesapları",
    }
    t.update(FAM_TERMS.get(FAMILY.get(key, ""), {}))
    t.update(SEKTOR_TERMS.get(key, {}))
    return t


_VOW = "aeıioöuü"
_BACK = "aıou"


def _last_vowel(w):
    for c in reversed(w.lower()):
        if c in _VOW:
            return c
    return "e"


def _abl(w):
    """'Uzmanlar' -> 'dan/den' eki (Uzmanlardan -> 'Uzmanlar' + 'dan'); yalnızca ek döndürür (ünlü uyumu + sert ünsüz)."""
    lw = w.lower().rstrip()
    v = _last_vowel(lw)
    if lw[-1] in _VOW:
        return "nd" + ("a" if v in _BACK else "e") + "n"
    hard = lw[-1] in "çfhkpsşt"
    return ("t" if hard else "d") + ("a" if v in _BACK else "e") + "n"


def lex(key):
    """Kelime düzeyi sözlük: panel metinlerindeki usta/cihaz/arıza... kelimelerinin karşılıkları. SADE sektörlerde boş."""
    r = ROWS.get(key)
    if not r:
        return {}
    ks, kp = _sp(r["kisi"])
    isg, ipl = _sp(r["is"])
    cs, cp = _sp(r["cihaz"])
    sorun = r["sorun"]
    if sorun == "Şikâyet":
        sorun = {"randevu": "Talep", "siparis": "Not", "yol": "Talep", "proje": "Talep"}.get(FAMILY.get(key, ""), sorun)
    return {"kisi": [ks, kp], "is": [isg, ipl], "cihaz": [cs, cp], "sorun": sorun, "stok": r["stok"]}


def brand_docs(key, sec_brands):
    """Teknik olmayan sektörde 'Marka' listesi, o işin kendi kategorileri olur (kuaförde Vaillant değil 'Saç kesimi')."""
    import uuid
    if key in SADE or key not in ROWS or not sec_brands:
        return None
    return [{"id": uuid.uuid4().hex, "name": n, "logo_url": "", "models": []} for n in sec_brands]


# --- iş akışı aileleri: kayıt ekranı alanları, durum adları ve gizlenecek teknik alanlar sektöre göre değişir
FAMILY = {}
for _k in ("kuafor", "guzellik", "tirnak_studyo", "estetik_merkezi", "spa_hamam", "dovme_studyo", "evcil_hayvan", "dis_klinigi", "psikolog", "diyetisyen",
           "fizyoterapi", "veteriner", "aile_danisman", "optik", "spor_salonu", "yoga_dans", "yuzme_kursu"):
    FAMILY[_k] = "randevu"
for _k in ("eticaret", "market", "tekstil", "pastane", "cicekci", "lokanta", "catering", "mobilya", "matbaa", "kuyumcu_saat"):
    FAMILY[_k] = "siparis"
for _k in ("oto_cekici", "nakliye", "kurye", "transfer", "arac_kiralama", "tur_organizasyon"):
    FAMILY[_k] = "yol"
for _k in ("avukat", "mimar", "muhasebe", "tadilat", "peyzaj", "cam_dograma", "gunes_enerjisi", "fotografci", "dugun_salonu", "tercume", "emlakci", "dj_muzik"):
    FAMILY[_k] = "proje"

# sektöre özel hesap terimleri (aile terimlerinin üzerine biner): parça yerine o işin kalemleri
def _ht(ucret, ek, ek_l, ek_k):
    return {"İşçilik Ücreti (₺)": ucret + " (₺)", "Parça Toplam:": ek + " Toplam:", "Henüz parça eklenmemiş": "Henüz " + ek_k + " eklenmemiş",
            "Kullanılan Yedek Parçalar": ek_l, "Parça cirosu": ek_k[0].upper() + ek_k[1:] + " cirosu"}


SEKTOR_TERMS = {
    "hali_yikama": dict(_ht("Yıkama Ücreti", "Ek İşlem", "Ek İşlemler (leke, koku, ambalaj)", "ek işlem"), **{"En çok kullanılan parçalar": "En çok yapılan ek işlemler"}),
    "kuru_temizleme": dict(_ht("Temizleme Ücreti", "Ek İşlem", "Ek İşlemler (leke, ütü, tadilat)", "ek işlem"), **{"En çok kullanılan parçalar": "En çok yapılan ek işlemler"}),
    "ayakkabi_tamir": dict(_ht("İşçilik Ücreti", "Malzeme", "Kullanılan Malzeme", "malzeme"), **{"En çok kullanılan parçalar": "En çok kullanılan malzemeler"}),
}


# özgün (eski) durum/alan etiketi -> aileye uygun etiket
FAM_TERMS = {
    "randevu": {"Yeni": "Randevu alındı", "Atandı": "Uzman atandı", "Yolda": "Geldi", "Başladı": "İşlemde", "Tamamlandı": "Tamamlandı",
                # ana sayfa, sayfa başlıkları ve tablo sütunları (panel paketindeki özgün metin -> salon dili)
                "Saha Operasyon Merkezi": "Yönetim Merkezi", "Açık Servis": "Açık Randevu", "Servis İş Emirleri": "Randevu Defteri",
                "Müşteri Hizmetleri": "Müşteri İlişkileri", "Stok Yönetimi": "Ürün ve Sarf Yönetimi", "Marka Kütüphanesi": "Hizmet Kütüphanesi",
                "Yeni Marka": "Yeni Hizmet Grubu", "Yeni Parça": "Yeni Ürün", "Yedek parça yok": "Henüz ürün veya sarf kaydı yok", "Parça": "Ürün",
                "Garanti Bitiş": "Geçerlilik", "Garanti talebi yok": "Memnuniyet talebi yok", "Garanti devam ediyor": "Geçerli", "Garanti bitti": "Süresi doldu",
                "Garanti aktif": "Geçerli", "Servis No / Cihaz": "Randevu No / Hizmet", "Servis No": "Randevu No", "Serviste": "İşlemde",
                "Yapılan işlem veya parça garantisi kapsamındaki müşteri taleplerini takip edin.": "Müşterilerinizin şikâyet, öneri ve memnuniyet taleplerini takip edin.",
                "Seçilen dönemi bir önceki eşit dönemle kıyaslar: usta, kanal, marka, cihaz, şehir, yoğunluk, parça ve müşteri analizi.": "Seçilen dönemi bir önceki eşit dönemle kıyaslar: uzman, kanal, hizmet, şehir, yoğunluk, ürün ve müşteri analizi.",
                "gösterilir. Marka sayfasında yalnız o markanın, kategori sayfasında o kategorinin yorumları çıkar. Yorum yoksa bölüm görünmez.": "gösterilir. Hizmet sayfasında yalnız o hizmetin, kategori sayfasında o kategorinin yorumları çıkar. Yorum yoksa bölüm görünmez.",
                "Servis": "Randevu İşlemleri", "Marka / Hizmet": "Hizmet Grubu / Hizmet", "Servis No / Hizmet": "Randevu No / Hizmet", "Servis Geliri": "Hizmet Geliri",
                "Parça cirosu": "Ürün cirosu", "En çok kullanılan parçalar": "En çok kullanılan ürünler", "Servise Alındı": "Randevuya Alındı", "Servis Puanı": "Hizmet Puanı",
                "Servis sonrası arama": "Randevu sonrası arama", "Servis Fişi": "Randevu Fişi",
                "Tüm PDF servis fişlerinde otomatik gösterilecek bilgiler.": "Tüm PDF randevu fişlerinde otomatik gösterilecek bilgiler.",
                "Ustalarla destek sohbeti, eğitim ve sertifika takibi, bayi/iş ortağı portalı ve komisyonlar.": "Uzmanlarla destek sohbeti, eğitim ve sertifika takibi, kontrol listeleri ve komisyonlar.",
                "Sitedeki iletişim ve servis talep formundan gelen mesajlar. Müşteri hangi kanaldan geldiyse burada görünür.": "Sitedeki iletişim ve randevu formundan gelen mesajlar. Müşteri hangi kanaldan geldiyse burada görünür.",
                "İşçilik Ücreti (₺)": "Hizmet Ücreti (₺)", "Parça Toplam:": "Ürün Toplam:", "Henüz parça eklenmemiş": "Henüz ürün eklenmemiş",
                "Markalar": "Hizmet Grupları", "Marka:": "Hizmet Grubu:", "Model:": "Hizmet:", "Marka": "Hizmet Grubu", "Model": "Hizmet",
                "Kullanılan Yedek Parçalar": "Kullanılan Ürün ve Sarf", "Servis Bilgisi": "Hizmet Bilgisi", "Cihaz Bilgisi": "Hizmet Bilgisi"},
    "siparis": {"Yeni": "Yeni sipariş", "Atandı": "Hazırlanıyor", "Yolda": "Kargoda", "Başladı": "Paketleniyor", "Tamamlandı": "Teslim edildi", "İptal": "İptal / İade",
                "İşçilik Ücreti (₺)": "Kargo / Hizmet Ücreti (₺)", "Parça Toplam:": "Ürün Toplam:", "Henüz parça eklenmemiş": "Henüz ürün eklenmemiş",
                "Markalar": "Ürün Grupları", "Marka:": "Ürün Grubu:", "Model:": "Ürün:", "Marka": "Ürün Grubu", "Model": "Ürün",
                "Kullanılan Yedek Parçalar": "Sipariş Kalemleri", "Servis Bilgisi": "Sipariş Bilgisi", "Cihaz Bilgisi": "Sipariş Bilgisi"},
    "yol": {"Yeni": "Çağrı alındı", "Atandı": "Araç yönlendirildi", "Yolda": "Yolda", "Başladı": "Yükleme / Taşıma", "Tamamlandı": "Teslim edildi",
            "İşçilik Ücreti (₺)": "Hizmet Bedeli (₺)", "Parça Toplam:": "Ek Masraf Toplam:", "Henüz parça eklenmemiş": "Henüz ek masraf eklenmemiş",
            "Markalar": "Araç ve Yük Türleri", "Marka:": "Araç / Yük:", "Model:": "Detay:", "Marka": "Araç / Yük", "Model": "Detay",
            "Kullanılan Yedek Parçalar": "Ek Masraflar (otoyol, vinç, ambalaj)", "Servis Bilgisi": "Taşıma Bilgisi", "Cihaz Bilgisi": "Taşıma Bilgisi"},
    "proje": {"Yeni": "Yeni talep", "Atandı": "Sorumlu atandı", "Yolda": "Görüşmede", "Başladı": "Çalışma sürüyor", "Tamamlandı": "Tamamlandı",
              "İşçilik Ücreti (₺)": "Hizmet Bedeli (₺)", "Parça Toplam:": "Malzeme / Masraf Toplam:", "Henüz parça eklenmemiş": "Henüz malzeme / masraf eklenmemiş",
              "Markalar": "Hizmet Türleri", "Marka:": "Hizmet Türü:", "Model:": "Konu:", "Marka": "Hizmet Türü", "Model": "Konu",
              "Kullanılan Yedek Parçalar": "Malzeme ve Masraflar", "Servis Bilgisi": "İş Bilgisi", "Cihaz Bilgisi": "İş Bilgisi"},
}
# panelde hiç gösterilmeyecek teknik alanlar (menü maddesi / satır). Eşleşme tam metin.
HIDE_ALL = ("Seri No:", "Seri No", "Tip:", "Bayilik Başvuruları", "Cihaz QR Etiketi", "Teknisyen Karnesi")
HIDE_MENU_RX = r"(rehberi|rehber)$"


def family(key):
    return FAMILY.get(key, "")


# sektör anahtarı yokken (firma yalnız bir sektör paketi seçtiyse) paket anahtarından aile
PACK_FAMILY = {"fitness": "randevu", "saglik": "randevu", "emlak": "proje", "organizasyon": "proje"}


def family_of(key, pack=""):
    """Sektör anahtarı varsa onun ailesi; yoksa seçilen paketin ailesi."""
    if key:
        return FAMILY.get(key, "")
    return FAMILY.get(pack) or PACK_FAMILY.get(pack, "")


# aile bazında ek gizlemeler: o işte karşılığı olmayan teknik servis ekranları ve kartları (eşleşme tam metin)
HIDE_FAM = {
    "randevu": ("Talep Rehberi", "Atölye (Hizmet Teslim)", "Atölye (Cihaz Teslim)", "Bayi Portalı", "Uzmandan Para Aldım", "Uzmanların Borç Durumu", "Geciken Uzman Borçları",
                "Ustadan Para Aldım", "Ustaların Borç Durumu", "Geciken Usta Borçları", "Yeni Bayilik Başvurusu", "Yeni bayilik başvurusu", "Bayilik Başvuruları"),
}


# değişken sayı içeren metinler için düzenli ifade eşlemesi: [desen, karşılık] (tüm metin eşleşir)
FAM_RX = {
    "randevu": [["^Servis (?=₺)", "Hizmet "], ["^(\\d+) değerlendirilen servis$", "$1 değerlendirilen randevu"]],
}


def rx(key):
    return [list(x) for x in FAM_RX.get(FAMILY.get(key, ""), ())] if key in ROWS and key not in SADE else []


def hide(key):
    if key not in ROWS or key in SADE:
        return []
    return list(HIDE_ALL) + [x for x in HIDE_FAM.get(FAMILY.get(key, ""), ()) if x not in HIDE_ALL]


# ---- Paket / modül görünümü: aynı modül her sektörde kendi adıyla görünür; sektöre uymayan modül hiç gösterilmez ----
MOD_LABELS = {
    "randevu": {"servis": "Randevu ve işlemler", "personel": "Uzman / personel takibi", "muhasebe": "Kasa ve muhasebe", "sms": "SMS ve randevu hatırlatma",
                "magaza": "Ürün mağazası", "bakim": "Tekrar randevu hatırlatma", "teklif": "Paket ve teklif", "atama": "Otomatik uzman atama",
                "portal": "Müşteri randevu portalı", "odeme": "Ödeme linki (online tahsilat)", "arayan": "Arayan numara tanıma"},
    "siparis": {"servis": "Sipariş ve teslimat", "personel": "Ekip takibi", "muhasebe": "Kasa ve muhasebe", "sms": "SMS ve sipariş bildirimi",
                "magaza": "Online mağaza", "teklif": "Teklif ve onay", "atama": "Otomatik görev atama", "portal": "Müşteri hesabı portalı"},
    "yol": {"servis": "Çağrı ve sevkler", "personel": "Sürücü / ekip takibi", "muhasebe": "Kasa ve muhasebe", "sms": "SMS ve çağrı bildirimi",
            "magaza": "Ürün mağazası", "teklif": "Teklif ve onay", "atama": "Otomatik araç atama", "takip": "Canlı araç takibi", "portal": "Müşteri portalı"},
    "proje": {"servis": "İş ve dosya takibi", "personel": "Ekip takibi", "muhasebe": "Kasa ve muhasebe", "sms": "SMS ve bilgilendirme",
              "magaza": "Ürün mağazası", "teklif": "Teklif ve sözleşme", "atama": "Otomatik görev atama", "portal": "Müşteri portalı"},
}
MOD_LABELS.update({
    "kurs": {"servis": "Kayıt ve ders takibi", "personel": "Eğitmen / personel takibi", "muhasebe": "Kasa ve muhasebe", "sms": "SMS ve veli/öğrenci bildirimi",
             "magaza": "Ürün mağazası", "teklif": "Paket ve teklif", "atama": "Otomatik eğitmen atama", "portal": "Öğrenci / veli portalı"},
    "atolye": {"servis": "İş emirleri", "personel": "Usta / ekip takibi", "muhasebe": "Kasa ve muhasebe", "sms": "SMS ve iş durumu bildirimi",
               "magaza": "Ürün mağazası", "bakim": "Bakım hatırlatma ve garanti", "teklif": "Teklif ve onay", "atama": "Otomatik iş atama", "portal": "Müşteri portalı"},
    "saha": {"servis": "Saha işleri", "personel": "Saha ekibi takibi", "muhasebe": "Kasa ve muhasebe", "sms": "SMS ve iş bildirimi",
             "magaza": "Ürün mağazası", "bakim": "Periyodik ziyaret hatırlatma", "teklif": "Teklif ve onay", "atama": "Otomatik ekip atama", "takip": "Canlı ekip takibi", "portal": "Müşteri portalı"},
})
MOD_HIDE = {"kurs": ["bayi", "qr", "bakim", "takip"], "atolye": ["bayi", "qr"], "saha": ["bayi", "qr"],
            "randevu": ["bayi", "qr", "takip"], "siparis": ["bayi", "qr", "bakim", "takip"],
            "yol": ["bayi", "qr", "bakim"], "proje": ["bayi", "qr", "bakim", "takip"]}


def module_view(key):
    """(etiketler, gizlenecek modüller): teknik servis sektörlerinde değişiklik yok."""
    f = ""
    if key in ROWS and key not in SADE:
        f = family(key)
        if not f:
            try:
                import sektor_kayit
                f = sektor_kayit.SECTOR_FAMILY.get(key, "")
            except Exception:                                  # noqa: BLE001
                f = ""
    return (dict(MOD_LABELS.get(f, {})), list(MOD_HIDE.get(f, [])))
