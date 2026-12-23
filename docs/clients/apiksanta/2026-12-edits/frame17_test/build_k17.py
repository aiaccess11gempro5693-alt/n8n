"""Тестовая правка кадра 17 (вторая волна правок, 23.12.2026).

База: кадр 17 раскадровки v1 (совпадает с роликом ~237.4 с). Чистый фон правой колонки берётся из
кадров самого ролика до появления плашек (выровнены ECC), тексты Neo Sans собираются из «родных»
растров текстовых слоёв PSD и из самого кадра; сноски — Montserrat Medium (родной шрифт сносок).

Запуск: python3 build_k17.py WORK OUT.png
WORK должна содержать: k17_v1.png, w_pre_001.png, w_early_024.png, lay/*.png (растры текстовых слоёв PSD),
pharm.png (слой «фармацевт» из PSD), Montserrat.ttf.
"""
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

W_ = sys.argv[1]
OUT = sys.argv[2]
H, Wd = 1080, 1920


def rd(p):
    return np.asarray(Image.open(f'{W_}/{p}').convert('RGB')).astype(np.float32)


V = rd('k17_v1.png')
PRE = rd('w_pre_001.png')
EAR = rd('w_early_024.png')

WHITE = np.array([255, 255, 255], np.float32)
C_TITLE = np.array([8, 48, 70], np.float32)
C_SUB = np.array([57, 69, 69], np.float32)
C_B = np.array([85, 105, 125], np.float32)
C_B_LOW = np.array([92, 105, 120], np.float32)
C_CONCL = np.array([88, 104, 121], np.float32)


def unmix(fr, cl, col):
    c = col[None, None]
    num = ((fr - cl) * (c - cl)).sum(2)
    den = ((c - cl) ** 2).sum(2) + 1e-3
    return np.clip(num / den, 0, 1)


def inpaint(img, mask, r=5):
    u8 = img.clip(0, 255).astype(np.uint8)
    return cv2.inpaint(u8, (mask > 0).astype(np.uint8) * 255, r, cv2.INPAINT_TELEA).astype(np.float32)


def paste(img, alpha, color, x, y):
    h, w = alpha.shape
    x, y = int(round(x)), int(round(y))
    reg = img[y:y + h, x:x + w]
    a = alpha[:reg.shape[0], :reg.shape[1], None]
    img[y:y + h, x:x + w] = reg * (1 - a) + color[None, None] * a


# ------------------------------------------------------------------ clean under-layer CB for right column
CB = V.copy()
CB[315:, 915:] = EAR[315:, 915:]
CB[160:315, 915:] = PRE[160:315, 915:]
CB[315:470, 975:1075] = PRE[315:470, 975:1075]          # stub of bullet-1 plate in EAR
# small global colour offset between video frames and storyboard frame, measured on bare bg
bare = np.zeros((H, Wd), bool); bare[640:652, 1110:1880] = True; bare[478:484, 1110:1880] = True
off = (V[bare] - CB[bare]).mean(0)
CB[160:, 915:] += off

# ------------------------------------------------------------------ alpha of right-column elements in V
aw = unmix(V, CB, WHITE)
an = np.maximum(unmix(V, CB, C_SUB), unmix(V, CB, C_B))
a0 = np.maximum(aw, an)
a0[a0 < 0.06] = 0
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
A = np.maximum(a0, cv2.morphologyEx(aw, cv2.MORPH_CLOSE, k))
A[:214] = 0
A[:, :915] = 0
A[470:780, :1050] = 0                # packs / columns are not right-column elements
A = np.clip(A, 0, 1)
U = V * (1 - (A[..., None] > 0.03)) + CB * (A[..., None] > 0.03)     # under-layer without right elements


# ------------------------------------------------------------------ glyph helpers
def lay_alpha(name):
    return np.asarray(Image.open(f'{W_}/lay/{name}.png').convert('RGBA'))[..., 3].astype(np.float32) / 255


def bands(a, thr=0.12, join=3):
    rows = np.where(a.max(1) > thr)[0]; b = []
    for y in rows:
        if b and y <= b[-1][1] + join:
            b[-1][1] = y
        else:
            b.append([y, y])
    return b


