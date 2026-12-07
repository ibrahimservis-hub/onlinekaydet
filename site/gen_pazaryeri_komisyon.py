# -*- coding: utf-8 -*-
"""Pazaryeri komisyon sayfaları (Trendyol, Hepsiburada, n11, Çiçeksepeti, Etsy).
Oranlar, kaynakların yayımladığı rehber aralıklardır; resmi oran satıcı panelindedir. Tarih ve kaynak her sayfada yazılır."""
import html, pathlib
import gen_eticaret_ozellik as G

E = html.escape
TARIH = "Aralık 2026"

JS = """<script>(function(){var q=function(i){return document.getElementById(i)};var f=function(n){return n.toLocaleString('tr-TR',{minimumFractionDigits:2,maximumFractionDigits:2})};
function v(i){var x=parseFloat(String(q(i).value).replace(',','.'));return isNaN(x)?0:x}
function h(){var s=v('km_s'),o=v('km_o')/100,sb=v('km_b'),kg=v('km_k'),mal=v('km_m'),kdv=q('km_e').checked?1.2:1;
var kom=s*o*kdv,st=s/1.2*0.01,kal=s-kom-sb-kg-mal-st;
q('km_r1').textContent=f(kom)+' ₺';q('km_r2').textContent=f(st)+' ₺';q('km_r3').textContent=f(s-kom-sb-kg-st)+' ₺';
q('km_r4').textContent=f(kal)+' ₺';q('km_r5').textContent=(s>0?f(kal/s*100):'0,00')+' %';q('km_rk').className=kal<0?'z':'k'}
['km_s','km_o','km_b','km_k','km_m','km_e'].forEach(function(i){q(i).addEventListener('input',h);q(i).addEventListener('change',h)});h()})();</script>"""

def tbl(h, satirlar, kaynak, not_=""):
    r = "".join("<tr><td>%s</td><td>%s</td></tr>" % (E(a), E(b)) for a, b in satirlar)
    return ('<h2>%s</h2><p>%s</p><div style="overflow-x:auto"><table class="km-t"><thead><tr><th>Kategori</th><th>Oran</th></tr></thead><tbody>%s</tbody></table></div>'
            '<p class="km-n">%s</p>') % (h, not_, r, kaynak)

def hesap(ad, oran, kdv_ek, sabit):
    return ('<h2>%s için net kalan tutarı hesaplayın</h2><p>Kendi kategorinizin oranını panelinizden bakıp yazın. Hesap yol göstericidir; ürün KDV mahsubunu ve reklam giderini içermez.</p>'
            '<div class="km-c">'
            '<div><label for="km_s">Satış fiyatı, KDV dahil (₺)</label><input id="km_s" inputmode="decimal" value="1000"></div>'
            '<div><label for="km_o">Komisyon oranı (%%)</label><input id="km_o" inputmode="decimal" value="%s"></div>'
            '<div><label for="km_b">Sabit hizmet bedeli (₺)</label><input id="km_b" inputmode="decimal" value="%s"></div>'
            '<div><label for="km_k">Kargo (₺)</label><input id="km_k" inputmode="decimal" value="0"></div>'
            '<div><label for="km_m">Ürün maliyeti, KDV dahil (₺)</label><input id="km_m" inputmode="decimal" value="0"></div>'
            '<div><label for="km_e">Oran KDV dahil fiyata uygulanıp üstüne KDV ekleniyorsa işaretleyin</label><input id="km_e" type="checkbox" style="width:auto"%s></div></div>'
            '<div class="km-s"><div><b id="km_r1">0</b><span>Komisyon (KDV dahil)</span></div><div><b id="km_r2">0</b><span>%%1 e-ticaret stopajı (peşin vergi)</span></div>'
            '<div><b id="km_r3">0</b><span>Hakediş, ürün maliyeti düşülmeden</span></div><div id="km_rk" class="k"><b id="km_r4">0</b><span>Kalan tutar</span></div>'
            '<div><b id="km_r5">0</b><span>Satışa oranı</span></div></div>'
            '<p class="km-n">Stopaj kesilen tutar kaybolmaz; yıllık gelir veya kurumlar vergisinden mahsup edilir. Burada nakit akışını görmeniz için hakedişten düşülmüştür.</p>%s') % (
            E(ad), oran, sabit, " checked" if kdv_ek else "", JS)

