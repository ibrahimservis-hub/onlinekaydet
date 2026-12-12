#!/usr/bin/env python3
"""İç sayfalara gerçek, ücretsiz Pexels fotoğrafları ekler (idempotent).
Fotoğraf kimlikleri v9/foto_secim.json içinde. Görseller Pexels CDN'den,
sıkıştırılmış, srcset ve loading=lazy ile gelir. İşaretler: <!--ft--> ... <!--/ft-->
"""
import re, glob, os, json
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
F = json.load(open(os.path.join(KOK, 'v9', 'foto_secim.json')))
CSS = '<link rel="stylesheet" href="/v9/foto.css?v=1">'

AD = {
 'aile-danisman':('Aile danışmanlığı','Aile danışmanlığı görüşmesi'),
 'anaokulu':('Anaokulu','Anaokulunda etkinlik saati'),
 'arac-kiralama':('Araç kiralama','Kiralık aracın anahtar teslimi'),
 'asansor':('Asansör servisi','Asansör ve pano bakımı yapan teknisyen'),
 'avukat':('Hukuk bürosu','Hukuk bürosunda çalışma'),
 'ayakkabi-tamir':('Ayakkabı tamiri','Atölyede ayakkabı tamiri'),
 'beyaz-esya':('Beyaz eşya servisi','Ev aleti onaran servis teknisyeni'),
 'bilgisayar-kursu':('Bilgisayar kursu','Bilgisayar sınıfında ders'),
 'bilgisayar':('Bilgisayar servisi','Atölyede bilgisayar onarımı'),
 'bocek-ilaclama':('Böcek ilaçlama','Koruyucu kıyafetle ilaçlama yapan ekip'),
 'cam-dograma':('Cam ve doğrama','Pencere montajı yapan usta'),
 'catering':('Catering','Etkinlik için hazırlanmış catering masası'),
 'cicekci':('Çiçekçi','Çiçekçi dükkanında çiçek vitrini'),
 'cilingir':('Çilingir','Anahtar dükkanında çalışan çilingir'),
 'dil-okulu':('Dil okulu','Dil okulunda ders'),
 'dis-klinigi':('Diş kliniği','Diş kliniğinde hasta muayenesi'),
 'diyetisyen':('Diyetisyen','Diyetisyen ofisinde danışan görüşmesi'),
 'dj-muzik':('DJ ve müzik','Etkinlikte DJ masası'),
 'dovme-studyo':('Dövme stüdyosu','Stüdyoda dövme yapan sanatçı'),
 'dugun-salonu':('Düğün salonu','Düğün için hazırlanmış salon'),
 'elektrik':('Elektrik servisi','Elektrik tesisatında çalışan usta'),
 'elektronik':('Elektronik servisi','Elektronik kart onarımı'),
 'emlakci':('Emlak ofisi','Müşteriyle ev gezen emlak danışmanı'),
 'estetik-merkezi':('Estetik merkezi','Cilt bakımı uygulaması'),
 'eticaret':('E-ticaret','Sipariş paketleyen satıcı'),
 'etut-merkezi':('Etüt merkezi','Birlikte ders çalışan öğrenciler'),
 'evcil-hayvan':('Evcil hayvan bakımı','Pet kuaföründe köpek bakımı'),
 'fizyoterapi':('Fizyoterapi','Fizyoterapist eşliğinde egzersiz'),
 'fotografci':('Fotoğrafçı','Stüdyoda çekim yapan fotoğrafçı'),
 'gunes-enerjisi':('Güneş enerjisi','Çatıya güneş paneli kuran ekip'),
 'guvenlik':('Güvenlik ve kamera','Duvara monte güvenlik kamerası'),
 'guzellik':('Güzellik salonu','Güzellik salonunda bakım'),
 'hali-yikama':('Halı yıkama','Halı temizliği'),
 'havuz-bakim':('Havuz bakımı','Havuz temizlik robotu ve havuz'),
 'jenerator':('Jeneratör servisi','Jeneratör bakımı yapan teknisyen'),
 'klima':('Klima servisi','Klima bakımı yapan teknisyen'),
 'kombi':('Kombi servisi','Isıtma sistemine bakım yapan teknisyen'),
 'kuafor':('Kuaför','Kuaför salonunda saç bakımı'),
 'kuru-temizleme':('Kuru temizleme','Kuru temizleme dükkanında makineler'),
 'kurye':('Kurye','Paket teslim eden kurye'),
 'kuyumcu-saat':('Kuyumcu','Kuyumcu vitrininde takılar'),
 'lastikci':('Lastikçi','Araç lastiği değiştiren usta'),
 'lokanta':('Lokanta','Lokantada servis yapan garson'),
 'market':('Market','Markette müşteriye yardım eden çalışan'),
 'matbaa':('Matbaa','Matbaada baskı makinesi'),
 'mimar':('Mimarlık ofisi','Proje çizimleri üzerinde çalışan mimar'),
 'mobilya':('Mobilya atölyesi','Ahşap atölyesinde çalışan usta'),
 'muhasebe':('Muhasebe bürosu','Belgeler üzerinde çalışan muhasebeci'),
 'muzik-kursu':('Müzik kursu','Piyano dersi'),
 'nakliye':('Nakliye','Taşınma kolilerini taşıyan ekip'),
 'optik':('Optik','Optik mağazasında gözlük seçimi'),
 'oto-cekici':('Oto çekici','Çekici üzerinde taşınan araç'),
 'oto-kaplama':('Oto kaplama','Araca folyo kaplama uygulaması'),
 'oto-servis':('Oto servis','Oto serviste çalışan usta'),
 'oto-yikama':('Oto yıkama','Araç yıkama'),
 'ozel-ders':('Özel ders','Öğrenciyle birebir ders'),
 'pastane':('Pastane ve fırın','Fırında taze ekmek ve hamur işleri'),
 'peyzaj':('Peyzaj','Bahçede bakım yapan bahçıvan'),
 'psikolog':('Psikolog','Danışmanlık görüşmesi'),
 'spa-hamam':('Spa ve masaj','Masaj uygulaması'),
 'spor-salonu':('Spor salonu','Spor salonunda antrenör eşliğinde çalışma'),
 'src-kursu':('SRC kursu','Ticari araç kullanan sürücü'),
 'su-aritma':('Su arıtma','Su arıtma filtre sistemi'),
 'surucu-kursu':('Sürücü kursu','Direksiyon dersi'),
 'tadilat':('Tadilat','Tadilat yapılan oda'),
 'tekstil':('Giyim mağazası','Mağazada giyim reyonu'),
 'telefon-tamir':('Telefon tamiri','Telefon onarımı'),
 'temizlik':('Temizlik şirketi','Temizlik yapan ekip'),
 'tercume':('Tercüme bürosu','Kulaklıkla çalışan tercüman'),
 'terzi':('Terzi','Atölyede dikiş yapan terzi'),
 'tesisat':('Tesisat','Tesisat onarımı yapan usta'),
 'tirnak-studyo':('Tırnak stüdyosu','Manikür uygulaması'),
 'transfer':('Transfer','Yolcu taşıyan transfer şoförü'),
 'tur-organizasyon':('Tur organizasyonu','Rehber eşliğinde tur grubu'),
 'veteriner':('Veteriner','Veteriner kliniğinde muayene'),
 'yazici-servis':('Yazıcı servisi','Yazıcı onarımı'),
 'yoga-dans':('Yoga ve dans','Yoga dersi'),
 'yuzme-kursu':('Yüzme kursu','Havuzda yüzme dersi'),
}
K = {  # genel konular
 'k-randevu':'Danışma masasında randevu','k-web':'Dizüstü bilgisayarda web sitesi','k-servis':'Tabletten iş kaydına bakan teknisyen',
 'k-depo':'Depoda raflar arasında çalışan ekip','k-kasa':'Mağazada ödeme ve barkod okuma','k-ekip':'Toplantı masasında çalışan ekip',
 'k-musteri':'Telefonla müşteriyle görüşme','k-ofis':'Ofiste birlikte çalışan ekip','k-destek':'Kulaklıkla destek veren çalışan',
 'k-bayi':'İş ortaklığı görüşmesi','k-laptop':'Dizüstü bilgisayarda çalışan işletme sahibi','k-esnaf':'Dükkanında müşteri bekleyen esnaf',
 'k-teklif':'Fatura ve teklif belgeleri','k-kampanya':'İndirim etiketi',
}
GRUP_NOT = {
 'servis':'Usta sahadayken işi telefonundan günceller; kayıt, fotoğraf ve imzalı fiş ofiste anında görünür.',
 'randevu':'Randevular tek takvimde durur; kimin hangi saatte boş olduğu bir bakışta görünür.',
 'kayit':'Öğrenci kaydı, ders programı ve ödemeler aynı panelde takip edilir.',
 'musteri':'Müşteri kartında görüşmeler, teklifler ve ödemeler bir arada durur.',
 'siparis':'Siparişler ve rezervasyonlar teslim günü ve saatiyle tek listede toplanır.',
 'rezervasyon':'İşler tarihleriyle takvimde durur; teslim ve ödeme durumu kayıtta görünür.',
 'stok':'Site ve pazaryeri siparişleri aynı listeye düşer, stok tek yerden düşülür.',
 'web':'Müşteriniz sizi önce internette arar; hizmetler, iletişim ve talep formu sitenizde hazır durur.',
 'muhasebe':'Gelir, gider, alacak ve kasa hareketleri işin kendisinden oluşur; ayrı defter tutmazsınız.',
}
SUF = [('servis-takip-programi','servis'),('randevu-programi','randevu'),('kayit-takip-programi','kayit'),
       ('musteri-takip-programi','musteri'),('siparis-rezervasyon-programi','siparis'),('rezervasyon-programi','rezervasyon'),
       ('stok-siparis-programi','stok'),('web-sitesi','web'),('muhasebe-programi','muhasebe')]
