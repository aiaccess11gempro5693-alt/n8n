"""Общий набор для ручного монтажа открыток LifeScan: фон, ключ, элементы, типографика, логотипы."""
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

ROOT = "docs/projects/lifescan-ny-cards/"
IMG = "scratch/img/"
INDIGO, VIOLET, MAGENTA, PINK = (46, 49, 146), (106, 44, 145), (239, 38, 157), (245, 198, 227)

_fonts = {}
def font(weight, size, italic=False):
    k = (weight, size, italic)
    if k not in _fonts:
        f = ImageFont.truetype(ROOT + ("fonts/Rubik-Italic.ttf" if italic else "fonts/Rubik.ttf"), size)
        f.set_variation_by_name(weight); _fonts[k] = f
    return _fonts[k]

# ---------- хромакей ----------
def key(im):
    a = np.asarray(im.convert("RGB")).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dom = g - np.maximum(r, b)
    alpha = np.clip(1 - (dom - 15) / 55, 0, 1)
    g2 = np.where(dom > 0, np.maximum(r, b), g)
    return Image.fromarray(np.dstack([r, g2, b, alpha * 255]).astype(np.uint8), "RGBA")

def trim(im):
    a = im.getchannel("A").point(lambda v: 255 if v > 8 else 0)
    return im.crop(a.getbbox())

_cache = {}
def single(name):
    if name not in _cache:
        _cache[name] = trim(key(Image.open(IMG + name + ".png")))
    return _cache[name]

def parts(name, min_area=400):
    """Компоненты листа элементов (по альфе), отсортированы сверху-вниз, слева-направо."""
    if name in _cache: return _cache[name]
    k = key(Image.open(IMG + name + ".png"))
    m = np.asarray(k)[..., 3] > 20
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=6))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None: continue
        area = (lab[sl] == i).sum()
        if area < min_area: continue
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        sub = k.crop((x0, y0, x1, y1)); msk = Image.fromarray(((lab[sl] == i) * 255).astype(np.uint8))
        a = Image.fromarray(np.minimum(np.asarray(sub)[..., 3], np.asarray(msk))); sub.putalpha(a)
        out.append(((y0 + y1) / 2, (x0 + x1) / 2, trim(sub)))
    out.sort(key=lambda t: (round(t[0] / 120), t[1]))
    _cache[name] = out
    return out

def pick(name, x, y):
    return min(parts(name), key=lambda t: (t[0] - y) ** 2 + (t[1] - x) ** 2)[2]

def sparkles():
    ps = [t[2] for t in parts("el-sparkles")]
    stars = [t[2] for t in parts("el-sparkles") if t[0] < 210 and t[2].height > 60]
    bursts = [p for p in ps if p.width > 200 and p.height > 200]
    rockets = [p for p in ps if p.width < 150 and p.height > 240]
    dots = [p for p in ps if p.width < 26 and p.height < 26]
    return stars, bursts, rockets, dots

# ---------- фон ----------
def gradient(W, H, c1=INDIGO, c2=MAGENTA, ax=0.55, ay=-0.45, bias=-0.25, span=0.85, gamma=1.6, glow=None, seed=1, grain=3.2):
    y, x = np.mgrid[0:H, 0:W]
    t = (x / W * ax + (y / H) * ay + (ay < 0) * -ay + bias) / span
    t = np.clip(t, 0, 1) ** gamma
    c = np.array(c1)[None, None] * (1 - t[..., None]) + np.array(c2)[None, None] * t[..., None]
    for g in (glow or []):
        gx, gy, gr, gs, gc = g
        d = np.hypot(x - gx, y - gy) / gr
        c = c + (np.clip(1 - d, 0, 1) ** 2)[..., None] * gs * (np.array(gc)[None, None] / 255.0)
    c = c + np.random.default_rng(seed).normal(0, grain, c.shape)
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

