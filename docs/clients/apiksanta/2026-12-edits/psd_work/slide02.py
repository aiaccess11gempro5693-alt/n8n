"""Слайд 2 — титул (героиня, свиток «Новая глава терапии апиксабаном»)
Доводка до ролика: капсула+логотип; свиток «…АПИКСАБАНОМ» (слой из 1-й волны) + «*»; тексты плашек как в ролике;
иконки плашек 1 и 3 как в ролике (в PSD другие — вырезаны из кадра раскадровки); блок сносок (в PSD его нет).
Правки клиента: №4 — нумерация «1. ОХЛП Апиксанта» (→ ГРЛС стал 2, GMP — 3, ссылки на плашке 3 сдвинуты);
№2 — подписи упаковок «20 и 60 таблеток» (строчная «и»), Gotham Narrow Black + Gotham Pro Narrow Medium;
№3 — сноски крупнее: по решению 23.12 упаковки с подписями подняты на 60 px, сноски — максимальным кеглем,
который помещается между плашкой «…стандартами GMP» (с отступом) и низом кадра.
"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from psd_tools import PSDImage
from psdtext import layout, render, text_runs, styled, layer_style, wrap
from psdedit import SRC, find, add_layer, save, raster_copy
from common import scroll_asterisk, caption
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
scl = add_layer(psd, full, 'свиток «…апиксабаном» (как в ролике)', above=sc); sc.visible = False
scroll_asterisk(psd, scl)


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

# --- подписи упаковок (правка №2) и упаковки выше на 60 px (место под сноски)
DY = -60
caption(psd, 'описание 1', '5мг, 20 и 60 таблеток', 'подпись упаковки 5 мг (правка №2)')
caption(psd, 'описание 2', '2,5мг, 20 и 60 таблеток', 'подпись упаковки 2,5 мг (правка №2)')
for name, kind in (('упаковка 5мг', None), ('описание 1', 'group'), ('упаковка 2,5мг', None), ('описание 2', 'group')):
    raster_copy(psd, find(psd, name, kind), f'{name} (выше на 60 px — место под сноски)', dy=DY)

# --- сноски: в PSD их нет — добавлены как в ролике, единым стилем сносок; правка №4 — нумерация
paras = [p.replace('\xa0', ' ') for p in json.load(open(f'{WB}/fn2_paras.json', encoding='utf-8'))]
paras[5] = '1. ' + paras[5]
paras[6] = paras[6].replace('1. Государственный', '2. Государственный')
paras[7] = paras[7].replace('2. Сведения', '3. Сведения')
TOP = find(psd, 'буллит 3', 'group').bbox[3] + 16      # низ плашки «…стандартами GMP» + отступ
st = footnotes.std_style()
while True:
    lines = wrap(styled(' '.join(paras), st), footnotes.XMAX - footnotes.X0)
    first = footnotes.LAST_BASELINE - st['leading'] * (len(lines) - 1)
    if first - st['size'] * 0.75 >= TOP:
        break
    st['size'] *= 0.98; st['leading'] *= 0.98
print(f'сноски слайда 2: кегль {st["size"]:.1f}px (единый — {footnotes.std_style()["size"]:.1f}), строк {len(lines)}')
add_layer(psd, render(lines, 0, (footnotes.X0, first)), 'сноски (как в ролике + правки №3, №4)')

print('слоёв:', save(psd, f'{OUT}/Кадр 2.psd', f'{OUT}/Кадр 2.png'))
