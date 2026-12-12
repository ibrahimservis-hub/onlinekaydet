#!/usr/bin/env python3
"""Kısa kalan sektör blog yazılarına iki bölüm ekler: ilk hafta için adım adım geçiş planı ve izlenecek sayılar.
Bölümler kontrol listesinin önüne <!--blogek--> işaretleri arasında yazılır; tekrar çalıştırılabilir.
Kural: uydurma istatistik yok, genel ve doğrulanabilir tavsiye; panelde olmayan özellik anlatılmaz."""
import os, re
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)

EK = {
'surucu-kursu-kursiyer-takibi': (
 ['Mevcut kursiyerleri ad, telefon, sınıf ve evrak durumuyla kayda geçirin; önce dersi devam edenlerden başlayın.',
  'Her eğitmen ve araç için takvimi açın, bu haftanın direksiyon derslerini işleyin.',
  'Her kursiyerin aldığı ve kalan ders sayısını yazın; sınav tarihi belli olanları ekleyin.',
  'Taksitli ödeyenlerin vade günlerini girin, geciken ödemeleri bir listede toplayın.',
  'Hafta sonunda takvimle gerçekte verilen dersleri karşılaştırın ve eksik kalanı düzeltin.'],
 ['Haftalık verilen direksiyon dersi sayısı ve boş kalan saatler', 'Derse gelmeyen kursiyer sayısı',
  'İlk sınavda geçen kursiyer oranı', 'Vadesi geçen taksit tutarı']),
'cicekci-online-siparis': (
 ['Mağazadaki ürünleri fotoğraf, fiyat ve stokla ekleyin; önce en çok satan buketlerden başlayın.',
  'Teslimat yaptığınız semtleri, gün ve saat aralıklarını belirleyin.',
  'Hediye notu ve paketleme seçeneklerini sipariş ekranına koyun.',
  'Yoğun günler için sipariş kapanış saatini ve günlük kapasiteyi sitede yazın.',
  'İlk siparişlerde teslimatı kontrol edin; müşteriye ulaştı bilgisini kaydedin.'],
 ['Günlük sipariş sayısı ve özel günlerdeki artış', 'Zamanında teslim edilen sipariş oranı',
  'Stok bittiği için kaçan sipariş sayısı', 'Sepetini bırakıp geri dönen müşteri sayısı']),
'giyim-magazasi-eticaret': (
 ['En çok satan ürünlerden başlayıp her ürünü renk ve beden varyantlarıyla ekleyin.',
  'Her ürünün ölçü tablosunu ve en az üç fotoğrafını yükleyin.',
  'İade ve değişim koşullarını yazın, kargo ücretini netleştirin.',
  'Mağazadaki satışlarla internet satışlarının aynı stoktan düştüğünü kontrol edin.',
  'İlk iadelerin nedenini kaydedin; beden kaynaklıysa ölçü tablosunu düzeltin.'],
 ['İade oranı ve en sık iade nedeni', 'Beden ve renk bazında tükenen ürünler',
  'Sepete eklenip satın alınmayan ürünler', 'Kampanya dönemindeki satış ve kâr']),
'ozel-ders-ogrenci-ve-ders-takibi': (
 ['Öğrencileri sınıf ve veli iletişimiyle kayda geçirin; aktif öğrencilerden başlayın.',
  'Öğretmenlerin haftalık ders programını takvime işleyin.',
  'Her dersin sonunda devam durumunu işaretleme alışkanlığı edinin.',
  'Aylık ücretleri ve ödeme günlerini girin.',
  'Ay sonunda her veliye kısa bir ilerleme notu gönderin.'],
 ['Devamsızlık oranı ve üst üste gelmeyen öğrenciler', 'Telafi gereken ders sayısı',
  'Geciken aylık ödemeler', 'Dönem sonunda kaydını yenileyen öğrenci sayısı']),
'veteriner-hasta-ve-asi-takvimi': (
 ['Sık gelen hastaları sahip bilgisiyle kayda geçirin: tür, ırk, yaş ve kilo.',
  'Son yapılan aşıları ve bir sonraki aşı tarihini her kayda ekleyin.',
  'Aşı tarihi yaklaşan hastalar için hatırlatma mesajını açın.',
  'Muayene ve işlem randevularını takvime, acil durumlar için boş saat bırakarak işleyin.',
  'Satılan mama ve ürünleri hasta kaydıyla birlikte tahsil edin.'],
 ['Hatırlatma sonrası aşıya gelen hasta oranı', 'Günlük muayene sayısı ve boş saatler',
  'Ürün satışlarının toplam ciroya payı', 'Bir yıldır gelmeyen hasta sayısı']),
'fotografci-cekim-ve-teslim-takibi': (
 ['Paketlerinizi kapsam ve fiyatla yazın: süre, fotoğraf sayısı, albüm ve teslim süresi.',
  'Önümüzdeki çekimleri tarih ve alınan kaporayla takvime işleyin.',
  'Her iş için durumları belirleyin: çekildi, seçim bekleniyor, düzenleniyor, teslim edildi.',
  'Müşteri seçimini ve onayını tarihiyle kayda yazın.',
  'Kalan ödemeyi teslimde tahsil edip işi kapatın.'],
 ['Ay başına çekim sayısı ve doluluk', 'Ortalama teslim süresi',
  'Teslimde tahsil edilemeyen tutar', 'Tavsiye ile gelen müşteri sayısı']),
'nakliyat-teklif-ve-is-takibi': (
 ['Gelen talepleri adres, kat, asansör durumu ve eşya listesiyle kaydedin.',
  'Keşif yapılan işler için yazılı teklifi hazırlayıp müşteriye gönderin.',
  'Onaylanan işleri taşıma günü, ekip ve araçla takvime işleyin.',
  'Taşıma günü için kontrol listesini ekiple paylaşın.',
  'Kapora ve kalan ödemeyi kayda yazın; teslimde tahsilatı kapatın.'],
 ['Verilen teklif sayısı ve onaylanan oran', 'Araç ve ekip doluluğu',
  'Hasar ya da şikâyetle biten iş sayısı', 'Vadesi geçen alacak tutarı']),
'dis-klinigi-randevu-ve-hasta-kaydi': (
 ['Aktif tedavisi süren hastaları iletişim bilgisi ve tedavi planıyla kayda geçirin.',
  'Her işlem türü için randevu süresini belirleyin, hekim takvimlerini ayırın.',
  'Kontrol ve seans randevularından önce hatırlatma mesajını açın.',
  'Tedavi planındaki seansları ve ödemeleri hasta kaydında izleyin.',
  'Kayıtlara erişecek kişileri belirleyin ve yetkileri sınırlayın.'],
 ['Randevuya gelmeyen hasta oranı', 'Tamamlanan ve yarım kalan tedavi planları',
  'Hekim başına doluluk', 'Bekleyen taksit tutarı']),
'guzellik-merkezi-paket-seans': (
 ['Satılan paketleri seans sayısıyla ve kalan seansla birlikte kayda geçirin.',
  'Uygulamaların süresini ve seanslar arası bekleme süresini belirleyin.',
  'Takvimde her uzman ve oda için ayrı sütun açın.',
  'Taksitli paketlerin ödeme planını girin.',
  'Seans öncesi hatırlatmayı ve paketi biten müşteriye yenileme mesajını hazırlayın.'],
 ['Paket başına kullanılan ve kalan seans', 'Seansa gelmeyen müşteri oranı',
  'Paketini yenileyen müşteri sayısı', 'Uzman başına doluluk']),
'spor-salonu-uyelik-takibi': (
 ['Aktif üyeleri üyelik türü, başlangıç ve bitiş tarihiyle kayda geçirin.',
  'Dondurma ve uzatma kurallarını yazın, istisnaları not edin.',
  'Grup dersleri ve kişisel antrenman randevularını takvime işleyin.',
  'Üyeliği bitmek üzere olanlar için yenileme hatırlatmasını hazırlayın.',
  'Taksitli üyeliklerin vadelerini girip geciken ödemeleri izleyin.'],
 ['Ay içinde biten ve yenilenen üyelik sayısı', 'Dondurulan üyelik sayısı',
  'Grup derslerinin doluluğu', 'Vadesi geçen üyelik ödemeleri']),
'hali-yikama-teslim-takibi': (
 ['Teslim alınan her halıyı ölçü, adet ve leke notuyla kaydedin.',
  'Teslim alma ve geri getirme günlerini semt bazında planlayın.',
  'İşlem durumlarını belirleyin: alındı, yıkanıyor, kuruyor, teslime hazır.',
  'Metrekare fiyatını ve ek işlemleri kayda yazın.',
  'Teslimde tahsilatı yapıp kaydı kapatın.'],
 ['Haftalık teslim alınan metrekare', 'Ortalama teslim süresi',
  'Leke ya da hasar itirazı sayısı', 'Teslimde tahsil edilemeyen tutar']),
'temizlik-sirketi-is-planlama': (
 ['Düzenli müşterileri adres, sıklık ve özel notlarla kayda geçirin.',
  'Ekipleri ve araçları haftalık iş planına dağıtın.',
  'Her iş türü için kontrol listesi hazırlayın.',
  'İş sonunda yapılanları ve varsa fotoğrafı kayda ekleyin.',
  'Aylık müşterilerin faturalarını ve tahsilatını izleyin.'],
 ['Ekip başına günlük iş sayısı', 'Şikâyetle geri dönülen iş sayısı',
  'Düzenli müşterilerin devam oranı', 'Vadesi geçen alacak']),
'lastikci-saklama-ve-randevu': (
 ['Saklanan lastikleri plaka, ebat, adet ve raf yeriyle kayda geçirin.',
  'Sezon değişiminden önce randevu takvimini açın.',
  'Saklamadaki müşterilere sezon geldiğinde hatırlatma gönderin.',
  'Lastik değişiminde diş derinliği ve durum notunu yazın.',
  'Saklama ücretini ve değişim tutarını kayda işleyin.'],
 ['Saklamadaki lastik takımı sayısı', 'Sezon başında randevu doluluğu',
  'Teslim alınmayan saklama sayısı', 'Saklama gelirinin toplam ciroya payı']),
'oto-servis-is-emri': (
 ['Servisteki araçları plaka, kilometre ve şikâyetle kayda geçirin.',
  'Sık kullanılan parçaları stok ve asgari miktarla tanımlayın.',
  'Her iş emrinde parça ve işçiliği ayrı satırlarda yazın.',
  'Ek işler için müşteri onayını tarihiyle kaydedin.',
  'Teslimde tahsilatı yapıp işi araç geçmişine işleyin.'],
 ['Günlük açılan ve kapanan iş emri sayısı', 'Ortalama araç bekleme süresi',
  'Aynı arızayla geri gelen araç sayısı', 'Parça ve işçilik gelirinin oranı']),
'emlak-ilan-yonetimi': (
 ['Güncel portföyü fotoğraf, fiyat ve mal sahibi bilgisiyle kayda geçirin.',
  'Satılan ya da kiralanan ilanları kaldırın.',
  'Arayan müşterilerin bütçe ve semt isteklerini yazın.',
  'Her görüşmeye bir sonraki adım ve tarih ekleyin.',
  'İlanları kendi sitenizdeki vitrinde yayınlayın.'],
 ['Aktif ilan sayısı ve ortalama yayında kalma süresi', 'Gösterim sonrası teklife dönen görüşme sayısı',
  'Talebi kayıtlı müşteri sayısı', 'Kendi sitenizden gelen talep sayısı']),
}