STOPAJ = dict(h="Komisyonun dışında kesilenler",
  p=["Pazaryerinden hesabınıza giren para, satış fiyatından çok daha azdır. Komisyon tek kalem değildir: sabit hizmet bedeli, kargo, reklam ve kampanya katkısı eklenir. Fiyatı belirlerken hepsini birlikte düşünün.",
     "1 Ocak 2025'ten beri pazaryerleri satıcıya yaptıkları ödemeden <b>%1 e-ticaret stopajı</b> keser (KDV hariç satış tutarı üzerinden). Bu tutar satıcının nihai vergisi değildir; yıllık gelir veya kurumlar vergisi beyannamesinde mahsup edilir. Kesinti pazaryeri tarafından otomatik yapılır; satıcının ayrıca işlem yapması gerekmez."],
  l=["Komisyon: kategoriye ve satıcı seviyesine göre değişir","Sabit hizmet bedeli ve kargo: gönderi başına","%1 stopaj: ödemeden kesilir, vergiden mahsup edilir","Reklam, kampanya ve iade: ayrı kalemlerdir"])

def panel(ad, uygun):
    return dict(h="Fiyatı panelde kanal bazında girin",
      p=["Komisyonu bilip satış fiyatını bir kez hesapladıktan sonra ürün kartındaki <b>Satış kanalları</b> sekmesine %s için ayrı fiyat yazabilirsiniz. Stok bütün kanallarda ortaktır; sitenizde sattığınız ürün stoktan düşer." % E(ad),
         "Sipariş listesinin üstündeki net kâr, pazaryeri komisyonu ve kargo düşüldükten sonra kalan tutarı gösterir. Hangi kanalda gerçekten kazandığınızı ayrı bir tabloya ihtiyaç duymadan görürsünüz." + uygun],
      l=["Her kanal için ayrı fiyat, ortak stok","Net kâr: komisyon ve kargo düşülmüş","Düşük kârlı ürünler için hazır süzgeç"])

ILG = lambda ek: ek + [("komisyon-hesaplama.html","Komisyon hesaplama","Trendyol, Hepsiburada ve n11 için net kâr hesabı"),
                      ("pazaryeri-entegrasyonu.html","Pazaryeri entegrasyonu","Ürün, sipariş ve stok tek panelde"),
                      ("siparis-yonetimi.html","Sipariş yönetimi","Tek listede sipariş, kargo ve fatura"),
                      ("urun-yonetimi.html","Ürün yönetimi","Kanal bazında fiyat ve ortak stok")]

SAY = []
def ekle(dosya, ad, kisa, _x, h1, giris, blok1, oz, ozet, panel_not, ilg_ek, _y):
    ek_sss = []
    SAY.append(dict(dosya=dosya, kisa=kisa,
      title="%s Komisyon Oranları (2026) ve Net Kâr Hesabı | OnlineKaydet" % ad,
      desc="%s komisyon oranları, hizmet bedeli ve stopaj kesintisi, kaynak ve tarihiyle. Kendi oranınızı girip net kalan tutarı hesaplayın." % ad,
      h1=h1, giris=giris, ozet=ozet,
      bloklar=[dict(html=blok1), STOPAJ, dict(html=oz), panel(ad, panel_not)],
      sss=ek_sss + [("Komisyon oranı KDV dahil mi?","Pazaryerine göre değişir; her platform oranı bazen KDV dahil, bazen KDV hariç yayımlar. Sayfadaki not ve kendi panelinizdeki satır, hangisinin geçerli olduğunu gösterir. Hesaplama aracında \"komisyona ayrıca KDV eklenir\" kutusunu buna göre işaretleyin."),
                     ("Bu oranlar kesin mi?","Hayır. Kaynakların yayımladığı rehber aralıklardır ve kaynaklar arasında farklar vardır. Bağlayıcı oran satıcı panelinizdeki komisyon tablosudur; fiyatlamadan önce oradan doğrulayın.")],
      ilgili=ILG(ilg_ek)))

