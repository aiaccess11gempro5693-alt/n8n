"""Слайд 8 «Кому врач может назначить Апиксанту…»
Доводка до ролика: капсула+логотип.
Правки клиента: №17 — новый текст «Каким пациентам с рецептом на МНН Апиксабан можно порекомендовать Апиксанту?»
(в комментарии клиента опечатка «поррекомендовать» — исправлено); №18 — убрать упаковку из рук врача
(точечная правка фрагмента фото, остальное — пиксель в пиксель исходник).
"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
from psd_tools import PSDImage
from psdedit import SRC, find, save, add_layer
from common import restyle
import footnotes

OUT = sys.argv[1]
ASSET = os.path.join(OUT, 'assets', 's08_hand_no_pack.png')
psd = PSDImage.open(SRC + 'Кадр 9 Layers/Кадр 8.psd')
footnotes.add_logo_with_capsule(psd)

# №17
restyle(psd, find(psd, 'текст буллита'),
        [('Каким пациентам\r', 'M', 'C'), ('с рецептом на МНН\rапиксабан', 'B', 'C'), ('\rможно порекомендовать\r', 'R', ''),
         ('Апиксанту?', 'B', 'C')], 'текст (правка №17)', dy=-22)

# №18: упаковка из рук врача
ppl = find(psd, 'люди')
im = ppl.composite().convert('RGBA')
BOX = (120, 200, 420, 420)                                    # фрагмент слоя «люди» вокруг упаковки и руки
if not os.path.exists(ASSET):
    from imgedit import edit
    crop = im.crop(BOX); bg = Image.new('RGB', crop.size, (255, 255, 255)); bg.paste(crop, mask=crop.split()[3])
    edit(bg, "Remove the medicine box from the doctor's hand. The doctor's hand stays in the same place, now empty and "
             "relaxed. Keep everything else exactly identical. Photorealistic.").save(ASSET)
new = Image.open(ASSET).convert('RGB').resize((BOX[2] - BOX[0], BOX[3] - BOX[1]), Image.LANCZOS)
m = Image.new('L', new.size, 0)
from PIL import ImageDraw
ImageDraw.Draw(m).rounded_rectangle((52, 68, 200, 196), radius=18, fill=255)
m = m.filter(ImageFilter.GaussianBlur(6))
patched = im.copy()
reg = im.crop(BOX).convert('RGB')
reg = Image.composite(new, reg, m)
a = im.crop(BOX).split()[3]
reg = reg.convert('RGBA'); reg.putalpha(a)
patched.paste(reg, BOX[:2])
full = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); full.paste(patched, ppl.bbox[:2], patched)
add_layer(psd, full, 'люди (правка №18: без упаковки в руке врача)', above=ppl); ppl.visible = False

print('слоёв:', save(psd, f'{OUT}/Кадр 8.psd', f'{OUT}/Кадр 8.png'))
