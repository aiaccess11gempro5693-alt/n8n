"""Тестовая перекомпоновка кадра 11 (мужчина с врачом) под крупные сноски — по тексту kadr11_pravki.md.

Запуск: python3 build_k11.py WORK OUT.png
WORK: v1_11.png (кадр раскадровки), w_e_07.png (чистый фон из ролика ~156 с, выровнен), psd_photo.png +
psd_photo_a.npy (фото из слоёв PSD), L_*.png (слои PSD «Кадр 11.psd»), Montserrat.ttf.
"""
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

W_, OUT = sys.argv[1], sys.argv[2]
H, WD = 1080, 1920
P = lambda n: f'{W_}/{n}'


def rgb(n):
    return np.asarray(Image.open(P(n)).convert('RGB')).astype(np.float32)


def rgba(n):
    return np.asarray(Image.open(P(n)).convert('RGBA')).astype(np.float32)


V = rgb('v1_11.png')
CB = rgb('w_e_07.png')
WHITE = np.array([255, 255, 255], np.float32)


def unmix(fr, cl, col):
    c = col[None, None]
    return np.clip(((fr - cl) * (c - cl)).sum(2) / (((c - cl) ** 2).sum(2) + 1e-3), 0, 1)


def inpaint(img, m, r=5):
    return cv2.inpaint(img.clip(0, 255).astype(np.uint8), (m > 0).astype(np.uint8) * 255, r,
                       cv2.INPAINT_TELEA).astype(np.float32)


def over(dst, src, a, x=0, y=0):
    h, w = a.shape
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(WD, x + w), min(H, y + h)
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]; aa = a[y0 - y:y1 - y, x0 - x:x1 - x, None]
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - aa) + s * aa


# ---- remove old footnotes (white text) from V and CB
for img, y0 in ((V, 1005), (CB, 955)):
    m = np.zeros((H, WD), np.uint8); m[y0:1072, 55:1760] = 1
    m &= (img.min(2) > 200).astype(np.uint8)
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    img[:] = inpaint(img, m, 4)
CB[1068:] = V[1068:]                                   # CB bottom border was extrapolated by the warp
# the left decorative line is already present in the early video frame: remove it from CB
bl = cv2.GaussianBlur(CB, (0, 0), 6)
lm = np.zeros((H, WD), np.uint8); lm[200:1000, 55:260] = 1
lm &= ((CB.sum(2) - bl.sum(2)) > 25).astype(np.uint8)
CB = inpaint(CB, cv2.dilate(lm, np.ones((7, 7), np.uint8)), 7)

# ---- PSD-layer alphas for columns + packs (same positions as in the video)
def layer_alpha(name, x, y):
    a = np.zeros((H, WD), np.float32); L = rgba(name)[..., 3] / 255
    h, w = L.shape; x0, y0 = max(0, x), max(0, y); x1, y1 = min(WD, x + w), min(H, y + h)
    a[y0:y1, x0:x1] = L[y0 - y:y1 - y, x0 - x:x1 - x]; return a


colA = np.maximum.reduce([layer_alpha('L_колонна_2.png', 741, 569), layer_alpha('L_колонна_1.png', 918, 770),
                          layer_alpha('L_упаковка_5мг.png', 768, 405), layer_alpha('L_упаковка_25мг.png', 951, 609)])
# ---- right decorative line with dots (white) next to the photo, and bullet-1 group
lineA = unmix(V, CB, WHITE); lineA[:, :728] = 0; lineA[:, 746:] = 0; lineA[:440] = 0; lineA[990:] = 0
lineA[colA > 0.05] = 0
bulA = np.maximum(unmix(V, CB, WHITE), unmix(V, CB, np.array([60, 80, 110], np.float32)))
bulA[:236] = 0; bulA[525:] = 0; bulA[:, :1020] = 0
bulA = np.maximum(bulA, cv2.morphologyEx(unmix(V, CB, WHITE) * (bulA > 0), cv2.MORPH_CLOSE,
                                         cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))))
bulA[bulA < 0.04] = 0


def recover(alpha):
    """element colour from V given alpha and background CB"""
    a = np.maximum(alpha, 1e-3)[..., None]
    return np.clip((V - (1 - a) * CB) / a, 0, 255)


# ---- photo: new box x 60..800, y 238..880, people at the same scale
PH_X0, PH_X1, PH_Y0, PH_Y1 = 60, 800, 238, 880
psd = cv2.cvtColor(cv2.imread(P('psd_photo.png')), cv2.COLOR_BGR2RGB).astype(np.float32)
psa = np.load(P('psd_photo_a.npy')).astype(np.float32)
Mshift = np.float32([[1, 0, 0], [0, 1, 9]])                       # AE offset measured by SIFT
psd = cv2.warpAffine(psd, Mshift, (WD, H)); psa = cv2.warpAffine(psa, Mshift, (WD, H))
# extend the room background to the right: stretch the last 60 columns of the room over 718..800
cab = rgba('L_фон_кабинет.png'); cA = np.zeros((H, WD), np.float32); cC = np.zeros((H, WD, 3), np.float32)
cA[247:247 + cab.shape[0], 60:718] = cab[..., 3] / 255; cC[247:247 + cab.shape[0], 60:718] = cab[..., :3]
cC[:, 712:806] = cv2.resize(cC[:, 640:712], (94, H)); cA[:, 712:806] = cv2.resize(cA[:, 640:712], (94, H))
room = CB * (1 - cA[..., None]) + cC * cA[..., None]
room[:, 690:812] = cv2.GaussianBlur(room, (0, 0), 7)[:, 690:812]   # soften the stretched wall
doc = rgba('L_врач_и_пациент.png'); dA = np.zeros((H, WD), np.float32); dC = np.zeros((H, WD, 3), np.float32)
dA[291:291 + doc.shape[0], 0:847] = doc[:, 152:, 3] / 255; dC[291:291 + doc.shape[0], 0:847] = doc[:, 152:, :3]
room = room * (1 - dA[..., None]) + dC * dA[..., None]
# colour match PSD render to the video look on the existing photo area
ov = np.zeros((H, WD), bool); ov[300:870, 80:700] = True
fit = room.copy()
for c in range(3):
    A_ = np.stack([room[..., c][ov], np.ones(ov.sum())], 1)
    k, *_ = np.linalg.lstsq(A_, V[..., c][ov], rcond=None)
    fit[..., c] = room[..., c] * k[0] + k[1]
