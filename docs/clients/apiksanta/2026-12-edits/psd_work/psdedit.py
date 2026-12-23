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
