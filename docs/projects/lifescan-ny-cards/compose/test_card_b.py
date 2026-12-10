"""Ручной монтаж тестовой открытки (вариант B): элементы с листа GPT-image-2 (хромакей),
настоящие логотипы, шрифт Rubik, градиент брендбука LifeScan."""
import random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "docs/projects/lifescan-ny-cards/"
W, H = 1200, 1600
INDIGO, MAGENTA = (46, 49, 146), (239, 38, 157)
random.seed(7)

def font(w, size):
    f = ImageFont.truetype(ROOT + "fonts/Rubik.ttf", size); f.set_variation_by_name(w); return f

def key_out(sheet, box):
    a = np.asarray(sheet.crop(box).convert("RGB")).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dom = g - np.maximum(r, b)
    alpha = np.clip(1 - (dom - 15) / 55, 0, 1)
    g2 = np.where(dom > 0, np.maximum(r, b) + 0.0 * dom, g)   # despill
    out = np.dstack([r, g2, b, alpha * 255]).astype(np.uint8)
    im = Image.fromarray(out, "RGBA")
    return im.crop(im.getbbox())

def gradient():
    y, x = np.mgrid[0:H, 0:W]
    t = np.clip((x / W * 0.55 + (1 - y / H) * 0.45 - 0.25) / 0.85, 0, 1) ** 1.6
    c = np.array(INDIGO)[None, None] * (1 - t[..., None]) + np.array(MAGENTA)[None, None] * t[..., None]
    # мягкое свечение за шаром
    d = np.hypot(x - 740, y - 600) / 560
    c = c + (np.clip(1 - d, 0, 1) ** 2)[..., None] * 40
    c = c + np.random.default_rng(1).normal(0, 3.2, c.shape)   # плёночное зерно, «печатная» фактура
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

def petals_from_logo():
    logo = Image.open(ROOT + "refs/logo_lifescan_white.png")
    a = np.asarray(logo)[..., 3] > 40
    w = a.shape[1]; sub = a[:, int(w * 0.70):]
    from collections import deque
    seen = np.zeros_like(sub); res = []
    ys, xs = np.nonzero(sub)
    for y0, x0 in zip(ys, xs):
        if seen[y0, x0]: continue
        q = deque([(y0, x0)]); seen[y0, x0] = 1; pts = []
        while q:
            y, x = q.popleft(); pts.append((y, x))
            for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                yy, xx = y+dy, x+dx
                if 0 <= yy < sub.shape[0] and 0 <= xx < sub.shape[1] and sub[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = 1; q.append((yy, xx))
        py, px = zip(*pts)
        fill = len(pts) / ((max(px) - min(px) + 1) * (max(py) - min(py) + 1))
        if 300 < len(pts) < 20000 and fill > 0.5:
            box = (int(w*0.70)+min(px), min(py), int(w*0.70)+max(px)+1, max(py)+1)
            res.append(logo.crop(box))
    return res

def place(canvas, im, cx, cy, h=None, w=None, rot=0, op=1.0, blur=0):
    if h: im = im.resize((max(1, int(im.width * h / im.height)), int(h)), Image.LANCZOS)
    elif w: im = im.resize((int(w), max(1, int(im.height * w / im.width))), Image.LANCZOS)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    if op < 1:
        a = im.getchannel("A").point(lambda v: int(v * op)); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def shadow(canvas, im, cx, cy, h, off=(14, 22), blur=22, op=0.35):
    im = im.resize((int(im.width * h / im.height), int(h)), Image.LANCZOS)
    pad = blur * 3
    s = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (20, 10, 60, 0))
    a = Image.new("L", s.size, 0); a.paste(im.getchannel("A").point(lambda v: int(v * op)), (pad, pad)); s.putalpha(a)
    s = s.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(s, (int(cx - im.width / 2 + off[0] - pad), int(cy - im.height / 2 + off[1] - pad)))

def main(out):
    sheet = Image.open("scratch/img/ls-test-B-sheet.png")
    bauble = key_out(sheet, (130, 40, 395, 425))
    flake_w = key_out(sheet, (140, 445, 380, 710))
    flake_p = key_out(sheet, (480, 445, 720, 710))
    fir = key_out(sheet, (775, 700, 1110, 935))
    c = gradient()
    d = ImageDraw.Draw(c)

    # еловая ветка в углу, уходит за край
    place(c, fir, 150, 120, w=430, rot=-150, op=0.85)
    # снег из «лепестков» логотипа
    pet = petals_from_logo()
    for _ in range(30):
        p = random.choice(pet); s = random.uniform(10, 28)
        x, y = random.uniform(0, W), random.uniform(0, H * 0.62)
        if 500 < x < 980 and 180 < y < 900: continue
        place(c, p, x, y, h=s, rot=random.uniform(0, 360), op=random.uniform(0.35, 0.9), blur=0 if s < 22 else 1.0)
    # нити и шары
    bx, by, bh = 740, 560, 660
    d.line([(bx, 0), (bx, by - bh / 2 + 14)], fill=(255, 255, 255, 170), width=3)
    shadow(c, bauble, bx, by, bh)
    place(c, bauble, bx, by, h=bh)
    for (fx, fy, fh, im) in ((1075, 300, 150, flake_w), (360, 560, 125, flake_p)):
        d.line([(fx, 0), (fx, fy - fh / 2)], fill=(255, 255, 255, 120), width=2)
        place(c, im, fx, fy, h=fh)

    # типографика
    L = 96
    d.text((L, 960), "З А Б О Т И Т Ь С Я", font=font(b"Medium", 26), fill=(245, 198, 227))
    d.text((L, 1000), "С Новым\nгодом!", font=font(b"Bold", 128), fill="white", spacing=-6)
    body = ("Спасибо, что в этом году вы были рядом.\n"
            "Пусть новый год будет щедрым на здоровье,\n"
            "тепло и людей, на которых можно положиться.")
    d.text((L, 1290), body, font=font(b"Light", 33), fill=(255, 255, 255, 230), spacing=12)
    d.text((L, 1438), "Команда LifeScan", font=font(b"Medium", 30), fill="white")
    d.line([(L, 1500), (W - L, 1500)], fill=(255, 255, 255, 90), width=1)
    lg = Image.open(ROOT + "refs/logo_lifescan_white.png"); place(c, lg, L + 115, 1552, w=230)
    ot = Image.open(ROOT + "refs/logo_onetouch_white.png"); place(c, ot, W - L - 95, 1556, w=190, op=0.9)
    c.convert("RGB").save(out, quality=95)

if __name__ == "__main__":
    main(sys.argv[1])