def segs(a, thr=0.12):
    cols = a.max(0) > thr; s = []; x = 0
    while x < len(cols):
        if cols[x]:
            x0 = x
            while x < len(cols) and cols[x]:
                x += 1
            s.append([x0, x])
        else:
            x += 1
    return s


def words(a, gap):
    """split a single-line alpha into word crops (x0,x1) by gaps >= gap"""
    s = segs(a); w = [list(s[0])]
    for x0, x1 in s[1:]:
        if x0 - w[-1][1] >= gap:
            w.append([x0, x1])
        else:
            w[-1][1] = x1
    return w


def letters(a, n):
    """split a word crop into n letters; merges smallest gaps or splits widest segment at weakest column"""
    s = segs(a)
    while len(s) > n:
        g = [s[i + 1][0] - s[i][1] for i in range(len(s) - 1)]
        i = int(np.argmin(g)); s[i] = [s[i][0], s[i + 1][1]]; del s[i + 1]
    while len(s) < n:
        i = int(np.argmax([b - a_ for a_, b in s])); x0, x1 = s[i]
        prof = a[:, x0:x1].sum(0); m = x0 + 3 + int(np.argmin(prof[3:-3]))
        s[i:i + 1] = [[x0, m], [m, x1]]
    return s


class Line:
    """assemble a line from alpha pieces sharing a common baseline"""
    def __init__(self, h):
        self.pieces = []; self.h = h; self.x = 0

    def add(self, alpha, base, gap=0, dy=0):
        # base = baseline row inside alpha (bottom of caps)
        self.x += gap
        self.pieces.append((alpha, self.x, base, dy)); self.x += alpha.shape[1]
        return self

    def render(self, top_pad=10):
        Wt = self.x + 2
        maxb = max(b for _, _, b, _ in self.pieces)
        Ht = maxb + max(p.shape[0] - b for p, _, b, _ in self.pieces) + 2
        out = np.zeros((Ht, Wt), np.float32)
        for p, x, b, dy in self.pieces:
            y = maxb - b + dy
            out[y:y + p.shape[0], x:x + p.shape[1]] = np.maximum(out[y:y + p.shape[0], x:x + p.shape[1]], p)
        return out, maxb


def crop_line(a, band):
    return a[band[0]:band[1] + 1]


def scale(a, f):
    h, w = a.shape
    return cv2.resize(a, (max(1, round(w * f)), max(1, round(h * f))), interpolation=cv2.INTER_AREA)


def cap_base(a):
    """baseline (bottom of cap letters) of a line crop: row where most columns end"""
    prof = (a > 0.5).sum(1)
    rows = np.where(prof > prof.max() * 0.25)[0]
    return int(rows.max())


# ------------------------------------------------------------------ 1. TITLE
S = V.copy()
# 1a remove '?' from title line 1 (inpaint on the plate)
t28 = lay_alpha('k17_28')
tw = words(t28, 12)
q_x0 = 66 + tw[-1][0] + letters(t28[:, tw[-1][0]:tw[-1][1]], 11)[-1][0]
m = np.zeros((H, Wd), np.uint8); m[76:130, q_x0 - 2:q_x0 + 30] = 1
m &= (S.sum(2) < 600).astype(np.uint8)
m = cv2.dilate(m, np.ones((5, 5), np.uint8))
S = inpaint(S, m, 6)
QM = t28[:, tw[-1][0]:tw[-1][1]]
QM = QM[:, letters(QM, 11)[-1][0]:]                     # the '?' glyph

# 1b sky under the plate (for plate-alpha estimation), from PRE with the plate inpainted
sky = PRE.copy()
pm = np.zeros((H, Wd), np.uint8); pm[36:165] = 1
sky = inpaint(sky, pm, 25)
sky = cv2.GaussianBlur(sky, (0, 0), 6)
# 1c stretch plate: dst rows 40..212
plate_a = unmix(S, sky, WHITE)
under = U.copy()                                       # what is below the plate at dst rows
under[:158] = sky[:158]
under[158:214, 915:] = CB[158:214, 915:]
NEW = S.copy()


def rowmap_title(yd):
    if yd < 140:
        return yd
    if yd < 197:
        return 140 + (yd - 140) * 5 / 57
    return 145 + (yd - 197) * 15 / 15