def flat(W, H, col, glow=None, seed=1, grain=2.0):
    return gradient(W, H, col, col, glow=glow, seed=seed, grain=grain)

# ---------- размещение ----------
def scaled(im, h=None, w=None):
    if h: return im.resize((max(1, round(im.width * h / im.height)), max(1, round(h))), Image.LANCZOS)
    if w: return im.resize((max(1, round(w)), max(1, round(im.height * w / im.width))), Image.LANCZOS)
    return im

def place(c, im, cx, cy, h=None, w=None, rot=0, op=1.0, blur=0, flip=False, tint=None, anchor="c"):
    im = scaled(im, h, w)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if tint is not None:
        t = Image.new("RGBA", im.size, tint + (255,)); t.putalpha(im.getchannel("A")); im = t
    if blur:
        p = int(blur * 3); big = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); big.paste(im, (p, p))
        im = big.filter(ImageFilter.GaussianBlur(blur))
    if op < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * op)))
    x = cx - im.width / 2; y = cy - im.height / 2
    if anchor == "top": y = cy
    if anchor == "bottom": y = cy - im.height
    c.alpha_composite(im, (int(round(x)), int(round(y))))
    return im.size

def shadow(c, im, cx, cy, h=None, w=None, off=(12, 20), blur=20, op=0.35, col=(20, 10, 60), anchor="c"):
    im = scaled(im, h, w)
    p = blur * 3
    s = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), col + (0,))
    a = Image.new("L", s.size, 0); a.paste(im.getchannel("A").point(lambda v: int(v * op)), (p, p)); s.putalpha(a)
    s = s.filter(ImageFilter.GaussianBlur(blur))
    y = cy - im.height / 2
    if anchor == "top": y = cy
    if anchor == "bottom": y = cy - im.height
    c.alpha_composite(s, (int(cx - im.width / 2 + off[0] - p), int(y + off[1] - p)))

def glow_spot(c, cx, cy, r, col=(255, 255, 255), op=0.5):
    s = Image.new("RGBA", (int(r * 2), int(r * 2)), col + (0,))
    y, x = np.mgrid[0:s.height, 0:s.width]
    d = np.clip(1 - np.hypot(x - r, y - r) / r, 0, 1) ** 2.2
    s.putalpha(Image.fromarray((d * 255 * op).astype(np.uint8)))
    c.alpha_composite(s, (int(cx - r), int(cy - r)))

HANG_COL = (255, 255, 255)
SNOW_TINT = None

def hang(c, x, y_end, width=3, op=0.7, col=None):
    col = col or HANG_COL; d = ImageDraw.Draw(c); d.line([(x, -2), (x, y_end)], fill=col + (int(255 * op),), width=width)

def bauble(c, name, cx, top, h, string=True, str_op=0.7, str_col=None, sh=0.3, sh_col=(20, 10, 60)):
    """Шар висит на нити от верхнего края; top — верх петли."""
    im = single(name) if isinstance(name, str) else name
    if string: hang(c, cx, top + h * 0.03, 3, str_op, str_col)
    shadow(c, im, cx, top, h=h, anchor="top", op=sh, col=sh_col, off=(14, 24), blur=int(h * 0.04) + 6)
    place(c, im, cx, top, h=h, anchor="top")

# ---------- лепестки логотипа ----------
_pet = None
def petals():
    global _pet
    if _pet is None:
        logo = Image.open(ROOT + "refs/logo_lifescan_white.png")
        a = np.asarray(logo)[..., 3] > 40
        x0 = int(a.shape[1] * 0.70)
        lab, n = ndimage.label(a[:, x0:]); res = []
        for i, sl in enumerate(ndimage.find_objects(lab), 1):
            m = lab[sl] == i; area = m.sum(); fill = area / m.size
            ycen = (sl[0].start + sl[0].stop) / 2 / a.shape[0]; xcen = (x0 + (sl[1].start + sl[1].stop) / 2) / a.shape[1]
            if ycen > 0.5 and xcen > 0.9: continue   # знак TM
            if 300 < area < 20000 and fill > 0.5:
                res.append(trim(logo.crop((x0 + sl[1].start, sl[0].start, x0 + sl[1].stop, sl[0].stop))))
        _pet = res
    return _pet

