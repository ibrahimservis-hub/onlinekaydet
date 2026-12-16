# -*- coding: utf-8 -*-
"""Otomatik site üretici: seçilen temaya firma profilini (logo, telefon, WhatsApp, adres, slider, hizmetler, SSS, bölgeler...)
yerleştirir ve temanın üst/alt bilgisiyle çok sayfalı site üretir. Veritabanı bilmez; saf fonksiyonlardır.

Tema yapısı (38 temada aynı): <body><input id=mn> + <div class="ed" data-nm="Menü|Mobil menü|...|Alt bilgi|Mobil bar"> blokları + <script>.
"""
import html as _h
import re, json

_TR = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
E = _h.escape

SECTORS = {
    "kombi": "Kombi", "klima": "Klima", "beyaz_esya": "Beyaz eşya", "bilgisayar": "Bilgisayar",
    "elektrik": "Elektrik", "elektronik": "Elektronik", "guvenlik": "Güvenlik sistemi", "tesisat": "Tesisat",
}

DEFAULTS = {
    "kombi": {
        "services": [("Yıllık kombi bakımı", "Kombinizin yanma ve emniyet kontrollerini yapar, filtre ve eşanjörü temizler, ölçüm sonuçlarını size anlatırız."),
                     ("Kombi arıza tespiti ve onarım", "Ekrandaki hata kodunu okur, arızayı yerinde bulur, değişecek parça varsa fiyatını önceden söyleriz."),
                     ("Petek temizliği", "Isınmayan veya geç ısınan petekleri cihazla temizler, sistem dengesini ayarlarız."),
                     ("Kombi montajı ve yer değişimi", "Yeni kombinizi kurar, baca ve gaz bağlantılarını kurallara uygun yapar, çalıştırıp teslim ederiz."),
                     ("Su basıncı ve kaçak kontrolü", "Basınç düşmesi, su kaçağı ve genleşme tankı sorunlarını bulur ve giderir.")],
        "faq": [("Kombi bakımı yılda kaç kez yapılmalı?", "Yılda bir kez, kış başlamadan önce yaptırmanızı öneririz."),
                ("Hata kodu veren kombi ne zaman gelmeli?", "Kodu söylemeniz yeterli; telefonla ön bilgi verir, uygun saat için randevu oluştururuz."),
                ("Fiyatı önceden öğrenebilir miyim?", "Arıza tespitinden sonra yapılacak işlemi ve ücreti size söyler, onayınızı alırız.")],
    },
    "klima": {
        "services": [("Klima montajı", "Duvara uygun yer seçer, bakır tesisatı ve drenajı düzgün çeker, vakumlayıp çalıştırarak teslim ederiz."),
                     ("Klima bakımı ve temizliği", "İç ve dış ünite temizliği, filtre ve gaz basıncı kontrolü yapılır."),
                     ("Klima arıza onarımı", "Soğutmama, su damlatma, ses ve açılmama sorunlarını yerinde tespit edip onarırız."),
                     ("Gaz dolumu", "Gaz kaçağını bulur, onarır ve cihaza uygun gazı ölçülü şekilde doldururuz."),
                     ("Söküm ve yer değişimi", "Klimanızı söker, yeni yerine monte eder ve çalıştırırız.")],
        "faq": [("Klima bakımı ne zaman yapılmalı?", "Sezon başlamadan önce yılda bir kez yaptırmanızı öneririz."),
                ("Montaj ne kadar sürer?", "Standart bir montaj çoğunlukla birkaç saat içinde tamamlanır; tesisat uzunluğuna göre değişir."),
                ("Fiyatı önceden öğrenebilir miyim?", "Keşif sonrası yapılacak işlemi ve ücreti önceden söyleriz.")],
    },
    "beyaz_esya": {
        "services": [("Çamaşır makinesi tamiri", "Su almama, sıkma ve ses sorunlarını yerinde tespit edip onarırız."),
                     ("Bulaşık makinesi tamiri", "Yıkamama, su boşaltmama ve kapı sorunlarında hızlı servis veririz."),
                     ("Buzdolabı tamiri", "Soğutmama, buzlanma ve ses sorunlarının nedenini bulur ve gideririz."),
                     ("Kurutma makinesi ve fırın servisi", "Isınmama ve program hatalarını kontrol eder, gerekirse parça değişimi yaparız."),
                     ("Yedek parça temini", "Cihazınıza uygun yedek parçayı temin eder ve takarız.")],
        "faq": [("Tamir mi yeni cihaz mı almalıyım?", "Arıza tespitinde tamirin değip değmeyeceğini açıkça söyleriz."),
                ("Servis ücreti nasıl belirleniyor?", "Arıza tespitinden sonra parça ve işçilik için net fiyat veririz."),
                ("Her marka için servis veriyor musunuz?", "Yaygın tüm markalar için hizmet veriyoruz; cihaz modelinizi telefonda söylemeniz yeterli.")],
    },
    "bilgisayar": {
        "services": [("Bilgisayar ve laptop tamiri", "Açılmama, yavaşlık, ekran ve klavye sorunlarını inceler ve onarırız."),
                     ("Format ve program kurulumu", "Verilerinizi yedekleyerek temiz kurulum yapar, gerekli programları yükleriz."),
                     ("Virüs ve yavaşlık temizliği", "Zararlı yazılımları temizler, bilgisayarınızı eski hızına yaklaştırırız."),
                     ("Veri kurtarma", "Silinen veya erişilemeyen dosyalarınızı kurtarmayı deneriz."),
                     ("Ağ ve modem kurulumu", "Ev ve ofis internet ağınızı kurar, çekim sorunlarını gideririz.")],
        "faq": [("Verilerim silinir mi?", "İşleme başlamadan önce yedek alınır; sizin onayınız olmadan veriye dokunulmaz."),
                ("Onarım ne kadar sürer?", "Basit işlemler aynı gün biter; parça gerektiren işlerde süreyi önceden söyleriz."),
                ("Fiyatı önceden öğrenebilir miyim?", "İnceleme sonrası yapılacak işlemi ve ücreti yazılı olarak bildiririz.")],
    },
    "elektrik": {
        "services": [("Elektrik arıza onarımı", "Sigorta atması, kaçak akım ve priz sorunlarını yerinde bulur ve gideririz."),
                     ("Pano ve sigorta düzenleme", "Eski panoları yeniler, topraklama ve kaçak akım rölesi bağlarız."),
                     ("Aydınlatma montajı", "Avize, spot ve dış aydınlatmayı projeye uygun şekilde kurarız."),
                     ("Priz ve anahtar değişimi", "Yıpranmış priz ve anahtarları güvenli şekilde yeniler."),
                     ("Kablo ve tesisat yenileme", "Ev ve iş yeri tesisatını yenilemek için keşif yapar, fiyat veririz.")],
        "faq": [("Sigorta sürekli atıyor, ne yapmalıyım?", "Cihazları fişten çekip bizi arayın; nedenini yerinde tespit ederiz."),
                ("Acil arızaya geliyor musunuz?", "Çalışma saatlerimiz içinde en kısa sürede ekip yönlendiririz."),
                ("Fiyatı önceden öğrenebilir miyim?", "Keşif sonrası yapılacak işin fiyatını önceden söyleriz.")],
    },
    "elektronik": {
        "services": [("Televizyon tamiri", "Görüntü, ses ve açılmama sorunlarını inceler ve onarırız."),
                     ("Anakart ve kart tamiri", "Elektronik kartlarda arıza tespiti yapar ve parça düzeyinde onarırız."),
                     ("Küçük ev aleti tamiri", "Süpürge, ütü, mikser gibi cihazların arızalarını gideririz."),
                     ("Ses sistemi ve uydu kurulumu", "Ses sistemlerini ve uydu çanağını kurar, ayarlarını yaparız."),
                     ("Yedek parça temini", "Cihazınıza uygun elektronik parçayı temin eder ve takarız.")],
        "faq": [("Tamir edilemeyen cihaz oluyor mu?", "Tamiri değmeyen cihazları baştan açıkça söyler, gereksiz ücret almayız."),
                ("Arıza tespiti ücretli mi?", "İnceleme sonrası ücret konusunda önceden bilgi veririz."),
                ("Onarım süresi nedir?", "Basit arızalar aynı gün biter; parça bekleyen işlerde süreyi bildiririz.")],
    },
    "guvenlik": {
        "services": [("Güvenlik kamerası kurulumu", "Evinize veya iş yerinize uygun kamera sistemini keşif yaparak kurarız."),
                     ("Alarm sistemi kurulumu", "Hırsız ve yangın alarmı sistemlerini kurar, telefonunuza bağlarız."),
                     ("Kamera ve kayıt cihazı bakımı", "Mevcut sisteminizin görüntü ve kayıt sorunlarını giderir, bakımını yaparız."),
                     ("Kartlı geçiş ve diyafon", "Kapı kontrol, kartlı geçiş ve diyafon sistemleri kurarız."),
                     ("Uzaktan izleme ayarı", "Kameralarınızı telefonunuzdan izleyecek şekilde ayarlarız.")],
        "faq": [("Kamera görüntüleri ne kadar saklanır?", "Kayıt süresi disk kapasitesine ve kamera sayısına göre değişir; kurulumda hesaplayıp söyleriz."),
                ("Keşif ücretli mi?", "Keşif ve fiyat bilgisi için bizi arayın; ayrıntıyı telefonda söyleyelim."),
                ("Mevcut sistemime ekleme yapılır mı?", "Uyumlu olduğu sürece mevcut sisteme kamera ve cihaz ekleyebiliriz.")],
    },
    "tesisat": {
        "services": [("Su kaçağı tespiti", "Duvar ve zemin içindeki kaçakları cihazla bulur, kırmadan müdahale etmeye çalışırız."),
                     ("Tıkanıklık açma", "Lavabo, klozet ve gider tıkanıklıklarını makineyle açarız."),
                     ("Musluk ve batarya değişimi", "Damlatan veya bozulan armatürleri yeniler."),
                     ("Petek ve kombi tesisatı", "Isıtma tesisatını yeniler, petek ve boru değişimi yaparız."),
                     ("Banyo ve mutfak tesisatı", "Yenileme sırasında su ve gider hatlarını düzenleriz.")],
        "faq": [("Su kaçağını duvarı kırmadan bulabilir misiniz?", "Cihazla yerini belirleriz; kırma gerekiyorsa en küçük alanda çalışırız."),
                ("Acil tıkanıklığa gelir misiniz?", "Çalışma saatlerimiz içinde en kısa sürede ekip yönlendiririz."),
                ("Fiyatı önceden öğrenebilir miyim?", "Yerinde inceleme sonrası işin ücretini önceden söyleriz.")],
    },
}

import sektor_ek as _sek
for _k, _v in _sek.NEW.items():
    SECTORS[_k] = _v["name"].split(" &")[0]
    DEFAULTS[_k] = {"services": list(_v["site"]["services"]), "faq": list(_v["site"]["faq"])}

LINK_ICON = {"instagram": "Instagram", "facebook": "Facebook", "x": "X", "youtube": "YouTube", "tiktok": "TikTok", "linkedin": "LinkedIn"}


