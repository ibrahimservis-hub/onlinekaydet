"""Tema örnek ürünleri için gerçek ücretsiz fotoğraflar (Pexels lisansı).
Dosya themes/img/p altında yoksa /tema-urun/<ad>.jpg bu bağlantıya yönlendirilir."""
_U = "https://images.pexels.com/photos/%d/pexels-photo-%d.jpeg?auto=compress&cs=tinysrgb&w=1280"
_IDS = {
    "canta":    [4452393, 28028234, 27467367],       # deri cüzdan / çanta
    "ayakkabi": [5560288, 28953577, 29548615],       # spor ayakkabı
    "giyim":    [18186106, 22441297, 37704845],      # tişört / gömlek
    "baski":    [38892302, 31046284, 31452624],      # kupa / seramik
    "sepet":    [31047257, 17836852, 9695849],       # hasır sepet
}
FOTO = {"%s%d" % (k, i + 1): _U % (pid, pid) for k, ids in _IDS.items() for i, pid in enumerate(ids)}