# ---------------- TRENDYOL
ekle("trendyol-komisyon-oranlari.html", "Trendyol", "Trendyol komisyon", None,
 "Trendyol komisyon oranları ve net kâr hesabı",
 "Trendyol kategoriye göre komisyon keser; her gönderiye platform hizmet bedeli ve kargo eklenir. Rehber aralıkları ve hesabı aşağıda bulursunuz.",
 tbl("Kategoriye göre rehber aralıklar", [("Cep telefonu","%5 – %6"),("Bilgisayar ve tablet","%7 – %10"),("Televizyon","%7 – %8"),("Beyaz eşya","%9 – %11"),("Süpermarket ve gıda","%10 – %15"),("Kitap ve kırtasiye","%12 – %15"),("Küçük ev aletleri","%14 – %18"),("Spor ve outdoor","%14 – %20"),("Kozmetik ve kişisel bakım","%17 – %20"),("Mobilya, ev tekstili, züccaciye","%20 – %22"),("Oyuncak","%20 – %22"),("Giyim, ayakkabı, çanta","%21,50 – %22,50"),("Takı ve bijuteri","%22 – %23")],
     "Kaynak: Paraşüt, Trendyol mağaza komisyon oranları rehberi (5 Kasım 2026 tarihli sayfa); ek karşılaştırma için Ticimax pazaryeri komisyon yazısı. Kaynaklar arasında fark vardır: aynı kategori için bir kaynak daha geniş aralık verir. Bu oranlar KDV hariç satış fiyatı üzerinden anlatılır, ayrıca %20 KDV eklenir.",
     "Bağlayıcı olan, Trendyol satıcı panelindeki kategori komisyon tablosudur. Seviye 4 ve 5 satıcılar bazı marka ve kategorilerde daha düşük oran alabilir."),
 hesap("Trendyol", "15", False, "13,19"),
 [("Sabit hizmet bedeli","Gönderi başına 10,99 TL + KDV (13,19 TL)"),("Stopaj","%1"),("Oranın dayanağı","Kategori ve satıcı seviyesi")],
 "Trendyol'da satılan ürün siparişi aynı listeye düşer ve stok ortak kalır.",
 [], "")
# ---------------- HEPSIBURADA
ekle("hepsiburada-komisyon-oranlari.html", "Hepsiburada", "Hepsiburada komisyon", None,
 "Hepsiburada komisyon oranları ve net kâr hesabı",
 "Hepsiburada komisyonu KDV dahil satış fiyatı üzerinden keser ve komisyon tutarına ayrıca KDV ekler. Kategori aralıkları ve hesap aşağıda.",
 tbl("Kategoriye göre rehber aralıklar (Ocak 2026 tablosu)", [("Altın","%6"),("Cep telefonu","%6 – %7"),("Televizyon","%6,78"),("Bilgisayar ve ürünleri","%7 – %17"),("Beyaz eşya","%8,50 – %12"),("Küçük ev aletleri","%11 – %18"),("Anne ve bebek","%11 – %18"),("Spor aletleri","%13"),("Süpermarket, temel tüketim","%15 – %17"),("Giyim, çanta, aksesuar","%18"),("Ayakkabı","%19,49"),("Mobilya","%18 – %22"),("Cep telefonu aksesuarları","%15 – %25")],
     "Kaynak: Ticimax pazaryeri komisyon oranları (20 Nisan 2026) ve Paraşüt Hepsiburada komisyon rehberi (29 Haziran 2026, tablo Ocak 2026). Kaynaklar bazı satırlarda ayrışır (örneğin parfüm %15,25 ya da %17). Alt kategoriye göre oran birkaç puan değişir.",
     "Komisyon KDV dahil satış fiyatı üzerinden hesaplanır ve komisyon tutarına KDV eklenir. Her gönderi için kategoriden bağımsız sabit bir hizmet ve işlem bedeli de alınır; tutarı Hepsiburada panelinde görünür."),
 hesap("Hepsiburada", "18", True, "0"),
 [("Sabit işlem bedeli","Gönderi başına, tutar panelde"),("Kadın girişimci","Şartlı %50 komisyon indirimi"),("Stopaj","%1")],
 "Hepsiburada'da ürün, sipariş ve stok bağlantısı vardır.",
 [], "")
