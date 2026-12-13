# -*- coding: utf-8 -*-
"""Rapor Excel (.xlsx) üretici. Gerçek Excel dosyası: sayılar sayı, para biçimli, başlık sabit,
süzgeç açık, toplam satırı süzgece göre yeniden hesaplanır (SUBTOTAL).

Sektör dili: sütun başlıklarındaki "Müşteri" ve "Ürün" sözleri işletmenin kendi terimine döner
(Misafir, Üye, Öğrenci; Yemek gibi). Panel ekranı bunu tarayıcıda yapıyor; dosya sunucuda
üretildiği için aynı çeviri burada da yapılır.
"""
import io
import re
from datetime import datetime, timedelta, timezone
try:
    from zoneinfo import ZoneInfo
    _TR = ZoneInfo("Europe/Istanbul")
except Exception:                                          # noqa: BLE001
    _TR = timezone(timedelta(hours=3))


def _simdi():
    """Türkiye saatiyle şimdi (sunucu başka saat diliminde olsa da rapor tarihi doğru çıkar)."""
    return datetime.now(_TR)

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
PARA = '#,##0.00 "₺"'
YUZDE = '0.0"%"'
SAYI = "#,##0"
_HEAD = PatternFill("solid", fgColor="1F3A5F")
_TOT = PatternFill("solid", fgColor="EEF2F7")
_LINE = Side(style="thin", color="D5DBE3")
_BAD = re.compile(r"[\[\]:*?/\\]")


def sayfa_adi(s, used=()):
    s = _BAD.sub(" ", str(s or "Rapor")).strip()[:31] or "Rapor"
    base, i = s, 2
    while s.lower() in {u.lower() for u in used}:
        suf = " %d" % i
        s = base[:31 - len(suf)] + suf
        i += 1
    return s


def dosya_adi(s):
    s = re.sub(r"[^A-Za-z0-9._-]+", "-", str(s or "rapor")).strip("-")
    return (s or "rapor")[:80]


def _tr_lower(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def _ceviri(label, terms, yemek=False):
    """Başlıktaki Müşteri/Ürün sözlerini işletmenin terimiyle değiştirir (büyük/küçük harf korunur)."""
    t = terms or {}
    pairs = []
    if t.get("musteri") and t["musteri"] != "Müşteri":
        pairs.append(("Müşteriler", t.get("musteriler") or t["musteri"]))
        pairs.append(("Müşteri", t["musteri"]))
    if yemek:
        pairs += [("Ürünler", "Yemekler"), ("Ürün", "Yemek")]
    out = str(label)
    for a, b in pairs:
        out = out.replace(a, b)
    return out


def _hucre(ws, r, c, v, typ):
    cell = ws.cell(row=r, column=c)
    if typ in ("para", "num", "yuzde"):
        try:
            f = float(v)
            cell.value = int(f) if (typ == "num" and f == int(f)) else f
        except (TypeError, ValueError):
            cell.value = 0
        cell.number_format = {"para": PARA, "yuzde": YUZDE}.get(typ, SAYI if isinstance(cell.value, int) else "#,##0.00")
        cell.alignment = Alignment(horizontal="right")
        return cell
    s = "" if v is None else str(v)
    cell.value = s
    if s[:1] in ("=", "+", "-", "@"):               # müşteri adı gibi dışarıdan gelen metin formül sayılmasın
        cell.data_type = "s"
    return cell


def sayfa_ekle(wb, ad, cols, rows, terms=None, yemek=False, not_=""):
    """cols: [{key,label,type,sum}]; rows: sözlük listesi. Üstte not satırı varsa tablo 3. satırdan başlar."""
    ws = wb.create_sheet(sayfa_adi(ad, [x.title for x in wb.worksheets]))
    r0 = 1
    if not_:
        ws.cell(row=1, column=1, value=str(not_)).font = Font(italic=True, color="5B6573")
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(len(cols), 1))
        ws.cell(row=1, column=1).alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[1].height = 34
        r0 = 3
    for j, c in enumerate(cols, 1):
        h = ws.cell(row=r0, column=j, value=_ceviri(c["label"], terms, yemek))
        h.font = Font(bold=True, color="FFFFFF")
        h.fill = _HEAD
        h.alignment = Alignment(horizontal="right" if c.get("type") in ("para", "num", "yuzde") else "left", vertical="center", wrap_text=True)
    ws.row_dimensions[r0].height = 26
    for i, x in enumerate(rows, r0 + 1):
        for j, c in enumerate(cols, 1):
            cell = _hucre(ws, i, j, x.get(c["key"]), c.get("type"))
            cell.border = Border(bottom=_LINE)
    son = r0 + len(rows)
    if rows:
        ws.auto_filter.ref = "A%d:%s%d" % (r0, get_column_letter(len(cols)), son)
    ws.freeze_panes = ws.cell(row=r0 + 1, column=1)
    if rows and any(c.get("sum") for c in cols):
        t = son + 1
        ws.cell(row=t, column=1, value="Toplam").font = Font(bold=True)
        for j, c in enumerate(cols, 1):
            cell = ws.cell(row=t, column=j)
            cell.fill = _TOT
            if c.get("sum"):
                L = get_column_letter(j)
                cell.value = "=SUBTOTAL(109,%s%d:%s%d)" % (L, r0 + 1, L, son)
                cell.number_format = PARA if c.get("type") == "para" else "#,##0.##"
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal="right")
        ws.cell(row=t, column=1).fill = _TOT
    for j, c in enumerate(cols, 1):
        w = max([len(str(_ceviri(c["label"], terms, yemek)))] + [len(str(x.get(c["key"]) if x.get(c["key"]) is not None else "")) for x in rows[:300]])
        ws.column_dimensions[get_column_letter(j)].width = max(10, min(44, w + 3 if c.get("type") not in ("para",) else max(w + 3, 14)))
    ws.sheet_view.showGridLines = False
    return ws


