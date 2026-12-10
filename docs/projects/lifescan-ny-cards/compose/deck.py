"""Презентация-выбор открыток LifeScan (A4 вертикально, как референс). PNG-слайды -> PDF + PPTX."""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
import kit as K
from kit import INDIGO, VIOLET, MAGENTA, PINK
from texts import CARDS, SIGN_RU, SIGN_EN

W, H = 1654, 2339
M = 110
OUT = K.ROOT + "v3-layered/deck/"
CARD_DIR = K.ROOT + "v3-layered/cards/"
OUT_NAME = "LifeScan_NY2027_открытки_v3"
INK = (30, 32, 90)
GREY = (110, 108, 140)
LIGHT = (246, 244, 251)
F = K.font


def cardimg(c, o):
    return Image.open(glob.glob(f"{CARD_DIR}*_{c['id']}_{o}.png")[0]).convert("RGBA")


def rounded(im, r=18):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=255)
    im = im.copy(); im.putalpha(m); return im


def put_card(s, im, x, y, w=None, h=None, r=16, sh=0.28):
    im = rounded(K.scaled(im, h=h, w=w), r)
    p = 40; shd = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), (40, 20, 90, 0))
    a = Image.new("L", shd.size, 0); a.paste(im.getchannel("A").point(lambda v: int(v * sh)), (p, p)); shd.putalpha(a)
    s.alpha_composite(shd.filter(ImageFilter.GaussianBlur(18)), (int(x - p + 6), int(y - p + 16)))
    s.alpha_composite(im, (int(x), int(y))); return im.size


def base(light=True):
    if light: return K.flat(W, H, (255, 255, 255), grain=0.0)
    return K.gradient(W, H, glow=[(W * 0.7, H * 0.3, 900, 30, (255, 255, 255))], grain=2.5)


def topbar(s, section, page, light=True):
    d = ImageDraw.Draw(s); col = GREY if light else (230, 220, 245)
    d.text((M, 62), section.upper(), font=F(b"Medium", 22), fill=col)
    t = f"{page:02d}"; d.text((W - M - d.textlength(t, font=F(b"Medium", 22)), 62), t, font=F(b"Medium", 22), fill=col)
    K.place(s, K.logo_ls(light), W - M - 330, 76, w=150)


def bottom(s, light=True):
    d = ImageDraw.Draw(s); col = (200, 196, 220) if light else (255, 255, 255, 120)
    d.line([(M, H - 110), (W - M, H - 110)], fill=col, width=1)
    d.text((M, H - 86), "Новогодние открытки LifeScan 2027  ·  предложение для согласования", font=F(b"Regular", 20), fill=GREY if light else (235, 225, 250))


def para(s, x, y, w, text, size=26, weight=b"Light", col=INK, lh=1.45):
    d = ImageDraw.Draw(s); f = F(weight, size)
    for l in K.wrap(d, text, f, w):
        d.text((x, y), l, font=f, fill=col); y += size * lh
    return y


def checkbox(s, x, y, size=26, col=INDIGO):
    ImageDraw.Draw(s).rounded_rectangle([x, y, x + size, y + size], 5, outline=col, width=3)


slides = []
def save(s):
    slides.append(s.convert("RGB")); print("slide", len(slides), flush=True)


