#!/usr/bin/env python3
"""20 önizleme temasının ana sayfasını zenginleştirir (idempotent: <!--zn:...--> işaretleri arasını yeniden yazar).

Eklenenler: Neden biz (4 kart), Hakkımızda (temanın kendi fotoğrafıyla), eksikse Nasıl çalışıyoruz / Müşteri yorumları (örnek, etiketli) / Sık sorulan sorular.
Renkleri temanın kendi değişkenlerinden (--ac, --dk, --sf, --ink, --mut, --ln, --r) alır; bu yüzden renk seçici ve koyu temalarla uyumludur.
Çalıştır: python3 tools/tema_zenginlestir.py
"""
import re, os, sys

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site", "tema-onizleme", "yeni")

IC = {  # 24x24 çizgi simgeleri
    "saat": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "kalkan": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "etiket": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.3"/>',
    "tik": '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l3 3 5-6"/>',
    "kalp": '<path d="M12 20s-8-4.8-8-10.5A4.5 4.5 0 0 1 12 7a4.5 4.5 0 0 1 8 2.5C20 15.2 12 20 12 20z"/>',
    "konum": '<path d="M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "tel": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    "yildiz": '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
    "alet": '<path d="M14 6a4 4 0 0 0 5 5l-9 9a2.1 2.1 0 0 1-3-3l9-9a4 4 0 0 0-2-2z"/>',
    "yaprak": '<path d="M5 19c0-9 5-14 15-14 0 10-5 15-14 15z"/><path d="M5 19l8-8"/>',
    "kisi": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/>',
    "kamyon": '<path d="M2 6h11v10H2zM13 10h4l4 3v3h-8"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>',
    "takvim": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "mesaj": '<path d="M4 5h16v11H9l-5 4z"/>',
    "kutu": '<path d="M3 8l9-5 9 5v8l-9 5-9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
    "damla": '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
}