for yd in range(140, 214):
    ys = rowmap_title(yd)
    y0 = int(np.floor(ys)); f = ys - y0
    src = S[y0] * (1 - f) + S[min(y0 + 1, H - 1)] * f
    sk = sky[y0] * (1 - f) + sky[min(y0 + 1, H - 1)] * f
    a = plate_a[y0] * (1 - f) + plate_a[min(y0 + 1, H - 1)] * f
    NEW[yd] = src + (1 - a[:, None]) * (under[yd] - sk)
# 1d pharmacist's head stays in front of the taller plate
ph = np.asarray(Image.open(f'{W_}/pharm.png').convert('RGBA'))[..., 3].astype(np.float32) / 255
pa = np.zeros((H, Wd), np.float32); pa[176:176 + ph.shape[0], 65:65 + ph.shape[1]] = ph
pa[:150] = 0; pa[230:] = 0
NEW = NEW * (1 - pa[..., None]) + V * pa[..., None]

# 1e title line 2: «С РЕЦЕПТОМ НА АПИКСАБАН?» (bold, 50px) from PSD text rasters
k11 = lay_alpha('k11_23'); b11 = bands(k11)
l11b = crop_line(k11, b11[1])                          # «ПРЕДСЕРДИЙ У ПАЦИЕНТОВ»
w11 = words(l11b, 12)
PRED = l11b[:, w11[0][0]:w11[0][1]]; PAC = l11b[:, w11[2][0]:w11[2][1]]
Lp = letters(PRED, 10); Lc = letters(PAC, 9)
k15 = lay_alpha('k15_31'); b15 = bands(k15)
l15 = crop_line(k15, b15[0]); w15 = words(l15, 12)      # «ВАЖНО ЗАПОМНИТЬ, ЧТО ...»
ZAP = l15[:, w15[1][0]:w15[1][1]]; Lz = letters(ZAP, 9)  # ЗАПОМНИТЬ,
k19 = lay_alpha('k19_39'); b19 = bands(k19)
l19 = crop_line(k19, b19[1]); w19 = words(l19, 12)      # «НА МНН АПИКСАБАН»
t28l = crop_line(t28, bands(t28)[0]); w28 = words(t28l, 12)
SKZ = t28l[:, w28[3][0]:w28[3][1]]; Ls = letters(SKZ, 7)


def cut(img, lst, i, j=None):
    j = i if j is None else j
    return img[:, lst[i][0]:lst[j][1]]


GAP = int(np.median([Lc[i + 1][0] - Lc[i][1] for i in range(len(Lc) - 1)]))
SP = w19[1][0] - w19[0][1]                              # word space in this style
bp = cap_base(l11b); b19b = cap_base(l19); b28 = cap_base(t28l)
L2 = Line(60)
L2.add(cut(t28l[:, w28[3][0]:], Ls, 0), b28)                         # С
L2.add(cut(PRED, Lp, 1, 2), bp, SP)                                  # РЕ
L2.add(cut(PAC, Lc, 2), bp, GAP)                                     # Ц
L2.add(cut(PAC, Lc, 4), bp, GAP)                                     # Е
L2.add(cut(PAC, Lc, 0), bp, GAP)                                     # П
L2.add(cut(PAC, Lc, 6, 7), bp, GAP)                                  # ТО
L2.add(cut(ZAP, Lz, 4), cap_base(l15), GAP)                          # М
L2.add(l19[:, w19[0][0]:w19[0][1]], b19b, SP)                        # НА
L2.add(l19[:, w19[2][0]:w19[2][1]], b19b, SP)                        # АПИКСАБАН
L2.add(QM[bands(t28)[0][0]:], b28 - 0, GAP)                          # ?
la2, base2 = L2.render()
line1_base = 81 + b28                                                # baseline of title line 1 on frame
paste(NEW, la2, C_TITLE, 66, line1_base + 60 - base2)

# ------------------------------------------------------------------ 2. right column: new texts in source space
S2 = NEW.copy()

