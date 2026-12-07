# -*- coding: utf-8 -*-
"""Wesiva karşılaştırmasında eksik çıkan sayfalar: e-ticaret özellik sayfaları (panelde kodu doğrulanan özellikler)
ve altyapıdan geçiş sayfaları. gen_eticaret_ozellik.sayfa() şablonunu kullanır. Tekrar çalıştırılabilir."""
import pathlib, re
import gen_eticaret_ozellik as G

KOK = pathlib.Path(__file__).parent

OZ = [
dict(dosya="terk-edilen-sepet-hatirlatma.html", kisa="Sepet hatırlatma",
 title="Terk Edilen Sepet Hatırlatma: WhatsApp ve SMS ile Geri Kazanın | OnlineKaydet",
 desc="Sepete ürün ekleyip ödemeyi tamamlamayan müşteriye belirlediğiniz süre sonra WhatsApp ya da SMS ile sepet bağlantısı ve isterseniz kupon gider. Terk edilen sepet tutarını panelde görün.",
 h1="Sepette kalan siparişi geri getirin",
 giris="Müşteri sepete ürün ekleyip ödemeyi bitirmeden çıkarsa, seçtiğiniz süre sonra ona WhatsApp ya da SMS ile sepetinin bağlantısı gider. İsterseniz mesaja bir kupon kodu eklersiniz.",
 ozet=[("Kendiliğinden","Bekleme süresi dolunca mesaj otomatik gider"),("WhatsApp ya da SMS","Kanalı siz seçersiniz"),("Kupon ekleme","Mesaja indirim kodu eklenebilir"),("Terk tutarı","Bekleyen sepetlerin toplamı panelde")],
 bloklar=[
  dict(h="Hangi sepetler terk edilmiş sayılır",
   p=["Üye müşterinin sepeti her değiştiğinde kaydedilir. Bir saattir dokunulmayan sepet <b>terk edilmiş</b> olarak işaretlenir. Panelde aktif sepet sayısını, terk edilen sepet sayısını ve bu sepetlerde bekleyen toplam tutarı görürsünüz.",
      "Liste her sepet için müşteri adını, ürünleri, tutarı ve son değişiklik zamanını gösterir. Telefonu olan bir müşteriye tek tıkla hatırlatma gönderebilir ya da işi otomatiğe bırakabilirsiniz."],
   l=["Aktif ve terk edilen sepet sayısı","Terk edilen sepetlerin toplam tutarı","Sepet başına elle hatırlatma"]),
  dict(h="Otomatik hatırlatma: süre, kanal, metin, kupon",
   p=["Otomatik hatırlatmayı açtığınızda, sepet seçtiğiniz süre boyunca değişmezse mesaj kendiliğinden gider. Bekleme süresi bir saatle iki gün arasında ayarlanır; varsayılan iki saattir. Her sepete bir kez hatırlatma gider, müşteri aynı mesajı tekrar tekrar almaz.",
      "Mesaj metnini siz yazarsınız: <b>{ad}</b> müşterinin adıyla, <b>{link}</b> sepet bağlantısıyla değişir. Bir kupon kodu girerseniz mesaja eklenir; kuponu <a href=\"/kampanya-ve-kupon.html\">kampanya ve kupon</a> ekranında tanımlarsınız."],
   l=["Bekleme süresi 1 saat ile 48 saat arasında","WhatsApp ya da SMS kanalı","Ad ve sepet bağlantısı yer tutucuları","İsteğe bağlı kupon kodu"]),
  dict(h="Mesajın gitmesi için ne gerekir",
   p=["Hatırlatma telefon numarası olan üye müşterilere gider. Mesajlar panelinize bağladığınız WhatsApp ya da SMS hesabından çıkar; bağlantı yoksa panel bunu söyler. Bağlantı adımları <a href=\"/sms-whatsapp-eposta-entegrasyonu.html\">SMS, WhatsApp ve e-posta entegrasyonu</a> sayfasında.",
      "Ticari ileti göndermek için müşterinin izni gerekir. Sitenizdeki ticari elektronik ileti izni metni üyelikte otomatik gelir; izin vermeyen müşteriye kampanya içerikli mesaj göndermeyin."]),
 ],
 sss=[("Üye olmadan sepete ürün ekleyen müşteriye de mesaj gider mi?","Hayır. Hatırlatma, telefonu kayıtlı üye müşterilerin sepetleri için çalışır."),
      ("Aynı müşteriye kaç kez mesaj gider?","Her sepet için bir kez. Müşteri sepetini değiştirip yeniden bırakırsa yeni sepet için tekrar hatırlatma gidebilir."),
      ("Mesaj ücretli mi?","Mesajlar bağladığınız WhatsApp ya da SMS hesabından gider; o hizmetin ücreti size aittir.")],
 ilgili=[("stoga-gelince-haber-ver.html","Gelince haber ver","Tükenen ürün stoğa girince mesaj"),("kampanya-ve-kupon.html","Kampanya ve kupon","Hatırlatmaya kupon ekleyin"),("e-ticaret-pazarlama-araclari.html","Pazarlama araçları","Bülten, bildirim, sadakat"),("sms-whatsapp-eposta-entegrasyonu.html","SMS ve WhatsApp","Mesaj hesabınızı bağlayın")]),

dict(dosya="stoga-gelince-haber-ver.html", kisa="Gelince haber ver",
 title="Stoğa Gelince Haber Ver ve Fiyat Düşünce Haber Ver | OnlineKaydet",
 desc="Tükenen ürün sayfasında müşteri telefonunu bırakır; ürün stoğa girince ya da fiyatı düşünce ona SMS gider. Hangi ürünü kaç kişinin beklediğini panelde görün.",
 h1="Tükenen ürün satışı kaçırmasın",
 giris="Ürün tükendiğinde sayfasında \"Gelince haber ver\" düğmesi çıkar. Müşteri telefonunu bırakır; ürün stoğa girdiğinde ona SMS gider. Aynısını fiyat düşüşü için de kurabilir.",
 ozet=[("Stok gelince","Ürün stoğa girince SMS"),("Fiyat düşünce","İstenen üründe indirim olunca SMS"),("Talep listesi","Hangi ürünü kaç kişi bekliyor"),("Bir kez","Her talep tek mesajla kapanır")],
 bloklar=[
  dict(h="Müşteri ne görür",
   p=["Stok takibi açık bir ürünün stoğu sıfıra inince ürün sayfasında sepete ekle yerine haber verme kutusu görünür. Müşteri cep telefonunu yazar, talep kaydedilir. Aynı numara aynı ürün için ikinci kez yazılsa yeni kayıt açılmaz; bir numaranın bekleyen talep sayısı ona sınırlanır.",
      "Fiyat düşüşü talebinde müşterinin kayıt anındaki fiyat saklanır. Fiyat bunun altına indiğinde mesaj gider."]),
  dict(h="Panelde: hangi ürünü kaç kişi bekliyor",
   p=["Haber ver listesi ürün ürün bekleyen ve mesajı gitmiş talep sayısını gösterir. En çok beklenen ürün en üsttedir; yeniden sipariş vereceğiniz ürünü seçerken bu liste talebin gerçek ölçüsüdür.",
      "Stok girdiğinizde ya da fiyatı düşürdüğünüzde talepler düzenli aralıklarla kendiliğinden taranır ve mesajlar gönderilir. Beklemek istemezseniz listeden \"şimdi tara\" ile hemen gönderirsiniz."],
   l=["Ürün başına bekleyen ve gönderilen talep","Otomatik tarama ve elle tarama","Her talep bir kez işlenir"]),
 ],
 sss=[("Mesaj hangi kanaldan gider?","SMS olarak, panelinize bağladığınız SMS hesabından gider."),
      ("Stok takibi kapalı üründe de çalışır mı?","Hayır. Stok takibi kapalı ürün her zaman satışta görünür, bu yüzden stok talebi açılmaz."),
      ("Müşteri talebini geri alabilir mi?","Talep tek mesajla kapanır; mesaj gittikten sonra kendiliğinden biter.")],
 ilgili=[("terk-edilen-sepet-hatirlatma.html","Sepet hatırlatma","Yarım kalan siparişi geri getirin"),("urun-yonetimi.html","Ürün yönetimi","Stok ve seçenekler"),("popup-ve-duyuru.html","Popup ve duyuru","Yeni gelenleri öne çıkarın"),("sms-whatsapp-eposta-entegrasyonu.html","SMS entegrasyonu","Mesaj hesabınızı bağlayın")]),

dict(dosya="popup-ve-duyuru.html", kisa="Popup ve duyuru",
 title="Popup Yönetimi: Ürün Vitrini, Duyuru Bandı ve Açılır Pencere | OnlineKaydet",
 desc="Sitenizde gecikmeyle ya da çıkışa yönelince açılan ürün vitrini, üst duyuru bandı ve bir kez açılan duyuru penceresi. Hangi ürünler, ne sıklıkla, hangi sayfada: hepsi panelden.",
 h1="Doğru anda, doğru ürünü gösterin",
 giris="Popup ürün vitrini ziyaretçiye birkaç saniye sonra ya da sayfadan çıkmak üzereyken seçtiğiniz ürünleri gösterir. Duyuru bandı ve duyuru penceresiyle kampanyanızı, tatil kapanışınızı ya da kargo bilginizi herkese duyurursunuz.",
 ozet=[("Ürün vitrini","İndirimli, yeni, çok satan ya da seçtikleriniz"),("Çıkışta aç","Ziyaretçi sekmeyi kapatmaya yönelince"),("Sıklık","Ziyarette bir, günde bir ya da her sayfada"),("Duyuru","Üst bant ya da bir kez açılan pencere")],
 bloklar=[
  dict(h="Popup ürün vitrini",
   p=["Vitrinde gösterilecek ürünleri bir kurala bağlarsınız: indirimli ürünler, yeni gelenler, çok satanlar ya da elle seçtikleriniz. Ürünler mağazanızdan canlı gelir; stokta olmayan ürün gösterilmez, mağaza kapalıyken vitrin hiç açılmaz.",
      "Pencere sayfa açıldıktan seçtiğiniz kadar saniye sonra ya da ziyaretçi fareyi tarayıcının üstüne götürüp çıkmaya yöneldiğinde açılır. Başlığı, alt yazıyı, düğme metnini ve kaç ürün gösterileceğini siz yazarsınız; yalnız ana sayfada ya da bütün sayfalarda açılmasını seçersiniz."],
   l=["Dört ürün kuralı: indirimli, yeni, çok satan, seçili","Gecikme süresi ve çıkışta açılma","Ziyarette bir, günde bir ya da her sayfada","Yalnız ana sayfa ya da tüm sayfalar"]),
  dict(h="Duyuru bandı ve duyuru penceresi",
   p=["Duyuru, siteye giren herkese gösterilir: sayfanın üstünde bir bant ya da ilk girişte bir kez açılan pencere olarak. Metni, bağlantıyı, bağlantı yazısını ve rengi seçersiniz; ziyaretçinin kapatıp kapatamayacağına siz karar verirsiniz.",
      "Kapatılan duyuru aynı ziyarette bir daha çıkmaz. Metni değiştirdiğinizde yeni duyuru herkese yeniden görünür."]),
 ],
 sss=[("Popup mobilde de açılır mı?","Evet. Çıkışa yönelme mobilde algılanmadığı için mobilde gecikme süresine göre açılır."),
      ("Ziyaretçiyi rahatsız etmez mi?","Sıklığı ziyarette bir ya da günde bir seçerseniz kapatan ziyaretçi aynı pencereyi tekrar görmez."),
      ("Popup'ta kupon gösterebilir miyim?","Duyuru penceresine kupon kodunu yazabilirsiniz. Kazanılan kupon için <a href=\"/carkifelek-kupon.html\">çarkıfelek</a> de kullanılabilir.")],
 ilgili=[("carkifelek-kupon.html","Çarkıfelek","Ziyaretçi çevirsin, kupon kazansın"),("kampanya-ve-kupon.html","Kampanya ve kupon","Yedi kampanya türü"),("benzer-urun-onerileri.html","Benzer ürün önerileri","Sepet tutarını büyütün"),("e-ticaret-pazarlama-araclari.html","Pazarlama araçları","Tüm araçlar")]),

dict(dosya="benzer-urun-onerileri.html", kisa="Benzer ürün önerileri",
 title="Upsell ve Cross-sell: Bununla Birlikte Alınanlar ve Benzer Ürünler | OnlineKaydet",
 desc="Ürün sayfasında 'Bununla birlikte alınanlar' için ürünleri siz seçersiniz; benzer ürünler aynı kategori, marka ve yakın fiyattan kendiliğinden listelenir. Sepet tutarını büyütün.",
 h1="Ürün sayfası bir sonraki ürünü de satsın",
 giris="Her ürün sayfasının altında iki öneri alanı vardır. \"Bununla birlikte alınanlar\" için ürünleri siz seçersiniz; benzer ürünler ise kategori, marka ve fiyata bakılarak kendiliğinden listelenir.",
 ozet=[("Birlikte alınanlar","Tamamlayıcı ürünleri siz seçersiniz"),("Benzer ürünler","Aynı kategori, aynı marka önce, yakın fiyat"),("Aynı marka","Markanın diğer ürünleri ayrıca"),("Bayi fiyatı","Bayi girişinde öneriler bayi fiyatıyla")],
 bloklar=[
  dict(h="Bununla birlikte alınanlar: çapraz satış",
   p=["Kombi pompasının yanında conta takımı, telefon kılıfının yanında ekran koruyucu: tamamlayıcı ürünleri ürün kartında seçersiniz, ürün sayfasında \"Bununla birlikte alınanlar\" başlığıyla en fazla sekiz tane görünür. Sıralamayı seçtiğiniz sıra belirler.",
      "Satıştan çekilmiş ya da silinmiş bir ürünü seçmişseniz listede görünmez; boş kutu kalmaz."]),
  dict(h="Benzer ürünler: kendiliğinden",
   p=["Benzer ürünler aynı kategorideki ürünlerden seçilir. Aynı markadan olanlar öne alınır, sonra fiyatı incelenen ürüne en yakın olanlar gelir. Müşteri bir üst modele ya da biraz daha uygun bir alternatife buradan geçer; buna üst satış denir.",
      "Aynı markanın başka kategorilerdeki ürünleri de ayrı bir sırada listelenir. Öne çıkarılan ürünleriniz bu listelerde önce gelir."],
   l=["Aynı kategori, aynı marka önce","Fiyatı yakın olan önce","Öne çıkan ürünler önde","Bayi girişinde bayi fiyatıyla"]),
 ],
 sss=[("Önerileri tek tek seçmek zorunda mıyım?","Hayır. Benzer ürünler kendiliğinden gelir; birlikte alınanları seçmek isteğe bağlıdır."),
      ("Sepette de öneri çıkar mı?","Öneriler ürün sayfasında gösterilir. Sepette ek indirim için <a href=\"/kampanya-ve-kupon.html\">kademeli indirim</a> kampanyası kurabilirsiniz.")],
 ilgili=[("urun-yonetimi.html","Ürün yönetimi","Ürün kartı ve kategoriler"),("kampanya-ve-kupon.html","Kampanya ve kupon","X al Y öde, sepet indirimi"),("popup-ve-duyuru.html","Popup ve duyuru","Ürün vitrini"),("b2b-bayi-siparis-sistemi.html","Bayi (B2B) sipariş","Bayilere özel fiyat")]),

dict(dosya="akakce-cimri-entegrasyonu.html", kisa="Akakçe ve Cimri",
 title="Akakçe ve Cimri XML Entegrasyonu: Fiyat Karşılaştırmada Listelenin | OnlineKaydet",
 desc="Ürünleriniz Akakçe ve Cimri'nin istediği XML biçiminde otomatik yayınlanır. Kargo ücreti, teslim süresi ve yalnız stoktaki ürünler seçenekleri panelde. Fiyat ve stok değişince XML de güncellenir.",
 h1="Fiyat karşılaştırma sitelerinde ürünleriniz listelensin",
 giris="Akakçe ve Cimri, mağazaları ürün XML adresiyle listeler. Panelde ilgili beslemeyi açarsınız; sitenizin adresinde ürünlerinizin güncel XML'i hazır olur. Bu adresi fiyat karşılaştırma sitesine verirsiniz.",
 ozet=[("İki besleme","Akakçe ve Cimri biçiminde ayrı XML"),("Her zaman güncel","Fiyat ve stok değişince XML de değişir"),("Kargo ve teslim","Kargo ücreti ve teslim günü beslemede"),("Yalnız stoktakiler","Tükenen ürünler isteğe bağlı dışarıda")],
 bloklar=[
  dict(h="Beslemeyi açmak",
   p=["Pazarlama ayarlarında Akakçe ve Cimri beslemelerini ayrı ayrı açarsınız. Açtığınız beslemenin adresi panelde görünür; adres sitenizin kendi alan adındadır ve fiyat karşılaştırma sitesinin mağaza başvuru formuna yazılır.",
      "Beslemeye kargo ücretini ve kaç günde teslim ettiğinizi girersiniz. \"Yalnız stoktaki ürünler\" açıkken tükenen ürünler beslemeye girmez; karşılaştırma sitesinde stokta yok yazan ürünle müşteri kaybetmezsiniz."],
   l=["Akakçe XML ve Cimri XML adresleri","Kargo ücreti ve teslim günü","Yalnız stoktaki ürünleri gönder"]),
  dict(h="Fiyat karşılaştırmada öne çıkmak",
   p=["Karşılaştırma sitelerinde müşteri aynı ürünü fiyata göre sıralar. Rakibin fiyatını görüp kendi fiyatınızı belirli sınırlar içinde ayarlamak için <a href=\"/buybox-otomatik-fiyat.html\">buybox ve otomatik fiyat</a> aracını kullanabilirsiniz.",
      "Ürün adı, marka, barkod ve görsel eksiksiz olduğunda ürününüz doğru ürün sayfasıyla eşleşir. Eksikleri ürün kartındaki doluluk listesi gösterir."]),
 ],
 sss=[("Akakçe ve Cimri'de listelenmek ücretli mi?","Listelenme koşullarını ve ücretlerini ilgili site belirler; besleme adresi bizim tarafta pakete dahildir."),
      ("Google Alışveriş için de besleme var mı?","Google ürün beslemesi <a href=\"/e-ticaret-seo.html\">e-ticaret SEO</a> sayfasında anlatılıyor.")],
 ilgili=[("buybox-otomatik-fiyat.html","Buybox ve otomatik fiyat","Rakip fiyatına göre ayarlayın"),("e-ticaret-seo.html","E-ticaret SEO","Google ürün beslemesi"),("pazaryeri-entegrasyonu.html","Pazaryeri entegrasyonu","Trendyol, Hepsiburada, N11"),("urun-yonetimi.html","Ürün yönetimi","Barkod ve marka alanları")]),

dict(dosya="buybox-otomatik-fiyat.html", kisa="Buybox ve otomatik fiyat",
 title="Buybox Takibi ve Otomatik Fiyatlandırma | OnlineKaydet",
 desc="Rakip fiyatını girin ya da pazaryeri bağlantısından alın; fiyatınız belirlediğiniz en düşük ve en yüksek sınırlar içinde rakibin biraz altına kendiliğinden ayarlansın. Her değişiklik kayda geçer.",
 h1="Rakibin fiyatına göre, sınırları sizin belirlediğiniz fiyat",
 giris="Buybox, aynı ürünü satan satıcılar arasında öne çıkan satıcı demektir ve çoğu zaman fiyatı en uygun olandır. Ürün için rakip fiyatını, inebileceğiniz en düşük ve çıkabileceğiniz en yüksek fiyatı girersiniz; panel hedef fiyatı hesaplar.",
 ozet=[("Ürün bazında","Takibi istediğiniz üründe açın"),("Alt ve üst sınır","Zarar etmeyeceğiniz fiyatın altına inmez"),("Fark","Rakibin ne kadar altına ineceğinizi seçin"),("Kayıt","Son değişiklikler listede")],
 bloklar=[
  dict(h="Nasıl çalışır",
   p=["Takip açtığınız her ürün için rakip fiyatı, en düşük ve en yüksek fiyat girilir. Hedef fiyat, rakip fiyatından belirlediğiniz fark kadar aşağıdadır; ama en düşük sınırın altına inmez, en yüksek sınırın üstüne çıkmaz. Liste her ürünün şu anki fiyatını ve hedef fiyatını yan yana gösterir.",
      "Otomatik uygulamayı açarsanız fiyatlar düzenli aralıklarla hedefe çekilir; kapalıyken \"uygula\" dediğinizde bir kez çalışır. Yapılan son değişiklikler kayıt listesinde görünür."],
   l=["Rakip fiyatı, en düşük ve en yüksek fiyat","Rakipten ne kadar aşağıda duracağınız","Otomatik ya da tek seferlik uygulama","Değişiklik kaydı"]),
  dict(h="Sınırları doğru koymak",
   p=["En düşük fiyatı alış maliyetiniz, pazaryeri komisyonu ve kargo düştükten sonra kâr bırakan fiyat olarak belirleyin. Bunu bulmak için <a href=\"/komisyon-hesaplama.html\">komisyon hesaplama</a> aracını kullanın. En düşük fiyat en yüksek fiyattan büyük girilirse panel kaydı kabul etmez."]),
 ],
 sss=[("Rakip fiyatını kim girer?","Elle girebilirsiniz; bağlı pazaryeri hesabınızdan gelen bilgi varsa oradan da dolar."),
      ("Fiyat zarar edecek kadar düşer mi?","Hayır. Fiyat, girdiğiniz en düşük fiyatın altına inmez.")],
 ilgili=[("akakce-cimri-entegrasyonu.html","Akakçe ve Cimri","Fiyat karşılaştırma beslemesi"),("pazaryeri-entegrasyonu.html","Pazaryeri entegrasyonu","Hesaplarınızı bağlayın"),("komisyon-hesaplama.html","Komisyon hesaplama","En düşük fiyatınızı bulun"),("urun-yonetimi.html","Ürün yönetimi","Toplu fiyat güncelleme")]),

dict(dosya="siparis-risk-puani.html", kisa="Sipariş risk puanı",
 title="Sipariş Risk Puanı: Sahte ve Riskli Siparişleri Önceden Görün | OnlineKaydet",
 desc="Her sipariş geldiği anda 0-100 arası risk puanı alır: yüksek tutar, kapıda ödeme, kısa adres, tek kullanımlık e-posta, aynı telefondan art arda sipariş, geçmiş iptaller. Riskli siparişte size haber gelir.",
 h1="Kargoya vermeden önce riskli siparişi görün",
 giris="Kapıda ödemeli sahte siparişler kargo ücretini ve stoğu boşa harcatır. Her sipariş geldiği anda bir risk puanı alır; puan, nedenleriyle birlikte sipariş listesinde görünür.",
 ozet=[("0-100 puan","Düşük, orta, yüksek seviye"),("Nedenleriyle","Puanın neden yükseldiği yazar"),("Haber verir","Yüksek riskte size bildirim"),("Eşikler sizde","Tutar ve seviye sınırlarını ayarlayın")],
 bloklar=[
  dict(h="Puanı yükselten durumlar",
   p=["Puan, siparişte görülen durumların toplamıdır ve 100'de durur. Her durum siparişin yanında yazar; neden şüphelenildiğini bilirsiniz, müşteriyi arayıp teyit etmek kolaylaşır."],
   l=["Belirlediğiniz tutarın üstünde sipariş","Belirlediğiniz tutarın üstünde kapıda ödeme","Çok kısa teslimat adresi","Tek kullanımlık e-posta adresi","Müşterinin ilk siparişi","Aynı telefondan bir saat içinde art arda sipariş","Geçmişte birden fazla iptal","Aynı adrese bir hafta içinde farklı telefonlarla sipariş"]),
  dict(h="Eşikler ve bildirim",
   p=["Yüksek tutar ve yüksek tutarlı kapıda ödeme sınırlarını, bir saatte kaç siparişin şüpheli sayılacağını ve orta ile yüksek seviyenin hangi puandan başlayacağını siz belirlersiniz. Bildirim açıkken yüksek riskli sipariş geldiğinde size haber gider.",
      "Risk puanı siparişi durdurmaz; yalnız uyarır. Kararı müşteriyle konuştuktan sonra siz verirsiniz."]),
 ],
 sss=[("Risk puanı yüksek sipariş iptal edilir mi?","Hayır, kendiliğinden iptal edilmez. Puan size uyarı olarak gösterilir."),
      ("Pazaryeri siparişlerinde de çalışır mı?","Puan kendi sitenizden gelen siparişler için hesaplanır. Pazaryeri siparişlerinde ödeme ve teslimat güvencesini pazaryeri sağlar.")],
 ilgili=[("siparis-yonetimi.html","Sipariş yönetimi","Tek listede sipariş ve kargo"),("sanal-pos-entegrasyonu.html","Sanal POS","Kartla ödeme"),("kargo-entegrasyonu.html","Kargo entegrasyonu","Etiket ve takip"),("e-ticaret.html","E-ticaret","Tüm özellikler")]),

dict(dosya="carkifelek-kupon.html", kisa="Çarkıfelek",
 title="Çarkıfelek ile Kupon Kazandırma: Ziyaretçiyi Müşteriye Çevirin | OnlineKaydet",
 desc="Ziyaretçi telefon numarasıyla çarkı bir kez çevirir; kazandığı yüzde indirim, tutar indirimi ya da ücretsiz kargo kuponu olarak sepetinde kullanılır. Dilimleri, olasılıkları ve geçerlilik süresini siz belirlersiniz.",
 h1="Çarkı çeviren ziyaretçi kuponla döner",
 giris="Sitenizde açılan çarkıfelekte ziyaretçi telefon numarasını yazar ve çarkı bir kez çevirir. Kazandığı ödül kupon olarak tanımlanır ve sepette kullanılır.",
 ozet=[("Telefonla bir kez","Aynı numara ikinci kez çeviremez"),("Dilimleri siz kurun","Yüzde, tutar, ücretsiz kargo ya da boş"),("Olasılık","Her dilimin çıkma ağırlığı sizde"),("Geçerlilik","Kuponun kaç gün geçerli olacağı ve en düşük sepet")],
 bloklar=[
  dict(h="Dilimler ve olasılıklar",
   p=["Her dilimin adı, türü ve değeri vardır: yüzde indirim, tutar indirimi, ücretsiz kargo ya da \"bu sefer olmadı\". Her dilime bir ağırlık verirsiniz; ağırlığı yüksek dilim daha sık çıkar. Büyük indirimleri seyrek, küçük indirimleri sık çıkacak şekilde ayarlayarak maliyeti kontrol edersiniz.",
      "Hazır ayarda altı dilim gelir: yüzde beş, yüzde on, ücretsiz kargo, boş, 50 TL ve yüzde on beş. İstediğiniz gibi değiştirirsiniz."]),
  dict(h="Kupon nasıl kullanılır",
   p=["Kazanılan ödül, kampanya sisteminde o ziyaretçiye özel bir kupon olarak açılır. Kuponun kaç gün geçerli olacağını ve en düşük sepet tutarını siz belirlersiniz. Kazanan numara, sizin için de bir iletişim kaydıdır; ticari ileti izni olanlara sonraki kampanyalarınızı duyurabilirsiniz."],
   l=["Başlık metni","Kupon geçerlilik günü","En düşük sepet tutarı","Numara başına tek çevirme"]),
 ],
 sss=[("Aynı kişi birden fazla çevirebilir mi?","Hayır. Aynı telefon numarasıyla bir kez çevrilir."),
      ("Çarkı kapatabilir miyim?","Evet. Kampanya bittiğinde kapatırsınız; sitede görünmez.")],
 ilgili=[("kampanya-ve-kupon.html","Kampanya ve kupon","Kuponlar burada yönetilir"),("popup-ve-duyuru.html","Popup ve duyuru","Ürün vitrini ve duyuru"),("terk-edilen-sepet-hatirlatma.html","Sepet hatırlatma","Kuponla geri kazanın"),("e-ticaret-pazarlama-araclari.html","Pazarlama araçları","Tüm araçlar")]),
]