# ---------------- N11
ekle("n11-komisyon-oranlari.html", "n11", "n11 komisyon", None,
 "n11 komisyon oranları ve net kâr hesabı",
 "n11 kategori komisyonuna pazarlama ve pazaryeri hizmet bedelini ekler. Güncel rehber aralıklar ve hesap aşağıda.",
 tbl("Kategoriye göre rehber aralıklar", [("Yatırımlık altın ve gümüş","%5"),("Bilgisayar","%5,5 – %8"),("Otomotiv ve motosiklet","%0 – %12"),("Spor ve outdoor","%12 – %15"),("Kozmetik ve kişisel bakım","%15"),("Ayakkabı ve çanta","%15 – %18"),("Giyim","%20"),("Çocuk giyim ve aksesuar","%20 – %20,34")],
     "Kaynak: Paraşüt n11 komisyon rehberi (9 Mart 2026 tarihli sayfa, oranlar KDV dahil) ve Ticimax pazaryeri komisyon oranları (20 Nisan 2026). Sayfaların bir kısmı eski tablolardan oluşur; kaynaklar ayakkabı ve çantada %15 ile %18 arasında ayrışır.",
     "Bağlayıcı oran n11 Mağaza Destek Merkezi'ndeki komisyon oranları ekranındadır."),
 hesap("n11", "15", False, "0"),
 [("Pazarlama hizmet bedeli","%1 + KDV"),("Pazaryeri hizmet bedeli","%0,67 + KDV"),("Hakediş","Tabloda 24 iş günü; kaynak 15 gün de diyor, panelden bakın")],
 "n11 için ürün, sipariş ve stok bağlantısı vardır.",
 [], "")
# ---------------- CICEKSEPETI
ekle("ciceksepeti-komisyon-oranlari.html", "Çiçeksepeti", "Çiçeksepeti komisyon", None,
 "Çiçeksepeti komisyon oranları ve net kâr hesabı",
 "Çiçeksepeti çiçek ve hediyede yüksek, elektronikte düşük komisyon uygular. Kategori aralıkları ve hesap aşağıda.",
 tbl("Kategoriye göre rehber aralıklar", [("Yenilebilir çiçek, tasarım çiçek","%30"),("Takı, saat ve aksesuar","%4 – %20"),("Elektronik","%5 – %26"),("Süpermarket","%10 – %25"),("Parfüm ve kişisel bakım","%13 – %18"),("Petshop","%14 – %25"),("Anne ve çocuk","%15 – %25"),("Ev yaşam","%17 – %21"),("Moda","%20"),("Oyuncak","%10 – %25")],
     "Kaynak: Ticimax Çiçeksepeti komisyon oranları (30 Ekim 2025 güncellemesi) ve Ideasoft Çiçeksepeti komisyon rehberi (27 Ocak 2026). Kaynaklar genel aralığı %5 – %30 verir; KDV dahil mi hariç mi olduğu kaynaklarda belirtilmez, sözleşmenize bakın.",
     "Çiçeksepeti oranları satıcı sözleşmesinde yazar ve yıl içinde güncellenebilir."),
 hesap("Çiçeksepeti", "20", False, "0"),
 [("Çiçek ve tasarım","%30"),("Genel aralık","%5 – %30"),("Stopaj","%1")],
 "Çiçeksepeti için ürün, sipariş ve stok bağlantısı vardır.",
 [], "")
# ---------------- ETSY
etsy_tbl = ('<h2>Türkiye’den satan Etsy mağazasının ücretleri</h2><p>Etsy tek bir komisyon değil, dört ayrı kalem keser. Türkiye hesabında ödeme işleme ve düzenleyici ücret diğer ülkelerden yüksektir.</p>'
 '<div style="overflow-x:auto"><table class="km-t"><thead><tr><th>Ücret</th><th>Oran</th></tr></thead><tbody>'
 '<tr><td>Listeleme ücreti (ürün başına, 4 ay veya satılana kadar)</td><td>0,20 USD</td></tr>'
 '<tr><td>İşlem ücreti (ürün, kargo ve hediye paketi dahil toplam)</td><td>%6,5</td></tr>'
 '<tr><td>Ödeme işleme (sipariş başına)</td><td>%6,5 + 14 TL</td></tr>'
 '<tr><td>Düzenleyici işletme ücreti</td><td>%2,27</td></tr>'
 '<tr><td>Para birimi dönüşümü (TRY dışında satışta)</td><td>%2,5</td></tr>'
 '<tr><td>Offsite Ads (yalnız Etsy dışı reklamdan gelen satışta)</td><td>%15 veya %12</td></tr>'
 '</tbody></table></div><p class="km-n">Kaynak: GlobalFeeCalculator Etsy Türkiye ücret sayfası (Mayıs 2026 güncellemesi, Etsy’nin resmi Türkiye sayfasına göre doğrulandığını belirtir). Sayfa kendi içinde tutarsızdır: ödeme işlemede %6,5 + 14 TL ile %6,5 + 3 TL, listelemede 0,20 USD ile 6,5 TL birlikte geçer. Offsite Ads, yıllık 10.000 USD\'ye kadar satışta isteğe bağlı %15, üstünde zorunlu %12\'dir. Kesin tutar için etsy.com/sell sayfasına bakın.</p>')
