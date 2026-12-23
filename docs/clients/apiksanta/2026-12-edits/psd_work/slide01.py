"""Слайд 1 «Добрый день, уважаемый коллега!»
Доводка до ролика: белая капсула под логотипом (1-я волна).
Правки клиента (2-я волна): №1 — новый дисклеймер.
"""
import sys
from psd_tools import PSDImage
from psdtext import layout, render, text_runs, styled
from psdedit import SRC, find, add_layer, capsule_img, save

OUT = sys.argv[1]
psd = PSDImage.open(SRC + 'Кадр 1 Layers/Кадр 1.psd')

logo = find(psd, 'лого')
add_layer(psd, capsule_img(logo), 'капсула под логотип (правка 1-й волны)', below=logo)

d = find(psd, 'дисклеймер')
st = text_runs(d)[0][1]
new = styled('Предназначено для информирования специалистов здравоохранения.\r'
             'Не предназначено для демонстрации пациентам. Отпускается по рецепту.', st)
lines, j, (x, y) = layout(d, new)
img = render(lines, j, (x + 5, y - 4))          # +5/-4: measured offset of our rendering vs Photoshop's
add_layer(psd, img, 'дисклеймер (правка №1)', above=d)
d.visible = False

n = save(psd, f'{OUT}/Кадр 1.psd', f'{OUT}/Кадр 1.png')
print('слоёв:', n)