# ---------------------------------------------------------------- GEÇİŞ
ORTAK_ADIM = dict(h="Geçiş sırası",
 p=["Önce ürünleri yükleyin ve sitenizi alan adını bağlamadan önizleyin. Ödeme ve kargo bağlantılarını yapıp bir deneme siparişi verin. Eski adreslerinizin listesini çıkarıp yönlendirmeleri girin. Her şey hazırsa alan adınızın DNS kaydını değiştirin; panel gereken adımları ekranda gösterir. Pazaryeri hesaplarınızı en son bağlayın.",
    "Ücretsiz dönemde kurduğunuz her şey hesabınızda kalır; paket seçmezseniz hesabınız silinmez."],
 l=["1. Ürünleri yükleyin, siteyi önizleyin","2. Ödeme ve kargoyu bağlayın, deneme siparişi verin","3. Eski adresleri yönlendirin","4. Alan adınızı bağlayın","5. Pazaryeri hesaplarınızı bağlayın"])
YON = dict(h="Google sıralamanızı koruyun: eski adresleri yönlendirin",
 p=["Ürün ve kategori adresleriniz yeni sitede değişir. Panelin yönlendirme ekranına eski adresi ve yeni sayfayı yazdığınızda eski bağlantıdan gelen ziyaretçi ve arama motoru kalıcı (301) yönlendirmeyle yeni sayfaya gider. Yönlendirme ekranı ayrıca sitede bulunamayan adresleri listeler; atladığınız eski bir adres varsa orada görürsünüz.",
    "Eski sitenin site haritasını (sitemap.xml) kapatmadan önce indirin: içindeki adresler yönlendirme listenizin taslağıdır."],
 l=["Kalıcı (301) ve geçici (302) yönlendirme","Bulunamayan adresler listesi","Eski site haritasından adres listesi"])

