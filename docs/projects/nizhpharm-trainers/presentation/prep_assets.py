"""Готовит assets/ для build_deck.py: подрезка иконок/кругов, упаковки из макетов Ирины."""
import glob, os
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..'))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
SRC = os.path.join(ROOT, 'docs/projects/nizhpharm-trainers/source/irina-mockups/levomekol')
os.makedirs(OUT, exist_ok=True)

def sq_crop(im, box, margin=0.0):
    x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; r = max(x1 - x0, y1 - y0) / 2 * (1 + margin)
    return im.crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r)))

for f in glob.glob(os.path.join(ROOT, 'scratch/img/nz-*.png')):
    n = os.path.basename(f)[:-4]; im = Image.open(f).convert('RGB'); a = np.asarray(im).astype(int)
    if n == 'nz-ic-chat':
        im = im.crop((int(im.width * 0.5), 0, im.width, im.height))
        a = np.asarray(im).astype(int)
    if n.startswith('nz-ic-'):
        m = (a[:, :, 1] > a[:, :, 0] + 50) & (a[:, :, 1] > a[:, :, 2] + 30) & (a[:, :, 1] < 200)
        ys, xs = np.where(m)
        im = sq_crop(im, (xs.min(), ys.min(), xs.max(), ys.max()), 0.0).resize((256, 256), Image.LANCZOS)
        im.save(os.path.join(OUT, n + '.png'))
    elif n.startswith('nz-med-'):
        W, H = im.size; r = 0.30 * W
        im.crop((int(W / 2 - r), int(H * 0.56 - r), int(W / 2 + r), int(H * 0.56 + r))).resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, n + '.png'))
    else:
        im.thumbnail((820, 820)); im.save(os.path.join(OUT, n + '.jpg'), quality=84)

for src, n in [('image2.png', 'pack40'), ('image3.png', 'pack10'), ('image4.png', 'pk_cream'), ('image5.png', 'pk_oint'), ('image6.png', 'pk_plus')]:
    Image.open(os.path.join(SRC, src)).save(os.path.join(OUT, n + '.png'))
c = Image.open(os.path.join(SRC, 'image1.png')).convert('RGB')
for n, cx in [('bact', 247), ('tissue', 642), ('macro', 1027)]:
    cy, r = 205, 100
    c.crop((cx - r, cy - r, cx + r, cy + r)).resize((400, 400), Image.LANCZOS).save(os.path.join(OUT, n + '.png'))
print(len(os.listdir(OUT)), 'assets')
