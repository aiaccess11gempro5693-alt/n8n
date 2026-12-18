"""Финальные файлы в Full HD: те же макеты, что в round2.py, но собранные заново в большом размере
(текст, логотипы и шар рисуются сразу в нужном разрешении — без растягивания готовой картинки).
Масштаб z: горизонтальные 1600×900 → 1920×1080 (z=1.2); вертикальные партнёров 1200×1600 → 1440×1920 (z=1.2);
вертикаль врачам 1080×1350 → 1536×1920 (z=1920/1350). При z=1 результат совпадает с round2.py пиксель в пиксель.
Запуск из корня репозитория: python3 docs/projects/lifescan-ny-cards/compose/hires.py [check]"""
import hashlib, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
import kit as K
import premium as P
import series as S
import round2 as R                      # регистрирует карточки partner1..3 и gifts3
from series import WHITE, DARK, MAGENTA, PINK, SIGN_RU, SIGN_EN, SHORT
from onetouch_bauble import onetouch_bauble

OUT = K.ROOT + "final/"
REPORT = {}
card = S.card


def r(v): return int(round(v))


def text(c, key, x, y_top, y_bot, width, cd, align, z, light=False, head=96, body=50, sign=42, min_body=44, address=None):
    """series.text с масштабом z: все размеры заданы в базовых пикселях и умножаются на z."""
    W, H = c.size; d = ImageDraw.Draw(c)
    col = DARK if light else WHITE; scol = MAGENTA if light else PINK
    en = cd.get("lang") == "en"
    sg = SIGN_EN if en else SIGN_RU; ital = "From Russia with Love," if en else None
    used = "full"; txt = cd["texts"][0]
    x, y_top, y_bot, width = x * z, y_top * z, y_bot * z, width * z
    SG = r(sign * z)

    def measure(txt, bs, hs):
        fh, fb = K.font(b"Bold", r(hs * z)), K.font(b"Regular", r(bs * z))
        hl = [l for part in cd["head"].split("\n") for l in K.wrap(d, part, fh, width)]
        al = K.wrap(d, address, K.font(b"SemiBold", r(bs * z)), width) if address else []
        bl = K.wrap(d, txt, fb, width)
        tot = (len(hl) * hs * 1.06 + 18 + 5 + 34 + len(al) * bs * 1.4 + (bs * 0.4 if al else 0) + len(bl) * bs * 1.4 + 28
               + (sign * 1.5 if ital else 0) + sign * 1.2) * z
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
    HS, BS = hs * z, bs * z
    fh, fb = K.font(b"Bold", r(HS)), K.font(b"Regular", r(BS))
    for l in hl: t(l, fh, y - HS * 0.08, col); y += HS * 1.06
    y += 18 * z; ax = x + width / 2 - 40 * z if align == "c" else x
    L.rounded_rectangle([ax, y, ax + 80 * z, y + 5 * z], 3 * z, fill=scol); y += (5 + 34) * z
    for l in al: t(l, K.font(b"SemiBold", r(BS)), y, col); y += BS * 1.4
    if al: y += BS * 0.4
    for l in bl: t(l, fb, y, col); y += BS * 1.4
    y += 28 * z
    if ital: t(ital, K.font(b"Italic", int(sign * 1.1 * z), italic=True), y, col); y += SG * 1.5
    t(sg, K.font(b"Medium", SG), y, scol); y += SG * 1.2
    ratio = S.contrast_min(c, boxes, col); scrim = 0
    if ratio < 4.5:
        x0 = min(b[0] for b in boxes) - 70 * z; x1 = max(b[2] for b in boxes) + 70 * z
        y0 = min(b[1] for b in boxes) - 60 * z; y1 = max(b[3] for b in boxes) + 60 * z
        m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle([x0, y0, x1, y1], 80 * z, fill=255)
        m = m.filter(ImageFilter.GaussianBlur(70 * z))
        for a in (0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85):
            test = c.copy(); sc = Image.new("RGBA", c.size, ((246, 243, 252) if light else (20, 12, 52)) + (0,))
            sc.putalpha(m.point(lambda v: int(v * a))); test.alpha_composite(sc)
            r2 = S.contrast_min(test, boxes, col)
            if r2 >= 4.5 or a == 0.85: c.alpha_composite(sc); ratio = r2; scrim = a; break
    if not light:
        sh = Image.new("RGBA", c.size, (10, 6, 40, 0)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.4)))
        c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10 * z)), (0, r(3 * z)))
    c.alpha_composite(lay)
    REPORT[key] = dict(size=list(c.size), body_px=r(BS), head_px=r(HS), text=used, contrast=round(float(ratio), 1), scrim=scrim)


