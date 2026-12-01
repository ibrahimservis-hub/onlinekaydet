/* Ana sayfa ek bölümleri: sektör arama kutusu. Diğer öğeler saf HTML/CSS. */
(function () {
  var kutu = document.getElementById('ek-sektor-ara');
  if (!kutu) return;
  var kartlar = Array.prototype.slice.call(document.querySelectorAll('.z-sk > a'));
  kutu.addEventListener('input', function () {
    var q = kutu.value.trim().toLowerCase();
    kartlar.forEach(function (a) {
      a.classList.toggle('ek-gizli', q !== '' && a.textContent.toLowerCase().indexOf(q) === -1);
    });
  });
})();
