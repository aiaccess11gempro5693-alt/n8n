"""Сборка по слоям: 1) сцена Nano Banana (без шара и текста) → 2) оригинальный шар + свет → 3) передний план
→ 4) текст (Rubik) → 5) оригинальные логотипы. Каждый слой сохраняется отдельно."""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import kit as K
import premium as P
from texts import CARDS

OUT = K.ROOT + "v3-layered/"
W, H = 1200, 1600


def cover(img, w, h):
    s = max(w / img.width, h / img.height); im = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h)).convert("RGBA")


def grade(im, tint, amt, gain):
    """Подогнать цвет объекта под свет сцены (лёгкий тон + яркость), форма и иконка не меняются."""
    import numpy as np
    a = np.asarray(im).astype(np.float32); rgb = a[..., :3] * gain
    rgb = rgb * (1 - amt) + np.array(tint) * amt * (rgb / 255)
    out = np.dstack([np.clip(rgb, 0, 255), a[..., 3:]]).astype("uint8"); return Image.fromarray(out, "RGBA")


def calm(c, y0, y1, a1, col=(22, 14, 58)):
    """Спокойная зона под текст: мягкое затемнение снизу (контраст ≥ 4.5:1)."""
    import numpy as np
    arr = np.zeros((H, W), np.float32); ys = np.arange(H)
    arr[:] = (np.clip((ys - y0) / (y1 - y0), 0, 1) ** 1.3 * a1)[:, None]
    lay = Image.new("RGBA", c.size, col + (0,)); lay.putalpha(Image.fromarray((arr * 255).astype("uint8"))); c.alpha_composite(lay)


def k1_v(plate="pl-care-V"):
    cd = next(c for c in CARDS if c["id"] == "care")
    layers = {}
    c = cover(Image.open(K.IMG + plate + ".png"), W, H); layers["1_сцена"] = c.copy()
    calm(c, 620, 940, 0.9)
    fx, fy, bh = 600, 370, 680
    top = fy - bh / 2 + 10
    P.glow(c, fx, fy + 60, 300, (255, 210, 235), 0.22)
    b = P.lit_object(K.single("el-bauble-care"), rim_side=(1, -0.4), rim_op=0.8, bounce_op=0.24)
    b = grade(b, (255, 226, 238), 0.10, 0.95)
    P.ribbon(c, fx, 0, top + bh * 0.03)
    K.shadow(c, b, fx, top, h=bh, anchor="top", off=(0, 30), blur=40, op=0.35, col=(10, 5, 30))
    K.place(c, b, fx, top, h=bh, anchor="top")
    P.sparkle(c, fx - 130, top + bh * 0.4, 44, 0.9)
    layers["2_шар_и_свет"] = c.copy()
    P.fg_petals(c, 3, 11, [(-20, 560, 150, 720), (1070, 120, 1220, 320)], blur=(5, 8), size=(60, 90), op=(0.45, 0.7), tint=(255, 180, 222))
    layers["3_передний_план"] = c.copy()
    P.type_block(c, "К1 слои", 0, None, "С Новым годом!", cd["texts"][0], "Команда LifeScan", head_size=100, body_size=52, sign_size=44) if False else None
    # блок текста прижат к низу над логотипами
    tmp = c.copy(); yend = P.type_block(tmp, "probe", 0, None, "С Новым годом!", cd["texts"][0], "Команда LifeScan", head_size=96, body_size=50, sign_size=42)
    P.REPORT.clear()
    P.type_block(c, "К1 слои", 1430 - yend, None, "С Новым годом!", cd["texts"][0], "Команда LifeScan", head_size=96, body_size=50, sign_size=42)
    layers["4_текст"] = c.copy()
    import series as S; S.logos(c, 600, 1515)
    layers["5_логотипы"] = c.copy()
    return c, layers


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    c, layers = k1_v()
    c.convert("RGB").save(OUT + "K1_care_V.png")
    for k, v in layers.items(): v.convert("RGB").save(OUT + f"K1_layer_{k}.jpg", quality=90)
    print("\n".join(P.REPORT))
