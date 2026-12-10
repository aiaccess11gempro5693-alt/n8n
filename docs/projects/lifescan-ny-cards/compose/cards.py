"""Сборка всех открыток серии (вертикаль + горизонталь). Запуск: python3 cards.py [id ...]"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import kit as K
from kit import INDIGO, VIOLET, MAGENTA, PINK
from texts import CARDS, SIGN_RU, SIGN_EN

OUT = K.ROOT + "cards/"
SIZE = {"V": (1200, 1600), "H": (1600, 900)}
DOC_SIZE = {"V": (1080, 1350), "H": (1600, 900)}
S1 = "ls-test-B-sheet"


PALETTE = None   # см. PALETTES; None = фон, задуманный для конкретной открытки
PALETTES = {
    "brand":    dict(name="Фирменный градиент", c1=INDIGO, c2=MAGENTA, light=False, kw=dict()),
    "night":    dict(name="Полночь", c1=(20, 22, 72), c2=(64, 40, 130), light=False, kw=dict(ax=0.4, ay=-0.4, bias=0, gamma=1.3)),
    "magenta":  dict(name="Маджента", c1=(140, 30, 150), c2=(239, 38, 157), light=False, kw=dict(ax=0.5, ay=-0.5, bias=0, gamma=1.0)),
    "violet":   dict(name="Фиолетовый бархат", c1=(60, 30, 115), c2=(118, 52, 168), light=False, kw=dict(ax=0.5, ay=-0.5, bias=0, gamma=1.2)),
    "light":    dict(name="Светлый", c1=(250, 248, 253), c2=(242, 238, 250), light=True, kw=dict(ax=0.5, ay=-0.5, bias=0, gamma=1.0, grain=1.4)),
    "lavender": dict(name="Морозная лаванда", c1=(226, 224, 248), c2=(252, 226, 240), light=True, kw=dict(ax=0.6, ay=-0.4, bias=0, gamma=1.0, grain=1.4)),
}


def bg(W, H, *a, glow=None, **kw):
    if PALETTE is None: return K.gradient(W, H, *a, glow=glow, **kw)
    p = PALETTES[PALETTE]
    g = [(x, y, r, st * (0.35 if p["light"] else 1), col) for x, y, r, st, col in (glow or [])]
    if p["light"]: g = [(x, y, r, -abs(st) * 0.6, (40, 110, 30)) for x, y, r, st, col in g]
    return K.gradient(W, H, p["c1"], p["c2"], glow=g, **p["kw"])


def set_palette(name):
    global PALETTE
    PALETTE = name
    light = bool(name) and PALETTES[name]["light"]
    K.HANG_COL = INDIGO if light else (255, 255, 255)
    K.SNOW_TINT = (225, 130, 195) if light else None


def textzone(c, o, card, light=False, head_size=118, body_size=40, H_w=720):
    W, Hh = c.size
    light = light or (PALETTE is not None and PALETTES[PALETTE]["light"])
    col = INDIGO if light else (255, 255, 255)
    kcol = MAGENTA if light else PINK
    en = card.get("lang") == "en"
    sign = SIGN_EN if en else SIGN_RU
    ital = "From Russia with Love," if en else None
    if o == "V":
        M = 96; top = 860
        K.text_block(c, M, top, W - 2 * M, card["kicker"], card["head"], card["texts"][0], sign, col, kcol,
                     head_size, body_size, max_h=1470 - top, sign_italic=ital, valign="bottom")
        K.footer(c, M, 1500, light)
    else:
        M = 84
        K.text_block(c, M, 92, H_w, card["kicker"], card["head"], card["texts"][0], sign, col, kcol,
                     int(head_size * 0.8), body_size - 4, max_h=690, sign_italic=ital, valign="middle", kicker_size=24)
        K.footer(c, M, 790, light, x_end=M + H_w, ls_w=200, ot_w=165)


# ---------------- корпоративные ----------------
def care(o):
    W, H = SIZE[o]; V = o == "V"
    bx, by = (760, 70) if V else (1190, 40)
    c = bg(W, H, glow=[(bx, by + 330, 560, 40, (255, 255, 255))])
    K.place(c, K.pick(S1, 940, 820), 150 if V else 1520, 120 if V else 110, w=430, rot=-150 if V else -30, op=0.85, flip=not V)
    K.snow(c, 30, (0, 0, W, 900 if V else H), avoid=[(bx - 260, by, bx + 260, by + 760), ((0, 880, 900, 1600) if V else (0, 60, 860, 900))])
    K.bauble(c, "el-bauble-care", bx, by + 160, 640 if V else 640)
    for fx, fy, fh, src in (((1075, 230, 150, (258, 575)), (360, 500, 125, (598, 580))) if V else ((960, 120, 120, (258, 575)), (1450, 430, 110, (598, 580)))):
        K.hang(c, fx, fy, 2, 0.5); K.place(c, K.pick(S1, *src), fx, fy, h=fh, anchor="top", tint=(215, 110, 185) if K.SNOW_TINT else None)
    textzone(c, o, card_by("care")); return c


def create(o):
    W, H = SIZE[o]; V = o == "V"
    cx, top, bh = (600, 120, 600) if V else (1200, 60, 600)
    ccy = top + bh * 0.62
    c = bg(W, H, INDIGO, VIOLET, ax=0.3, ay=-0.3, bias=0.1, glow=[(cx, ccy, 620, 70, (239, 38, 157)), (cx, ccy, 320, 40, (255, 255, 255))])
    # лучи
    lay = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rnd = random.Random(5)
    for i in range(36):
        a = i / 36 * 2 * math.pi + rnd.uniform(-0.03, 0.03); r0 = bh * 0.40; r1 = r0 + rnd.choice([120, 200, 300, 420])
        for k in range(12):
            t0, t1 = k / 12, (k + 1) / 12
            d.line([(cx + math.cos(a) * (r0 + (r1 - r0) * t0), ccy + math.sin(a) * (r0 + (r1 - r0) * t0)),
                    (cx + math.cos(a) * (r0 + (r1 - r0) * t1), ccy + math.sin(a) * (r0 + (r1 - r0) * t1))],
                   fill=(255, 220, 240, int(110 * (1 - t0))), width=2)
    if V:
        m = Image.new("L", c.size, 255); ImageDraw.Draw(m).rectangle([0, 900, W, H], fill=0)
        lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel("A")), np.asarray(m))))
    else:
        m = Image.new("L", c.size, 255); ImageDraw.Draw(m).rectangle([0, 0, 830, H], fill=0)
        lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel("A")), np.asarray(m))))
    c.alpha_composite(lay)
    stars, bursts, rockets, dots = K.sparkles(); rnd = random.Random(2)
    for i in range(10):
        a = i / 10 * 2 * math.pi + 0.3; r = bh * rnd.uniform(0.55, 0.75)
        x, y = cx + math.cos(a) * r * 1.05, ccy + math.sin(a) * r * 0.95
        if (V and y > 860) or (not V and x < 860): continue
        K.place(c, rnd.choice(stars), x, y, h=rnd.uniform(30, 70))
    K.bauble(c, "el-bauble-create", cx, top, bh, sh=0.35)
    textzone(c, o, card_by("create")); return c


def connect(o):
    W, H = SIZE[o]; V = o == "V"
    cx, top, bh = (720, 110, 600) if V else (1200, 50, 600)
    c = bg(W, H, VIOLET, MAGENTA, ax=0.6, ay=-0.4, bias=-0.15, span=1.0, gamma=1.3, glow=[(cx, top + 400, 520, 35, (255, 255, 255))])
    rnd = random.Random(11)
    box = (40, 40, W - 40, 860) if V else (880, 40, W - 40, H - 40)
    pts = [(rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3])) for _ in range(30 if V else 26)]
    lay = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, p in enumerate(pts):
        near = sorted(range(len(pts)), key=lambda j: (pts[j][0] - p[0]) ** 2 + (pts[j][1] - p[1]) ** 2)[1:3]
        for j in near: d.line([p, pts[j]], fill=(255, 255, 255, 80), width=2)
    c.alpha_composite(lay)
    for i, (x, y) in enumerate(pts):
        r = rnd.choice([5, 7, 9, 12])
        K.glow_spot(c, x, y, r * 4, (255, 210, 235), 0.45)
        ImageDraw.Draw(c).ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 255) if i % 3 else PINK + (255,))
    K.bauble(c, "el-bauble-connect", cx, top, bh)
    textzone(c, o, card_by("connect")); return c


def compete(o):
    W, H = SIZE[o]; V = o == "V"
    cx, top, bh = (430, 90, 560) if V else (1080, 40, 560)
    c = bg(W, H, INDIGO, MAGENTA, ax=0.35, ay=-0.65, bias=-0.35, span=0.9, gamma=1.8, glow=[(W * 0.85, 120, 520, 45, (255, 180, 220))])
    stars, bursts, rockets, dots = K.sparkles(); rnd = random.Random(4)
    if V: spots = [(900, 860, 300, -10), (1050, 780, 260, 8), (780, 900, 220, -18)]; bsp = [(930, 260, 300), (1080, 520, 220), (700, 120, 180)]
    else: spots = [(1450, 860, 300, 0), (1330, 880, 240, -12), (1540, 820, 200, 10)]; bsp = [(1430, 230, 280), (1520, 520, 200), (1300, 90, 160)]
    for (x, y, h, rot), rk in zip(spots, rockets):
        K.place(c, rk, x, y, h=h, rot=rot, anchor="bottom")
    for (x, y, s), b in zip(bsp, bursts):
        K.place(c, b, x, y, h=s, op=0.95)
    for _ in range(14):
        x = rnd.uniform(560 if V else 900, W - 40); y = rnd.uniform(40, 820 if V else H - 60)
        K.place(c, rnd.choice(stars), x, y, h=rnd.uniform(22, 48), op=0.9)
    K.bauble(c, "el-bauble-compete", cx, top, bh)
    textzone(c, o, card_by("compete")); return c


def _garland_y(g, x):
    a = np.asarray(g)[..., 3]; col = a[:, min(max(int(x), 0), a.shape[1] - 1)]
    ys = np.nonzero(col > 60)[0]; return ys[0] if len(ys) else 0


def garland(o):
    W, H = SIZE[o]; V = o == "V"
    c = bg(W, H, glow=[(W * 0.5, 380, 700, 30, (255, 255, 255))])
    K.snow(c, 26, (0, 0, W, 880 if V else H), avoid=[(0, 880, W, H)] if V else [(0, 80, 860, H)])
    g = K.scaled(K.single("el-garland"), w=W * 1.12 if V else 820)
    gx0, gy0 = (-W * 0.06, 30) if V else (840, 10)
    names = ["care", "create", "connect", "compete"]
    xs = [180, 450, 750, 1020] if V else [960, 1140, 1320, 1500]
    drops = [190, 300, 220, 330] if V else [140, 300, 180, 330]
    bh = 270 if V else 230
    for n, x, dr in zip(names, xs, drops):
        wy = gy0 + _garland_y(g, x - gx0) + 6
        ImageDraw.Draw(c).line([(x, wy), (x, wy + dr)], fill=K.HANG_COL + (150,), width=2)
        K.bauble(c, "el-bauble-" + n, x, wy + dr, bh, string=False)
        lbl = card_by(n)["value"].upper(); f = K.font(b"Medium", 19 if V else 16)
        d = ImageDraw.Draw(c); tw = d.textlength(lbl, font=f)
        d.text((x - tw / 2, wy + dr + bh + 22), lbl, font=f, fill=MAGENTA if K.HANG_COL == INDIGO else PINK)
    c.alpha_composite(g, (int(gx0), gy0))
    textzone(c, o, card_by("garland")); return c


def tree(o):
    W, H = SIZE[o]; V = o == "V"
    cx, ty, by, bw = (600, 110, 860, 700) if V else (1210, 70, 820, 640)
    c = bg(W, H, INDIGO, MAGENTA, ax=0.45, ay=-0.55, bias=-0.2, glow=[(cx, (ty + by) / 2, 560, 45, (239, 38, 157))])
    K.snow(c, 22, (0, 0, W, 880 if V else H), avoid=[(cx - bw / 2 - 30, ty - 40, cx + bw / 2 + 30, by + 30), (0, 880, W, H) if V else (0, 80, 860, H)], opr=(0.25, 0.6))
    P = K.petals(); rnd = random.Random(9); n = 1100
    cols = [(255, 255, 255), PINK, (255, 160, 210), (240, 120, 200), (200, 170, 240)]
    for i in range(n):
        t = rnd.random() ** 0.85; y = ty + (by - ty) * t
        half = bw / 2 * t * (0.92 + 0.08 * math.sin(t * 40))
        x = cx + rnd.uniform(-half, half)
        s = rnd.uniform(10, 26)
        K.place(c, rnd.choice(P), x, y, h=s, rot=rnd.uniform(0, 360), op=rnd.uniform(0.55, 1.0), tint=rnd.choice(cols))
    stars, *_ = K.sparkles()
    K.glow_spot(c, cx, ty - 10, 110, (255, 230, 245), 0.7)
    K.place(c, stars[0], cx, ty - 14, h=110)
    for n, (fx, fy) in zip(["care", "create", "connect", "compete"], [(-0.18, 0.38), (0.2, 0.55), (-0.26, 0.74), (0.24, 0.88)]):
        x = cx + bw * fx; y = ty + (by - ty) * fy
        K.shadow(c, K.single("el-bauble-" + n), x, y, h=130, op=0.4, blur=10)
        K.place(c, K.single("el-bauble-" + n), x, y, h=130)
    textzone(c, o, card_by("tree")); return c


def english(o):
    W, H = SIZE[o]; V = o == "V"
    c = bg(W, H, (30, 33, 110), VIOLET, ax=0.4, ay=-0.4, bias=0, gamma=1.4, glow=[(W * 0.6, 300, 600, 30, (239, 38, 157))])
    K.snow(c, 60, (0, 0, W, H), smin=8, smax=22, avoid=[(0, 860, W, H)] if V else [(0, 60, 860, H)], opr=(0.3, 0.8))
    items = [t[2] for t in K.parts("el-gzhel")]
    rnd, tear, star = items[0], items[1], items[2]
    if V: spec = [(tear, 230, 150, 300), (rnd, 640, 60, 560), (star, 1010, 230, 330)]
    else: spec = [(tear, 930, 110, 300), (rnd, 1210, 30, 520), (star, 1480, 170, 300)]
    for im, x, top, h in spec:
        K.bauble(c, im, x, top, h)
    textzone(c, o, card_by("english"), head_size=92); return c


def team(o):
    W, H = SIZE[o]; V = o == "V"
    bg = (247, 244, 251)
    c = K.flat(W, H, bg, glow=[(W * 0.9, 80, 700, -18, (40, 120, 30)), (W * 0.1, H * 0.6, 600, -10, (40, 100, 20))], grain=1.6)
    K.snow(c, 30, (0, 0, W, 880 if V else H), avoid=[(0, 880, W, H)] if V else [(0, 60, 860, H)], col=(230, 140, 200), opr=(0.35, 0.8))
    names = ["care", "create", "connect", "compete"]
    if V: xs, tops, hs = [190, 460, 740, 1010], [260, 90, 330, 160], [300, 330, 290, 320]
    else: xs, tops, hs = [960, 1140, 1320, 1500], [220, 60, 280, 120], [250, 270, 240, 260]
    for n, x, t, h in zip(names, xs, tops, hs):
        K.bauble(c, "el-bauble-" + n, x, t, h, str_col=INDIGO, str_op=0.35, sh=0.18, sh_col=(80, 40, 120))
    textzone(c, o, card_by("team"), light=True); return c


def gifts(o):
    W, H = SIZE[o]; V = o == "V"
    c = bg(W, H, VIOLET, MAGENTA, ax=0.5, ay=-0.5, bias=-0.1, span=1.0, gamma=1.2, glow=[(W * 0.55, 500, 600, 35, (255, 255, 255))])
    stars, bursts, rockets, dots = K.sparkles(); rnd = random.Random(8)
    G = [t[2] for t in K.parts("el-gifts")]
    if V:
        for b, (x, y, s) in zip(bursts, [(260, 200, 320), (930, 160, 360), (620, 80, 220)]): K.place(c, b, x, y, h=s)
        pile = [(G[3], 330, 830, 250), (G[0], 560, 840, 380), (G[1], 830, 840, 270), (G[2], 700, 850, 180)]
        dbox = (40, 40, W - 40, 860)
    else:
        for b, (x, y, s) in zip(bursts, [(980, 170, 280), (1480, 150, 320), (1250, 70, 200)]): K.place(c, b, x, y, h=s)
        pile = [(G[3], 1000, 800, 230), (G[0], 1210, 810, 350), (G[1], 1450, 810, 250), (G[2], 1340, 820, 165)]
        dbox = (880, 30, W - 30, 700)
    for _ in range(40):
        K.place(c, rnd.choice(dots), rnd.uniform(dbox[0], dbox[2]), rnd.uniform(dbox[1], dbox[3]), h=rnd.uniform(10, 18))
    for _ in range(8):
        K.place(c, rnd.choice(stars), rnd.uniform(dbox[0], dbox[2]), rnd.uniform(dbox[1], dbox[3] - 300), h=rnd.uniform(26, 52))
    for im, x, y, h in pile:
        K.shadow(c, im, x, y, h=h, anchor="bottom", off=(10, 8), blur=16, op=0.45)
        K.place(c, im, x, y, h=h, anchor="bottom")
    textzone(c, o, card_by("gifts")); return c


# ---------------- врачи ----------------
def cover(img, W, H):
    s = max(W / img.width, H / img.height); im = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = (im.width - W) // 2; y = (im.height - H) // 2
    return im.crop((x, y, x + W, y + H)).convert("RGBA")


def shade(c, y0, y1, a0, a1, col=(25, 20, 80)):
    W, H = c.size; arr = np.zeros((H, W), np.float32)
    ys = np.arange(H); t = np.clip((ys - y0) / max(1, (y1 - y0)), 0, 1); arr[:] = (a0 + (a1 - a0) * t)[:, None]
    lay = Image.new("RGBA", c.size, col + (0,)); lay.putalpha(Image.fromarray((arr * 255).astype(np.uint8))); c.alpha_composite(lay)


def doctor(o, which):
    W, H = DOC_SIZE[o]; V = o == "V"
    card = card_by("doc1" if which == 1 else "doc2")
    bg = Image.open(K.IMG + ("el-forest-v.png" if V else "el-forest-h.png"))
    c = cover(bg, W, H)
    if which == 2: c = c.transpose(Image.FLIP_LEFT_RIGHT)
    ded = K.single("el-ded-wave" if which == 1 else "el-ded-doctor")
    if V:
        shade(c, 0, 860, 0.72, 0.0); shade(c, 1100, H, 0.0, 0.6)
        dx = W - 270 if which == 1 else 280
        dh = 700
        K.shadow(c, ded, dx, H - 40, h=dh, anchor="bottom", off=(18, 6), blur=18, op=0.35)
        K.place(c, ded, dx, H - 40, h=dh, anchor="bottom")
        M = 70
        tw = W - 2 * M
        K.text_block(c, M, 70, tw, None, card["head"], card["texts"][0], SIGN_RU, (255, 255, 255), PINK, 92, 37,
                     max_h=600, address=card["address"], addr_size=38, shadow_op=0.75)
        lx = M if which == 1 else W - M - 380
        K.place(c, K.logo_ls(), lx + 95, H - 78, w=190)
        K.place(c, K.logo_ot(), lx + 300, H - 74, w=160, op=0.95)
    else:
        lay = Image.new("RGBA", c.size, (0, 0, 0, 0)); a = np.zeros((H, W), np.float32); xs = np.arange(W)
        a[:] = np.clip(1 - xs / 1000, 0, 1)[None, :] * 0.6
        lay = Image.new("RGBA", c.size, (25, 20, 80, 0)); lay.putalpha(Image.fromarray((a * 255).astype(np.uint8))); c.alpha_composite(lay)
        dx, dh = 1250, 820
        K.shadow(c, ded, dx, H - 20, h=dh, anchor="bottom", off=(18, 6), blur=18, op=0.35)
        K.place(c, ded, dx, H - 20, h=dh, anchor="bottom")
        M = 80
        K.text_block(c, M, 70, 760, None, card["head"], card["texts"][0], SIGN_RU, (255, 255, 255), PINK, 84, 35,
                     max_h=640, address=card["address"], addr_size=34, shadow_op=0.6)
        K.footer(c, M, 790, x_end=M + 760, ls_w=200, ot_w=165)
    if V:
        d = ImageDraw.Draw(c)
    return c


def card_by(i): return next(x for x in CARDS if x["id"] == i)

DESIGNS = {"care": care, "create": create, "connect": connect, "compete": compete, "garland": garland,
           "tree": tree, "english": english, "team": team, "gifts": gifts,
           "doc1": lambda o: doctor(o, 1), "doc2": lambda o: doctor(o, 2)}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:2] == ["palettes"]:
        os.makedirs(OUT + "palettes/", exist_ok=True)
        for pn in PALETTES:
            set_palette(pn)
            care("V").convert("RGB").save(f"{OUT}palettes/{pn}_care_V.png")
            garland("H").convert("RGB").save(f"{OUT}palettes/{pn}_garland_H.png")
            print("palette", pn, flush=True)
        sys.exit()
    ids = sys.argv[1:] or list(DESIGNS)
    for i in ids:
        for o in ("V", "H"):
            im = DESIGNS[i](o).convert("RGB")
            im.save(f"{OUT}{card_by(i)['code']}_{i}_{o}.png", optimize=True)
            print("ok", i, o, im.size, flush=True)