etsy_hesap = ('<h2>Etsy ücretlerini hesaplayın</h2><p>Toplam ücret kargo dahil sipariş tutarı üzerinden hesaplanır. Aşağıya satış fiyatı ve kargoyu yazın; Offsite Ads dahil edilmez.</p>'
 '<div class="km-c"><div><label for="e_s">Ürün fiyatı (₺)</label><input id="e_s" inputmode="decimal" value="1000"></div>'
 '<div><label for="e_k">Kargo (₺)</label><input id="e_k" inputmode="decimal" value="150"></div>'
 '<div><label for="e_u">USD kuru (₺)</label><input id="e_u" inputmode="decimal" value="42"></div>'
 '<div><label for="e_m">Ürün maliyeti (₺)</label><input id="e_m" inputmode="decimal" value="0"></div></div>'
 '<div class="km-s"><div><b id="e_r1">0</b><span>Toplam Etsy ücreti</span></div><div><b id="e_r2">0</b><span>Ücretin sipariş tutarına oranı</span></div><div id="e_rk" class="k"><b id="e_r3">0</b><span>Kalan tutar</span></div></div>'
 '<p class="km-n">Hesap: listeleme 0,20 USD + toplamın %6,5 işlem + %6,5 ödeme işleme + 14 TL + %2,27 düzenleyici ücret. Kur alanına güncel kuru kendiniz yazın.</p>'
 '<script>(function(){var q=function(i){return document.getElementById(i)};var f=function(n){return n.toLocaleString("tr-TR",{minimumFractionDigits:2,maximumFractionDigits:2})};'
 'function v(i){var x=parseFloat(String(q(i).value).replace(",","."));return isNaN(x)?0:x}'
 'function h(){var t=v("e_s")+v("e_k"),u=v("e_u"),fee=0.2*u+t*0.065+t*0.065+14+t*0.0227,kal=v("e_s")+v("e_k")-fee-v("e_m");'
 'q("e_r1").textContent=f(fee)+" ₺";q("e_r2").textContent=(t>0?f(fee/t*100):"0,00")+" %";q("e_r3").textContent=f(kal)+" ₺";q("e_rk").className=kal<0?"z":"k"}'
 '["e_s","e_k","e_u","e_m"].forEach(function(i){q(i).addEventListener("input",h)});h()})();</script>')
