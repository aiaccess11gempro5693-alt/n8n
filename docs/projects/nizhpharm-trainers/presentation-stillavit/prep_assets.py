"""assets/ для Стиллавита: свои картинки st-*, флаконы из макетов Ирины, наставник и фон из презентации Левомеколя."""
import glob, os, shutil
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../../..'))
OUT = os.path.join(HERE, 'assets'); os.makedirs(OUT, exist_ok=True)
LA = os.path.join(HERE, '../presentation/assets')
for n in ['nz-mentor-a.jpg', 'nz-mentor-a-think.jpg', 'nz-mentor-a-praise.jpg', 'nz-mentor-b.jpg', 'nz-mentor-c.jpg', 'nz-scene-counter.jpg']:
    shutil.copy(os.path.join(LA, n), OUT)
def sq(im, box):
    x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; r = max(x1 - x0, y1 - y0) / 2
    return im.crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r)))
for f in glob.glob(os.path.join(ROOT, 'scratch/img/st-*.png')):
    n = os.path.basename(f)[:-4]; im = Image.open(f).convert('RGB'); a = np.asarray(im).astype(int)
    if n.startswith('st-ic-'):
        m = (a[:, :, 2] > a[:, :, 0] + 50) & (a.sum(2) < 600)
        ys, xs = np.where(m)
        sq(im, (xs.min(), ys.min(), xs.max(), ys.max())).resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, n + '.png'))
    elif n.startswith('st-med-'):
        W, H = im.size; r = 0.30 * W
        im.crop((int(W / 2 - r), int(H * 0.52 - r), int(W / 2 + r), int(H * 0.52 + r))).resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, n + '.png'))
    else:
        im.thumbnail((820, 820)); im.save(os.path.join(OUT, n + '.jpg'), quality=84)
for n in ['pack-st', 'pack-int']:
    im = Image.open(os.path.join(HERE, 'refs', n + '.png')).convert('RGB'); im = im.crop((3, 3, im.width - 3, im.height - 3))
    im = im.resize((im.width * 3, im.height * 3), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
    im.save(os.path.join(OUT, n + '.png'))
print(len(os.listdir(OUT)), 'assets')