_SVG = {
 "instagram": '<img src="data:image/webp;base64,UklGRlQNAABXRUJQVlA4WAoAAAAQAAAAXwAAXwAAQUxQSEMCAAABoAVtmyHJ+jJzbdu2jTte2bbt3WPbtm3bNmqObdunMv//W/Z2RP+XJ05ExASg0BAA9Ft38gvvsDT/yR49YWo7VERwKK4Dqiy4/TeW+HfXzakKhGK4gFkHfExSkmipiCQh+enacijn9sc5jx6vkpKUJa4pka+NAIIrDMCinFFpokTy6H61UHD5BtUvIYVmivK5Zg3KFVK58z2MSksjPxhdwe3Dlat4A3MaG/l4g0puL87XOoeR5kY+1CBU2KMcljCqPcx5OqoBcKj3lQotTjoWHvDVz2KkycL3q3vn3ZAkahMTl6NcwMWMNOutKg6NflW1isI1DlsZaXbUh4GnNNlF/tm+ya9Uw4QLxlFpeOLZxzFZJnzufNuUPz5KsYzkm9bp69Yx+99nZea9at6nVOPsV/P++/kv6zSj2MZXbFP+eDmTZcLnDrEt8fI+SsuFM6t/TLFL+U0N3KzRrsgrgQkUu4RD4cu/osmqpG82LBcwmWZFzixXDh73M9mU+JJ3gPetvxexSNOv/ap6AAFjGC3KubJ8bTgA5XAYc3tyXlnZY+8BtzK3JvL+Cs7tw4VK1zGJJZp4ThPnsW/n3PFktCOS1wMOhTqPqR+RyYak/GVrjWoe+xlQ58ScjFJqEpV67dCAIgag++0kKUmKrCRVRFR1D9mTFNF9iKREkg8NB8q5IsAFYPChr+Us6fT6OVMro5xDkb0DQteF59+fvZ4V8z2S72Zl2fdf/ch/4m9ZWZa9xd+y7BfyT5Ly1uvXbOhXDggBBQMAVlA4IOoKAACwLQCdASpgAGAAPjEWikOiISETmQS4IAMEtjQ4Iwsf3Wvm/47fkz8k9P/qv3r/H74m9HcTLtP/Uf3H9tf6l8HPVJ+bf1T+AP9Qf8t/bPxg7tXmx/Yj/W/4b3evQX/g/UA/tP9d6zn0CP1f9LT9ufhK/cz9r/Zg/73WAaoHxk+/dL55/9ucoD+U/UfSGf5F/jfmA0QLvZ/oOMjvUftVx5VAD8tf8H7jvj0/1/8n6Hvnr/nf4H4CP5b/Sf9B/bv3q+I319fsZ7DP6kh2x/hgSr83GEavGicU34Dv/ZKn/j9HbmaUwzxrr0dcN19YbG0dtdhH2KqOoYDyiIpe4ho4seLKgGSfSKoRjj/KddSZKCzhhboJWmWTijMrw4iMe/XaE9MATqKSODArWSdUU3tbdgPxayS93jYQnsLMrWc3wEAw3Ai3vutVkI7dyTFPgIbLWm9yIIEJFXxblayTPNpuliFIrZjZ1ydJTXW+kHuoPgw7dxE8a7DbgAD+/qxoki6DalCHgK9IxA6sitxsbF7ERfqdM/+vUrTIT+qmkAVNUMAfjav96+qcKDMc/CuWiiYfIO42F/atYl/26KTPzseUOp+rgU1QCShuZ6UYcqWrhoAOBHDYkJ7h5hAHhzuufLuofuq6aUUl4zZHh1zMLy7+7USsgfDuoo03AdcaT2/NOrm4YxCo1FzT5UytCL2ZxNndrV2l1+DmZ/SG5SsgfX0TsJHUR1KgPJ9078jE+v9eroeo24s9ozZb4B4jWmDalKq62Njl2SjjJwOGi3vUHECKRwn2wnuyJ8pg9zwCMW7lUKLxGAZg2iWD3H2ABRF3E6J+r/KSiUkBmcCiySdcjCTfLgAYMVGMWDjWzzevxVXMNl766cxnovJ1An6D39+dhJUNscLWGnu3q9pjmb+//tu5w8LoxN5BRbkqW9x6lWHD/RQ8nI0fVJdPsIExrkeZ1H9juFw2koo/3Ahn8hX/4xxF2QreZ/XZ7Si5FvFU/Ua9s5i4mL137mCYxmwdGwD/KWXd9XZEff7Xx8Fg4kzEVWmf2KlMO18yE+ADXT8w/o8DsufFYr4HCOrVhZeNBPDkN/lPivk3xuJXH4c223BjNHmf8YeZZyLxwSU3UYNJj7F7Sbq3f1c+e3LZo9sKcebpngWq75bksEsSjdZ/3RJ7ZPkZP6ZcLmY1hGhfBILA45C72WJ40qHozFXrdwO5JY9QK+dhEI+8s/Of06e8W8nGmAdd/EgllKvovWc0Ha6qg8MnMOrEfNjqnAyRsAGAbOzfbAhTO3XO6YKjey+KgKBmChvBIwGEJoAYEiW37lbxgOYtEKJvld/33qrkliDffM8W2OLZb6SA5U/0p/+f8hslB6GQdv38OG0KieQYPPiN0Nz0u5LmgcFj60xqrsrrB4/uzGC99FKUVaH73b2/PfZtg60Bm32+lCgQ853lKeR4MsGZ8/JxxSv8NGMDRz8x7kktE9uS1oZvo4W9LSScEp11H/8ay3lsilAN6QZ4gjIW4R9nZoA35RFD8dU2uNJti0vumjav3wcr5Qnr4B7m//36yIKRFrpSxaLzj+McDDSMtk50EpHyJRKD8XZe3Y1swYYkJoPV1N9LQb6/xARZBLdUEsxJ5mg3NakJ/HUjhWIZwj3lRLJJ29GALUTlD1txRZ2l7KSwVazKshLGZsOJlEf2Dkm6ezG6SHOQrysm9ff5kOzr/4mPjs/G1J4V4PK3f4Ylv/0Bvw4pK8zEk9GIhpC8eBdhL2Pmf/O3R8k+UrQdghVF/2Jz3PwUHv+dDQTh2fQtPfHCvdDEB/2FAfbxL/McwPnAc4/NkU0wSGtSPyzx35GgQN5TmZmlOwpu4e+Fn/fubH6avwyo4AvzXCPff2GeRqn11DbxTjspzut/InRDirU2B2QMnj/IXW6N3ijs4QM68Xsu81/5KAcbIIBaJcqujHL8fX/hbfNdwseuFHiVe8vrym1gFu21idASfAYliivCD8p/Nurfci64nxIqLRfsWO/DCxbmA/T2tbsi+GjSa33GxIhdSbPg5c/gBN9PSea/j58uf4ipnfmJL+cvDA+x9qgb6U7gp3xCTukiDXVqkhjKLl8RKUEGVjwKr0pMQlEmOZccDy9O8IF0KKyQXAP+ny1TGRQE3YHP+iYlNYqkL63kapLw0xjUyOvgKGaRVwGLCGAnB5t0SUdRhzZmqcbhug6D5KZoAvDb6fI+8r+LwtCtufS1ZW7l1oNPwhfi7tzng1gCzxpq32l0Bb6qblOzqdzx7mVFmgB4/kTmlR3ZsQh9uHczXO62+SBbTAizVMFn6/263VHs6Q9beIX87p5O3ZryhbOv+hDWzQFT6FxGkuxcyrhT61r1MqhjyhQvU942vPxYoz7F74k1DsBcL8VDRkHTFIOUaLjothdtJDBOR9HS34Kd7omAdvQm/O4rsvqLpLncGWZSPQIJQp6ruAJ0OykNupTYZPHTaovgJ8KnRUF0VlMKsmS4CfJL0kIJPmT3MaaCXRvD6xJnP7m3oFys6oz/nGJvgqjOldcVcoJ2eELGONFHgmSysVJfzm2xLr516UIFLBveY3xqBne8pRTHbmOLi/Z4GmIXVVhehokou0UwrIEUUdB6Hst60tk6gvRKh7Dy4X5I3H4oAgwy+HfpiwkaUiH+zt0Acj3lVBZJp2dZE4IHfY30taioYS3dYm3e9kAoJMDlwbUj4PDYZOzxmgG93ArUYVNoPL2Rr7ZxIM5goq8PylKZzeG2xGWAjRPQ7aq3zjk8FRUKV/McQrHfDXRSDZKuT+RJdycOzTKd+gtLpBpDJhZBziG7pKPaQGY0J0q8F/lGH6BR/74aeLd7oEWAZf2kTJJaI5/n7/FDXLUFMbOOZcD+R4JjUapX9NVH5FBgXh5dPJPlRTBFdPNSNqFFgPE90ZVloBoOsRcy6skcb0QYytxCRxY52wM4rzlUbLCNIMtbIY8Y5fSNBUOze1G8t5mOYShHX6fEx0hRngrMat/S7Hr9N6LEk1z3pnA1bjAubQfCHZXiQnkBfvLdbUVQUpqzItsOOR/BawJP/zq0IylDzBO5zEjjjQYsYYqrmWSVfFmTWnWWMXWCgM5CBmVfDp0wHExxus3gdadaBxSzVRuzgZ9uwJTL+8r7Fn9GcXrAt2RumcGFSEWSId0Z1Y8JPOdSiIeSlegm9TxxefO0RyCSEpSZeR69tvmbf688XQgvU4ql7TJF7oRxY3xNZqe7JwGLwATl9+Ai3sxxqt3D1f/Jnfik5gkIu8rBbcz//QAt5QkvuuJesBN11YNEopueMxQS7zlzj742oLl0pYtoZxJum9edjfozrg3GIH0BN/TwQpjRbWtFD8Vj27XA3C2qCviMLL6maBoRM7mcoQHdksC2qftJTFSQt8F43i1EdFVDu5VafhZlew+kaxAJDrtMyDPow41CRwNSUuqbcYOcAevRQeFSbo4ntThb1Yi7m/dcE7QjlRSjY48WM/c3dvuMfGI7O5XGKNTUPnpsZziHln9by1e+ZOiY/3hlmzu9tziV9xSquntho7amN9Nf3muVdOYD/rMCJkby6G56+zxNT8oQfP/8VoMZA3S1gMzhimu8aLQPiTkLpnnYCBX0sFHpkLgZI8cf054df4Edv5fdrOxiGtUFL7UPHaG5Xb/0an0gbW44L80D4Mn4RilqON3j3zjgCaBZ5lnVzrxqB9comScgTEnCSp5nJEGzDo8gvq4MfNuvuj2ypbtRAAAA" width="24" height="24" alt="">',
 "facebook": '<svg viewBox="0 0 24 24" width="22" height="22" fill="#0866FF" aria-hidden="true"><path d="M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"/></svg>',
 "x": '<svg viewBox="0 0 24 24" width="22" height="22" fill="#000" aria-hidden="true"><path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"/></svg>',
 "youtube": '<img src="data:image/webp;base64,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" width="24" height="24" alt="">',
 "tiktok": '<svg viewBox="0 0 24 24" width="22" height="22" fill="#000" aria-hidden="true"><path d="M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"/></svg>',
 "linkedin": '<svg viewBox="0 0 24 24" width="22" height="22" fill="#0A66C2" aria-hidden="true"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg>',
 "whatsapp": '<svg viewBox="0 0 24 24" width="22" height="22" fill="#25D366" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>',
}


def social_urls(ctx):
    soc = ctx["p"].get("social") or {}
    out = []
    if ctx.get("demo") and not any(str(v or "").strip() for v in soc.values()):
        return [("instagram", "Instagram", "#"), ("youtube", "YouTube", "#"), ("facebook", "Facebook", "#"), ("whatsapp", "WhatsApp", "#")]
    for k, lab in LINK_ICON.items():
        u = str(soc.get(k) or "").strip()
        if u:
            if not re.match(r"https?://", u):
                u = "https://" + u.lstrip("/@")
            out.append((k, lab, u))
    return out


def social_html(ctx):
    items = social_urls(ctx)
    if not items:
        return ""
    return '<div class="spx-soc">%s</div>' % "".join(
        '<a href="%s" target="_blank" rel="noopener" aria-label="%s" title="%s">%s</a>' % (E(u), lab, lab, _SVG[k]) for k, lab, u in items)


def slugify(s, n=40):
    s = re.sub(r"[^a-z0-9]+", "-", str(s or "").translate(_TR).lower()).strip("-")
    return (s[:n].strip("-")) or "sayfa"


def digits(s):
    return "".join(c for c in str(s or "") if c.isdigit())


def phone10(s):
    d = digits(s)
    return d[-10:] if len(d) >= 10 else ""


def phone_fmt(d10):
    return "0%s %s %s %s" % (d10[:3], d10[3:6], d10[6:8], d10[8:])


def paras(s):
    parts = [p.strip() for p in re.split(r"\n\s*\n|\r\n\s*\r\n", str(s or "")) if p.strip()]
    if len(parts) <= 1:
        parts = [p.strip() for p in str(s or "").split("\n") if p.strip()]
    return "".join("<p>%s</p>" % E(p) for p in parts)


def effective(profile, sector):
    """Profilde boş bırakılan yerleri sektör varsayılanlarıyla doldurur."""
    p = dict(profile or {})
    d = DEFAULTS.get(sector) or DEFAULTS["tesisat"]
    sv = [s for s in (p.get("services") or []) if (s.get("t") or "").strip()]
    p["services"] = sv or [{"t": a, "d": b} for a, b in d["services"]]
    fq = [f for f in (p.get("faq") or []) if (f.get("q") or "").strip()]
    p["faq"] = fq or [{"q": a, "a": b} for a, b in d["faq"]]
    p["regions"] = [r.strip() for r in (p.get("regions") or []) if str(r).strip()][:12]
    p["noun"] = SECTORS.get(sector, "Teknik")
    return p


def page_index(ctx, all_=False):
    """Üretilen sayfa listesi: [{slug,title,kind,nav}]. all_=True ise gizlenenler de gelir (yönetim ekranı için; 'hidden' alanı ile)."""
    p = ctx["p"]
    off = set(p.get("menu_off") or [])
    hid = set(p.get("hidden_pages") or [])
    out = [{"slug": "hakkimizda", "title": "Hakkımızda", "kind": "about", "nav": True},
           {"slug": "hizmetlerimiz", "title": "Hizmetlerimiz", "kind": "services", "nav": True}]
    if p.get("gallery"):
        out.append({"slug": "galeri", "title": "Galeri", "kind": "gallery", "nav": True})
    out.append({"slug": "nasil-calisiyoruz", "title": "Nasıl Çalışıyoruz", "kind": "process", "nav": False})
    out.append({"slug": "sss", "title": "Sık Sorulan Sorular", "kind": "faq", "nav": True})
    if p["regions"]:
        out.append({"slug": "hizmet-bolgeleri", "title": "Hizmet Bölgeleri", "kind": "regions", "nav": False})
    out.append({"slug": "iletisim", "title": "İletişim", "kind": "contact", "nav": True})
    seen = {x["slug"] for x in out}
    for i, s in enumerate(p["services"]):
        sl = "hizmet-" + slugify(s["t"], 34)
        while sl in seen:
            sl += "-%d" % (i + 2)
        seen.add(sl)
        out.append({"slug": sl, "title": s["t"], "kind": "service", "idx": i, "nav": False})
    for i, r in enumerate(p["regions"]):
        sl = "bolge-" + slugify(r, 30)
        while sl in seen:
            sl += "-%d" % (i + 2)
        seen.add(sl)
        out.append({"slug": sl, "title": ("Teslimat bölgesi: %s" % r) if _satis(ctx) else "%s %s Servisi" % (r, ctx["p"]["noun"]), "kind": "region", "idx": i, "nav": False})
    for i, x in enumerate(p.get("extra_pages") or []):
        if x.get("slug") and x["slug"] not in seen:
            seen.add(x["slug"])
            out.append({"slug": x["slug"], "title": x.get("title") or x["slug"], "kind": "custom", "idx": i, "nav": bool(x.get("menu", True))})
    for x in out:
        if x["slug"] in off and x["kind"] != "custom":
            x["nav"] = False
        x["hidden"] = x["slug"] in hid
    return out if all_ else [x for x in out if not x["hidden"]]


# ------------------------------------------------------------------ tema yapısı
_ED = re.compile(r'<div class="ed" data-nm="([^"]*)"[^>]*>')


def split_blocks(h):
    ms = list(_ED.finditer(h))
    if len(ms) < 3:
        return None
    pre = h[:ms[0].start()]
    blocks = []
    end = len(h)
    for i, m in enumerate(ms):
        if i + 1 < len(ms):
            end = ms[i + 1].start()
        else:
            s = h.find("<script", m.end())
            end = s if s > 0 else (h.rfind("</body>") if h.rfind("</body>") > 0 else len(h))
        blocks.append([m.group(1), h[m.start():end]])
    return pre, blocks, h[end:]


def join_blocks(pre, blocks, tail):
    return pre + "".join(b[1] for b in blocks) + tail


