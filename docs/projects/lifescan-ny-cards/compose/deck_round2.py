"""Презентация второй волны: только выбранные клиентом открытки (v4-client-choice). PNG-слайды -> PDF + PPTX.
Запуск из корня репозитория после round2.py: python3 docs/projects/lifescan-ny-cards/compose/deck_round2.py"""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import kit as K
import deck as D
from deck import W, H, M, INK, GREY, LIGHT, F, put_card, base, topbar, bottom, para, checkbox
from kit import MAGENTA, PINK
from texts import CARDS, SIGN_RU, SIGN_EN

CARD_DIR = K.ROOT + "v4-client-choice/cards/"
OUT = K.ROOT + "v4-client-choice/deck/"
OUT_NAME = "LifeScan_NY2027_открытки_выбор"
D.slides.clear()
save = D.save
by = {c["id"]: c for c in CARDS}


def img(name): return Image.open(CARD_DIR + name + ".png").convert("RGBA")


PT = [by["care"]["texts"][0], by["create"]["texts"][1], by["create"]["texts"][2]]


def s_cover():
    s = base(False); d = ImageDraw.Draw(s)
    K.snow(s, 50, (0, 0, W, H), smin=10, smax=30, seed=21, opr=(0.25, 0.7), avoid=[(M - 20, 400, W - M, 860)])
    K.place(s, K.logo_ls(), M + 230, 200, w=460)
    d.text((M, 420), "НОВОГОДНИЕ ОТКРЫТКИ 2027", font=F(b"Medium", 30), fill=PINK)
    d.multiline_text((M, 480), "Макеты\nпо вашему выбору", font=F(b"Bold", 104), fill="white", spacing=6)
    para(s, M, 750, 1300, "Клиентам и партнёрам · Глобальным коллегам · Сотрудникам · Врачам и медицинским сёстрам",
         30, b"Regular", (240, 230, 250))
    put_card(s, img("П1_партнёры_текст1_V"), M, 980, w=560, sh=0.45)
    put_card(s, img("П1_партнёры_текст1_H"), M + 620, 980, w=814, sh=0.45)
    put_card(s, img("В1_врачи_H"), M + 620, 1470, w=814, sh=0.45)
    put_card(s, img("С2_сотрудники_текст3_H"), M, 1760, w=560, sh=0.45)
    d.text((M + 620, 1970), "Вторая волна · с учётом ваших правок", font=F(b"Medium", 30), fill="white")
    d.text((M + 620, 2020), "Декабрь 2026", font=F(b"Regular", 26), fill=(240, 230, 250))
    save(s)


def head(s, kicker, title, sub, page, section):
    topbar(s, section, page); d = ImageDraw.Draw(s)
    d.text((M, 160), kicker, font=F(b"Medium", 28), fill=MAGENTA)
    d.text((M, 205), title, font=F(b"Bold", 80), fill=INK)
    return para(s, M, 320, 1430, sub, 30, b"Regular", GREY)


def s_partners_h(page):
    s = base(); d = ImageDraw.Draw(s)
    y = head(s, "КЛИЕНТАМ И ПАРТНЁРАМ", "Фон с елью, три текста", "Новый фон с живыми зелёными ветками ели — подобран под цвет логотипа OneTouch®, который теперь на игрушке вместо значка ценности. "
             "Горизонтальный формат 1600 × 900 — для писем и мессенджеров.", page, "Клиентам и партнёрам") + 40
    cw = 940; ch = cw * 9 / 16
    for i in range(3):
        yy = y + i * (ch + 46)
        put_card(s, img(f"П{i + 1}_партнёры_текст{i + 1}_H"), M, yy, w=cw)
        x = M + cw + 50
        d.text((x, yy + 10), f"Текст {i + 1}", font=F(b"Bold", 44), fill=INK)
        d.text((x, yy + 70), "Горизонтальная", font=F(b"Medium", 24), fill=MAGENTA)
        para(s, x, yy + 120, W - M - x, "«" + PT[i][:60].rsplit(" ", 1)[0] + "…»", 24, b"Regular", GREY, 1.4)
    bottom(s); save(s)