e = lambda s: s.replace('&', '&amp;')
def blok(adim, sayi):
    return ('<!--blogek--><section class="kk"><div class="w"><h2>İlk hafta için adım adım geçiş</h2>'
            '<p>Hepsini bir günde yapmanız gerekmez. Bu sırayla ilerlerseniz bir hafta içinde düzen oturur:</p><ol>%s</ol></div></section>'
            '<section class="kk"><div class="w"><h2>Hangi sayıları izlemelisiniz?</h2>'
            '<p>Kayıt düzenli tutulunca aşağıdaki sayılar kendiliğinden ortaya çıkar. Ayda bir bakmak, neyin işe yaradığını gösterir:</p><ul>%s</ul></div></section><!--/blogek-->') % (
        ''.join('<li>%s</li>' % e(x) for x in adim), ''.join('<li>%s</li>' % e(x) for x in sayi))

n = 0
for sl, (adim, sayi) in EK.items():
    fn = 'blog-%s.html' % sl
    if not os.path.exists(fn): print('yok', fn); continue
    h = open(fn, encoding='utf-8').read()
    h = re.sub(r'<!--blogek-->.*?<!--/blogek-->', '', h, flags=re.S)
    k = h.find('için kontrol listesi</h2>')
    i = h.rfind('<section', 0, k) if k > 0 else -1
    if i < 0: print('işaret yok', fn); continue
    h = h[:i] + blok(adim, sayi) + h[i:]
    open(fn, 'w', encoding='utf-8').write(h); n += 1
print(n, 'yazı zenginleştirildi')
