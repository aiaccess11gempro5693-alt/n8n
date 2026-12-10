"""Вторая итерация (тест по ТЗ Олега 10.12): премиальная подача К1 и К6. Оригинальные шары/логотипы/лепестки,
новый свет, глубина, типографика. Запуск: python3 premium.py"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(__file__))
import kit as K
from kit import INDIGO, VIOLET, MAGENTA, PINK
from texts import CARDS

OUT = K.ROOT + "v2-test/"
W, H = 1200, 1600
WHITE = (255, 255, 255)


def card(i): return next(c for c in CARDS if c["id"] == i)


# ---------- фон ----------
def radial(W, H, cx, cy, rx, ry, power=2.0):
    y, x = np.mgrid[0:H, 0:W]
    return np.clip(1 - np.hypot((x - cx) / rx, (y - cy) / ry), 0, 1) ** power


def premium_bg(mode, focus, text_top):
    """mode: midnight | brand. focus: (x, y) главного объекта. Текстовая зона снизу — спокойная и тёмная."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    if mode == "midnight":
        top, bot = np.array((44, 22, 92)), np.array((14, 10, 44))
        t = (y / H) ** 0.9
        c = top * (1 - t[..., None]) + bot * t[..., None]
        c += radial(W, H, *focus, 620, 560, 1.6)[..., None] * np.array((120, 40, 130))      # тёплое свечение за объектом
        c += radial(W, H, focus[0], focus[1], 300, 300, 2.2)[..., None] * np.array((90, 60, 120))
        c += radial(W, H, W * 0.05, H * 0.1, 500, 500, 2)[..., None] * np.array((20, 30, 90))   # холодный рефлекс
    else:
        t = np.clip(x / W * 0.55 + (1 - y / H) * 0.6 - 0.2, 0, 1)
        c = np.array((40, 38, 140)) * (1 - t[..., None]) + np.array((200, 40, 150)) * t[..., None]
        c += radial(W, H, *focus, 640, 580, 1.5)[..., None] * np.array((150, 60, 120))
        c += radial(W, H, W * 0.9, H * 0.05, 520, 420, 2)[..., None] * np.array((60, 10, 40))
        c += radial(W, H, W * 0.1, H * 0.35, 480, 480, 2)[..., None] * np.array((10, 30, 90))
    # спокойная тёмная подложка под текст
    tz = np.clip((y - (text_top - 180)) / 320, 0, 1) ** 1.2
    dark = np.array((18, 12, 56)) if mode == "midnight" else np.array((36, 22, 100))
    c = c * (1 - tz[..., None] * 0.75) + dark * tz[..., None] * 0.75
    # виньетка
    v = np.hypot((x - W / 2) / (W * 0.75), (y - H * 0.45) / (H * 0.75))
    c *= (1 - np.clip(v - 0.55, 0, 1) * 0.9)[..., None]
    # дымка
    rng = np.random.default_rng(5)
    haze = Image.fromarray((rng.random((H // 16, W // 16)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(60))
    hz = (np.asarray(haze) / 255.0 - 0.5) * (1 - tz)
    c += hz[..., None] * np.array((50, 30, 70))
    c += rng.normal(0, 2.2, c.shape)
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def bokeh(c, n, box, seed, rmin=8, rmax=46, cols=((255, 210, 235), (255, 255, 255), (220, 180, 255), (255, 190, 220)), avoid=()):
    rnd = random.Random(seed); lay = Image.new("RGBA", c.size, (0, 0, 0, 0)); k = 0; tries = 0
    while k < n and tries < n * 40:
        tries += 1
        x, y = rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3])
        if any(a[0] < x < a[2] and a[1] < y < a[3] for a in avoid): continue
        r = rnd.uniform(rmin, rmax); col = rnd.choice(cols); op = rnd.uniform(0.10, 0.38) * (1.3 if r < 18 else 1)
        s = Image.new("RGBA", (int(r * 2 + 40), int(r * 2 + 40)), col + (0,))
        m = Image.new("L", s.size, 0); ImageDraw.Draw(m).ellipse([20, 20, 20 + 2 * r, 20 + 2 * r], fill=int(255 * min(op, 0.55)))
        ImageDraw.Draw(m).ellipse([20, 20, 20 + 2 * r, 20 + 2 * r], outline=int(255 * min(op * 1.6, 0.7)), width=max(1, int(r / 10)))
        s.putalpha(m.filter(ImageFilter.GaussianBlur(max(1.5, r / 9))))
        lay.alpha_composite(s, (int(x - r - 20), int(y - r - 20))); k += 1
    c.alpha_composite(lay)


def glow(c, cx, cy, r, col, op):
    K.glow_spot(c, cx, cy, r, col, op)


# ---------- свет на шаре (дизайн шара не меняется — только свет вокруг/поверх по краю) ----------
def lit_object(im, rim_col=(255, 170, 220), rim_side=(1, -0.3), rim_op=0.55, bounce_col=(239, 38, 157), bounce_op=0.16):
    im = im.copy(); a = np.asarray(im.getchannel("A")).astype(np.float32) / 255
    h, w = a.shape
    er = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(int(max(3, w * 0.02)) | 1))).astype(np.float32) / 255
    edge = np.clip(a - er, 0, 1)
    edge = np.asarray(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w * 0.012))).astype(np.float32) / 255
    y, x = np.mgrid[0:h, 0:w]
    side = np.clip(((x / w - 0.5) * rim_side[0] + (y / h - 0.5) * rim_side[1]) * 2.2 + 0.2, 0, 1)
    rgb = np.asarray(im.convert("RGB")).astype(np.float32)
    rim = (edge * side * rim_op)[..., None]
    rgb = rgb * (1 - rim) + np.array(rim_col) * rim
    # рефлекс окружения снизу-сбоку (очень мягко, только по краю сферы)
    b = np.clip((y / h - 0.55) * 2.2, 0, 1) * np.clip(1 - er * 0.85, 0, 1) * a * bounce_op
    rgb = rgb * (1 - b[..., None]) + np.array(bounce_col) * b[..., None]
    out = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); out.putalpha(im.getchannel("A"))
    return out


