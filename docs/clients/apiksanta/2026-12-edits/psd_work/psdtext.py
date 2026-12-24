"""Набор текста в PSD-слоях Апиксанты настоящими шрифтами (Neo Sans Pro, Montserrat, Gotham Narrow).

Параметры (шрифт, кегль, цвет, трекинг, масштаб по горизонтали/вертикали, интерлиньяж, выключка, рамка
текста, точка привязки) берутся из текстового слоя исходника. Новый текст рисуется растровым слоем рядом со
старым; старый текстовый слой скрывается, не удаляется. Файлы шрифтов в репозиторий не кладём: папка со
шрифтами — переменная окружения APX_FONTS.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTS = os.environ.get('APX_FONTS', '.')
FMAP = {'NeoSansPro-Bold': 'NeoSansPro-Bold.ttf', 'NeoSansPro-Medium': 'NeoSansPro-Medium.ttf',
        'NeoSansPro-Regular': 'NeoSansPro-Regular.ttf', 'Montserrat-Medium': 'Montserrat.ttf',
        'GothamNarrow-Black': 'GothamNarrow-Black.otf',
        'GothamNarrow-Medium': 'GothamProNarrow.ttf'}
_cache = {}
SS = 2          # supersampling


def font(name, px):
    key = (name, round(px * 8))
    if key not in _cache:
        f = ImageFont.truetype(os.path.join(FONTS, FMAP[name]), max(1, int(round(px))),
                               layout_engine=ImageFont.Layout.RAQM)
        if name.startswith('Montserrat'):
            f.set_variation_by_axes([500])
        _cache[key] = f
    return _cache[key]


def _txt(v):
    return v.value if hasattr(v, 'value') else str(v)


def layer_style(layer):
    ed = layer.engine_dict; fs = layer.resource_dict['FontSet']
    sc = float(layer.transform[0])
    base = dict(layer.resource_dict['StyleSheetSet'][0]['StyleSheetData'])
    runs = []
    for n, r in zip(ed['StyleRun']['RunLengthArray'], ed['StyleRun']['RunArray']):
        sd = dict(base); sd.update(dict(r['StyleSheet']['StyleSheetData']))
        size = float(sd.get('FontSize', 12))
        col = sd.get('FillColor', {}).get('Values', [1, 0, 0, 0])
        lead = size * 1.2 if sd.get('AutoLeading', True) else float(sd.get('Leading', size * 1.2))
        runs.append(dict(len=int(n), font=str(fs[int(sd.get('Font', 0))]['Name']).strip("'"),
                         size=size * sc, caps=int(sd.get('FontCaps', 0)), tracking=float(sd.get('Tracking', 0)),
                         hs=float(sd.get('HorizontalScale', 1)), vs=float(sd.get('VerticalScale', 1)),
                         leading=lead * sc, baseline_shift=float(sd.get('BaselineShift', 0)) * sc,
                         color=tuple(int(round(float(c) * 255)) for c in list(col)[1:4])))
    just = [int(p['ParagraphSheet']['Properties'].get('Justification', 0)) for p in ed['ParagraphRun']['RunArray']]
    sh = ed['Rendered']['Shapes']['Children'][0]
    box = None
    if int(sh['ShapeType']) == 1:
        bb = [float(v) for v in sh['Cookie']['Photoshop']['BoxBounds']]
        box = ((bb[2] - bb[0]) * sc, (bb[3] - bb[1]) * sc)
    return runs, just, (float(layer.transform[4]), float(layer.transform[5])), box


def text_runs(layer):
    """[(char, style)] for the layer's own text"""
    runs = layer_style(layer)[0]
    text = _txt(layer.engine_dict['Editor']['Text'])
    out, i = [], 0
    for r in runs:
        out += [(c, r) for c in text[i:i + r['len']]]; i += r['len']
    return out


def styled(text, style, **over):
    st = dict(style); st.update(over)
    return [(c, st) for c in text]


def _shape(st, c):
    return c.upper() if st.get('caps') == 2 else c


def _adv(chars):
    """x positions (final px) for a list of (char, style) on one line"""
    xs = [0.0]; prev = None
    for c, st in chars:
        c = _shape(st, c)
        if st.get('sup'):
            f = font(st['font'], st['size'] * 0.58 * st.get('vs', 1))
            w = f.getlength(c)
        else:
            f = font(st['font'], st['size'] * st.get('vs', 1))
            if prev is not None and prev[1] is st:
                w = f.getlength(prev[0] + c) - f.getlength(prev[0])
            else:
                w = f.getlength(c)
        w = w * st.get('hs', 1) / st.get('vs', 1) + st.get('tracking', 0) / 1000 * st['size']
        xs.append(xs[-1] + w); prev = (c, st)
    return xs