# her tema: ad (Hakkımızda başlığı), why [(simge, başlık, satır)], about (paragraf, [maddeler]), steps, reviews, faq [(soru, cevap)]
D = {
 "01": dict(abt="Isıtma ve soğutmada işi doğru yapan ekip",
   why=[("saat","Aynı gün servis","Gün içinde gelen taleplere çoğunlukla aynı gün ulaşılır."),("etiket","Önceden net fiyat","Arızayı görünce fiyatı söyler, onayınızla başlarız."),("kalkan","Garantili işçilik","Takılan parça ve işçilik için garanti belgesi verilir."),("alet","Orijinal parça","Markanıza uygun parça kullanılır, eski parça size gösterilir.")],
   ab=("Kombi, klima ve kalorifer işlerini düzenli ve temiz yürütürüz. Gittiğimiz her evde önce arızayı bulur, sonra ne yapılacağını ve ne kadar tutacağını anlatırız.",["Arıza tespiti ve fiyat bilgisi önceden verilir","Servis sonrası çalışma alanı toparlanır","Yıllık bakım hatırlatması yapılır"]),
   steps=None, reviews=None, faq=None),
 "02": dict(
   why=[("saat","Randevu saati bellidir","Ustamız söylenen zaman aralığında kapınızda olur."),("alet","Yedek parça stoğu","Sık gelen arızaların parçaları araçta hazır bulunur."),("kalkan","İşçilik garantisi","Yapılan her onarım yazılı garantiyle teslim edilir."),("tik","Tamir mi yeni mi","Onarım maliyeti yüksekse bunu açıkça söyleriz.")],
   ab=("Çamaşır makinesi, buzdolabı, bulaşık makinesi ve fırın arızalarına evinizde çözüm getiririz. Onarılmaya değmeyen cihazda sizi gereksiz masrafa sokmayız.",["Evde yerinde onarım","Marka ayrımı yapmadan servis","Yazılı garanti belgesi"]),
   steps=None, reviews=None, faq=None),
 "03": dict(
   why=[("saat","Acil çağrıya hızlı yanıt","Su kaçağı ve elektrik arızasında önceliği acil işlere veririz."),("etiket","Keşif öncesi bilgi","Fiyat aralığını telefonda paylaşır, yerinde netleştiririz."),("kalkan","Sigortalı iş güvenliği","Kablo, boru ve bağlantılarda standartlara uygun malzeme kullanırız."),("tik","Temiz teslim","İş bitince kırık ve atık toplanır, alan eski haline getirilir.")],
   ab=("Elektrik ve tesisat işlerinde küçük arızadan komple tesisata kadar çalışırız. Kaçak, kısa devre ve tıkanıklık gibi sorunlarda önce nedenini buluruz.",["Kaçak tespiti ve onarımı","Pano ve aydınlatma işleri","Musluk, batarya, sifon değişimi"]),
   steps=None, reviews=None, faq=None),
 "04": dict(
   why=[("tik","Önce teşhis, sonra iş","Aracınızın durumunu yazılı olarak bildirir, onayınızla başlarız."),("etiket","Kalem kalem fiyat","Parça ve işçilik ayrı ayrı yazılır, sürpriz masraf çıkmaz."),("alet","Doğru parça","Aracınıza uygun muadil veya orijinal parça seçeneği sunarız."),("saat","Söz verilen günde teslim","Teslim tarihi iş başlarken konuşulur.")],
   ab=("Periyodik bakımdan mekanik onarıma, lastikten akü değişimine kadar aracınızın her işini tek yerde yaparız. Yaptığımız işi size gösterir, değişen parçayı teslim ederiz.",["Periyodik bakım ve yağ değişimi","Fren, süspansiyon ve mekanik işler","Lastik, akü ve balans"]),
   steps=["Aracı getirin ya da randevu alın","Kontrol yapılır, rapor paylaşılır","Onayınızla işe başlanır","Teslim ve fatura"], reviews=None,
   faq=[("Bakım ne kadar sürer?","Periyodik bakım çoğunlukla aynı gün tamamlanır. Daha uzun işlerde başlarken süre söylenir."),("Parçayı ben getirebilir miyim?","Getirebilirsiniz; ancak getirilen parçanın garantisini üretici verir, işçilik garantimiz geçerlidir."),("Fiyatı önceden öğrenebilir miyim?","Kontrol sonrası kalem kalem fiyat bildirilir, onay vermeden işlem yapılmaz.")]),
 "05": dict(
   why=[("tik","Kontrol listesiyle iş","Her mekân için yazılı bir temizlik listesi uygulanır."),("kalkan","Güvenli ürünler","Çocuk ve evcil hayvan dostu ürünlerle çalışılır."),("saat","Zamanında başlama","Randevu saatinde ekip kapınızda olur."),("kalp","Memnuniyet kontrolü","İş bitince birlikte gezilir, eksik görürseniz tamamlarız.")],
   ab=("Ev, ofis ve inşaat sonrası temizliğinde ekibimiz kendi malzemesiyle gelir. Ne yapılacağını önceden konuşur, işin sonunda birlikte kontrol ederiz.",["Ev ve ofis temizliği","Cam, halı ve koltuk yıkama","Taşınma ve inşaat sonrası temizlik"]),
   steps=None, reviews=None, faq=None),
 "06": dict(
   why=[("etiket","Sabit fiyat teklifi","Eşya listesine göre yazılı teklif verilir, gün sonunda artmaz."),("kutu","Sigortalı taşıma","Eşyalar paketlenir, taşıma süresince sigorta kapsamındadır."),("kamyon","Asansörlü taşıma","Yüksek katlarda dış cephe asansörüyle zaman kazandırırız."),("saat","Söz verilen günde","Taşınma günü ve saati önceden yazılı olarak teyit edilir.")],
   ab=("Evden eve ve ofis nakliyatında paketlemeden yerleştirmeye kadar tüm süreci biz yürütürüz. Mobilyalar sökülür, korunur ve yeni evde kurulur.",["Paketleme ve demontaj","Asansörlü ve araçlı taşıma","Yeni evde montaj ve yerleştirme"]),
   steps=None, reviews=None, faq=None),
 "07": dict(
   why=[("takvim","Online randevu","Boş saatlerden birini seçin, hatırlatma mesajı size gelir."),("tik","Önce konuşma","Kesimden önce isteğinizi dinler, saç yapınıza uygun öneri yaparız."),("yaprak","Özenle seçilmiş ürünler","Saç ve cilde uygun, kaliteli ürünlerle çalışırız."),("saat","Bekletmeyen düzen","Randevu saatinde sıranız hazırdır.")],
   ab=("Kesim, boya ve bakımda her müşterinin saçına ve yaşam tarzına uygun çözümü ararız. Sakin bir ortamda, acele etmeden çalışırız.",["Kesim, fön ve şekillendirme","Boya, röfle ve bakım","Gelin ve özel gün saçı"]),
   steps=["Hizmeti ve ustayı seçin","Boş bir saati ayırın","Hatırlatma mesajı alın","Koltuğunuz hazır"], reviews=None,
   faq=[("Randevusuz gelebilir miyim?","Boş yerimiz varsa alırız; ama bekleme olmaması için randevu almanızı öneririz."),("Randevuyu değiştirebilir miyim?","Evet, saatinden önce arayarak ya da mesajla yeni bir saat seçebilirsiniz."),("Saçıma ne yapılacağını nasıl bilirim?","Başlamadan önce ne yapacağımızı ve süresini birlikte netleştiririz.")]),
 "08": dict(
   why=[("kalkan","Hijyenik ortam","Her müşteriden sonra alan ve ekipman temizlenir."),("tik","Cilt analizi","İşlem öncesi cildiniz incelenir, size uygun uygulama önerilir."),("yaprak","Onaylı ürünler","Yalnızca ruhsatlı ve izlenebilir ürünler kullanılır."),("takvim","Esnek randevu","Mesai sonrası ve hafta sonu saatleri de vardır.")],
   ab=("Cilt bakımı, epilasyon ve güzellik uygulamalarında işlemden önce sizi dinler, ne beklemeniz gerektiğini açıkça anlatırız. Acele ettirmeyen, sakin bir merkeziz.",["Cilt bakımı ve temizliği","Lazer ve ağda uygulamaları","Kaş, kirpik ve makyaj"]),
   steps=["Ön görüşme ve randevu","Cilt ve istek analizi","Uygulama","Bakım önerileri ve takip"], reviews=3,
   faq=None),
 "09": dict(
   why=[("kalkan","Sterilizasyon standartları","Aletler her hastada sterilize edilir, tek kullanımlık malzeme kullanılır."),("tik","Önce muayene, sonra plan","Tedavi planı ve maliyeti işlemden önce açıkça paylaşılır."),("kalp","Korkusuz ortam","Diş hekimi korkusu olanlar için sakin ve acele etmeyen bir yaklaşım izlenir."),("takvim","Hatırlatma ve takip","Kontrol ve bakım randevularınız size hatırlatılır.")],
   ab=("Muayeneden tedaviye her adımı hastamıza anlatarak ilerleriz. Plan, süre ve maliyet işlemden önce yazılı olarak verilir.",["Muayene ve diş taşı temizliği","Dolgu, kanal ve implant","Ortodonti ve estetik uygulamalar"]),
   steps=None, reviews=3, faq=None),
 "10": dict(
   why=[("kalp","Dostça yaklaşım","Hayvanınızın stres yaşamaması için sakin bir ortamda çalışırız."),("tik","Açık bilgilendirme","Teşhis ve tedavi seçenekleri size anlaşılır şekilde anlatılır."),("takvim","Aşı ve bakım takibi","Aşı takvimi tutulur, zamanı gelince hatırlatılır."),("saat","Acil muayene","Acil durumlarda öncelikli muayene yapılır.")],
   ab=("Kedi, köpek ve diğer evcil dostlarınızın muayene, aşı ve bakım işlerini bir arada yürütürüz. Her hasta için kayıt tutar, takibini yaparız.",["Genel muayene ve aşılar","Cerrahi ve diş bakımı","Mama ve bakım ürünleri"]),
   steps=None, reviews=3, faq=None),
 "11": dict(
   why=[("kisi","Kişiye özel plan","Beslenme alışkanlığınıza ve yaşam tarzınıza göre plan hazırlanır."),("tik","Sürdürülebilir yaklaşım","Kısa vadeli çözümler yerine kalıcı alışkanlıklar hedeflenir."),("mesaj","Düzenli takip","Görüşmeler arasında mesajla sorularınız yanıtlanır."),("saat","Online görüşme","Evinizden görüntülü görüşme ile devam edebilirsiniz.")],
   ab=("Beslenme danışmanlığında sizi tanıyarak başlarız. Yasaklı listeler yerine yaşam tarzınıza uyan, uygulaması kolay bir düzen kurarız.",["İlk görüşme ve vücut analizi","Kişiye özel beslenme planı","Düzenli takip ve güncelleme"]),
   steps=None, reviews=3, faq=None),
 "12": dict(
   why=[("kalkan","Gizlilik","Görüşmelerde konuşulan her şey gizli kalır."),("kalp","Yargısız dinleme","Sizi dinler, acele etmeden birlikte yol buluruz."),("takvim","Esnek seanslar","Yüz yüze ya da online seans seçeneği vardır."),("tik","Net çerçeve","Seans süresi ve süreç ilk görüşmede konuşulur.")],
   ab=("Danışmanlık sürecini sizin temponuza göre yürütürüz. İlk görüşmede neye ihtiyaç duyduğunuzu birlikte belirler, sürecin nasıl işleyeceğini açıkça anlatırız.",["Bireysel danışmanlık","Çift ve aile görüşmeleri","Online seans seçeneği"]),
   steps=None, reviews=3, faq=None),
 "13": dict(
   why=[("kisi","Eğitmen eşliğinde","Her seviyeye uygun programlar ve gözetimli çalışma."),("takvim","Esnek ders saatleri","Sabah, öğle ve akşam grupları arasından seçebilirsiniz."),("tik","Deneme dersi","Üye olmadan önce bir dersi deneyerek karar verirsiniz."),("kalp","Küçük gruplar","Eğitmenin herkese ilgi gösterebildiği gruplar.")],
   ab=("Spor yapmayı alışkanlık haline getirmek isteyen herkes için uygun, küçük gruplu bir stüdyoyuz. Programınızı hedefinize ve seviyenize göre kurarız.",["Pilates ve fonksiyonel antrenman","Yoga ve esneklik dersleri","Birebir özel ders"]),
   steps=None, reviews=3, faq=None),
 "14": dict(
   why=[("kutu","Hızlı kargo","Siparişler kısa sürede hazırlanıp kargoya verilir."),("tik","Kolay değişim","Beden uymazsa değişim süreci basit ve açıktır."),("kalkan","Güvenli ödeme","Kart bilgileri kayıt altına alınmadan güvenle ödenir."),("yildiz","Seçilmiş koleksiyon","Her sezon özenle seçilen kumaş ve kalıplar.")],
   ab=("Günlük ve özel gün kıyafetlerini kumaş kalitesine ve rahatlığa bakarak seçiyoruz. Ürünlerin ölçü tablosunu ve bakım bilgisini her sayfada paylaşırız.",["Kumaş ve beden bilgisi her üründe","Kolay değişim","Hediye paketi seçeneği"]),
   steps=["Ürünü seçin, bedeni belirleyin","Güvenle ödeyin","Siparişiniz hazırlanıp kargolanır","Kapınızda teslim alın, uymazsa değiştirin"], reviews=3,
   faq=[("Kargo ne kadar sürer?","Siparişler kısa sürede kargoya verilir, teslimat süresi bölgeye göre değişir."),("Beden uymazsa ne yapabilirim?","Ürünü kullanılmamış haliyle değişim için bize gönderebilirsiniz."),("Hediye paketi var mı?","Evet, sipariş sırasında seçebilir ve not ekleyebilirsiniz.")]),
 "15": dict(
   why=[("saat","Aynı gün teslimat","Belirli saate kadar verilen siparişler gün içinde teslim edilir."),("yaprak","Taze çiçek","Çiçekler siparişe göre hazırlanır, taze teslim edilir."),("mesaj","Kart notu","Sevdiklerinize özel notunuzu buketle birlikte ulaştırırız."),("kalp","Tasarım aranjman","Her buket dengeli renk ve formla elle hazırlanır.")],
   ab=("Doğum günü, yıldönümü ve özel günler için buket ve aranjmanları taze çiçeklerle elle hazırlarız. Siparişte istediğiniz notu ve teslim saatini belirlersiniz.",["Buket ve aranjman","Düğün ve organizasyon çiçeği","Saksı çiçeği ve hediye"]),
   steps=["Buketinizi seçin","Not ve teslim saatini yazın","Çiçekleriniz taze hazırlanır","Adrese teslim edilir"], reviews=None,
   faq=[("Teslimat saatini seçebilir miyim?","Evet, sipariş sırasında uygun saat aralığını seçebilirsiniz."),("Adrese başkası varsa ne olur?","Teslimat öncesi aranır, ulaşılamazsa sizinle iletişime geçeriz."),("Buketin içeriğini değiştirebilir miyim?","Özel isteklerinizi sipariş notuna yazabilirsiniz, mümkün olanı yaparız.")]),
 "16": dict(
   why=[("yaprak","Günlük taze üretim","Ürünler gün içinde sıcak sıcak hazırlanır."),("kalp","Elle hazırlanan tatlar","Reçeteler özenle uygulanır, katkıya yer verilmez."),("takvim","Özel sipariş","Doğum günü ve organizasyon pastaları için önceden sipariş alınır."),("kutu","Özenli paketleme","Siparişler hediye kutusunda teslim edilir.")],
   ab=("Fırınımızda ekmek, kurabiye ve pastalar her gün taze hazırlanır. Özel günleriniz için ölçüye ve tada göre sipariş alırız.",["Günlük ekmek ve poğaça","Doğum günü ve butik pasta","Kuru pasta ve tatlılar"]),
   steps=["Ürünü ya da pastayı seçin","Ölçü ve notu yazın","Hazırlanıp paketlenir","Gelip alın ya da adrese gelsin"], reviews=3,
   faq=[("Özel pasta için ne kadar önce sipariş vermeliyim?","Mümkünse bir gün önceden sipariş verin; acil durumlarda arayın, olanak varsa yetiştiririz."),("Alerjen bilgisi alabilir miyim?","Evet, ürünlerin içeriği hakkında bilgi veririz, sipariş notuna yazabilirsiniz."),("Eve teslimat var mı?","Belirli bölgelere teslimat yapılır, sipariş sırasında adresinizi yazın.")]),
 "17": dict(
   why=[("saat","Aynı gün tamir","Ekran ve batarya gibi sık işlerde bekleyerek teslim."),("etiket","Önceden fiyat","Cihaz incelendikten sonra fiyat bildirilir, onayınızla işlem yapılır."),("kalkan","Garantili parça","Değişen parça ve işçilik için garanti verilir."),("tik","Verileriniz güvende","Tamir sırasında kişisel verilerinize dokunulmaz.")],
   ab=("Telefon, tablet ve bilgisayar tamirinde önce arızayı gösterir, sonra ne yapılacağını ve ücretini söyleriz. Parçalar kaliteli ve garantilidir.",["Ekran ve batarya değişimi","Yazılım ve veri kurtarma","Aksesuar ve koruyucu"]),
   steps=None, reviews=None, faq=None),
 "18": dict(
   why=[("yaprak","Taze malzeme","Menü, günlük alınan taze malzemeyle hazırlanır."),("takvim","Kolay rezervasyon","Masanızı birkaç dokunuşla ayırtın."),("kalp","Ev tadında mutfak","Yemekler acele edilmeden, tarifine sadık kalınarak pişirilir."),("kutu","Paket servis","Siparişiniz özenle paketlenir, sıcak teslim edilir.")],
   ab=("Mutfağımızda mevsimine uygun, taze malzemelerle yemekler hazırlıyoruz. Aile yemeği, iş toplantısı ve kutlamalar için uygun bir mekânız.",["Günlük menü ve ana yemekler","Grup ve özel gün rezervasyonu","Paket servis"]),
   steps=["Masanızı ayırtın","Menüden seçin","Yemekleriniz hazırlanır","Afiyetle yiyin"], reviews=None,
   faq=[("Rezervasyon şart mı?","Hafta sonları ve akşamlarda rezervasyon öneririz; boş yer varsa gelenleri de alırız."),("Alerjen konusunda bilgi alabilir miyim?","Menüdeki yemeklerin içeriği hakkında servis ekibimiz bilgi verir."),("Paket servis var mı?","Evet, telefonla ya da siteden sipariş verebilirsiniz.")]),
 "19": dict(
   why=[("konum","Bölgeyi bilen danışman","Mahalle, ulaşım ve okul gibi konularda gerçekçi bilgi veririz."),("tik","Açık süreç","Tapu, kredi ve sözleşme adımlarını baştan anlatırız."),("etiket","Gerçekçi değerleme","Mülkünüzün değeri güncel verilere göre hesaplanır."),("kalkan","Güvenli işlem","Evrak kontrolü ve işlem takibi birlikte yürütülür.")],
   ab=("Alım, satım ve kiralama işlerinde mülkü ve bölgeyi ayrıntılı tanıtırız. Eşleşmeyen bir ilanı göstermeyiz; ihtiyaçlarınızı dinleyip uygun olanları öneririz.",["Satılık ve kiralık ilanlar","Mülk değerleme","Tapu ve kredi yönlendirmesi"]),
   steps=["İhtiyacınızı anlatın","Uygun ilanlar önerilir","Mülkü birlikte gezin","Sözleşme ve tapu işlemi"], reviews=3,
   faq=[("Komisyon oranı nedir?","Komisyon, işlem türüne göre görüşmede net olarak belirtilir."),("Mülkümü değerlettirmek ücretli mi?","İlk değerleme görüşmesi için bizimle iletişime geçebilirsiniz."),("Kredi işlemlerinde yardımcı oluyor musunuz?","Kredi sürecinde gerekli belgeleri ve adımları birlikte yürütürüz.")]),
 "20": dict(
   why=[("kisi","Deneyimli eğitmenler","Her kursiyer için sakin ve sabırlı bir eğitim anlayışı."),("takvim","Esnek ders saatleri","Hafta içi ve hafta sonu gruplarından uygun olanı seçin."),("tik","Sınava hazırlık","Deneme sınavları ve direksiyon dersleriyle adım adım hazırlanırsınız."),("kalkan","Güvenli araçlar","Çift pedallı ve bakımlı araçlarla ders yapılır.")],
   ab=("Direksiyon dersini panik yaptırmadan, adım adım öğretiriz. Sınava kadar ilerlemenizi takip eder, eksiklerinizi birlikte tamamlarız.",["Teorik ve direksiyon dersleri","Sınav öncesi deneme","Ehliyet evrak yardımı"]),
   steps=None, reviews=3, faq=None),
}

