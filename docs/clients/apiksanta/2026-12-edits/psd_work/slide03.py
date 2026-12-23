"""Слайд 3 «Апиксанта — первый в РФ* дженерик апиксабана» (три показания)
Доводка до ролика: капсула+логотип; «*» в заголовке; тексты плашек как в ролике; сноски как в ролике.
Правки клиента: №5 — «*» в подзаголовке → «¹» = ОХЛП (дата доступа 21.12.2026); №6 — иконки по единому подходу
(вариант 1: сердце — суставы — вены и лёгкие с очагами поражения); №7 — поменять местами сосуд справа и по центру;
№8–10 — сноска 1 в конце каждого показания.
НЕ сделано (нужно решение/шрифт): подписи упаковок «20 и 60 таблеток»/«**» — нет шрифта Gotham Narrow Medium;
№3 «сноски крупнее» — на этом слайде некуда: сноски вплотную под плашками, без перестройки кадра не помещаются.
"""
import sys
from PIL import Image
from psd_tools import PSDImage
from psdtext import layout, render, text_runs, styled, layer_style
from psdedit import SRC, find, add_layer, save
import footnotes

OUT = sys.argv[1]
psd = PSDImage.open(SRC + 'Кадр 3 Layers/Кадр 3.psd')
p9 = PSDImage.open(SRC + 'Кадр 10 Layers/Кадр 9.psd')
footnotes.add_logo_with_capsule(psd)


def retype(layer, chars, name, dx=0, dy=0):
    lines, j, (x, y) = layout(layer, chars)
    add_layer(psd, render(lines, j, (x + dx, y + dy)), name, above=layer)
    layer.visible = False


def group_layer(group, name):
    g = find(psd, group, 'group')
    return [l for l in g if l.name == name][0]


# заголовок: «… В РФ* …» (как в ролике)
t = find(psd, 'заголовок'); ch = text_runs(t)
i = ''.join(c for c, _ in ch).index('РФ') + 2
ch = ch[:i] + [('*', ch[i - 1][1])] + ch[i:]
retype(t, ch, 'заголовок (как в ролике)')

# подзаголовок: «…от 18 лет*» → «…от 18 лет¹» (правка №5)
s = find(psd, 'подзаголовок'); ch = text_runs(s)
k = max(i for i, (c, _) in enumerate(ch) if c == '*')
ch = ch[:k] + styled('1', ch[k - 1][1], sup=True) + ch[k + 1:]
retype(s, ch, 'подзаголовок (правка №5)')

# плашки: тексты как в ролике + «¹» (правки №8–10)
M = dict(layer_style([l for l in find(psd, 'буллит 1', 'group') if l.kind == 'type'][0])[0][0]); M['caps'] = 0
C = dict(M); C['caps'] = 2
P1 = (styled('для профилактики инсульта', C) + styled('\rи системной тромбоэмболии\rу взрослых пациентов ', M) +
      styled('с неклапанной', C) + styled('\r', M) + styled('фибрилляцией предсердий', C) +
      styled(', имеющих\rодин или несколько факторов риска\rтромбоэмболических осложнений**', M) + styled('1', M, sup=True))
P2 = styled('Для профилактики венозной\rтромбоэмболии у пациентов после\rпланового эндопротезирования\rтазобедренного или коленного\rсустава', M) + styled('1', M, sup=True)
P3 = styled('Для лечения тромбоза глубоких\rвен и тромбоэмболии легочных\rартерий (ТЭЛА), а также\rдля профилактики\rих рецидивов', M) + styled('1', M, sup=True)
for grp, txt, n in (('буллит 1', P1, 8), ('буллит 2', P2, 9), ('буллит 3', P3, 10)):
    lay = [l for l in find(psd, grp, 'group') if l.kind == 'type'][0]
    retype(lay, txt, f'текст показания (как в ролике + правка №{n})')

# иконки (правка №6): 1 — сердце (как есть), 2 — суставы (иконка из слайда 9), 3 — вены + лёгкие с очагами
def icon_img(layer):
    return layer.composite().convert('RGBA')


def place_icon(target, img):
    l, t, r, b = target.bbox
    cx, cy, size = (l + r) / 2, (t + b) / 2, max(r - l, b - t)
    k = size / max(img.size); img = img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS)
    full = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); full.paste(img, (round(cx - img.width / 2), round(cy - img.height / 2)), img)
    return full


knee = icon_img([l for l in [x for x in p9.descendants() if x.name == 'иконка 2' and x.is_group()][0] if l.name == 'иконка'][0])
leg = icon_img([l for l in [x for x in p9.descendants() if x.name == 'иконка 3' and x.is_group()][0] if l.name == 'иконка'][0])
ic2 = group_layer('иконка 2', 'иконка'); ic3 = group_layer('иконка 3', 'иконка')
add_layer(psd, place_icon(ic2, knee), 'иконка: суставы (правка №6)', above=ic2); ic2.visible = False
lungs = icon_img(ic3)
h = max(leg.height, lungs.height)
pair = Image.new('RGBA', (leg.width + lungs.width + 10, h), (0, 0, 0, 0))
pair.paste(leg, (0, h - leg.height), leg); pair.paste(lungs, (leg.width + 10, h - lungs.height), lungs)
l, t, r, b = ic3.bbox
box = type('B', (), {'bbox': (l - 14, t - 6, r + 14, b + 6)})
add_layer(psd, place_icon(box, pair), 'иконка: вены и лёгкие с очагами (правка №6)', above=ic3); ic3.visible = False

# правка №7: поменять местами сосуды в кружках (по центру ↔ справа)
v2 = group_layer('фото 2', 'Увеличение вена'); v3 = group_layer('фото 3', 'Увеличение вена')
i2, i3 = v2.composite().convert('RGBA'), v3.composite().convert('RGBA')
for dst, src_img, n in ((v2, i3, 'по центру'), (v3, i2, 'справа')):
    l, t, r, b = dst.bbox
    im = src_img.resize((r - l, b - t), Image.LANCZOS)
    full = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); full.paste(im, (l, t), im)
    add_layer(psd, full, f'сосуд {n} (правка №7, поменяны местами)', above=dst); dst.visible = False

# сноски (как в ролике + правка №5); размер прежний — см. docstring
footnotes.replace(psd, [
    ('', 'ТЭЛА - тромбоэмболия легочной артерии'),
    ('*', 'По состоянию на 11.03.2026 Апиксанта является первым дженериком апиксабана, введённым в гражданский оборот. '
          'По сведениям о лекарственных средствах, вводимых в гражданский оборот в РФ, опубликованных на сайте Росздравнадзора'),
    ('**', 'Пациентам имеющих один или несколько факторов риска тромбоэмболических осложнений, таких как инсульт или '
           'транзиторная ишемическая атака в анамнезе, возраст 75 лет и старше, АГ, СД, сопровождающаяся симптомами ХСН '
           '(ФК II и выше по NYHA).'),
    ('1', 'ОХЛП Апиксанта. ЛП-№(010414)-(РГ-RU). Сайт уполномоченного органа (экспертной организации) '
          'https://lk.regmed.ru/Register/EAEU_SmPC. Дата доступа 21.12.2026'),
], name='сноски (как в ролике + правка №5)', scale=1.0, last_baseline=1062)

print('слоёв:', save(psd, f'{OUT}/Кадр 3.psd', f'{OUT}/Кадр 3.png'))