SEK_GRUP = {}
for f in glob.glob(os.path.join(KOK, '*.html')):
    b = os.path.basename(f)[:-5]
    for suf, g in SUF:
        if b.endswith('-' + suf) and b[:-len(suf)-1] in AD and g not in ('web', 'muhasebe'):
            SEK_GRUP[b[:-len(suf)-1]] = g; break

BLOG = {'kuafor':'kuafor','dis-klinigi':'dis-klinigi','guzellik':'guzellik','cicekci':'cicekci','emlak':'emlakci','fotografci':'fotografci',
        'giyim':'tekstil','hali-yikama':'hali-yikama','lastikci':'lastikci','lokanta':'lokanta','nakliyat':'nakliye','oto-servis':'oto-servis',
        'ozel-ders':'ozel-ders','spor-salonu':'spor-salonu','surucu-kursu':'surucu-kursu','temizlik':'temizlik','veteriner':'veteriner',
        'randevu':'k-randevu','online-satis':'eticaret','servis':'k-servis'}
GENEL = [  # dosya adı anahtar kelimeleri -> konu
 (('hakkimizda','neden-onlinekaydet','kariyer','iletisim'),'k-ofis'), (('bayilik','b2b'),'k-bayi'),
 (('destek','sikayet','bilgi-bankasi','sss','hesap-guvenligi','yedekleme','veri-guvenligi','altyapi'),'k-destek'),
 (('teklif','proforma','fatura','tahsilat','cek-senet','cari','mali-musavir','muhasebe','kasa','erp'),'k-teklif'),
 (('kampanya','kupon','carkifelek','popup','sepet','stoga-gelince','buybox','benzer-urun','pazarlama'),'k-kampanya'),
 (('stok','depo','sayim','barkod','urun-yonetimi','lot'),'k-depo'), (('hizli-satis','pos'),'k-kasa'),
 (('personel','ekip','usta-uygulamasi'),'k-ekip'), (('musteri','sms','whatsapp','mesaj'),'k-musteri'),
 (('randevu','rezervasyon'),'k-randevu'), (('servis','is-takip','is-takibi'),'k-servis'),
 (('e-ticaret','eticaret','pazaryeri','kargo','siparis','trendyol','hepsiburada','n11','komisyon','etsy','ciceksepeti','akakce','internetten-satis','e-ihracat','risk'),'eticaret'),
 (('web-sitesi','site','seo','tema','sablon','ozel-tasarim','gecis','alternatifi','api','entegrasyon','olcum','acik-api'),'k-web'),
 (('ozel-proje','otomasyon'),'k-ekip'), (('ozellik','paket','cozum','kayit-takip','sektorler','tum-sektorler','online-is','pinterest','youtube','urun-aciklamasi'),'k-laptop'),
]
ATLA = re.compile(r'^(index|404|ara|demo|m|satin-al.*|a-onizleme|site-onizleme|site-olustur|temalar-live|temalar|yeni-temalar|tema-.*|yon\d|ana-sayfa-.*|yeni-ana-sayfa|tasarim-kuafor5|kvkk|gizlilik|cerez-politikasi|kullanim-kosullari|mesafeli-satis-iade|bilgi-.*|fiyatlar|site-haritasi|sozluk|blog|.*-hesaplama|hesaplama-araclari|.*-olusturucu|.*-sablonu|garanti-belgesi-sablonu|ucretsiz-araclar|desi-hesaplama|stok-takip-araci|hata-kodlari|whatsapp-link-olusturma|teslim-tutanagi|tahsilat-makbuzu|proforma-fatura|musteri-mesaj-sablonlari|sablonlar|e-ticaret-bilgi-bankasi)$')