CSS = """<style data-spx-auto>
.spx-off{display:none!important}
.spx-logo{height:42px;width:auto;max-width:200px;object-fit:contain;display:block}a.lg:has(.spx-logo){display:inline-flex!important;align-items:center;gap:10px}
.spx-sl{position:relative;overflow:hidden;background:var(--dk,#111)}
.spx-sl-t{position:relative;aspect-ratio:16/6;min-height:240px;max-height:620px}
.spx-s{position:absolute;inset:0;opacity:0;transition:opacity .7s ease;pointer-events:none}
.spx-s.on{opacity:1;pointer-events:auto}
.spx-s img{width:100%;height:100%;object-fit:cover;display:block}
.spx-s figcaption{position:absolute;inset:auto 0 0 0;padding:clamp(18px,4vw,46px) clamp(18px,5vw,64px) clamp(34px,5vw,56px);color:#fff;background:linear-gradient(to top,rgba(0,0,0,.66),rgba(0,0,0,0))}
.spx-s figcaption b{display:block;font:var(--hw,700) clamp(22px,4vw,42px)/1.1 var(--fd,inherit);letter-spacing:var(--ht,0)}
.spx-s figcaption span{display:block;margin-top:8px;max-width:640px;font-size:clamp(14px,1.6vw,18px);opacity:.92}
.spx-sl-d{position:absolute;left:0;right:0;bottom:14px;display:flex;justify-content:center;gap:8px;z-index:2}
.spx-sl-d button{width:11px;height:11px;border-radius:50%;border:0;padding:0;background:#fff;opacity:.45;cursor:pointer}
.spx-sl-d button.on{background:var(--ac);opacity:1;transform:scale(1.25)}
.spx-sl-a{position:absolute;top:50%;transform:translateY(-50%);width:46px;height:46px;border-radius:50%;border:0;background:rgba(0,0,0,.42);color:#fff;display:grid;place-items:center;cursor:pointer;z-index:2}
.spx-sl-a.p{left:12px}.spx-sl-a.n{right:12px}
@media(max-width:700px){.spx-sl-t{aspect-ratio:4/3}.spx-sl-a{width:40px;height:40px}}
.spx-ph{background:var(--sf);border-bottom:1px solid var(--ln);padding:clamp(44px,7vw,92px) 0 clamp(28px,4vw,52px)}
.spx-ph h1{margin:10px 0 0;font-family:var(--fd);font-weight:var(--hw);letter-spacing:var(--ht);font-size:clamp(30px,5vw,54px);line-height:1.1;color:var(--hc,var(--ink))}
.spx-ph p{margin:14px 0 0;max-width:660px;color:var(--mut);font-size:1.05rem}
.spx-ph .w.spx-phi{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:clamp(24px,4vw,64px);align-items:center}
.spx-hi{margin:0;border-radius:var(--r);overflow:hidden;aspect-ratio:4/3;background:var(--sf)}.spx-hi img{width:100%;height:100%;object-fit:cover;display:block}
.spx-hk{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:clamp(22px,4vw,56px);align-items:start}.spx-hk figure{margin:0;display:grid;gap:14px;aspect-ratio:auto;overflow:visible;border-radius:0}.spx-hk img{width:100%;border-radius:var(--r);display:block;aspect-ratio:4/3;object-fit:cover}
.spx-ki{padding:0;overflow:hidden}.spx-ki img{width:100%;aspect-ratio:16/10;object-fit:cover;display:block}.spx-ki b,.spx-ki span{padding-left:22px;padding-right:22px}.spx-ki b{margin-top:18px}.spx-ki span{padding-bottom:22px}
.spx-sv{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.8fr);gap:clamp(22px,4vw,56px);align-items:start}.spx-sv img{width:100%;border-radius:var(--r);display:block;aspect-ratio:4/3;object-fit:cover;position:sticky;top:96px}
@media(max-width:800px){.spx-ph .w.spx-phi,.spx-hk,.spx-sv{grid-template-columns:1fr}.spx-hi{order:-1;aspect-ratio:16/10}.spx-sv img{position:static}}
.spx-c{max-width:960px}.spx-c.wide{max-width:1180px}
.spx-c p{margin:0 0 16px;line-height:1.75;font-size:1.05rem}
.spx-c h2{font-family:var(--fd);font-weight:var(--hw);letter-spacing:var(--ht);font-size:clamp(22px,3vw,30px);margin:34px 0 12px}
.spx-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:18px}
.spx-k{display:block;background:var(--fbg,var(--sf));border:1px solid var(--ln);border-radius:var(--r);padding:22px;color:inherit;text-decoration:none;transition:transform .18s,border-color .18s}
.spx-k:hover{transform:translateY(-3px);border-color:var(--ac)}
.spx-k b{display:block;font-family:var(--fd);font-weight:var(--hw);font-size:1.15rem;margin-bottom:8px}
.spx-k span{display:block;color:var(--mut);line-height:1.6;font-size:.97rem}
.spx-gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}
.spx-gal img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:var(--r);display:block}
.spx-q{border:1px solid var(--ln);border-radius:var(--r);background:var(--fbg,var(--sf));margin:0 0 10px}
.spx-q summary{cursor:pointer;padding:18px 20px;font-weight:700;list-style:none}
.spx-q summary::-webkit-details-marker{display:none}
.spx-q summary:after{content:"+";float:right;font-size:1.3rem;line-height:1;color:var(--ac)}
.spx-q[open] summary:after{content:"–"}
.spx-q div{padding:0 20px 18px;color:var(--mut);line-height:1.7}
.spx-ct{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr);gap:28px;align-items:start}
@media(max-width:800px){.spx-ct{grid-template-columns:1fr}}
.spx-ct dl{margin:0}.spx-ct dt{font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;color:var(--mut);margin-top:18px}
.spx-ct dd{margin:4px 0 0;font-size:1.1rem}.spx-ct dd a{color:inherit}
.spx-ct iframe{width:100%;height:340px;border:0;border-radius:var(--r);background:var(--sf)}
.spx-cta{margin-top:40px;padding:clamp(24px,4vw,40px);background:var(--dk);color:#fff;border-radius:var(--r);display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:18px}
.spx-cta b{font-family:var(--fd);font-weight:var(--hw);font-size:clamp(20px,3vw,28px)}
.spx-cta .row{display:flex;flex-wrap:wrap;gap:10px}
.spx-cta .btn.o{background:transparent;color:#fff;border-color:#ffffff88}
.spx-fab{position:fixed;left:16px;bottom:16px;z-index:60;display:inline-flex;align-items:center;gap:8px;min-height:48px;padding:0 18px;border-radius:99px;background:var(--dk,#0a1f44);color:#fff;font:700 .92rem var(--fb,inherit);text-decoration:none;box-shadow:0 6px 20px #0003}
.spx-fl{display:flex;flex-wrap:wrap;gap:8px 18px;padding:18px 0;border-top:1px solid var(--ln);font-size:.92rem}
.spx-fl a{color:inherit;opacity:.85}
.spx-soc{display:flex;gap:6px;margin-left:auto}.spx-soc a{display:inline-flex;align-items:center;justify-content:center;width:40px;height:40px;border-radius:50%;border:1px solid var(--ln);background:#fff;opacity:1}.spx-soc a:hover{opacity:1;border-color:var(--ac,currentColor)}
.spx-rl{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
.spx-rl a{border:1px solid var(--ln);border-radius:999px;padding:8px 16px;color:inherit;text-decoration:none;font-size:.95rem}
.spx-rl a:hover{border-color:var(--ac);color:var(--ac)}
</style>"""

SLIDER_JS = ("<script data-spx-auto>(function(){var r=document.querySelector('.spx-sl');if(!r)return;var s=r.querySelectorAll('.spx-s'),d=r.querySelectorAll('.spx-sl-d button'),i=0,t;"
             "function g(n){i=(n+s.length)%s.length;for(var k=0;k<s.length;k++){s[k].classList.toggle('on',k==i);if(d[k])d[k].classList.toggle('on',k==i)}}"
             "function a(){clearInterval(t);if(s.length>1)t=setInterval(function(){g(i+1)},5200)}"
             "var p=r.querySelector('.p'),n=r.querySelector('.n');if(p)p.onclick=function(){g(i-1);a()};if(n)n.onclick=function(){g(i+1);a()};"
             "for(var k=0;k<d.length;k++)(function(k){d[k].onclick=function(){g(k);a()}})(k);g(0);a()})()</script>")

_CH_L = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>'
_CH_R = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>'


def slider_html(ctx):
    sl = ctx["p"].get("slides") or []
    if not sl:
        return ""
    figs = []
    for i, s in enumerate(sl):
        cap = ""
        if (s.get("t") or s.get("d")):
            cap = "<figcaption>%s%s</figcaption>" % (("<b>%s</b>" % E(s.get("t"))) if s.get("t") else "", ("<span>%s</span>" % E(s.get("d"))) if s.get("d") else "")
        figs.append('<figure class="spx-s%s" style="margin:0"><img src="%s" alt="%s"%s>%s</figure>' % (" on" if i == 0 else "", E(ctx["img"](s["k"])), E(s.get("t") or ctx["name"]), "" if i == 0 else ' loading="lazy"', cap))
    nav = ""
    if len(sl) > 1:
        nav = ('<button class="spx-sl-a p" aria-label="Önceki">%s</button><button class="spx-sl-a n" aria-label="Sonraki">%s</button><div class="spx-sl-d">%s</div>'
               % (_CH_L, _CH_R, "".join('<button aria-label="Slayt %d"></button>' % (i + 1) for i in range(len(sl)))))
    return '<div class="ed" data-nm="Slider"><section class="spx-sl" aria-label="Öne çıkanlar"><div class="spx-sl-t">%s</div>%s</section></div>' % ("".join(figs), nav)


# ------------------------------------------------------------------ ana sayfa
_ADDR = re.compile(r"(?:<br>)?Atatürk Cad\. No:12(?:(?:,| /| ·) (?!Hafta)[A-ZÇĞİÖŞÜ][a-zçğıöşü]+)?(?: · )?")
_HOURS = re.compile(r"Hafta içi 08:30 ?[–-] ?19:00")


def _off(m):
    t = m.group(0).replace("905320000000", "")
    return t.replace('class="', 'class="spx-off ', 1) if 'class="' in t else t[:-1] + ' class="spx-off">'


def _sector_links(ctx):
    import sektor_mod
    return sektor_mod.site_links(ctx.get("sector") or "")


PAGE_MAP = {"hizmet": "hizmetlerimiz", "surec": "nasil-calisiyoruz", "neden": "hakkimizda", "yorum": "hakkimizda",
            "once-sonra": "galeri", "bolge": "hizmet-bolgeleri", "sss": "sss", "iletisim": "iletisim", "hakkimizda": "hakkimizda"}


_MENU_SKIP = {"soc", "s", "mi", "pgs-none"}


def _nav_anchors(soup):
    out = []
    for a in soup.find_all("a", href=True):
        cls = set(a.get("class") or [])
        if cls & {"lg", "btn"} or not " ".join(a.get_text().split()):
            continue
        if any(set(par.get("class") or []) & _MENU_SKIP for par in a.parents):
            continue
        out.append(a)
    return out


def menu_items(*htmls):
    """Menü bloklarındaki bağlantılar: [{h, l}] (aynı adres tek kez)."""
    from bs4 import BeautifulSoup
    seen, out = set(), []
    for h in htmls:
        for a in _nav_anchors(BeautifulSoup(h or "", "html.parser")):
            k = a["href"]
            if k not in seen:
                seen.add(k)
                out.append({"h": k, "l": " ".join(a.get_text().split())[:60]})
    return out


def apply_menu(h, menu):
    """Menü düzenlemesi: bağlantı adını değiştirir, gizler, ek bağlantı ekler. Düzenleme yoksa HTML'e dokunmaz."""
    if not menu or not (menu.get("edits") or menu.get("extra") or menu.get("order")):
        return h
    import copy
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(h, "html.parser")
    ed = menu.get("edits") or {}
    anchors = _nav_anchors(soup)
    for a in anchors:
        e = ed.get(a["href"])
        if not e:
            continue
        if e.get("off"):
            par = a.parent
            (par if par.name == "li" and len(par.find_all("a")) == 1 else a).decompose()
        elif e.get("l"):
            a.string = e["l"]
    left = [a for a in anchors if a.parent is not None and not ed.get(a["href"], {}).get("off")]
    if left and menu.get("extra"):
        last = left[-1]
        for x in menu["extra"]:
            n = copy.copy(last)
            for k in ("data-pg", "class", "id", "onclick"):
                n.attrs.pop(k, None)
            if "class" in last.attrs and "l" in (last.get("class") or []):
                n["class"] = ["l"]
            n["href"] = x["h"]
            n.string = x["l"]
            if x["h"].startswith("http"):
                n["target"], n["rel"] = "_blank", "noopener"
            host = last.parent if last.parent.name == "li" else last
            if host.name == "li":
                li = copy.copy(host)
                li.clear()
                li.append(n)
                host.insert_after(li)
                host = li
            else:
                host.insert_after(n)
            last = n
    order = [o for o in (menu.get("order") or []) if isinstance(o, str)]
    if order:
        hosts = []
        for a in _nav_anchors(soup):
            if a.get("href") in order and not a.get("data-yx"):
                hosts.append((order.index(a["href"]), a.parent if a.parent.name == "li" and len(a.parent.find_all("a")) == 1 else a))
        if len(hosts) > 1:
            slots = []
            for _, el in hosts:
                m = soup.new_tag("x-slot")
                el.replace_with(m)
                slots.append(m)
            for m, (_, el) in zip(slots, sorted(hosts, key=lambda t: t[0])):
                m.replace_with(el)
    return str(soup)


def link_pages(h, idx, base="/", suffix=""):
    """Menü/alt bilgideki '#hizmet' gibi sayfa içi bağlantılar, o içeriğin kendi sayfası varsa o sayfaya gider (ana sayfada aşağı kaymaz)."""
    have = {x["slug"] for x in idx}
    return re.sub(r'href="#([a-z-]+)"', lambda m: ('href="%s%s%s"' % (base, PAGE_MAP[m.group(1)], suffix)) if PAGE_MAP.get(m.group(1)) in have else m.group(0), h)


def _linked(h, base="/", suffix=""):
    return set(re.findall(r'href="%s([a-z0-9-]+)%s"' % (re.escape(base), re.escape(suffix)), h))