# ---------------- 1. обложка ----------------
def s_cover():
    s = base(False); d = ImageDraw.Draw(s)
    K.snow(s, 50, (0, 0, W, H), smin=10, smax=30, seed=21, opr=(0.25, 0.7), avoid=[(M - 20, 400, W - M, 860)])
    K.place(s, K.logo_ls(), M + 230, 200, w=460)
    d.text((M, 420), "НОВОГОДНИЕ ОТКРЫТКИ 2027", font=F(b"Medium", 30), fill=PINK)
    d.multiline_text((M, 480), "Концепции, дизайны\nи тексты на выбор", font=F(b"Bold", 104), fill="white", spacing=6)
    para(s, M, 750, 1200, "Клиентам и партнёрам · Глобальным коллегам · Сотрудникам · Врачам и медицинским сёстрам",
         30, b"Regular", (240, 230, 250))
    by_id = {c["id"]: c for c in CARDS}
    put_card(s, cardimg(by_id["care"], "V"), M, 980, w=560, sh=0.45)
    put_card(s, cardimg(by_id["garland"], "H"), M + 620, 980, w=814, sh=0.45)
    put_card(s, cardimg(by_id["doc1"], "H"), M + 620, 1470, w=814, sh=0.45)
    put_card(s, cardimg(by_id["english"], "H"), M, 1760, w=560, sh=0.45)
    d.text((M + 620, 1970), "11 дизайнов  ·  2 формата  ·  33 варианта текста", font=F(b"Medium", 30), fill="white")
    d.text((M + 620, 2020), "Декабрь 2026", font=F(b"Regular", 26), fill=(240, 230, 250))
    save(s)


# ---------------- 2. как читать + концепция ----------------
def s_howto():
    s = base(); topbar(s, "Как работать с презентацией", 2); d = ImageDraw.Draw(s)
    d.text((M, 170), "Идея серии", font=F(b"Medium", 28), fill=MAGENTA)
    d.multiline_text((M, 215), "Ценности LifeScan —\nновогодние игрушки", font=F(b"Bold", 80), fill=INK, spacing=4)
    para(s, M, 420, 1420, "Четыре ценности компании — Заботиться, Создавать, Взаимодействовать и Конкурировать — "
         "превращаются в ёлочные шары с фирменными иконками. Подача — как в премиальной новогодней кампании: "
         "студийный свет, глубина, боке. Цвета, шрифт Rubik, логотипы и «лепестки» — строго по гайдбуку LifeScan; "
         "каждая открытка собрана по слоям, поэтому фон и текст легко заменить.", 30)
    names = ["care", "create", "connect", "compete"]; by = {c["id"]: c for c in CARDS}
    for i, n in enumerate(names):
        x = M + i * 360 + 20
        K.place(s, K.single("el-bauble-" + n), x + 150, 700, h=300, anchor="top")
        t = by[n]["value"]; f = F(b"Bold", 30); d.text((x + 150 - d.textlength(t, font=f) / 2, 1030), t, font=f, fill=INK)
    d.line([(M, 1140), (W - M, 1140)], fill=(220, 215, 235), width=2)
    d.text((M, 1190), "Как выбрать — три шага", font=F(b"Bold", 56), fill=INK)
    steps = [("1", "Дизайн", "Листайте сверху вниз. На каждой странице — одна открытка сразу в двух форматах: вертикальном и горизонтальном."),
             ("2", "Текст", "Под каждой открыткой — три разных текста. На макете показан текст 1, любой можно заменить на 2 или 3."),
             ("3", "Итог", "В конце — таблица выбора: отметьте, какие открытки, форматы и тексты берём. Всё остальное сделаем мы.")]
    y = 1320
    for num, h, t in steps:
        d.ellipse([M, y, M + 90, y + 90], fill=MAGENTA); f = F(b"Bold", 46)
        d.text((M + 45 - d.textlength(num, font=f) / 2, y + 14), num, font=f, fill="white")
        d.text((M + 130, y + 2), h, font=F(b"Bold", 38), fill=INK)
        para(s, M + 130, y + 56, 1280, t, 28); y += 230
    d.rounded_rectangle([M, 2010, W - M, 2190], 24, fill=LIGHT)
    para(s, M + 40, 2040, 1340, "Что нужно выбрать: 4 открытки для клиентов и партнёров (одна из них — на английском), "
         "2 — для сотрудников, 2 — для врачей в Telegram-канал.", 30, b"Medium", INK)
    bottom(s); save(s)