def kitap(sayfalar, terms=None, yemek=False, baslik="", firma="", aralik=""):
    """sayfalar: [(ad, cols, rows, not)]. Birinci sayfa künye sayfasıdır (firma, aralık, üretim zamanı)."""
    wb = Workbook()
    wb.remove(wb.active)
    ws = wb.create_sheet("Künye")
    ws.sheet_view.showGridLines = False
    ws["A1"] = baslik or "Rapor"
    ws["A1"].font = Font(bold=True, size=15, color="1F3A5F")
    satir = [("İşletme", firma or "-"), ("Dönem", aralik or "-"),
             ("Hazırlanma", _simdi().strftime("%d.%m.%Y %H:%M")),
             ("Sayfalar", ", ".join(s[0] for s in sayfalar))]
    for i, (k, v) in enumerate(satir, 3):
        ws.cell(row=i, column=1, value=k).font = Font(bold=True)
        ws.cell(row=i, column=2, value=str(v))
    ws.column_dimensions["A"].width = 16
    ws.column_dimensions["B"].width = 70
    for ad, cols, rows, nt in sayfalar:
        sayfa_ekle(wb, ad, cols, rows, terms, yemek, nt)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


async def baglam(db):
    """İşletmenin sektör terimleri, yemek firması mı, firma adı (liste dışa aktarımları için)."""
    sec = ""
    try:
        import blocks
        _m, sec, _e = await blocks.firma_modulleri(db)
    except Exception:                                              # noqa: BLE001
        d = await db.app_settings.find_one({"_id": "yp_pack"}, {"_id": 0}) or {}
        sec = d.get("sector") or ""
    try:
        import yp
        terms = yp.terms(sec)
    except Exception:                                              # noqa: BLE001
        terms = {}
    g = await db.app_settings.find_one({"_id": "global"}, {"_id": 0, "company_name": 1}) or {}
    return terms, sec in ("lokanta", "kafe", "pastane", "restoran"), (g.get("company_name") or "").strip()


async def liste_xlsx(db, baslik, cols, rows):
    """Liste dışa aktarımı için tek sayfalı gerçek .xlsx; base64 metin döner."""
    import base64
    terms, yemek, firma = await baglam(db)
    veri = kitap([(baslik, cols, rows, "")], terms, yemek, baslik=baslik, firma=firma,
                 aralik=_simdi().strftime("%d.%m.%Y"))
    return base64.b64encode(veri).decode("ascii")
