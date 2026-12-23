"""Слайд 4 «Фибрилляция предсердий — самая распространенная разновидность аритмии»
Доводка до ролика: капсула+логотип; блок со шкалой «350–700» ниже на 72 px (как в ролике); плашка
«Наиболее частая форма аритмии» в ролике не показывается — скрыта.
Правки клиента: №11 — убрать из заголовка «с частотой 350-700/мин»; №12 — нормальная ЭКГ (синусовый ритм);
№13 — ЭКГ при ФП: нерегулярный ритм + нет зубца P; №3 — сноски крупнее.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from psd_tools import PSDImage
from psdtext import layout, render, text_runs, styled
from psdedit import SRC, find, add_layer, save
import footnotes

OUT = sys.argv[1]
psd = PSDImage.open(SRC + 'Кадр 4 Layers/Кадр 4.psd')
footnotes.add_logo_with_capsule(psd)

# --- доводка: шкала ниже на 72 px (растровая копия группы, оригинал скрыт), плашка-буллит скрыта
g3 = find(psd, '3', 'group')
im = g3.composite().convert('RGBA'); l, t = g3.bbox[:2]
full = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); full.paste(im, (l, t + 72), im)
add_layer(psd, full, 'шкала 350–700 (как в ролике: ниже на 72 px)', above=g3); g3.visible = False
find(psd, 'буллит', 'group').visible = False

# --- №11: заголовок без «с частотой 350-700/мин»
t = find(psd, 'заголовок'); ch = text_runs(t)
s = ''.join(c for c, _ in ch); k = s.index(' с частотой')
ch = ch[:k] + styled('1', ch[k - 1][1], sup=True)
lines, j, (x, y) = layout(t, ch)
add_layer(psd, render(lines, j, (x, y)), 'заголовок (правка №11)', above=t); t.visible = False


# --- №12, №13: ЭКГ в том же стиле (толщина, скругления, градиент цвета), те же места
def ecg(points, size, c0, c1, width=9):
    W, H = size; S = 4
    m = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(m)
    pts = [(x * S, y * S) for x, y in points]
    d.line(pts, fill=255, width=width * S, joint='curve')
    for p in (pts[0], pts[-1]):
        r = width * S / 2; d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=255)
    m = m.resize((W, H), Image.LANCZOS)
    g = np.linspace(0, 1, W)[None, :, None]
    col = (np.array(c0)[None, None] * (1 - g) + np.array(c1)[None, None] * g).repeat(H, 0)
    rgba = np.dstack([col, np.asarray(m)[..., None]]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def bump(x0, w, base, h, n=10):
    """smooth P/T wave: half-sine bump"""
    return [(x0 + w * i / n, base - h * np.sin(np.pi * i / n)) for i in range(n + 1)]


def normal_sinus(W, H):
    base = H * 0.62; pts = [(6, base)]; x = 6
    rr = 168
    while x + rr <= W + 10:
        pts += [(x + 14, base)] + bump(x + 14, 26, base, 12)          # P
        pts += [(x + 52, base), (x + 58, base + 7), (x + 66, 8), (x + 74, base + 26), (x + 80, base)]  # QRS
        pts += [(x + 96, base)] + bump(x + 96, 40, base, 20)          # T
        pts += [(x + rr, base)]
        x += rr
    pts.append((W - 6, base))
    return [(min(max(px, 6), W - 6), py) for px, py in pts]


def af(W, H, seed=7):
    rng = np.random.default_rng(seed)
    base = H * 0.62; pts = []; x = 6
    rrs = [70, 118, 64, 102, 82, 126, 58]          # irregular R-R
    beats = []; acc = 40
    for r in rrs:
        acc += r
        if acc < W - 40:
            beats.append(acc)
    xx = 6
    for bx in beats:
        while xx < bx - 10:                          # fibrillatory f-waves instead of P
            pts.append((xx, base + rng.uniform(-5, 5))); xx += 7
        pts += [(bx - 6, base), (bx, 10), (bx + 7, base + 22), (bx + 12, base)]
        xx = bx + 18
    while xx < W - 6:
        pts.append((xx, base + rng.uniform(-5, 5))); xx += 7
    pts.append((W - 6, base))
    return pts


for name, fn, c0, c1, n in (('синие сердцебиение', normal_sinus, (78, 129, 190), (32, 65, 95), 12),
                            ('красное серцебиение', af, (210, 54, 59), (187, 47, 51), 13)):
    lay = find(psd, name)
    l, t, r, b = lay.bbox; W, H = r - l, b - t
    img = ecg(fn(W, H), (W, H), c0, c1)
    full = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); full.paste(img, (l, t), img)
    add_layer(psd, full, f'{name} (правка №{n})', above=lay); lay.visible = False

# --- сноски крупнее (№3)
footnotes.replace(psd, [('1', 'Адаптировано из "Фибрилляция и трепетание предсердий. Клинические рекомендации 2025". '
                              'Российский кардиологический журнал. 2025;30(11):66-68.')], name='сноски (правка №3)')

print('слоёв:', save(psd, f'{OUT}/Кадр 4.psd', f'{OUT}/Кадр 4.png'))