def snow(c, n, box, smin=10, smax=28, seed=3, avoid=(), col=None, opr=(0.35, 0.9)):
    rnd = random.Random(seed); P = petals(); col = col or SNOW_TINT
    x0, y0, x1, y1 = box; k = 0; tries = 0
    while k < n and tries < n * 30:
        tries += 1
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if any(a[0] < x < a[2] and a[1] < y < a[3] for a in avoid): continue
        s = rnd.uniform(smin, smax)
        place(c, rnd.choice(P), x, y, h=s, rot=rnd.uniform(0, 360), op=rnd.uniform(*opr), blur=0 if s < smax * 0.8 else 1.0, tint=col)
        k += 1

# ---------- логотипы ----------
def logo_ls(color=False):
    lg = Image.open(ROOT + "refs/logo_lifescan_white.png")
    if not color: return lg
    w, h = lg.size; t = np.linspace(0, 1, w)[None, :, None] ** 1.3
    rgb = (np.array(INDIGO)[None, None] * (1 - t) + np.array((150, 40, 155))[None, None] * t) * np.ones((h, 1, 1))
    out = np.dstack([rgb, np.asarray(lg)[..., 3:4]]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")

def logo_ot(color=False):
    return Image.open(ROOT + ("refs/logo_onetouch.png" if color else "refs/logo_onetouch_white.png"))

# ---------- текст ----------
def wrap(d, text, f, width):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= width: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur)
    return lines

def text_block(c, x, y, width, kicker=None, head=None, body=None, sign=None, col=(255, 255, 255), kcol=PINK,
               head_size=118, body_size=33, max_h=None, address=None, addr_size=40, sign_italic=None, align="l", shadow_op=0, valign="top", kicker_size=28):
    """Рисует блок текста; подбирает кегль тела под max_h. Возвращает нижнюю границу."""
    d = ImageDraw.Draw(c)
    for attempt in range(12):
        hs, bs = head_size - attempt * 5, body_size - attempt * 1
        fh, fb = font(b"Bold", hs), font(b"Light", bs)
        hl = wrap(d, head, fh, width) if head else []
        bl = wrap(d, body, fb, width) if body else []
        al = wrap(d, address, font(b"Medium", addr_size), width) if address else []
        total = (44 if kicker else 0) + len(al) * addr_size * 1.22 + (22 if al else 0) + len(hl) * hs * 1.02 + 26 + len(bl) * bs * 1.42 + (70 if sign else 0) + (50 if sign_italic else 0)
        if not max_h or total <= max_h: break
    if valign == "bottom" and max_h: y = y + max_h - total
    if valign == "middle" and max_h: y = y + (max_h - total) / 2
    layer = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    def tx(xx, yy, s, f, fill):
        if align == "c": xx = x + (width - d.textlength(s, font=f)) / 2
        d.text((xx, yy), s, font=f, fill=fill)
    cy = y
    if kicker:
        f = font(b"Medium", kicker_size); s = " ".join(kicker) if len(kicker) < 20 else kicker
        tx(x, cy, s, f, kcol); cy += kicker_size + 22
    for l in al:
        tx(x, cy, l, font(b"Medium", addr_size), col); cy += addr_size * 1.22
    if al: cy += 22
    for l in hl:
        tx(x, cy - hs * 0.08, l, fh, col); cy += hs * 1.02
    cy += 26
    for l in bl:
        tx(x, cy, l, fb, col + (235,)); cy += bs * 1.42
    if sign_italic:
        cy += 18; tx(x, cy, sign_italic, font(b"Italic", bs + 4, italic=True), col); cy += bs + 22
    if sign:
        cy += 18; tx(x, cy, sign, font(b"Medium", bs), col); cy += bs + 10
    if shadow_op:
        sh = Image.new("RGBA", c.size, (15, 10, 50, 0)); sh.putalpha(layer.getchannel("A").point(lambda v: int(v * shadow_op)))
        c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (0, 3))
    c.alpha_composite(layer)
    return cy