def ribbon(c, x, y0, y1, col=(255, 235, 245)):
    lay = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(int(y0), int(y1)):
        t = (i - y0) / max(1, y1 - y0); op = int(90 + 140 * t)
        d.point((x, i), fill=col + (op,)); d.point((x + 1, i), fill=col + (int(op * 0.6),))
    c.alpha_composite(lay)


def sparkle(c, x, y, size, op=1.0, col=(255, 245, 252)):
    lay = Image.new("RGBA", (int(size * 2), int(size * 2)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); cxy = size
    for ang, ln, wd in ((0, 1.0, 2.2), (90, 1.0, 2.2), (45, 0.45, 1.4), (135, 0.45, 1.4)):
        a = math.radians(ang)
        for k in range(30):
            t = k / 30; L = size * ln * t
            d.ellipse([cxy + math.cos(a) * L - wd * (1 - t), cxy + math.sin(a) * L - wd * (1 - t), cxy + math.cos(a) * L + wd * (1 - t), cxy + math.sin(a) * L + wd * (1 - t)], fill=col + (int(255 * op * (1 - t)),))
            d.ellipse([cxy - math.cos(a) * L - wd * (1 - t), cxy - math.sin(a) * L - wd * (1 - t), cxy - math.cos(a) * L + wd * (1 - t), cxy - math.sin(a) * L + wd * (1 - t)], fill=col + (int(255 * op * (1 - t)),))
    glow(c, x, y, size * 0.6, col, 0.6 * op)
    c.alpha_composite(lay, (int(x - size), int(y - size)))


def fg_petals(c, n, seed, zones, blur=(5, 12), size=(40, 90), op=(0.35, 0.7), tint=None):
    rnd = random.Random(seed); P = K.petals()
    for i in range(n):
        z = zones[i % len(zones)]
        K.place(c, rnd.choice(P), rnd.uniform(z[0], z[2]), rnd.uniform(z[1], z[3]), h=rnd.uniform(*size), rot=rnd.uniform(0, 360),
                op=rnd.uniform(*op), blur=rnd.uniform(*blur), tint=tint)


def fir_blur(c, cx, cy, w, rot, blur, op=0.9, idx=0):
    path = K.IMG + "el-fir-real.png"
    if not os.path.exists(path): return
    im = Image.open(path).convert("RGB"); a = np.asarray(im).astype(float)
    dom = a[..., 2] - np.maximum(a[..., 0], a[..., 1])
    al = np.clip(1 - (dom - 25) / 60, 0, 1)
    rgb = a.copy(); rgb[..., 2] = np.where(dom > 0, np.maximum(a[..., 0], a[..., 1]), a[..., 2])
    # мягко подтянуть хвою в фирменную холодную гамму
    rgb = rgb * 0.75 + np.array((40, 40, 110)) * 0.25
    k = Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8), "RGBA")
    from scipy import ndimage
    lab, n = ndimage.label(np.asarray(k)[..., 3] > 30)
    objs = sorted([(ndimage.sum(np.ones_like(lab), lab, i + 1), sl) for i, sl in enumerate(ndimage.find_objects(lab))], key=lambda t: -t[0])
    sl = objs[idx % len(objs)][1]
    br = K.trim(k.crop((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop)))
    K.place(c, br, cx, cy, w=w, rot=rot, blur=blur, op=op)


