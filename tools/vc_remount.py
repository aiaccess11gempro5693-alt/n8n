"""Перемонтаж карточек VesiClear: контент сжимается в верхние 90%, подвал БАД — ровно 10% высоты."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
TXT = ["БАД. НЕ ЯВЛЯЕТСЯ", "ЛЕКАРСТВЕННЫМ СРЕДСТВОМ"]
FONT = "render/fonts/Montserrat-ExtraBold.ttf"
CUT = 2205                      # ниже — старый подвал модели, отрезаем
for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    im = Image.open(src).convert("RGB"); W, H = im.size
    band = round(H * 0.10); top = H - band
    content = im.crop((0, 0, W, CUT))
    k = top / CUT; cw = round(W * k)
    fg = content.resize((cw, top), Image.LANCZOS)
    bg = content.resize((W, top), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    mask = Image.new("L", (cw, top), 255); md = ImageDraw.Draw(mask)
    edge = max(1, (W - cw) // 2 + 30)
    for x in range(edge):
        a = int(255 * x / edge); md.line([(x, 0), (x, top)], fill=a); md.line([(cw - 1 - x, 0), (cw - 1 - x, top)], fill=a)
    bg.paste(fg, ((W - cw) // 2, 0), mask)
    out = Image.new("RGB", (W, H), (34, 8, 28)); out.paste(bg, (0, 0))
    d = ImageDraw.Draw(out)
    d.line([(0, top), (W, top)], fill=(217, 167, 91), width=4)
    size = 140
    while True:
        f = ImageFont.truetype(FONT, size)
        lh = size * 1.12
        if max(d.textlength(t, font=f) for t in TXT) <= W * 0.9 and lh * 2 <= band * 0.86: break
        size -= 2
    y = top + band / 2 - lh / 2
    for t in TXT:
        d.text((W / 2, y), t, font=f, fill=(240, 232, 236), anchor="mm"); y += lh
    out.save(dst, quality=94)
    print(dst, "band", band, "font", size)