# ---------------- 3. форматы ----------------
def s_formats():
    s = base(); topbar(s, "Форматы", 4); d = ImageDraw.Draw(s)
    d.text((M, 170), "Почему такие форматы", font=F(b"Bold", 80), fill=INK)
    para(s, M, 290, 1420, "Каждая открытка готовится сразу в двух ориентациях: один дизайн — для разных экранов и каналов. "
         "Текст на открытке набирается при вёрстке, а не рисуется — его легко поправить на любом этапе.", 30)
    rows = [
        ("Вертикальная 3:4", "1200 × 1600 px", "Для писем", (90, 120),
         "Пропорции классической бумажной открытки — узнаётся с первого взгляда. В мобильной почте (а это больше половины открытий) занимает весь экран и читается без зума."),
        ("Горизонтальная 16:9", "1600 × 900 px", "Для писем и мессенджеров", (160, 90),
         "Ложится в ширину тела письма на компьютере целиком, без прокрутки. При пересылке в мессенджерах превью не обрезается — открытка видна полностью."),
        ("Вертикальная 4:5", "1080 × 1350 px", "Для Telegram-канала врачей", (96, 120),
         "Максимальная площадь, которую Telegram показывает в ленте без обрезки. На телефоне открытка занимает почти весь экран и выделяется среди постов."),
    ]
    y = 470
    for name, px, ch, (rw, rh), t in rows:
        d.rounded_rectangle([M, y, W - M, y + 330], 26, fill=LIGHT)
        bx, by = M + 60, y + 165
        d.rounded_rectangle([bx + 90 - rw / 2, by - rh / 2 - 10, bx + 90 + rw / 2, by + rh / 2 - 10], 10, outline=MAGENTA, width=5)
        d.text((M + 280, y + 44), name, font=F(b"Bold", 44), fill=INK)
        d.text((M + 280, y + 104), f"{px}  ·  {ch}", font=F(b"Medium", 26), fill=MAGENTA)
        para(s, M + 280, y + 152, 1100, t, 27)
        y += 370
    d.text((M, 1620), "Как отправлять", font=F(b"Bold", 56), fill=INK)
    tips = ["Вставлять картинку прямо в тело письма, а не вложением: так её видно сразу, без скачивания, и она не попадает под фильтры вложений.",
            "Для печати и отправки файлом готовим PDF в высоком разрешении.",
            "Для Telegram длинный текст поздравления можно продублировать подписью к посту — его удобно копировать и пересылать."]
    y = 1720
    for t in tips:
        d.ellipse([M, y + 12, M + 16, y + 28], fill=MAGENTA); y = para(s, M + 40, y, 1360, t, 28) + 28
    bottom(s); save(s)