SAY.append(dict(dosya="etsy-komisyon-oranlari.html", kisa="Etsy komisyon",
 title="Etsy Komisyon ve Ücretleri Türkiye (2026) ve Hesaplama | OnlineKaydet",
 desc="Türkiye'den Etsy'de satış: listeleme, işlem, ödeme işleme, düzenleyici ücret ve Offsite Ads, kaynak ve tarihiyle. Net kalan tutarı hesaplayın.",
 h1="Etsy komisyon ve ücretleri, Türkiye hesabı için",
 giris="Etsy tek komisyon almaz; listeleme, işlem, ödeme işleme ve düzenleyici ücret birlikte kesilir. Türkiye hesabı için kalemler ve hesap aşağıda.",
 ozet=[("İşlem ücreti","%6,5, kargo dahil toplam üzerinden"),("Ödeme işleme","%6,5 + 14 TL, sipariş başına"),("Düzenleyici ücret","%2,27"),("Offsite Ads","%15 veya %12, yalnız Etsy dışı reklamdan gelen satışta")],
 bloklar=[dict(html=etsy_tbl),
  dict(h="Fiyatı belirlerken neye dikkat edin?",
   p=["Ücretler ürün fiyatına değil, kargo dahil sipariş toplamına uygulanır. Kargoyu müşteriden ayrıca almak ücreti düşürmez; ücretsiz kargo verip fiyata eklemek de aynı sonucu doğurur.",
      "Etsy ücretlerinin büyük bölümü sabit kalem değil yüzdedir: toplam kesinti bu sayfadaki oranlarla siparişin yaklaşık yüzde on yedisi civarına çıkabilir (bir kaynak %17 – %18 hesaplıyor). Offsite Ads tetiklenirse üstüne %12 ya da %15 biner."],
   l=["Listeleme ücreti dolar üzerinden faturalanır","TRY dışında bir para biriminde satış yaparsanız %2,5 dönüşüm ücreti eklenir"]),
  dict(html=etsy_hesap),
  dict(h="Etsy'de satarken kendi sitenizi de açık tutun",
   p=["Etsy müşteriyi sizin değil kendi platformunun müşterisi olarak tutar. Kendi sitenizde sattığınız ürün için pazaryeri ücreti ödemezsiniz; yalnız ödeme kuruluşunun işlem komisyonu kesilir.",
      "OnlineKaydet ile kendi mağazanızı açıp ürünleri bir kez girersiniz; stok ve fiyat sitenizde ortaktır. Etsy’yi panelden bağlayabilirsiniz: siparişler 5 dakikada bir listeye düşer, stok ürün stok kodu (SKU) eşleşmesiyle Etsy ilanına gönderilir. Bunun için Etsy geliştirici hesabından uygulama anahtarı almanız ve dükkânınızı yetkilendirmeniz gerekir; bağlantıyı önce gerçek hesabınızla deneyin."]),
 ],
 sss=[("Etsy Türkiye'de kaç kesinti yapar?","Listeleme, işlem, ödeme işleme ve düzenleyici ücret birlikte kesilir. Kaynakların hesabına göre toplam, Offsite Ads hariç, siparişin yaklaşık %17 – %18'i kadardır; kesin tutar için Etsy'nin resmi sayfasına bakın."),
      ("Ödeme işleme ücreti %6,5 + 14 TL mi, +3 TL mi?","Kaynaklar farklı sabit tutarlar yazıyor: güncel bir kaynak 14 TL, eski bir kaynak 3 TL veriyor. Güncel olanı Etsy'nin Türkiye ücretler sayfasından ve kendi ödeme hesabınızdan doğrulayın."),
      ("Offsite Ads zorunlu mu?","Yıllık satışınız 10.000 USD'nin altındaysa isteğe bağlıdır ve %15'tir; üstünde zorunludur ve %12'dir. Yalnız Etsy dışındaki reklamdan gelen satışta kesilir."),
      ("Bu oranlar kesin mi?","Hayır. Kaynakların yayımladığı rehber değerlerdir ve kendi içlerinde farklar içerir. Fiyatlamadan önce Etsy satıcı panelinizden doğrulayın.")],
 ilgili=ILG([("e-ticaret-sitesi-kurmak.html","E-ticaret sitesi kurmak","Kendi mağazanızı açın, pazaryeri ücreti ödemeyin")])))


# ---------------- ÖZET SAYFA
def _satir(ad, href, aralik, ek):
    return '<tr><td><a href="/%s">%s</a></td><td>%s</td><td>%s</td></tr>' % (href, ad, aralik, ek)
hub_html = ('<h2>Pazaryerlerinin komisyonu bir bakışta</h2><p>Aralıklar kaynakların yayımladığı rehber değerlerdir; kategori, alt kategori ve satıcı seviyesine göre değişir. Her pazaryerinin sayfasında kategori tablosu, kaynak ve hesaplama aracı vardır.</p>'
 '<div style="overflow-x:auto"><table class="km-t"><thead><tr><th>Pazaryeri</th><th>Genel aralık</th><th>Ek kesinti</th></tr></thead><tbody>'
 + _satir("Trendyol","trendyol-komisyon-oranlari.html","%5 – %23 (kategoriye göre)","Gönderi başına 10,99 TL + KDV hizmet bedeli")
 + _satir("Hepsiburada","hepsiburada-komisyon-oranlari.html","%6 – %22","Sabit işlem bedeli; komisyona KDV eklenir")
 + _satir("n11","n11-komisyon-oranlari.html","%5 – %20","%1 pazarlama + %0,67 pazaryeri hizmet bedeli (+ KDV)")
 + _satir("Çiçeksepeti","ciceksepeti-komisyon-oranlari.html","%4 – %30","Sözleşmeye göre")
 + _satir("Etsy (Türkiye)","etsy-komisyon-oranlari.html","%6,5 işlem + %6,5 ödeme + %2,27 düzenleyici","Listeleme 0,20 USD, Offsite Ads %12 – %15")
 + '</tbody></table></div><p class="km-n">Hesap tarihi: ' + TARIH + '. Bağlayıcı oran her zaman satıcı panelinizdeki komisyon tablosudur.</p>')