def footer(c, M, y, light=False, line=True, ls_w=230, ot_w=190, x_end=None):
    W = c.width; d = ImageDraw.Draw(c); xe = x_end or (W - M)
    col = (46, 49, 146, 70) if light else (255, 255, 255, 90)
    if line: d.line([(M, y), (xe, y)], fill=col, width=1)
    lg = logo_ls(light); place(c, lg, M + ls_w / 2, y + 52, w=ls_w)
    ot = logo_ot(light); place(c, ot, xe - ot_w / 2, y + 56, w=ot_w, op=1 if light else 0.92)


def greeting_block(c, x, y, width, max_h, kicker=None, head=None, body=None, sign=None, address=None,
                   col=(255, 255, 255), kcol=PINK, acc=PINK, body_size=54, head_size=64, kicker_size=26,
                   sign_italic=None, valign="middle", shadow_op=0, min_body=30):
    """Новая иерархия: главный элемент — сам текст поздравления (крупно), заголовок — компактная плашка над ним."""
    d = ImageDraw.Draw(c)
    bs, hs = body_size, head_size
    while True:
        fb, fh = font(b"Regular", bs), font(b"Bold", hs)
        hl = wrap(d, head, fh, width) if head else []
        al = wrap(d, address, font(b"SemiBold", bs), width) if address else []
        bl = wrap(d, body, fb, width) if body else []
        lh = bs * 1.34
        total = ((kicker_size + 26) if kicker else 0) + len(hl) * hs * 1.08 + (34 if hl else 0) + 6 + \
                (len(al) * lh + bs * 0.4 if al else 0) + len(bl) * lh + \
                ((bs * 0.62 + 14) * 1.5 + 24 if sign_italic else 0) + ((bs * 0.62 + 30) if sign else 0)
        if total <= max_h or bs <= min_body: break
        bs -= 2; hs = max(40, hs - 1)
    if valign == "middle": y = y + (max_h - total) / 2
    elif valign == "bottom": y = y + max_h - total
    layer = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer); cy = y
    if kicker:
        d.text((x, cy), " ".join(kicker) if len(kicker) < 20 else kicker, font=font(b"Medium", kicker_size), fill=kcol); cy += kicker_size + 26
    for l in hl:
        d.text((x, cy - hs * 0.1), l, font=fh, fill=col); cy += hs * 1.08
    if hl:
        d.rounded_rectangle([x, cy + 8, x + 90, cy + 14], 3, fill=acc); cy += 34
    cy += 6
    for l in al:
        d.text((x, cy), l, font=font(b"SemiBold", bs), fill=col); cy += lh
    if al: cy += bs * 0.4
    for l in bl:
        d.text((x, cy), l, font=fb, fill=col); cy += lh
    ss = max(26, int(bs * 0.62))
    if sign_italic:
        cy += 24; d.text((x, cy), sign_italic, font=font(b"Italic", int(ss * 1.15), italic=True), fill=col); cy += ss * 1.5
    if sign:
        cy += 24 if not sign_italic else 4; d.text((x, cy), sign, font=font(b"Medium", ss), fill=kcol if kcol != MAGENTA else col); cy += ss
    if shadow_op:
        sh = Image.new("RGBA", c.size, (15, 10, 50, 0)); sh.putalpha(layer.getchannel("A").point(lambda v: int(v * shadow_op)))
        c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), (0, 3))
    c.alpha_composite(layer)
    return bs