def s_divider(title, sub, note, page, ids):
    s = base(False); d = ImageDraw.Draw(s)
    K.snow(s, 30, (0, 0, W, H), seed=page, opr=(0.25, 0.6), avoid=[(M - 20, 120, W - M + 20, 560)])
    d.text((M, 150), "РАЗДЕЛ", font=F(b"Medium", 28), fill=PINK)
    nl = title.count("\n") + 1
    d.multiline_text((M, 200), title, font=F(b"Bold", 104), fill="white", spacing=4)
    y = para(s, M, 200 + 116 * nl + 24, 1420, sub, 32, b"Regular", (245, 235, 252)) + 50
    by = {c["id"]: c for c in CARDS}; n = len(ids)
    if n <= 2:
        w = (W - 2 * M - 40) / 2
        for i, cid in enumerate(ids):
            x = M + i * (w + 40); c = by[cid]
            vs = put_card(s, cardimg(c, "V"), x, y, w=w, sh=0.45)
            hs = put_card(s, cardimg(c, "H"), x, y + vs[1] + 40, w=w, sh=0.45)
            d.text((x, y + vs[1] + 40 + hs[1] + 22), f"{c['code']} · {c['title']}", font=F(b"Medium", 30), fill="white")
    else:
        cols = 4; gap = 30; w = (W - 2 * M - (cols - 1) * gap) / cols
        for i, cid in enumerate(ids):
            r, cc = divmod(i, cols); c = by[cid]
            x = M + cc * (w + gap); yy = y + r * (w * 4 / 3 + 90)
            put_card(s, cardimg(c, "V"), x, yy, w=w, sh=0.45)
            d.text((x, yy + w * 4 / 3 + 16), f"{c['code']} · {c['title']}", font=F(b"Medium", 24), fill="white")
        # свободная ячейка — пояснение
        x = M + 3 * (w + gap); yy = y + (w * 4 / 3 + 90)
        lay = Image.new("RGBA", s.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle([x, yy, x + w, yy + w * 4 / 3], 22, fill=(20, 12, 60, 110), outline=(255, 255, 255, 140), width=2)
        s.alpha_composite(lay); d = ImageDraw.Draw(s)
        para(s, x + 26, yy + 30, w - 52, note, 30, b"SemiBold", (255, 255, 255), 1.35)
        para(s, x + 26, yy + 200, w - 52, "Каждая открытка — в вертикальном и горизонтальном формате, с тремя вариантами текста.", 24, b"Regular", (240, 230, 250), 1.4)
        note = None
        y2 = y + 2 * (w * 4 / 3 + 90) + 10
        d.text((M, y2), "Горизонтальный формат — например:", font=F(b"Medium", 26), fill=(240, 230, 250))
        hw = (W - 2 * M - 40) / 2
        for i, cid in enumerate(ids[4:6]):
            hs = put_card(s, cardimg(by[cid], "H"), M + i * (hw + 40), y2 + 50, w=hw, sh=0.45)
            d.text((M + i * (hw + 40), y2 + 50 + hs[1] + 16), f"{by[cid]['code']} · {by[cid]['title']}", font=F(b"Medium", 24), fill="white")
    if note:
        d.text((M, H - 140), note, font=F(b"Medium", 30), fill="white")
    save(s)


def s_card(c, page, section):
    s = base(); topbar(s, section, page); d = ImageDraw.Draw(s)
    d.text((M, 160), c["code"], font=F(b"Bold", 40), fill=MAGENTA)
    d.text((M + d.textlength(c["code"], font=F(b"Bold", 40)) + 24, 160), c["value"].upper(), font=F(b"Medium", 26), fill=GREY)
    d.text((M, 210), c["title"], font=F(b"Bold", 84), fill=INK)
    para(s, M, 320, 1420, c["idea"], 30, b"Regular", GREY)
    doc = c["group"] == "doc"
    v, h = cardimg(c, "V"), cardimg(c, "H")
    vw = 640
    vs = put_card(s, v, M, 420, w=vw)
    hx = M + vw + 50; hw = W - M - hx
    hs = put_card(s, h, hx, 420, w=hw)
    d.text((hx, 420 + hs[1] + 30), "Горизонтальная" + ("  1600 × 900" if not doc else "  1600 × 900"), font=F(b"Medium", 24), fill=GREY)
    d.text((M, 420 + vs[1] + 24), ("Вертикальная  1200 × 1600" if not doc else "Вертикальная  1080 × 1350 · Telegram"), font=F(b"Medium", 24), fill=GREY)
    # уголок под горизонталью: заголовок открытки + адресация
    yy = 420 + hs[1] + 100
    d.text((hx, yy), "Заголовок на открытке", font=F(b"Medium", 24), fill=MAGENTA)
    d.multiline_text((hx, yy + 40), c["head"], font=F(b"Bold", 44), fill=INK, spacing=4)
    yy += 40 + 54 * (c["head"].count("\n") + 1) + 30
    sign = (("From Russia with Love,\n" + SIGN_EN) if c.get("lang") == "en" else SIGN_RU)
    if c.get("address"):
        d.text((hx, yy), "Обращение", font=F(b"Medium", 24), fill=MAGENTA)
        d.multiline_text((hx, yy + 40), c["address"], font=F(b"Medium", 30), fill=INK, spacing=4); yy += 140
    d.text((hx, yy), "Подпись", font=F(b"Medium", 24), fill=MAGENTA)
    d.multiline_text((hx, yy + 40), sign, font=F(b"Medium", 30), fill=INK, spacing=4)
    yy += 40 + 40 * (sign.count("\n") + 1) + 30
    import json as _j
    rep = _j.load(open(CARD_DIR + "report.json"))
    sh = [o for o in ("V", "H") if rep.get(f"{c['id']}_{o}", {}).get("text") == "short"]
    if sh:
        from texts import SHORT
        lab = {"V": "вертикальной", "H": "горизонтальной"}
        d.text((hx, yy), "На " + " и ".join(lab[o] for o in sh) + " версии — сокращённый текст", font=F(b"Medium", 24), fill=MAGENTA)
        yy = para(s, hx, yy + 38, W - M - hx, "«" + SHORT[c["id"]].replace("\n", " ") + "» — чтобы сохранить крупный кегль. Полный текст 1 — ниже.", 24, b"Regular", GREY, 1.4)
    # тексты
    ty = max(420 + vs[1] + 90, 1420, yy + 50)
    d.line([(M, ty), (W - M, ty)], fill=(220, 215, 235), width=2)
    d.text((M, ty + 34), "Варианты текста", font=F(b"Bold", 48), fill=INK)
    d.text((M + 470, ty + 52), "отметьте один", font=F(b"Regular", 26), fill=GREY)
    cw = (W - 2 * M - 2 * 34) / 3; y0 = ty + 130
    fz = 30
    need = max(len(K.wrap(d, t.replace("\n", " "), F(b"Regular", fz), cw - 60)) for t in c["texts"]) * fz * 1.45
    yb = min(H - 150, y0 + 120 + need + 50)
    for i, t in enumerate(c["texts"]):
        x = M + i * (cw + 34)
        d.rounded_rectangle([x, y0, x + cw, yb], 22, fill=LIGHT if i else (252, 236, 246))
        checkbox(s, x + 30, y0 + 32)
        d.text((x + 72, y0 + 28), f"Текст {i + 1}", font=F(b"Bold", 30), fill=INK)
        if i == 0: d.text((x + 72, y0 + 68), "на макете", font=F(b"Regular", 22), fill=MAGENTA)
        para(s, x + 30, y0 + 120, cw - 60, t.replace("\n", " "), fz, b"Regular", INK, 1.45)
    bottom(s); save(s)


def s_choice(page):
    s = base(); topbar(s, "Ваш выбор", page); d = ImageDraw.Draw(s)
    d.text((M, 160), "Итог: что берём", font=F(b"Bold", 80), fill=INK)
    para(s, M, 270, 1420, "Отметьте открытки, формат и номер текста. Нужно: 4 — клиентам и партнёрам (одна на английском), 2 — сотрудникам, 2 — врачам.", 28)
    groups = [("Клиентам и партнёрам — выбрать 4", "corp"), ("Сотрудникам — выбрать 2", "staff"), ("Врачам, Telegram — выбрать 2", "doc")]
    y = 400
    for gt, g in groups:
        d.text((M, y), gt, font=F(b"Bold", 34), fill=MAGENTA); y += 56
        hdr = [("", 0), ("Берём", 640), ("Верт.", 820), ("Гор.", 960), ("Текст 1", 1110), ("2", 1260), ("3", 1360)]
        for t, x in hdr[1:]: d.text((M + x, y), t, font=F(b"Medium", 22), fill=GREY)
        y += 40
        for c in [c for c in CARDS if c["group"] == g]:
            th = rounded(K.scaled(cardimg(c, "H"), h=96), 8); s.alpha_composite(th, (M, int(y)))
            d.text((M + th.width + 24, y + 14), f"{c['code']}  {c['title']}", font=F(b"Bold", 28), fill=INK)
            d.text((M + th.width + 24, y + 54), c["value"], font=F(b"Regular", 22), fill=GREY)
            for x in (640, 820, 960, 1110, 1260, 1360): checkbox(s, M + x + 10, y + 34, 30)
            y += 116
        y += 30
    bottom(s); save(s)


def chip(s, x, y, label, size=27, box=28):
    d = ImageDraw.Draw(s); checkbox(s, x, y + 4, box)
    d.text((x + box + 14, y), label, font=F(b"Regular", size), fill=INK)
    return x + box + 14 + d.textlength(label, font=F(b"Regular", size)) + 44


def chips(s, x0, y, opts, maxx=W - M, size=29):
    x = x0
    for o in opts:
        w = ImageDraw.Draw(s).textlength(o, font=F(b"Regular", size)) + 28 + 14 + 44
        if x + w > maxx + 44: x = x0; y += 62
        x = chip(s, x, y, o, size)
    return y + 62


def lines(s, y, n=2):
    d = ImageDraw.Draw(s)
    for i in range(n): d.line([(M, y + 54 * (i + 1)), (W - M, y + 54 * (i + 1))], fill=(205, 200, 225), width=2)
    return y + 54 * n + 30


ALT_NAMES = [("midnight", "Ф1  Premium Midnight"), ("brand", "Ф2  Brand Magic"), ("frost", "Ф3  Frosted Light"), ("magenta", "Ф4  Warm Magenta")]


def s_layers(page):
    s = base(); topbar(s, "Как собраны открытки", page); d = ImageDraw.Draw(s)
    d.text((M, 160), "Открытка по слоям", font=F(b"Bold", 80), fill=INK)
    para(s, M, 270, 1420, "Каждая открытка собрана из независимых слоёв: сцена со светом и атмосферой, главный объект, передний план, текст и логотипы. "
         "Шары, иконки ценностей, логотипы и шрифт — оригинальные материалы LifeScan, без изменений. "
         "Поэтому любой слой можно заменить, не трогая остальные: другой фон, другой текст, другой формат.", 30)
    names = [("1", "Сцена", "свет, глубина, боке, ветки"), ("2", "Шар", "оригинал + студийный свет"), ("3", "Передний план", "лепестки, глубина"),
             ("4", "Текст", "Rubik, контраст ≥ 4,5:1"), ("5", "Логотипы", "оригинальные файлы")]
    L = K.ROOT + "v3-layered/K1_layer_"
    import glob as _g
    files = sorted(_g.glob(L + "*.jpg"))
    w = (W - 2 * M - 2 * 30) / 3; hh = w * 4 / 3; y0 = 480
    for i, (f, (n, t, sub)) in enumerate(zip(files, names)):
        r, cc = divmod(i, 3)
        if r == 1: x = M + (w + 30) * (cc + 0.5)
        else: x = M + (w + 30) * cc
        y = y0 + r * (hh + 150)
        put_card(s, Image.open(f).convert("RGBA"), x, y, w=w)
        d.ellipse([x, y + hh + 24, x + 50, y + hh + 74], fill=MAGENTA); d.text((x + 25 - d.textlength(n, font=F(b"Bold", 30)) / 2, y + hh + 31), n, font=F(b"Bold", 30), fill="white")
        d.text((x + 66, y + hh + 22), t, font=F(b"Bold", 32), fill=INK); d.text((x + 66, y + hh + 62), sub, font=F(b"Regular", 24), fill=GREY)
    bottom(s); save(s)


def s_alts(page, kind):
    s = base(); topbar(s, "Замена фона", page); d = ImageDraw.Draw(s)
    d.text((M, 160), "Фон на выбор", font=F(b"Bold", 80), fill=INK)
    para(s, M, 270, 1420, ("Сцена — отдельный слой, поэтому фон меняется без изменения шара, текста и логотипов. "
         "Четыре настроения в палитре гайдбука — можно выбрать одно для всей серии или своё для каждой открытки.") if kind == "care_V" else
         "Так же замена фона работает в горизонтальном формате и в открытках со всеми ценностями.", 30)
    V = kind == "care_V"
    w = 585 if V else (W - 2 * M - 40) / 2; hh = w * (4 / 3 if V else 9 / 16); y0 = 410 if V else 470
    gx = (W - 2 * w - 60) / 2 if V else M
    for i, (k, name) in enumerate(ALT_NAMES):
        r, cc = divmod(i, 2); x = gx + cc * (w + (60 if V else 40)); y = y0 + r * (hh + (100 if V else 160))
        put_card(s, Image.open(f"{CARD_DIR}alts/{kind}_{k}.png").convert("RGBA"), x, y, w=w)
        checkbox(s, x, y + hh + 28, 30); d.text((x + 46, y + hh + 24), name, font=F(b"Bold", 32), fill=INK)
    if not V:
        y = y0 + 2 * (hh + 160) + 10
        d.rounded_rectangle([M, y, W - M, y + 250], 24, fill=LIGHT)
        d.text((M + 40, y + 34), "Как применить фон", font=F(b"Bold", 34), fill=INK)
        chips(s, M + 40, y + 100, ["Один фон на всю серию", "Свой фон у каждой открытки (как в макетах)", "Светлый — для сотрудников, тёмный — для партнёров"], W - M - 40)
    bottom(s); save(s)


def s_survey(page):
    pages = [
        [("1. Общее впечатление от серии", ["Отлично, почти без правок", "Хорошо, нужны правки", "Нужно другое направление"], 1),
         ("2. Тексты", ["Нравятся", "Короче", "Теплее, душевнее", "Официальнее", "Больше про ценности", "Меньше про ценности", "Без упоминания диабета"], 2),
         ("3. Фон и настроение", ["Ф1 Premium Midnight", "Ф2 Brand Magic", "Ф3 Frosted Light", "Ф4 Warm Magenta", "Как в макетах"], 1),
         ("4. Шрифт и читаемость", ["Всё читается", "Текст крупнее", "Заголовок крупнее", "Меньше текста на открытке", "Другой шрифт"], 1),
         ("5. Иллюстрации и элементы", ["Шары-ценности", "Гирлянда", "Ёлка из лепестков", "Гжель", "Подарки и салют", "Созвездие", "Ничего не менять"], 2)],
        [("6. Дед Мороз (открытки врачам)", ["Нравится как есть", "Сделать проще, современнее", "Добавить Снегурочку", "Без стетоскопа", "Другой фон"], 2),
         ("7. Логотипы", ["LifeScan + OneTouch, как сейчас", "Только LifeScan", "OneTouch крупнее", "Логотип LifeScan крупнее"], 1),
         ("8. Форматы", ["Оба: вертикальный и горизонтальный", "Только вертикальный", "Только горизонтальный", "Нужен ещё формат (укажите)"], 1),
         ("9. Другие пожелания", [], 9)],
    ]
    for pi, qs in enumerate(pages):
        def render(gap):
            s = base(); topbar(s, "Опрос для второй волны", page + pi); d = ImageDraw.Draw(s)
            y = 170
            if pi == 0:
                d.text((M, 160), "Что поправить?", font=F(b"Bold", 80), fill=INK)
                y = para(s, M, 270, 1420, "Короткий опрос — чтобы во второй волне учесть всё сразу. Отметьте подходящие варианты и допишите комментарии.", 30) + 40
            for title, opts, com in qs:
                d.text((M, y), title, font=F(b"Bold", 38), fill=MAGENTA); y += 70
                if opts: y = chips(s, M, y, opts, size=30) + 4
                if com:
                    if opts: d.text((M, y - 4), "Комментарий:", font=F(b"Medium", 26), fill=GREY)
                    y = lines(s, y - 12, com)
                y += 30 + gap
            return s, y
        s, yend = render(0)
        gap = max(0, (H - 200 - yend) / len(qs))
        s, _ = render(gap); bottom(s); save(s)


def s_next(page):
    s = base(False); d = ImageDraw.Draw(s)
    K.snow(s, 40, (0, 0, W, H), seed=99, opr=(0.25, 0.7), avoid=[(M - 20, 680, W - M + 20, 1480), (M - 20, 340, W - M + 20, 640)])
    d.text((M, 300), "ДАЛЬШЕ", font=F(b"Medium", 30), fill=PINK)
    d.multiline_text((M, 360), "После вашего\nвыбора", font=F(b"Bold", 112), fill="white", spacing=4)
    steps = ["Вносим правки в выбранные дизайны и тексты — в любом объёме, текст меняется без перерисовки картинки.",
             "Готовим финальные файлы: PNG для вставки в письмо, PDF высокого разрешения, версии 4:5 для Telegram.",
             "Передаём исходники и, при необходимости, вариант письма-рассылки с открыткой.",
             "Финальные файлы — к 16 декабря, чтобы рассылка ушла с 20 декабря."]
    steps.insert(0, "Собираем ваши ответы из опроса и делаем вторую волну: тексты, фон, шрифты и элементы — за один заход.")
    y = 720
    for i, t in enumerate(steps, 1):
        d.text((M, y), f"0{i}", font=F(b"Bold", 54), fill=PINK); y = max(para(s, M + 130, y + 6, 1280, t, 34, b"Regular", (250, 245, 255)), y + 70) + 50
    by = {c["id"]: c for c in CARDS}
    put_card(s, cardimg(by["tree"], "H"), M, 1560, w=680, sh=0.45)
    put_card(s, cardimg(by["gifts"], "H"), M + 740, 1560, w=680, sh=0.45)
    K.place(s, K.logo_ls(), M + 200, H - 180, w=400)
    K.place(s, K.logo_ot(), W - M - 160, H - 170, w=320)
    save(s)


def build():
    os.makedirs(OUT, exist_ok=True)
    s_cover(); s_howto(); s_layers(3); s_formats()
    corp = [c for c in CARDS if c["group"] == "corp"]
    p = 5
    s_divider("Клиентам\nи партнёрам", "Аптечные сети, дистрибьюторы, подрядчики. 7 дизайнов: по одной ценности, все ценности вместе и открытка на английском для глобальных коллег.",
              "Выбрать 4 из 7 · одна — на английском", p, [c["id"] for c in corp]); p += 1
    for c in corp: s_card(c, p, "Клиентам и партнёрам"); p += 1
    staff = [c for c in CARDS if c["group"] == "staff"]
    s_divider("Сотрудникам", "Внутренние открытки для команды LifeScan: светлая — с благодарностью каждому, яркая — с праздничным настроением.", "Выбрать 2", p, [c["id"] for c in staff]); p += 1
    for c in staff: s_card(c, p, "Сотрудникам"); p += 1
    doc = [c for c in CARDS if c["group"] == "doc"]
    s_divider("Врачам\nи медсёстрам", "Для Telegram-канала: добрые, сказочные открытки с Дедом Морозом и обращением «Дорогие доктора и медицинские сестры!».", "Две открытки · Telegram", p, [c["id"] for c in doc]); p += 1
    for c in doc: s_card(c, p, "Врачам · Telegram"); p += 1
    s_choice(p); p += 1
    s_alts(p, "care_V"); p += 1
    s_alts(p, "garland_H"); p += 1
    s_survey(p); p += 2
    s_next(p)
    paths = []
    for i, sl in enumerate(slides, 1):
        pth = f"{OUT}slide_{i:02d}.jpg"; sl.save(pth, quality=88, optimize=True); paths.append(pth)
    import img2pdf
    with open(OUT + OUT_NAME + ".pdf", "wb") as f:
        f.write(img2pdf.convert(paths, layout_fun=img2pdf.get_layout_fun((img2pdf.mm_to_pt(210), img2pdf.mm_to_pt(297)))))
    from pptx import Presentation
    from pptx.util import Emu
    pr = Presentation(); pr.slide_width, pr.slide_height = Emu(7560000), Emu(10692000)
    for pth in paths:
        sl = pr.slides.add_slide(pr.slide_layouts[6]); sl.shapes.add_picture(pth, 0, 0, pr.slide_width, pr.slide_height)
    pr.save(OUT + OUT_NAME + ".pptx")


if __name__ == "__main__":
    build()