# ---------- типографика (по ТЗ) ----------
def contrast(c1, c2):
    def L(cc):
        r = [(v / 255) / 12.92 if v / 255 <= 0.03928 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in cc[:3]]
        return 0.2126 * r[0] + 0.7152 * r[1] + 0.0722 * r[2]
    a, b = sorted([L(c1), L(c2)], reverse=True); return (a + 0.05) / (b + 0.05)


REPORT = []

def type_block(c, name, top, kicker, head, body, sign, head_size=100, body_size=52, sign_size=42, width=1000, col=WHITE, kcol=PINK, acc=PINK, gap=30):
    d = ImageDraw.Draw(c); x0 = (W - width) / 2
    fk, fh, fb, fs = K.font(b"Medium", 34), K.font(b"Bold", head_size), K.font(b"Regular", body_size), K.font(b"Medium", sign_size)
    hl, bl = K.wrap(d, head, fh, width), K.wrap(d, body, fb, width)
    layer = Image.new("RGBA", c.size, (0, 0, 0, 0)); L = ImageDraw.Draw(layer); y = top; boxes = []
    def ctext(s, f, yy, fill):
        tw = L.textlength(s, font=f); L.text(((W - tw) / 2, yy), s, font=f, fill=fill); boxes.append(((W - tw) / 2, yy, (W + tw) / 2, yy + f.size * 1.1))
    if kicker:
        ctext(kicker, fk, y, kcol); y += 34 + 26
    for l in hl:
        ctext(l, fh, y - head_size * 0.08, col); y += head_size * 1.06
    y += 18; L.rounded_rectangle([W / 2 - 40, y, W / 2 + 40, y + 5], 3, fill=acc); y += 5 + gap + 8
    for l in bl:
        ctext(l, fb, y, col); y += body_size * 1.4
    y += gap
    ctext(sign, fs, y, kcol); y += sign_size * 1.2
    # контраст: самый светлый пиксель фона под текстом
    bgarr = np.asarray(c.convert("RGB")).astype(float); worst = 99
    for b in boxes:
        reg = bgarr[int(b[1]):int(b[3]), max(0, int(b[0])):int(b[2])]
        if reg.size:
            lum = reg.mean(2); p = np.unravel_index(np.argmax(lum), lum.shape); worst = min(worst, contrast(col, reg[p]))
    sh = Image.new("RGBA", c.size, (10, 6, 40, 0)); sh.putalpha(layer.getchannel("A").point(lambda v: int(v * 0.45)))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (0, 3)); c.alpha_composite(layer)
    REPORT.append(f"{name}: текст {top}–{int(y)} px, мин. контраст белого текста к самому светлому пикселю фона под ним = {worst:.1f}:1")
    return y


def logos(c, y, ls_w=270, ot_w=230, gap=90):
    total = ls_w + gap + ot_w; x0 = (W - total) / 2
    K.place(c, K.logo_ls(), x0 + ls_w / 2, y, w=ls_w)
    d = ImageDraw.Draw(c); d.line([(x0 + ls_w + gap / 2, y - 26), (x0 + ls_w + gap / 2, y + 26)], fill=(255, 255, 255, 110), width=2)
    K.place(c, K.logo_ot(), x0 + ls_w + gap + ot_w / 2, y + 4, w=ot_w)


# ---------- К1 «Забота» ----------
def k1(mode):
    cd = card("care"); fx, fy = 600, 400
    c = premium_bg(mode, (fx, fy), 760)
    bokeh(c, 16, (0, 0, W, 700), 3 if mode == "midnight" else 4, avoid=[(300, 40, 900, 800)])
    fir_blur(c, 120, 90, 620, -160, 7, 0.9, 0)
    fir_blur(c, 1120, 640, 520, -20, 10, 0.75, 1)
    glow(c, fx, fy + 40, 420, (255, 150, 210), 0.35 if mode == "midnight" else 0.28)
    glow(c, fx, fy + 40, 230, (255, 220, 240), 0.25)
    b = lit_object(K.single("el-bauble-care"), rim_side=(1, -0.4), rim_op=0.85, bounce_op=0.22)
    bh = 690; top = fy + 10 - bh / 2
    ribbon(c, fx, 0, top + bh * 0.03)
    K.place(c, b, fx, top, h=bh, anchor="top")
    sparkle(c, fx - 120, top + bh * 0.38, 46, 0.9)
    K.snow(c, 14, (0, 0, W, 720), smin=12, smax=24, seed=8, avoid=[(300, 0, 900, 760)], opr=(0.4, 0.85))
    fg_petals(c, 4, 11, [(-20, 560, 160, 740), (1060, 60, 1220, 300)], blur=(5, 9), size=(60, 100), op=(0.45, 0.7), tint=(255, 175, 220))
    y = type_block(c, f"К1 {mode}", 800, "ЗАБОТИТЬСЯ", "С Новым годом!", cd["texts"][0], "Команда LifeScan")
    logos(c, 1508)
    return c