# 2a bullet 2: «ВОЗМОЖНЫМИ НЕЖЕЛАТЕЛЬНЫМИ / РЕАКЦИЯМИ и правилами приема»
plate = S2.copy()
tm = np.zeros((H, Wd), np.uint8); tm[518:600, 1195:1720] = 1
tm &= (S2.sum(2) < 640).astype(np.uint8)
tm = cv2.dilate(tm, np.ones((3, 3), np.uint8))
plate_clean = inpaint(S2, tm, 4)
ta = np.maximum(unmix(S2, plate_clean, C_B), unmix(S2, plate_clean, C_B_LOW))
ta[tm == 0] = 0
B2 = ta[515:600, 1195:1720]
bb = bands(B2, 0.15)
r1 = B2[bb[0][0]:bb[0][1] + 1]; r2 = B2[bb[1][0]:bb[1][1] + 1]
# «И» caps bold from bullet 1 «ИНФОРМАЦИЕЙ»: same plate technique
tm1 = np.zeros((H, Wd), np.uint8); tm1[360:400, 1130:1600] = 1
tm1 &= (S2.sum(2) < 640).astype(np.uint8); tm1 = cv2.dilate(tm1, np.ones((3, 3), np.uint8))
pc1 = inpaint(S2, tm1, 4); ta1 = unmix(S2, pc1, C_B); ta1[tm1 == 0] = 0
B1 = ta1[358:402, 1130:1600]; b1b = bands(B1, 0.15)[0]; r0 = B1[b1b[0]:b1b[1] + 1]
w0 = words(r0, 9)                                     # С | КЛЮЧЕВОЙ | ИНФОРМАЦИЕЙ
INF = r0[:, w0[2][0]:w0[2][1]]; Li = letters(INF, 11)
I_cap = cut(INF, Li, 0)
g1 = int(np.median([Li[i + 1][0] - Li[i][1] for i in range(len(Li) - 1)]))
ww1 = words(r1, 9); ww2 = words(r2, 7)
c1b = cap_base(r1); c2b = cap_base(r2[:, ww2[0][0]:ww2[0][1]])
LB1 = Line(40)
LB1.add(r1[:, ww1[0][0]:ww1[0][1]], c1b).add(I_cap, cap_base(r0), g1)
LB1.add(r1[:, ww1[1][0]:ww1[1][1]], c1b, ww1[1][0] - ww1[0][1]).add(I_cap, cap_base(r0), g1)
# line 2 words: РЕАКЦИЯМ | и | правилам | приема
i_low = r2[:, ww2[1][0]:ww2[1][1]]
sp2 = ww2[1][0] - ww2[0][1]
gl = 2
LB2 = Line(40)
LB2.add(r2[:, ww2[0][0]:ww2[0][1]], c2b).add(I_cap, cap_base(r0), g1)
LB2.add(i_low, c2b, sp2)
LB2.add(r2[:, ww2[2][0]:ww2[2][1]], c2b, sp2).add(i_low, c2b, gl)
LB2.add(r2[:, ww2[3][0]:ww2[3][1]], c2b, sp2)
S2 = plate_clean.copy()
x_b = 1195 + segs(r1)[0][0]
y1_base = 515 + bb[0][0] + c1b; y2_base = 515 + bb[1][0] + c2b
la, b_ = LB1.render(); paste(S2, la, C_B, x_b, y1_base - b_)
la, b_ = LB2.render(); paste(S2, la, C_B, x_b, y2_base - b_)

# 2b superscript digits («1,2» at the end of frame-11 bullet, NeoSans Medium 30px)
k11s = lay_alpha('k11_18'); bs = bands(k11s)
l11s = crop_line(k11s, bs[1]); ss = segs(l11s)
D1 = l11s[:, ss[-3][0]:ss[-3][1]]; D2 = l11s[:, ss[-1][0]:ss[-1][1]]
D1 = D1[bands(D1)[0][0]:bands(D1)[0][1] + 1]; D2 = D2[bands(D2)[0][0]:bands(D2)[0][1] + 1]

# conclusion: «…ТЕРАПИЮ²» — find right end of the last line
cz = S2[925:960, 1180:1500].sum(2) < 560
cols = np.where(cz.any(0))[0]; rows = np.where(cz.any(1))[0]
paste(S2, D2, C_CONCL, 1180 + cols.max() + 3, 925 + rows.min() - 2)

