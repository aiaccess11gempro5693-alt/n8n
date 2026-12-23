"""Слайд 5 «Фибрилляция предсердий — наиболее часто встречающееся нарушение ритма сердца»
Доводка до ролика: капсула под логотипом; текст плашки — как в ролике (строчные, «~1/3» крупно);
вторая сноска (в ролике она есть, в PSD — нет).
Правки клиента: №14 — заменить сноску 1; №3 — сноски крупнее.
"""
import sys
from psd_tools import PSDImage
from psdtext import layout, render, text_runs, styled, layer_style
from psdedit import SRC, find, add_layer, capsule_img, save
import footnotes

OUT = sys.argv[1]
psd = PSDImage.open(SRC + 'Кадр 5 Layers/Кадр 5.psd')

# --- capsule (1st wave) — logo is not a separate layer in this PSD, so the capsule goes on top with the logo
footnotes.add_logo_with_capsule(psd)

# --- bullet text as in the video
b = find(psd, 'текст буллита')
runs = {r['font']: r for r in layer_style(b)[0]}
B = dict(runs['NeoSansPro-Bold']); M = dict(runs['NeoSansPro-Medium']); M['caps'] = 0
BIG = dict(B); BIG['size'] = B['size'] * 1.38; BIG['leading'] = BIG['size'] * 1.15
for st in (B, M):
    st['leading'] = st['size'] * 1.13
chars = (styled('Фибрилляция предсердий -', B) + styled('\r', B) +
         styled('наиболее часто встречающееся\rнарушение ритма сердца\r', M) +
         styled('~1/3', BIG) + styled(' госпитализаций\r', M) +
         styled('в связи с нарушением\rритма сердца', B) + styled(' связаны\rименно с ней', M) +
         styled('1', M, sup=True))
lines, j, (x, y) = layout(b, chars)
img = render(lines, j, (x, y - 8))
add_layer(psd, img, 'текст буллита (как в ролике)', above=b)
b.visible = False

# --- footnotes: №14 + №3 (bigger)
footnotes.replace(psd, [
    ('1', 'Антитромботическая терапия в кардиологии. Под ред. Панченко Е.П. – М.: ООО «ГРУППА РЕМЕДИУМ», 2019. – 256 с.: ил.'),
    ('2', 'Адаптировано из Фибрилляция и трепетание предсердий. Клинические рекомендации 2025. '
          'Российский кардиологический журнал. 2025;30(11):6668.'),
], name='сноски (правки №14, №3)')

print('слоёв:', save(psd, f'{OUT}/Кадр 5.psd', f'{OUT}/Кадр 5.png'))
