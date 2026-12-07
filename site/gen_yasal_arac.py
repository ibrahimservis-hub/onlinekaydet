# -*- coding: utf-8 -*-
"""Ücretsiz yasal metin oluşturucu sayfası (yasal-metin-olusturucu.html).
Şablonlar panel/shop_legal.py ile aynıdır (6502 sayılı Kanun, Mesafeli Sözleşmeler Yönetmeliği, 6698 sayılı KVKK).
Kabuk olarak komisyon-hesaplama.html kullanılır. Tekrar çalıştırılabilir."""
import pathlib, re, json

KOK = pathlib.Path(__file__).parent
DOSYA = "yasal-metin-olusturucu.html"
TITLE = "Yasal Metin Oluşturucu: Mesafeli Satış Sözleşmesi, KVKK, İade | Ücretsiz"
DESC = ("E-ticaret siteniz için mesafeli satış sözleşmesi, ön bilgilendirme formu, iade koşulları, teslimat, KVKK aydınlatma metni "
        "ve çerez politikasını firma bilgilerinizle ücretsiz oluşturun; kopyalayın ya da indirin.")

ARAC = r'''<style>
.ym{display:grid;grid-template-columns:minmax(0,380px) minmax(0,1fr);gap:28px;align-items:start}
.ym-f{display:grid;gap:12px;background:#fff;border:1px solid #e7dfe7;border-radius:16px;padding:20px;position:sticky;top:96px}
.ym-f h2{font-size:18px;margin:0 0 2px}
.ym-f label{display:grid;gap:5px;font-size:13.5px;font-weight:600;color:#3b2d3c}
.ym-f input,.ym-f select{min-height:44px;padding:0 12px;border:1px solid #ddd3dd;border-radius:10px;font:inherit;font-size:15px;font-weight:500;background:#fff;color:#1d1420;width:100%;box-sizing:border-box}
.ym-f input:focus,.ym-f select:focus{outline:2px solid #7d4a78;outline-offset:0}
.ym-2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.ym-f small{font-size:12.5px;color:#6c616d;line-height:1.45}
.ym-o{min-width:0}
.ym-t{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px}
.ym-t button{min-height:40px;padding:0 14px;border-radius:999px;border:1px solid #ddd3dd;background:#fff;font:inherit;font-size:14px;font-weight:600;color:#3b2d3c;cursor:pointer}
.ym-t button[aria-selected=true]{background:#1d1420;border-color:#1d1420;color:#fff}
.ym-b{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px}
.ym-b button{min-height:42px;padding:0 16px;border-radius:999px;border:1px solid #ddd3dd;background:#fff;font:inherit;font-size:14px;font-weight:600;cursor:pointer;color:#1d1420}
.ym-b button.p{background:#7d4a78;border-color:#7d4a78;color:#fff}
.ym-d{background:#fff;border:1px solid #e7dfe7;border-radius:16px;padding:clamp(18px,3vw,34px);font-size:15.5px;line-height:1.65;color:#1d1420;max-height:78vh;overflow:auto}
.ym-d h1{font-size:24px;margin:0 0 14px}
.ym-d h1,.ym-d h2{max-width:none}.ym-d h2{font-size:17px;margin:20px 0 6px}
.ym-d p{margin:0 0 10px}
.ym-d table{border-collapse:collapse;margin:6px 0 12px}
.ym-d th,.ym-d td{border:1px solid #e7dfe7;padding:6px 10px;text-align:left;font-size:14.5px;vertical-align:top}
.ym-d th{background:#f8f4f8;font-weight:600}
.ym-not{font-size:13.5px;color:#6c616d;margin-top:12px;line-height:1.5}
.ym-ok{font-size:13.5px;font-weight:600;color:#137333;min-height:20px}
@media(max-width:900px){.ym{grid-template-columns:1fr}.ym-f{position:static}}
</style>
<section><div class="w"><div class="ym">
<form class="ym-f" id="ymf" autocomplete="on" onsubmit="return false">
 <h2>Firma bilgileriniz</h2>
 <label>Satıcı unvanı<input name="seller_title" placeholder="Örnek Ticaret Ltd. Şti." autocomplete="organization"></label>
 <label>Adres<input name="address" placeholder="Mahalle, cadde, no, ilçe / il" autocomplete="street-address"></label>
 <div class="ym-2"><label>Telefon<input name="phone" type="tel" placeholder="0 5xx xxx xx xx"></label><label>E-posta<input name="email" type="email" placeholder="destek@ornek.com"></label></div>
 <div class="ym-2"><label>Vergi dairesi<input name="tax_office"></label><label>Vergi no<input name="tax_no" inputmode="numeric"></label></div>
 <div class="ym-2"><label>MERSİS no<input name="mersis" inputmode="numeric"></label><label>KEP adresi<input name="kep"></label></div>
 <h2>Teslimat ve iade</h2>
 <div class="ym-2"><label>Kargoya veriliş süresi<input name="delivery_days" placeholder="1-3 iş günü"></label><label>Kargo firması<input name="carrier" placeholder="İsteğe bağlı"></label></div>
 <div class="ym-2"><label>Kargo ücreti (₺)<input name="shipping_fee" inputmode="decimal" placeholder="0 ise ücretsiz"></label><label>Ücretsiz kargo sınırı (₺)<input name="free_shipping_over" inputmode="decimal" placeholder="İsteğe bağlı"></label></div>
 <div class="ym-2"><label>Cayma süresi (gün)<input name="return_days" inputmode="numeric" value="14"></label><label>İade kargosunu kim öder<select name="return_shipping"><option value="alici">Alıcı</option><option value="satici">Satıcı</option></select></label></div>
 <label>İade adresi<input name="return_address" placeholder="Boşsa firma adresi kullanılır"></label>
 <small>Bilgiler yalnız tarayıcınızda işlenir, hiçbir yere gönderilmez.</small>
</form>
<div class="ym-o">
 <div class="ym-t" role="tablist" aria-label="Metin seçimi" id="ymt"></div>
 <div class="ym-b"><button type="button" class="p" id="ymk">Metni kopyala</button><button type="button" id="ymh">HTML olarak kopyala</button><button type="button" id="ymi">Dosya olarak indir</button><span class="ym-ok" id="ymm" role="status" aria-live="polite"></span></div>
 <article class="ym-d" id="ymd" tabindex="0"></article>
 <p class="ym-not">Bu metinler 6502 sayılı Tüketicinin Korunması Hakkında Kanun, Mesafeli Sözleşmeler Yönetmeliği ve 6698 sayılı KVKK esas alınarak hazırlanmış genel şablonlardır. Özel satış koşullarınız varsa yayına almadan önce bir hukukçuya okutmanızı öneririz. OnlineKaydet ile mağaza açtığınızda bu metinler firma bilgilerinizle sitenize kendiliğinden eklenir ve sipariş adımında müşteriye onaylatılır.</p>
</div>
</div></div></section>
<script>(function(){
var f=document.getElementById('ymf'),T=document.getElementById('ymt'),D=document.getElementById('ymd'),M=document.getElementById('ymm');
function e(x){return String(x==null?'':x).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function v(){var o={};[].forEach.call(f.elements,function(i){if(i.name)o[i.name]=i.value.trim()});return o}
function blok(s){var r=[["Unvan",s.seller_title],["Adres",s.address],["Telefon",s.phone],["E-posta",s.email],["Vergi dairesi / no",[s.tax_office,s.tax_no].filter(Boolean).join(" / ")],["MERSİS no",s.mersis],["KEP adresi",s.kep]].filter(function(x){return x[1]});
 if(!r.length)return '<p><em>Satıcı bilgilerini soldaki forma yazın.</em></p>';return '<table>'+r.map(function(x){return '<tr><th>'+e(x[0])+'</th><td>'+e(x[1])+'</td></tr>'}).join('')+'</table>'}
function gun(s){var n=parseInt(s.return_days,10);return isNaN(n)?14:Math.max(14,n)}
function ret(s){return s.return_shipping==='satici'?'İade kargo bedeli satıcı tarafından karşılanır.':'Cayma hakkının kullanılması halinde iade kargo bedeli (satıcının aksini belirtmediği sürece) alıcıya aittir.'}
function tes(s){return e(s.delivery_days||'1-3 iş günü')}
function num(x){var n=parseFloat(String(x||'').replace(',','.'));return isNaN(n)?0:n}
function tl(n){return n.toLocaleString('tr-TR',{minimumFractionDigits:2,maximumFractionDigits:2})+' TL'}
var DOC=[
["Mesafeli Satış Sözleşmesi",function(s){return '<h2>1. Taraflar</h2><p><b>SATICI</b></p>'+blok(s)+'<p><b>ALICI</b>: Sipariş formunda adı, adresi ve iletişim bilgileri yazılı olan kişidir.</p><h2>2. Konu</h2><p>İşbu sözleşme, ALICI\'nın SATICI\'ya ait internet sitesinden elektronik ortamda siparişini verdiği, sipariş onayında nitelikleri ve satış bedeli belirtilen ürün(ler)in satışı ve teslimi ile ilgili olarak 6502 sayılı Tüketicinin Korunması Hakkında Kanun ve Mesafeli Sözleşmeler Yönetmeliği hükümleri gereğince tarafların hak ve yükümlülüklerini düzenler.</p><h2>3. Sözleşme konusu ürün ve bedel</h2><p>Ürünün cinsi, adedi, KDV dahil satış fiyatı, kargo ücreti ve varsa kapıda ödeme bedeli ile toplam tutar, sipariş özetinde ve sipariş onayında gösterilir. Bu değerler ALICI\'nın sipariş verdiği andaki değerlerdir.</p><h2>4. Ödeme</h2><p>Ödeme; sitede sunulan yöntemlerden (havale/EFT, kredi/banka kartı, kapıda ödeme) ALICI\'nın seçtiği şekilde yapılır. Kredi/banka kartı ile ödemede kart bilgileri satıcı tarafından saklanmaz; ödeme, lisanslı ödeme kuruluşunun güvenli sayfasında alınır. Havale/EFT ile ödemede sipariş numarası açıklama alanına yazılmalıdır.</p><h2>5. Teslimat</h2><p>Ürün, ALICI\'nın bildirdiği teslimat adresine, sipariş tarihinden itibaren en geç 30 gün içinde ve genel olarak '+tes(s)+' içinde teslim edilir. Teslimat masrafı sipariş özetinde belirtilir'+(s.carrier?' ve kargo firması '+e(s.carrier)+' ile yapılır':'')+'. ALICI, teslim anında paketi kontrol eder; hasarlı veya ambalajı açılmış paketi teslim almaz ve tutanak tutturur.</p><h2>6. Cayma hakkı</h2><p>ALICI, ürünü teslim aldığı tarihten itibaren '+gun(s)+' gün içinde herhangi bir gerekçe göstermeksizin ve cezai şart ödemeksizin sözleşmeden cayma hakkına sahiptir. Cayma bildirimi yazılı olarak veya kalıcı veri saklayıcısı ile SATICI\'ya iletilir. Ürün, kullanılmamış ve yeniden satılabilir durumda, fatura ve varsa tüm aksesuarlarıyla iade edilir. SATICI, cayma bildiriminin ulaşmasından itibaren 14 gün içinde ödemeyi iade eder. '+ret(s)+'</p><p><b>Cayma hakkının kullanılamayacağı haller (Yönetmelik m.15):</b> ALICI\'nın istekleri veya kişisel ihtiyaçları doğrultusunda hazırlanan ürünler; çabuk bozulabilen veya son kullanma tarihi geçebilecek ürünler; teslimden sonra ambalajı açılmış olup sağlık ve hijyen açısından iadesi uygun olmayan ürünler; teslimden sonra başka ürünlerle karışan ve doğası gereği ayrıştırılamayan ürünler; ambalajı açılmış bilgisayar yazılımı, ses/görüntü kayıtları gibi tekrar kullanılabilir ürünler; cayma süresi bitmeden ALICI\'nın onayıyla ifasına başlanan hizmetler (ör. yerinde montaj).</p><h2>7. Ayıplı ürün ve garanti</h2><p>Ayıplı ürünlerde ALICI, Kanun\'un 11. maddesindeki seçimlik haklarını (ücretsiz onarım, ürün değişimi, bedel indirimi veya sözleşmeden dönme) kullanabilir. Garanti süresi ve koşulları ürün sayfasında ve garanti belgesinde belirtilir.</p><h2>8. Mücbir sebepler</h2><p>Tarafların kontrolü dışındaki olağanüstü haller (doğal afet, savaş, grev, nakliye kesintisi vb.) nedeniyle ifa gecikirse taraflar sorumlu tutulamaz; ALICI\'ya bilgi verilir, ALICI dilerse siparişi iptal edebilir.</p><h2>9. Uyuşmazlık</h2><p>İşbu sözleşmeden doğan uyuşmazlıklarda, her yıl Ticaret Bakanlığı tarafından ilan edilen parasal sınırlar dahilinde ALICI\'nın veya SATICI\'nın yerleşim yerindeki Tüketici Hakem Heyetleri, bu sınırları aşan durumlarda Tüketici Mahkemeleri yetkilidir.</p><h2>10. Yürürlük</h2><p>ALICI, sitedeki sipariş adımında işbu sözleşmeyi ve Ön Bilgilendirme Formu\'nu okuyup onayladığını, elektronik ortamda gerekli teyidi verdiğini kabul eder. Sözleşme, sipariş onayı anında kurulmuş olur.</p>'}],
["Ön Bilgilendirme Formu",function(s){return '<p>İşbu form, 6502 sayılı Kanun ve Mesafeli Sözleşmeler Yönetmeliği uyarınca sipariş vermeden önce ALICI\'nın bilgilendirilmesi amacıyla hazırlanmıştır.</p><h2>1. Satıcı bilgileri</h2>'+blok(s)+'<h2>2. Ürünün temel nitelikleri</h2><p>Ürünün adı, markası, modeli, teknik özellikleri, adedi ve garanti bilgisi ilgili ürün sayfasında yer alır. Sipariş özeti, ALICI\'nın onayına sunulan nihai bilgileri içerir.</p><h2>3. Fiyat ve ödeme</h2><p>Tüm fiyatlar Türk Lirası ve KDV dahildir. Ürün bedeline ek olarak kargo ücreti ve (kapıda ödeme seçilirse) kapıda ödeme hizmet bedeli sipariş özetinde ayrıca gösterilir. Ödeme yöntemleri: havale/EFT, kredi/banka kartı, kapıda ödeme (satıcı tarafından açılmışsa).</p><h2>4. Teslimat</h2><p>Teslimat süresi genel olarak '+tes(s)+', her durumda en geç 30 gündür. Teslimat adresi ALICI\'nın siparişte bildirdiği adrestir.</p><h2>5. Cayma hakkı</h2><p>ALICI, teslimden itibaren '+gun(s)+' gün içinde gerekçe göstermeksizin cayma hakkını kullanabilir. Cayma bildirimi: '+e(s.email||s.phone||'satıcı iletişim bilgileri')+'. '+ret(s)+' İade adresi: '+e(s.return_address||s.address||'satıcı adresi')+'.</p><p>Cayma hakkının kullanılamayacağı hâller ve ayrıntılar Mesafeli Satış Sözleşmesi\'nin 6. maddesindedir.</p><h2>6. Şikâyet ve başvuru</h2><p>Şikâyetlerinizi yukarıdaki iletişim bilgilerinden iletebilirsiniz. Ayrıca parasal sınırlar dahilinde Tüketici Hakem Heyeti\'ne veya Tüketici Mahkemesi\'ne başvurabilirsiniz.</p>'}],
["İade Koşulları",function(s){var a=e(s.return_address||s.address||'satıcı adresi');return '<h2>İptal</h2><p>Kargoya verilmeden önce siparişinizi iptal etmek için bize ulaşın ('+e(s.phone||s.email||'iletişim bilgileri')+'). Ödemeniz, kullandığınız yönteme göre iade edilir; kartlı ödemelerde bankanıza bağlı olarak yansıması birkaç iş günü sürebilir.</p><h2>Cayma hakkı ('+gun(s)+' gün)</h2><p>Ürünü teslim aldığınız tarihten itibaren '+gun(s)+' gün içinde, gerekçe göstermeksizin iade edebilirsiniz. Ürün kullanılmamış, ambalajı ve aksesuarları eksiksiz ve yeniden satılabilir durumda olmalıdır.</p><h2>Nasıl iade edilir?</h2><ol><li>Bize yazılı olarak (e-posta, telefon/WhatsApp mesajı) cayma talebinizi bildirin; sipariş numaranızı belirtin.</li><li>Ürünü faturasıyla birlikte aşağıdaki adrese gönderin: <b>'+a+'</b></li><li>Ürün tarafımıza ulaştıktan ve kontrol edildikten sonra 14 gün içinde bedel, ödeme yaptığınız yönteme iade edilir.</li></ol><p>'+ret(s)+'</p><h2>İade edilemeyen ürünler</h2><p>Kişiye özel hazırlanan, ambalajı açılmış hijyen/sağlık ürünleri, teslimden sonra başka ürünlerle karışan ürünler, ambalajı açılmış yazılım/kayıt ortamları ve cayma süresi bitmeden onayınızla ifasına başlanan hizmetler (ör. yerinde montaj) için cayma hakkı kullanılamaz.</p><h2>Hasarlı veya hatalı ürün</h2><p>Teslimatta hasarlı gelen veya sonradan hata gösteren ürünler için ayıplı mal hükümleri uygulanır: ücretsiz onarım, değişim, bedel indirimi veya sözleşmeden dönme haklarınızı kullanabilirsiniz. Lütfen ürünü ve paketi fotoğraflayıp bize iletin.</p>'}],
["Teslimat ve Kargo",function(s){var fee=num(s.shipping_fee),fr=num(s.free_shipping_over),k=fee?'Kargo ücreti '+tl(fee):'Kargo ücretsizdir';if(fee&&fr)k+='; '+tl(fr)+' ve üzeri siparişlerde kargo ücretsizdir';return '<h2>Teslimat süresi</h2><p>Siparişler, ödemenin onaylanmasının (kapıda ödemede sipariş teyidinin) ardından '+tes(s)+' içinde kargoya verilir. Her koşulda teslimat süresi 30 günü aşmaz.</p><h2>Kargo ücreti</h2><p>'+k+'. Kapıda ödeme seçeneklerinde ek hizmet bedeli sipariş özetinde gösterilir.</p><h2>Teslim alırken</h2><p>Paketi kargo görevlisinin yanında kontrol edin; ezik, yırtık veya ıslak pakette teslim almayıp tutanak tutturun. Teslimatta bulunamazsanız kargo firması sizinle iletişime geçer.</p>'+(s.carrier?'<p>Kargo firması: <b>'+e(s.carrier)+'</b></p>':'')}],
["KVKK Aydınlatma Metni",function(s){return '<h2>Veri sorumlusu</h2>'+blok(s)+'<h2>İşlenen kişisel veriler</h2><p>Ad soyad, telefon, e-posta, teslimat ve fatura adresi, sipariş ve ödeme durumu bilgileri, müşteri hesabı bilgileri (şifreniz geri döndürülemez biçimde saklanır) ve sitenin kullanımına ilişkin teknik veriler (IP adresi, tarayıcı bilgisi).</p><h2>İşleme amaçları</h2><p>Siparişin alınması, ödemenin ve teslimatın gerçekleştirilmesi, faturalandırma, garanti ve satış sonrası destek, yasal yükümlülüklerin yerine getirilmesi, müşteri hesabının yönetimi ve (onayınız varsa) kampanya ve bilgilendirme iletişimi.</p><h2>Hukuki sebepler</h2><p>Sözleşmenin kurulması ve ifası (KVKK m.5/2-c), hukuki yükümlülük (m.5/2-ç), meşru menfaat (m.5/2-f) ve açık rıza (m.5/1) gerektiren işlemlerde rızanız.</p><h2>Aktarım</h2><p>Verileriniz, hizmetin gerektirdiği ölçüde kargo/kurye firmalarına, ödeme kuruluşuna, SMS ve e-posta hizmet sağlayıcılarına, muhasebe/mali müşavire ve yetkili kamu kurumlarına aktarılabilir. Yurt dışı aktarım gerektiren hizmet sağlayıcılarda mevzuata uygun güvenceler aranır.</p><h2>Saklama süresi</h2><p>Verileriniz ilgili mevzuatta öngörülen süreler (ör. ticari defter ve fatura için 10 yıl) ve amacın gerektirdiği süre boyunca saklanır, sonra silinir, yok edilir veya anonim hale getirilir.</p><h2>Haklarınız (KVKK m.11)</h2><p>Verilerinizin işlenip işlenmediğini öğrenme, bilgi talep etme, amacına uygun kullanılıp kullanılmadığını öğrenme, aktarıldığı üçüncü kişileri bilme, eksik/yanlış işlenmişse düzeltilmesini isteme, silinmesini veya yok edilmesini isteme, itiraz etme ve zarara uğramanız halinde tazminat talep etme haklarına sahipsiniz.</p><p>Başvurularınızı '+e(s.email||s.kep||'yukarıdaki iletişim bilgileri')+' üzerinden iletebilirsiniz.</p>'}],
["Çerez Politikası",function(s){return '<p>Sitemiz, düzgün çalışabilmesi için gerekli olan çerez ve tarayıcı depolama (localStorage) teknolojilerini kullanır.</p><h2>Zorunlu kullanımlar</h2><p>Sepetiniz ve oturumunuz (müşteri girişi), tarayıcınızda saklanır; bunlar olmadan alışveriş yapılamaz. Bu veriler pazarlama amacıyla kullanılmaz.</p><h2>İsteğe bağlı kullanımlar</h2><p>Ziyaretçi istatistiği veya reklam ölçümü için analiz araçları kullanılıyorsa bunlar yalnızca onayınızla çalışır. Tarayıcı ayarlarınızdan çerezleri silebilir veya engelleyebilirsiniz; bu durumda sepet ve giriş özellikleri çalışmayabilir.</p><h2>İletişim</h2><p>Sorularınız için: '+e(s.email||s.phone||'iletişim bilgileri')+'.</p>'}]
];
var sec=0;
DOC.forEach(function(d,i){var b=document.createElement('button');b.type='button';b.setAttribute('role','tab');b.textContent=d[0];b.setAttribute('aria-selected',i===0);b.onclick=function(){sec=i;[].forEach.call(T.children,function(x,k){x.setAttribute('aria-selected',k===i)});cizim()};T.appendChild(b)});
function cizim(){var s=v();D.innerHTML='<h1>'+e(DOC[sec][0])+'</h1>'+DOC[sec][1](s);try{localStorage.setItem('ok_yasal',JSON.stringify(s))}catch(_){}}
try{var es=JSON.parse(localStorage.getItem('ok_yasal')||'{}');Object.keys(es).forEach(function(k){if(f.elements[k])f.elements[k].value=es[k]})}catch(_){}
f.addEventListener('input',cizim);cizim();
function bil(t){M.textContent=t;setTimeout(function(){M.textContent=''},2500)}
function kop(txt,html){if(navigator.clipboard&&window.ClipboardItem&&html){navigator.clipboard.write([new ClipboardItem({'text/html':new Blob([html],{type:'text/html'}),'text/plain':new Blob([txt],{type:'text/plain'})})]).then(function(){bil('Kopyalandı')},function(){navigator.clipboard.writeText(txt).then(function(){bil('Kopyalandı')})})}else if(navigator.clipboard){navigator.clipboard.writeText(txt).then(function(){bil('Kopyalandı')})}}
document.getElementById('ymk').onclick=function(){kop(D.innerText,D.innerHTML)};
document.getElementById('ymh').onclick=function(){navigator.clipboard&&navigator.clipboard.writeText(D.innerHTML).then(function(){bil('HTML kopyalandı')})};
document.getElementById('ymi').onclick=function(){var ad=DOC[sec][0],b=new Blob(['<!doctype html><html lang="tr"><meta charset="utf-8"><title>'+e(ad)+'</title><body style="font:16px/1.6 system-ui;max-width:760px;margin:40px auto;padding:0 20px">'+D.innerHTML+'</body></html>'],{type:'text/html'}),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=ad.toLowerCase().replace(/ı/g,'i').replace(/ş/g,'s').replace(/ğ/g,'g').replace(/ü/g,'u').replace(/ö/g,'o').replace(/ç/g,'c').replace(/[^a-z0-9]+/g,'-')+'.html';a.click();setTimeout(function(){URL.revokeObjectURL(a.href)},1000);bil('İndirildi')};
})()</script>'''

