"""Слайд 17 «Что еще важно сказать покупателю с рецептом на апиксабан?»
Доводка до ролика: капсула+логотип; тексты плашек (строчные/заглавные); «Карточка-памятка пациента» — заголовок
с линиями, вывод — в белой плашке с иконкой (как в ролике).
Правки клиента: №40 — «…покупателю с рецептом на апиксабан?» (2 строки); №41 — «…препарата Апиксанта находится
листок-вкладыш и карточка-памятка пациента»; №42 — «возможными нежелательными реакциями и правилами приема»;
№43 — листок в руке: по решению 23.12 текст на нём не должен читаться — листок чистый (точечная правка фрагмента);
№44 — ссылки ¹, ² привязаны к тексту; №45–48 — сноски; №3 — сноски единого размера.
Правая колонка уплотнена, чтобы поместились 2-строчный заголовок и 3-строчный подзаголовок.
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from psd_tools import PSDImage
from psdedit import SRC, find, save, add_layer, raster_copy
from psdtext import render, wrap
from common import restyle, spans_to_chars
import footnotes

OUT = sys.argv[1]
# вариант «pack» — отдельная картинка: упаковка в руке, из нее достают вкладыш; колонн с упаковками нет.
# по умолчанию — вариант для презентации: чистый листок в руке (как утверждено).
PACK = len(sys.argv) > 2 and sys.argv[2].startswith('pack')
# pack-navy / pack-teal — вариант в двухцветной форме фармацевта (цветная ткань с белой фигурной вставкой),
# чтобы вкладыш не сливался с белым халатом
WAVE = sys.argv[2].split('-', 1)[1] if PACK and '-' in sys.argv[2] else ''
ASSET = os.path.join(OUT, 'assets', 's17_leaflet_blank.png')
PACK_ASSET = os.path.join(OUT, 'assets', 's17_pack_leaflet.png')
PERSON_MASK = os.path.join(OUT, 'assets', 's17_pack_leaflet_person.png')
psd = PSDImage.open(SRC + 'Кадр 17 Layers/Кадр 17.psd')
footnotes.add_logo_with_capsule(psd)


def stretch_v(img, new_h, cap):
    """растянуть по вертикали, сохранив верхние/нижние cap строк (скругления, линии)"""
    w, h = img.size
    top, mid, bot = img.crop((0, 0, w, cap)), img.crop((0, cap, w, h - cap)), img.crop((0, h - cap, w, h))
    out = Image.new('RGBA', (w, new_h), (0, 0, 0, 0))
    out.paste(top, (0, 0)); out.paste(mid.resize((w, new_h - 2 * cap), Image.LANCZOS), (0, cap)); out.paste(bot, (0, new_h - cap))
    return out


def full_at(img, x, y):
    f = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); f.paste(img, (round(x), round(y)), img); return f


# --- заголовок в 2 строки (№40): подложка выше; фото (с головой фармацевта) — над подложкой
pl = find(psd, 'подложка заголовка'); l, t, r, b = pl.bbox
add_layer(psd, full_at(stretch_v(pl.composite().convert('RGBA'), 168, 30), l, t),
          'подложка заголовка (выше — заголовок в 2 строки; под фото, чтобы голова была поверх)',
          above=find(psd, 'фон')); pl.visible = False
restyle(psd, find(psd, 'заголовок'), [('Что еще ', 'M', 'C'), ('важно сказать покупателю\rс рецептом на апиксабан?', 'B', 'C')],
        'заголовок (правка №40)')
if PACK:
    # фото: в правой руке — упаковка Апиксанты, левой фармацевт достаёт из неё сложенный вкладыш (№43 + просьба после
    # созвона); правка фото совмещена с оригиналом по точкам, из неё берутся только руки/упаковка/вкладыш (лицо и фон — исходные)
    foto = find(psd, 'фото', 'group')
    box0 = foto.bbox
    line = [x for x in foto if x.name == 'линия обводки слева'][0]
    line.visible = False
    src = foto.composite(viewport=box0).convert('RGBA')
    line.visible = True
    new = Image.open(PACK_ASSET if not WAVE else os.path.join(OUT, 'assets', f's17_pack_leaflet_uniform_{WAVE}.png')).convert('RGB')
    m = Image.new('L', src.size, 0); top_ = int(os.environ.get('MASK_TOP', 330))   # для V-выреза граница правки выше — иначе останется край старого воротника
    ImageDraw.Draw(m).rectangle((8, top_, src.width, src.height), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(14 if top_ >= 330 else 8))
    rgb = Image.composite(new, src.convert('RGB'), m).convert('RGBA')
    # прозрачность: фон аптеки (полупрозрачный градиент, как в исходнике) + силуэт фигуры с новой позой рук
    fon = [x for x in foto if x.name == 'фон аптека'][0]
    fa = np.zeros((src.height, src.width), np.float32)
    fc = np.asarray(fon.composite().convert('RGBA').split()[3], np.float32)
    fa[fon.bbox[1] - box0[1]:fon.bbox[3] - box0[1], fon.bbox[0] - box0[0]:fon.bbox[2] - box0[0]] = fc
    pm = PERSON_MASK if not WAVE else os.path.join(OUT, 'assets', f's17_pack_leaflet_uniform_{WAVE}_person.png')
    person = np.asarray(Image.open(pm).convert('L'))
    import cv2   # только сама фигура: самый большой связный кусок маски
    n, lab, stats, _ = cv2.connectedComponentsWithStats((person > 128).astype(np.uint8))
    big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    person = person.astype(np.float32) * (cv2.dilate((lab == big).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
    mm = np.asarray(m, np.float32) / 255
    oa = np.asarray(src.split()[3], np.float32)
    alpha = oa * (1 - mm) + np.maximum(fa, person) * mm
    rgb.putalpha(Image.fromarray(alpha.clip(0, 255).astype(np.uint8)))
    im = full_at(rgb, *box0[:2])
    lay_f = add_layer(psd, im, 'фото (правка №43: упаковка в руке, из нее достают вкладыш' + (', двухцветная форма фармацевта)' if WAVE else ')'), above=foto); foto.visible = False
    lc = line.composite().convert('RGBA')
    add_layer(psd, full_at(lc, *line.bbox[:2]), 'фото: линия обводки (исходная)', above=lay_f)
else:
    # фото + чистый листок (№43)
    foto = find(psd, 'фото', 'group')
    im = full_at(foto.composite().convert('RGBA'), *foto.bbox[:2])
    BOX = (70, 560, 430, 900)
    new = Image.open(ASSET).convert('RGB').resize((BOX[2] - BOX[0], BOX[3] - BOX[1]), Image.LANCZOS)
    m = Image.new('L', new.size, 0); ImageDraw.Draw(m).polygon([(30, 60), (250, 25), (330, 300), (120, 330), (40, 250)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(8))
    reg = im.crop(BOX); a = reg.split()[3]
    reg = Image.composite(new, reg.convert('RGB'), m).convert('RGBA'); reg.putalpha(a)
    im.paste(reg, BOX[:2])
    add_layer(psd, im, 'фото (правка №43: листок без текста)', above=foto); foto.visible = False

# --- подзаголовок в 3 строки (№41, ссылка ¹ — №44), подложка выше
sp = find(psd, 'подложка подзаголовка'); l, t, r, b = sp.bbox
sp.visible = False
x = np.arange(1920)[None, :]


def hline(yl, x0, x1, name, above, ramp=260):
    a = np.zeros((1080, 1920), np.float32); a[yl:yl + 2] = 1
    a *= np.clip(np.minimum(x - x0, x1 - x) / ramp, 0, 1) * 0.75
    rgba = np.dstack([np.zeros((1080, 1920, 3)) + np.array([49, 77, 92]), a[..., None] * 255]).astype(np.uint8)
    return add_layer(psd, Image.fromarray(rgba, 'RGBA'), name, above=above)


hline(214, 940, 1850, 'линия над подзаголовком (как в ролике)', sp)
hline(398, 940, 1850, 'линия под подзаголовком (как в ролике)', sp)
restyle(psd, find(psd, 'подзаголовок'),
        [('В каждой упаковке препарата ', 'M', 'C'), ('Апиксанта', 'B', 'C'),
         ('\rнаходится листок-вкладыш', 'B', 'C'), ('1', 'B', 'S'), ('\rи карточка-памятка пациента', 'B', 'C')],
        'подзаголовок (правки №41, №44)', dy=44)


def grp_text(g):
    return [x for x in find(psd, g, 'group') if x.kind == 'type'][0]


restyle(psd, grp_text('буллит 1'), [('с ключевой информацией', 'M', 'C'), ('\rпо применению, противопоказаниям', 'R', '')],
        'текст плашки 1 (как в ролике)')
restyle(psd, grp_text('буллит 2'), [('возможными нежелательными\rреакциями', 'M', 'C'), (' и правилами приема', 'R', '')],
        'текст плашки 2 (правка №42)')
raster_copy(psd, find(psd, 'буллит 1', 'group'), 'плашка 1 (ниже на 83 px)', dy=83)
raster_copy(psd, find(psd, 'буллит 2', 'group'), 'плашка 2 (ниже на 74 px)', dy=74)

# --- «Карточка-памятка пациента» — заголовок с линиями (как в ролике)
b3 = find(psd, 'буллит 3', 'group'); t3 = grp_text('буллит 3')
# заголовок с линиями — тем же стилем, что подзаголовок слайда (одна роль — один шрифт, кегль и цвет)
ch = spans_to_chars(find(psd, 'подзаголовок'), [('Карточка-памятка', 'B', 'C'), (' пациента', 'M', 'C')])
lay_card = add_layer(psd, render(wrap(ch, None), 2, (1445, 754)), '«Карточка-памятка пациента» (стиль подзаголовка)', above=b3)
for yl in (705, 779):
    hline(yl, 990, 1900, 'линия заголовка «Карточка-памятка» (как в ролике)', lay_card)

# --- вывод в белой плашке с иконкой (как в ролике); ссылка ² — №44
SS = 4; X0, Y0, Y1 = 1035, 786, 992
m = Image.new('L', (1920 * SS, 1080 * SS), 0)
ImageDraw.Draw(m).rounded_rectangle((X0 * SS, Y0 * SS, 2100 * SS, Y1 * SS), radius=100 * SS, fill=255)
m = np.asarray(m.resize((1920, 1080), Image.LANCZOS), np.float32) / 255
m *= 0.93 * np.clip(1 - (x - 1500) / 900, 0.55, 1)
rgba = np.dstack([np.full((1080, 1920, 3), 255.0), m[..., None] * 255]).astype(np.uint8)
lay_v = add_layer(psd, Image.fromarray(rgba, 'RGBA'), 'плашка вывода (как в ролике)', above=b3)
ic = [x for x in b3 if x.name == 'иконка'][0].composite().convert('RGBA')
ic = ic.resize((round(ic.width * 1.6), round(ic.height * 1.6)), Image.LANCZOS)
lay_i = add_layer(psd, full_at(ic, 1112 - ic.width / 2, 885 - ic.height / 2), 'иконка вывода (как в ролике)', above=lay_v)
vt = find(psd, 'вывод')
# текст вывода — тем же стилем, что текст плашек выше (кегль, цвет), без уменьшения; переносы — по ширине плашки
ch = spans_to_chars(t3, [('Она помогает напомнить о регулярности приема', 'M', 'C'),
                         (' и информирует других медицинских специалистов о том, что пациент ', 'R', ''),
                         ('получает антикоагулянтную терапию', 'M', 'C'), ('2', 'M', 'S')])
tv = render(wrap(ch, 680), 0, (10, 40), canvas=(1400, 320))
bb = tv.getbbox(); tv = tv.crop(bb)
print('  вывод: строк', len(wrap(ch, 680)), 'высота', tv.height)
add_layer(psd, full_at(tv, 1190, 889 - tv.height / 2), 'текст вывода (как в ролике + «²»)', above=lay_i)
for n in ('подложка вывода', 'вывод'):
    find(psd, n).visible = False
b3.visible = False

if PACK:   # отдельная картинка: колонны с упаковками убраны, упаковка только в руке
    for c in ('колона 2', 'колонна 1', 'упаковка 5 мг', 'упаковка 2,5'):
        find(psd, c).visible = False
else:
    for c in ('колона 2', 'колонна 1'):
        raster_copy(psd, find(psd, c), f'{c} (растворяется над сносками)', fade=(990, 1018))
footnotes.replace(psd, [
    ('1', 'Листок-вкладыш: содержит сведения о показаниях, противопоказаниях, способе приема, возможных нежелательных '
          'реакциях и хранении.'),
    ('2', 'Согласно тексту карточки-памятки Апиксанты, ее рекомендуется всегда иметь при себе; она содержит данные о дозе, '
          'показании и предупреждает других врачей о приеме апиксабана.'),
], name='сноски (правки №45–48, №3)')

name = ('Слайд17_упаковка_и_вкладыш_без_колонн' + (f'_форма_{WAVE}' if WAVE else '')) if PACK else 'Кадр 17'
print('слоёв:', save(psd, f'{OUT}/{name}.psd', f'{OUT}/{name}.png'))
