"""Сноски (Montserrat Medium, как в исходниках) и логотип с капсулой — общие для всех слайдов."""
from PIL import Image
from psd_tools import PSDImage
from psdtext import layer_style, styled, render, wrap
from psdedit import SRC, find, add_layer, capsule_img

SCALE = 1.25          # правка №3: «все сноски крупнее» — +25 % к кеглю исходника
LAST_BASELINE = 1058  # низ блока сносок остаётся на месте, блок растёт вверх
X0, XMAX = 67, 1853


def replace(psd, items, name='сноски', layer_name='дисклеймер', color=None, scale=SCALE, last_baseline=LAST_BASELINE):
    """items: [(marker, text)]; digit markers are superscripts like in the source, '*'/'**' stay inline"""
    d = find(psd, layer_name)
    st = dict(layer_style(d)[0][0])
    lead0 = st['leading']
    st['size'] *= scale; st['leading'] = lead0 * scale; st['caps'] = 0
    if color:
        st['color'] = color
    lines = []
    for num, text in items:
        if num.isdigit():
            chars = styled(num, st, sup=True) + styled(' ', st) + styled(text, st)
        else:
            chars = styled(num + text, st)
        lines += wrap(chars, XMAX - X0)
    first = last_baseline - st['leading'] * (len(lines) - 1)
    img = render(lines, 0, (X0, first))
    add_layer(psd, img, name, above=d)
    d.visible = False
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
