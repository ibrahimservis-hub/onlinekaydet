"""Tema örnek ürünleri için gerçek ücretsiz fotoğraflar (Pexels lisansı).
Dosya themes/img/p altında yoksa /tema-urun/<ad>.jpg bu bağlantıya yönlendirilir.
Her tür için 3 fotoğraf: kimlikler Pexels'in kendi sayfalarından (arama sonuçları) alındı."""
_U = "https://images.pexels.com/photos/%d/pexels-photo-%d.jpeg?auto=compress&cs=tinysrgb&w=1280"
_IDS = {
    "canta":     [4452393, 28028234, 27467367],       # deri cüzdan / çanta
    "ayakkabi":  [5560288, 28953577, 29548615],       # spor ayakkabı
    "giyim":     [18186106, 22441297, 37704845],      # tişört / gömlek
    "baski":     [38892302, 31046284, 31452624],      # kupa / seramik
    "sepet":     [31047257, 17836852, 9695849],       # hasır sepet
    "kumas":     [45980, 3872909, 29962512],          # havlu, bornoz, ev tekstili
    "saat":      [31642726, 8705787, 19564918],       # saat, gümüş takı, kolye
    "mama":      [16597605, 34667593, 13705506],      # kedi, köpek, mama kabı
    "kozmetik":  [7670680, 16378446, 34159010],       # krem, serum şişeleri
    "bitki":     [2266845, 19162400, 4505164],        # saksıda bitki
    "lastik":    [3806249, 6870318, 19499388],        # araç lastiği
    "kamera":    [33988300, 18969854, 27658186],      # CCTV / güvenlik kamerası
    "tv":        [14715808, 6020432, 5202917],        # düz ekran TV
    "kablo":     [8853526, 37517742, 17264228],       # kablo makarası
    "pano":      [28950842, 38171184, 12925930],      # elektrik pano / sigorta
    "ev":        [36551673, 408847, 1146568],         # avize, sarkıt lamba
    "bilgisayar":[7596072, 57007, 28675583],          # RAM, kart, anakart
    "tesisat":   [12196323, 13083039, 861414],        # musluk, batarya
    "pompa":     [12259051, 28240873, 31355851],       # motorlu su pompası
    "kombi":     [7859953, 32979605, 36152008],       # kombi, vana, kazan
    "klima":     [3964736, 24828656, 10380749],       # klima dış ünitesi
    "elektronik":[163100, 343457, 36169774],          # devre kartı, entegre
    "telefon":   [1028674, 4387770, 17800265],        # akıllı telefon + şarj
    "parca":     [6432109, 19841115, 6870318],        # yedek parça, röle
    "hediye":    [1666069, 39461354, 33629669],       # hediye kutusu
}
FOTO = {"%s%d" % (k, i + 1): _U % (pid, pid) for k, ids in _IDS.items() for i, pid in enumerate(ids)}
