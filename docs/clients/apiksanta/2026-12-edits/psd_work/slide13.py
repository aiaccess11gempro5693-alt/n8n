"""Слайд 13 «Апиксанта — дженерик европейского производства¹˒²»
Доводка до ролика: капсула+логотип.
Правки клиента: №30 — картинку (Мальта/завод) убрать, оставить фразу; поднять и отцентровать (решение 23.12);
№31 — «…стандартами GMP³»; №32 — сноска 3; №3 — сноски единого размера.
"""
import sys
from psd_tools import PSDImage
from psdedit import SRC, find, save, raster_copy
from common import restyle
import footnotes

OUT = sys.argv[1]
psd = PSDImage.open(SRC + 'Кадр 12_1 Layers/Кадр 12_1.psd')
footnotes.add_logo_with_capsule(psd)
find(psd, 'фото', 'group').visible = False                                       # №30

b = find(psd, 'буллит', 'group')
restyle(psd, [x for x in b if x.kind == 'type'][0],
        [('производится на Мальте в соответствии\rсо стандартами GMP', 'B', 'C'), ('3', 'B', 'S')], 'текст (правка №31)')
l, t, r, bt = b.bbox
top = 170 + ((960 - 170) - (bt - t)) / 2                                         # по центру между заголовком и сносками
raster_copy(psd, b, 'фраза с иконкой (правка №30: поднята и по центру)', dy=round(top - t))

footnotes.replace(psd, [
    ('1', 'Сведения из базы данных о сертификатах GMP Министерства промышленности и торговли России, номер сертификата '
          'GMP/EAEU/RU/02647-2026.'),
    ('2', 'https://grls.rosminzdrav.ru/Grls_View_v2.aspx?routingGuid=4a415c7d-bc64-409e-855c-7bc3373e6025 дата доступа 2.04.2026.'),
    ('3', 'Сведения из базы данных о сертификатах GMP Министерства промышленности и торговли России, номер сертификата '
          'GMP/EAEU/RU/02647-2026'),
], name='сноски (правки №32, №3)', xmax=find(psd, 'колонна 1').bbox[0] - 15)

print('слоёв:', save(psd, f'{OUT}/Кадр 13.psd', f'{OUT}/Кадр 13.png'))