def gecis(dosya, ad, kisa, title, desc, h1, giris, disari, adres, sss_ek, ozet_ek):
    return dict(dosya=dosya, kisa=kisa, title=title, desc=desc, h1=h1, giris=giris,
     ozet=[("Excel / CSV","Tek dosyada 5.000 satıra kadar"),("Sütun eşleştirme","Dosyanın sütun adları aynı olmak zorunda değil"),ozet_ek,("Yönlendirme","Eski adresler yeni sayfalara")],
     bloklar=[disari,
      dict(h="OnlineKaydet'e yükleme",
       p=["Panelde ürünler ekranından Excel ya da CSV dosyanızı seçersiniz. Sonraki adımda dosyanızdaki sütunları bizim alanlarla eşleştirirsiniz: ürün adı, stok kodu, barkod, fiyat, stok, kategori, marka, görsel bağlantıları, açıklama. Aynı ana stok kodunu taşıyan satırlar tek ürünün renk ve beden seçenekleri olarak birleşir.",
          "Görseller dosyadaki bağlantılardan içeri alınır; bu yüzden eski sitenizi görseller indirilene kadar açık tutun. Yüklemeden sonra ürün listesindeki doluluk göstergesi eksik bilgisi olan ürünleri ayırır."],
       l=["Bir dosyada en çok 5.000 satır","Seçenekler ana stok koduyla birleşir","Görseller bağlantıdan alınır"]),
      adres, YON, ORTAK_ADIM],
     sss=sss_ek + [("Müşteri ve sipariş geçmişim taşınır mı?","Ürünler araçla aktarılır. Eski müşteri ve sipariş kayıtlarınızın dosyasını kurulum görüşmesinde birlikte değerlendiririz; şifreler hiçbir altyapıdan taşınamaz, müşteriler yeni sitede şifre yeniler."),
                   ("Geçiş ücretli mi?","Ürün aktarma araçları ve yönlendirme ekranı pakete dahildir; kurulum sırasında yardımcı oluruz.")],
     ilgili=[("e-ticaret-altyapi-gecisi.html","Altyapı geçişi","Tüm aktarma yolları"),("bilgi-xml-ile-urun-aktarma.html","XML ile ürün aktarma","Adım adım rehber"),("bilgi-alan-adi.html","Alan adı bağlama","Adresiniz aynı kalır"),("urun-yonetimi.html","Ürün yönetimi","Aktarılan ürünleri düzenleyin")])