def url(i, w): return f'https://images.pexels.com/photos/{i}/pexels-photo-{i}.jpeg?auto=compress&cs=tinysrgb&w={w}'
def img(i, alt, w, h, sizes):
    ss = ', '.join(f'{url(i, x)} {x}w' for x in (480, 800, 1200, 1600))
    return (f'<img src="{url(i, 1200)}" srcset="{ss}" sizes="{sizes}" alt="{alt}" '
            f'width="{w}" height="{h}" loading="lazy" decoding="async">')

def konu(b):
    for suf, g in SUF:
        if b.endswith('-' + suf):
            s = b[:-len(suf)-1]
            if s in AD:
                idx = {'web': 2, 'muhasebe': 3}.get(g, 1)
                return s, idx, g
    if b.startswith('sektor-') and b[7:] in AD:
        return b[7:], 0, SEK_GRUP.get(b[7:], 'musteri')
    if b.startswith('blog-'):
        for k, v in BLOG.items():
            if k in b: return v, 0, None
        return 'k-laptop', 0, None
    if b.startswith('ucretsiz-'):
        for k in AD:
            if k in b: return k, 1, None
    for anah, t in GENEL:
        if any(a in b for a in anah): return t, 0, None
    return None

def hero_son(s):
    """Giriş bölümünün bittiği konumu döndürür."""
    m = re.search(r'<section class="(pb|kzhero)"[^>]*>', s)
    if m and m.start() < s.find('</main>') and (m.group(1) == 'kzhero' or 'id="icerik"' in m.group(0)):
        return s.find('</section>', m.end()) + len('</section>')
    m = re.search(r'<(div|section) class="pgh[^"]*"[^>]*>', s)
    if not m: return -1
    tag = m.group(1); pos = m.end(); d = 1
    rx = re.compile(r'<(/?)' + tag + r'\b[^>]*>')
    while d:
        n = rx.search(s, pos)
        if not n: return -1
        d += -1 if n.group(1) else 1; pos = n.end()
    return pos

