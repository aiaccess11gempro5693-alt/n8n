"""Слайд 19 «Апиксанта как вариант выбора при рецепте на МНН апиксабан».
Правки клиента: №50 — «Если нет оригинального препарата в наличии»; №51 — убрать выкладку (фото 3);
№52 — убрать пачки на прилавке (фото 2); №53 — «Апиксанта дешевле оригинального препарата*» + сноска о ценах;
№54 — «Альтернатива — Апиксанта**» + сноска о биоэквивалентности (лишняя «*» в конце текста клиента не ставится);
№3 — сноски единого размера. Чтобы сноски поместились, плашки подняты, фото чуть уменьшены (как на слайде 3).
Ретушь — точечная правка только фото-слоя (рамка-линия исходника остаётся поверх как была).
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from psd_tools import PSDImage
from psdedit import SRC, find, save, add_layer, raster_copy
from common import restyle
import footnotes

OUT = sys.argv[1]
A = os.path.join(OUT, 'assets')
psd = PSDImage.open(SRC + 'Кадр 19 Layers/Кадр 19.psd')
footnotes.add_logo_with_capsule(psd)

FN = [
    ('*', 'По данным реестра предельных отпускных цен, актуальным на 21.12.2026, зарегистрированная цена на препарат '
          'Апиксанта в среднем на 22% ниже оригинального препарата.'),
    ('', 'https://grls.rosminzdrav.ru/PriceLims.aspx?PageSize=&TradeName=%d0%90%d0%bf%d0%b8%d0%ba%d1%81%d0%b0%d0%bd%d1%82'
         '%d0%b0&INN=&OrgName=&RegNumber=&OrderNumber=&OuterState=60&token=05824fba-43c0-46f2-bb3e-b62a7ba70e34&OrderBy='
         'pklimprice&OrderType=desc'),
    ('**', 'Фармакокинетический профиль дженерика сопоставим с профилем оригинального препарата, что подтверждено '
           'исследованием биоэквивалентности BE-API01-23.'),
    ('', 'https://grls.rosminzdrav.ru/CIPermissionMini.aspx?CIStatementGUID=eef9bbdd-3057-4a6c-a5b9-e6b9e6d04bee&'
         'CIPermGUID=a9ac779e-8899-425e-af67-d00d512710bd'),
]
top = footnotes.replace(psd, FN, name='сноски (правки №53, №54, №3)')
st = footnotes.std_style()
fn_top = top - st['size'] * 0.75
TEXT_BOTTOM = 1007                       # низ текста плашек в исходнике
DY = -round(TEXT_BOTTOM - (fn_top - 26))  # поднять плашки так, чтобы текст закончился над сносками
PHOTO_TOP, PHOTO_BOTTOM = 345, 884
scale = (PHOTO_BOTTOM + DY - PHOTO_TOP) / (PHOTO_BOTTOM - PHOTO_TOP)
print('  сдвиг плашек', DY, 'масштаб фото', round(scale, 3))


_ref = {}


def REF_A(g, shape):
    """прозрачность фото-подложки: у «фото 3» фон обрезан фигурой с градиентной заливкой, которую библиотека
    рисует не так, как Photoshop (в ролике фото непрозрачное) — берём маску фото-фона соседнего «фото 2»
    (та же рамка), совмещённую по прямоугольнику фото"""
    rects = [x for x in g if x.kind == 'shape']
    out = np.zeros(shape, np.float32)
    if not rects:
        return out
    if 'a' not in _ref:
        p2 = find(psd, 'фото 2', 'group'); bg = [x for x in p2 if x.name.startswith('Gemini')][0]
        _ref['a'] = bg.composite().convert('RGBA').split()[3]
    r = rects[0]; w, h = r.bbox[2] - r.bbox[0], r.bbox[3] - r.bbox[1]
    ra = np.asarray(_ref['a'].resize((w, h), Image.LANCZOS), np.float32)
    ox, oy = r.bbox[0] - g.bbox[0], r.bbox[1] - g.bbox[1]
    hh, ww = min(h, shape[0] - oy), min(w, shape[1] - ox)
    out[oy:oy + hh, ox:ox + ww] = ra[:hh, :ww]
    return out


def patched_photo(g, asset, mask_box, feather, body_x=None):
    """фото без рамки-линии (в рамке исходной группы); внутри mask_box — правленный фрагмент.
    body_x: левее этой x в зоне правки исходный силуэт людей не берётся (там была выкладка),
    вместо него — силуэт рук с правки (по цвету кожи)"""
    box0 = g.bbox
    line = [x for x in g if x.name == 'линия обводки слева'][0]
    line.visible = False
    im = g.composite(viewport=box0).convert('RGBA'); line.visible = True
    a = np.asarray(im.split()[3], np.float32)
    ref = REF_A(g, a.shape)
    if asset:
        e = Image.open(os.path.join(A, asset)).convert('RGB').resize(im.size, Image.LANCZOS)
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rectangle(mask_box, fill=255)
        m = m.filter(ImageFilter.GaussianBlur(feather))
        rgb = Image.composite(e, im.convert('RGB'), m).convert('RGBA')
        mm = np.asarray(m, np.float32) / 255
        if body_x is None:
            inside = np.maximum(a, ref)
        else:
            xr = np.clip((np.arange(a.shape[1]) - body_x + 6) / 12, 0, 1)[None, :]
            ea = np.asarray(e, np.float32)
            skin = ((ea[..., 0] - ea[..., 2] > 28) & (ea[..., 0] > 120)).astype(np.uint8) * 255
            skin = Image.fromarray(skin).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
            inside = np.maximum.reduce([ref, a * xr, np.asarray(skin, np.float32)])
        a = a * (1 - mm) + inside * mm
        im = rgb
    if [x for x in g if x.kind == 'shape']:
        a = np.maximum(a, ref)
    im.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    return im, line


def place(im, bbox, name, below=None, above=None):
    l, t, r, b = bbox
    ox = (l + r) / 2
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    f = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
    f.paste(im, (round(ox + (l - ox) * scale), round(PHOTO_TOP + (t - PHOTO_TOP) * scale)), im)
    return add_layer(psd, f, name, above=above, below=below)


REF_A(find(psd, 'фото 3', 'group'), (600, 600))   # маску «фото 2» читаем, пока группа видима
for gname, asset, box, fe, label, bx in [('фото 1', None, None, 0, '', None),
                                     ('фото 2', 's19_photo2_no_packs.png', (90, 330, 270, 470), 10, ', правка №52: без пачек на прилавке', None),
                                     ('фото 3', 's19_photo3_no_display.png', (0, 150, 345, 536), 12, ', правка №51: без выкладки', 200)]:
    g = find(psd, gname, 'group')
    im, line = patched_photo(g, asset, box, fe, bx)
    lp = place(im, g.bbox, f'{gname} (уменьшено{label})', above=g)
    lc = line.composite().convert('RGBA')
    place_bbox = (g.bbox[0], g.bbox[1], g.bbox[2], g.bbox[3])
    f = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); f.paste(lc, line.bbox[:2], lc)
    place(f.crop(g.bbox), g.bbox, f'{gname}: линия обводки (уменьшено)', above=lp)
    g.visible = False

restyle(psd, find(psd, 'подзаголовок 3'), [('Если нет оригинального\rпрепарата в наличии', 'M', 'C')],
        'подзаголовок 3 (правка №50)')
restyle(psd, [x for x in psd.descendants() if x.name.startswith('Апиксанта дешевле')][0],
        [('Апиксанта дешевле\rоригинального препарата*', 'M', 'C')], 'текст плашки 2 (правка №53)')
restyle(psd, find(psd, 'Альтернатива — Апиксанта'), [('Альтернатива — Апиксанта**', 'M', 'C')], 'текст плашки 3 (правка №54)')
for b in ('буллит 1', 'буллит 2', 'буллит 3'):
    raster_copy(psd, find(psd, b, 'group'), f'{b} (выше на {-DY} px — место для сносок)', dy=DY,
                fade=(fn_top - 30, fn_top - 8))

print('слоёв:', save(psd, f'{OUT}/Кадр 19.psd', f'{OUT}/Кадр 19.png'))
