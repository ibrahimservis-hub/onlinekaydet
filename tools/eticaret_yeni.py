"""e-ticaret.html: panelde Aralık 2026'da gelen yenilikleri (markalar, kategori ağacı, adım adım ürün ekleme,
site siparişi takibi) özellik ızgarasına ekler. Tekrar çalıştırılınca aynı sonucu verir."""
import re
YOL = "site/e-ticaret.html"
OGE = [
    ("09", "Markalar", "Markalarınızı logolarıyla tek listeden yönetin.",
     ["Ürün eklerken listeden marka seçin ya da yeni marka ekleyin",
      "Marka adını değiştirince tüm ürünlerde ve mağazada güncellenir",
      "Ürünü olan marka silinirken ürünler başka markaya aktarılır",
      "Mağazada marka sayfası ve logolu marka listesi"]),
    ("10", "Kategori ağacı", "Sitenizin kategori menüsünü siz kurun.",
     ["Ana ve alt kategori; yukarı ve aşağı oklarla sıralama",
      "Tek tuşla gizle ve göster, telefonda da çalışır",
      "Vitrin ve kategori sayfaları ağacın sırasını izler",
      "Bir ürün birden çok kategoride listelenebilir"]),
    ("11", "Adım adım ürün ekleme", "Ürün kartı numaralı adımlarla ilerler.",
     ["Bilgi, fiyat, stok, görsel, seçenek, kategori ve marka sırayla",
      "İndirimli fiyat satış fiyatından yüksekse kaydetmeden uyarır",
      "Alış fiyatının altında satışta ve görselsiz yayında sorar",
      "Seçenek kombinasyonu oluşturulmadıysa hatırlatır"]),
    ("12", "Site siparişi takibi", "Siparişi tek tıkla bir sonraki aşamaya geçirin.",
     ["Onaylandı, hazırlanıyor, kargoda, teslim edildi aşamaları",
      "Kargo firması, takip numarası ve sipariş notu",
      "Teslim edilen sipariş kasaya ve satış raporuna yazılır",
      "Kasa hareketlerini Excel dosyası olarak indirin"]),
]


def blok():
    h = []
    for no, bas, ac, li in OGE:
        h.append('<section class="sah kck gor"><span class="no">%s</span><h3>%s</h3><p>%s</p><ul>%s</ul></section>'
                 % (no, bas, ac, "".join("<li>%s</li>" % x for x in li)))
    return "<!--eyeni-->" + "".join(h) + "<!--/eyeni-->"


def kur(s):
    s = re.sub(r"<!--eyeni-->.*?<!--/eyeni-->", "", s, flags=re.S)
    i = s.find('<section class="sah kck gor" id="e-sepet">')
    j = s.find("</section>", i) + len("</section>")
    return s[:j] + blok() + s[j:]


if __name__ == "__main__":
    s = open(YOL, encoding="utf-8").read()
    y = kur(s)
    open(YOL, "w", encoding="utf-8").write(y)
    print(kur(y) == y)