def wrap(chars, maxw):
    """split [(char, style)] into lines at '\\r' and, if maxw, at word boundaries"""
    paras, cur = [], []
    for c, st in chars:
        if c in '\r\n\x03':
            paras.append(cur); cur = []
        else:
            cur.append((c, st))
    paras.append(cur)
    while paras and not paras[-1]:
        paras.pop()
    if not maxw:
        return paras
    lines = []
    for p in paras:
        line, words, w = [], [], []
        for item in p:
            w.append(item)
            if item[0] == ' ':
                words.append(w); w = []
        if w:
            words.append(w)
        # a word longer than the line (e.g. a long URL) is broken by characters
        split = []
        for wd in words:
            while _adv(wd)[-1] > maxw:
                k = 1
                while k < len(wd) and _adv(wd[:k + 1])[-1] <= maxw:
                    k += 1
                split.append(wd[:k]); wd = wd[k:]
            split.append(wd)
        words = split
        for wd in words:
            cand = line + wd
            core = cand[:]
            while core and core[-1][0] == ' ':
                core = core[:-1]
            if line and _adv(core)[-1] > maxw + 0.5:
                lines.append(line); line = list(wd)
            else:
                line = cand
        lines.append(line)
    return lines


# единый цвет текста на плашках по всей презентации: в исходниках дизайнер использовал два близких оттенка
# для одной и той же роли (80,110,145) и (65,90,118) — приводим к одному
BODY = (65, 90, 118)
_BODY_VARIANTS = [(80, 110, 145)]


def unify(c):
    c = tuple(c)
    return BODY if any(max(abs(a - b) for a, b in zip(c, v)) <= 3 for v in _BODY_VARIANTS) else c


def render(lines, just, anchor, canvas=(1920, 1080), leading=None):
    """lines: list of [(char, style)]; anchor = (x, baseline of first line). Returns RGBA full canvas."""
    W, H = canvas
    img = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    x0, y = anchor
    last = None
    for li, line in enumerate(lines):
        while line and line[-1][0] == ' ':
            line = line[:-1]
        if li > 0:   # Photoshop: a line's leading is the distance from the previous baseline to this one
            y += leading if leading else max(st['leading'] for _, st in (line or last or lines[0]))
        if line:
            xs = _adv(line); width = xs[-1]
            lx = x0 if just == 0 else (x0 - width if just == 1 else x0 - width / 2)
            for (c, st), xx in zip(line, xs[:-1]):
                c = _shape(st, c)
                hs, vs = st.get('hs', 1), st.get('vs', 1)
                sz = st['size'] * (0.58 if st.get('sup') else 1) * vs
                f = font(st['font'], sz * SS)
                yy = y - (st['size'] * 0.33 if st.get('sup') else 0) - st.get('baseline_shift', 0)
                if abs(hs / vs - 1) < 1e-3:
                    d.text(((lx + xx) * SS, yy * SS), c, font=f, fill=unify(st['color']) + (255,), anchor='ls')
                else:   # horizontal scale: draw glyph on its own tile and squeeze it
                    gw = int(f.getlength(c)) + 8 * SS; gh = int(sz * SS * 2)
                    tile = Image.new('RGBA', (gw, gh), (0, 0, 0, 0))
                    ImageDraw.Draw(tile).text((4 * SS, int(gh * 0.75)), c, font=f, fill=unify(st['color']) + (255,), anchor='ls')
                    tile = tile.resize((max(1, int(gw * hs / vs)), gh), Image.LANCZOS)
                    img.alpha_composite(tile, (int((lx + xx) * SS - 4 * SS * hs / vs), int(yy * SS - int(gh * 0.75))))
            last = line
    return img.resize((W, H), Image.LANCZOS)


def layout(layer, chars=None):
    """lines + justification + anchor for a layer (with its own text or with new chars)"""
    runs, just, (tx, ty), box = layer_style(layer)
    chars = chars if chars is not None else text_runs(layer)
    lines = wrap(chars, box[0] if box else None)
    if box:
        x = tx + (0 if just[0] == 0 else (box[0] if just[0] == 1 else box[0] / 2))
        first = lines[0][0][1] if lines and lines[0] else runs[0]
        y = ty + first['size'] * first.get('vs', 1) * 0.80
    else:
        x, y = tx, ty
    return lines, just[0], (x, y)


def fit_shift(layer, lines, just, anchor, search=(24, 40)):
    """integer (dx, dy) that best matches our rendering of the ORIGINAL text to the layer's raster;
    returns ((dx, dy), relative error)"""
    o = np.asarray(layer.topil().convert('RGBA'))[..., 3].astype(np.float32)
    l, t = layer.left, layer.top
    img = np.asarray(render(lines, just, anchor))[..., 3].astype(np.float32)
    best = None
    for dy in range(-search[1], search[1] + 1):
        for dx in range(-search[0], search[0] + 1):
            yy, xx = t - dy, l - dx
            if yy < 0 or xx < 0:
                continue
            b = img[yy:yy + o.shape[0], xx:xx + o.shape[1]]
            if b.shape != o.shape:
                continue
            e = np.abs(b - o).mean()
            if best is None or e < best[0]:
                best = (e, dx, dy)
    return (best[1], best[2]), best[0] / max(1.0, o.mean())