photo = V.copy()
blend = np.clip((np.arange(WD) - 660) / 56, 0, 1)[None, :, None]  # V up to 660, PSD render from 716
photo = V * (1 - blend) + fit * blend
# photo alpha: as in the video (top fades into the sky), rounded bottom corners at the new height
pa = np.zeros((H, WD), np.float32); pa[PH_Y0:PH_Y1, PH_X0:PH_X1] = 1
rr = np.zeros((H, WD), np.uint8)
cv2.rectangle(rr, (PH_X0, PH_Y0), (PH_X1, PH_Y1 - 18), 255, -1)
cv2.rectangle(rr, (PH_X0 + 18, PH_Y0), (PH_X1 - 18, PH_Y1), 255, -1)
for cx in (PH_X0 + 18, PH_X1 - 18):
    cv2.circle(rr, (cx, PH_Y1 - 18), 18, 255, -1, cv2.LINE_AA)
pa *= cv2.GaussianBlur(rr.astype(np.float32) / 255, (0, 0), 0.7)

# ---- compose
OUTI = CB.copy()
OUTI[:215] = V[:215]                                               # title plate + logo capsule unchanged
colC = V.copy()
over(OUTI, np.roll(colC, 80, 1), np.roll(colA, 80, 1))             # columns + packs → x+80
ys = np.arange(H)[:, None].astype(np.float32)
strip = np.repeat(np.clip((ys - 872) / 34, 0, 1) * 0.58, WD, 1)
over(OUTI, np.zeros_like(OUTI) + np.array([58, 38, 26], np.float32), strip)   # footnote strip over the columns
over(OUTI, photo, pa)
# left decorative line: keep from V down to the new photo bottom
lA = unmix(V, CB, WHITE); lA[:, :70] = 0; lA[:, 240:] = 0; lA[:236] = 0; lA[PH_Y1 - 15:] = 0
lA[(np.arange(H)[:, None] > 260) & (np.arange(WD)[None, :] > 100)] = 0
over(OUTI, recover(lA), lA)
# right line + dots → x+80, cut at 865
rl = recover(lineA)
rlA = lineA.copy(); rlA[866:] = 0
over(OUTI, np.roll(rl, 80, 1), np.roll(rlA, 80, 1))
bA = recover(bulA)
over(OUTI, np.roll(bA, 60, 1), np.roll(bulA, 60, 1))

# ---- footnotes 18 px Montserrat Medium
FN = [('1', 'В соответствии с КР «Фибрилляция и трепетание предсердий» 2025 пациентам с ФП (за исключением пациентов '
            'с механическими протезами клапанов сердца или митральным стенозом умеренной/тяжелой степени), не получавшим '
            'ранее антикоагулянтную терапию, в качестве препаратов первой линии рекомендовано назначение апиксабана, или '
            'дабигатрана этексилата, или ривароксабана, или эдоксабана (при отсутствии противопоказаний к их назначению).'),
      ('2', 'Адаптировано из «Фибрилляция и трепетание предсердий. Клинические рекомендации 2025». Российский '
            'кардиологический журнал. 2025;30(11):66–68.'),
      ('3', 'Согласно ОХЛП препарата Апиксанта терапию препаратом по показанию фибрилляция предсердий следует принимать '
            'длительно при условии, что польза от профилактики инсульта и системной тромбоэмболии превышает риск кровотечения.'),
      ('', 'КР — клинические рекомендации; ФП — фибрилляция предсердий; ОХЛП — общая характеристика лекарственного препарата.')]
f18 = ImageFont.truetype(P('Montserrat.ttf'), 18); f18.set_variation_by_axes([500])
f11 = ImageFont.truetype(P('Montserrat.ttf'), 11); f11.set_variation_by_axes([500])
pil = Image.fromarray(OUTI.clip(0, 255).astype(np.uint8)); dr = ImageDraw.Draw(pil)
X0, XMAX, y = 76, 1853, 912
for num, t in FN:
    words, line = t.split(' '), ''
    lines = []
    for w in words:
        cand = (line + ' ' + w).strip()
        if dr.textlength(cand, font=f18) > XMAX - X0:
            lines.append(line); line = w
        else:
            line = cand
    lines.append(line)
    if num:
        dr.text((67, y + 1), num, font=f11, fill=(255, 255, 255))
    for ln in lines:
        dr.text((X0, y), ln, font=f18, fill=(255, 255, 255)); y += 22
pil.save(OUT)
print('footnotes end at y', y)
