"""Сборка презентации-предложения «Левомеколь: тренажёры» (HTML -> PDF с чек-листом).
Запуск: python3 build_deck.py  (из этой папки). Картинки — assets/ (готовит prep_assets.py)."""
import os

A = 'assets/'
def im(n):
    for ext in ('.png', '.jpg'):
        if os.path.exists(A + n + ext): return A + n + ext
    raise FileNotFoundError(n)

WAVES = '''<svg class="waves" viewBox="0 0 1600 250" preserveAspectRatio="none">
<path d="M0 165 C300 85 600 245 900 165 S1400 55 1600 115 L1600 250 L0 250Z" fill="#bfe3a0" opacity=".55"/>
<path d="M0 195 C350 135 650 255 1000 185 S1450 115 1600 165 L1600 250 L0 250Z" fill="#8fcf6f" opacity=".5"/>
<path d="M0 220 C400 180 700 257 1100 210 S1500 185 1600 205 L1600 250 L0 250Z" fill="#3fa356" opacity=".6"/>
<path d="M0 145 C320 65 620 225 920 145 S1420 35 1600 95" fill="none" stroke="#fff" stroke-width="5" opacity=".85"/></svg>'''
LEGAL = '<div class="legal"><b>RUS-XXXXXX</b>Информация для медицинских и фармацевтических сотрудников</div>'
HDL = '<div class="hdl">' + '<i></i>' * 6 + '</div>'

SLIDES = []
def slide(inner, sec='', plain=False):
    SLIDES.append((inner, sec, plain))

def screen(inner, x, y, s, extra=''):
    return f'<div class="scr" style="left:{x}px;top:{y}px;transform:scale({s});{extra}">{inner}</div>'

def chrome(title, sub='', right='', legal=True):
    t = f'<div class="st">{title}' + (f'<small>{sub}</small>' if sub else '') + '</div>'
    return '<div class="slogo"><i></i>NIZHPHARM</div>' + t + right + WAVES + (LEGAL if legal else '')

def prog(n, tot=3):
    return '<div class="prog">' + ''.join('<u class="on"></u>' if i < n else '<u></u>' for i in range(tot)) + '</div>'

def hud(*items):
    return '<div class="hud">' + ''.join(f'<div>{i}</div>' for i in items) + '</div>'

def mentor(img='nz-mentor-a', name='Анна, провизор-наставник', role='Ваш наставник', x=44, y=200):
    return (f'<div class="mentor" style="left:{x}px;top:{y}px"><div class="ph"><img src="{im(img)}"></div>'
            f'<div class="nm">{name}<em>{role}</em></div></div>')

def lvl(n, tot=4):
    return '<span class="lvl">' + ''.join(f'<i class="{"on" if i < n else ""}"></i>' for i in range(tot)) + '</span>'