def apply_profile(raw, th, ctx):
    """Ham tema HTML'ine firma bilgilerini yerleştirir (ana sayfa). Boş bırakılan bilgi temadan da kalkar."""
    h = raw.replace("__API_URL__", "/api").replace("__PORTAL_URL__", "#")
    if not ctx.get("demo"):
        h = re.sub(r'<span class="lm lm-tx lm-demo"[^>]*>.*?</span>', "", h)
        h = h.replace(" lm-demo", "")          # örnek logo yalnız tema vitrininde görünür; firma sitesinde harf işareti kalır
    h = re.sub(r"©\s*\d{4}\s[^<]*?·\s*Bu site OnlineKaydet ile yayınlanır", '<a href="https://onlinekaydet.com" target="_blank" rel="noopener" style="color:inherit">Bu site OnlineKaydet ile yayınlanır</a>', h)
    name = ctx["name"]
    if th and th.get("name") and name:
        name = _h.unescape(name)          # themes.json'da "&amp;" gibi kaçışlı ad iki kez kaçışlanmasın
        for v in {th["name"], E(_h.unescape(th["name"]))}:
            h = h.replace(v, E(name))
    d = phone10(ctx["tel"])
    w = phone10(ctx["p"].get("whatsapp")) or d
    if w:
        h = h.replace("wa.me/905320000000", "wa.me/90" + w)
    else:
        h = re.sub(r'<a\b[^>]*wa\.me/905320000000[^>]*>', _off, h)
    if d:
        h = h.replace("905320000000", "90" + d).replace("0532 000 00 00", phone_fmt(d))
    else:
        h = re.sub(r'<a\b[^>]*tel:\+?905320000000[^>]*>', _off, h)
        h = re.sub(r"\s*[·•|-]?\s*0532 000 00 00", "", h)
    h = h.replace("<br>Vergi No: [firma bilgisi]", "").replace("Vergi No: [firma bilgisi]", "")
    hours = ctx["p"].get("hours") or ""
    _hv = (lambda m: E(hours)) if hours else (lambda m: "")
    h = re.sub(r"<div>Cumartesi 09:00 ?[–-] ?17:00</div>|<div>Acil: 7/24</div>", "", h)
    for rx in (r"Hafta içi 08:30 ?[–-] ?19:00, cumartesi 09:00 ?[–-] ?17:00\. Acil çağrılar için 7/24 arayın\.",
               r"Hafta içi 08:30 ?[–-] ?19:00 · Cumartesi 09:00 ?[–-] ?17:00",
               r"Pzt[–-]Cmt 08:30[–-]19:00(?: · Acil için 7/24 arayın)?",
               r"Hafta içi 08:30 ?[–-] ?19:00"):
        h = re.sub((r"(?: · )?" if not hours else "") + rx, _hv, h)
    h = h.replace("Şu an arama alıyoruz · 7/24 acil hat", "Şu an arama alıyoruz")
    adr = ctx["p"].get("address") or ""
    h = _ADDR.sub(lambda m: (E(adr) + (" · " if m.group(0).endswith(" · ") else "")) if adr else "", h)
    if ctx.get("logo"):
        img = '<img class="spx-logo" src="%s" alt="%s">' % (E(ctx["logo"]), E(name))
        h = re.sub(r'(<(?:a|div) class="lg[^"]*"[^>]*>)<span class="lm[^"]*">[^<]*</span>', lambda m: m.group(1) + img, h)
        if "spx-logo" not in h:
            h = re.sub(r'(<a class="lg[^"]*"[^>]*>)(<span class="ln">)', lambda m: m.group(1) + img + m.group(2), h)
        if "spx-logo" not in h:                                   # <a class="lg">Firma adı</a> biçimindeki temalar (Kuaför 5-10 vb.)
            def _lg(m):
                return m.group(1) + img + ("" if ctx["p"].get("logo_only") else '<span class="ln">' + m.group(2) + "</span>") + "</a>"
            h = re.sub(r'(<a class="lg[^"]*"[^>]*>)((?:(?!</a>).)*)</a>', _lg, h, count=1, flags=re.S)
        if ctx["p"].get("logo_only"):
            h = re.sub(r'(<img class="spx-logo"[^>]*>)<span class="ln">[^<]*</span>', r"\1", h)
    if ctx["p"].get("slogan"):
        h = re.sub(r"(<section class=\"hr[^>]*>.*?<h1[^>]*>).*?(</h1>)", lambda m: m.group(1) + E(ctx["p"]["slogan"]) + m.group(2), h, count=1, flags=re.S)
    parts = split_blocks(h)
    if not parts:
        return h
    pre, blocks, tail = parts
    idx = page_index(ctx)
    navs = [x for x in idx if x["nav"]]
    for b in blocks:
        if b[0] in ("Menü", "Mobil menü", "Alt bilgi"):
            b[1] = link_pages(b[1], idx, ctx.get("page_base", "/"), ctx.get("page_suffix", ""))
    pb, ps = ctx.get("page_base", "/"), ctx.get("page_suffix", "")
    for b in blocks:
        if b[0] == "Menü":
            nv = "".join('<a href="%s%s%s">%s</a>' % (pb, x["slug"], ps, E(x["title"])) for x in navs[:2] if x["slug"] not in _linked(b[1], pb, ps))
            nv += "".join('<a href="%s%s%s">%s</a>' % (pb, h.lstrip("/"), ps, E(l)) for h, l in _sector_links(ctx) if h not in b[1])
            if nv and 'class="top"' in b[1] and "</ul>" in b[1]:            # sinematik temalar: bağlantılar listenin içine (mobilde tam ekran menüye de girer)
                b[1] = b[1].replace("</ul>", re.sub(r"(<a [^>]*>.*?</a>)", r"<li>\1</li>", nv) + "</ul>", 1)
            else:
                b[1] = b[1].replace("</nav>", nv + "</nav>", 1) if "</nav>" in b[1] else b[1]
        elif b[0] == "Mobil menü":
            nv = "".join('<a href="%s%s%s">%s</a>' % (pb, x["slug"], ps, E(x["title"])) for x in navs if x["slug"] not in _linked(b[1], pb, ps))
            nv += "".join('<a href="%s%s%s">%s</a>' % (pb, h.lstrip("/"), ps, E(l)) for h, l in _sector_links(ctx) if h not in b[1])
            i = b[1].find('class="dl">')
            if i > 0:
                j = b[1].find("</div>", i)
                b[1] = b[1][:j] + nv + b[1][j:]
        elif b[0] == "Alt bilgi":
            b[1] = footer_logo(b[1], ctx)
            b[1] = b[1].replace("</footer>", footer_links(ctx, idx) + "</footer>", 1)
    for b in blocks:
        if b[0] in ("Menü", "Mobil menü"):
            b[1] = apply_menu(b[1], ctx["p"].get("menu"))
    if ctx["p"].get("slides"):
        k = next((i for i, b in enumerate(blocks) if b[0] == "Ana görsel"), 2)
        blocks.insert(k, ["Slider", slider_html(ctx)])
    if ctx["p"].get("nav"):
        import navtasarim
        blocks = navtasarim.apply(blocks, ctx["p"]["nav"])
    ek = ctx.get("tema_ek") or []
    if ek:                                     # bölüm kütüphanesinden eklenenler: alt bilginin hemen önüne, sırası paneldeki sıradan gelir
        k = next((i for i, b in enumerate(blocks) if b[0] in FIXED_BOTTOM), len(blocks))
        blocks = blocks[:k] + [[n, x] for n, x in ek] + blocks[k:]
    blocks = apply_layout(blocks, ctx)
    out = join_blocks(pre, blocks, tail)
    if ek and 'class="okek' in out and 'id="okek-css"' not in out:
        out = out.replace("</head>", '<style id="okek-css">%s</style></head>' % ctx.get("tema_ek_css", ""), 1)
    imap = (ctx["p"].get("imgmap") or {}).get(ctx["th"]["slug"], {}) if ctx.get("th") else {}
    if imap:
        _iv = imvar_css(imap, ctx["img"])
        if _iv:
            out = out.replace("</head>", _iv + "</head>", 1) if "</head>" in out else _iv + out
        reg_ = ctx.setdefault("_oki", {})
        for pid, k in imap.items():
            u = ctx["img"](k)
            if u:
                reg_[str(pid)] = u
    if ctx.get("_oki"):
        out = _PXD.sub(lambda m: m.group(1) + "if(window.__OKI&&window.__OKI[i])return window.__OKI[i];" + m.group(2), out)
        out = out.replace("</body>", oki_script(ctx["_oki"]) + "</body>", 1) if "</body>" in out else out + oki_script(ctx["_oki"])
    out = yp_book(out, ctx["p"])
    out = apply_promo(out, ctx)
    out = out.replace("</head>", blockstyle_html(ctx) + "</head>", 1) if "</head>" in out else out
    if ctx["p"].get("tw") and "</head>" in out:
        import navtasarim
        out = out.replace("</head>", navtasarim.tw_html(ctx["p"]["tw"]) + "</head>", 1)
    out = out.replace("</head>", CSS + "</head>", 1)
    if ctx["p"].get("slides"):
        out = out.replace("</body>", SLIDER_JS + "</body>", 1) if "</body>" in out else out + SLIDER_JS
    desc = seo_desc(ctx)
    out = _set_desc(out, desc)
    if _satis(ctx):
        t = ctx["name"] + " · " + ((ctx["city"] + " ") if ctx.get("city") else "") + "Online Mağaza"
    else:
        t = ctx["name"] + ((" · " + (ctx["city"] + " " if ctx.get("city") else "") + ctx["p"]["noun"] + " Servisi") if ctx["p"].get("noun") else "")
    t = (ctx["p"].get("seo_title") or "").strip() or t
    out = re.sub(r"<title>.*?</title>", lambda m: "<title>%s</title>" % E(t), out, count=1, flags=re.S)
    return seo_inject(out, seo_block(ctx, "", desc, "", "home"))


FIXED_TOP = ("Menü", "Mobil menü")
FIXED_BOTTOM = ("Alt bilgi", "Mobil bar")
_ID = re.compile(r'\bid="([^"]+)"')


def middle_names(blocks):
    return [b[0] for b in blocks if b[0] not in FIXED_TOP + FIXED_BOTTOM]


def dflt_off(html):
    """Varsayılan kapalı bölüm (örn. premium temalardaki mağaza): müşteri 'Göster' deyip düzeni kaydedene dek yayında görünmez."""
    return 'data-dflt="off"' in html[:300]


SHOP_LINK = re.compile(r'<a\b[^>]*href="(?:#(?:urunler|firsat|sepet)|/magaza[^"]*|/hesabim[^"]*)"[^>]*>(?:(?!</a>).)*</a>', re.S)
STORY_SHOP = re.compile(r'<button class="st"[^>]*data-l="#(?:firsat|urunler|sepet)"[^>]*>.*?</button>', re.S)


SHOP_WORDS = re.compile(r"(?i)(?:sepet|kargo|iade|alışveriş|mağaza|sipariş|stoktaki|kapıda ödeme)")
SHOP_TEXT_BLOCKS = {"Hizmetler", "Nasıl çalışıyoruz", "Sık sorulanlar", "Araç", "İkinci araç", "Neden biz", "Teklif bandı", "Çağrı bandı", "Yorumlar"}


