/* Küçük XLSX yazıcı: sıkıştırmasız ZIP içinde tek sayfalık çalışma kitabı üretir. Harici kütüphane yok. */
(function () {
  var crcT = (function () { var t = [], c; for (var n = 0; n < 256; n++) { c = n; for (var k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  function crc(b) { var c = 0xFFFFFFFF; for (var i = 0; i < b.length; i++) c = crcT[(c ^ b[i]) & 0xFF] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }
  var enc = new TextEncoder();
  function zip(dosyalar) {
    var parcalar = [], merkez = [], ofs = 0;
    function u16(v) { return [v & 255, (v >>> 8) & 255]; } function u32(v) { return [v & 255, (v >>> 8) & 255, (v >>> 16) & 255, (v >>> 24) & 255]; }
    dosyalar.forEach(function (d) {
      var ad = enc.encode(d[0]), veri = enc.encode(d[1]), c = crc(veri);
      var bas = [].concat([0x50, 0x4b, 3, 4], u16(20), u16(0x0800), u16(0), u16(0), u16(0x21), u32(c), u32(veri.length), u32(veri.length), u16(ad.length), u16(0));
      parcalar.push(new Uint8Array(bas), ad, veri);
      merkez.push(new Uint8Array([].concat([0x50, 0x4b, 1, 2], u16(20), u16(20), u16(0x0800), u16(0), u16(0), u16(0x21), u32(c), u32(veri.length), u32(veri.length), u16(ad.length), u16(0), u16(0), u16(0), u16(0), u32(0), u32(ofs))), ad);
      ofs += bas.length + ad.length + veri.length;
    });
    var mBoy = merkez.reduce(function (t, p) { return t + p.length; }, 0);
    var son = new Uint8Array([].concat([0x50, 0x4b, 5, 6], u16(0), u16(0), u16(dosyalar.length), u16(dosyalar.length), u32(mBoy), u32(ofs), u16(0)));
    return new Blob(parcalar.concat(merkez, [son]), { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
  }
  var x = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var harf = function (i) { var s = ''; i++; while (i) { var m = (i - 1) % 26; s = String.fromCharCode(65 + m) + s; i = Math.floor((i - 1) / 26); } return s; };
  // satirlar: her hücre {v: değer} ya da {f: formül} ya da {v:, s: stil no}. stil 1 = kalın başlık, 2 = para
  window.xlsxYaz = function (dosyaAdi, sayfaAdi, satirlar, genislik) {
    var rows = satirlar.map(function (r, ri) {
      return '<row r="' + (ri + 1) + '">' + r.map(function (h, ci) {
        if (h == null) return '';
        var ref = harf(ci) + (ri + 1), s = h.s ? ' s="' + h.s + '"' : '';
        if (h.f) return '<c r="' + ref + '"' + s + '><f>' + x(h.f) + '</f></c>';
        if (typeof h.v === 'number') return '<c r="' + ref + '"' + s + '><v>' + h.v + '</v></c>';
        return '<c r="' + ref + '"' + s + ' t="inlineStr"><is><t>' + x(h.v == null ? '' : h.v) + '</t></is></c>';
      }).join('') + '</row>';
    }).join('');
    var cols = (genislik || []).map(function (w, i) { return '<col min="' + (i + 1) + '" max="' + (i + 1) + '" width="' + w + '" customWidth="1"/>'; }).join('');
    var NS = 'http://schemas.openxmlformats.org/', R = NS + 'officeDocument/2006/relationships';
    var b = zip([
      ['[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="' + NS + 'package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>'],
      ['_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="' + NS + 'package/2006/relationships"><Relationship Id="rId1" Type="' + R + '/officeDocument" Target="xl/workbook.xml"/></Relationships>'],
      ['xl/workbook.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="' + NS + 'spreadsheetml/2006/main" xmlns:r="' + R + '"><sheets><sheet name="' + x(sayfaAdi) + '" sheetId="1" r:id="rId1"/></sheets><calcPr fullCalcOnLoad="1"/></workbook>'],
      ['xl/_rels/workbook.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="' + NS + 'package/2006/relationships"><Relationship Id="rId1" Type="' + R + '/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="' + R + '/styles" Target="styles.xml"/></Relationships>'],
      ['xl/styles.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="' + NS + 'spreadsheetml/2006/main"><numFmts count="1"><numFmt numFmtId="164" formatCode="#,##0.00 &quot;₺&quot;"/></numFmts><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFEEF0F5"/></patternFill></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="3"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/><xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>'],
      ['xl/worksheets/sheet1.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="' + NS + 'spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>' + (cols ? '<cols>' + cols + '</cols>' : '') + '<sheetData>' + rows + '</sheetData><autoFilter ref="A1:H1"/></worksheet>']
    ]);
    var a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = dosyaAdi; document.body.appendChild(a); a.click(); a.remove();
    return b;
  };
})();