GC = [
gecis("shopify-dan-gecis.html", "Shopify", "Shopify'dan geçiş",
 "Shopify'dan Türk Altyapısına Geçiş: Ürün, Görsel ve Adres Taşıma | OnlineKaydet",
 "Shopify ürün CSV'nizi olduğu gibi yükleyin: Handle sütunu ana stok kodu olur, varyant satırları tek üründe birleşir. /products/ ve /collections/ adreslerinizi yönlendirin, TL ve Türk ödeme altyapısına geçin.",
 "Shopify'dan, ürünleriniz ve adresleriniz yerinde kalarak geçin",
 "Shopify'ın ürün CSV dosyası OnlineKaydet'e doğrudan yüklenir. Varyant satırları tek ürünün seçenekleri olur; eski ürün adreslerinizi yeni sayfalara yönlendirirsiniz.",
 dict(h="Shopify'dan ürünleri dışa aktarmak",
  p=["Shopify yönetim panelinde <b>Ürünler</b> sayfasındaki <b>Dışa aktar</b> düğmesi bütün ürünleri CSV olarak indirir. \"Plain CSV file\" seçeneğini seçin; dosya Excel'de de açılır.",
     "Shopify dosyasında aynı ürünün her varyantı ayrı satırdır ve hepsi aynı <b>Handle</b> değerini taşır. Yükleme sırasında Handle sütununu <b>ana stok kodu</b> ile eşleştirin; satırlar tek ürünün seçenekleri olarak birleşir. Variant SKU stok koduna, Variant Barcode barkoda, Variant Price fiyata, Image Src görsele gider."],
  l=["Ürünler › Dışa aktar › Plain CSV","Handle → ana stok kodu","Variant SKU, Barcode, Price, Image Src"]),
 dict(h="Shopify adres yapısı",
  p=["Shopify'da ürün adresleri <b>/products/urun-adi</b>, koleksiyon adresleri <b>/collections/koleksiyon-adi</b> biçimindedir. Ürün listenizdeki Handle değerleri bu adreslerin son parçasıdır; yönlendirme listesini hazırlarken Handle sütunu işinizi kolaylaştırır."]),
 [("Shopify'daki uygulamalarım ne olacak?","Shopify uygulamalarının çoğunun karşılığı panelde hazır gelir: kampanya ve kupon, sepet hatırlatma, popup, yorum, pazaryeri bağlantıları. Kullandığınız uygulamaları görüşmede birlikte eşleştiririz.")],
 ("Handle eşleşir","Varyant satırları tek üründe birleşir")),

gecis("woocommerce-ten-gecis.html", "WooCommerce", "WooCommerce'ten geçiş",
 "WooCommerce'ten Geçiş: Eklentisiz, Bakımsız E-ticaret | OnlineKaydet",
 "WooCommerce ürün dışa aktarıcısıyla aldığınız CSV'yi yükleyin; varyasyonlar üst ürün koduyla birleşir. Eklenti güncellemesi, sunucu ve güvenlik yamasıyla uğraşmayın; adreslerinizi yönlendirerek geçin.",
 "WooCommerce'ten eklenti ve sunucu derdi olmadan geçin",
 "WooCommerce'in kendi ürün dışa aktarıcısıyla aldığınız CSV dosyası OnlineKaydet'e yüklenir. Varyasyonlar üst ürünün altında birleşir; sunucu, eklenti güncellemesi ve güvenlik yaması artık sizin işiniz olmaz.",
 dict(h="WooCommerce'ten ürünleri dışa aktarmak",
  p=["WordPress yönetim panelinde <b>Ürünler › Tüm ürünler</b> sayfasının üstündeki <b>Dışa aktar</b> düğmesi WooCommerce'in kendi CSV dışa aktarıcısını açar. Bütün sütunları ve bütün ürün türlerini seçip dosyayı indirin; varyasyonlar da dahil edilir.",
     "Dosyada varyasyon satırlarının <b>Üst</b> (Parent) sütununda ana ürünün kodu yazar. Yüklerken bu sütunu ana stok kodu ile eşleştirin; varyasyonlar tek ürünün seçenekleri olur. Görsel sütunundaki birden fazla bağlantı ürünün görsel galerisine alınır."],
  l=["Ürünler › Dışa aktar (yerleşik CSV)","Üst (Parent) → ana stok kodu","Görsel bağlantıları galeriye"]),
 dict(h="WooCommerce adres yapısı",
  p=["WooCommerce'te ürün adresleri kalıcı bağlantı ayarına göre genellikle <b>/urun/urun-adi/</b> ya da <b>/product/urun-adi/</b>, kategoriler <b>/urun-kategori/kategori-adi/</b> biçimindedir. Yoast gibi bir SEO eklentisi kullandıysanız ürettiği site haritası (product-sitemap.xml) bütün ürün adreslerinizi tek listede verir."]),
 [("WordPress blog yazılarım ne olacak?","Blog yazılarınızı sitenizin blog bölümüne taşıyabilir, eski adreslerini yeni yazılara yönlendirebilirsiniz. Yazı sayınızı görüşmede konuşalım.")],
 ("Parent eşleşir","Varyasyonlar üst ürünün altında")),

gecis("opencart-tan-gecis.html", "OpenCart", "OpenCart'tan geçiş",
 "OpenCart'tan Hazır Altyapıya Geçiş: Ürün Aktarma ve Yönlendirme | OnlineKaydet",
 "OpenCart'ta yerleşik toplu dışa aktarma yoktur; ürünlerinizi dışa aktarma eklentisi ya da ürün XML beslemesiyle alın. Excel veya XML'i yükleyin, route=product adreslerini yönlendirin.",
 "OpenCart'tan, modül ve sürüm derdini geride bırakarak geçin",
 "OpenCart'ın kendi panelinde ürünleri toplu dışa aktaran bir düğme yoktur. Ürünlerinizi bir dışa aktarma eklentisiyle Excel'e ya da bir XML beslemesine alırsınız; ikisi de OpenCart'tan OnlineKaydet'e yüklenir.",
 dict(h="OpenCart'tan ürünleri almak",
  p=["En yaygın yol bir dışa aktarma eklentisidir: ürünleri, seçenekleri ve görsel yollarını Excel dosyasına yazar. Sitenizde pazaryeri ya da Google için kurulmuş bir ürün XML beslemesi varsa o da kullanılır: XML adresini panelin XML aktarma ekranına yapıştırırsınız, alanlar otomatik bulunur.",
     "OpenCart görselleri genellikle <b>/image/catalog/</b> klasöründedir. Excel'deki görsel sütunu tam adres değil yalnız klasör yolu içeriyorsa başına sitenizin adresini ekleyin; görseller ancak tam bağlantıdan içeri alınır."],
  l=["Dışa aktarma eklentisiyle Excel","Ya da ürün XML beslemesi","Görsel yollarını tam adrese çevirin"]),
 dict(h="OpenCart adres yapısı",
  p=["SEO adresleri kapalı OpenCart sitelerinde ürün adresleri <b>index.php?route=product/product&amp;product_id=42</b> biçimindedir; açık sitelerde ürünün SEO adı kullanılır. İki durumda da eski adresi yönlendirme ekranına yazıp yeni ürün sayfasına bağlarsınız."]),
 [("OpenCart'taki seçenekli ürünler aktarılır mı?","Eklentinin dışa aktardığı seçenek satırları ana stok koduyla birleşir. Seçenek yapınızı görüşmede birlikte kontrol ederiz.")],
 ("Excel ya da XML","Eklenti dosyası ya da ürün beslemesi")),

gecis("prestashop-tan-gecis.html", "PrestaShop", "PrestaShop'tan geçiş",
 "PrestaShop'tan Geçiş: Ürün CSV, Kombinasyonlar ve Adres Yönlendirme | OnlineKaydet",
 "PrestaShop Katalog › Ürünler sayfasından ürünleri CSV olarak alın, OnlineKaydet'e yükleyin. Kombinasyonlar, görseller ve kategori adresleri için yapılacaklar adım adım.",
 "PrestaShop'tan, sunucu ve modül bakımı olmadan geçin",
 "PrestaShop ürün listesini CSV olarak verir; dosya OnlineKaydet'e yüklenir. Kombinasyonlu ürünler için ek bir adım gerekir, aşağıda anlatıyoruz.",
 dict(h="PrestaShop'tan ürünleri dışa aktarmak",
  p=["PrestaShop yönetim panelinde <b>Katalog › Ürünler</b> sayfasındaki dışa aktarma düğmesi ürün listesini CSV olarak indirir. Bu dosya ürün adı, referans (stok kodu), fiyat, miktar ve kategoriyi içerir.",
     "Renk ve beden gibi <b>kombinasyonlar</b> ve tam açıklama standart liste dışa aktarımında her sürümde gelmeyebilir. Bu durumda kombinasyonları içeren bir dışa aktarma modülü ya da sitenizdeki ürün XML beslemesi kullanılır. Kombinasyon satırlarındaki üst ürün referansını ana stok kodu ile eşleştirin."],
  l=["Katalog › Ürünler › Dışa aktar","Referans → stok kodu","Kombinasyonlar için modül ya da XML"]),
 dict(h="PrestaShop adres yapısı",
  p=["PrestaShop'ta dostu adresler açıksa ürün adresleri genellikle <b>/kategori/42-urun-adi.html</b>, kategoriler <b>/3-kategori-adi</b> biçimindedir; başlardaki sayı ürün ya da kategori numarasıdır. Bu numaralar yönlendirme listesinde eski adresi yeni ürünle eşleştirmenin en kolay yoludur."]),
 [("PrestaShop modüllerimin karşılığı var mı?","Kampanya, kupon, sepet hatırlatma, ürün yorumları ve pazaryeri bağlantıları panelde hazırdır. Kullandığınız modülleri görüşmede birlikte eşleştiririz.")],
 ("CSV ya da XML","Kombinasyonlar için modül ya da besleme")),
]

