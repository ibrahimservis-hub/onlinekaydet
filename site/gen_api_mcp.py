# -*- coding: utf-8 -*-
"""Açık API sayfasını gerçek API ve MCP'ye göre günceller (tekrar çalıştırılabilir)."""
import html, json, re
from pathlib import Path
E = html.escape
P = Path(__file__).parent / "acik-api-ve-entegrasyon.html"
TITLE = "Açık API ve MCP: Ürün, Sipariş ve Rapor Verisi | OnlineKaydet"
DESC = ("Kendi yazılımınızı ya da Claude gibi MCP destekli bir asistanı panele bağlayın: API anahtarıyla ürün, sipariş ve raporları okuyun, "
        "ürün ve sipariş kaydedin. Silme yok, hız sınırı var.")
LEAD = ("ERP, muhasebe ya da kendi yazdığınız araçla ürün, sipariş ve rapor verisini alın; ürün ve sipariş kaydedin. "
        "MCP destekli bir yapay zekâ asistanı da aynı anahtarla çalışır.")
KART = [("Anahtar bazlı erişim", "Her yazılım için ayrı anahtar üretirsiniz. Anahtar yalnız oluşturulurken görünür; en fazla 10 etkin anahtar tutulur."),
        ("Okuma ve yazma yetkisi", "Varsayılan anahtar yalnız okur. Yazma yetkisi bilerek açılır; ürün ve sipariş kaydeder, sipariş durumunu değiştirir."),
        ("Ürün, sipariş, rapor", "Ürün ve siparişi listeleyin, tek kaydı alın, yenisini ekleyin ya da güncelleyin. Panelde açık olan raporları okuyun."),
        ("MCP sunucusu", "Aynı anahtarla MCP destekli asistanlara 9 araç açılır: ürün, sipariş ve rapor işleri."),
        ("Silme yok, hız sınırı var", "API ile kayıt silinemez. Anahtar başına dakikada 120 istek; aşılırsa istek reddedilir."),
        ("Anında iptal", "İptal edilen anahtar bir sonraki istekte reddedilir. Panelin kendi kuralları API için de geçerlidir.")]
UL = ["Anahtarlar sunucuda düz metin olarak saklanmaz, yalnız özeti tutulur",
      "Adres: /api/v1; başlık: Authorization: Bearer okp_… (X-API-Key de kabul edilir)",
      "Müşteri kayıtları ve ayarlar API’de yoktur; ürün, sipariş ve raporlar vardır"]
SSS = [("Webhook var mı?", "Hayır, şu an yok. Değişiklikleri istek göndererek sorgularsınız."),
       ("MCP nedir, nasıl bağlanır?", "MCP, yapay zekâ asistanlarının dış araçları kullanmasını sağlayan açık bir protokoldür. Panelde API ve MCP sayfasında hazır bağlantı ayarı görünür; anahtarınızı oraya yazarsınız."),
       ("Dokümantasyon nerede?", "Panelde API ve MCP sayfasında firmanıza özel adresler ve örnek istekler görünür.")]
PRE = ('<pre style="white-space:pre-wrap;font-size:13px;background:#f6f8fb;padding:14px;border-radius:8px">GET /api/v1/products\n'
       'GET /api/v1/orders\nPOST /api/v1/orders/{id}/status\nGET /api/v1/reports\nAuthorization: Bearer okp_…</pre>'
       '<p class="sxy">MCP adresi: /api/v1/mcp. Tam adres, panelde API ve MCP sayfasında firmanıza özel olarak gösterilir.</p>')

def uygula():
    t = P.read_text(encoding="utf-8")
    t = re.sub(r"<title>.*?</title>", "<title>%s</title>" % E(TITLE), t, 1)
    t = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(DESC, True), t, 1)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(TITLE, True), t, 1)
    t = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(DESC, True), t, 1)
    t = re.sub(r"<h1>Açık API[^<]*</h1><p class=\"lead\">.*?</p>", '<h1>Açık API ve MCP</h1><p class="lead">%s</p>' % E(LEAD), t, 1, flags=re.S)
    t = re.sub(r'<div class="fg">.*?</div></div><ul class="sxl">.*?</ul>',
               lambda m: '<div class="fg">%s</div><ul class="sxl">%s</ul>' % (
                   "".join('<div class="fk"><span class="no">%02d</span><h3>%s</h3><p>%s</p></div>' % (i + 1, E(a), E(b)) for i, (a, b) in enumerate(KART)),
                   "".join("<li>%s</li>" % E(x) for x in UL)), t, 1, flags=re.S)
    t = re.sub(r'<pre style="white-space:pre-wrap;font-size:13px;[^>]*>.*?</pre><p class="sxy">Tam adres.*?</p>', lambda m: PRE, t, 1, flags=re.S)
    t = re.sub(r'(<h2 style="margin-top:0">Sık sorulan sorular</h2>)(?:<details class="sssd">.*?</details>)+',
               lambda m: m.group(1) + "".join('<details class="sssd"><summary>%s</summary><p>%s</p></details>' % (E(a), E(b)) for a, b in SSS), t, 1, flags=re.S)
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in SSS]}, ensure_ascii=False)
    t = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>',
               lambda m: '<script type="application/ld+json">%s</script>' % ld, t, 1, flags=re.S)
    P.write_text(t, encoding="utf-8")

if __name__ == "__main__":
    uygula(); print("tamam")