ABT = {'02': 'Evinizdeki cihazı yerinde onarırız', '03': 'Elektrik ve tesisatta sorunu kökünden çözeriz', '04': 'Aracınızın her işi tek yerde', '05': 'Temizliği bir düzene bağlarız', '06': 'Taşınmayı baştan sona biz yürütürüz', '07': 'Saçınıza uygun olanı birlikte buluruz', '08': 'Acele ettirmeyen, sakin bir güzellik merkezi', '09': 'Her adımı anlatarak ilerleriz', '10': 'Dostlarınız için güler yüzlü bir klinik', '11': 'Size uygun bir düzen kurarız', '12': 'Sürece sizin temponuzda başlarız', '13': 'Küçük grupta, doğru tempoda spor', '14': 'Rahat ve kaliteli giyim', '15': 'Çiçekleri elle hazırlarız', '16': 'Her gün taze, elle hazırlanan tatlar', '17': 'Arızayı gösterir, sonra tamir ederiz', '18': 'Mevsiminde, taze malzemeyle mutfak', '19': 'Bölgeyi bilen emlak danışmanlığı', '20': 'Direksiyonu adım adım öğretiriz'}

# Varsayılan örnek yorumlar (eksik temalar için, "örnek" etiketiyle)
REV = [("Randevu almak çok kolaydı, söylenen saatte hizmet verildi.", "A. K."), ("Bilgilendirme açık ve anlaşılırdı, tekrar tercih ederim.", "S. T."), ("Ortam temiz, ekip ilgili. Memnun kaldım.", "M. D.")]

