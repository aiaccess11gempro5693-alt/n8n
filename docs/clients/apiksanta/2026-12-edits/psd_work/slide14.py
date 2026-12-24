"""Слайд 14 «Форма выпуска»
Доводка до ролика: капсула+логотип; в ролике одна плашка «В виде таблеток, покрытых пленочной оболочкой,
по 2,5 мг и 5 мг по 20 и 60 штук в упаковке» (в PSD — две старые плашки, скрыты; плашка собрана из слоёв
плашки 1); подписи упаковок «20 и 60 таблеток».
Правки клиента: №33 — сноска «ОХЛП Апиксанта…»; №3 — сноски единого размера.
"""
import sys
from PIL import Image
from psd_tools import PSDImage
from psdedit import SRC, find, save, add_layer, raster_copy
from psdtext import layout, render, layer_style, styled, _adv
from common import caption, spans_to_chars
import footnotes

OUT = sys.argv[1]
psd = PSDImage.open(SRC + 'Кадр 13 Layers/Кадр 13.psd')
footnotes.add_logo_with_capsule(psd)
caption(psd, 'описание 1', '5мг, 20 и 60 таблеток', 'подпись упаковки 5 мг (как в ролике)')
caption(psd, 'описание 2', '2,5мг, 20 и 60 таблеток', 'подпись упаковки 2,5 мг (как в ролике)')

b1 = find(psd, 'буллит 1', 'group'); b2 = find(psd, 'буллит 2', 'group')
# подложка как в ролике: белая полоса, к краям растворяется (x 890–1660, y 395–750)
import numpy as np
W, H = 1920, 1080
x = np.arange(W)[None, :]; y = np.arange(H)[:, None]
ax = np.clip(np.minimum(x - 860, 1690 - x) / 230, 0, 1)
ay = np.clip(np.minimum(y - 392, 752 - y) / 5, 0, 1)
a = (ax * ay * 0.86 * 255).astype(np.uint8)
plate = Image.fromarray(np.dstack([np.full((H, W, 3), 255, np.uint8), a]), 'RGBA')
lay_p = add_layer(psd, plate, 'подложка плашки (как в ролике)', above=b1)
# иконка в кругах: слои плашки 1, центр как в ролике (1278, 390)
circ = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
for xl in b1:
    if xl.kind != 'type' and xl.name != 'подложка буллита':
        c = xl.composite().convert('RGBA'); circ.paste(c, (xl.left + 1278 - 1211, xl.top + 390 - 280), c)
lay_c = add_layer(psd, circ, 'иконка плашки (как в ролике)', above=lay_p)
# текст
t1 = [xl for xl in b1 if xl.kind == 'type'][0]
chars = spans_to_chars(t1, [('В виде таблеток,\r', 'B', 'C'), ('покрытых пленочной\rоболочкой, ', 'R', ''),
                            ('по 2,5 мг и 5 мг\rпо 20 и 60 штук в упаковке', 'B', 'C')])
k = 655 / _adv([c for c in chars if c[0] != '\r'][-26:])[-1]          # ширина последней строки — как в ролике
for st in {id(st): st for _, st in chars}.values():
    st['size'] *= k; st['leading'] = st['size'] * 1.18
img = render(__import__('psdtext').wrap(chars, None), 2, (1275, 540))
add_layer(psd, img, 'текст плашки (как в ролике)', above=lay_c)
b1.visible = False; b2.visible = False

for c in ('колонна 2', 'колонна  1'):
    raster_copy(psd, find(psd, c), f'{c} (растворяется над сносками)', fade=(1000, 1036))
footnotes.replace(psd, [('', 'ОХЛП Апиксанта. ЛП-№(010414)-(РГ-RU). Сайт уполномоченного органа (экспертной организации) '
                             'https://lk.regmed.ru/Register/EAEU_SmPC.')], name='сноски (правки №33, №3)')

print('слоёв:', save(psd, f'{OUT}/Кадр 14.psd', f'{OUT}/Кадр 14.png'))