# ---------------------------------------------------------------- SCREENS
def scr_quiz_facts():
    st = [
        ('В составе — хлорамфеникол, метилурацил и макрогол', 'nz-ic-target', True),
        ('Тройное действие: антибактериальное, противовоспалительное, ранозаживляющее', 'nz-ic-shield', True),
        ('После пореза антисептика всегда достаточно', 'nz-ic-question', False),
        ('Во влажной среде рана заживает быстрее, чем под коркой', 'nz-ic-drop', False),
        ('Подходит только взрослым', 'nz-ic-family', False),
        ('Достаточно одной перевязки в день', 'nz-ic-once', False),
    ]
    h = ''
    for i, (t, ic, sel) in enumerate(st):
        x = 380 + (i % 2) * 580; y = 185 + (i // 2) * 150
        h += (f'<div class="stmt{" sel" if sel else ""}" style="left:{x}px;top:{y}px"><img class="ib" src="{im(ic)}">'
              f'<span style="flex:1">{t}</span><span class="tick">{"✓" if sel else ""}</span></div>')
    h += mentor('nz-mentor-a-think', role='подсказывает')
    h += '<div class="bubble up" style="left:44px;top:540px;width:300px">Отметьте всё, что правда. Осторожно: среди утверждений есть ловушки!</div>'
    h += '<div style="position:absolute;left:880px;top:650px;z-index:6"><span class="btn" style="font-size:22px;padding:15px 40px">Проверить</span></div>'
    return chrome('Факт или ловушка?', 'Выберите все верные утверждения о Левомеколе', hud('<span class="coin"></span> 2 / 4')) + h

def scr_live_shelf():
    h = '<div class="pod" style="left:520px;top:560px;width:560px;height:120px"></div>'
    h += f'<img class="pack" src="{im("pack40")}" style="left:520px;top:400px;width:560px">'
    spots = [('nz-ic-medal', '№1 по знанию покупателей', 300, 200, True), ('nz-ic-target', '3 компонента', 1180, 200, True),
             ('nz-ic-shield', 'Тройное действие', 1230, 400, False), ('nz-ic-drop', 'Гидрофильная основа', 250, 420, False),
             ('nz-ic-backpack', '10 г и 40 г', 1180, 600, False)]
    for ic, t, x, y, d in spots:
        h += f'<div class="hs{" done" if d else ""}" style="left:{x}px;top:{y}px"><img src="{im(ic)}"><span>{t}</span></div>'
    h += ('<div class="callout" style="left:760px;top:170px;width:400px"><h4>3 компонента</h4>'
          '<p><b>Хлорамфеникол</b> — антибиотик широкого спектра<br><b>Метилурацил</b> — стимулятор репарации тканей<br>'
          '<b>Макрогол</b> — гидрофильная основа</p></div>')
    h += mentor('nz-mentor-a', x=40, y=560).replace('width:270px', '') .replace('class="mentor"', 'class="mentor" ')
    return chrome('Левомеколь — лидер категории', 'Нажимайте на кружки вокруг упаковки и открывайте аргументы', hud('Открыто 2 из 5')) + h

def scr_lab(state='start'):
    zones = [('bact', 'Антибактериальное действие'), ('tissue', 'Восстановление тканей'), ('macro', 'Гидрофильная основа')]
    h = '<div class="labbox" style="left:370px;top:175px;width:1170px;height:440px"><div class="labcap">Модель раны под увеличением</div></div>'
    for i, (img, fn) in enumerate(zones):
        cls = ''; slot = '+ перетащите сюда'; mark = ''
        if state == 'choice': cls = 'hot' if i == 0 else 'dim'; slot = 'отпустите здесь' if i == 0 else slot
        if state in ('ok', 'err') and i == 0:
            cls = 'ok'; slot = f'<div class="card okc" style="height:56px;min-width:250px;font-size:20px">Хлорамфеникол</div>'
            mark = '<div class="mark y" style="right:42px;top:-6px">✓</div>'
        elif state in ('ok', 'err'): cls = 'dim'
        if state == 'err' and i == 2:
            cls = 'bad'; slot = '<div class="card badc" style="height:56px;min-width:250px;font-size:20px">Метилурацил</div>'
            mark = '<div class="mark n" style="right:42px;top:-6px">!</div>'
        sl = 'style="border:0;background:none"' if slot.startswith('<div') and state != 'err' or (state == 'err' and i == 0) else ''
        h += (f'<div class="zone {cls}" style="left:{410 + i * 380}px;top:233px">{mark}<div class="c"><img src="{im(img)}"></div>'
              f'<div class="fn">{fn}</div><div class="slot" {sl}>{slot}</div></div>')
    names = ['Метилурацил', 'Макрогол', 'Хлорамфеникол']
    ghost = {'choice': ['Хлорамфеникол'], 'ok': ['Хлорамфеникол'], 'err': ['Хлорамфеникол', 'Метилурацил']}.get(state, [])
    h += '<div class="cards" style="left:370px;width:1170px;top:648px">' + ''.join(
        f'<div class="card{" ghost" if n in ghost else ""}">{HDL}{n}</div>' for n in names) + '</div>'
    h += mentor('nz-mentor-a' if state != 'err' else 'nz-mentor-a-think')
    if state == 'start':
        h += '<div class="bubble up" style="left:40px;top:540px;width:300px">Коллега, вспомним состав! За что отвечает каждый компонент мази?</div>'
    if state == 'choice':
        h += f'<div class="card drag" style="left:470px;top:500px">{HDL}Хлорамфеникол</div>'
        h += '<div class="bubble up" style="left:40px;top:540px;width:300px">Какой компонент борется с бактериями в ране?</div>'
    if state == 'ok':
        h += ('<div class="shade"></div><div class="pop okp" style="left:820px;top:230px"><h3><i>✓</i>Верно!</h3>'
              '<p><b>Хлорамфеникол</b> — антибиотик широкого спектра действия: подавляет бактерии в инфицированной ране.</p>'
              '<p class="small" style="margin-top:10px">На модели раны бактерии бледнеют и исчезают</p><span class="btn" style="margin-top:14px">Дальше</span></div>')
    if state == 'err':
        h += ('<div class="shade"></div><div class="pop badp" style="left:420px;top:230px"><h3><i>!</i>Почти, но нет</h3>'
              '<p><b>Метилурацил</b> — не основа мази. Он стимулирует <b>восстановление тканей</b>.</p>'
              '<span class="btn o" style="margin-top:16px">Попробовать ещё раз</span></div>'
              '<div class="bubble up" style="left:40px;top:540px;width:300px;z-index:13">Подсказка: основа — то, в чём «растворены» активные компоненты.</div>')
    p = {'start': 0, 'choice': 0, 'ok': 1, 'err': 1}[state]
    return chrome('Соберите формулу Левомеколя', 'Перетащите каждый компонент к его функции на модели раны', prog(p)) + h

def scr_lab_final():
    h = '<div style="position:absolute;left:370px;top:178px;width:1170px;display:flex;gap:26px;justify-content:center;z-index:3">'
    for img, n, f in [('bact', 'Хлорамфеникол', 'антибактериальный компонент'), ('tissue', 'Метилурацил', 'стимуляция репарации тканей'), ('macro', 'Макрогол', 'гидрофильная основа')]:
        h += (f'<div style="width:360px;background:#fff;border-radius:24px;padding:18px;display:flex;gap:16px;align-items:center;box-shadow:0 10px 24px #0f5b2e1c">'
              f'<img src="{im(img)}" class="circ" style="width:92px;height:92px"><div><b style="font-size:21px;color:#0f5b2e">{n}</b><br><span class="small">{f}</span></div></div>')
    h += '</div><div class="pod" style="left:150px;top:640px;width:620px;height:130px"></div>'
    h += f'<img class="pack" src="{im("pack40")}" style="left:150px;top:470px;width:620px">'
    h += '<div style="position:absolute;left:880px;top:335px;width:660px;z-index:3"><div style="font-size:30px;font-weight:800;color:#0f5b2e;margin-bottom:14px">ТРОЙНОЕ ДЕЙСТВИЕ</div>'
    for ic, t in [('nz-ic-shield', 'Антибактериальное'), ('nz-ic-flame', 'Противовоспалительное'), ('nz-ic-heal', 'Ранозаживляющее')]:
        h += f'<div style="display:flex;align-items:center;gap:16px;background:linear-gradient(90deg,#d7efc4,#ffffff00);border-radius:40px;padding:6px;margin-bottom:8px;font-size:22px;font-weight:700;color:#0f5b2e"><img src="{im(ic)}" style="width:56px;height:56px;border-radius:50%">{t}</div>'
    h += ('<div style="margin-top:14px;background:#fff;border-left:8px solid #1f8a3f;border-radius:16px;padding:14px 20px;font-size:18px;line-height:1.4;box-shadow:0 8px 20px #0f5b2e18">'
          '<b style="color:#0f5b2e">Роль макрогола:</b> гидрофильная основа создаёт влажную среду и помогает активным компонентам глубже проникать в рану¹</div>'
          '<span class="btn" style="margin-top:18px">Завершить</span></div>')
    return chrome('Формула собрана!', 'Все компоненты на своих местах · с первой попытки: 2 из 3', prog(3)) + h

def scr_wound():
    h = '<div class="labbox" style="left:60px;top:175px;width:860px;height:470px"><div class="labcap">Рана под увеличением</div></div>'
    h += f'<img class="circ" src="{im("nz-med-crust")}" style="position:absolute;left:110px;top:240px;width:330px;height:330px;z-index:3">'
    h += f'<img class="circ" src="{im("nz-med-moist")}" style="position:absolute;left:540px;top:240px;width:330px;height:330px;z-index:3;box-shadow:0 0 0 5px #1f8a3f,0 0 40px 8px #4fb35a88">'
    h += '<div class="lbl" style="left:175px;top:590px">Под сухой коркой</div><div class="lbl" style="left:570px;top:590px;background:#1f8a3f;color:#fff">С гидрофильной основой</div>'
    h += '<div style="position:absolute;left:150px;top:196px;z-index:4">' + ''.join(f'<span class="chip s{" g" if i == 3 else ""}">{t}</span>' for i, t in enumerate(['Бактерии', 'Воспаление', 'Восстановление', 'Основа'])) + '</div>'
    h += '<div style="position:absolute;left:960px;top:180px;width:580px;z-index:4"><div class="qtag">Этап 2 · Макрогол</div><div style="font-size:24px;font-weight:800;color:#0f5b2e;margin-bottom:14px">Отметьте преимущества гидрофильной основы</div>'
    for t, s in [('Заживление быстрее во влажной среде', 'y'), ('Более деликатное заживление, меньше следов', 'y'),
                 ('Рану нужно как следует подсушить', ''), ('Активные компоненты проникают глубже', 'y'), ('Повязку меняют каждые 2 часа', '')]:
        c = {'y': 'border-color:#1f8a3f;background:#f0faea', 'n': 'border-color:#e8892b;background:#fff6ec'}.get(s, '')
        mk = {'y': '<b style="color:#1f8a3f;margin-left:auto">✓</b>', 'n': '<b style="color:#c96a14;margin-left:auto">ловушка</b>'}.get(s, '')
        h += f'<div style="display:flex;align-items:center;gap:12px;background:#fff;border:3px solid #fff;border-radius:16px;padding:13px 16px;margin-bottom:10px;font-size:19px;font-weight:600;box-shadow:0 6px 14px #0f5b2e14;{c}"><span class="cb" style="width:24px;height:24px;{"background:#1f8a3f" if s=="y" else ""}"></span>{t}{mk}</div>'
    h += '</div>'
    return chrome('Лаборатория+: сила основы', 'Переключайте слои на модели и найдите преимущества', prog(2)) + h

def scr_shelf():
    h = '<div class="buyer" style="left:60px;top:170px;width:360px;height:600px"><img src="' + im('nz-buyer-gardener') + '"></div>'
    h += '<div class="bubble buyer lf" style="left:450px;top:190px;width:420px">«Порезался на даче, ранка покраснела и воспалилась. Что посоветуете?»</div>'
    h += f'<div class="shelf" style="left:450px;top:330px;width:1090px;height:440px"><img src="{im("nz-scene-shelf")}"></div>'
    for n, x, y, w, cls in [('pack40', 520, 380, 400, 'hl'), ('pack10', 980, 395, 380, ''), ('pk_cream', 500, 610, 300, 'off'), ('pk_oint', 840, 610, 300, ''), ('pk_plus', 1180, 610, 300, '')]:
        h += f'<img class="pk {cls}" src="{im(n)}" style="left:{x}px;top:{y}px;width:{w}px">'
    h += '<div class="mark y" style="left:880px;top:352px">✓</div>'
    h += '<div style="position:absolute;left:930px;top:190px;width:600px;z-index:5;font-size:22px;font-weight:800;color:#0f5b2e">Выберите упаковку, которую предложите покупателю</div>'
    return chrome('Ситуация 2 из 5', '', hud('<span class="coin"></span> 1')) + h

def scr_size():
    h = '<div class="buyer" style="left:60px;top:170px;width:400px;height:500px"><img src="' + im('nz-buyer-traveler') + '"></div>'
    h += '<div class="bubble buyer lf" style="left:490px;top:180px;width:560px">«Едем в поход на неделю. Хочу взять мазь в аптечку на всякий случай»</div>'
    h += '<div class="pod" style="left:560px;top:560px;width:420px;height:100px"></div><div class="pod" style="left:1060px;top:560px;width:420px;height:100px"></div>'
    h += f'<img class="pk hl" src="{im("pack10")}" style="left:580px;top:430px;width:380px">'
    h += f'<img class="pk off" src="{im("pack40")}" style="left:1070px;top:410px;width:400px">'
    h += '<div class="mark y" style="left:930px;top:400px">✓</div>'
    h += f'<div class="hs" style="left:610px;top:325px"><img src="{im("nz-ic-backpack")}" style="width:58px;height:58px"><span>в дорогу, на дачу, «попробовать»</span></div>'
    h += f'<div class="hs" style="left:1100px;top:325px"><img src="{im("nz-ic-family")}" style="width:58px;height:58px"><span>семья, стационар, надолго</span></div>'
    return chrome('10 г или 40 г?', 'Подберите фасовку под покупателя', hud('Покупатель 3 из 5')) + h

def scr_nav(state='drag'):
    zones = [('pack40', 'Левомеколь', 'инфицированные раны'), ('pk_cream', 'Пантомеколь крем', 'уход и восстановление кожи'),
             ('pk_oint', 'Пантомеколь мазь', 'кожа мамы и малыша'), ('pk_plus', 'Пантомеколь Плюс', 'мелкие раны с риском инфицирования')]
    h = ''
    for i, (pk, n, d) in enumerate(zones):
        x = 70 + i * 370
        hot = (state == 'drag' and i == 3) ; bad = (state == 'err' and i == 0); done = state == 'final'
        bc = '#1f8a3f' if hot or done else ('#e8892b' if bad else '#d5ecc6')
        h += (f'<div style="position:absolute;left:{x}px;top:470px;width:340px;height:300px;background:#fff;border-radius:24px;border:3px solid {bc};box-shadow:0 10px 24px #0f5b2e18;z-index:3;text-align:center;padding-top:20px">'
              f'<img src="{im(pk)}" style="width:280px;filter:drop-shadow(0 8px 10px #0f5b2e30)"><div style="font-size:21px;font-weight:800;color:#0f5b2e;margin-top:10px">{n}</div>'
              f'<div class="small">{d}</div>')
        if done:
            h += '<div style="margin-top:10px">' + ''.join('<span class="chip s g">✓</span>' for _ in range(2)) + '</div>'
        h += '</div>'
    h += f'<div style="position:absolute;left:1410px;top:180px;width:150px;text-align:center;z-index:3"><img src="{im("nz-ic-doctor")}" style="width:90px;border-radius:50%"><div style="font-weight:800;color:#0f5b2e;font-size:16px">Нужна консультация врача</div></div>'
    if state in ('drag', 'err', 'start'):
        txt = {'drag': 'Небольшая рана после тату, есть риск инфицирования', 'err': 'Небольшая рана после тату, есть риск инфицирования',
               'start': 'Небольшая рана после тату, есть риск инфицирования'}[state]
        sx = {'drag': 980, 'err': 120, 'start': 480}[state]; sy = {'drag': 310, 'err': 300, 'start': 220}[state]
        rot = 'transform:rotate(-3deg);' if state != 'start' else ''
        h += (f'<div style="position:absolute;left:{sx}px;top:{sy}px;width:560px;background:#0f5b2e;color:#fff;border-radius:22px;padding:20px 26px;z-index:8;box-shadow:0 20px 40px #0f3d2250;{rot}">'
              f'<div style="font-size:14px;letter-spacing:.12em;color:#b9e39b;font-weight:800">СИТУАЦИЯ 4 ИЗ 8</div><div style="font-size:26px;font-weight:800;margin-top:6px">{txt}</div></div>')
    if state == 'drag':
        h += ('<svg class="route" viewBox="0 0 1600 900"><path d="M760 300 C900 300 1050 330 1240 460" fill="none" stroke="#4fb35a" stroke-width="7" stroke-dasharray="4 14" stroke-linecap="round"/>'
              '<path d="M760 300 C600 330 400 380 240 460" fill="none" stroke="#c9e3b9" stroke-width="5" stroke-dasharray="4 14" stroke-linecap="round"/>'
              '<path d="M760 300 C700 360 640 400 610 460" fill="none" stroke="#c9e3b9" stroke-width="5" stroke-dasharray="4 14" stroke-linecap="round"/>'
              '<path d="M760 300 C800 360 900 400 980 460" fill="none" stroke="#c9e3b9" stroke-width="5" stroke-dasharray="4 14" stroke-linecap="round"/>'
              '<circle cx="760" cy="300" r="12" fill="#1f8a3f"/></svg>')
    if state == 'err':
        h += ('<div class="shade"></div><div class="pop badp" style="left:700px;top:180px"><h3><i>!</i>Не та полка</h3>'
              '<p>Левомеколь — для <b>инфицированных ран с воспалением</b>. Для мелких повреждений с риском инфицирования, в том числе после тату, — <b>Пантомеколь Плюс</b>.</p>'
              '<span class="btn o" style="margin-top:14px">Попробовать ещё раз</span></div>')
    if state == 'final':
        h += ('<div style="position:absolute;left:360px;top:190px;width:880px;background:#fff;border-radius:24px;padding:22px 30px;z-index:5;box-shadow:0 14px 30px #0f5b2e22;text-align:center">'
              '<div style="font-size:30px;font-weight:800;color:#0f5b2e">Витрина собрана: 8 из 8</div><div style="font-size:19px;margin-top:8px;color:#2a4434">С первой попытки — 7. Чаще всего путают: <b>Левомеколь и Пантомеколь Плюс</b></div>'
              '<span class="btn" style="margin-top:14px">Завершить</span></div>')
    sub = {'start': 'Распределите ситуации покупателей по продуктам линейки', 'drag': 'Перетащите карточку по маршруту к нужному продукту',
           'err': '', 'final': ''}[state]
    return chrome('Фармацевтический навигатор', sub, hud('4 / 8') if state != 'final' else hud('8 / 8')) + h

def scr_route():
    h = ('<svg class="route" viewBox="0 0 1600 900" style="z-index:2"><path d="M120 640 C330 520 420 700 640 560 S1000 380 1180 470 S1420 330 1500 260" fill="none" stroke="#d6eec4" stroke-width="40" stroke-linecap="round"/>'
         '<path d="M120 640 C330 520 420 700 640 560 S900 420 950 410" fill="none" stroke="#4fb35a" stroke-width="40" stroke-linecap="round" opacity=".85"/></svg>')
    nodes = [(95, 600, '1', 'Есть признаки инфицирования и воспаления?', 'done'), (600, 520, '2', 'Нужна консультация врача?', 'done'),
             (920, 370, '3', 'Какая фасовка?', 'cur'), (1160, 430, '4', 'Что предложить дополнительно?', ''), (1440, 220, '✓', 'Рекомендация готова', '')]
    for x, y, n, t, s in nodes:
        bg = {'done': '#1f8a3f', 'cur': '#fff'}.get(s, '#e7f2de'); col = {'done': '#fff', 'cur': '#1f8a3f'}.get(s, '#8aa896')
        bd = '6px solid #1f8a3f' if s == 'cur' else '5px solid #fff'
        h += f'<div style="position:absolute;left:{x}px;top:{y}px;width:76px;height:76px;border-radius:50%;background:{bg};color:{col};border:{bd};display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:900;z-index:4;box-shadow:0 8px 18px #0f5b2e30">{n}</div>'
        if s != 'cur':
            h += f'<div class="lbl" style="left:{x - 40}px;top:{y + 86}px;width:170px;text-align:center;font-size:15px;{"color:#8aa896" if not s else ""}">{t}</div>'
    h += ('<div style="position:absolute;left:520px;top:180px;width:720px;background:#fff;border-radius:24px;padding:24px 30px;z-index:6;box-shadow:0 18px 40px #0f5b2e2a">'
          '<div class="qtag">Шаг 3 · Фасовка</div><div style="font-size:25px;font-weight:800;color:#0f5b2e;margin-bottom:14px">Покупатель: «Мужу в стационар, перевязки каждый день, рана обширная»</div>'
          '<div style="display:flex;gap:14px"><span class="btn o">10 г</span><span class="btn o">40 г</span><span class="btn">40 г × 2 упаковки</span></div></div>')
    h += f'<div class="buyer" style="left:70px;top:180px;width:240px;height:300px"><img src="{im("nz-buyer-carer")}"></div>'
    return chrome('Аптечный маршрут', 'Не угадывайте — идите по алгоритму', hud('Шаг 3 из 4')) + h

def scr_build_rec():
    h = f'<div class="buyer" style="left:60px;top:170px;width:340px;height:420px"><img src="{im("nz-buyer-carer")}"></div>'
    h += '<div class="bubble buyer up" style="left:60px;top:615px;width:350px;font-size:19px">«Мужу назначили перевязки в стационаре. Сказали купить мазь»</div>'
    cols = [('Препарат', [('Левомеколь', 'okc'), ('Пантомеколь крем', ''), ('Пантомеколь Плюс', '')]),
            ('Фасовка', [('10 г', ''), ('40 г', 'okc'), ('40 г × 2', 'okc')]),
            ('Дополнительно', [('Перевязочный материал', 'okc'), ('Ничего', ''), ('Пластырь', '')])]
    for i, (t, opts) in enumerate(cols):
        x = 440 + i * 300
        h += f'<div style="position:absolute;left:{x}px;top:185px;width:280px;z-index:4"><div class="qtag">{i + 1} · {t}</div>'
        for o, c in opts:
            h += f'<div class="card {c}" style="min-width:0;width:270px;height:74px;font-size:20px;margin-bottom:20px;padding:0 16px">{o}{" <b style=&quot;margin-left:auto;color:#1f8a3f&quot;>✓</b>" if c=="okc" else (" <b style=&quot;margin-left:auto;color:#c96a14&quot;>✕</b>" if c=="badc" else "")}</div>'
        h += '</div>'
    h += f'<img src="{im("nz-dressing")}" style="position:absolute;left:440px;top:585px;width:270px;border-radius:18px;border:5px solid #fff;box-shadow:0 10px 24px #0f5b2e2a;z-index:4">'
    h += '<div style="position:absolute;left:730px;top:600px;width:520px;z-index:4;background:#fff;border-radius:18px;padding:16px 20px;box-shadow:0 8px 20px #0f5b2e1e;font-size:18px;line-height:1.4"><b style="color:#0f5b2e">Подсказка наставника:</b> при обширной ране и ежедневных перевязках расход больше обычного — предложите сразу 2 упаковки.</div>'
    h += ('<div class="check" style="left:1300px;top:180px;width:250px;padding:18px 16px 26px"><h5>Рекомендация</h5>'
          '<div class="ln on"><span>Левомеколь</span><span>✓</span></div><div class="ln on"><span>40 г × 2</span><span>✓</span></div>'
          '<div class="ln on"><span>Бинт, салфетки</span><span>✓</span></div><div class="ln todo"><span>Совет по применению</span><span>…</span></div></div>')
    h += '<div class="stamp" style="left:1320px;top:450px">ГОТОВО К ОТПУСКУ</div>'
    return chrome('Соберите рекомендацию', 'Препарат + фасовка + дополнительная рекомендация', hud('Покупатель 2 из 5')) + h

def scr_objection():
    h = f'<div class="buyer" style="left:60px;top:170px;width:420px;height:560px"><img src="{im("nz-buyer-skeptic")}"></div>'
    h += '<div class="bubble buyer lf" style="left:510px;top:175px;width:640px">«Зачем мне мазь? У меня дома зелёнка есть»</div>'
    opts = [('A', '«Зелёнка — это прошлый век, берите мазь»', ''),
            ('B', '«Антисептик обеззараживает, но этого может быть недостаточно. После обработки Левомеколь действует сразу в трёх направлениях: против бактерий, воспаления и помогает заживлению»', 'sel'),
            ('C', '«Как хотите, это ваше решение»', '')]
    y = 300
    for L, t, c in opts:
        h += f'<div class="opt {c}" style="left:510px;top:{y}px;width:640px"><b class="L">{L}</b>{t}</div>'; y += 150 if c else 95
    h += '<div class="meter" style="left:1190px;top:180px;width:340px"><b style="color:#0f5b2e">Доверие покупателя</b><div class="bar"><i style="width:72%"></i></div></div>'
    h += mentor('nz-mentor-a-think', 'Анна', 'суфлёр-наставник', x=1230, y=290).replace('width:230px;height:230px', 'width:200px;height:200px')
    h += '<div class="bubble up" style="left:1190px;top:570px;width:350px;font-size:17px">Ответ без давления: объясните, чем мазь дополняет антисептик</div>'
    return chrome('Возражение у первого стола', '', hud('Диалог 1 из 4')) + h

def scr_intern():
    h = f'<div class="buyer" style="left:60px;top:180px;width:300px;height:380px"><img src="{im("nz-buyer-carer")}"></div><div class="lbl" style="left:90px;top:575px">Покупатель</div>'
    h += ('<div style="position:absolute;left:400px;top:180px;width:760px;background:#fff;border-radius:24px;padding:24px 28px;z-index:4;box-shadow:0 14px 30px #0f5b2e22">'
          '<div style="display:flex;gap:14px;align-items:center;margin-bottom:16px"><div style="width:56px;height:56px;border-radius:50%;background:#d6eec4;display:flex;align-items:center;justify-content:center;font-weight:900;color:#0f5b2e;font-size:22px">С</div><b style="font-size:20px;color:#0f5b2e">Стажёр Кирилл отвечает покупателю:</b></div>'
          '<p style="font-size:22px;line-height:1.7">«Для перевязок в стационаре подойдёт Левомеколь. '
          '<span style="background:#fff0e0;border-bottom:3px solid #e8892b;padding:2px 4px;border-radius:6px">Возьмите тубу 10 г, этого хватит.</span> '
          'Наносите на рану. '
          '<span style="border-bottom:3px dashed #b7d3b9">Бинты у вас, наверное, есть.</span>»</p></div>')
    h += ('<div class="pop badp" style="left:400px;top:470px;width:760px"><h3><i>!</i>Ошибка найдена</h3>'
          '<p>Для стационара и регулярных перевязок — <b>40 г</b>, при обширной ране сразу <b>2 упаковки</b>.</p>'
          '<p style="margin-top:10px;font-size:18px;background:#f0faea;border-radius:12px;padding:10px 14px"><b style="color:#1f8a3f">Как правильно:</b> «Возьмите Левомеколь 40 г, лучше сразу две упаковки — перевязки будут каждый день».</p></div>')
    h += '<div class="meter" style="left:1200px;top:180px;width:340px"><b style="color:#0f5b2e">Найдено ошибок</b><div style="font-size:40px;font-weight:900;color:#1f8a3f;margin-top:6px">1 из 2</div></div>'
    h += '<div class="bubble up" style="left:1200px;top:330px;width:340px;font-size:17px">Нажимайте на фразы, где стажёр ошибся. Ищите ещё одну!</div>'
    h += '<div class="bubble buyer up" style="left:60px;top:610px;width:300px;font-size:18px">«Мужу в стационар, перевязки каждый день, рана обширная»</div>'
    h += '<div style="position:absolute;left:1200px;top:480px;width:340px;z-index:4;background:#fff;border-radius:18px;padding:16px 18px;box-shadow:0 8px 20px #0f5b2e1e"><div class="qtag">Чек-лист проверки</div>' + ''.join(f'<div style="display:flex;gap:10px;font-size:17px;margin:6px 0"><b style="color:{c}">{m}</b>{t}</div>' for m, c, t in [('✓', '#1f8a3f', 'Препарат'), ('✕', '#e8892b', 'Фасовка'), ('?', '#8aa896', 'Допрекомендация'), ('?', '#8aa896', 'Совет по применению')]) + '</div>'
    return chrome('Найдите ошибку стажёра', 'Вы — старший смены. Проверьте рекомендацию', '') + h

def scr_shift(state='play'):
    h = f'<div style="position:absolute;inset:0;z-index:0"><img src="{im("nz-scene-counter")}" style="width:100%;height:100%;object-fit:cover;opacity:.35"></div>'
    q = ['nz-buyer-dad', 'nz-buyer-traveler', 'nz-buyer-carer', 'nz-buyer-tattoo', 'nz-buyer-mom', 'nz-buyer-skeptic', 'nz-buyer-gardener']
    if state != 'final':
        h += '<div style="position:absolute;left:400px;top:150px;display:flex;gap:16px;z-index:4;align-items:center">'
        for i, b in enumerate(q):
            st = 'opacity:.45;filter:grayscale(1)' if i < 2 else ('' if i == 2 else 'opacity:.85')
            ring = 'box-shadow:0 0 0 5px #1f8a3f' if i == 2 else ''
            h += f'<img class="av" src="{im(b)}" style="width:68px;height:68px;{st};{ring}">'
        h += '</div>'
    steps = lambda a: '<div style="position:absolute;left:430px;top:640px;display:flex;gap:12px;z-index:5">' + ''.join(
        f'<span class="chip{" g" if i < a else ""}" style="font-size:18px;padding:9px 18px">{i + 1} · {t}{" ✓" if i < a else ""}</span>' for i, t in enumerate(['Препарат', 'Фасовка', 'Дополнительно'])) + '</div>'
    if state == 'play':
        h += steps(0)
        h += f'<div class="buyer" style="left:60px;top:250px;width:340px;height:500px"><img src="{im("nz-buyer-tattoo")}"></div>'
        h += '<div class="bubble buyer lf" style="left:430px;top:260px;width:560px">«Сделал вчера татуировку, мастер сказал купить что-нибудь для ухода»</div>'
        for i, (n, c) in enumerate([('Левомеколь', ''), ('Пантомеколь Плюс', 'sel'), ('Пантомеколь мазь', ''), ('Нужен врач', '')]):
            h += f'<div class="card {c}" style="position:absolute;left:{430 + (i % 2) * 290}px;top:{420 + (i // 2) * 90}px;min-width:0;width:270px;font-size:20px;z-index:5">{n}</div>'
        h += ('<div class="check" style="left:1060px;top:250px;width:470px;padding-bottom:40px"><h5>Чек смены</h5>'
              '<div class="ln on"><span>1. Папа с сыном: Левомеколь 40 г + бинт</span><span>✓</span></div>'
              '<div class="ln on"><span>2. Поход: Левомеколь 10 г</span><span>✓</span></div>'
              '<div class="ln"><span>3. После тату: …</span><span></span></div>'
              '<div class="ln todo"><span>4. Молодая мама</span><span></span></div><div class="ln todo"><span>5. Скептик</span><span></span></div>'
              '<div class="ln todo"><span>6. Уход за мужем</span><span></span></div><div class="ln todo"><span>7. Дачник</span><span></span></div></div>')
        hd = hud('🕘 Смена 10:45', 'Покупатель 3 из 7')
    elif state == 'start':
        h += mentor('nz-mentor-a', x=120, y=250).replace('width:230px;height:230px', 'width:300px;height:300px')
        h += '<div style="position:absolute;left:500px;top:560px;display:flex;gap:18px;z-index:5">' + ''.join(
            f'<div style="background:#fff;border-radius:20px;padding:16px 20px;display:flex;gap:14px;align-items:center;box-shadow:0 8px 20px #0f5b2e1e;width:260px"><img src="{im(ic)}" style="width:62px;border-radius:50%"><div><b style="color:#0f5b2e;font-size:19px">{t}</b><div class="small">{d}</div></div></div>'
            for ic, t, d in [('nz-ic-target', 'Препарат', 'Левомеколь или Пантомеколь'), ('nz-ic-family', 'Фасовка', '10 г, 40 г или 2 × 40 г'), ('nz-ic-bandage', 'Дополнительно', 'перевязочный материал')]) + '</div>'
        h += ('<div class="bubble lf" style="left:500px;top:260px;width:840px;font-size:28px;font-weight:600;line-height:1.4">«Доброе утро! Сегодня вы на первом столе. Придут 7 покупателей с ранами и повреждениями кожи. '
              'Для каждого: препарат, фасовка и что предложить дополнительно. Удачной смены!»<br><span class="btn" style="margin-top:20px">Начать смену</span></div>')
        hd = hud('🕘 Смена 09:00')
    elif state == 'err':
        h += steps(2)
        h += f'<div class="buyer" style="left:60px;top:250px;width:340px;height:500px"><img src="{im("nz-buyer-skeptic")}"></div>'
        h += '<div class="bubble buyer lf" style="left:430px;top:260px;width:520px">«Ну возьму мазь… А бинт-то зачем?»</div>'
        h += ('<div class="pop badp" style="left:430px;top:360px;width:640px"><h3><i>!</i>Допрекомендация пропущена</h3>'
              '<p>Для лечения инфицированной раны: обработка → Левомеколь → перевязочный материал. Удобно покупателю и выгодно аптеке.</p></div>')
        h += mentor('nz-mentor-a-think', 'Анна', 'наставник', x=1170, y=250)
        h += '<div class="bubble up" style="left:1150px;top:560px;width:380px;font-size:18px">«Обработка → Левомеколь → повязка. Объясните покупателю, зачем бинт»</div>'
        hd = hud('🕘 Смена 12:10', 'Покупатель 6 из 7')
    else:
        h += ('<div class="check" style="left:120px;top:180px;width:620px;padding:26px 26px 34px"><h5 style="font-size:24px">Чек смены · 7 покупателей</h5>'
              + ''.join(f'<div class="ln on"><span>{t}</span><span>{v}</span></div>' for t, v in
                        [('Основная рекомендация', '7/7'), ('Фасовка', '6/7'), ('Перевязочный материал', '5/6'), ('Левомеколь или Пантомеколь', '3/3'), ('Возражения', '2/3')])
              + '<div class="ln" style="font-size:20px;font-weight:800;border:0;padding-top:12px"><span>ИТОГ</span><span>91%</span></div></div>')
        h += '<div class="stamp" style="left:520px;top:600px;font-size:24px">СМЕНА ЗАКРЫТА</div>'
        h += '<div style="position:absolute;left:860px;top:590px;display:flex;gap:14px;z-index:5">' + ''.join(
            f'<div style="background:#fff;border-radius:16px;padding:12px 16px;text-align:center;box-shadow:0 8px 20px #0f5b2e1e;width:200px;{"opacity:.45" if not on else ""}"><img src="{im(ic)}" style="width:50px;border-radius:50%"><div style="font-weight:800;color:#0f5b2e;font-size:16px;margin-top:4px">{t}</div></div>'
            for ic, t, on in [('nz-ic-medal', 'Мастер допрекомендации', True), ('nz-ic-family', 'Эксперт по фасовкам', False), ('nz-ic-chat', 'Без давления', True)]) + '</div>'
        h += f'<div class="cert" style="left:860px;top:180px;width:640px"><img src="{im("nz-ic-medal")}" style="width:110px;border-radius:50%"><div style="font-size:28px;font-weight:800;color:#0f5b2e;margin-top:10px">Мастер допрекомендации</div><p style="margin-top:8px">Вы предложили перевязочный материал почти каждому покупателю с раной</p><p class="small" style="margin-top:14px">Подтянуть: выбор фасовки для стационара</p></div>'
        hd = hud('🕘 Смена 18:00')
    return chrome('Смена в аптеке', '', hd) + h

# ---------------------------------------------------------------- DECK
def variant_slide(code, title, irina, goal, mech, hook, trains, lv, dur, scr_html, layers, flow=None):
    ir = '<span class="chip s g" style="margin-left:10px;vertical-align:middle">базовая концепция</span>' if irina else ''
    h = f'<div class="tagv">{code}</div><h1 class="T" style="left:150px;font-size:40px;top:48px">{title}{ir}</h1>'
    h += screen(scr_html, 56, 130, 0.6)
    h += (f'<div style="position:absolute;left:1046px;top:126px;width:500px;z-index:3">'
          f'<div style="display:flex;gap:18px;margin-bottom:14px;align-items:center"><span class="small"><b>Сложность</b> {lvl(lv)}</span><span class="small"><b>Время</b> {dur}</span></div>'
          f'<h4>Зачем</h4><p style="margin-bottom:12px">{goal}</p><h4>Что делает фармацевт</h4><p style="margin-bottom:12px">{mech}</p>'
          f'<h4>Изюминка</h4><p style="margin-bottom:12px">{hook}</p>'
          f'<div>' + ''.join(f'<span class="chip s">{t}</span>' for t in trains) + '</div>'
          + ('' if not flow else '<h4 style="margin-top:14px">Как проходит</h4>' + ''.join(
              f'<div style="display:flex;gap:10px;align-items:flex-start;margin-bottom:7px;font-size:15.5px;line-height:1.3"><b style="flex:none;width:74px;color:#1f8a3f">{k}</b><span>{v}</span></div>'
              for k, v in zip(['Старт', 'Действие', 'Верно', 'Ошибка', 'Финал'], flow)))
          + '</div>')
    h += ('<div style="position:absolute;left:56px;top:688px;width:960px;z-index:3"><div class="small" style="font-weight:800;color:#13703a;margin-bottom:6px">СЛОИ ЭКРАНА</div><div>'
          + ''.join(f'<span class="chip s">{l}</span>' for l in layers) + '</div></div>')
    return h

def storyboard(code, title, items, note=''):
    h = f'<div class="tagv">{code}</div><h1 class="T" style="left:150px;font-size:40px;top:48px">{title}</h1>'
    n = len(items)
    if n == 5:
        s = 0.3; w = 1600 * s; hh = 900 * s
        pos = [(56, 135), (56 + w + 24, 135), (56 + 2 * (w + 24), 135), (56, 135 + hh + 62), (56 + w + 24, 135 + hh + 62)]
        bx = (56 + 2 * (w + 24), 135 + hh + 62, w, hh)
    else:
        s = 0.36; w = 1600 * s; hh = 900 * s
        pos = [(56, 130), (56 + w + 26, 130), (56, 130 + hh + 58), (56 + w + 26, 130 + hh + 58)]
        bx = (56 + 2 * (w + 26), 130, 1544 - (56 + 2 * (w + 26)), 2 * hh + 58)
    for (cap, html), (x, y) in zip(items, pos):
        h += screen(html, x, y, s)
        h += f'<div class="cap" style="left:{x}px;top:{y + hh + 12}px;width:{w}px;text-align:left">{cap}</div>'
    if note:
        h += f'<div class="box{" sb5" if n == 5 else ""}" style="left:{bx[0]}px;top:{bx[1]}px;width:{bx[2]}px;height:{bx[3]}px;padding:{18 if n == 5 else 24}px 22px">{note}</div>'
    return h, pos, w, s

NOTE_LAB = '<h3>Как идёт пользователь</h3>' + ''.join(f'<div style="display:flex;gap:12px;margin:14px 0"><span class="num" style="width:30px;height:30px;font-size:15px">{i+1}</span><p style="font-size:17px">{x}</p></div>' for i, x in enumerate(['Видит модель раны и три карточки компонентов', 'Тащит карточку — зона подсвечивается', 'Верно: карточка фиксируется, анимация механизма', 'Ошибка: карточка возвращается, подсказка наставника', 'Финал: формула и тройное действие']))
NOTE_NAV = '<h3>Как идёт пользователь</h3>' + ''.join(f'<div style="display:flex;gap:12px;margin:14px 0"><span class="num" style="width:30px;height:30px;font-size:15px">{i+1}</span><p style="font-size:17px">{x}</p></div>' for i, x in enumerate(['Получает карточку-ситуацию покупателя', 'Ведёт её по маршруту к продукту или в зону «к врачу»', 'Для Левомеколя выбирает 10 г или 40 г', 'Ошибка: объяснение, чем продукты отличаются', 'Финал: заполненная витрина и итог по первым попыткам']))
NOTE_SHIFT = '<h3>Как идёт смена</h3>' + ''.join(f'<div style="display:flex;gap:12px;margin:14px 0"><span class="num" style="width:30px;height:30px;font-size:15px">{i+1}</span><p style="font-size:17px">{x}</p></div>' for i, x in enumerate(['Наставник открывает смену и объясняет правила', 'Подходят 7 покупателей разных портретов', 'По каждому: препарат → фасовка → допрекомендация', 'Пропуск или ошибка — короткий разбор', 'Финал: чек смены по навыкам и награда']))

def build():
    # 1 Обложка
    slide(f'''<h1 class="T" style="top:150px;font-size:70px;width:900px;text-transform:none;line-height:1.04">Левомеколь<span style="color:#1f8a3f">®</span><br>тренажёры для первого стола</h1>
<div class="lead" style="top:410px;width:800px;font-size:26px">Предложение по обучающим SCORM-модулям для провизоров и фармацевтов: варианты механик, блоки, визуальный стиль и анкета выбора</div>
<div style="position:absolute;left:56px;top:580px;z-index:3"><span class="chip">12 вариантов тренажёров</span><span class="chip">3 учебных блока</span><span class="chip">в стилистике ролика</span><span class="chip g">анкета-чек-лист в конце</span></div>
<div class="pod" style="left:1000px;top:600px;width:560px;height:120px"></div>
<img class="pack" src="{im('pack40')}" style="left:990px;top:455px;width:560px;transform:rotate(-3deg)">
<img class="pack" src="{im('pack10')}" style="left:1180px;top:350px;width:330px;transform:rotate(4deg);z-index:2">
<img class="circ" src="{im('nz-mentor-a')}" style="position:absolute;left:1180px;top:80px;width:260px;height:260px;object-position:50% 18%;z-index:2">''', 'Предложение · 2027')

    # 2 Задача
    h = '<h1 class="T">Задача обучения</h1><div class="rule"></div><div class="lead" style="top:190px">Фармацевт может знать препарат — и всё равно не порекомендовать его. Тренажёр превращает знание в действие у первого стола.</div>'
    steps = [('nz-ic-target', 'Понять продукт', 'Состав, тройное действие, гидрофильная основа, лидерство'),
             ('nz-ic-portrait', 'Распознать покупателя', 'Левомеколь или Пантомеколь, когда к врачу'),
             ('nz-ic-cart', 'Дать полную рекомендацию', 'Препарат + фасовка + перевязочный материал'),
             ('nz-ic-question', 'Ответить на вопрос', '«Это же антибиотик?», «Есть зелёнка»'),
             ('nz-ic-medal', 'Закрепить в практике', 'Смена в аптеке: поток покупателей')]
    for i, (ic, t, d) in enumerate(steps):
        x = 56 + i * 300
        h += (f'<div class="box" style="left:{x}px;top:330px;width:280px;height:300px;padding:24px;text-align:center"><img src="{im(ic)}" style="width:96px;border-radius:50%">'
              f'<div class="num" style="position:absolute;left:18px;top:18px">{i + 1}</div><h3 style="margin-top:12px;font-size:22px">{t}</h3><p class="small">{d}</p></div>')
        if i < 4: h += f'<div style="position:absolute;left:{x + 282}px;top:460px;font-size:30px;color:#4fb35a;z-index:3;font-weight:900">›</div>'
    h += '<div class="lead" style="top:680px;font-size:20px;width:1400px">Каждый тренажёр в предложении закрывает одну или несколько ступеней — так клиент видит, <b>зачем</b> нужен каждый формат.</div>'
    slide(h, 'Зачем')

    # Зачем это бренду
    h = '<h1 class="T">Что тренажёры дают бренду</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Ролик рассказывает. Тренажёр закрепляет — фармацевт сам принимает решение у «первого стола» и запоминает его.</div>'
    why = [('nz-ic-medal', 'Уверенная рекомендация лидера', 'Фармацевт знает 3 аргумента в пользу Левомеколя и говорит их своими словами'),
           ('nz-ic-family', 'Правильная фасовка', '40 г — семье и стационару, 10 г — в дорогу и для знакомства. Каждому покупателю — своя туба'),
           ('nz-ic-cart', 'Комплексная покупка', 'Левомеколь + перевязочный материал, 2 упаковки при длительном лечении'),
           ('nz-ic-target', 'Линейка без путаницы', 'Левомеколь и Пантомеколь не конкурируют: каждый продукт — своему запросу'),
           ('nz-ic-chat', 'Ответ вместо замены', 'Готовые ответы на «есть зелёнка» и «это же антибиотик?» — покупатель не уходит к аналогу'),
           ('nz-ic-shield', 'Измеримый результат', 'Баллы по навыкам в отчёте платформы: видно, что усвоено, а что подтянуть')]
    for i, (ic, t, d) in enumerate(why):
        x = 56 + (i % 3) * 500; y = 270 + (i // 3) * 215
        h += f'<div class="box" style="left:{x}px;top:{y}px;width:470px;height:190px;padding:26px 26px 26px 120px"><img src="{im(ic)}" style="position:absolute;left:26px;top:30px;width:74px;border-radius:50%"><h3 style="font-size:22px">{t}</h3><p style="font-size:17px">{d}</p></div>'
    slide(h, 'Зачем')

    # 3 Карта предложения
    h = '<h1 class="T">Карта предложения: 3 блока × 4 уровня</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Блок — законченный модуль на платформе. В каждом блоке 4 варианта механики: от быстрого к самому вовлекающему. Выбираете вариант — или комбинируете два коротких.</div>'
    blocks = [('1', 'Знаю препарат', 'состав, механизм, преимущества', ['1А Факт или ловушка', '1Б Живая полка', '1В Три компонента ★', '1Г Лаборатория+']),
              ('2', 'Подбираю решение', 'Левомеколь / Пантомеколь, фасовка', ['2А Найди на полке', '2Б 10 г или 40 г?', '2В Навигатор ★', '2Г Аптечный маршрут']),
              ('3', 'Рекомендую у первого стола', 'портреты, допрекомендация, возражения', ['3А Собери рекомендацию', '3Б Возражение', '3В Ошибка стажёра', '3Г Смена в аптеке'])]
    h += '<div style="position:absolute;left:366px;top:262px;width:1180px;display:flex;justify-content:space-between;z-index:3;font-weight:800;color:#13703a;font-size:15px;letter-spacing:.06em"><span>ПРОСТО · 3–5 мин</span><span>→</span><span>→</span><span>ВОВЛЕКАЮЩЕ · 12–15 мин</span></div>'
    for i, (n, t, d, vs) in enumerate(blocks):
        y = 300 + i * 150
        h += f'<div class="box" style="left:56px;top:{y}px;width:290px;height:128px;padding:18px 20px;background:#0f5b2e;border:0"><div style="color:#b9e39b;font-weight:800;font-size:15px">БЛОК {n}</div><div style="color:#fff;font-size:24px;font-weight:800;line-height:1.15">{t}</div><div style="color:#d6eec4;font-size:14px;margin-top:4px">{d}</div></div>'
        for j, v in enumerate(vs):
            star = '★' in v
            h += f'<div class="box" style="left:{366 + j * 298}px;top:{y}px;width:282px;height:128px;padding:18px;display:flex;flex-direction:column;justify-content:center;{"border:2.5px solid #4fb35a" if star else ""}"><div style="font-size:15px;color:#4fb35a;font-weight:800">{v[:2]}</div><div style="font-size:21px;font-weight:800;color:#0f5b2e;line-height:1.2">{v[3:].replace(" ★", "")}</div><div style="margin-top:6px">{lvl(j + 1)}</div></div>'
    h += '<div class="small" style="position:absolute;left:56px;top:760px;z-index:3">Выделены рамкой — базовые концепции, предложенные ранее, в новом дизайне</div>'
    slide(h, 'Карта')

    # 4 Визуальный стиль
    h = '<h1 class="T">Визуальный стиль: продолжение ролика</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Ролик и тренажёр выглядят как один курс: тот же светло-зелёный фон, фирменные волны, упаковки на подиумах, иконки в зелёных кругах.</div>'
    h += '<div class="box" style="left:56px;top:260px;width:460px;height:470px;padding:24px"><h4>Палитра</h4>'
    for c, n in [('#0f5b2e', 'Тёмно-зелёный · заголовки'), ('#1f8a3f', 'Зелёный · кнопки, «верно»'), ('#a8d88a', 'Светло-зелёный · волны'), ('#eef7e4', 'Фон'), ('#e8892b', 'Оранжевый · мягкая ошибка')]:
        h += f'<div style="display:flex;align-items:center;gap:14px;margin:12px 0"><span style="width:48px;height:48px;border-radius:12px;background:{c};box-shadow:0 0 0 1px #0002"></span><span style="font-size:17px">{n}</span></div>'
    h += '<h4 style="margin-top:20px">Шрифт</h4><div style="font-size:30px;font-weight:800;color:#0f5b2e">ЗАГОЛОВОК КАПСЛОКОМ</div><div style="font-size:18px">Текст — простой гротеск, крупно и читаемо</div></div>'
    h += '<div class="box" style="left:540px;top:260px;width:480px;height:470px;padding:24px"><h4>Иконки</h4><div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:10px">'
    for ic in ['shield', 'flame', 'heal', 'drop', 'once', 'family', 'backpack', 'hospital', 'bandage', 'chat', 'doctor', 'medal']:
        h += f'<img src="{im("nz-ic-" + ic)}" style="width:90px;border-radius:50%">'
    h += '</div></div>'
    h += f'<div class="box" style="left:1044px;top:260px;width:500px;height:470px;padding:24px;overflow:hidden"><h4>Упаковки и научная графика</h4><div class="pod" style="left:40px;top:330px;width:420px;height:90px"></div><img class="pack" src="{im("pack40")}" style="left:40px;top:220px;width:420px">'
    h += f'<img class="circ" src="{im("bact")}" style="position:absolute;left:40px;top:80px;width:120px;height:120px"><img class="circ" src="{im("tissue")}" style="position:absolute;left:190px;top:80px;width:120px;height:120px"><img class="circ" src="{im("macro")}" style="position:absolute;left:340px;top:80px;width:120px;height:120px"></div>'
    slide(h, 'Стиль')

    # 5 Наставник
    h = '<h1 class="T">Наставник-фармацевт</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Сквозной персонаж всех тренажёров: ставит задачу, подсказывает, разбирает ошибки, хвалит. Фотореалистичный, «коллега», а не преподаватель. Выберите образ:</div>'
    for i, (img, n, d) in enumerate([('nz-mentor-a', 'Вариант 1 · Анна', 'Молодая, энергичная, «старшая коллега»'), ('nz-mentor-b', 'Вариант 2 · Ольга Викторовна', 'Опытный провизор-эксперт, спокойный авторитет'), ('nz-mentor-c', 'Вариант 3 · Алексей', 'Мужчина-провизор, дружелюбный и уверенный')]):
        x = 56 + i * 500
        h += f'<div class="box" style="left:{x}px;top:270px;width:470px;height:480px;padding:26px;text-align:center"><img class="circ" src="{im(img)}" style="width:280px;height:280px;object-position:50% 18%"><h3 style="margin-top:22px">{n}</h3><p class="small">{d}</p></div>'
    slide(h, 'Персонажи')

    # 6 Эмоции наставника
    h = '<h1 class="T">Наставник в разных состояниях</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Для каждого слоя — своя поза: тренажёр «живой», реакция наставника сразу считывается без текста.</div>'
    for i, (img, n, d) in enumerate([('nz-mentor-a', 'Объясняет', 'старт, постановка задачи'), ('nz-mentor-a-think', 'Подсказывает', 'слой ошибки, подсказка'), ('nz-mentor-a-praise', 'Хвалит', 'верный ответ, финал')]):
        x = 140 + i * 460
        h += f'<img class="circ" src="{im(img)}" style="position:absolute;left:{x}px;top:280px;width:320px;height:320px;object-position:50% 18%;z-index:3"><div style="position:absolute;left:{x - 20}px;top:630px;width:360px;text-align:center;z-index:3"><h3>{n}</h3><p class="small">{d}</p></div>'
    slide(h, 'Персонажи')

    # 7 Покупатели
    h = '<h1 class="T">Портреты покупателей</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Герои ситуаций — узнаваемые покупатели первого стола. Каждый портрет учит своему решению.</div>'
    buyers = [('nz-buyer-dad', 'Папа с сыном', 'ссадина у ребёнка', 'Левомеколь 40 г, для всей семьи'),
              ('nz-buyer-traveler', 'Собирается в поход', '«на всякий случай»', 'Левомеколь 10 г с собой'),
              ('nz-buyer-carer', 'Ухаживает за мужем', 'стационар, обширная рана', '40 г × 2 + перевязочный материал'),
              ('nz-buyer-gardener', 'Дачник', 'порез воспалился', 'Левомеколь + перевязочный материал'),
              ('nz-buyer-tattoo', 'После тату', 'мелкое повреждение', 'Пантомеколь Плюс — не Левомеколь'),
              ('nz-buyer-mom', 'Молодая мама', 'уход за кожей малыша', 'Пантомеколь мазь'),
              ('nz-buyer-skeptic', 'Скептик', '«дома есть зелёнка»', 'работа с возражением')]
    for i, (img, n, s, r) in enumerate(buyers):
        x = 56 + i * 214
        h += f'<div class="box" style="left:{x}px;top:270px;width:200px;height:480px;overflow:hidden"><img src="{im(img)}" style="width:100%;height:260px;object-fit:cover;object-position:50% 25%"><div style="padding:14px"><h4 style="font-size:18px">{n}</h4><p class="small" style="font-size:14px">{s}</p><p style="font-size:14px;margin-top:8px;color:#13703a;font-weight:700">→ {r}</p></div></div>'
    slide(h, 'Персонажи')

    # 8 Анатомия экрана — слои
    h = '<h1 class="T">Из чего собран экран: слои</h1><div class="rule"></div>'
    h += screen(scr_lab('ok'), 56, 200, 0.5)
    layers = [('Фон и волны', 'один на все экраны блока'), ('Наставник', '3 позы: объясняет / подсказывает / хвалит'), ('Задание', 'заголовок, подзаголовок, прогресс'),
              ('Интерактивные объекты', 'карточки, зоны, упаковки: обычное · выбрано · верно · ошибка'),
              ('Слой «Верно»', 'пояснение + короткая анимация механизма'), ('Слой «Ошибка»', 'мягкая подсказка и повтор'), ('Финал', 'итог, памятка, награда'),
              ('Обязательные элементы', 'номер одобрения, пометка для специалистов, сноски')]
    h += '<div style="position:absolute;left:880px;top:190px;width:660px;height:560px;display:flex;flex-direction:column;justify-content:space-between;z-index:3">'
    for i, (t, d) in enumerate(layers):
        h += f'<div style="display:flex;gap:14px;align-items:center"><span class="num">{i + 1}</span><div><b style="font-size:19px;color:#0f5b2e">{t}</b><div class="small">{d}</div></div></div>'
    h += '</div>'
    h += '<div class="small" style="position:absolute;left:56px;top:670px;width:780px;z-index:3">Каждый объект — отдельный элемент: экран можно перестраивать, менять тексты и ситуации без перерисовки всего слайда.</div>'
    slide(h, 'Устройство')

    # БЛОК 1
    def block_intro(n, t, d, goals, vs, img):
        h = f'<div style="position:absolute;left:40px;top:60px;font-size:220px;line-height:1;font-weight:900;color:#dcefcd;z-index:1">0{n}</div><h1 class="T" style="top:250px;font-size:58px;width:820px">Блок {n}<br><span style="color:#1f8a3f">{t}</span></h1>'
        h += f'<div class="lead" style="top:{450 if len(t) < 20 else 510}px;width:760px">{d}</div><div style="position:absolute;left:56px;top:{560 if len(t) < 20 else 620}px;width:800px;z-index:3">' + ''.join(f'<span class="chip">{g}</span>' for g in goals) + '</div>'
        h += '<div style="position:absolute;left:960px;top:170px;width:580px;z-index:3">'
        for v, ds, lv_ in vs:
            h += f'<div class="box" style="position:relative;margin-bottom:16px;padding:18px 22px;display:flex;justify-content:space-between;align-items:center"><div><b style="font-size:21px;color:#0f5b2e">{v}</b><div class="small">{ds}</div></div>{lvl(lv_)}</div>'
        h += '</div>' + img
        return h
    slide(block_intro(1, 'Знаю препарат', 'Продуктовая база: за счёт чего Левомеколь работает и почему его стоит рекомендовать.', ['3 компонента', 'тройное действие', 'гидрофильная основа', 'лидер категории'],
                      [('1А Факт или ловушка', 'выбор верных утверждений', 1), ('1Б Живая полка', 'упаковка раскрывает аргументы', 2), ('1В Три компонента', 'лаборатория, базовая концепция', 3), ('1Г Лаборатория+', 'рана под увеличением + макрогол', 4)], ''), 'Блок 1')
    slide(variant_slide('1А', 'Факт или ловушка?', False, 'Быстро закрепить ключевые сообщения ролика без перегруза.',
                        '6–8 карточек-утверждений: отметить все верные. Среди них — ловушки («антисептика всегда достаточно», «только взрослым»).',
                        'Карточки в стиле иконок ролика; верные «прикрепляются» к упаковке, за ловушку — короткий разбор наставника.',
                        ['знание', 'аргументы', 'тройное действие'], 1, '3–5 мин', scr_quiz_facts(),
                        ['фон', 'наставник', '6 карточек × 4 состояния', 'кнопка «Проверить»', 'слой разбора', 'счётчик'], ['Наставник: «Соберите аргументы — осторожно, есть ловушки»', 'отметить все верные карточки, нажать «Проверить»', 'карточки подсвечиваются, «прикрепляются» к упаковке', 'за ловушку — короткий разбор, почему это не так', 'набор аргументов для рекомендации']), 'Блок 1')
    slide(variant_slide('1Б', 'Живая полка', False, 'Показать Левомеколь как лидера и собрать аргументы для рекомендации.',
                        'Исследовать упаковку на подиуме: нажимать на кружки-«точки интереса», открывать аргументы. В конце — 2 вопроса.',
                        'Выглядит как премиальная бренд-зона: упаковка «оживает», аргументы раскрываются волной.',
                        ['лидерство', 'состав', 'фасовки'], 2, '4–5 мин', scr_live_shelf(),
                        ['подиум + упаковка', '5 точек интереса', '5 карточек-аргументов', 'прогресс', 'мини-квиз'], ['упаковка на подиуме, вокруг — 5 точек интереса', 'открыть все точки: лидерство, состав, действие, основа, фасовки', 'точка «загорается», аргумент сохраняется', '—  (формат-знакомство, ошибок нет)', '2 контрольных вопроса и памятка']), 'Блок 1')
    slide(variant_slide('1В', 'Три компонента — тройное действие', True, 'Закрепить состав и роль каждого компонента.',
                        'Перетащить компонент к его функции на «модели раны под увеличением». При верном выборе — анимация механизма.',
                        'Научная графика вместо таблицы: бактерии исчезают, ткань восстанавливается, основа «увлажняет» рану.',
                        ['состав', 'механизм', 'тройное действие'], 3, '5–7 мин', scr_lab('start'),
                        ['модель раны · 3 зоны', '3 карточки × 4 состояния', 'анимации механизма', 'наставник', 'финал-формула'], ['модель раны, 3 зоны, 3 карточки компонентов', 'перетащить компонент к функции', 'карточка встаёт в зону, анимация механизма', 'карточка возвращается, подсказка наставника', 'собранная формула и тройное действие']), 'Блок 1')
    h, pos, w, s = storyboard('1В', 'Раскадровка: «Три компонента»', [('<b>1</b> Старт', scr_lab('start')), ('<b>2</b> Перетаскивание', scr_lab('choice')), ('<b>3</b> Верно', scr_lab('ok')), ('<b>4</b> Ошибка', scr_lab('err')), ('<b>5</b> Финал', scr_lab_final())], NOTE_LAB)
    slide(h, 'Блок 1')
    slide(variant_slide('1Г', 'Лаборатория+: сила основы', False, 'Глубже: почему гидрофильная основа важна не меньше активных компонентов.',
                        'Этап 1 — как «Три компонента». Этап 2 — сравнить заживление под коркой и с гидрофильной основой, отметить преимущества среди ловушек.',
                        'Переключаемые слои на модели раны: «бактерии / воспаление / восстановление / основа».',
                        ['механизм', 'аргументы', 'одна перевязка в день'], 4, '7–9 мин', scr_wound(),
                        ['модель раны: 2 состояния', 'переключатели слоёв', '5 утверждений', 'слой разбора', 'финал'], ['«Почему основа важна не меньше компонентов?»', 'переключить слои, отметить преимущества', 'слой раскрывается на модели раны', 'ловушка подсвечивается, разбор', '«одна перевязка в день» и памятка']), 'Блок 1')

    # БЛОК 2
    slide(block_intro(2, 'Подбираю решение', 'Навигатор по линейке: кому Левомеколь, кому Пантомеколь, какая фасовка и когда направить к врачу.', ['Левомеколь / Пантомеколь', '10 г / 40 г', 'когда к врачу'],
                      [('2А Найди на полке', 'выбор упаковки по запросу', 1), ('2Б 10 г или 40 г?', 'фасовка под покупателя', 2), ('2В Навигатор', 'сортировка, базовая концепция', 3), ('2Г Аптечный маршрут', 'алгоритм решения по шагам', 4)], ''), 'Блок 2')
    slide(variant_slide('2А', 'Найди на полке', False, 'Привычный формат платформы — в новом дизайне: выбрать нужную упаковку по запросу.',
                        'Покупатель описывает ситуацию, фармацевт выбирает упаковку на полке среди всей линейки Нижфарм. 5 ситуаций.',
                        'Реальная полка с упаковками; верная упаковка «выезжает» на подиум, покупатель благодарит.',
                        ['портрет', 'линейка', 'фасовка'], 1, '3–5 мин', scr_shelf(),
                        ['полка', 'покупатель + реплика', '5 упаковок × 2 состояния', 'слои верно / ошибка', 'монетки'], ['покупатель с репликой и полка линейки', 'выбрать упаковку', 'упаковка «выезжает», покупатель благодарит, монетка', 'подсказка: дозировка, ситуация, линейка', '5 ситуаций, счёт монеток']), 'Блок 2')
    slide(variant_slide('2Б', '10 г или 40 г?', False, 'Фасовка — часть правильной рекомендации: у каждой тубы свой покупатель.',
                        'Покупатель с запросом → выбрать 10 г или 40 г (или 40 г × 2). 5–6 ситуаций.',
                        'Две упаковки на подиумах, подсказки-иконки: «в дорогу», «для семьи», «стационар». Финал — памятка «кому какая туба».',
                        ['фасовка', 'портрет'], 2, '4–6 мин', scr_size(),
                        ['2 подиума', 'покупатели', 'иконки-подсказки', 'слой разбора', 'памятка'], ['«Фасовка — часть правильной рекомендации»', 'выбрать 10 г, 40 г или 40 г × 2', 'туба подсвечивается, комментарий', 'почему другая фасовка удобнее покупателю', 'памятка «кому какая туба»']), 'Блок 2')
    slide(variant_slide('2В', 'Фармацевтический навигатор', True, 'Различать Левомеколь и позиции линейки Пантомеколь.',
                        'Распределить 8 карточек-ситуаций по продуктам + зона «нужна консультация врача». Для Левомеколя — выбрать фасовку.',
                        'Карточка «едет» по зелёному маршруту к нужному продукту; витрина постепенно заполняется.',
                        ['линейка', 'когда к врачу', 'фасовка'], 3, '7–10 мин', scr_nav('drag'),
                        ['4 зоны продуктов', 'зона «к врачу»', '8 карточек', 'маршруты', 'итог по первым попыткам'], ['ситуация в центре, 4 продукта + «к врачу»', 'перетащить карточку по маршруту', 'карточка закрепляется на витрине', '«не та полка» — объяснение и повтор', 'витрина собрана, итог по первым попыткам']), 'Блок 2')
    h, pos, w, s = storyboard('2В', 'Раскадровка: «Навигатор»', [('<b>1</b> Старт: ситуация в центре', scr_nav('start')), ('<b>2</b> Карточка по маршруту', scr_nav('drag')), ('<b>3</b> Ошибка: «не та полка»', scr_nav('err')), ('<b>4</b> Финал: витрина собрана', scr_nav('final'))], NOTE_NAV)
    slide(h, 'Блок 2')
    slide(variant_slide('2Г', 'Аптечный маршрут', False, 'Показать алгоритм мышления фармацевта, а не только правильный ответ.',
                        'Пройти по шагам: признаки инфицирования → нужен ли врач → фасовка → допрекомендация. Ошибка возвращает на развилку.',
                        'Маршрут-волна в фирменном стиле продвигается с каждым верным шагом; в финале — готовый алгоритм на одном экране.',
                        ['алгоритм', 'линейка', 'когда к врачу'], 4, '6–8 мин', scr_route(),
                        ['маршрут-волна', '4 узла-вопроса', 'карточка вопроса', 'покупатель', 'финальный алгоритм'], ['«Не угадывайте — идите по алгоритму»', 'ответить на вопрос-развилку', 'волна продвигается к следующему шагу', 'маршрут возвращает на развилку', 'готовый алгоритм на одном экране']), 'Блок 2')

    # БЛОК 3
    slide(block_intro(3, 'Рекомендую у первого стола', 'Практика: полная рекомендация по портрету покупателя, допрекомендация и ответы на возражения.', ['препарат + фасовка + допрекомендация', 'возражения', 'практика смены'],
                      [('3А Собери рекомендацию', 'чек: препарат + фасовка + доп.', 2), ('3Б Возражение', 'диалог с выбором реплики', 3), ('3В Ошибка стажёра', 'найти и исправить ошибки', 3), ('3Г Смена в аптеке', '7 покупателей подряд, чек смены', 4)], ''), 'Блок 3')
    slide(variant_slide('3А', 'Соберите рекомендацию', False, 'Научить давать полную рекомендацию, а не просто отпускать препарат.',
                        'По запросу покупателя собрать «чек» из трёх решений: препарат, фасовка, дополнительная рекомендация.',
                        'Чек собирается на глазах и получает печать «Готово к отпуску».',
                        ['рекомендация', 'фасовка', 'допрекомендация'], 2, '6–8 мин', scr_build_rec(),
                        ['покупатель', '3 колонки выбора', 'чек', 'печать', 'слой разбора'], ['«Хорошая рекомендация — это три решения»', 'выбрать препарат, фасовку, допрекомендацию', 'чек собирается, печать «Готово к отпуску»', 'неверный пункт зачёркивается, подсказка', 'памятка «формула рекомендации»']), 'Блок 3')
    slide(variant_slide('3Б', 'Возражение у первого стола', False, 'Отработать короткие корректные ответы на частые вопросы покупателей.',
                        'Покупатель задаёт вопрос или сомневается — выбрать одну из трёх реплик. 3–4 шага диалога, реакция покупателя меняется.',
                        'Шкала «доверие покупателя» и наставник-суфлёр рядом. Финал — список сильных фраз.',
                        ['возражения', 'аргументы', 'уверенность'], 3, '8–10 мин', scr_objection(),
                        ['покупатель: 3 эмоции', 'реплика', '3 варианта ответа', 'шкала доверия', 'наставник-суфлёр'], ['покупатель задаёт вопрос или сомневается', 'выбрать одну из трёх реплик', 'покупатель кивает, растёт шкала доверия', 'покупатель сомневается, суфлёр подсказывает', 'список сильных фраз']), 'Блок 3')
    slide(variant_slide('3В', 'Найдите ошибку стажёра', False, 'Закрепить знания через проверку чужой рекомендации.',
                        'Прочитать рекомендацию стажёра и нажать на фразы с ошибками: не та фасовка, забыт перевязочный материал, Левомеколь вместо Пантомеколя.',
                        'Пользователь — «старший смены», который помогает коллеге. Эмоционально и близко к реальности.',
                        ['рекомендация', 'фасовка', 'допрекомендация', 'линейка'], 3, '8–12 мин', scr_intern(),
                        ['сцена', 'покупатель', 'реплика стажёра с кликабельными фразами', 'слой разбора', 'счётчик ошибок'], ['«Проверьте стажёра перед сменой»', 'нажимать на фразы с ошибками', 'фраза подсвечивается, верная формулировка', '«здесь всё верно — ищите дальше»', 'стажёр благодарит, итог по ошибкам']), 'Блок 3')
    slide(variant_slide('3Г', 'Смена в аптеке', False, 'Комплексно отработать всё в потоке реальных ситуаций.',
                        'За «смену» подходят 7 покупателей разных портретов. Для каждого — препарат, фасовка, допрекомендация, при необходимости ответ на возражение.',
                        'В конце — «чек смены» с разбором по навыкам и профессиональная награда.',
                        ['всё сразу', 'портреты', 'возражения', 'допрекомендация'], 4, '12–15 мин', scr_shift('play'),
                        ['фон аптеки', 'очередь покупателей', '7 портретов', 'карточки выбора', 'чек смены', 'награды'], ['наставник открывает смену', 'для каждого из 7 покупателей — полное решение', 'покупатель доволен, чек пополняется', 'разбор: что упущено (фасовка, бинт, врач)', 'чек смены по навыкам и награда']), 'Блок 3')
    h, pos, w, s = storyboard('3Г', 'Раскадровка: «Смена в аптеке»', [('<b>1</b> Наставник открывает смену', scr_shift('start')), ('<b>2</b> Покупатель и выбор', scr_shift('play')), ('<b>3</b> Пропущенная допрекомендация', scr_shift('err')), ('<b>4</b> Чек смены и награда', scr_shift('final'))], NOTE_SHIFT)
    slide(h, 'Блок 3')

    # Возражения
    h = '<h1 class="T">Банк возражений для сценариев</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Короткие ответы строим только на утверждённых фактах о препарате; формулировки сверяем с инструкцией и медицинским отделом.</div>'
    obj = [('«Зачем мазь, если есть зелёнка?»', 'Антисептик обеззараживает, но может быть недостаточен. После обработки — Левомеколь: три действия сразу.'),
           ('«Это же антибиотик?»', 'Да, хлорамфеникол — поэтому мазь применяют при инфицированных ранах. Есть сомнения — к врачу.'),
           ('«Есть что-нибудь подешевле?»', 'Левомеколь — лидер категории, №1 по знанию покупателей и выписке врачами, проверен 40+ лет.'),
           ('«Можно детям?»', 'Подходит для семейной аптечки, в т.ч. детям от 1 года — по инструкции.'),
           ('«10 г или 40 г?»', '10 г — в поездку и «попробовать»; 40 г — семья, стационар, частое применение.'),
           ('«Не останется следов?»', 'Во влажной среде заживление деликатнее, меньше риск рубцевания¹.'),
           ('«Как часто перевязывать?»', 'Благодаря гидрофильной основе достаточно одной перевязки в день¹.'),
           ('«Просто царапина — нужен Левомеколь?»', 'Для мелких неинфицированных повреждений — линейка Пантомеколь.')]
    for i, (q, a) in enumerate(obj):
        x = 56 + (i % 2) * 750; y = 250 + (i // 2) * 120
        h += f'<div class="box" style="left:{x}px;top:{y}px;width:730px;height:106px;padding:14px 20px 14px 90px"><img src="{im("nz-ic-question" if i % 2 == 0 else "nz-ic-chat")}" style="position:absolute;left:16px;top:20px;width:60px;border-radius:50%"><b style="font-size:19px;color:#0f5b2e">{q}</b><div style="font-size:16px;line-height:1.35;margin-top:4px">{a}</div></div>'
    h += '<div class="small" style="position:absolute;left:56px;top:740px;z-index:3;font-size:13px">¹ Формулировки и источники уточняются по материалам бренда и инструкции по медицинскому применению.</div>'
    slide(h, 'Контент')

    # Сквозные опции
    h = '<h1 class="T">Что можно добавить в любой тренажёр</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Конструктор: эти элементы подключаются к любому варианту — отметьте нужные в анкете.</div>'
    opts = [('nz-ic-portrait', 'Наставник', 'ставит задачу, подсказывает, хвалит'), ('nz-ic-target', 'Прогресс', '«3 из 7 покупателей»'),
            ('nz-ic-medal', 'Награды', '«Эксперт по фасовкам», «Мастер допрекомендации»'), ('nz-ic-cart', 'Чек рекомендации', 'итог в виде аптечного чека'),
            ('nz-ic-shield', 'Баллы по навыкам', 'знание · фасовка · допрекомендация · возражения'), ('nz-ic-heal', 'Памятка в конце', 'кому Левомеколь, кому Пантомеколь, 10/40 г'),
            ('nz-ic-once', 'Таймер', 'только для «Смены в аптеке»'), ('nz-ic-chat', 'Озвучка и звуки', 'голос наставника, звук кассы; кнопка «выкл.»'),
            ('nz-ic-doctor', 'Сертификат / допуск', '«Допуск к рекомендации Левомеколя»'), ('nz-ic-family', 'Рейтинг', 'внутри аптечной сети — по запросу')]
    for i, (ic, t, d) in enumerate(opts):
        x = 56 + (i % 5) * 300; y = 260 + (i // 5) * 240
        h += f'<div class="box" style="left:{x}px;top:{y}px;width:280px;height:220px;padding:20px;text-align:center"><img src="{im(ic)}" style="width:80px;border-radius:50%"><h4 style="margin-top:10px">{t}</h4><p class="small">{d}</p></div>'
    slide(h, 'Опции')

    # Вау-идеи
    h = '<h1 class="T">Идеи, которые запоминаются</h1><div class="rule"></div>'
    wow = [('Упаковка-«экскурсовод»', 'Левомеколь сам «рассказывает» о себе: точки интереса вокруг упаковки на подиуме.', 'pack40'),
           ('Рана под увеличением', 'Слои модели раны включаются по очереди: бактерии, воспаление, восстановление, основа.', 'nz-med-moist'),
           ('Маршрут по линейке', 'Карточка покупателя едет по зелёной волне к своему продукту.', 'pk_plus'),
           ('Чек смены', 'Не «78%», а «Вы предложили перевязочный материал 5 покупателям из 6».', 'nz-dressing'),
           ('Стажёр ошибается — вы исправляете', 'Обучение через роль наставника: фармацевт сам становится экспертом.', 'nz-mentor-c')]
    for i, (t, d, img) in enumerate(wow):
        x = 56 + i * 300
        fit = 'contain;padding:20px;background:#f4faef' if img.startswith('p') else 'cover'
        h += f'<div class="box" style="left:{x}px;top:200px;width:280px;height:470px;overflow:hidden"><img src="{im(img)}" style="width:100%;height:240px;object-fit:{fit};object-position:50% 25%"><div style="padding:20px"><div class="num" style="margin-bottom:10px">{i + 1}</div><h4>{t}</h4><p style="font-size:16px">{d}</p></div></div>'
    slide(h, 'Идеи')

    # Пакеты
    h = '<h1 class="T">Как собрать курс: 3 сценария</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Блоки можно брать по одному или объединять: две короткие механики со своими целями легко собрать в один блок. Рекомендуем «Оптимум» — полная воронка от знания препарата до практики у первого стола.</div>'
    packs = [('Старт', '2 блока', ['Блок 1 · Знаю препарат', 'Блок 2 · Подбираю решение'], 'Быстрый запуск: продуктовая база + навигатор по линейке', False),
             ('Оптимум', '3 блока', ['Блок 1 · Знаю препарат', 'Блок 2 · Подбираю решение', 'Блок 3 · Рекомендую у первого стола'], 'Полная воронка: от знания до практики первого стола', True),
             ('Практика', '1 большой сюжет', ['«Смена в аптеке»', 'внутри — мини-задания по составу, фасовкам, Пантомеколю и возражениям'], 'Один сюжетный тренажёр с максимальным вовлечением', False)]
    for i, (n, c, items, d, rec) in enumerate(packs):
        x = 56 + i * 500
        bd = 'border:3px solid #1f8a3f;' if rec else ''
        h += f'<div class="box" style="left:{x}px;top:270px;width:470px;height:300px;padding:28px;{bd}">' + ('<span class="chip g" style="position:absolute;right:20px;top:20px">рекомендуем</span>' if rec else '')
        h += f'<div style="font-size:16px;font-weight:800;color:#4fb35a">{c.upper()}</div><div style="font-size:40px;font-weight:900;color:#0f5b2e">{n}</div><p class="small" style="margin:8px 0 18px">{d}</p>'
        h += ''.join(f'<div style="display:flex;gap:10px;align-items:flex-start;margin-bottom:12px;font-size:18px"><b style="color:#1f8a3f">✓</b>{it}</div>' for it in items) + '</div>'
    slide(h, 'Сценарии')

    # Как работаем (без исполнителей)
    h = '<h1 class="T">Как идём к готовому тренажёру</h1><div class="rule"></div>'
    st = [('Выбор', 'вы отмечаете в анкете блоки, механики и стиль'), ('Сценарий', 'тексты ситуаций, реплики, ключи ответов → согласование с мед. отделом'),
          ('Дизайн-макеты', 'все экраны и слои в стиле ролика → согласование'), ('Сборка', 'интерактивный SCORM-модуль для платформы'), ('Запуск', 'проверка на платформе, правки, публикация')]
    for i, (t, d) in enumerate(st):
        x = 56 + i * 300
        h += f'<div class="box" style="left:{x}px;top:200px;width:280px;height:280px;padding:24px"><div class="num" style="width:50px;height:50px;font-size:24px">{i + 1}</div><h3 style="margin-top:16px">{t}</h3><p class="small" style="font-size:16px">{d}</p></div>'
    h += '<div class="lead" style="top:530px;font-size:20px;width:1450px">На каждом экране заранее заложено место под обязательные элементы: номер одобрения материала, пометку «Информация для медицинских и фармацевтических сотрудников» и сноски на источники.</div>'
    slide(h, 'Процесс')

    # Анкета
    Q = []  # (page_title, groups)
    Q.append(('Анкета · 1 из 3: что понравилось', [
        ('Блок 1 · Знаю препарат', ['1А Факт или ловушка', '1Б Живая полка', '1В Три компонента', '1Г Лаборатория+', 'Блок не нужен']),
        ('Блок 2 · Подбираю решение', ['2А Найди на полке', '2Б 10 г или 40 г?', '2В Навигатор', '2Г Аптечный маршрут', 'Блок не нужен']),
        ('Блок 3 · Рекомендую у первого стола', ['3А Соберите рекомендацию', '3Б Возражение у первого стола', '3В Найдите ошибку стажёра', '3Г Смена в аптеке', 'Блок не нужен']),
        ('Сценарий курса', ['Старт: 2 блока', 'Оптимум: 3 блока', 'Практика: один большой сюжет', 'Начать с пилота на одном блоке']),
    ]))
    Q.append(('Анкета · 2 из 3: темы и ситуации', [
        ('Какие темы обязательны', ['40+ лет применения', 'Лидерство категории', 'Состав: 3 компонента', 'Тройное действие', 'Гидрофильная основа', 'Фасовки 10 г / 40 г', 'Перевязочный материал', 'Отличие от Пантомеколя', 'Когда направить к врачу']),
        ('Портреты покупателей', ['Папа с ребёнком', 'Поход / поездка', 'Уход за родственником, стационар', 'Дачник с порезом', 'После тату', 'Молодая мама', 'Скептик', 'Новичок в категории']),
        ('Возражения', ['«Есть зелёнка»', '«Это же антибиотик?»', '«Есть дешевле?»', '«Можно детям?»', '«10 г или 40 г?»', '«Не останется следов?»', '«Как часто перевязывать?»', '«Просто царапина»']),
        ('Что должен уметь фармацевт', ['Выбрать препарат', 'Выбрать фасовку', 'Предложить перевязочный материал', 'Предложить 2 упаковки', 'Ответить на возражение', 'Направить к врачу']),
    ]))
    Q.append(('Анкета · 3 из 3: стиль и опции', [
        ('Наставник', ['Вариант 1 · Анна', 'Вариант 2 · Ольга Викторовна', 'Вариант 3 · Алексей', 'Без наставника']),
        ('Визуальный стиль', ['Как в ролике (зелёный, волны)', 'Фотореалистичные покупатели', 'Упаковки на подиумах', 'Научная графика (модель раны)', 'Иконки в зелёных кругах', 'Хочется смелее / ярче']),
        ('Опции', ['Прогресс', 'Баллы по навыкам', 'Награды', 'Чек рекомендации', 'Памятка в конце', 'Таймер', 'Озвучка наставника', 'Сертификат / допуск', 'Рейтинг']),
        ('Главный результат обучения', ['Знание продукта', 'Правильная рекомендация', 'Выбор фасовки', 'Допрекомендация', 'Отличие от Пантомеколя', 'Работа с возражениями', 'Уверенность у первого стола']),
    ]))
    qi = 0
    for pi, (title, groups) in enumerate(Q):
        h = f'<h1 class="T" style="font-size:40px;top:80px">{title}</h1><div class="rule" style="top:140px"></div><div class="small" style="position:absolute;left:56px;top:155px;z-index:3;font-size:16px">Отметьте всё, что подходит — галочки можно ставить прямо в PDF</div>'
        for gi, (gt, items) in enumerate(groups):
            x = 56 + gi * 376
            h += f'<div class="box q" style="left:{x}px;top:200px;width:360px;height:{470 if pi < 2 else 470}px;padding:20px 20px"><h4 style="font-size:18px;margin-bottom:14px;min-height:46px">{gt}</h4>'
            for it in items:
                qi += 1
                h += f'<div class="qrow"><span class="cb" data-name="q{qi}"></span>{it}</div>'
            h += '</div>'
        h += f'<div class="box" style="left:56px;top:690px;width:1490px;height:80px;padding:14px 20px;z-index:3"><b style="color:#0f5b2e">Комментарий: что добавить или убрать?</b><div class="tf" data-name="c{pi + 1}" style="position:absolute;left:20px;right:20px;top:42px;height:30px;border-bottom:2px solid #a8d88a"></div></div>'
        slide(h, 'Анкета')

    # Спасибо
    h = '<h1 class="T" style="top:250px;font-size:70px">Спасибо!</h1><div class="lead" style="top:360px;width:860px;font-size:26px">Отметьте понравившиеся варианты в анкете — и мы подготовим сценарий и макеты выбранных тренажёров.</div>'
    h += '<div class="pod" style="left:1000px;top:600px;width:560px;height:120px"></div>'
    h += f'<img class="pack" src="{im("pack40")}" style="left:990px;top:455px;width:560px">'
    h += f'<img class="circ" src="{im("nz-mentor-a-praise")}" style="position:absolute;left:1150px;top:110px;width:280px;height:280px;object-position:50% 18%;z-index:2">'
    slide(h, '')

def render_html():
    out = ['<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Левомеколь — тренажёры: предложение</title><link rel="stylesheet" href="deck.css"></head><body>']
    for i, (inner, sec, plain) in enumerate(SLIDES):
        logo = '' if 'class="tagv"' in inner else '<div class="logo"><i></i>NIZHPHARM</div>'
        out.append(f'<section class="slide">{WAVES}{logo}' + (f'<div class="sec">{sec}</div>' if sec and i else '')
                   + inner + (f'<div class="pnum">{i + 1}</div>' if i else '') + '</section>')
    out.append('</body></html>')
    return '\n'.join(out)

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    build()
    open('levomekol-deck.html', 'w').write(render_html())
    print(len(SLIDES), 'slides')