CSS = """<style id="zn-css">.zn-g{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}.zn-c{background:var(--card,#fff);border:1px solid var(--ln,rgba(0,0,0,.1));border-radius:var(--r,10px);padding:22px;color:var(--ink,#16181c)}.zn-c svg{width:28px;height:28px;stroke:var(--ac,#e8502b);fill:none;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;margin-bottom:12px}.zn-c h3{font-size:17px;margin:0 0 6px;line-height:1.25}.zn-c p{margin:0;font-size:14.5px;line-height:1.55;color:var(--mut,#4d535c)}
.zn-ab{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:48px;align-items:center}.zn-ab img{width:100%;height:100%;max-height:420px;object-fit:cover;border-radius:var(--r,10px);display:block}.zn-ab p{color:var(--mut,#4d535c);font-size:17px;line-height:1.65;margin:0 0 18px}.zn-ab ul{list-style:none;margin:0;padding:0;display:grid;gap:10px}.zn-ab li{display:flex;gap:10px;align-items:flex-start;font-weight:600;color:var(--ink,#16181c)}.zn-ab li:before{content:"";flex:none;width:20px;height:20px;margin-top:1px;border-radius:50%;background:var(--ac,#e8502b)}.zn-ab li:after{content:"";position:absolute;margin:5px 0 0 6px;width:5px;height:9px;border:solid #fff;border-width:0 2px 2px 0;transform:rotate(45deg)}.zn-ab li{position:relative}
@media(max-width:900px){.zn-g{grid-template-columns:repeat(2,minmax(0,1fr))}.zn-ab{grid-template-columns:1fr;gap:24px}}@media(max-width:520px){.zn-g{grid-template-columns:1fr}.zn-c{padding:18px}}</style>"""