def logos(c, cx, y, z, light=False, ls_w=270, ot_w=230, gap=90, align="c", x0=None):
    ls, ot = K.logo_ls(light), K.logo_ot(light)
    ls_w, ot_w, gap, y = ls_w * z, ot_w * z, gap * z, y * z
    lh = ls_w * ls.height / ls.width; oh = ot_w * ot.height / ot.width
    base = y - lh / 2 + 0.84 * lh; ot_cy = base - 0.76 * oh + oh / 2; band = (base - 0.36 * lh, base)
    total = ls_w + gap + ot_w; xs = cx * z - total / 2 if align == "c" else x0 * z
    K.place(c, ls, xs + ls_w / 2, y, w=ls_w)
    mid = (band[0] + band[1]) / 2; hh = max(22 * z, (band[1] - band[0]) * 0.9)
    ImageDraw.Draw(c).line([(xs + ls_w + gap / 2, mid - hh), (xs + ls_w + gap / 2, mid + hh * 0.6)],
                           fill=(46, 49, 146, 90) if light else (255, 255, 255, 110), width=max(2, r(2 * z)))
    K.place(c, ot, xs + ls_w + gap + ot_w / 2, ot_cy, w=ot_w)


def finish(c, o, cid, z, light=False, address=None):
    W, H = c.size; cd = card(cid); bw = W / z
    if o == "V":
        M = 90 if round(bw) == 1200 else 70
        text(c, f"{cid}_V", M, 0, H / z - 175, bw - 2 * M, cd, "c", z, light, address=address,
             head=96 if round(bw) == 1200 else 84, body=50 if round(bw) == 1200 else 46, sign=42 if round(bw) == 1200 else 38)
        logos(c, bw / 2, H / z - 88, z, light, ls_w=270 if round(bw) == 1200 else 240, ot_w=230 if round(bw) == 1200 else 200)
    else:
        M = 90
        text(c, f"{cid}_H", M, 60, 740, 780, cd, "l", z, light, head=84, body=46, sign=38, min_body=42, address=address)
        logos(c, 0, 826, z, light, ls_w=230, ot_w=190, gap=70, align="l", x0=M)


def hero_bauble(c, img, cx, top, h, z, light=False, string=True, spark=True):
    b = P.lit_object(img, rim_side=(1, -0.4), rim_op=0.75 if not light else 0.4, bounce_op=0.22 if not light else 0.12)
    b = S.grade(b, (255, 226, 238), 0.10, 0.95 if not light else 0.98)
    ball_cy = top + 0.652 * h
    P.glow(c, cx, ball_cy, h * 0.62, (255, 214, 236) if not light else (255, 255, 255), 0.30 if not light else 0.5)
    if string: P.ribbon(c, cx, 0, top + h * 0.03, col=(255, 235, 245) if not light else (110, 90, 170))
    K.shadow(c, b, cx, top, h=h, anchor="top", off=(0, h * 0.045), blur=int(h * 0.06), op=0.35 if not light else 0.22,
             col=(10, 5, 30) if not light else (90, 60, 140))
    K.place(c, b, cx, top, h=h, anchor="top")
    if spark: P.sparkle(c, cx - h * 0.2, top + h * 0.4, max(24 * z, h * 0.065), 0.9)


def size(o, z, doc=False):
    W, H = (S.DOC if doc else S.SZ)[o]; return r(W * z), r(H * z)


def partner(n, o, z):
    pn = R.NEW_BG[o]
    R.partner_newbg(1, o) if pn not in S.CENTERS else None          # центр шара считается на базовом размере
    W, H = size(o, z); c = S.plate(pn, W, H); S.calm(c, o)
    cx, cy, h = S.CENTERS[pn]; cx, cy, h = cx * z, cy * z, h * z
    hero_bauble(c, onetouch_bauble(), cx, cy - S.BALL_C * h, h, z)
    zones = [(-20, 600, 140, 720), (1070, 60, 1220, 260)] if o == "V" else [(1480, 680, 1620, 880), (820, -20, 960, 120)]
    P.fg_petals(c, 2, 11, [tuple(v * z for v in q) for q in zones], blur=(5 * z, 8 * z), size=(60 * z, 90 * z), op=(0.4, 0.6),
                tint=(255, 180, 222))
    finish(c, o, f"partner{n}", z); return c


