"""Шар К1 с логотипом OneTouch® вместо значка-сердца (правка клиента 14.12.2026).
Берём тот же белый шар (el-bauble-care), стираем значок, наносим настоящий логотип OneTouch
с изгибом по сфере и светотенью шара. Логотип не генерируется — это оригинальный файл из refs/.
Результат — RGBA (на зелёный хромакей класть нельзя: логотип зелёный)."""
import os, sys
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import kit as K

_cache = {}


def sphere(a):
    """Центр и радиус сферы по альфе: самая широкая строка ниже шапочки."""
    m = a > 128; rows = m.sum(1); y = int(np.argmax(rows)); xs = np.nonzero(m[y])[0]
    cx = (xs[0] + xs[-1]) / 2; r = (xs[-1] - xs[0]) / 2
    bottom = np.nonzero(m[:, int(cx)])[0][-1]
    return cx, bottom - r, r


def onetouch_bauble(logo_w=0.86):
    if "b" in _cache: return _cache["b"]
    src = K.single("el-bauble-care"); arr = np.asarray(src).astype(np.float32)
    rgb, a = arr[..., :3], arr[..., 3]
    cx, cy, R = sphere(a)
    H, W = a.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    inside = (xx - cx) ** 2 + (yy - cy) ** 2 < (R * 0.97) ** 2
    # значок — всё цветное (фиолетовое/розовое) внутри белой сферы
    mx, mn = rgb.max(2), rgb.min(2); sat = (mx - mn) / np.maximum(mx, 1)
    icon = inside & (sat > 0.08)
    icon = cv2.dilate(icon.astype(np.uint8), np.ones((9, 9), np.uint8), iterations=2).astype(bool) & inside
    # заливка: нормированная свёртка по чистой сфере — гладкая светотень без значка
    keep = (inside & ~icon).astype(np.float32)
    clean = rgb.copy()
    for s in (12, 25, 60, 120, 200):
        num = cv2.GaussianBlur(clean * keep[..., None], (0, 0), s); den = cv2.GaussianBlur(keep, (0, 0), s)[..., None]
        fill = num / np.maximum(den, 1e-4)
        hole = icon & (den[..., 0] > 0.02)
        clean[hole] = fill[hole]; keep = np.maximum(keep, hole.astype(np.float32))
        icon = icon & ~hole
    soft = cv2.GaussianBlur((sat > 0.08).astype(np.float32) * inside, (0, 0), 6)[..., None]
    clean = rgb * (1 - np.clip(soft * 3, 0, 1)) + cv2.GaussianBlur(clean, (0, 0), 3) * np.clip(soft * 3, 0, 1)
    # логотип, изогнутый по сфере (развёртка по дуге)
    lg = Image.open(K.ROOT + "refs/logo_onetouch.png").convert("RGBA")
    Lw = 2 * R * logo_w; Lh = Lw * lg.height / lg.width
    lg = np.asarray(lg.resize((int(Lw * 2), int(Lh * 2)), Image.LANCZOS)).astype(np.float32)
    nx = np.clip((xx - cx) / R, -0.999, 0.999); ny = np.clip((yy - cy) / R, -0.999, 0.999)
    u = R * np.arcsin(nx)
    v = R * np.arcsin(ny)
    mapx = ((u + Lw / 2) * 2).astype(np.float32); mapy = ((v + Lh / 2) * 2).astype(np.float32)
    dec = cv2.remap(lg, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    da = dec[..., 3:4] / 255 * inside[..., None]
    lum = clean.mean(2, keepdims=True); shade = np.clip(lum / np.percentile(lum[inside], 70), 0.55, 1.05)
    ink = dec[..., :3] * shade
    out = clean * (1 - da) + ink * da
    # блик поверх логотипа: самые светлые зоны чистой сферы
    spec = np.clip((lum - 238) / 17, 0, 1) * inside[..., None]
    out = out * (1 - spec * 0.6) + 255 * spec * 0.6
    res = Image.fromarray(np.dstack([np.clip(out, 0, 255), a]).astype(np.uint8), "RGBA")
    _cache["b"] = res; return res


if __name__ == "__main__":
    b = onetouch_bauble(); out = "/tmp/onetouch_bauble.png" if len(sys.argv) < 2 else sys.argv[1]
    bg = Image.new("RGBA", b.size, (40, 20, 90, 255)); bg.alpha_composite(b); bg.convert("RGB").save(out); print(out, b.size)