SSS = [("Bu metinler e-ticaret sitem için yeterli mi?", "Mesafeli satış yapan bir sitenin temel metinleri bunlardır: mesafeli satış sözleşmesi, ön bilgilendirme formu, iade koşulları, teslimat koşulları, KVKK aydınlatma metni ve çerez politikası. Özel satış koşullarınız (ör. kişiye özel üretim, abonelik) varsa bir hukukçuya okutun."),
       ("Cayma süresini 14 günden kısa yazabilir miyim?", "Hayır. Mesafeli Sözleşmeler Yönetmeliği en az 14 gün ister; araç daha kısa bir değeri 14 güne yükseltir. Daha uzun süre verebilirsiniz."),
       ("Bilgilerim kaydediliyor mu?", "Hayır. Yazdığınız bilgiler yalnız tarayıcınızda işlenir; bir sonraki ziyaretinizde formu yeniden doldurmamanız için yalnız kendi tarayıcınızda saklanır.")]


def main():
    s = (KOK / "komisyon-hesaplama.html").read_text(encoding="utf-8")
    s = re.sub(r"<title>.*?</title>", "<title>%s</title>" % TITLE, s, count=1, flags=re.S)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + DESC, s, count=1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + DESC, s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + TITLE, s, count=1)
    s = s.replace("https://onlinekaydet.com/komisyon-hesaplama.html", "https://onlinekaydet.com/" + DOSYA)
    s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "(FAQPage|BreadcrumbList|WebApplication|SoftwareApplication)".*?</script>', "", s, flags=re.S)
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": "Yasal metin oluşturucu", "applicationCategory": "BusinessApplication",
           "operatingSystem": "Web", "url": "https://onlinekaydet.com/" + DOSYA, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "TRY"}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in SSS]}]
    s = s.replace("</head>", "".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld) + "</head>", 1)
    s = re.sub(r'<nav class="crumb" aria-label="Sayfa yolu">.*?</nav><h1>.*?</h1><p>.*?</p><div class="acts">.*?</div>',
               '<nav class="crumb" aria-label="Sayfa yolu"><a href="/">Ana sayfa</a> / <a href="/ucretsiz-araclar.html">Ücretsiz araçlar</a> / Yasal metin oluşturucu</nav>'
               '<h1>Yasal metin oluşturucu</h1><p>Mesafeli satış sözleşmesi, ön bilgilendirme formu, iade ve teslimat koşulları, KVKK aydınlatma metni ve çerez politikası. '
               'Firma bilgilerinizi yazın, metinler anında dolsun; kopyalayın ya da indirin.</p><div class="acts"><a class="bt" href="/demo.html">Mağazanızı 6 ay ücretsiz açın</a></div>',
               s, count=1, flags=re.S)
    i = s.find('<section><div class="w"><div class="calc">')
    j = s.find('</script>', i) + len('</script>')
    sss = '<section class="kk"><div class="w"><h2>Sık sorulanlar</h2>%s</div></section>' % "".join(
        "<details%s><summary>%s</summary><p>%s</p></details>" % (" open" if n == 0 else "", q, a) for n, (q, a) in enumerate(SSS))
    s = s[:i] + ARAC + sss + s[j:]
    k = s.find('<section id="kayit"');
    s = s.replace("Servis işinizi bu hafta düzene sokalım", "Mağazanızı bu hafta açalım", 1)
    (KOK / DOSYA).write_text(s, encoding="utf-8")
    # ücretsiz araçlar listelerine ekle
    for f in KOK.glob("*.html"):
        t = f.read_text(encoding="utf-8")
        if 'href="/yasal-metin-olusturucu.html"' in t or '<a href="/komisyon-hesaplama.html">Komisyon hesaplama</a>' not in t:
            continue
        y = t.replace('<a href="/komisyon-hesaplama.html">Komisyon hesaplama</a>',
                      '<a href="/komisyon-hesaplama.html">Komisyon hesaplama</a> · <a href="/yasal-metin-olusturucu.html">Yasal metin oluşturucu</a>', 1)
        f.write_text(y, encoding="utf-8")
    print("ok", DOSYA)


if __name__ == "__main__":
    main()