SAY.append(dict(dosya="pazaryeri-komisyon-oranlari.html", kisa="Pazaryeri komisyon oranları",
 title="Pazaryeri Komisyon Oranları 2026: Trendyol, Hepsiburada, n11, Çiçeksepeti, Etsy | OnlineKaydet",
 desc="Trendyol, Hepsiburada, n11, Çiçeksepeti ve Etsy komisyon oranları, hizmet bedelleri ve %1 stopaj; kaynak ve tarihiyle tek sayfada.",
 h1="Pazaryeri komisyon oranları, tek sayfada",
 giris="Hangi pazaryeri ne kadar keser? Beş platformun kategori aralıklarını, ek kesintilerini ve %1 e-ticaret stopajını kaynak ve tarihiyle bulursunuz.",
 ozet=[("Trendyol","Hizmet bedeli gönderi başına 10,99 TL + KDV"),("Hepsiburada","KDV dahil fiyat üzerinden, komisyona KDV eklenir"),("n11","Pazarlama ve pazaryeri hizmet bedeli ayrıca"),("Etsy","Dört ayrı ücret kalemi, Türkiye hesabı için")],
 bloklar=[dict(html=hub_html), STOPAJ,
  dict(h="Hangi pazaryerinde satmaya değer?",
   p=["Düşük komisyon tek başına iyi pazaryeri demek değildir. Kategorinizdeki rekabet, kargo maliyeti, iade oranı ve reklam gideri kalan tutarı belirler. Aynı ürün bir pazaryerinde yüzde on iki komisyonla zarar ettirebilir, bir başkasında yüzde yirmiyle kâr bırakabilir.",
      "Kendi mağazanızda pazaryeri komisyonu yoktur; yalnız ödeme kuruluşunun işlem komisyonu kesilir. Pazaryeriyle kendi sitenizi birlikte yürütüp aynı stoktan satmak için OnlineKaydet panelindeki pazaryeri bağlantılarına bakın."],
   l=["Kategori komisyonunu panelden doğrulayın","Kargo, hizmet bedeli ve iadeyi fiyata katın","Kâr sizi taşımıyorsa o kanalda fiyatı ayrı belirleyin"])],
 sss=[("Komisyon oranları ne sıklıkla değişir?","Pazaryerleri oranları yılda birkaç kez güncelleyebilir; kampanya dönemleri ve satıcı seviyesi de etkiler. Her sayfada kaynağın tarihi yazılıdır."),
      ("Hangi pazaryeri en ucuzdur?","Kategoriye göre değişir. Örneğin elektronikte oranlar düşük, giyim ve aksesuarda yüksektir. Kendi kategorinizin sayfasındaki tabloya bakın."),
      ("Bu oranlar kesin mi?","Hayır. Rehber aralıklardır ve kaynaklar arasında farklar vardır. Bağlayıcı olan satıcı panelinizdeki tablodur.")],
 ilgili=ILG([("trendyol-komisyon-oranlari.html","Trendyol komisyon","Kategori aralıkları ve hesap"),("hepsiburada-komisyon-oranlari.html","Hepsiburada komisyon","Kategori aralıkları ve hesap"),("n11-komisyon-oranlari.html","n11 komisyon","Kategori aralıkları ve hesap"),("etsy-komisyon-oranlari.html","Etsy komisyon","Türkiye hesabı için ücretler")])))

# sayfaları üret
if __name__ == "__main__":
    for d in SAY:
        d.setdefault("sss_h", "Sık sorulanlar")
        print(G.sayfa(d))
