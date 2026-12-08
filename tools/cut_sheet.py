"""Режет лист gpt-image-2 (слева фото ведущего, справа карточки инфографики на сером фоне).

python3 tools/cut_sheet.py SHEET.png OUT_PREFIX
→ OUT_PREFIX_host.png (кроп 9:16 по высоте панели), OUT_PREFIX_card1.png … (по порядку сверху вниз)
"""
import sys

import numpy as np
from PIL import Image

src, pre = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
a = np.asarray(im).astype(int)
H, W, _ = a.shape
edge = np.concatenate([a[:, -6:].reshape(-1, 3), a[-6:, W // 2:].reshape(-1, 3), a[:6, W // 2:].reshape(-1, 3)])
bg = np.median(edge, axis=0)
mask = np.abs(a - bg).sum(axis=2) > 36


def runs(v, gap):
    out, s, last = [], None, None
    for i, on in enumerate(v):
        if on:
            if s is None:
                s = i
            last = i
        elif s is not None and i - last > gap:
            out.append((s, last + 1))
            s = None
    if s is not None:
        out.append((s, last + 1))
    return out


# панель с фото: от первого «заполненного» столбца до первой полосы чистого фона (зазор перед карточками)
colfill = mask.mean(axis=0)
xs0 = 0
while xs0 < W and colfill[xs0] < 0.3:
    xs0 += 1
x1 = xs0
while x1 < W and not (colfill[x1:x1 + 6] < 0.04).all():
    x1 += 1
assert x1 - xs0 > W * 0.25, f"host panel not found ({xs0}-{x1})"
ph = runs(mask[:, xs0:x1].mean(axis=1) > 0.3, 8)
y0, y1 = max(ph, key=lambda r: r[1] - r[0])
hw = x1 - xs0
hh = y1 - y0
# 9:16 из панели: по ширине панели, высота = ширина*16/9 (если панель ниже — по высоте)
cw, ch = hw, round(hw * 16 / 9)
if ch > hh:
    ch = hh
    cw = round(ch * 9 / 16)
cx0 = xs0 + (hw - cw) // 2
host = im.crop((cx0, y0, cx0 + cw, y0 + ch))
if host.width < 1024:
    host = host.resize((1024, round(1024 * host.height / host.width)), Image.LANCZOS)
host.save(f"{pre}_host.png")
print("host", (cx0, y0, cw, ch), "→", host.size)

right = mask[:, x1 + 12:]
rows = runs(right.mean(axis=1) > 0.02, 14)
n = 0
for r0, r1 in rows:
    if r1 - r0 < 60:
        continue
    cols = runs(right[r0:r1].mean(axis=0) > 0.05, 14)
    c0 = min(c[0] for c in cols)
    c1 = max(c[1] for c in cols)
    if c1 - c0 < 120:
        continue
    n += 1
    pad = 6
    box = (x1 + 12 + c0 - pad, max(0, r0 - pad), min(W, x1 + 12 + c1 + pad), min(H, r1 + pad))
    card = im.crop(box)
    # скругления: всё, что цвета фона по краям, — прозрачное
    ca = np.asarray(card).astype(int)
    m = np.abs(ca - bg).sum(axis=2) > 36
    alpha = np.zeros(m.shape, np.uint8)
    for yy in range(m.shape[0]):   # непрозрачно всё между крайними точками строки — дырок внутри нет
        xs = np.nonzero(m[yy])[0]
        if len(xs):
            alpha[yy, xs[0]:xs[-1] + 1] = 255
    out = card.convert("RGBA")
    out.putalpha(Image.fromarray(alpha).convert("L"))
    out.save(f"{pre}_card{n}.png")
    print("card", n, box)
