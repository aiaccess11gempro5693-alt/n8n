"""Точечная правка фрагмента картинки (убрать предмет и т. п.) через модель редактирования изображений (CometAPI).
Ключ подставляет прокси окружения; в коде — заглушка."""
import base64, io, json, urllib.request
from PIL import Image

URL = 'https://api.cometapi.com/v1beta/models/{m}:generateContent'


def _part(img):
    b = io.BytesIO(); img.convert('RGB').save(b, 'PNG')
    return {'inline_data': {'mime_type': 'image/png', 'data': base64.b64encode(b.getvalue()).decode()}}


def edit(img, prompt, model='gemini-2.5-flash-image', refs=()):
    """refs — дополнительные картинки-образцы (идут после основной)"""
    body = {'contents': [{'parts': [{'text': prompt}, _part(img)] + [_part(r) for r in refs]}],
            'generationConfig': {'responseModalities': ['IMAGE']}}
    r = urllib.request.Request(URL.format(m=model), data=json.dumps(body).encode(),
                               headers={'Content-Type': 'application/json', 'Authorization': 'Bearer proxy-injected'})
    d = json.load(urllib.request.urlopen(r, timeout=300))
    for p in d['candidates'][0]['content']['parts']:
        if 'inlineData' in p or 'inline_data' in p:
            data = (p.get('inlineData') or p.get('inline_data'))['data']
            return Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB')
    raise RuntimeError('no image in response: ' + json.dumps(d)[:500])