def s_partners_v(page):
    s = base(); d = ImageDraw.Draw(s)
    y = head(s, "КЛИЕНТАМ И ПАРТНЁРАМ", "Вертикальный формат", "Вертикаль 1200 × 1600 — пропорции бумажной открытки, на телефоне занимает весь экран. "
             "Вы просили 2 горизонтальные и 1 вертикальную — мы подготовили каждый текст в обоих форматах, чтобы было из чего выбрать.", page, "Клиентам и партнёрам") + 40
    gap = 40; cw = (W - 2 * M - 2 * gap) / 3; ch = cw * 4 / 3
    for i in range(3):
        x = M + i * (cw + gap)
        put_card(s, img(f"П{i + 1}_партнёры_текст{i + 1}_V"), x, y, w=cw)
        checkbox(s, x, y + ch + 30, 30); d.text((x + 46, y + ch + 24), f"Текст {i + 1}", font=F(b"Bold", 34), fill=INK)
    y2 = y + ch + 120
    # крупный план шара
    b = img("П1_партнёры_текст1_V")
    import numpy as np
    a = np.asarray(b.convert("RGB")).astype(int)
    g = (a[..., 1] > 120) & (a[..., 1] > a[..., 0] + 40) & (a[..., 1] > a[..., 2] + 40)
    g[:, :300] = False; g[:, 900:] = False                      # логотип на шаре — в центральной полосе
    ys, xs = np.nonzero(g); lx, ly = (int(np.percentile(xs, 2)) + int(np.percentile(xs, 98))) // 2, int(np.median(ys))
    crop = b.crop((lx - 320, ly - 340, lx + 320, ly + 300))
    put_card(s, crop, M, y2, w=420)
    x = M + 470
    d.text((x, y2 + 10), "Логотип OneTouch® на игрушке", font=F(b"Bold", 40), fill=INK)
    yy = para(s, x, y2 + 76, W - M - x, "Оригинальный логотип из брендбука, нанесён по форме шара — с бликом и светотенью, как настоящая роспись на ёлочной игрушке.", 28)
    d.rounded_rectangle([x, yy + 20, W - M, yy + 200], 22, fill=(252, 236, 246))
    para(s, x + 30, yy + 44, W - M - x - 60, "Подтвердите, пожалуйста: какой текст идёт в вертикальный формат? Можно отметить галочкой выше.", 28, b"Medium", INK)
    bottom(s); save(s)


def s_single(page, section, kicker, title, sub, v_name, h_name, c, text_note=None):
    s = base(); d = ImageDraw.Draw(s)
    y = head(s, kicker, title, sub, page, section) + 40
    if v_name:
        vw = 560; vs = put_card(s, img(v_name), M, y, w=vw)
        d.text((M, y + vs[1] + 22), "Вертикальная 4:5  1080 × 1350 · Telegram", font=F(b"Medium", 22), fill=GREY)
        hx = M + vw + 50; hw = W - M - hx
        hs = put_card(s, img(h_name), hx, y, w=hw)
        d.text((hx, y + hs[1] + 22), "Горизонтальная  1600 × 900", font=F(b"Medium", 22), fill=GREY)
        ty = max(y + vs[1], y + hs[1]) + 110
    else:
        hs = put_card(s, img(h_name), M, y, w=W - 2 * M)
        d.text((M, y + hs[1] + 22), "Горизонтальная  1600 × 900 · для писем и мессенджеров", font=F(b"Medium", 24), fill=GREY)
        ty = y + hs[1] + 110
    d.line([(M, ty), (W - M, ty)], fill=(220, 215, 235), width=2)
    d.text((M, ty + 40), "Текст на открытке", font=F(b"Bold", 48), fill=INK)
    yy = ty + 130
    sign = ("From Russia with Love,\n" + SIGN_EN) if c.get("lang") == "en" else SIGN_RU

    def body(t):
        dd = ImageDraw.Draw(t)
        dd.multiline_text((M + 40, yy + 36), c["head"], font=F(b"Bold", 40), fill=INK, spacing=4)
        y2 = yy + 36 + 50 * (c["head"].count("\n") + 1) + 20
        if c.get("address"): dd.multiline_text((M + 40, y2), c["address"], font=F(b"SemiBold", 30), fill=INK, spacing=4); y2 += 100
        y2 = para(t, M + 40, y2, W - 2 * M - 80, text_note or c["texts"][0].replace("\n", " "), 30, b"Regular", INK, 1.45) + 16
        dd.multiline_text((M + 40, y2), sign, font=F(b"Medium", 28), fill=MAGENTA, spacing=4)
        return y2 + 40 * (sign.count("\n") + 1)
    end = body(s.copy())
    d.rounded_rectangle([M, yy, W - M, end + 40], 24, fill=LIGHT)
    body(s)
    bottom(s); save(s)


