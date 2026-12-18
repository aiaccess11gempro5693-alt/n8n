"""Единый подвал «БАД…» для карточек VesiClear: одинаковые высота, цвет и шрифт на всех."""
import sys
from PIL import Image, ImageDraw, ImageFont
TXT = "БАД. НЕ ЯВЛЯЕТСЯ ЛЕКАРСТВЕННЫМ СРЕДСТВОМ"
FONT = "render/fonts/Montserrat-Bold.ttf"
TOP, FADE = 2210, 50
for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    im = Image.open(src).convert("RGB")
    W, H = im.size
    band = Image.new("RGB", (W, H - TOP + FADE), (34, 8, 28))
    mask = Image.new("L", band.size, 255)
    md = ImageDraw.Draw(mask)
    for y in range(FADE):
        md.line([(0, y), (W, y)], fill=int(255 * y / FADE))
    im.paste(band, (0, TOP - FADE), mask)
    d = ImageDraw.Draw(im)
    size = 80
    while True:
        f = ImageFont.truetype(FONT, size)
        sp = size * 0.03
        w = sum(d.textlength(c, font=f) for c in TXT) + sp * (len(TXT) - 1)
        if w <= W * 0.93: break
        size -= 2
    x = (W - w) / 2
    cy = TOP + (H - TOP) / 2
    for c in TXT:
        d.text((x, cy), c, font=f, fill=(205, 192, 200), anchor="lm")
        x += d.textlength(c, font=f) + sp
    im.save(dst, quality=94)
