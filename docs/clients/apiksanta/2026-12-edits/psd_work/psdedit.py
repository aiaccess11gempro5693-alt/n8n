"""Общие операции с PSD: добавить растровый слой, скрыть слой, капсула под логотип, сохранить + превью."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

SRC = '/home/user/n8n/scratch/apiksanta/full5/extracted/апиксанта full5 folder/(Footage)/исходники/'


def find(psd, name, kind=None):
    for l in psd.descendants():
        if l.name == name and (kind is None or l.kind == kind):
            return l
    raise KeyError(name)


def add_layer(psd, img, name, above=None, below=None):
    """img: full-canvas RGBA PIL image; cropped to its content and inserted above/below a given layer"""
    bb = img.getbbox()
    if bb is None:
        return None
    crop = img.crop(bb)
    lay = PixelLayer.frompil(crop, psd, 'layer', bb[1], bb[0])
    lay.name = name          # unicode name (Cyrillic) goes to the 'luni' block
    ref = above or below
    parent = ref.parent if ref is not None else psd
    if ref is None:
        parent.append(lay)
    else:
        idx = list(parent).index(ref)
        parent.insert(idx + 1 if above is not None else idx, lay)
    return lay


def capsule_img(logo_layer, canvas=(1920, 1080)):
    """white rounded capsule with a soft shadow behind the teva logo (first-wave edit)"""
    l, t, r, b = logo_layer.bbox
    bx0, by0, bx1, by1 = l - 26, t - 14, r + 26, b + 14
    rad = (by1 - by0) // 2
    F = Image.new('RGBA', canvas, (0, 0, 0, 0))
    sh = Image.new('RGBA', canvas, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((bx0, by0 + 4, bx1, by1 + 4), radius=rad, fill=(20, 40, 60, 60))
    F = Image.alpha_composite(F, sh.filter(ImageFilter.GaussianBlur(8)))
    cap = Image.new('RGBA', canvas, (0, 0, 0, 0))
    ImageDraw.Draw(cap).rounded_rectangle((bx0, by0, bx1, by1), radius=rad, fill=(255, 255, 255, 255))
    return Image.alpha_composite(F, cap)


def save(psd, path_psd, path_png):
    psd.save(path_psd)
    chk = PSDImage.open(path_psd)
    chk.composite().convert('RGB').save(path_png)
    return len(list(chk.descendants()))


def raster_copy(psd, layer, name, dx=0, dy=0, scale=None, origin=None, fade=None):
    """растровая копия слоя/группы (как она видна сейчас), сдвинутая и/или уменьшенная; оригинал скрывается.
    scale — относительно origin=(x, y) (по умолчанию — центр верхнего края слоя)."""
    im = layer.composite().convert('RGBA'); l, t, r, b = layer.bbox
    x, y = l, t
    if scale and scale != 1:
        ox, oy = origin or ((l + r) / 2, t)
        im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
        x, y = ox + (l - ox) * scale, oy + (t - oy) * scale
    full = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
    full.paste(im, (round(x + dx), round(y + dy)), im)
    if fade:   # (y0, y1): плавно растворить слой книзу между y0 и y1
        a = np.asarray(full).astype(np.float32)
        ramp = np.clip((fade[1] - np.arange(full.height)) / (fade[1] - fade[0]), 0, 1)[:, None]
        a[..., 3] *= ramp
        full = Image.fromarray(a.astype(np.uint8), 'RGBA')
    lay = add_layer(psd, full, name, above=layer)
    layer.visible = False
    return lay