def s_next(page):
    s = base(False); d = ImageDraw.Draw(s)
    K.snow(s, 40, (0, 0, W, H), seed=99, opr=(0.25, 0.7), avoid=[(M - 20, 680, W - M + 20, 1480), (M - 20, 340, W - M + 20, 640)])
    d.text((M, 300), "ДАЛЬШЕ", font=F(b"Medium", 30), fill=PINK)
    d.multiline_text((M, 360), "После\nсогласования", font=F(b"Bold", 112), fill="white", spacing=4)
    steps = ["Вносим ваши правки — текст меняется без перерисовки картинки, поэтому это быстро.",
             "Готовим финальные файлы каждой открытки в Full HD: горизонтальные — 1920 × 1080, вертикальные — 1920 px по высоте.",
             "Передаём PNG для вставки в письмо и для Telegram-канала.",
             "Рассылка — с 20 декабря."]
    y = 720
    for i, t in enumerate(steps, 1):
        d.text((M, y), f"0{i}", font=F(b"Bold", 54), fill=PINK); y = max(para(s, M + 130, y + 6, 1280, t, 34, b"Regular", (250, 245, 255)), y + 70) + 50
    put_card(s, img("П2_партнёры_текст2_H"), M, 1560, w=680, sh=0.45)
    put_card(s, img("К7_глобальные_коллеги_H"), M + 740, 1560, w=680, sh=0.45)
    K.place(s, K.logo_ls(), M + 200, H - 180, w=400)
    K.place(s, K.logo_ot(), W - M - 160, H - 170, w=320)
    save(s)


def build():
    os.makedirs(OUT, exist_ok=True)
    s_cover()
    s_partners_h(2); s_partners_v(3)
    s_single(4, "Врачам · Telegram", "ВРАЧАМ И МЕДСЁСТРАМ", "Дед Мороз в лесу", "Открытка В1 — дизайн и текст без изменений, в двух форматах.",
             "В1_врачи_V", "В1_врачи_H", by["doc1"])
    s_single(5, "Глобальным коллегам", "ГЛОБАЛЬНЫМ КОЛЛЕГАМ · EN", "From Russia with Love", "Открытка К7 — горизонтальный формат, без изменений.",
             None, "К7_глобальные_коллеги_H", by["english"],
             text_note="Dear partners, thank you for a year of trust and teamwork. May the New Year bring you joy, health and shared success.")
    s_single(6, "Сотрудникам", "СОТРУДНИКАМ", "Подарки и салют", "Открытка С2 — горизонтальный формат, с выбранным текстом 3.",
             None, "С2_сотрудники_текст3_H", dict(by["gifts"], texts=[by["gifts"]["texts"][2]]))
    s_next(7)
    paths = []
    for i, sl in enumerate(D.slides, 1):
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
