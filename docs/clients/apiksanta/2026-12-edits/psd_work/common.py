"""Общие правки, повторяющиеся на нескольких слайдах."""
from psdtext import layout, render, text_runs, styled
from psdedit import find, add_layer


def retype(psd, layer, chars, name, dx=0, dy=0):
    lines, j, (x, y) = layout(layer, chars)
    lay = add_layer(psd, render(lines, j, (x + dx, y + dy)), name, above=layer)
    layer.visible = False
    return lay


def caption(psd, group_name, line2, name, sup=''):
    """подпись упаковки: «АПИКСАНТА» (Gotham Narrow Black) + вторая строка (Gotham Pro Narrow Medium), как в ролике"""
    g = find(psd, group_name, 'group')
    t = [l for l in g if l.kind == 'type'][0]
    ch = text_runs(t)
    s1 = ch[0][1]; s2 = dict(ch[-2][1]); s2['caps'] = 0
    chars = styled('Апиксанта', s1) + styled('\r', s1) + styled(line2, s2) + (styled(sup, s2) if sup else [])
    return retype(psd, t, chars, name)


FONTS = {'B': 'NeoSansPro-Bold', 'M': 'NeoSansPro-Medium', 'R': 'NeoSansPro-Regular'}


def spans_to_chars(layer, spans):
    """spans: строка вида [(текст, 'B'|'M'|'R', флаги)], флаги: 'C' — заглавными, 'S' — надстрочный.
    Кегль/цвет/интерлиньяж берутся из текстового слоя исходника."""
    from psdtext import layer_style
    runs = layer_style(layer)[0]
    by_font = {r['font']: r for r in runs}
    base = runs[0]
    out = []
    for text, w, flags in spans:
        st = dict(by_font.get(FONTS[w], base)); st['font'] = FONTS[w]
        st['caps'] = 2 if 'C' in flags else 0
        out += styled(text, st, sup='S' in flags)
    return out


def restyle(psd, layer, spans, name, dx=0, dy=0):
    return retype(psd, layer, spans_to_chars(layer, spans), name, dx, dy)


def scroll_asterisk(psd, above, name='«*» после «НОВАЯ ГЛАВА» на свитке'):
    """звёздочка сноски после «ГЛАВА» на свитке: цвет гравировки букв, светлый контур — читается поверх ветки"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    from psdedit import add_layer
    SS = 4
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 40 * SS)
    big = Image.new('RGBA', (1920 * SS // 4, 1080 * SS // 4), (0, 0, 0, 0))
    t = Image.new('L', (80 * SS, 80 * SS), 0)
    ImageDraw.Draw(t).text((10 * SS, 0), '*', font=f, fill=255)
    halo = t.filter(ImageFilter.MaxFilter(2 * 2 * SS + 1)).filter(ImageFilter.GaussianBlur(SS))
    star = Image.new('RGBA', t.size, (0, 0, 0, 0))
    star.paste(Image.new('RGBA', t.size, (248, 236, 205, 170)), mask=halo)
    star.paste(Image.new('RGBA', t.size, (96, 58, 12, 255)), mask=t)
    star = star.resize((80, 80), Image.LANCZOS)
    full = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
    full.paste(star, (774, 284), star)
    return add_layer(psd, full, name, above=above)