# ------------------------------------------------------------------ 3. right column re-layout (row remap with alpha correction)
segments = [   # (dst_y0, src_y0, n)
    (222, 176, 12),          # subheading top line
    (390, 298, 12),          # subheading bottom line
    (406, 326, 10), (416, 346, 106), (522, 456, 10),                  # bullet 1 (326..466 minus 18 rows)
    (536, 484, 10), (546, 504, 96), (642, 610, 12),                   # bullet 2 (484..622 minus 18)
    (660, 650, 16), (676, 677, 52), (728, 741, 20),                   # card block (650..761 minus 21)
    (760, 778, 220),                                                  # conclusion plate
]
OUTI = S2.copy()
OUTI[214:1000, 915:] = U[214:1000, 915:]
for d0, s0, n in segments:
    for i in range(n):
        yd, ys = d0 + i, s0 + i
        if yd >= 1000:
            break
        a = A[ys, 915:, None]
        OUTI[yd, 915:] = OUTI[yd, 915:] * (A[ys, 915:, None] <= 0.03) + \
            (S2[ys, 915:] + (1 - a) * (U[yd, 915:] - U[ys, 915:])) * (A[ys, 915:, None] > 0.03)
# feathered blend at x=915 boundary is unnecessary: A==0 left of the plates

# 3b subheading: 3 lines, Medium/Bold 34px
k26 = lay_alpha('k17_26'); b26 = bands(k26)
s1 = crop_line(k26, b26[0]); s2 = crop_line(k26, b26[1])
s1 = s1[:, segs(s1)[0][0]:segs(s1)[-1][1]]; s2 = s2[:, segs(s2)[0][0]:segs(s2)[-1][1]]
base_s1 = cap_base(s1); base_s2 = cap_base(s2)
sw2 = words(s2, 9)
NAH = s2[:, sw2[0][0]:sw2[0][1]]; Ln = letters(NAH, 9)
gs = int(np.median([Ln[i + 1][0] - Ln[i][1] for i in range(len(Ln) - 1)]))
sps = sw2[1][0] - sw2[0][1]
k3t = lay_alpha('k3_79'); l3 = crop_line(k3t, bands(k3t)[0]); w3 = words(l3, 12)
APX = scale(l3[:, w3[0][0]:w3[0][1]], 34 / 50)            # АПИКСАНТА (bold)
PACb = scale(PAC, 34 / 50); Lcb = letters(PACb, 9)
# «КАРТОЧКА-ПАМЯТКА» bold from the frame itself (card heading, AE-rendered ~30px)
ca = unmix(V, CB, C_SUB); ca[:680] = 0; ca[730:] = 0; ca[:, :1150] = 0; ca[:, 1760:] = 0
CARD = ca[684:726, 1150:1760]; cw = words(CARD[bands(CARD, 0.15)[0][0]:bands(CARD, 0.15)[0][1] + 1], 10)
cardl = CARD[bands(CARD, 0.15)[0][0]:bands(CARD, 0.15)[0][1] + 1]
KP = scale(cardl[:, cw[0][0]:cw[0][1]], 34 / 30.2)
LS1 = Line(48); LS1.add(s1, base_s1).add(APX, cap_base(scale(l3, 34 / 50)), sps)
LS2 = Line(48); LS2.add(s2, base_s2).add(D1, base_s2 + 3, 3)
LS3 = Line(48)
LS3.add(cut(NAH, Ln, 5), base_s2)                                       # И
LS3.add(KP, cap_base(KP), sps)                                          # КАРТОЧКА-ПАМЯТКА
LS3.add(cut(PACb, Lcb, 0, 6), cap_base(PACb), sps)                      # ПАЦИЕНТ
LS3.add(cut(PACb, Lcb, 1), cap_base(PACb), max(1, round(GAP * 0.68)))   # А
cx = (1112 + 1672) / 2
for k_, L in enumerate([LS1, LS2, LS3]):
    la, b_ = L.render()
    paste(OUTI, la, C_SUB, cx - la.shape[1] / 2, 246 + base_s1 + 48 * k_ - b_)

