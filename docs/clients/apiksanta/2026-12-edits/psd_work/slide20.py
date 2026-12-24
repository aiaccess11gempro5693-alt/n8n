"""Слайд 20 «Как это сделать?» (4 карточки).
Доводка до ролика: фото 2 и 3 — версии из ролика (отдельные файлы исходников «Кадр 20фармацевт.png», «Кадр 20_график.png»),
тексты карточек строчными с выделением заглавными (как в ролике), капсула+логотип.
Правки клиента: №55 — убрать врача (4-я карточка): без людей, схема приема на дверце холодильника
(новая сцена); №56 — «…без пропусков согласно рекомендациям врача»; №57 — «это то же действующее вещество»;
№58 — «…— препарат Апиксанта»; №59 — «*» + сноска о цене; №3 — сноски единого размера.
"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from psd_tools import PSDImage
from psdedit import SRC, find, save, add_layer, raster_copy
from common import restyle
import footnotes

OUT = sys.argv[1]
A = os.path.join(OUT, 'assets')
psd = PSDImage.open(SRC + 'Кадр 20 Layers/Кадр 20.psd')
footnotes.add_logo_with_capsule(psd)

# --- фото 2 и 3 как в ролике
for g, layer, f in [('фото 2', 'фармацевт', 'Кадр 20фармацевт.png'), ('фото 3', 'руки', 'Кадр 20_график.png')]:
    l = [x for x in find(psd, g, 'group') if x.name == layer][0]
    add_layer(psd, Image.open(SRC + f).convert('RGBA'), f'{layer} (как в ролике — файл «{f}»)', above=l)
    l.visible = False

# --- №55: врача убрать совсем — вместо него схема приема без людей: лист на дверце холодильника, стакан воды,
# таблетница (сцена сгенерирована без человека; схема набрана шрифтом и наложена на лист с перспективой)
g4 = find(psd, 'фото 4', 'group')
doc = [x for x in g4 if x.name == 'врач'][0]
fon = [x for x in g4 if x.name == 'фон фото'][0]
l, t, r, b = fon.bbox
scene = Image.open(os.path.join(A, 's20_card4_schedule_fridge.png')).convert('RGB')
cw = 720; ch = round(cw * (b - t) / (r - l))
scene = scene.crop((70, 190, 70 + cw, 190 + ch)).resize((r - l, b - t), Image.LANCZOS).convert('RGBA')
# форма — как у непрозрачной карточки 3 (у фона карточки 4 в исходнике прозрачный верх под фигуру врача)
SSA = 4; am = Image.new('L', (scene.width * SSA, scene.height * SSA), 0)
ImageDraw.Draw(am).rounded_rectangle((0, 0, scene.width * SSA - 1, scene.height * SSA - 1), radius=14 * SSA, fill=255)
am = np.asarray(am.resize(scene.size, Image.LANCZOS), np.float32)
am *= np.clip(np.arange(scene.height) / 45, 0, 1)[:, None]          # мягкий верх, как у соседних фото
scene.putalpha(Image.fromarray(am.astype(np.uint8)))
full = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); full.paste(scene, (l, t), scene)
add_layer(psd, full, 'фото: схема приема на холодильнике, без людей (правка №55: врач убран)', above=fon)
doc.visible = False; fon.visible = False


def txt(group):
    return [x for x in find(psd, group, 'group') if x.kind == 'type'][0]


restyle(psd, txt('буллит 1'), [('«Если у вас рецепт на апиксабан,', 'M', 'C'), (' мы можем предложить ', 'R', ''),
                                ('более доступный вариант —\rпрепарат Апиксанта»*', 'M', 'C')], 'текст карточки 1 (правки №58, №59)')
restyle(psd, txt('буллит 2'), [('«это то же ', 'R', ''), ('действующее вещество', 'M', 'C'), ('»', 'R', '')],
        'текст карточки 2 (правка №57)')
restyle(psd, txt('буллит 3'), [('«Важно принимать регулярно, без пропусков', 'M', 'C'),
                                (' согласно рекомендациям врача — это влияет на защиту от тромбов»', 'R', '')],
        'текст карточки 3 (правка №56)')
restyle(psd, txt('буллит 4'), [('«если врач не указывал снижение дозы — ', 'R', ''),
                                ('лучше придерживаться стандартной схемы»', 'M', 'C')], 'текст карточки 4 (как в ролике)')

top = footnotes.replace(psd, [
    ('*', 'По данным реестра предельных отпускных цен, актуальным на 21.12.2026, зарегистрированная цена на препарат '
          'Апиксанта в среднем на 22% ниже оригинального препарата.'),
    ('', 'https://grls.rosminzdrav.ru/PriceLims.aspx?PageSize=&TradeName=%d0%90%d0%bf%d0%b8%d0%ba%d1%81%d0%b0%d0%bd%d1%82'
         '%d0%b0&INN=&OrgName=&RegNumber=&OrderNumber=&OuterState=60&token=05824fba-43c0-46f2-bb3e-b62a7ba70e34&OrderBy='
         'pklimprice&OrderType=desc'),
], name='сноска (правка №59, №3)')
fn_top = top - footnotes.std_style()['size'] * 0.75
for b in ('буллит 1', 'буллит 2', 'буллит 3', 'буллит 4'):
    raster_copy(psd, find(psd, b, 'group'), f'{b} (растворяется над сноской)', fade=(fn_top - 30, fn_top - 8))

print('слоёв:', save(psd, f'{OUT}/Кадр 20.psd', f'{OUT}/Кадр 20.png'))