def shop_names(blocks, ctx):
    """E-ticaret kapalıyken yayından kalkacak bölümler: ürün/mağaza bölümü, ürün fırsatları ve onlara bağlanan duyuru."""
    if ctx.get("shop_on"):
        return set()
    gone = {b[0] for b in blocks if b[0] == "Ürünler"}
    for b in blocks:                                  # mağaza dilinde yazılmış (sepet, kargo, iade...) bölümler de kalkar
        if b[0] in SHOP_TEXT_BLOCKS and len(SHOP_WORDS.findall(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", b[1], flags=re.S))) >= 2:
            gone.add(b[0])
    if any(b[0] == "Fırsatlar" and ("İndirimli ürünler" in b[1] or "Fırsat ürünleri" in b[1]) for b in blocks):
        gone |= {"Fırsatlar", "Duyuru çubuğu"}
    return gone


def strip_shop(b, ctx):
    """Kalan bölümlerde mağazaya/sepete/fırsat ürünlerine giden bağlantılar, hikâyeler ve menü paneli temizlenir."""
    h = b[1]
    h = STORY_SHOP.sub("", h)
    h = SHOP_LINK.sub("", h)
    h = re.sub(r'<form id="hsq"[^>]*>.*?</form>', "", h, flags=re.S)   # mağaza girişindeki ürün araması (mağaza kapalıyken boşa gider)
    h = re.sub(r'<div class="pr"><div><small>Güncel</small>.*?</div></div>', "", h, flags=re.S) if 'class="mega"' in h else h
    b[1] = h

_DMOD = re.compile(r'^<div class="ed"[^>]*\bdata-mod="([a-z,]+)"')


def mod_off(blocks, ctx):
    """Bölümün `data-mod="pazarlama"` gibi bir paket şartı varsa ve firmanın paketinde yoksa yayından kalkar (sahip ekranındaki paket belirler)."""
    mods = ctx.get("modules")
    if mods is None:
        return set()
    out = set()
    for b in blocks:
        m = _DMOD.match(b[1])
        if m and not all(x in mods for x in m.group(1).split(",")):
            out.add(b[0])
    return out


def strip_mod(b, ctx):
    """Bölümün içindeki `data-mod="..."` öğeleri (kupon alanı, mağaza düğmesi...) paket kapsamıyorsa kaldırılır."""
    mods = ctx.get("modules")
    if mods is None or ' data-mod="' not in b[1][40:]:
        return
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(b[1], "html.parser")
    for el in soup.select("[data-mod]"):
        if el.parent is not None and el.get("data-mod") and not all(x in mods for x in el["data-mod"].split(",")):
            el.decompose()
    b[1] = str(soup)


_PHONE_UA = re.compile(r"iphone|ipod|android.*mobile|windows phone|blackberry|bb10|iemobile|opera mini|mobile safari", re.I)
_TABLET_UA = re.compile(r"ipad|tablet|android(?!.*mobile)", re.I)


def is_phone(ua):
    """Tarayıcı imzasına göre telefon mu. Tablet telefon sayılmaz: bilgisayar görünümünü alır."""
    ua = ua or ""
    return bool(_PHONE_UA.search(ua)) and not _TABLET_UA.search(ua)


def phone_over(ctx):
    """Telefon görünümü için müşterinin ayrı düzenlemeleri. Bilgisayar görünümünde boş."""
    return (ctx["p"].get("phone") or {}) if ctx.get("dev") == "phone" else {}


def apply_layout(blocks, ctx):
    """Müşterinin bölüm sırası, gizlediği bölümler ve metin düzenlemeleri."""
    ph = phone_over(ctx)
    lay = ctx["p"].get("layout") or {}
    if ph.get("layout") and not lay.get("_all"):   # telefona ayrı sıra / gizleme (panel listelemesinde değil)
        lay = dict(lay, **{k: v for k, v in (ph["layout"] or {}).items() if k in ("order", "hidden")})
    order = [n for n in (lay.get("order") or []) if isinstance(n, str)]
    hidden = set(lay.get("hidden") or [])
    shop_on = bool(ctx.get("shop_on"))
    if not lay.get("_all"):
        hidden |= {b[0] for b in blocks if dflt_off(b[1]) and b[0] not in order and not (shop_on and b[0] == "Ürünler")}
    off = shop_names(blocks, ctx)
    hidden |= off
    hidden |= mod_off(blocks, ctx)
    if off:
        for b in blocks:
            if b[0] not in off:
                strip_shop(b, ctx)
    for b in blocks:
        if b[0] not in off and b[0] not in hidden:
            strip_mod(b, ctx)
    top = [b for b in blocks if b[0] in FIXED_TOP]
    bot = [b for b in blocks if b[0] in FIXED_BOTTOM]
    mid = [b for b in blocks if b[0] not in FIXED_TOP + FIXED_BOTTOM]
    edits = (ctx["p"].get("edits") or {}).get(ctx["th"]["slug"], {}) if ctx.get("th") else {}
    iedits = (ctx["p"].get("imgedits") or {}).get(ctx["th"]["slug"], {}) if ctx.get("th") else {}
    ped = (ph.get("edits") or {}).get(ctx["th"]["slug"], {}) if ctx.get("th") else {}
    if ped:                                    # telefona özel yazılar bilgisayardakilerin üzerine biner
        edits = dict(edits)
        for bn, tx in ped.items():
            edits[bn] = dict(edits.get(bn) or {}, **tx)
    pie = (ph.get("imgedits") or {}).get(ctx["th"]["slug"], {}) if ctx.get("th") else {}
    if pie:
        iedits = dict(iedits)
        for bn, tx in pie.items():
            iedits[bn] = dict(iedits.get(bn) or {}, **tx)
    for b in mid + [x for x in bot if x[0] == "Alt bilgi"]:
        if edits.get(b[0]):
            b[1] = edit_texts(b[1], edits[b[0]])
        if iedits.get(b[0]):
            b[1] = edit_imgs(b[1], iedits[b[0]], ctx["img"], ctx.setdefault("_oki", {}))
    pos = {n: i for i, n in enumerate(order)}
    mid = sorted(mid, key=lambda b: pos.get(b[0], 10_000))
    gone = [b for b in mid if b[0] in hidden]
    mid = [b for b in mid if b[0] not in hidden]
    if gone:
        ids = {i for b in gone for i in _ID.findall(b[1])}
        for t in top + bot:
            if t[0] in ("Menü", "Mobil menü", "Alt bilgi"):
                for i in ids:
                    t[1] = re.sub(r'<a [^>]*href="#%s"[^>]*>(?:(?!</a>).)*</a>' % re.escape(i), "", t[1])
                    t[1] = re.sub(r'<div><a [^>]*href="#%s"[^>]*>(?:(?!</a>).)*</a></div>' % re.escape(i), "", t[1])
    return top + mid + bot


_BIVAR = re.compile(r"--bi:\s*var\(--(im\d?)\)")


def img_nodes(soup):
    """Temadaki değiştirilebilir resimler: <img data-i=ID> ve arka planı data-p=ID olan öğeler (belge sırasıyla);
    ardından tema resmini değişkenle kullanan öğeler (style="--bi:var(--im2)"). Bunlar sona eklenir ki eski kayıtların sırası kaymasın."""
    out = []
    for el in soup.find_all(True):
        if el.name == "img" and str(el.get("data-i") or "").isdigit():
            out.append(el)
        elif str(el.get("data-p") or "").isdigit():
            if any(c.name == "img" and c.get("data-i") == el.get("data-p") for c in el.find_all("img")):
                continue                            # <a data-p=X><img data-i=X>: tek resim sayılır (görünen <img>)
            out.append(el)
    out += [el for el in soup.find_all(style=_BIVAR) if not str(el.get("data-p") or "").isdigit()]
    # elle yapılmış temalarda işaretsiz stok fotoğraflar: <img src=".../photos/ID/..."> ve satır içi arka plan resmi
    _var = {id(e) for e in out}
    out += [el for el in soup.find_all(True) if id(el) not in _var and not el.get("data-i") and not el.get("data-p") and _pxid(el)]
    return out


_PXURL = re.compile(r"images\.pexels\.com/photos/(\d{4,10})/")


def _pxid(el):
    if el.name == "img":
        m = _PXURL.search(str(el.get("src") or ""))
    else:
        st = str(el.get("style") or "")
        m = _PXURL.search(st) if "url(" in st else None
    return m.group(1) if m else ""


def _pid(el):
    v = el.get("data-i") or el.get("data-p")
    if v:
        return str(v)
    m = _BIVAR.search(str(el.get("style") or ""))
    return m.group(1) if m else _pxid(el)


def block_images(html):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    return [{"i": i, "pid": _pid(el), "tag": el.name} for i, el in enumerate(img_nodes(soup))]


def img_thumb(pid, raw=""):
    """Düzenleyicide gösterilecek küçük resim: stok fotoğraf kimliği ya da temanın kendi resim değişkeni (--im, --im2, --im3)."""
    if str(pid).isdigit():
        return "https://images.pexels.com/photos/%s/pexels-photo-%s.jpeg?auto=compress&cs=tinysrgb&w=400" % (pid, pid)
    m = re.search(r"--%s:url\(([^)]*)\)" % re.escape(str(pid)), raw or "")
    return m.group(1).strip("'\"") if m else ""


def imvar_css(imap, url_of):
    """Tema resim değişkenlerinin (--im…) firmanın yüklediği resimle değiştirilmesi."""
    d = []
    for pid, k in (imap or {}).items():
        if re.fullmatch(r"im\d?", str(pid)):
            u = url_of(k)
            if u:
                d.append('--%s:url("%s")!important' % (pid, u.replace('"', "%22")))
    return ('<style id="ok-imvar">:root{%s}</style>' % ";".join(d)) if d else ""


ADD_BASE = 1000


def edit_imgs(html, ed, url_of, reg=None):
    """ed: {sıra: yüklenen resim anahtarı}. Resim, lightbox ve tema betiği yeni adresi kullansın diye data-i/data-p 'u<anahtar>' olur."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    nodes = img_nodes(soup)
    done = False
    adds = []
    for k, v in ed.items():
        if str(k).isdigit() and int(k) >= ADD_BASE:        # bölüme sonradan eklenen resimler
            u_ = url_of(str(v))
            if u_:
                adds.append((int(k), u_, str(v)))
            continue
        try:
            el = nodes[int(k)]
        except (ValueError, IndexError):
            continue
        url = url_of(str(v))
        if not url:
            continue
        uid = "u" + str(v)
        if el.name == "img" and not el.get("data-i"):          # işaretsiz stok fotoğraf
            el["src"] = url
            el["data-i"] = uid
            if el.get("srcset"):
                del el["srcset"]
        elif el.name == "img" and el.get("data-i"):
            old_id = el.get("data-i")
            el["src"] = url
            el["data-i"] = uid
            par = el.parent
            while par is not None and par.name not in ("body", "[document]"):      # lightbox'ın okuduğu üst öğe
                if par.get("data-p") == old_id:
                    par["data-p"] = uid
                    break
                par = par.parent
        elif _BIVAR.search(str(el.get("style") or "")):            # tema resim değişkeni: yalnız bu öğede değişir
            el["style"] = _BIVAR.sub('--bi:url("%s")' % url.replace('"', "%22"), str(el["style"]))
            el["data-p"] = uid
        else:
            st = str(el.get("style") or "").strip().rstrip(";")
            el["style"] = (st + ";" if st else "") + 'background-image:url("%s")' % url.replace('"', "%22")
            el["data-p"] = uid
        if reg is not None:
            reg[uid] = url
        done = True
    if adds:
        root = soup.find(True, class_="ed") or soup.find(True)
        if root is not None:
            strip = soup.new_tag("div", attrs={"class": "yp-add", "style": "display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;max-width:1200px;margin:0 auto;padding:16px 20px"})
            for _i, u_, v_ in sorted(adds):
                if reg is not None:
                    reg["u" + v_] = u_
                strip.append(soup.new_tag("img", attrs={"src": u_, "alt": "", "loading": "lazy", "style": "width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:12px;display:block"}))
            root.append(strip)
            done = True
    return str(soup) if done else html


_PXID = re.compile(r"""data-[ip]="(\d{5,10})"|\[(\d{5,10}),\s*'|PX\((\d{5,10})|--(im\d?):url\(data:""")


def theme_image_ids(raw):
    """Temanın kullandığı stok resim kimlikleri (görünen sırayla, tekrarsız): data-i/data-p, betik dizileri [id,'kategori'] ve PX(id)."""
    seen, out = set(), []
    for m in _PXID.finditer(raw or ""):
        v = next(g for g in m.groups() if g)
        if v not in seen:
            seen.add(v)
            out.append(v)
    return out


def mark_edit(html):
    """Önizleme için: tıklanıp yerinde düzenlenebilen yazılara bölüm adı ve sıra numarası işaretler (data-yb, data-yi)."""
    parts = split_blocks(html)
    if not parts:
        return html
    from bs4 import BeautifulSoup
    pre, blocks, tail = parts
    for b in blocks:
        if b[0] in FIXED_TOP or b[0] == "Duyuru çubuğu":
            continue
        soup = BeautifulSoup(b[1], "html.parser")
        ns = edit_nodes(soup)
        done = False
        for i, el in enumerate(ns):
            if all(c.name in _INLINE for c in el.find_all(True)):
                el["data-yb"], el["data-yi"] = b[0], str(i)
                done = True
        if done:
            b[1] = str(soup)
    return join_blocks(pre, blocks, tail)

# Türkçe karakter (ğ ş ı İ ç ö ü) destekli Google yazı tipleri, gruplu
FONT_GRUP = [
    ("Sade (sans)", ["Inter", "Poppins", "Montserrat", "Raleway", "Nunito", "Work Sans", "Manrope", "Open Sans", "Roboto", "Lato", "Rubik",
                     "Mulish", "Outfit", "Plus Jakarta Sans", "DM Sans", "Figtree", "Sora", "Urbanist", "Lexend", "Barlow", "Josefin Sans",
                     "Quicksand", "Karla", "Source Sans 3", "Noto Sans", "Fira Sans", "Exo 2", "Archivo", "Space Grotesk", "Jost"]),
    ("Klasik (serif)", ["Playfair Display", "Lora", "Merriweather", "DM Serif Display", "Cormorant Garamond", "Roboto Slab", "Libre Baskerville",
                        "EB Garamond", "Crimson Pro", "Prata", "Bodoni Moda", "Fraunces", "Noto Serif", "Spectral", "Cinzel", "Marcellus"]),
    ("Güçlü başlık", ["Oswald", "Bebas Neue", "Anton", "Abril Fatface", "Alfa Slab One", "Archivo Black", "Teko", "Righteous", "Bricolage Grotesque"]),
    ("El yazısı", ["Dancing Script", "Pacifico", "Great Vibes", "Caveat", "Satisfy", "Sacramento", "Allura", "Kaushan Script"]),
]
FONTS = [f for _g, fs in FONT_GRUP for f in fs]


def font_link(fonts):
    """Seçilen yazı tiplerini Google Fonts'tan yükleyen <link> (yalnız izinli listeden)."""
    fs = [f for f in dict.fromkeys(fonts or []) if f in FONTS]
    if not fs:
        return ""
    return '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?%s&display=swap">' % "&".join(
        "family=" + f.replace(" ", "+") + (":wght@400;700" if f in _TEK_AGIRLIK_DEGIL else "") for f in fs)


# yalnız tek ağırlığı olan yazı tipleri için :wght istemek isteği bozar
_TEK = {"Bebas Neue", "Anton", "Abril Fatface", "Alfa Slab One", "Archivo Black", "Righteous", "Prata", "Pacifico", "Great Vibes", "Satisfy",
        "Sacramento", "Allura", "Kaushan Script", "Marcellus", "DM Serif Display"}
_TEK_AGIRLIK_DEGIL = set(FONTS) - _TEK
_HEADS = "h1,h2,h3,h4,summary,.eyebrow,figcaption b"
_BODY = "p,li,span,small,a,label,dd,dt,blockquote,button,input"


def blockstyle_html(ctx):
    """Bölüm başına yazı tipi / yazı rengi (müşterinin seçtiği). Yalnız izinli yazı tipleri ve #renk kabul edilir."""
    bs = ((ctx["p"].get("blockstyle") or {}).get(ctx["th"]["slug"], {})) if ctx.get("th") else {}
    css, used = [], []
    for name, st in bs.items():
        sel = '[data-nm="%s"]' % re.sub(r'["\\\[\]<>{}]', "", str(name))
        if st.get("h") in FONTS:
            used.append(st["h"])
            css.append("%s :is(%s){font-family:'%s',serif!important}" % (sel, _HEADS, st["h"]))
        if st.get("b") in FONTS:
            used.append(st["b"])
            css.append("%s :is(%s){font-family:'%s',sans-serif!important}" % (sel, _BODY, st["b"]))
        if re.fullmatch(r"#[0-9a-fA-F]{6}", st.get("c") or ""):
            css.append("%s :is(h1,h2,h3,h4,p,li,span,small,summary,blockquote,dd,dt):not(.btn){color:%s!important}" % (sel, st["c"]))
    if not css:
        return ""
    return font_link(used) + "<style>" + "".join(css) + "</style>"


_PROMO_END = re.compile(r"e=new Date\(n\);e\.setDate\(n\.getDate\(\)\+\(\(7-n\.getDay\(\)\)%7\)\);e\.setHours\(23,59,59,0\);if\(e<=n\)e\.setDate\(e\.getDate\(\)\+7\);var f=\$\('#lft'\);f\.textContent=2\+\(n\.getDate\(\)%4\);")
_PROMO_BAR = ('<div class="ypb" id="ypb"><span class="ypt">%s</span>%s%s</div>'
              '<style>.ypb{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;justify-content:center;padding:9px 16px;background:var(--ac,#1155cc);color:#fff;font:600 14px/1.3 var(--fb,system-ui,sans-serif);text-align:center}'
              '.ypb .ypc{display:flex;gap:8px}.ypb .ypc b{display:inline-block;min-width:34px;padding:3px 6px;background:rgba(0,0,0,.22);border-radius:6px;font-variant-numeric:tabular-nums}.ypb .ypc small{font-weight:500;margin-left:2px;opacity:.85}'
              '.ypb button{border:0;background:#fff;color:#111;font:700 13px inherit;padding:7px 14px;border-radius:99px;cursor:pointer}</style>')
_PROMO_JS = ("<script>(function(){var e=new Date('%s+03:00'),b=document.getElementById('ypb');if(!b||isNaN(e))return;function t(){var d=e-new Date();if(d<=0){b.style.display='none';return}"
             "var q=function(i,v){var x=document.getElementById(i);if(x)x.textContent=v};q('ypd',Math.floor(d/864e5));q('yph',Math.floor(d%%864e5/36e5));q('ypm',Math.floor(d%%36e5/6e4));q('yps',Math.floor(d%%6e4/1e3))}t();setInterval(t,1000)})()</script>")


def apply_promo(out, ctx):
    """Üstteki kampanya çubuğu/sayacı: yazı, bitiş tarihi, düğme; kapatılabilir. Ayar yoksa temanın kendi hâli kalır."""
    pr = ctx["p"].get("promo") or {}
    if not pr:
        return out
    txt, end, btn = E(pr.get("text") or ""), pr.get("end") or "", E(pr.get("btn") or "")
    has_theme = 'id="cd"' in out and 'id="an"' in out
    if pr.get("on") is False:
        return out.replace("</head>", "<style>#an,#ypb{display:none!important}</style></head>", 1) if has_theme else out
    if has_theme:
        if txt:
            out = re.sub(r'(<div class="an" id="an"><span>).*?(</span><div class="cd")', lambda m: m.group(1) + txt + m.group(2), out, count=1, flags=re.S)
        if btn:
            out = re.sub(r'(<button class="ab2"[^>]*>)[^<]*(</button>)', lambda m: m.group(1) + btn + m.group(2), out, count=1)
        if end:
            out = re.sub(r'<span class="lft">.*?</span>', "", out, count=1, flags=re.S)
            out = _PROMO_END.sub("e=new Date('%s+03:00');if(e<=n){var an=$('#an');if(an)an.style.display='none'}var f={};" % end, out, count=1)
        return out
    if not (txt or end):
        return out
    cd = ('<span class="ypc"><span><b id="ypd">0</b><small>gün</small></span><span><b id="yph">00</b><small>sa</small></span><span><b id="ypm">00</b><small>dk</small></span><span><b id="yps">00</b><small>sn</small></span></span>' if end else "")
    bt = ('<button type="button" data-open>%s</button>' % btn) if btn else ""
    bar = _PROMO_BAR % (txt, cd, bt) + (_PROMO_JS % end if end else "")
    return re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + bar, out, count=1) if "<body" in out else bar + out


BOOKTEXT = [
    ("title", "Başlık", r'(<div class="frm"><h3>)([^<]*)(</h3>)'),
    ("sub", "Alt yazı", r'(<div class="sub">)([^<]*)(</div>)'),
    ("h_service", "Hizmet başlığı", r'(<h4>)([^<]*)(</h4><div class="opts" id="o-s">)'),
    ("h_expert", "Uzman başlığı", r'(<h4>)([^<]*)(</h4><div class="opts" id="o-e">)'),
    ("h_day", "Gün başlığı", r'(<h4>)([^<]*)(</h4><div class="opts days" id="o-d">)'),
    ("h_time", "Saat başlığı", r'(<h4>)([^<]*?)( ?<span id="o-cnt")'),
    ("h_info", "Bilgiler başlığı", r'(<h4>)([^<]*)(</h4><div class="fld">)'),
    ("l_name", "Ad soyad etiketi", r'(<label>)([^<]*)(<input[^>]*id="f-n")'),
    ("ph_name", "Ad soyad örnek yazısı", r'(id="f-n"[^>]*placeholder=")([^"]*)(")'),
    ("l_phone", "Telefon etiketi", r'(<label>)([^<]*)(<input[^>]*id="f-p")'),
    ("ph_phone", "Telefon örnek yazısı", r'(id="f-p"[^>]*placeholder=")([^"]*)(")'),
    ("l_coupon", "Kupon etiketi", r'(<label[^>]*>)([^<]*)(<input[^>]*id="f-c")'),
    ("btn", "Kaydet düğmesi", r'(id="go">)([^<]*)(</button>)'),
    ("ok_title", "Onay başlığı", r'(<div class="ok"><div class="tick"><svg.*?</svg></div><h3>)([^<]*)(</h3>)'),
    ("ok_msg", "Onay mesajı (ad, hizmet ve saatten sonra gelir)", r"(\+t\.dataset\.v\+' )(randevunuz iletildi\.[^']*)(')"),
    ("ok_btn", "Onay düğmesi", r'(id="okx">)([^<]*)(</button>)'),
]


def booktext_fields(h):
    """Randevu formundaki düzenlenebilir yazılar ve temadaki varsayılanları [{k,label,def}]."""
    out = []
    for k, lab, rx in BOOKTEXT:
        m = re.search(rx, h, re.S)
        if m:
            out.append({"k": k, "label": lab, "def": m.group(2)})
    return out


def apply_booktext(h, p):
    bt = p.get("booktext") or {}
    for k, lab, rx in BOOKTEXT:
        v = (bt.get(k) or "").strip()
        if not v:
            continue
        if k == "ok_msg":
            v = v.replace("\\", "").replace("'", "\u2019").replace("<", "").replace("\n", " ")
        else:
            v = E(v)
        h = re.sub(rx, lambda m, v=v: m.group(1) + v + m.group(3), h, count=1, flags=re.S)
    if p.get("coupon_off"):
        h = re.sub(r'<label[^>]*>[^<]*<input[^>]*id="f-c"[^>]*>(?:</input>)?</label>', "", h, count=1)
    return h


YP_BOOK_JS = r"""window.YPD={};
window.YPS=function(j,dy){window.YPD[dy]=j;return(j.slots||[]).map(function(s){var q=s.time.split(':');return{m:+q[0]*60+ +q[1],available:!!s.available}})};
window.YPF=function(dy,e,h){var j=window.YPD[dy];if(!j||!j.slots)return false;var s=null;for(var i=0;i<j.slots.length;i++){var q=j.slots[i].time.split(':');if(+q[0]*60+ +q[1]===h){s=j.slots[i];break}}
if(!s||!s.n)return false;var sv=document.querySelector('#o-s .on'),dur=+(sv&&sv.dataset.d)||30;if(h+dur>j.end)return false;var I=window.YPI||{staff:[]},ids=[];
var one=null;(I.staff||[]).forEach(function(x){if(x.name&&e&&x.name.toLowerCase()===String(e).toLowerCase())one=x.id});
if(one)ids=[one];else ids=(I.staff||[]).map(function(x){return x.id});if(!ids.length)ids=[''];
ids=ids.filter(function(i){return(j.off||[]).indexOf(i)<0});
var free=ids.filter(function(i){return!(j.busy[i]||[]).some(function(b){return h<b[1]&&b[0]<h+dur})});
var lost=(j.anon||[]).filter(function(b){return h<b[1]&&b[0]<h+dur}).length;return free.length-lost>0};
window.YPB=function(c){window.YPI=c;var sig=JSON.stringify([c.services,c.staff]);if(window.YPSIG===sig)return;window.YPSIG=sig;
var os=document.getElementById('o-s'),oe=document.getElementById('o-e');
if(os&&c.services&&c.services.length){os.innerHTML='';c.services.forEach(function(s,i){var b=document.createElement('button');b.textContent=s.name;b.dataset.id=s.id;b.dataset.d=s.dur;if(i===0)b.className='on';os.appendChild(b)})}
if(oe){oe.innerHTML='';var f=document.createElement('button');f.textContent='Fark etmez';f.className='on';oe.appendChild(f);(c.staff||[]).forEach(function(x){var b=document.createElement('button');b.textContent=x.name;b.dataset.id=x.id;oe.appendChild(b)})}};
"""

_YP_PATCH = [
    ("fetch('/api/public/booking/config').then(function(r){return r.json()}).then(function(c){",
     "fetch('/api/public/yp/info').then(function(r){return r.json()}).then(function(c){window.YPB(c);"),
    ("fetch('/api/public/booking/slots?date='+dy)", "fetch('/api/public/yp/slots?date='+dy)"),
    ("L.slots[dy]=(j.slots||[]).map(function(s){var q=s.time.split(':');return{m:+q[0]*60+ +q[1],available:!!s.available}})", "L.slots[dy]=window.YPS(j,dy)"),
    ("function isFree(d,e,h){if(LIVE){var t=L.slots[iso(d)];return!!t&&t.some(function(s){return s.m===h&&s.available})}", "function isFree(d,e,h){if(LIVE){return window.YPF(iso(d),e,h)}"),
    ("if(id==='o-d'||id==='o-e')renderTimes()", "if(id!=='o-t')renderTimes()"),
    ("if(!pick('o-s',s)){var nb=document.createElement('button');nb.textContent=s;A('#o-s button').forEach(function(x){x.classList.remove('on')});nb.className='on';$('#o-s').appendChild(nb)}",
     "pick('o-s',s);if(!$('#o-s .on')){var f0=$('#o-s button');if(f0)f0.classList.add('on')}"),
    ("fetch('/api/public/booking',{method", "fetch('/api/public/yp/book',{method"),
    ("device_type:s?s.textContent:'',fault:note,coupon:cp?cp.value:''", "services:s&&s.dataset.id?[s.dataset.id]:[],staff_id:(ex&&ex.dataset.id)||'',note:note,coupon:cp?cp.value:''"),
    ("fin(n,s,d,t,x.j.message)", "L.at=0;load(true);fin(n,s,d,t,n.split(' ')[0]+', '+(s?s.textContent:'')+' için '+d.dataset.l+' ('+d.dataset.v+') saat '+t.dataset.v+' talebiniz iletildi. Onaylandığında size dönüş yapılacak.')"),
    ("<h3>Randevunuz alındı</h3>", "<h3>Randevunuz iletildi</h3>"),
]


def yp_book(h, p=None):
    """Kuaför temalarının randevu çekmecesini panelin ekip/hizmet/doluluk verisine bağlar (yalnız gömülü ortak randevu kodu varsa)."""
    if "window.__OKLIVE=true;" not in h or "function isFree(d,e,h){if(LIVE){var t=L.slots" not in h:
        return h
    for a, b in _YP_PATCH:
        h = h.replace(a, b)
    h = apply_booktext(h, p or {})
    h = h.replace("</head>", "<style>#sh .sheet.done .ok,#shs.done .ok{display:block!important}#sh .sheet.done .frm,#shs.done .frm{display:none!important}</style></head>", 1)
    return h.replace("window.__OKLIVE=true;", "window.__OKLIVE=true;" + YP_BOOK_JS, 1)


def oki_script(reg):
    import json as _j
    return "<script>window.__OKI=%s</script>" % _j.dumps(reg).replace("</", "<\\/")


_PXD = re.compile(r"(PX=function\(i,w\)\{)(return'https://images\.pexels\.com)")



_INLINE = {"em", "strong", "b", "i", "br", "span", "small", "mark", "u", "wbr"}
_EDITABLE = ["h1", "h2", "h3", "h4", "p", "summary", "li", "blockquote", "figcaption", "dt", "dd"]


def _is_edit(el):
    if el.name in _EDITABLE:
        return True
    cls = " ".join(el.get("class") or [])
    return (el.name == "a" and "btn" in cls) or "eyebrow" in cls or (el.name == "button" and "btn" in cls)


def edit_nodes(soup):
    """Düzenlenebilir metin öğeleri (içinde başka düzenlenebilir öğe olmayanlar)."""
    out = []
    for el in soup.find_all(True):
        if not _is_edit(el):
            continue
        if any(_is_edit(c) for c in el.find_all(True)):
            continue
        if not _own_text(el):
            continue
        out.append(el)
    root = soup.find(True)
    if root is not None and root.get("data-nm") == "Duyuru çubuğu":      # duyuru metni sade bir span/b: sona eklenir (eski düzenleme sıraları kaymaz)
        have = {id(x) for x in out}
        for el in soup.find_all(["span", "b", "strong", "a"]):
            cl = " ".join(el.get("class") or [])
            if id(el) in have or el.has_attr("data-end") or "cd" in cl or not _own_text(el) or any(id(p) in have for p in el.parents):
                continue
            if any(c.name in ("span", "b", "strong", "a") and _own_text(c) for c in el.find_all(True)):
                continue
            out.append(el)
    return out


def _own_text(el):
    only_inline = all(c.name in _INLINE for c in el.find_all(True))
    t = el.get_text() if only_inline else "".join(str(x) for x in el.find_all(string=True, recursive=False))
    return " ".join(t.split())


def block_texts(html, edits=None, shop_off=False):
    """Yazı listesi. shop_off: mağaza kapalıyken yayından kalkan mağaza bağlantıları listeden çıkar (sıra numaraları korunur)."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    res = []
    for i, el in enumerate(edit_nodes(soup)):
        if shop_off and SHOP_LINK.fullmatch(str(el)):
            continue
        res.append({"i": i, "tag": el.name, "text": _own_text(el)})
    return res


def edit_texts(html, ed):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    nodes = edit_nodes(soup)
    for k, v in ed.items():
        try:
            el = nodes[int(k)]
        except (ValueError, IndexError):
            continue
        v = str(v)
        only_inline = all(c.name in _INLINE for c in el.find_all(True))
        if only_inline:
            el.clear()
            el.append(v)
        else:
            first = True
            for x in list(el.find_all(string=True, recursive=False)):
                if not str(x).strip():
                    continue
                if first:
                    x.replace_with(v)
                    first = False
                else:
                    x.extract()
            if first:
                el.insert(0, v)
    return str(soup)


def footer_logo(h, ctx):
    """Yüklenen logo alt bilgide de görünsün: temalardaki üç marka kalıbı (div.lg, b.fl, ilk sütunun <b> başlığı)."""
    if not ctx.get("logo") or "spx-logo" in h:
        return h
    name = ctx.get("name") or ""
    img = '<img class="spx-logo spx-flogo" src="%s" alt="%s">' % (E(ctx["logo"]), E(name))
    only = bool(ctx["p"].get("logo_only"))
    def put(m):
        return m.group(1) + img + ("" if only else '<span class="ln">' + m.group(2) + "</span>") + m.group(3)
    for rx in (r'(<div class="lg">)([^<]*)(</div>)', r'(<div class="fl">)([^<]*)(</div>)', r'(<b class="fl">)([^<]*)(</b>)', r'(<div class="w"><div class="g"><div><)(?:b>)([^<]*)(</b>)'):
        n = re.subn(rx, put if "<b>" not in rx else (lambda m: '<div class="w"><div class="g"><div>' + img + ("" if only else "<b>" + m.group(2) + "</b>")), h, count=1)
        if n[1]:
            return n[0]
    return h


def footer_links(ctx, idx):
    links = ['<a href="/%s">%s</a>' % (x["slug"], E(x["title"])) for x in idx if x["kind"] in ("about", "services", "gallery", "process", "faq", "regions", "contact", "custom")]
    legal = ['<a href="/%s">%s</a>' % (k, E(t)) for k, t in (ctx.get("legal") or [])]
    if (ctx.get("cerez") or {}).get("on") and legal:       # çerez bandı açıksa ziyaretçi tercihini buradan değiştirebilir
        legal.append('<a href="#cerez-tercihleri" onclick="if(window.okCerez){okCerez.sor()}return false">Çerez tercihleri</a>')       # mağaza açıksa yasal metinler (mevzuat gereği her sayfadan erişilebilir)
    links += ['<a href="%s">%s</a>' % (h, E(l)) for h, l in _sector_links(ctx)]
    if ctx.get("shop_on"):
        links += ['<a href="/magaza">Mağaza</a>', '<a href="/hesabim">Hesabım / Giriş</a>']
    if not links and not legal and not social_urls(ctx):
        return ""
    fab = ('<a class="spx-fab" href="/magaza" aria-label="Mağaza"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
           '<path d="M6 7h12l1 13H5L6 7z"/><path d="M9 7a3 3 0 0 1 6 0"/></svg><span>Mağaza</span></a>') if ctx.get("shop_on") else ""
    return fab + '<div class="w spx-fl">%s%s</div>%s' % ("".join(links), social_html(ctx), ('<div class="w spx-fl spx-lg">%s</div>' % "".join(legal)) if legal else "")


_PH = "{{H}}"


def seo_block(ctx, title, desc, slug="", kind="home", extra_ld=None):
    """Temaya/sektöre özgü SEO: açıklama, canonical, Open Graph, JSON-LD. Alan adı {{H}} yer tutucusuyla gelir (seo_finish doldurur)."""
    p, name = ctx["p"], ctx["name"]
    url = _PH + "/" + slug if slug else _PH + "/"
    d = phone10(ctx["tel"])
    noun = p.get("noun") or "Teknik"
    city = (ctx.get("city") or p.get("city") or "").strip()
    biz = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": name, "url": _PH + "/", "description": desc}
    if d:
        biz["telephone"] = "+90" + d
    if p.get("email"):
        biz["email"] = p["email"]
    if p.get("address"):
        biz["address"] = {"@type": "PostalAddress", "streetAddress": p["address"], "addressCountry": "TR"}
        if city:
            biz["address"]["addressLocality"] = city
    areas = list(p.get("regions") or []) or ([city] if city else [])
    if areas:
        biz["areaServed"] = [{"@type": "City" if a == city else "AdministrativeArea", "name": a} for a in areas[:12]]
    sa = [u for _k, _l, u in social_urls(ctx)]
    if sa:
        biz["sameAs"] = sa
    if p.get("hours"):
        biz["openingHours"] = p["hours"]
    if ctx.get("logo_abs"):
        biz["image"] = _PH + ctx["logo_abs"]
    biz["makesOffer"] = [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": sv["t"]}} for sv in (p.get("services") or [])[:8]]
    lds = [biz]
    if kind != "home":
        lds.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": name, "item": _PH + "/"},
            {"@type": "ListItem", "position": 2, "name": title, "item": url}]})
    if kind == "faq":
        lds.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in p.get("faq") or []]})
    if kind == "service":
        lds.append({"@context": "https://schema.org", "@type": "Service", "name": title, "description": desc,
                    "provider": {"@type": "LocalBusiness", "name": name, "url": _PH + "/"}, "areaServed": city or "TR"})
    for x in extra_ld or []:
        lds.append(x)
    ld = "".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False).replace("</", "<\\/") for x in lds)
    t = "%s · %s" % (title, name) if title else name
    return ('<link rel="canonical" href="%s"><meta property="og:type" content="website"><meta property="og:locale" content="tr_TR">'
            '<meta property="og:site_name" content="%s"><meta property="og:title" content="%s"><meta property="og:description" content="%s">'
            '<meta property="og:url" content="%s"><meta name="twitter:card" content="summary"><meta name="robots" content="index,follow,max-image-preview:large">%s'
            % (url, E(name), E(t), E(desc[:300]), url, ld))


def _satis(ctx):
    """Mağaza/sipariş sektörleri (e-ticaret, market, çiçekçi...): SEO metinlerinde "servis, arayın" yerine alışveriş dili."""
    try:
        import sektor_dil as _sd
        return _sd.FAMILY.get(ctx.get("sector") or "") == "siparis"
    except Exception:                                                   # noqa: BLE001
        return False


def seo_desc(ctx, title="", extra=""):
    p, name = ctx["p"], ctx["name"]
    city = (ctx.get("city") or p.get("city") or "").strip()
    noun = p.get("noun") or "Teknik"
    d = phone10(ctx["tel"])
    base = (p.get("seo_desc") or "").strip() if not title else ""
    if base:
        return base
    parts = []
    satis = _satis(ctx)
    if title:
        parts.append("%s — %s" % (title, name))
    elif satis:
        parts.append("%s — %sçevrimiçi mağaza. Ürünleri inceleyin, sepete ekleyin; siparişiniz özenle paketlenip kapınıza gelsin." % (name, city + " " if city else ""))
    else:
        parts.append("%s — %s%s servisi." % (name, city + " " if city else "", noun.lower()))
    if extra:
        parts.append(extra)
    if not satis:
        parts.append("Randevu ve bilgi için arayın" + (": " + phone_fmt(d) if d else "") + ".")
    return " ".join(parts)


ACCOUNT_BAR = (
    '<style>.spx-ab{display:inline-flex;gap:8px;align-items:center;margin-left:12px;flex:none;z-index:70}'
    '.spx-ab a{position:relative;width:44px;height:44px;display:inline-grid;place-items:center;border-radius:50%;border:1.5px solid currentColor;color:inherit;text-decoration:none;background:transparent}'
    '.spx-ab a:hover{opacity:.8}.spx-ab svg{width:20px;height:20px;pointer-events:none}'
    '.spx-ab i{position:absolute;top:-5px;right:-5px;min-width:18px;height:18px;padding:0 4px;border-radius:9px;background:var(--ac,#e11d48);color:#fff;font:700 11px/18px system-ui;text-align:center;font-style:normal}'
    '.spx-ab b{position:absolute;bottom:2px;right:2px;width:9px;height:9px;border-radius:50%;background:#22c55e;border:2px solid #fff}'
    '.spx-ab.fx{position:fixed;top:12px;right:12px;margin:0;background:var(--dk,#0a1f44);color:#fff;padding:6px 8px;border-radius:99px;box-shadow:0 6px 20px #0003}.spx-ab.fx a{border-color:#fff6}'
    '@media(max-width:560px){.spx-ab{gap:6px;margin-left:8px}.spx-ab a{width:40px;height:40px}}</style>'
    '<script>(function(){var n=0,li=0;try{n=JSON.parse(localStorage.getItem("okcart-live")||"[]").reduce(function(a,x){return a+(x.q||0)},0);li=localStorage.getItem("okc_token")?1:0}catch(e){}'
    'var d=document.createElement("div");d.className="spx-ab";'
    'd.innerHTML=\'<a href="/hesabim" aria-label="Hesabım / Giriş yap" title="Hesabım"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/></svg>\'+(li?"<b></b>":"")+\'</a>'
    '<a href="/magaza#sepet" aria-label="Sepetim" title="Sepetim"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 7h12l1 13H5L6 7z"/><path d="M9 7a3 3 0 0 1 6 0"/></svg>\'+(n?"<i>"+n+"</i>":"")+\'</a>\';'
    'var h=document.querySelector("body > header, header, .hd, #hd, nav.nv, .nav"),t=null;'
    'if(h&&h.offsetWidth>0){var c=[h].concat([].slice.call(h.querySelectorAll("div,nav")));for(var i=0;i<c.length;i++){var s=getComputedStyle(c[i]);if(s.display.indexOf("flex")>-1&&c[i].children.length>=2&&c[i].offsetWidth>=h.offsetWidth*.6){t=c[i];break}}}'
    'if(t){var l=t.lastElementChild;if(window.innerWidth<760&&l&&(l.tagName==="BUTTON"||/burger|bgr|hamb|menu|mn|tg/i.test(l.className+l.id))){t.insertBefore(d,l)}else{t.appendChild(d)}'
    'var fit=function(){if(t.scrollWidth<=t.clientWidth+1)return;var f=t.firstElementChild;if(f&&f!==d){f.style.minWidth="0";f.style.flexShrink="1";f.style.overflow="hidden";'
    '[].slice.call(f.querySelectorAll("span,b,strong,em,div,p")).forEach(function(e){if(!e.querySelector("img,svg")){e.style.minWidth="0";e.style.overflow="hidden";e.style.textOverflow="ellipsis";e.style.whiteSpace="nowrap"}})}'
    'if(t.scrollWidth>t.clientWidth+1){d.style.gap="4px";d.style.marginLeft="4px";[].slice.call(d.children).forEach(function(a){a.style.width=a.style.height="36px"})}};'
    'fit();addEventListener("resize",fit)}'
    'else{d.className+=" fx";document.body.appendChild(d)}})();</script>'
)


def account_icons(h: str) -> str:
    """Mağaza açıkken her sayfanın üst çubuğuna Hesabım (giriş/üye ol/siparişler) ve Sepet simgeleri; mobilde de görünür."""
    if not h or 'd.className="spx-ab"' in h or "</body>" not in h:
        return h
    return h.replace("</body>", ACCOUNT_BAR + "</body>", 1)


CREDIT_LINK = ('<a class="spx-credit" href="https://onlinekaydet.com" target="_blank" rel="noopener" '
               'style="color:inherit!important;text-decoration:underline!important;display:inline!important;visibility:visible!important;opacity:1!important;position:static!important">'
               'Bu site OnlineKaydet ile yayınlanır</a>')
_CREDIT_RX = re.compile(r"(?:<a\b[^>]*>\s*)?Bu site\s+OnlineKaydet\s+ile yay[ıi]nlan[ıi]r(?:\s*</a>)?", re.I)


_DEMO_MOD = {
    "ilanlar": [
        {"id": "d1", "slug": "d1", "kind": "satilik", "kind_label": "Satılık", "title": "Merkezde 3+1 güney cepheli daire", "price": 4250000, "rooms": "3+1", "m2": 135, "neighborhood": "Fatih Mah.", "district": "Merkez", "city": "", "img_count": 0},
        {"id": "d2", "slug": "d2", "kind": "kiralik", "kind_label": "Kiralık", "title": "Eşyalı 1+1 yeni bina", "price": 18500, "rooms": "1+1", "m2": 62, "neighborhood": "Yeni Mah.", "district": "Merkez", "city": "", "img_count": 0},
        {"id": "d3", "slug": "d3", "kind": "satilik", "kind_label": "Satılık", "title": "Yola cepheli 2+1 ofis katı", "price": 3100000, "rooms": "2+1", "m2": 98, "neighborhood": "Çarşı", "district": "Merkez", "city": "", "img_count": 0},
    ],
    "kurslar": [
        {"id": "d1", "title": "Temel eğitim programı", "price": 12500, "duration": "6 hafta", "schedule": "Hafta içi 18:00", "description": "Başlangıç seviyesi için birebir takipli program.", "has_img": False},
        {"id": "d2", "title": "Yoğun hafta sonu grubu", "price": 9800, "duration": "8 hafta", "schedule": "Cumartesi 10:00", "description": "Hafta içi vakti olmayanlar için küçük grup.", "has_img": False},
        {"id": "d3", "title": "Birebir özel ders", "price": 1500, "duration": "Saatlik", "schedule": "Randevuyla", "description": "Size uygun gün ve saatte.", "has_img": False},
    ],
    "rezervasyon": [
        {"id": "d1", "name": "Standart seçenek", "kind": "", "capacity": 4, "price": 2500, "description": "Tarihleri seçin, talebiniz size dönüşle onaylansın.", "has_img": False},
        {"id": "d2", "name": "Geniş seçenek", "kind": "", "capacity": 8, "price": 4200, "description": "Kalabalık grup için.", "has_img": False},
    ],
}


def _preview_module(h, ctx, page):
    """Önizlemede modül sayfaları örnek verilerle (gerçek sitede firmanın kendi kayıtları gösterilir)."""
    try:
        import sektor_mod, siteedit, ilan
        if ("/" + page) not in [x for x, _ in sektor_mod.site_links(ctx.get("sector") or "")]:
            return None
        items = _DEMO_MOD[page]
        if page == "ilanlar":
            body = ilan.list_body(items).replace('href="/ilan/', 'href="#" data-d="')
            title = "İlanlar"
        elif page == "kurslar":
            body, title = sektor_mod.kurslar_body(items), "Programlar"
        else:
            body, title = sektor_mod.rezervasyon_body(items), "Rezervasyon"
        return siteedit.compose_page(h, title + " · " + ctx["name"], body)
    except Exception:                                                     # noqa: BLE001
        return None


def preview_html(raw, th, slug, page=""):
    """Tema vitrini: örnek firma bilgisiyle ana sayfa ya da iç sayfa. Menü bağlantıları önizleme sayfalarına gider."""
    ctx = {"th": th, "name": th.get("name") or "Örnek Firma", "tel": "05320000000", "p": effective({}, th.get("sector") or ""), "sector": th.get("sector") or "",
           "logo": "", "city": "", "legal": [], "shop_on": True, "img": (lambda k: ""), "logo_abs": "", "demo": True}
    ctx["p"]["address"] = ""
    h = apply_profile(raw, th, ctx)
    if page in ("ilanlar", "kurslar", "rezervasyon"):
        h = _preview_module(h, ctx, page)
        if not h:
            return None
    elif page.startswith("urun-"):
        import urunsayfa
        h = urunsayfa.page_html(h, ctx, slug, page)
        if not h:
            return None
    elif page:
        r = render_page(h, ctx, page)
        if not r:
            return None
        h = r[0]
    base = "/tema-onizleme/%s" % slug
    h = re.sub(r'<a\b[^>]*href="/(?:magaza|hesabim)[^"]*"[^>]*>(?:(?!</a>).)*</a>', "", h, flags=re.S)
    h = re.sub(r'href="/#([^"]*)"', lambda m: 'href="%s.html#%s"' % (base, m.group(1)), h)
    h = h.replace('href="/"', 'href="%s.html"' % base)
    h = re.sub(r'href="/([a-z0-9-]+)"', lambda m: 'href="%s/%s.html"' % (base, m.group(1)), h)
    return seo_finish(h, "")                              # önizlemede alan adı yok: {{H}} etiketleri atılır


_ONIZ_SAYFA = re.compile(r'(href|action)="/tema-onizleme/[a-z0-9-]{3,60}/([a-z0-9-]{2,60})\.html(#[^"]*)?"')
_ONIZ_ANA = re.compile(r'(href|action)="/tema-onizleme/[a-z0-9-]{3,60}\.html(#[^"]*)?"')


def canli_yollar(h: str) -> str:
    """Bazı temalarda (k7–k10, r01–r03) iç bağlantılar satış sitesindeki önizleme adresine (/tema-onizleme/...) gidiyor;
    firmanın kendi sitesinde bunlar firmanın sayfalarına çevrilir (ziyaretçi örnek verili önizlemeye düşmez)."""
    if not h or "/tema-onizleme/" not in h:
        return h
    h = _ONIZ_SAYFA.sub(lambda m: '%s="/%s%s"' % (m.group(1), "" if m.group(2) == "index" else m.group(2), m.group(3) or ""), h)
    return _ONIZ_ANA.sub(lambda m: '%s="/%s"' % (m.group(1), m.group(2) or ""), h)


_SAHTE_FORM = re.compile(r"\$\('#(\w+)'\)\.onsubmit=function\(e\)\{e\.preventDefault\(\);(.{0,400}?)\};", re.S)
_KOPRU_JS = r"""<script id="okform">(function(){var IDS=__IDS__;
function L(el){var l=el.id&&document.querySelector('label[for="'+el.id+'"]');l=l||el.closest('label');var t=(l&&l.textContent)||el.getAttribute('aria-label')||el.placeholder||el.name||el.id||'';return t.replace(/\s+/g,' ').trim().slice(0,40)}
document.addEventListener('submit',function(e){var f=e.target;if(!f||IDS.indexOf(f.id)<0||f.dataset.oksent==='1')return;
var tel=f.querySelector('input[type=tel],input[autocomplete=tel]'),em=f.querySelector('input[type=email]'),ad=f.querySelector('input[autocomplete=name],#fn,#wn');if(!tel&&!em)return;
e.preventDefault();e.stopImmediatePropagation();
var d={ad:ad?ad.value:'',tel:tel?tel.value:'',eposta:em?em.value:'',website:''},msg=[],tarih='';
[].forEach.call(f.querySelectorAll('input,select,textarea'),function(x){if(x===tel||x===em||x===ad||x.type==='hidden'||x.type==='submit'||x.type==='button')return;if((x.type==='checkbox'||x.type==='radio')&&!x.checked)return;var v=(x.value||'').trim();if(!v)return;if(x.type==='date'){tarih=v;d.tarih=v;return}if(x.type==='time'){d.saat=v;return}if(x.tagName==='TEXTAREA'){d.mesaj=v;return}msg.push(L(x)+': '+v)});
if(msg.length)d.mesaj=((d.mesaj?d.mesaj+'\n':'')+msg.join('\n')).slice(0,1900);
var k=tarih?'randevu':(!tel&&em?'bulten':'iletisim'),b=f.querySelector('[type=submit],button:not([type])');if(b)b.disabled=true;
fetch('/api/public/yp/'+k,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(function(r){return r.json().then(function(j){if(!r.ok)throw new Error(j.detail||'Gönderilemedi');return j})})
.then(function(){f.dataset.oksent='1';if(b)b.disabled=false;if(typeof f.onsubmit==='function'){try{f.onsubmit.call(f,{preventDefault:function(){},target:f})}catch(x){}}f.dataset.oksent='';})
.catch(function(er){if(b)b.disabled=false;var o=f.querySelector('.okferr')||document.createElement('div');o.className='okferr';o.setAttribute('role','alert');o.style.cssText='color:#b42318;font-size:.9rem;margin-top:8px';o.textContent=er.message||'Gönderilemedi, lütfen tekrar deneyin.';f.appendChild(o)})},true)})();</script>"""


def form_kopru(h: str) -> str:
    """Bazı temalarda (c ailesi) form yalnız ekranda 'teşekkürler' yazıyor, talep hiçbir yere gitmiyordu.
    Firmanın kendi sitesinde bu formlar Gelen talepler'e (tarihliyse onay bekleyen randevulara) gönderilir;
    gönderim başarılıysa temanın kendi teşekkür yazısı gösterilir."""
    if not h or "okform" in h or "</body>" not in h:
        return h
    ids = sorted({m.group(1) for m in _SAHTE_FORM.finditer(h) if "fetch(" not in m.group(2) and "/api/" not in m.group(2)})
    if not ids:
        return h
    import json as _j
    return h.replace("</body>", _KOPRU_JS.replace("__IDS__", _j.dumps(ids)) + "</body>", 1)


def credit(h: str) -> str:
    import themefix
    h = themefix.fix(h)
    """'OnlineKaydet ile yayınlanır' bağlantısı her sitede, her sayfada onlinekaydet.com'a gider; müşteri silemez ya da değiştiremez.
    Mevcut yazı (bağlantılı ya da düz) kanonik bağlantıyla değiştirilir; hiç yoksa sayfa sonuna eklenir."""
    if not h or "</body>" not in h:
        return h
    h = re.sub(r'<div class="spx-credit-w"[^>]*>.*?</div>', "", h, flags=re.S)
    h, n = _CREDIT_RX.subn(lambda m: CREDIT_LINK, h)
    if "ozelgun.js" not in h:                              # özel günler: bayrak / yas fuları (firma kendi panelinden kapatabilir)
        h = h.replace("</body>", '<script src="/api/public/ozelgun.js" data-k="musteri" defer></script></body>', 1)
    if n == 0 or "spx-credit" not in h:
        h = h.replace("</body>", '<div class="spx-credit-w" style="text-align:center!important;padding:14px 12px!important;font-size:13px!important;color:inherit;display:block!important;visibility:visible!important;opacity:1!important">' + CREDIT_LINK + "</div></body>", 1)
    return h



def seo_finish(h, host):
    """{{H}} yer tutucusunu alan adıyla doldurur; alan adı yoksa (önizleme) o etiketleri atar."""
    if _PH not in h:
        return h
    if host:
        return h.replace(_PH, "https://" + host)
    h = re.sub(r'<link rel="canonical"[^>]*\{\{H\}\}[^>]*>|<meta property="og:url"[^>]*\{\{H\}\}[^>]*>|<script type="application/ld\+json">.*?</script>', "", h, flags=re.S)
    return h.replace(_PH, "")


def seo_inject(h, block):
    h = re.sub(r'<link rel="canonical"[^>]*>|<meta property="og:[^>]*>|<meta name="twitter:[^>]*>|<meta name="robots"[^>]*>|<script type="application/ld\+json">.*?</script>', "", h, flags=re.S)
    return h.replace("</head>", block + "</head>", 1)


def _set_desc(h, desc):
    h = re.sub(r'<meta name="description"[^>]*>', "", h, count=1)
    return h.replace("</title>", '</title><meta name="description" content="%s">' % E(desc[:300]), 1)


# ------------------------------------------------------------------ iç sayfalar
def _cta(ctx):
    d = phone10(ctx["tel"])
    w = phone10(ctx["p"].get("whatsapp")) or d
    btn = []
    if _satis(ctx):                                 # mağaza sitesi: telefon numarası yerine alışveriş yolu
        btn.append('<a class="btn" href="/#urunler">Ürünlere göz atın</a>')
        if w and not ctx.get("demo"):
            btn.append('<a class="btn o" href="https://wa.me/90%s" target="_blank" rel="noopener">WhatsApp</a>' % w)
        btn.append('<a class="btn o" href="/sss">Sık sorulanlar</a>')
        return '<div class="spx-cta"><b>Siparişinizi bugün verin</b><div class="row">%s</div></div>' % "".join(btn)
    if d:
        btn.append('<a class="btn" href="tel:+90%s">Hemen arayın · %s</a>' % (d, phone_fmt(d)))
    if w:
        btn.append('<a class="btn o" href="https://wa.me/90%s" target="_blank" rel="noopener">WhatsApp</a>' % w)
    btn.append('<a class="btn o" href="/#randevu">Randevu al</a>')
    return '<div class="spx-cta"><b>Bize ulaşın, size dönelim</b><div class="row">%s</div></div>' % "".join(btn)


def _imgs(ctx):
    try:
        import temafoto
        return temafoto.sector_imgs(ctx.get("sector"))
    except Exception:                                               # noqa: BLE001
        return []


def _page_body(ctx, pg, idx):
    p, name, noun = ctx["p"], ctx["name"], ctx["p"]["noun"]
    city = (ctx.get("city") or "").strip()
    k = pg["kind"]
    sv_links = {x["idx"]: x for x in idx if x["kind"] == "service"}
    if k == "about":
        if not p.get("about") and _satis(ctx):
            p = dict(p, about="%s, %s olarak siparişleri kendi ekibiyle hazırlar ve özenle paketler. Ürünleri tek tek seçer, siparişinizi söz verdiğimiz saatte teslim ederiz.\n\n"
                     "Siparişiniz yola çıktığında size haber veririz. Bir ürün beklediğiniz gibi gelmezse değiştirir ya da ücretini iade ederiz." % (name, noun.lower() + (" (" + city + ")" if city else "")))
        txt = p.get("about") or ("%s, %s alanında hizmet veren bir servis firmasıdır. Arızayı önce yerinde tespit eder, yapılacak işlemi ve ücreti size anlatır, onayınızla başlarız.\n\n"
                                 "Aradığınızda bilgi verir, uygun saati birlikte belirleriz. Yaptığımız işlerin kaydı tutulur; sorunuz olursa bize her zaman ulaşabilirsiniz." % (name, noun.lower() + (" (" + city + ")" if city else "")))
        im = _imgs(ctx)
        if im:
            return "", '<div class="spx-hk"><div>%s</div><figure><img src="%s" alt="%s" loading="lazy"><img src="%s" alt="%s" loading="lazy"></figure></div>' % (paras(txt), E(im[1]), E(name), E(im[2]), E(name))
        return "", paras(txt)
    if k == "services":
        im = _imgs(ctx)
        cards = "".join('<a class="spx-k%s" href="/%s">%s<b>%s</b><span>%s</span></a>' % (" spx-ki" if im else "", sv_links[i]["slug"], ('<img src="%s" alt="" loading="lazy">' % E(im[i % 3])) if im else "", E(s["t"]), E(s.get("d") or "")) for i, s in enumerate(p["services"]) if i in sv_links)
        return "Hizmetlerimiz", '<div class="spx-g">%s</div>' % cards
    if k == "gallery":
        return "Çalışmalarımızdan", '<div class="spx-gal">%s</div>' % "".join('<img src="%s" alt="%s" loading="lazy">' % (E(ctx["img"](g["k"])), E(name)) for g in p["gallery"])
    if k == "custom":
        x = (p.get("extra_pages") or [])[pg["idx"]]
        im = ('<img src="%s" alt="%s" style="width:100%%;border-radius:var(--r);margin:0 0 20px;display:block">' % (E(ctx["img"](x["img"])), E(x.get("title") or "")) if x.get("img") else "")
        return "", im + paras(x.get("body") or "")
    if k == "process" and _satis(ctx):
        steps = [("Ürünü seçin", "Kategorilere göz atın, ürünü sepete ekleyin."), ("Siparişi verin", "Teslimat adresini ve ödeme yolunu seçin; kapıda ödeme de var."),
                 ("Hazırlıyoruz", "Siparişinizi ekibimiz hazırlar, özenle paketler."), ("Teslim ediyoruz", "Yola çıktığında haber veririz, söz verdiğimiz saatte kapınızdayız.")]
        return "", '<div class="spx-g">%s</div>' % "".join('<div class="spx-k"><b>%d. %s</b><span>%s</span></div>' % (i + 1, E(a), E(b)) for i, (a, b) in enumerate(steps))
    if k == "process":
        steps = [("Bizi arayın", "Telefon veya WhatsApp'tan sorununuzu anlatın."), ("Randevu verelim", "Size uygun günü ve saati birlikte belirleriz."),
                 ("Tespit ve fiyat", "Sorunu yerinde bulur, yapılacak işi ve ücreti onayınıza sunarız."), ("İşlem ve teslim", "Onayınızla işi yapar, çalıştığını birlikte kontrol ederiz.")]
        return "", '<div class="spx-g">%s</div>' % "".join('<div class="spx-k"><b>%d. %s</b><span>%s</span></div>' % (i + 1, E(a), E(b)) for i, (a, b) in enumerate(steps))
    if k == "faq":
        return "", "".join('<details class="spx-q"><summary>%s</summary><div>%s</div></details>' % (E(f["q"]), E(f.get("a") or "")) for f in p["faq"])
    if k == "regions":
        rl = {x["idx"]: x for x in idx if x["kind"] == "region"}
        return "", "<p>%s hizmet verdiğimiz bölgeler:</p><div class=\"spx-rl\">%s</div>" % (E(name), "".join('<a href="/%s">%s</a>' % (rl[i]["slug"], E(r)) for i, r in enumerate(p["regions"]) if i in rl))
    if k == "contact":
        d = phone10(ctx["tel"])
        w = phone10(p.get("whatsapp"))
        if ctx.get("demo"):                          # tema önizlemesi: örnek telefon numarası gösterilmez
            d = w = ""
        rows = ""
        if _satis(ctx):
            rows += '<dt>Sipariş</dt><dd><a href="/#urunler">Sitemizden, günün her saati</a></dd>'
        if d:
            rows += '<dt>Telefon</dt><dd><a href="tel:+90%s">%s</a></dd>' % (d, phone_fmt(d))
        if w:
            rows += '<dt>WhatsApp</dt><dd><a href="https://wa.me/90%s" target="_blank" rel="noopener">%s</a></dd>' % (w, phone_fmt(w))
        if p.get("email"):
            rows += '<dt>E-posta</dt><dd><a href="mailto:%s">%s</a></dd>' % (E(p["email"]), E(p["email"]))
        if p.get("address"):
            rows += "<dt>Adres</dt><dd>%s</dd>" % E(p["address"])
        if p.get("hours"):
            rows += "<dt>Çalışma saatleri</dt><dd>%s</dd>" % E(p["hours"])
        mp = ""
        if p.get("address"):
            from urllib.parse import quote
            mp = '<iframe loading="lazy" title="Harita" src="https://maps.google.com/maps?q=%s&output=embed"></iframe>' % quote(p["address"])
        return "", '<div class="spx-ct"><dl>%s</dl><div>%s</div></div>' % (rows, mp)
    if k == "service":
        s = p["services"][pg["idx"]]
        others = "".join('<a href="/%s">%s</a>' % (x["slug"], E(x["title"])) for x in idx if x["kind"] == "service" and x["idx"] != pg["idx"])
        body = paras(s.get("d") or "") or ""
        if _satis(ctx):
            body += paras("%s olarak %s siparişlerini sitemizden verebilirsiniz. Siparişinizi hazırlar, paketler ve söz verdiğimiz saatte teslim ederiz." % (name, s["t"].lower()))
        else:
            body += paras("%s olarak %s için arayabilir veya WhatsApp'tan yazabilirsiniz. Önce sorunu dinler, gerekiyorsa yerinde inceler, yapılacak işlemi ve ücreti onayınızla başlamadan söyleriz." % (name, s["t"].lower()))
        if city:
            body += paras("%s ve çevresinde hizmet veriyoruz." % city)
        im = _imgs(ctx)
        if im:
            body = '<div class="spx-sv"><div>%s</div><img src="%s" alt="%s" loading="lazy"></div>' % (body, E(im[pg["idx"] % 3]), E(s["t"]))
        return "", body + ('<h2>Diğer hizmetlerimiz</h2><div class="spx-rl">%s</div>' % others if others else "")
    if k == "region":
        r = p["regions"][pg["idx"]]
        others = "".join('<a href="/%s">%s</a>' % (x["slug"], E(p["regions"][x["idx"]])) for x in idx if x["kind"] == "region" and x["idx"] != pg["idx"])
        body = paras("%s olarak %s bölgesinde %s hizmeti veriyoruz. Aradığınızda sorunu dinler, uygun saati birlikte belirleriz." % (name, r, noun.lower()))
        body += "<h2>%s içinde yaptığımız işler</h2><div class=\"spx-rl\">%s</div>" % (E(r), "".join('<a href="/%s">%s</a>' % (sv_links[i]["slug"], E(s["t"])) for i, s in enumerate(p["services"]) if i in sv_links))
        return "", body + ('<h2>Diğer bölgeler</h2><div class="spx-rl">%s</div>' % others if others else "")
    return "", ""


_IMVAR = re.compile(r"--im\d?:url\(data:[^)]*\)")


def render_page(home_html, ctx, slug):
    """Üretilen iç sayfa: (html, title) ya da None."""
    idx = page_index(ctx)
    pg = next((x for x in idx if x["slug"] == slug), None)
    if not pg:
        return None
    sub, content = _page_body(ctx, pg, idx)
    out = assemble(home_html, ctx, pg["title"], content, pg["kind"], pg["slug"], sub if isinstance(sub, str) else "")
    return (out, pg["title"]) if out else None


def assemble(home_html, ctx, title, content, kind="page", slug="", extra=""):
    """Ana sayfanın menü + alt bilgi + mobil çubuğuyla, verilen içerikten sayfa kurar."""
    im = _imgs(ctx)
    hi = im[sum(map(ord, slug or title)) % 3] if im and kind in ("about", "services", "process", "faq", "regions", "region", "service", "contact", "gallery") else ""
    main = ('<div class="ed" data-nm="İçerik"><section class="spx-ph"><div class="w%s"><div><span class="eyebrow">%s</span><h1>%s</h1></div>%s</div></section>'
            '<section class="sec"><div class="w spx-c%s">%s%s</div></section></div>'
            % (" spx-phi" if hi else "", E(ctx["name"]), E(title), ('<figure class="spx-hi"><img src="%s" alt="%s" loading="eager"></figure>' % (E(hi), E(title))) if hi else "",
               " wide" if kind in ("about", "services", "service") else "", content, _cta(ctx)))
    return assemble_mid(home_html, ctx, title, [["İçerik", main]], kind, slug, extra)


FIXED_NAMES = ("Menü", "Mobil menü", "Alt bilgi", "Mobil bar")


def assemble_mid(home_html, ctx, title, mids, kind="page", slug="", extra=""):
    """Güncel temanın başlık/menü/alt bilgisi + verilen orta bölümler. Tema değişince kayıtlı sayfalar da yeni temaya geçer."""
    parts = split_blocks(home_html)
    if not parts:
        return None
    pre, blocks, tail = parts
    keep = []
    for b in blocks:
        if b[0] in FIXED_NAMES:
            bb = link_pages(b[1], page_index(ctx))
            keep.append([b[0], re.sub(r'href="#([^"]*)"', lambda m: 'href="/%s"' % (("#" + m.group(1)) if m.group(1) not in ("", "top") else ""), bb)])
    out_blocks = [b for b in keep if b[0] in ("Menü", "Mobil menü")] + list(mids) + [b for b in keep if b[0] in ("Alt bilgi", "Mobil bar")]
    pre2 = _IMVAR.sub(lambda m: m.group(0).split(":")[0] + ":none", pre)
    out = join_blocks(pre2, out_blocks, tail)
    out = re.sub(r"<title>.*?</title>", "<title>%s · %s</title>" % (E(title), E(ctx["name"])), out, count=1, flags=re.S)
    desc = seo_desc(ctx, title, extra)
    out = _set_desc(out, desc)
    out = seo_inject(out, seo_block(ctx, title, desc, slug, {"faq": "faq", "service": "service"}.get(kind, "page")))
    return out.replace("</head>", CSS + "</head>", 1)


def rebase(saved_html, home_html, ctx, title, slug=""):
    """Kayıtlı (düzenleyiciden gelen) sayfanın içeriğini güncel tema kabuğuna oturtur. Ayrıştırılamazsa olduğu gibi döner."""
    sp = split_blocks(saved_html)
    if not sp or not home_html or not ctx:
        return saved_html
    mids = [b for b in sp[1] if b[0] not in FIXED_NAMES]
    if not mids:
        return saved_html
    return assemble_mid(home_html, ctx, title, mids, "page", slug) or saved_html


def sitemap(ctx, host, extra=(), lastmod=""):
    base = "https://" + host
    lm = ("<lastmod>%s</lastmod>" % E(lastmod[:10])) if lastmod else ""
    rows = [(base + "/", "1.0")]
    for x in page_index(ctx):
        rows.append((base + "/" + x["slug"], "0.8" if x["kind"] in ("about", "services", "contact", "faq") else "0.6"))
    rows += [(base + "/" + s_, "0.6") for s_ in extra]
    return '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>' % "".join(
        "<url><loc>%s</loc>%s<priority>%s</priority></url>" % (E(u), lm, pr) for u, pr in rows)
