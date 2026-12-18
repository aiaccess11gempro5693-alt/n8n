"""Перемонтаж карточек VesiClear: контент сжимается в верхние 90%, подвал БАД — ровно 10% высоты."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
TXT = "БАД. НЕ ЯВЛЯЕТСЯ ЛЕКАРСТВЕННЫМ СРЕДСТВОМ"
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
    # фон подвала — продолжение низа картинки (без полосы и линий)
    strip = bg.crop((0, top - 60, W, top)).resize((W, band + 60), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30))
    out = Image.new("RGB", (W, H)); out.paste(strip, (0, top - 60)); 
    m = Image.new("L", (W, top), 255); mdd = ImageDraw.Draw(m)
    for y in range(60): mdd.line([(0, top - 60 + y), (W, top - 60 + y)], fill=int(255 * (1 - y / 60)))
    out.paste(bg, (0, 0), m)
    # текст в одну строку, буквы вытянуты вверх
    f = ImageFont.truetype(FONT, 100)
    tmp = Image.new("L", (6000, 200), 0); td = ImageDraw.Draw(tmp)
    td.text((10, 100), TXT, font=f, fill=255, anchor="lm")
    tmp = tmp.crop(tmp.getbbox())
    tw, th = round(W * 0.92), round(band * 0.70)
    glyph = tmp.resize((tw, th), Image.LANCZOS)
    x0, y0 = (W - tw) // 2, top + (band - th) // 2
    shadow = glyph.filter(ImageFilter.GaussianBlur(6))
    out.paste((10, 2, 8), (x0 + 3, y0 + 4), shadow.point(lambda v: int(v * 0.35)))
    out.paste((236, 226, 218), (x0, y0), glyph.point(lambda v: int(v * 0.68)))
    size = 100
    out.save(dst, quality=94)
    print(dst, "band", band, "font", size)
