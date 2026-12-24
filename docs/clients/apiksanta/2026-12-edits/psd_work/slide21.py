"""Слайд 21 — финальный титул.
Доводка до ролика (в ролике этот кадр собран иначе, чем 21.psd): плашки-буллиты скрыты; девушка ×1,2 и блок упаковок
×1,064 — на позициях из ролика; подписи упаковок «…20 и 60 таблеток» (как на слайде 2); капсула+логотип.
Правки клиента: №60 — «Новая глава*»; №61 — сноска «*Формулировка…»; дисклеймер — новый текст, как на слайде 1.
"""
import sys
import numpy as np
from PIL import Image
from psd_tools import PSDImage
from psdedit import SRC, find, save, add_layer
from psdtext import text_runs, styled, layout, render, wrap
from common import scroll_asterisk
import footnotes

OUT = sys.argv[1]
psd = PSDImage.open(SRC + '21 Layers/21.psd')
footnotes.add_logo_with_capsule(psd)
for b in ('буллит 1', 'буллит 2'):
    find(psd, b, 'group').visible = False


def placed(img, scale, xy):
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    f = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); f.paste(img, (round(xy[0]), round(xy[1])), img)
    return f


# --- девушка — как в ролике
girl = find(psd, 'девушка')
add_layer(psd, placed(girl.composite().convert('RGBA'), 1.2, (910, 121)), 'девушка (позиция и размер как в ролике)', above=girl)
girl.visible = False

# --- упаковки: старый текст подписей стираем (плашка по вертикали однородна — копируем чистую строку), блок — как в ролике
packs = find(psd, '5 мг (1)')
a = np.asarray(packs.composite().convert('RGBA')).copy()
for (x0, x1, y0, y1, clean) in [(410, 600, 26, 80, 18), (115, 335, 524, 586, 589)]:
    a[y0:y1, x0:x1] = a[clean, x0:x1][None]
H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
part25 = ((yy >= 300) & (xx <= 370)) | ((yy >= 480) & (xx < 520))
# в ролике упаковки стоят чуть иначе относительно друг друга — каждая на своей позиции (замер по кадру ролика)
PLACE = {'5 мг': (1.064, 114.2, 471.3, ~part25, 416, 45, '5мг, 20 и 60 таблеток'),
         '2,5 мг': (1.055, 52.3, 376.4, part25, 120, 547, '2,5мг, 20 и 60 таблеток')}
for nm, (K, X, Y, m, *_ ) in PLACE.items():
    b_ = a.copy(); b_[..., 3] = b_[..., 3] * m
    add_layer(psd, placed(Image.fromarray(b_), K, (X, Y)), f'упаковка {nm} с подписью-плашкой (позиция как в ролике; старая подпись убрана)',
              above=packs)
packs.visible = False

ref = PSDImage.open(SRC + 'Кадр 2 Layers/Кадр 2.psd')
t = [l for l in find(ref, 'описание 1', 'group') if l.kind == 'type'][0]
r = text_runs(t); s1 = dict(r[0][1]); s2 = dict(r[-2][1]); s2['caps'] = 0
w = render(wrap(styled('Апиксанта', s1), None), 0, (10, 60), canvas=(400, 100)).getbbox()
k0 = (547 - 416 + 1) / (w[2] - w[0])
for nm, (K, X, Y, m, lx, base, line2) in PLACE.items():
    c1, c2 = dict(s1), dict(s2)
    for c in (c1, c2):
        c['size'] *= k0 * K; c['leading'] *= k0 * K
    img = render(wrap(styled('Апиксанта', c1) + styled('\r', c1) + styled(line2, c2), None), 0, (X + lx * K, Y + base * K))
    img = Image.fromarray(np.roll(np.asarray(img), round(X + lx * K) - img.getbbox()[0], axis=1))
    add_layer(psd, img, f'подпись упаковки {nm} (как в ролике)')

# --- свиток: «*» после «ГЛАВА» (№60)
scroll_asterisk(psd, find(psd, 'Апиксанта каменная'))

# --- сноска (№61) внизу слева от QR; дисклеймер (новый текст, как на слайде 1) — над ней
top = footnotes.replace(psd, [('*', 'Формулировка не содержит утверждений о новых данных по эффективности или безопасности '
                                     'и не подразумевает расширения терапевтических возможностей. Под «новой главой» '
                                     'понимается появление нового препарата в классе средств с МНН апиксабан.')],
                        name='сноска (правка №61)', layer_name='нет такого слоя', xmax=1575)
fn_top = top - footnotes.std_style()['size'] * 0.75
d = find(psd, 'дисклеймер')
st = text_runs(d)[0][1]
new = styled('Предназначено для информирования специалистов здравоохранения.\r'
             'Не предназначено для демонстрации пациентам. Отпускается по рецепту.', st)
lines, j, (x, y) = layout(d, new)
img = render(lines, j, (x + 5, y - 4))
dy = (fn_top - 14) - img.getbbox()[3]
img = Image.fromarray(np.roll(np.roll(np.asarray(img), round(dy), axis=0), 50, axis=1))  # по центру между подписью 2,5 мг и QR
add_layer(psd, img, 'дисклеймер (новый текст, как на слайде 1; над сноской)')
d.visible = False

print('слоёв:', save(psd, f'{OUT}/Кадр 21.psd', f'{OUT}/Кадр 21.png'))