def svg(k):
    return '<svg viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % IC[k]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def temizle(h):
    h = re.sub(r"<!--zn:[a-z]+-->.*?<!--/zn-->", "", h, flags=re.S)
    return re.sub(r'<style id="zn-css">.*?</style>', "", h, flags=re.S)


def resim(h):
    m = re.findall(r'<img[^>]+src="(https://images\.pexels\.com/photos/[^"]+)"', h)
    for u in m[1:] + m[:1]:
        return re.sub(r"w=\d+&h=\d+", "w=900&h=700", u)
    return ""


def uygula(n, h):
    d = D[n]
    h = temizle(h)
    var = lambda t: re.search(r"<h2[^>]*>\s*" + re.escape(t), h) is not None
    why = '<!--zn:why--><section class="sec sf"><div class="w"><div class="hd num"><h2>Neden bizi seçmelisiniz?</h2></div><div class="zn-g">%s</div></div></section><!--/zn-->' % "".join(
        '<div class="zn-c">%s<h3>%s</h3><p>%s</p></div>' % (svg(i), esc(t), esc(s)) for i, t, s in d["why"])
    img = resim(h)
    p, mad = d["ab"]
    baslik = d.get("abt") or ABT.get(n, "Bizi tanıyın")
    ab = '<!--zn:ab--><section class="sec"><div class="w"><div class="zn-ab"><div><div class="hd num"><h2>%s</h2></div><p>%s</p><ul>%s</ul></div>%s</div></div></section><!--/zn-->' % (
        esc(baslik), esc(p), "".join("<li>%s</li>" % esc(x) for x in mad), ('<img src="%s" alt="" loading="lazy">' % img) if img else "")
    sonra = ""
    if d["steps"] and not var("Nasıl çalışıyoruz?"):
        sonra += '<!--zn:st--><section class="sec"><div class="w"><div class="hd num"><h2>Nasıl çalışıyoruz?</h2></div><ol class="st">%s</ol></div></section><!--/zn-->' % "".join(
            "<li><b>%d</b><h3>%s</h3></li>" % (i + 1, esc(s)) for i, s in enumerate(d["steps"]))
    sonra += ab
    if d["reviews"] and not var("Müşterilerimiz ne diyor?"):
        sonra += '<!--zn:rv--><section class="sec"><div class="w"><div class="hd num"><h2>Müşterilerimiz ne diyor?</h2></div><div class="rv sl1">%s</div><p class="note">Örnek yorumlar · firmanın kendi Google yorumları burada gösterilir.</p></div></section><!--/zn-->' % "".join(
            '<blockquote><span class="stars">★★★★★</span><p>%s</p><cite>%s · Google</cite></blockquote>' % (esc(a), b) for a, b in REV)
    if d["faq"] and not var("Sık sorulan sorular"):
        sonra += '<!--zn:faq--><section class="sec sf"><div class="w nar"><div class="hd num"><h2>Sık sorulan sorular</h2></div>%s</div></section><!--/zn-->' % "".join(
            "<details><summary>%s</summary><p>%s</p></details>" % (esc(q), esc(a)) for q, a in d["faq"])
    # neden biz: ilk içerik bölümünden sonra
    m = re.search(r'<section class="sec[^"]*"', h)
    if not m:
        return h, False
    e = h.index("</section>", m.start()) + len("</section>")
    h = h[:e] + why + h[e:]
    # diğerleri: iletişim bölümünden önce
    m = re.search(r'<section class="sec"[^>]*id="iletisim"', h)
    if not m:
        return h, False
    h = h[:m.start()] + sonra + h[m.start():]
    h = h.replace("</head>", CSS + "</head>", 1)
    return h, True


def main():
    kapsam = 0
    for n in sorted(D):
        yol = os.path.join(KOK, n, "index.html")
        h = open(yol, encoding="utf-8").read()
        y, ok = uygula(n, h)
        if not ok:
            print("ATLANDI", n); continue
        if y != h:
            open(yol, "w", encoding="utf-8").write(y)
        kapsam += 1
    print("zenginleştirilen tema:", kapsam)


if __name__ == "__main__":
    main()