def doctor(o, z, notext=False):
    W, H = size(o, z, doc=True); cd = card("doc1")
    bg = Image.open(K.IMG + ("el-forest-v.png" if o == "V" else "el-forest-h.png"))
    s = max(W / bg.width, H / bg.height); bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
    c = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).convert("RGBA")
    ded = K.single("el-ded-wave")
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    if o == "V":
        S.overlay(c, np.clip((760 * z - y) / (520 * z), 0, 1) ** 1.1 * 0.7, (22, 14, 58))
        S.overlay(c, np.clip((y - 1150 * z) / (200 * z), 0, 1) * 0.55, (22, 14, 58))
        dx, dh = W - 220 * z, 560 * z
        K.shadow(c, ded, dx, H - 24 * z, h=dh, anchor="bottom", off=(16 * z, 6 * z), blur=r(16 * z), op=0.35)
        K.place(c, ded, dx, H - 24 * z, h=dh, anchor="bottom")
        M = 64
        if not notext: text(c, "doc1_V", M, 40, 740, W / z - 2 * M, cd, "l", z, address=cd["address"], head=76, body=44, sign=38, min_body=42)
        logos(c, 0, H / z - 70, z, ls_w=220, ot_w=180, gap=60, align="l", x0=M)
    else:
        S.overlay(c, np.clip((1150 * z - x) / (700 * z), 0, 1) ** 1.1 * 0.7, (22, 14, 58))
        dx, dh = 1330 * z, 790 * z
        K.shadow(c, ded, dx, H - 16 * z, h=dh, anchor="bottom", off=(16 * z, 6 * z), blur=r(16 * z), op=0.35)
        K.place(c, ded, dx, H - 16 * z, h=dh, anchor="bottom")
        if not notext: text(c, "doc1_H", 80, 50, 740, 880, cd, "l", z, address=cd["address"], head=76, body=42, sign=36, min_body=40)
        logos(c, 0, 826, z, ls_w=230, ot_w=190, gap=70, align="l", x0=80)
    return c


_en = card("english")
S.CARDS.append(dict(_en, id="english_col", texts=[t.replace("Dear partners", "Dear colleagues") for t in _en["texts"]]))
SHORT["english_col"] = SHORT["english"].replace("Dear partners", "Dear colleagues")


def english(o, z, cid="english"):
    W, H = size(o, z); c = S.plate(f"pl-english-{o}", W, H); S.calm(c, o)
    it = [t[2] for t in K.parts("el-gzhel")]
    spec = [(it[1], 320, 120, 290), (it[0], 600, 40, 480), (it[2], 880, 120, 290)] if o == "V" else \
           [(it[1], 985, 130, 250), (it[0], 1235, 40, 440), (it[2], 1490, 130, 235)]
    for im, x, top, h in spec: hero_bauble(c, im, x * z, top * z, h * z, z, spark=False)
    P.sparkle(c, (spec[1][1] - spec[1][3] * 0.22) * z, (spec[1][2] + spec[1][3] * 0.45) * z, 30 * z, 0.9)
    finish(c, o, cid, z); return c


def gifts3(o, z):
    W, H = size(o, z); c = S.plate(f"pl-gifts-{o}", W, H); S.calm(c, o)
    finish(c, o, "gifts3", z); return c


ZH, ZV, ZD = 1.2, 1.2, 1920 / 1350
JOBS = [(f"П{n}_партнёры_текст{n}_{o}", (lambda n=n, o=o, z=(ZH if o == "H" else ZV): partner(n, o, z)), (n, o))
        for n in (1, 2, 3) for o in ("H", "V")] + [
    ("В1_врачи_H", lambda z=ZH: doctor("H", z), None), ("В1_врачи_V", lambda z=ZD: doctor("V", z), None),
    ("К7_глобальные_коллеги_H", lambda z=ZH: english("H", z, "english_col"), None),     # 18.12: Dear colleagues
    ("В1_врачи_H_фон_без_текста", lambda z=ZH: doctor("H", z, notext=True), None),      # 18.12: фон без текста
    ("В1_врачи_V_фон_без_текста", lambda z=ZD: doctor("V", z, notext=True), None),
    ("С2_сотрудники_текст3_H", lambda z=ZH: gifts3("H", z), None),
]


def check():
    """z=1 должно совпасть с готовыми файлами round2.py — проверка, что масштабирование ничего не сдвинуло."""
    tests = [("П1_партнёры_текст1_V", lambda: partner(1, "V", 1)), ("П2_партнёры_текст2_H", lambda: partner(2, "H", 1)),
             ("В1_врачи_V", lambda: doctor("V", 1)), ("В1_врачи_H", lambda: doctor("H", 1)),
             ("К7_глобальные_коллеги_H", lambda: english("H", 1)), ("С2_сотрудники_текст3_H", lambda: gifts3("H", 1))]
    for name, fn in tests:
        a = np.asarray(fn().convert("RGB")).astype(int); b = np.asarray(Image.open(R.OUT + name + ".png").convert("RGB")).astype(int)
        print(name, "max diff", int(np.abs(a - b).max()), "mean", round(float(np.abs(a - b).mean()), 4), flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["check"]: check(); sys.exit()
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]
    for name, fn, _ in JOBS:
        if only and not any(name.startswith(p) for p in only): continue
        im = fn().convert("RGB"); im.save(OUT + name + ".png", optimize=True)
        print("ok", name, im.size, flush=True)
    rp = OUT + "report.json"; old = json.load(open(rp)) if os.path.exists(rp) else {}
    old.update(REPORT); json.dump(old, open(rp, "w"), ensure_ascii=False, indent=1)
