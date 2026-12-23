"""Слайд 2 — титул (героиня, свиток «Новая глава терапии апиксабаном»)
Доводка до ролика: капсула+логотип; свиток «…АПИКСАБАНОМ» (слой из 1-й волны) + «*»; тексты плашек как в ролике;
иконки плашек 1 и 3 как в ролике (в PSD другие — вырезаны из кадра раскадровки); блок сносок (в PSD его нет).
Правки клиента: №4 — нумерация «1. ОХЛП Апиксанта» (→ ГРЛС стал 2, GMP — 3, ссылки на плашке 3 сдвинуты);
№2 («20 И 60» → «20 и 60») — НЕ сделано: нет шрифта Gotham Narrow Medium (подписи упаковок);
№3 «сноски крупнее» — НЕ сделано: блок сносок занимает всё место под плашками, крупнее — только с перестройкой кадра.
"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from psd_tools import PSDImage
from psdtext import layout, render, text_runs, styled, layer_style, wrap
from psdedit import SRC, find, add_layer, save
import footnotes

OUT = sys.argv[1]
WB = '/home/user/n8n/docs/clients/apiksanta/storyboard-build'
V1 = '/home/user/n8n/docs/clients/apiksanta/Апиксанта_раскадровка_правки_ноябрь.pdf'
psd = PSDImage.open(SRC + 'Кадр 2 Layers/Кадр 2.psd')
footnotes.add_logo_with_capsule(psd)

# --- свиток (слой 1-й волны «ТЕРАПИИ АПИКСАБАНОМ») + звёздочка после «ГЛАВА»
sc = find(psd, 'Новая_глава свиток')
new = Image.open(f'{WB}/scroll_new.png').convert('RGBA')
full = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); full.paste(new, (88, 249), new)
d = ImageDraw.Draw(full)
d.text((88 + 709, 249 + 30), '*', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 34),
       fill=(92, 62, 32, 255))
add_layer(psd, full, 'свиток «…апиксабаном*» (как в ролике)', above=sc); sc.visible = False


# --- плашки: тексты как в ролике (+ правка №4 — нумерация ссылок)
def plaque(group, spans, name):
    lay = [l for l in find(psd, group, 'group') if l.kind == 'type'][0]
    rs = {r['font']: r for r in layer_style(lay)[0]}
    Md, Rg = rs['NeoSansPro-Medium'], rs['NeoSansPro-Regular']
    ch = []
    for text, w, sup in spans:
        ch += styled(text, Md if w == 'M' else Rg, sup=sup)
    lines, j, (x, y) = layout(lay, ch)
    add_layer(psd, render(lines, j, (x, y)), name, above=lay); lay.visible = False


plaque('буллит 1', [('Первый в РФ', 'M', False), (' европейский\rдженерик ', 'R', False), ('апиксабана**', 'M', False)],
       'текст плашки 1 (как в ролике)')
plaque('буллит 2', [('Доступная цена***', 'M', False), ('\rдля длительной терапии****', 'R', False)],
       'текст плашки 2 (как в ролике)')
plaque('буллит 3', [('Европейское производство', 'M', False), ('2', 'M', True), ('\rв соответствии со ', 'R', False),
                    ('стандартами GMP', 'M', False), ('3', 'M', True)],
       'текст плашки 3 (как в ролике; ссылки 2, 3 — правка №4)')

# --- иконки плашек 1 и 3 как в ролике: вырезаны из кадра раскадровки (белая плашка → прозрачность)
import fitz
doc = fitz.open(V1); px = fitz.Pixmap(doc, doc[1].get_images()[0][0])
v1 = np.frombuffer(px.samples, np.uint8).reshape(px.h, px.w, px.n)[..., :3].astype(np.float32)
for group, ink in (('буллит 1', (90, 110, 135)), ('буллит 3', (90, 110, 135))):
    ic = [l for l in find(psd, group, 'group') if l.name == 'иконка'][0]
    l, t, r, b = ic.bbox; l, t, r, b = l - 12, t - 12, r + 12, b + 12
    reg = v1[t:b, l:r]
    white = np.percentile(reg.reshape(-1, 3), 97, axis=0)
    ink_ = np.array(ink, np.float32)
    a = np.clip(((white - reg) * (white - ink_)).sum(2) / ((white - ink_) ** 2).sum(), 0, 1)
    a[a < 0.08] = 0
    rgba = np.dstack([np.broadcast_to(ink_, reg.shape), a[..., None] * 255]).astype(np.uint8)
    full = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); full.paste(Image.fromarray(rgba, 'RGBA'), (l, t))
    add_layer(psd, full, f'иконка {group[-1]} (как в ролике)', above=ic); ic.visible = False

# --- сноски: в PSD их нет — добавлены как в ролике (Montserrat Medium, белые), правка №4 — нумерация
paras = [p.replace('\xa0', ' ') for p in json.load(open(f'{WB}/fn2_paras.json', encoding='utf-8'))]
paras[5] = '1. ' + paras[5]
paras[6] = paras[6].replace('1. Государственный', '2. Государственный')
paras[7] = paras[7].replace('2. Сведения', '3. Сведения')
size = 13.0                              # как в 1-й волне: самый крупный кегль, при котором блок влезает под плашки
while True:
    st = dict(font='Montserrat-Medium', size=size, caps=0, tracking=-20, hs=1, vs=1, leading=size * 1.06,
              color=(255, 255, 255))
    lines = wrap(styled(' '.join(paras), st), 1853 - 67)
    if len(lines) * st['leading'] <= 1074 - 984 or size <= 9:
        break
    size -= 0.5
print('сноски слайда 2: кегль', size, 'строк', len(lines))
first = 1072 - st['leading'] * (len(lines) - 1)
add_layer(psd, render(lines, 0, (67, first)), 'сноски (как в ролике + правка №4)')

print('слоёв:', save(psd, f'{OUT}/Кадр 2.psd', f'{OUT}/Кадр 2.png'))
