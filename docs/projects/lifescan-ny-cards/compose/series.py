"""Серия v3, сборка по слоям: сцена (Nano Banana Pro) → оригинальные объекты + свет → передний план → текст → логотипы.
python3 series.py [id ...] | python3 series.py alts"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
import kit as K
import premium as P
from kit import INDIGO, MAGENTA, PINK
from texts import CARDS, SIGN_RU, SIGN_EN, SHORT

OUT = K.ROOT + "v3-layered/cards/"
SZ = {"V": (1200, 1600), "H": (1600, 900)}
DOC = {"V": (1080, 1350), "H": (1600, 900)}
WHITE = (255, 255, 255); DARK = (34, 30, 96)
REPORT = {}


def card(i): return next(c for c in CARDS if c["id"] == i)


PLATE_SHIFT = {"pl-gifts-V": (1.18, 200)}   # (масштаб, сдвиг содержимого вверх, px) — чтобы объект сцены не заходил под текст


def plate(name, w, h):
    im = Image.open(K.IMG + name + ".png")
    z, dy = PLATE_SHIFT.get(name, (1.0, 0))
    s = max(w / im.width, h / im.height) * z; im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, min(im.height - h, (im.height - h) // 2 + dy)
    return heal(im.crop((x, y, x + w, y + h)).convert("RGBA"))


def heal(c):
    """Сгладить резкий шов, который нейросеть иногда оставляет на границе «пустой зоны под текст»."""
    W, H = c.size; a = np.asarray(c.convert("RGB")).astype(np.float32); lum = a.mean(2)
    V = H > W
    prof = lum.mean(1) if V else lum.mean(0)
    n = len(prof); lo, hi = int(n * 0.3), int(n * 0.7)
    diff = np.abs(np.diff(np.convolve(prof, np.ones(3) / 3, mode="same")))[lo:hi]
    k = int(np.argmax(diff)) + lo
    if diff.max() < 4: return c
    blur = np.asarray(c.convert("RGB").filter(ImageFilter.GaussianBlur(90))).astype(np.float32)
    idx = np.arange(n); band = n * 0.09
    w = np.clip(1 - np.abs(idx - k) / band, 0, 1) ** 0.8
    w2 = w[:, None, None] if V else w[None, :, None]
    out = a * (1 - w2) + blur * w2
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def overlay(c, alpha, col):
    lay = Image.new("RGBA", c.size, col + (0,)); lay.putalpha(Image.fromarray((np.clip(alpha, 0, 1) * 255).astype(np.uint8))); c.alpha_composite(lay)


def calm(c, o, light=False, strength=0.9, start=None):
    W, H = c.size; y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    col = (246, 243, 252) if light else (22, 14, 58)
    if o == "V":
        y0 = start or H * 0.39; y1 = y0 + H * 0.2
        a = np.clip((y - y0) / (y1 - y0), 0, 1) ** 1.3 * strength
    else:
        x0 = start or W * 0.62; x1 = W * 0.38
        a = np.clip((x0 - x) / (x0 - x1), 0, 1) ** 1.3 * strength
    overlay(c, a, col)


def grade(im, tint, amt, gain):
    a = np.asarray(im).astype(np.float32); rgb = a[..., :3] * gain
    rgb = rgb * (1 - amt) + np.array(tint) * amt * (rgb / 255)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a[..., 3:]]).astype("uint8"), "RGBA")


def hero_bauble(c, name, cx, top, h, light=False, string=True, spark=True):
    b = P.lit_object(K.single(name) if isinstance(name, str) else name, rim_side=(1, -0.4), rim_op=0.75 if not light else 0.4, bounce_op=0.22 if not light else 0.12)
    b = grade(b, (255, 226, 238), 0.10, 0.95 if not light else 0.98)
    ball_cy = top + 0.652 * h
    P.glow(c, cx, ball_cy, h * 0.62, (255, 214, 236) if not light else (255, 255, 255), 0.30 if not light else 0.5)
    if string: P.ribbon(c, cx, 0, top + h * 0.03, col=(255, 235, 245) if not light else (110, 90, 170))
    K.shadow(c, b, cx, top, h=h, anchor="top", off=(0, h * 0.045), blur=int(h * 0.06), op=0.35 if not light else 0.22, col=(10, 5, 30) if not light else (90, 60, 140))
    K.place(c, b, cx, top, h=h, anchor="top")
    if spark: P.sparkle(c, cx - h * 0.2, top + h * 0.4, max(24, h * 0.065), 0.9)


# ---------- текст ----------
def contrast_min(c, boxes, col):
    arr = np.asarray(c.convert("RGB")).astype(float); worst = 99
    for b in boxes:
        reg = arr[int(b[1]):int(b[3]), max(0, int(b[0])):int(b[2])]
        if not reg.size: continue
        lum = reg.mean(2); p = np.unravel_index(np.argmax(lum) if sum(col) > 400 else np.argmin(lum), lum.shape)
        worst = min(worst, P.contrast(col, reg[p]))
    return worst


def text(c, key, x, y_top, y_bot, width, cd, align, light=False, head=96, body=50, sign=42, min_body=44, address=None):
    W, H = c.size; d = ImageDraw.Draw(c)
    col = DARK if light else WHITE; scol = MAGENTA if light else PINK
    en = cd.get("lang") == "en"
    sg = SIGN_EN if en else SIGN_RU; ital = "From Russia with Love," if en else None
    used = "full"; txt = cd["texts"][0]
    def measure(txt, bs, hs):
        fh, fb = K.font(b"Bold", hs), K.font(b"Regular", bs)
        hl = [l for part in cd["head"].split("\n") for l in K.wrap(d, part, fh, width)]
        al = K.wrap(d, address, K.font(b"SemiBold", bs), width) if address else []
        bl = K.wrap(d, txt, fb, width)
        tot = len(hl) * hs * 1.06 + 18 + 5 + 34 + len(al) * bs * 1.4 + (bs * 0.4 if al else 0) + len(bl) * bs * 1.4 + 28 + (sign * 1.5 if ital else 0) + sign * 1.2
        return tot, hl, al, bl
    bs, hs = body, head
    while True:
        tot, hl, al, bl = measure(txt, bs, hs)
        if tot <= y_bot - y_top: break
        if bs > min_body: bs -= 2; hs -= 2; continue
        if used == "full": used = "short"; txt = SHORT[cd["id"]]; bs, hs = body, head; continue
        break
    y = y_bot - tot if align == "c" else y_top + (y_bot - y_top - tot) / 2
    lay = Image.new("RGBA", c.size, (0, 0, 0, 0)); L = ImageDraw.Draw(lay); boxes = []
    def t(s, f, yy, fill):
        tw = L.textlength(s, font=f); xx = x + (width - tw) / 2 if align == "c" else x
        L.text((xx, yy), s, font=f, fill=fill); boxes.append((xx, yy + f.size * 0.15, xx + tw, yy + f.size * 1.05))
    fh, fb = K.font(b"Bold", hs), K.font(b"Regular", bs)
    for l in hl: t(l, fh, y - hs * 0.08, col); y += hs * 1.06
    y += 18; ax = x + width / 2 - 40 if align == "c" else x
    L.rounded_rectangle([ax, y, ax + 80, y + 5], 3, fill=scol); y += 5 + 34
    for l in al: t(l, K.font(b"SemiBold", bs), y, col); y += bs * 1.4
    if al: y += bs * 0.4
    for l in bl: t(l, fb, y, col); y += bs * 1.4
    y += 28
    if ital: t(ital, K.font(b"Italic", int(sign * 1.1), italic=True), y, col); y += sign * 1.5
    t(sg, K.font(b"Medium", sign), y, scol); y += sign * 1.2
    ratio = contrast_min(c, boxes, col); scrim = 0
    if ratio < 4.5:
        x0 = min(b[0] for b in boxes) - 70; x1 = max(b[2] for b in boxes) + 70
        y0 = min(b[1] for b in boxes) - 60; y1 = max(b[3] for b in boxes) + 60
        m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle([x0, y0, x1, y1], 80, fill=255)
        m = m.filter(ImageFilter.GaussianBlur(70))
        for a in (0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85):
            test = c.copy(); sc = Image.new("RGBA", c.size, ((246, 243, 252) if light else (20, 12, 52)) + (0,))
            sc.putalpha(m.point(lambda v: int(v * a))); test.alpha_composite(sc)
            r2 = contrast_min(test, boxes, col)
            if r2 >= 4.5 or a == 0.85: c.alpha_composite(sc); ratio = r2; scrim = a; break
    if not light:
        sh = Image.new("RGBA", c.size, (10, 6, 40, 0)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.4)))
        c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (0, 3))
    c.alpha_composite(lay)
    REPORT[key] = dict(body_px=bs, head_px=hs, text=used, contrast=round(float(ratio), 1), scrim=scrim, top=int(boxes[0][1]), bottom=int(y))
    return used


def logos(c, cx, y, light=False, ls_w=270, ot_w=230, gap=90, align="c", x0=None):
    """Оба логотипа на одной базовой линии: низ букв «Lifescan» = низ заглавных ONETOUCH."""
    ls, ot = K.logo_ls(light), K.logo_ot(light)
    lh = ls_w * ls.height / ls.width; oh = ot_w * ot.height / ot.width
    base = y - lh / 2 + 0.84 * lh                      # базовая линия надписи LifeScan
    ot_cy = base - 0.76 * oh + oh / 2                  # низ заглавных OneTouch на ту же линию
    band = (base - 0.36 * lh, base)                    # высота строчных LifeScan — для разделителя
    total = ls_w + gap + ot_w; xs = cx - total / 2 if align == "c" else x0
    K.place(c, ls, xs + ls_w / 2, y, w=ls_w)
    mid = (band[0] + band[1]) / 2; hh = max(22, (band[1] - band[0]) * 0.9)
    ImageDraw.Draw(c).line([(xs + ls_w + gap / 2, mid - hh), (xs + ls_w + gap / 2, mid + hh * 0.6)], fill=(46, 49, 146, 90) if light else (255, 255, 255, 110), width=2)
    K.place(c, ot, xs + ls_w + gap + ot_w / 2, ot_cy, w=ot_w)


def finish(c, o, cid, light=False, address=None):
    W, H = c.size; cd = card(cid)
    if o == "V":
        M = 90 if W == 1200 else 70
        text(c, f"{cid}_V", M, 0, H - 175, W - 2 * M, cd, "c", light, address=address,
             head=96 if W == 1200 else 84, body=50 if W == 1200 else 46, sign=42 if W == 1200 else 38)
        logos(c, W / 2, H - 88, light, ls_w=270 if W == 1200 else 240, ot_w=230 if W == 1200 else 200)
    else:
        M = 90
        text(c, f"{cid}_H", M, 60, 740, 780, cd, "l", light, head=84, body=46, sign=38, min_body=42, address=address)
        logos(c, 0, 826, light, ls_w=230, ot_w=190, gap=70, align="l", x0=M)


# ---------- открытки ----------
BALL_C = 0.652   # центр сферы шара в долях высоты картинки шара (петля и шапочка сверху)
PLACEMENTS = {}


def halo_center(c, o, default):
    """Центр свечения/кольца на сцене: самая светлая зона после сильного размытия (в пределах зоны героя)."""
    W, H = c.size; sm = c.convert("L").resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(10))
    a = np.asarray(sm).astype(float)
    if o == "V": x0, x1, y0, y1 = 0.25, 0.75, 0.12, 0.45
    else: x0, x1, y0, y1 = 0.62, 0.90, 0.25, 0.75
    m = np.zeros_like(a); h, w = a.shape; m[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 1
    yy, xx = np.unravel_index(np.argmax(a * m), a.shape); cx, cy = (xx + 0.5) * 8, (yy + 0.5) * 8
    dx, dy = cx - default[0], cy - default[1]
    lim = 140
    return default[0] + max(-lim, min(lim, dx)), default[1] + max(-lim, min(lim, dy))


# Центр свечения/кольца на каждой сцене (x, y центра сферы шара, высота шара) — снято по сетке на исходной сцене,
# чтобы шар стоял точно в ореоле. Для сцен без выраженного центра — значения по умолчанию.
CENTERS = {
    "pl-care-V": (615, 490, 680), "pl-care-V-brand": (605, 500, 680), "pl-care-V-magenta": (605, 470, 680),
    "pl-care-V-frost": (612, 490, 680), "pl-create-V": (600, 600, 680),
    "pl-care-H": (1160, 430, 600), "pl-create-H": (1150, 400, 620),
    "pl-connect-V": (600, 445, 640), "pl-compete-H": (1220, 440, 620), "pl-compete-V": (600, 470, 660),
}


def simple_bauble(cid, bname, o, plate_name=None, light=False):
    W, H = SZ[o]; pn = plate_name or f"pl-{cid}-{o}"; c = plate(pn, W, H)
    calm(c, o, light)
    if pn in CENTERS: cx, cy, h = CENTERS[pn]
    elif o == "V": cx, cy, h = 600, 50 + BALL_C * 680, 680
    else: cx, cy, h = HX.get(cid, 1200), 90 + BALL_C * 640, 640
    top = cy - BALL_C * h
    hero_bauble(c, bname, cx, top, h, light)
    P.fg_petals(c, 2, 11, [(-20, 600, 140, 720), (1070, 60, 1220, 260)] if o == "V" else [(1480, 680, 1620, 880), (820, -20, 960, 120)],
                blur=(5, 8), size=(60, 90), op=(0.4, 0.6), tint=(255, 180, 222) if not light else (230, 140, 200))
    finish(c, o, cid, light); return c


HX = {"connect": 1230, "care": 1240, "create": 1250, "compete": 1250}


def care(o): return simple_bauble("care", "el-bauble-care", o)
def create(o): return simple_bauble("create", "el-bauble-create", o)
def connect(o): return simple_bauble("connect", "el-bauble-connect", o)
def compete(o): return simple_bauble("compete", "el-bauble-compete", o)


_wire = {}
def _gy(g, x):
    """Высота провода гирлянды в точке x: по всем столбцам с проводом + интерполяция в промежутках."""
    key = id(g)
    if key not in _wire:
        a = np.asarray(g)[..., 3]; ys = np.full(a.shape[1], np.nan)
        for j in range(a.shape[1]):
            r = np.nonzero(a[:, j] > 60)[0]
            if len(r): ys[j] = r[0]
        idx = np.arange(len(ys)); ok = ~np.isnan(ys)
        ys = np.interp(idx, idx[ok], ys[ok])
        ys = np.asarray(Image.fromarray(ys[None, :].astype(np.float32)).filter(ImageFilter.MinFilter(1)))[0] if False else ys
        # провод — нижняя огибающая без лампочек: берём медиану в окне
        from scipy.ndimage import median_filter
        _wire[key] = median_filter(ys, size=41)
    w = _wire[key]; return int(w[min(max(int(x), 0), len(w) - 1)])


def garland(o, plate_name=None, light=False):
    W, H = SZ[o]; c = plate(plate_name or f"pl-garland-{o}", W, H); calm(c, o, light)
    V = o == "V"
    g = K.scaled(K.single("el-garland"), w=W * 1.12 if V else 760); gx0, gy0 = (-W * 0.06, 6) if V else (860, 6)
    xs = [190, 460, 740, 1010] if V else [990, 1160, 1330, 1500]
    drops = [70, 150, 95, 170] if V else [120, 270, 160, 300]; bh = 250 if V else 210
    hc = (255, 235, 245) if not light else (110, 90, 170)
    for n, x, dr in zip(["care", "create", "connect", "compete"], xs, drops):
        wy = gy0 + _gy(g, x - gx0) + 6
        ImageDraw.Draw(c).line([(x, wy), (x, wy + dr)], fill=hc + (170,), width=2)
        hero_bauble(c, "el-bauble-" + n, x, wy + dr, bh, light, string=False, spark=False)
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); sh.alpha_composite(g, (int(gx0), gy0))
    for i in range(0, 1): pass
    c.alpha_composite(g, (int(gx0), gy0))
    # свечение лампочек гирлянды
    a = np.asarray(g)[..., :3].mean(2) * (np.asarray(g)[..., 3] / 255)
    from scipy import ndimage
    lab, n = ndimage.label(a > 225)
    for sl in ndimage.find_objects(lab):
        if sl is None: continue
        yy, xx = (sl[0].start + sl[0].stop) / 2 + gy0, (sl[1].start + sl[1].stop) / 2 + gx0
        P.glow(c, xx, yy, 34, (255, 235, 210), 0.55)
    finish(c, o, "garland", light); return c


TREE_SPOTS = {"V": None, "H": None}   # заполняется после просмотра сцены (доли от кадра)


def tree(o):
    W, H = SZ[o]; c = plate(f"pl-tree-{o}", W, H); calm(c, o, start=None)
    spots = json.load(open(K.ROOT + "compose/tree_spots.json"))[o]
    for n, (fx, fy, fh) in zip(["care", "create", "connect", "compete"], spots):
        x, y, h = fx * W, fy * H, fh * H
        b = grade(P.lit_object(K.single("el-bauble-" + n), rim_op=0.6), (255, 226, 238), 0.1, 0.95)
        K.shadow(c, b, x, y, h=h, op=0.45, blur=10, off=(5, 10)); K.place(c, b, x, y, h=h)
    finish(c, o, "tree"); return c


def english(o):
    W, H = SZ[o]; c = plate(f"pl-english-{o}", W, H); calm(c, o)
    it = [t[2] for t in K.parts("el-gzhel")]
    spec = [(it[1], 320, 120, 290), (it[0], 600, 40, 480), (it[2], 880, 120, 290)] if o == "V" else \
           [(it[1], 985, 130, 250), (it[0], 1235, 40, 440), (it[2], 1490, 130, 235)]
    for im, x, top, h in spec: hero_bauble(c, im, x, top, h, spark=False)
    P.sparkle(c, spec[1][1] - spec[1][3] * 0.22, spec[1][2] + spec[1][3] * 0.45, 30, 0.9)
    finish(c, o, "english"); return c


def team(o):
    W, H = SZ[o]; c = plate(f"pl-team-{o}", W, H); calm(c, o, light=True, strength=0.75)
    if o == "V": xs, tops, hs = [215, 470, 730, 985], [130, 40, 180, 80], [250, 280, 240, 265]
    else: xs, tops, hs = [990, 1160, 1330, 1500], [210, 60, 260, 110], [230, 255, 220, 245]
    for n, x, t, h in zip(["care", "create", "connect", "compete"], xs, tops, hs): hero_bauble(c, "el-bauble-" + n, x, t, h, light=True, spark=False)
    finish(c, o, "team", light=True); return c


def gifts(o):
    W, H = SZ[o]; c = plate(f"pl-gifts-{o}", W, H); calm(c, o)
    finish(c, o, "gifts"); return c


def doctor(o, which):
    W, H = DOC[o]; cd = card("doc1" if which == 1 else "doc2")
    bg = Image.open(K.IMG + ("el-forest-v.png" if o == "V" else "el-forest-h.png"))
    s = max(W / bg.width, H / bg.height); bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
    c = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).convert("RGBA")
    if which == 2: c = c.transpose(Image.FLIP_LEFT_RIGHT)
    ded = K.single("el-ded-wave" if which == 1 else "el-ded-doctor")
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    if o == "V":
        overlay(c, np.clip((760 - y) / 520, 0, 1) ** 1.1 * 0.7, (22, 14, 58))
        overlay(c, np.clip((y - 1150) / 200, 0, 1) * 0.55, (22, 14, 58))
        dx = W - 220 if which == 1 else 220; dh = 560
        K.shadow(c, ded, dx, H - 24, h=dh, anchor="bottom", off=(16, 6), blur=16, op=0.35); K.place(c, ded, dx, H - 24, h=dh, anchor="bottom")
        M = 64
        text(c, f"doc{which}_V", M, 40, 740, W - 2 * M, cd, "l", address=cd["address"], head=76, body=44, sign=38, min_body=42)
        lx = M if which == 1 else W - M - 410
        logos(c, 0, H - 70, ls_w=220, ot_w=180, gap=60, align="l", x0=lx)
    else:
        overlay(c, np.clip((1150 - x) / 700, 0, 1) ** 1.1 * 0.7, (22, 14, 58))
        dx, dh = 1330, 790
        K.shadow(c, ded, dx, H - 16, h=dh, anchor="bottom", off=(16, 6), blur=16, op=0.35); K.place(c, ded, dx, H - 16, h=dh, anchor="bottom")
        text(c, f"doc{which}_H", 80, 50, 740, 880, cd, "l", address=cd["address"], head=76, body=42, sign=36, min_body=40)
        logos(c, 0, 826, ls_w=230, ot_w=190, gap=70, align="l", x0=80)
    return c


DESIGNS = {"care": care, "create": create, "connect": connect, "compete": compete, "garland": garland, "tree": tree,
           "english": english, "team": team, "gifts": gifts, "doc1": lambda o: doctor(o, 1), "doc2": lambda o: doctor(o, 2)}


def alts():
    os.makedirs(OUT + "alts/", exist_ok=True)
    for m in ("midnight", "brand", "frost", "magenta"):
        pn = "pl-care-V" if m == "midnight" else f"pl-care-V-{m}"
        simple_bauble("care", "el-bauble-care", "V", pn, light=(m == "frost")).convert("RGB").save(f"{OUT}alts/care_V_{m}.png")
        pn = "pl-garland-H" if m == "brand" else f"pl-garland-H-{m}"
        garland("H", pn, light=(m == "frost")).convert("RGB").save(f"{OUT}alts/garland_H_{m}.png")
        print("alt", m, flush=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:2] == ["alts"]: alts(); sys.exit()
    ids = sys.argv[1:] or list(DESIGNS)
    old = json.load(open(OUT + "report.json")) if os.path.exists(OUT + "report.json") else {}
    for i in ids:
        for o in ("V", "H"):
            im = DESIGNS[i](o).convert("RGB"); im.save(f"{OUT}{card(i)['code']}_{i}_{o}.png", optimize=True)
            print("ok", i, o, REPORT.get(f"{i}_{o}"), flush=True)
    old.update(REPORT); json.dump(old, open(OUT + "report.json", "w"), ensure_ascii=False, indent=1)