# ---------- К6 «Ёлка из лепестков» ----------
def k6(mode):
    cd = card("tree"); cx, ty, by, bw = 600, 70, 700, 620
    c = premium_bg(mode, (cx, (ty + by) / 2 + 40), 760)
    bokeh(c, 18, (0, 0, W, 720), 13 if mode == "midnight" else 14, avoid=[(cx - 300, ty, cx + 300, by)])
    glow(c, cx, (ty + by) / 2 + 60, 470, (239, 38, 157) if mode != "midnight" else (200, 90, 220), 0.35)
    glow(c, cx, by + 10, 330, (255, 200, 235), 0.40)                      # подсветка основания
    P = K.petals(); rnd = random.Random(21); pts = []
    for i in range(1500):
        t = rnd.random() ** 0.75
        yy = ty + 60 + (by - ty - 60) * t
        r = bw / 2 * t * rnd.uniform(0.55, 1.0)
        th = rnd.uniform(0, 2 * math.pi)
        xx = cx + r * math.sin(th); z = math.cos(th)                       # z>0 — ближе к зрителю
        light = 0.5 + 0.5 * (z * 0.7 - math.sin(th) * 0.5)                # свет слева-спереди
        pts.append((z, xx, yy, t, light))
    pts.sort()
    pal = [(255, 255, 255), (255, 214, 236), (250, 150, 205), (236, 90, 175), (205, 170, 245)]
    for z, xx, yy, t, light in pts:
        col = np.array(rnd.choice(pal)); shade = 0.35 + 0.75 * light
        colv = tuple(int(v) for v in np.clip(col * shade + (40 if light > 0.85 else 0), 0, 255))
        s = rnd.uniform(14, 26) * (0.8 + 0.35 * (z + 1) / 2)
        K.place(c, rnd.choice(P), xx, yy, h=s, rot=rnd.uniform(0, 360), op=0.55 + 0.45 * (z + 1) / 2, tint=colv,
                blur=0 if z > -0.3 else 0.8)
    # искры-блики на передних лепестках
    for z, xx, yy, t, light in pts[-60::6]:
        glow(c, xx, yy, 18, (255, 240, 250), 0.6)
    # шары-ценности (оригинал), на переднем плане ёлки
    for n, (fxp, fyp) in zip(["care", "create", "connect", "compete"], [(-0.20, 0.36), (0.19, 0.52), (-0.25, 0.72), (0.25, 0.88)]):
        x = cx + bw * fxp; y = ty + (by - ty) * fyp; b = lit_object(K.single("el-bauble-" + n), rim_op=0.5)
        K.shadow(c, b, x, y, h=128, op=0.45, blur=10, off=(6, 12))
        K.place(c, b, x, y, h=128)
    # звезда
    glow(c, cx, ty + 20, 190, (255, 200, 235), 0.55); glow(c, cx, ty + 20, 90, (255, 255, 255), 0.8)
    sparkle(c, cx, ty + 20, 95, 1.0)
    # парящие лепестки вокруг (спираль)
    for i in range(46):
        a = i / 46 * 4 * math.pi; t = i / 46
        x = cx + math.cos(a) * (bw * 0.42 + 120 * t) * (1.05 if math.sin(a) > 0 else 0.95); y = ty + 120 + (by - ty - 60) * t + math.sin(a) * 26
        if abs(x - cx) < bw / 2 * t * 0.7: continue
        K.place(c, rnd.choice(P), x, y, h=rnd.uniform(12, 24), rot=rnd.uniform(0, 360), op=rnd.uniform(0.5, 0.95),
                tint=rnd.choice(pal), blur=0 if math.sin(a) > 0 else 1.2)
    fg_petals(c, 4, 31, [(-20, 60, 160, 280), (1060, 420, 1220, 680)], blur=(6, 10), size=(60, 100), op=(0.4, 0.65), tint=(255, 175, 220))
    type_block(c, f"К6 {mode}", 760, "НАШИ ЦЕННОСТИ", "Всё важное — вместе", cd["texts"][0], "Команда LifeScan", head_size=84, body_size=50, width=1060)
    logos(c, 1508)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f, name in ((k1, "K1"), (k6, "K6")):
        for mode in ("midnight", "brand"):
            f(mode).convert("RGB").save(f"{OUT}{name}_{mode}_V.png"); print("ok", name, mode, flush=True)
    open(OUT + "report.txt", "w").write("\n".join(REPORT)); print("\n".join(REPORT))
