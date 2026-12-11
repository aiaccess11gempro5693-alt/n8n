"""PNG-слайды (.render/) -> PDF + кликабельные галочки и поля комментариев (reportlab AcroForm)."""
import glob, json, os, io
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color
from reportlab.lib.utils import ImageReader
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(D, '.render')
W, H = 1200, 675; K = 0.75
out = os.path.join(D, 'Левомеколь_тренажёры_предложение.pdf')
fields = json.load(open(os.path.join(R, 'fields.json')))
c = canvas.Canvas(out, pagesize=(W, H)); c.setTitle('Левомеколь — тренажёры для первого стола. Предложение')
green = Color(0.122, 0.541, 0.247); clear = Color(1, 1, 1, alpha=0)
for i, f in enumerate(sorted(glob.glob(os.path.join(R, 's*.png')))):
    im = Image.open(f).convert('RGB'); buf = io.BytesIO(); im.save(buf, 'JPEG', quality=86, optimize=True); buf.seek(0)
    c.drawImage(ImageReader(buf), 0, 0, W, H)
    for fl in [x for x in fields if x['page'] == i]:
        x = fl['x'] * K; w = fl['w'] * K; h = fl['h'] * K; y = H - fl['y'] * K - h
        if fl['type'] == 'cb':
            c.acroForm.checkbox(name=fl['name'], tooltip=fl['label'][:80], x=x, y=y, size=w, buttonStyle='check',
                                borderColor=green, fillColor=Color(1, 1, 1), textColor=green, borderWidth=1.6, forceBorder=True, checked=False)
        else:
            c.acroForm.textfield(name=fl['name'], tooltip='Комментарий', x=x, y=y - 2, width=w, height=h + 4, fontSize=11,
                                 borderWidth=0, fillColor=Color(1, 1, 1), textColor=Color(0.06, 0.23, 0.15), forceBorder=False)
    c.showPage()
c.save(); print(out, os.path.getsize(out) // 1024, 'KB')