TR = dict(dosya="turk-e-ticaret-altyapilarindan-gecis.html", kisa="IdeaSoft, ikas, Ticimax ve diğerleri",
 title="IdeaSoft, ikas, Ticimax, T-Soft, QukaSoft, SoftTR'den Geçiş | OnlineKaydet",
 desc="Türk e-ticaret altyapılarından OnlineKaydet'e geçiş: ürün Excel'i ya da ürün XML adresiyle aktarım, alan adı ve adres yönlendirme, pazaryeri hesaplarını yeniden bağlama. İlk 6 ay ücretsiz.",
 h1="IdeaSoft, ikas, Ticimax ve diğer altyapılardan geçiş",
 giris="Türk e-ticaret altyapılarının hemen hepsi ürünlerinizi Excel dosyası ya da ürün XML adresi olarak verir. İkisi de OnlineKaydet'e yüklenir; XML adresini bağlarsanız geçiş tamamlanana kadar fiyat ve stok güncel kalır.",
 ozet=[("Excel ya da XML","İki yolla da aktarılır"),("XML canlı kalır","Geçiş bitene kadar fiyat ve stok güncellenir"),("Pazaryerleri","Trendyol, Hepsiburada, N11 yeniden bağlanır"),("Yönlendirme","Eski adresler yeni sayfalara")],
 bloklar=[
  dict(h="Önce: hangi dosyayı isteyeceksiniz",
   p=["Altyapınızın panelinde ürün dışa aktarma (Excel) ya da ürün XML adresi seçeneğini arayın; bu seçenekler çoğunlukla ürünler, entegrasyonlar ya da pazaryeri ayarları altında bulunur. Bulamazsanız altyapınızın destek ekibinden \"tüm ürünlerin seçenekleri ve görsel bağlantılarıyla Excel çıktısı\" ya da \"ürün XML adresi\" isteyin.",
      "XML adresi varsa onu tercih edin: panelin XML aktarma ekranına yapıştırdığınızda alanlar otomatik bulunur ve istediğiniz aralıkla (6, 12 ya da 24 saatte bir) yeniden okunur. Eski sitenizde yaptığınız fiyat ve stok değişiklikleri geçiş süresince yeni sitenize de yansır."],
   l=["Ürün Excel'i: seçenekler ve görsel bağlantılarıyla","Ya da ürün XML adresi","XML'de otomatik güncelleme: 6, 12 ya da 24 saatte bir"]),
  dict(h="IdeaSoft ve ikas",
   p=["IdeaSoft ve ikas mağazaları genellikle hem Excel ürün çıktısı hem de pazaryeri ve Google için ürün beslemesi kullanır. Google Alışveriş için kurduğunuz bir ürün beslemesi varsa bu adres doğrudan XML aktarma ekranına yapıştırılabilir; ürün adı, fiyat, stok, barkod ve görsel alanları beslemede zaten bulunur."]),
  dict(h="Ticimax ve T-Soft",
   p=["Ticimax ve T-Soft kullanan mağazalar çoğunlukla çok sayıda ürün ve seçenekle çalışır. Bu durumda XML ile aktarım Excel'den daha güvenlidir: 5.000 satırı aşan kataloglar Excel'de birkaç dosyaya bölünmek zorundadır, XML'de bu sınır yoktur. Seçenekli ürünlerde XML'deki ana ürün kodu alanını ana stok kodu ile eşleştirin."]),
  dict(h="QukaSoft ve SoftTR",
   p=["QukaSoft ve SoftTR sitelerinde de ürün listesi Excel ya da XML olarak alınır. Dosyayı aldıktan sonra ilk yüklemeyi küçük bir kategoriyle deneyin; sütun eşleştirmesini doğruladıktan sonra bütün kataloğu yükleyin."]),
  dict(h="Pazaryeri hesaplarınız",
   p=["Trendyol, Hepsiburada ve N11 satıcı hesaplarınız size aittir; altyapı değiştirince silinmez. Eski altyapıdaki bağlantıyı kapatıp aynı hesabın API bilgilerini OnlineKaydet'e girersiniz. Ürünleri barkodla eşleştirdiğiniz için pazaryerindeki ürün ilanlarınız ve yorumlarınız yerinde kalır. Ayrıntılar <a href=\"/pazaryeri-entegrasyonu.html\">pazaryeri entegrasyonu</a> sayfasında."]),
  YON, ORTAK_ADIM,
 ],
 sss=[("Sözleşmem bitmeden geçebilir miyim?","Evet. Yeni sitenizi alan adını bağlamadan kurup önizleyebilirsiniz; alan adını eski sözleşmeniz bittiğinde yönlendirirsiniz."),
      ("Alan adım eski altyapıda kayıtlı, ne olacak?","Alan adınızın yönetim bilgisi size aittir. DNS kaydını değiştirmeniz yeterlidir; gerekirse alan adı transferinde yardımcı oluruz."),
      ("Müşteri ve sipariş geçmişim taşınır mı?","Ürünler araçla aktarılır. Eski müşteri ve sipariş kayıtlarınızın dosyasını kurulum görüşmesinde birlikte değerlendiririz; şifreler taşınamaz, müşteriler yeni sitede şifre yeniler.")],
 ilgili=[("e-ticaret-altyapi-gecisi.html","Altyapı geçişi","Tüm aktarma yolları"),("bilgi-xml-ile-urun-aktarma.html","XML ile ürün aktarma","Adım adım rehber"),("pazaryeri-entegrasyonu.html","Pazaryeri entegrasyonu","Hesaplarınızı yeniden bağlayın"),("bilgi-alan-adi.html","Alan adı bağlama","Adresiniz aynı kalır")])

GECIS = GC + [TR]


def duzelt(dosya, gecis_mi):
    p = KOK / dosya
    s = p.read_text(encoding="utf-8")
    s = (s.replace("7 gün ücretsiz deneyin", "6 ay ücretsiz başlayın").replace("7 gün ücretsiz.", "İlk 6 ay ücretsiz.")
          .replace("7 gün ücretsiz", "6 ay ücretsiz"))
    if gecis_mi:
        s = s.replace('<a href="/e-ticaret.html">E-ticaret</a> / ', '<a href="/e-ticaret-altyapi-gecisi.html">Sitenizi taşıyın</a> / ', 1)
        s = s.replace('"name": "E-ticaret", "item": "https://onlinekaydet.com/e-ticaret.html"',
                      '"name": "Sitenizi taşıyın", "item": "https://onlinekaydet.com/e-ticaret-altyapi-gecisi.html"', 1)
    p.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    for d in OZ:
        G.sayfa(d); duzelt(d["dosya"], False); print(d["dosya"])
    for d in GECIS:
        G.sayfa(d); duzelt(d["dosya"], True); print(d["dosya"])
