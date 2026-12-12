# -*- coding: utf-8 -*-
"""Son temizlik: üreticilerden sonra en son çalıştırılır (idempotent).

- Türkçe dil hataları: "kayıt kaydı", "i̇" (İ küçültme hatası), "Servis Servis",
  "aynı kişinin tüm X" (iyelik eki eksikliği).
- Aynı sayfada daha özel bir sorusu olan genel SSS maddelerini görünür listeden
  ve FAQPage JSON-LD'den çıkarır.

Çalıştırma: python3 site/v9/metin_duzelt.py
"""
import glob, html, json, os, re

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DUZ = [
    ('i̇', 'i'),
    ('Servis Servis Takip', 'Servis Takip'),
    ('<th>Kayıt kaydı</th>', '<th>Kayıt tutma</th>'),
    ('kayıt kaydına', 'kayda'),
    ('kayıt kaydında', 'kaydında'),
    ('kayıt kaydı,', 'kayıt,'),
    ('Kayıt kaydı', 'Kayıt'),
    ('kayıt kaydı', 'kayıt'),
    ('aynı kişinin tüm randevu defteri birlikte', 'aynı kişinin bütün randevuları birlikte'),
    ('aynı kişinin tüm servis kayıtları birlikte', 'aynı kişinin bütün servis kayıtları birlikte'),
    ('aynı kişinin tüm dosyalar birlikte', 'aynı kişinin bütün dosyaları birlikte'),
    ('aynı kişinin tüm kayıtlar birlikte', 'aynı kişinin bütün kayıtları birlikte'),
    ('aynı kişinin tüm servisler birlikte', 'aynı kişinin bütün servisleri birlikte'),
    ('aynı kişinin tüm siparişler birlikte', 'aynı kişinin bütün siparişleri birlikte'),
    ('aynı kişinin tüm çağrılar birlikte', 'aynı kişinin bütün çağrıları birlikte'),
]


def kucuk(x):
    return x.replace('I', 'ı').replace('İ', 'i').lower()


# genel soru -> aynı sayfadaki başka bir soruda bu kalıp varsa genel soru çıkar
GENEL = {
    'Resmi muhasebe ve e-fatura yerine geçer mi?': r'resmi muhasebe',
    'Müşteri borcunu nasıl izlerim?': r'borc|borç',
    'Ödeme ve borç takibi nasıl yapılır?': r'borc|borç|tahsil|ödeme',
    'Personel primi hesaplanır mı?': r'prim',
    'Çalışanlarımı ekleyebilir miyim?': r'çalışan|personel|usta|ekib|ekip|teknisyen',
    'Sitedeki formdan gelen talepler nereye düşer?': r'talep|taleb|form',
    'Sitedeki yazı ve resimleri ben değiştirebilir miyim?': r'fotoğraf|resim|görsel',
    'Evrak ve belge takibi var mı?': r'evrak|belge|kontrol',
    'Müşteriye bilgi mesajı gönderilebilir mi?': r'mesaj|sms|whatsapp|haber verili',
    'Müşteriye mesaj gönderebilir miyim?': r'mesaj|sms|whatsapp|haber verili',
    'Evrak ya da kontrol listesi var mı?': r'evrak|kontrol',
    'Deneme var mı?': r'deneme|denemek|ücretsiz',
    'Denemek ücretli mi?': r'deneme|denemek|ücretsiz',
}

DET = re.compile(r'<details class="sssd"><summary>(.*?)</summary>.*?</details>', re.S)
LD = re.compile(r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)


def cikarilacak(sorular):
    out = set()
    for q in sorular:
        if q in GENEL and q not in out:
            pat = re.compile(GENEL[q])
            if any(o != q and o not in out and pat.search(kucuk(o)) for o in sorular):
                out.add(q)
    return out


def isle(t):
    for a, b in DUZ:
        t = t.replace(a, b)
    t = re.sub(r'(Her kaydın|Bir kaydın|Kaydın) tutarı “([^”]+)” kalemine yazılır\.', r'\1 hesabında “\2” satırı bulunur.', t)
    # tek kalemli hesaplarda "şu kalemlerden oluşur: X." yerine düzgün cümle
    t = re.sub(r'(Her kaydın|Bir kaydın|Kayıt) tutarı şu kalemlerden oluşur: ([^,.<"]+?)\.',
               lambda m: m.group(0) if ' ve ' in m.group(2) else
               '%s hesabında “%s” satırı bulunur.' % ('Kaydın' if m.group(1) == 'Kayıt' else m.group(1), m.group(2)[0].upper() + m.group(2)[1:]), t)
    sorular = [html.unescape(m.group(1)) for m in DET.finditer(t)]
    for m in LD.finditer(t):
        try:
            d = json.loads(m.group(2))
        except Exception:
            continue
        for x in (d if isinstance(d, list) else [d]):
            if isinstance(x, dict) and x.get('@type') == 'FAQPage':
                sorular += [e.get('name', '') for e in x.get('mainEntity', []) if e.get('name') not in sorular]
    sil = cikarilacak(sorular)
    if sil:
        t = DET.sub(lambda m: '' if html.unescape(m.group(1)) in sil else m.group(0), t)

        def ld(m):
            try:
                d = json.loads(m.group(2))
            except Exception:
                return m.group(0)
            def tem(x):
                if isinstance(x, dict) and x.get('@type') == 'FAQPage':
                    x['mainEntity'] = [e for e in x.get('mainEntity', []) if e.get('name') not in sil]
                return x
            d = [tem(x) for x in d] if isinstance(d, list) else tem(d)
            return m.group(1) + json.dumps(d, ensure_ascii=False) + m.group(3)
        t = LD.sub(ld, t)
    return t, len(sil)


if __name__ == '__main__':
    n = s = 0
    for f in sorted(glob.glob(os.path.join(S, '*.html'))):
        t = open(f, encoding='utf-8').read()
        y, k = isle(t)
        if y != t:
            open(f, 'w', encoding='utf-8').write(y); n += 1; s += k
    print('değişen sayfa:', n, 'çıkarılan genel soru:', s)