# ------------------------------------------------------------------ 4. footnotes: bigger, new text
fm = np.zeros((H, Wd), np.uint8); fm[1008:1070, 55:1420] = 1
fm &= (OUTI.sum(2) > 560).astype(np.uint8)
fm = cv2.dilate(fm, np.ones((5, 5), np.uint8))
OUTI = inpaint(OUTI, fm, 5)
font = ImageFont.truetype(f'{W_}/Montserrat.ttf', 17); font.set_variation_by_axes([500])
fsup = ImageFont.truetype(f'{W_}/Montserrat.ttf', 11); fsup.set_variation_by_axes([500])
FN = [('1', 'Листок-вкладыш: содержит сведения о показаниях, противопоказаниях, способе приема, '
              'возможных нежелательных реакциях и хранении.'),
      ('2', 'Согласно тексту карточки-памятки Апиксанты, ее рекомендуется всегда иметь при себе; она содержит '
              'данные о дозе, показании и предупреждает других врачей о приеме апиксабана.')]
pil = Image.fromarray(OUTI.clip(0, 255).astype(np.uint8))
dr = ImageDraw.Draw(pil)
for i, (n, t) in enumerate(FN):
    y = 1019 + i * 22
    dr.text((67, y - 1), n, font=fsup, fill=(255, 255, 255))
    dr.text((76, y), t, font=font, fill=(255, 255, 255))
OUTI = np.asarray(pil).astype(np.float32)

# ------------------------------------------------------------------ 5. leaflet header in the pharmacist's hand
LX0, LY0, LX1, LY1 = 150, 626, 285, 683
reg = OUTI[LY0:LY1, LX0:LX1]
paper = cv2.medianBlur(reg.clip(0, 255).astype(np.uint8), 15).astype(np.float32)
dm = ((paper.sum(2) - reg.sum(2)) > 60).astype(np.uint8)
dm = cv2.dilate(dm, np.ones((3, 3), np.uint8))
# estimate text slant from the old header strokes
ys_, xs_ = np.where(dm[:24] > 0)
ang = np.degrees(np.arctan(np.polyfit(xs_, ys_, 1)[0])) if len(xs_) > 50 else -6
clean = cv2.inpaint(reg.clip(0, 255).astype(np.uint8), dm * 255, 3, cv2.INPAINT_TELEA).astype(np.float32)
OUTI[LY0:LY1, LX0:LX1] = clean
SC = 4
TX0, TY0, TX1, TY1 = 112, 618, 322, 688
cw_, ch_ = (TX1 - TX0) * SC, (TY1 - TY0) * SC
canvas = Image.new('L', (cw_, ch_), 0)
d2 = ImageDraw.Draw(canvas)
fb = ImageFont.truetype(f'{W_}/Montserrat.ttf', 30); fb.set_variation_by_axes([700])
fr = ImageFont.truetype(f'{W_}/Montserrat.ttf', 19); fr.set_variation_by_axes([500])
lines = [('Листок-вкладыш –', fb), ('информация для пациента', fb),
         ('Апиксанта, 2,5 мг, таблетки, покрытые пленочной оболочкой', fr),
         ('Апиксанта, 5 мг, таблетки, покрытые пленочной оболочкой', fr),
         ('Действующее вещество: апиксабан', fr)]
ang = 4.0                      # paper/text slant measured by eye on the original header (rises to the right)
maxw = 560                     # usable paper width at this height, in canvas px
y = 46
for t, f in lines:
    fs_ = f.size
    while d2.textlength(t, font=f) > maxw:
        fs_ -= 1; f = ImageFont.truetype(f'{W_}/Montserrat.ttf', fs_); f.set_variation_by_axes([500])
    w = d2.textlength(t, font=f)
    d2.text(((cw_ - w) / 2 + 30, y), t, font=f, fill=255)
    y += 38 if fs_ >= 30 else 25
canvas = canvas.rotate(ang, resample=Image.BICUBIC, center=(cw_ / 2, ch_ / 2))
ta_ = np.asarray(canvas.resize((TX1 - TX0, TY1 - TY0), Image.LANCZOS)).astype(np.float32) / 255
ta_ = cv2.GaussianBlur(ta_, (0, 0), 0.35)
ink = np.array([45, 40, 50], np.float32)
r_ = OUTI[TY0:TY1, TX0:TX1]
OUTI[TY0:TY1, TX0:TX1] = r_ * (1 - ta_[..., None] * 0.9) + ink * ta_[..., None] * 0.9

Image.fromarray(OUTI.clip(0, 255).astype(np.uint8)).save(OUT)
print('ok, leaflet angle', round(ang, 2), 'colour offset', off.round(1))
