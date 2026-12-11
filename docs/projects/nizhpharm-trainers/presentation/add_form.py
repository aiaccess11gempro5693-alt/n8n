"""Добавляет в PDF кликабельные галочки и поля комментариев (AcroForm)."""
import json, os
from pypdf import PdfReader, PdfWriter
from pypdf.generic import (NameObject, DictionaryObject, ArrayObject, FloatObject, NumberObject,
                           TextStringObject, BooleanObject, StreamObject)
D = os.path.dirname(os.path.abspath(__file__))
r = PdfReader(os.path.join(D, 'deck-raw.pdf')); w = PdfWriter(); w.append(r)
for pg in w.pages:
    for img in pg.images:
        try:
            pil = img.image
            if pil.mode in ('RGB', 'L') and len(img.data) > 60000:
                img.replace(pil, quality=80)
        except Exception as e:
            print('skip image', e)
w.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
fields = json.load(open(os.path.join(D, 'fields.json')))
K = 0.75  # px -> pt

def stream(w_, data, bbox):
    s = StreamObject(); s._data = data.encode()
    s.update({NameObject('/Type'): NameObject('/XObject'), NameObject('/Subtype'): NameObject('/Form'),
              NameObject('/BBox'): ArrayObject([FloatObject(v) for v in bbox])})
    return w_._add_object(s)

helv = w._add_object(DictionaryObject({NameObject('/Type'): NameObject('/Font'), NameObject('/Subtype'): NameObject('/Type1'),
                                       NameObject('/BaseFont'): NameObject('/Helvetica'), NameObject('/Encoding'): NameObject('/WinAnsiEncoding')}))
zadb = w._add_object(DictionaryObject({NameObject('/Type'): NameObject('/Font'), NameObject('/Subtype'): NameObject('/Type1'),
                                       NameObject('/BaseFont'): NameObject('/ZapfDingbats')}))
allf = ArrayObject()
for f in fields:
    page = w.pages[f['page']]; H = float(page.mediabox.height)
    x0 = f['x'] * K; y1 = H - f['y'] * K; x1 = x0 + f['w'] * K; y0 = y1 - f['h'] * K
    rect = ArrayObject([FloatObject(v) for v in (x0, y0, x1, y1)])
    if f['type'] == 'cb':
        sw, sh = x1 - x0, y1 - y0
        on = stream(w, f'q 0.122 0.541 0.247 RG 2.6 w 1 J 1 j 3.6 {sh*0.52:.2f} m {sw*0.42:.2f} 3.8 l {sw-3.2:.2f} {sh-3.6:.2f} l S Q', [0, 0, sw, sh])
        off = stream(w, '', [0, 0, sw, sh])
        a = DictionaryObject({NameObject('/Type'): NameObject('/Annot'), NameObject('/Subtype'): NameObject('/Widget'),
            NameObject('/FT'): NameObject('/Btn'), NameObject('/T'): TextStringObject(f['name']), NameObject('/TU'): TextStringObject(f['label']),
            NameObject('/Rect'): rect, NameObject('/F'): NumberObject(4), NameObject('/V'): NameObject('/Off'), NameObject('/AS'): NameObject('/Off'),
            NameObject('/AP'): DictionaryObject({NameObject('/N'): DictionaryObject({NameObject('/Yes'): on, NameObject('/Off'): off})}),
            NameObject('/MK'): DictionaryObject({NameObject('/CA'): TextStringObject('4')}),
            NameObject('/DA'): TextStringObject('/ZaDb 0 Tf 0.122 0.541 0.247 rg')})
    else:
        a = DictionaryObject({NameObject('/Type'): NameObject('/Annot'), NameObject('/Subtype'): NameObject('/Widget'),
            NameObject('/FT'): NameObject('/Tx'), NameObject('/T'): TextStringObject(f['name']), NameObject('/TU'): TextStringObject('Комментарий'),
            NameObject('/Rect'): rect, NameObject('/F'): NumberObject(4), NameObject('/Ff'): NumberObject(0),
            NameObject('/DA'): TextStringObject('/Helv 12 Tf 0.06 0.23 0.15 rg')})
    a[NameObject('/P')] = page.indirect_reference
    ref = w._add_object(a)
    if '/Annots' not in page: page[NameObject('/Annots')] = ArrayObject()
    page['/Annots'].append(ref); allf.append(ref)
w._root_object[NameObject('/AcroForm')] = DictionaryObject({NameObject('/Fields'): allf, NameObject('/NeedAppearances'): BooleanObject(False),
    NameObject('/DR'): DictionaryObject({NameObject('/Font'): DictionaryObject({NameObject('/Helv'): helv, NameObject('/ZaDb'): zadb})}), NameObject('/DA'): TextStringObject('/Helv 12 Tf 0 g')})
w.add_metadata({'/Title': 'Левомеколь — тренажёры для первого стола. Предложение'})
out = os.path.join(D, 'Левомеколь_тренажёры_предложение.pdf')
with open(out, 'wb') as fh: w.write(fh)
print(out, len(allf), 'fields')
