"""Сноски (Montserrat Medium, как в исходниках) и логотип с капсулой — общие для всех слайдов."""
from PIL import Image
from psd_tools import PSDImage
from psdtext import layer_style, styled, render, wrap
from psdedit import SRC, find, add_layer, capsule_img

SCALE = 1.25          # правка №3: «все сноски крупнее» — +25 % к кеглю исходника
LAST_BASELINE = 1058  # низ блока сносок остаётся на месте, блок растёт вверх
X0, XMAX = 67, 1853


_std = None


def std_style():
    """единый стиль сносок всего ролика: сноска слайда 5 (Montserrat Medium) × SCALE"""
    global _std
    if _std is None:
        d = find(PSDImage.open(SRC + 'Кадр 5 Layers/Кадр 5.psd'), 'дисклеймер')
        st = dict(layer_style(d)[0][0])
        st['size'] *= SCALE; st['leading'] *= SCALE; st['caps'] = 0; st['color'] = (255, 255, 255)
        _std = st
    return dict(_std)


def layout_items(items, st, xmax=None):
    lines = []
    for num, text in items:
        if num.isdigit():
            chars = styled(num, st, sup=True) + styled(' ', st) + styled(text, st)
        else:
            chars = styled(num + text, st)
        lines += wrap(chars, (xmax or XMAX) - X0)
    return lines


def replace(psd, items, name='сноски', layer_name='дисклеймер', color=None, scale=None, last_baseline=LAST_BASELINE,
            top_limit=None, xmax=None):
    """items: [(marker, text)]; digit markers are superscripts, '*'/'**' stay inline.
    Style = единый стиль сносок; if top_limit is given and the block does not fit, the size is reduced to fit."""
    st = std_style()
    if scale:
        st['size'] *= scale / SCALE; st['leading'] *= scale / SCALE
    while top_limit is not None:
        n = len(layout_items(items, st, xmax))
        if last_baseline - st['leading'] * (n - 1) - st['size'] * 0.75 >= top_limit or st['size'] < 9:
            break
        st['size'] *= 0.97; st['leading'] *= 0.97
    try:
        d = find(psd, layer_name)
    except KeyError:
        d = None
    if color:
        st['color'] = color
    lines = layout_items(items, st, xmax)
    first = last_baseline - st['leading'] * (len(lines) - 1)
    img = render(lines, 0, (X0, first))
    add_layer(psd, img, name, above=d)
    if d is not None:
        d.visible = False
    print(f'  сноски: кегль {st["size"]:.1f}px, строк {len(lines)}, верх блока {first - st["size"] * 0.75:.0f}')
    return first


_logo = None


def logo_layer_img():
    global _logo
    if _logo is None:
        p = PSDImage.open(SRC + 'Кадр 1 Layers/Кадр 1.psd')
        l = find(p, 'лого')
        _logo = (l.composite(), l.bbox, l)
    return _logo


def add_logo_with_capsule(psd, logo_name='лого'):
    """capsule under the existing logo layer, or logo + capsule on top if the PSD has no logo"""
    try:
        logo = find(psd, logo_name)
        add_layer(psd, capsule_img(logo), 'капсула под логотип (правка 1-й волны)', below=logo)
    except KeyError:
        im, bb, l = logo_layer_img()
        cap = capsule_img(l)
        full = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); full.paste(im, (bb[0], bb[1]), im)
        add_layer(psd, cap, 'капсула под логотип (правка 1-й волны)')
        add_layer(psd, full, 'лого (в PSD не было, добавлено как в ролике)')