def isle(f):
    b = os.path.basename(f)[:-5]
    if ATLA.match(b): return 0
    s = open(f, encoding='utf-8').read(); o = s
    s = re.sub(r'<!--ft-->.*?<!--/ft-->', '', s, flags=re.S)
    s = s.replace(CSS, '')
    k = konu(b)
    if not k: return 0
    t, idx, g = k
    ids = F[t]
    if t in AD:
        ad, sahne = AD[t]
        alt = f'{sahne}'
        not_ = GRUP_NOT.get(g) if g else None
    else:
        alt = K[t]; not_ = None
    i0 = ids[idx % len(ids)]
    cap = f'<figcaption>{not_}</figcaption>' if not_ else ''
    w = 'kzw' if 'class="kzhero"' in s else 'w'
    band = (f'<!--ft--><section class="ft-band"><div class="{w}"><figure class="ftb">'
            + img(i0, alt, 1600, 700, '(max-width: 1240px) 100vw, 1200px') + cap + '</figure></div></section><!--/ft-->')
    p = hero_son(s)
    if p < 0: return 0
    s = s[:p] + band + s[p:]
    # sektör ve blog sayfalarına ikinci, ikili fotoğraf alanı (SSS'den önce)
    if t in AD and (b.startswith('sektor-') or b.startswith('blog-')) and len(ids) >= 3:
        mm = re.search(r'[Ss]ık sorulan sorular', s[p:])
        j = p + mm.start() if mm else -1
        if j > 0:
            q = s.rfind('<section', 0, j)
            if q > p:
                a, c = ids[(idx + 1) % len(ids)], ids[(idx + 2) % len(ids)]
                pair = (f'<!--ft--><section class="ft-band ft-ikili"><div class="w"><div class="ftc">'
                        f'<figure>{img(a, AD[t][1], 800, 600, "(max-width: 700px) 50vw, 600px")}</figure>'
                        f'<figure>{img(c, AD[t][1], 800, 600, "(max-width: 700px) 50vw, 600px")}</figure>'
                        f'</div></div></section><!--/ft-->')
                s = s[:q] + pair + s[q:]
    s = s.replace('</head>', CSS + '</head>', 1)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s); return 1
    return 0

if __name__ == '__main__':
    n = sum(isle(f) for f in sorted(glob.glob(os.path.join(KOK, '*.html'))))
    print('değişen', n)
