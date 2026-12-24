"""Слайд 22 «Благодарим за внимание».
В PSD только фон, подложка и заголовок; в ролике кадр дополнен (на монтаже): логотип в капсуле, QR (слой из 21.psd,
та же позиция), код материала APIX-RU-00148-DOC-11.2026 (замер по кадру ролика, Montserrat), дисклеймер.
Правка клиента: дисклеймер — новый текст, как на слайде 1 (код материала клиент оставил прежним).
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from psd_tools import PSDImage
from psdedit import SRC, find, save, add_layer
from psdtext import text_runs, styled, layout, render
import footnotes

OUT = sys.argv[1]
psd = PSDImage.open(SRC + 'Кадр 22 Layers/Кадр 22.psd')
footnotes.add_logo_with_capsule(psd)

p21 = PSDImage.open(SRC + '21 Layers/21.psd')
qr = find(p21, 'QR')
f = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); im = qr.composite().convert('RGBA'); f.paste(im, qr.bbox[:2], im)
add_layer(psd, f, 'QR (как в ролике; слой из 21.psd)')

# код материала: ширина и высота заглавных — как в ролике (x 89–404, заглавные 884–899)
SS = 4
font = ImageFont.truetype(os.path.join(os.environ['APX_FONTS'], 'Montserrat.ttf'), 20 * SS)
font.set_variation_by_axes([600])
code = 'APIX-RU-00148-DOC-11.2026'
w = font.getbbox(code)[2] - font.getbbox(code)[0]
font = ImageFont.truetype(os.path.join(os.environ['APX_FONTS'], 'Montserrat.ttf'), round(20 * SS * 316 / (w / SS)))
font.set_variation_by_axes([600])
big = Image.new('RGBA', (1920 * SS, 1080 * SS), (0, 0, 0, 0))
bb = font.getbbox(code)
ImageDraw.Draw(big).text((89 * SS - bb[0], 899 * SS - font.getbbox('A')[3]), code, font=font, fill=(0, 58, 87, 255))
add_layer(psd, big.resize((1920, 1080), Image.LANCZOS), 'код материала (как в ролике)')

# дисклеймер — стиль дисклеймера 21.psd, позиция как в ролике, новый текст (как на слайде 1)
d = find(p21, 'дисклеймер')
st = text_runs(d)[0][1]
new = styled('Предназначено для информирования специалистов здравоохранения.\r'
             'Не предназначено для демонстрации пациентам. Отпускается по рецепту.', st)
lines, j, (x, y) = layout(d, new)
add_layer(psd, render(lines, j, (x + 5, y - 4)), 'дисклеймер (новый текст, как на слайде 1)')

print('слоёв:', save(psd, f'{OUT}/Кадр 22.psd', f'{OUT}/Кадр 22.png'))
