# -*- coding: utf-8 -*-
"""Ana sayfaya 'Raporlar, API, görsel stüdyosu ve kargo' bölümünü ekler (tekrar çalıştırılabilir)."""
import re
from pathlib import Path
KOK = Path(__file__).parent
KART = [
    ("/muhasebe-ve-stok.html", "Excel raporları",
     "Siparişleri, ürün kârını, stoğu ve iadeleri tek Excel dosyasında alın.",
     ["Gerçek .xlsx: sayılar sayı, toplamlar formüllü", "Tek rapor ya da çok sayfalı paket", "Sektörünüzün kendi terimleriyle"]),
    ("/acik-api-ve-entegrasyon.html", "API ve MCP",
     "Kendi yazılımınız ya da MCP destekli bir asistan, panelle aynı kuralları kullanarak ürün ve siparişle çalışır.",
     ["Ürün, sipariş ve rapor erişimi", "Okuma ve yazma yetkili ayrı anahtarlar", "Silme yok, hız sınırı var"]),
    ("/urun-yonetimi.html", "Ürün görseli stüdyosu",
     "Düz arka planlı ürün fotoğrafının arkasını temizleyin; ortalayın, zemin ve gölge ekleyin.",
     ["Ürün düzenleyiciden tek tıkla", "Önizleyip ürüne ekleyin ya da değiştirin", "Yapay zekâ değil, hızlı bir düzeltme"]),
    ("/entegrasyonlar.html", "Kargo ve depo bağlantıları",
     "Navlungo ile kargo gönderisi, Oplog ile depo bağlantısı; takip numarası ve durum siparişe işlenir.",
     ["Onaylanan siparişe gönderi açılır", "Durum ve iptal otomatik işlenir", "140 entegrasyonun listesi"]),
]

def bolum():
    k = "".join('<a href="%s"><h3>%s</h3><p>%s</p><ul>%s</ul></a>' % (u, a, b, "".join("<li>%s</li>" % x for x in l)) for u, a, b, l in KART)
    return ('<section class="z-sec" id="yeni-ozellikler" data-yeni><div class="z-o"><h2 class="z-h2">Rapordan API’ye, görselden kargoya.</h2>'
            '<p class="z-lead">Paneldeki yeni araçlar: işinizi Excel’e, kendi yazılımınıza ya da bir yapay zekâ asistanına açın.</p>'
            '<div class="z-mini">%s</div></div></section>' % k)

def uygula():
    p = KOK / "index.html"; t = p.read_text(encoding="utf-8")
    t = re.sub(r'<section class="z-sec" id="yeni-ozellikler" data-yeni>.*?</section>', "", t, flags=re.S)
    anchor = '<section class="z-sec op-sec" id="ozel-projeler"'
    assert anchor in t
    p.write_text(t.replace(anchor, bolum() + anchor, 1), encoding="utf-8")

if __name__ == "__main__":
    uygula(); print("tamam")
