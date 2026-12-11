"""Презентация-предложение «Стиллавит: тренажёры» — тот же движок, что у Левомеколя (../presentation/build_deck.py),
свой контент и сине-бирюзовая тема. Запуск из этой папки: python3 prep_assets.py && python3 build_stillavit.py
&& node ../presentation/make_pdf.js-аналог (make_pdf.js здесь) && python3 build_pdf.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../presentation'))
os.chdir(HERE)
import build_deck as D
from build_deck import im, screen, chrome, prog, hud, mentor, lvl, HDL, WAVES, variant_slide, storyboard

SLIDES = D.SLIDES
def slide(inner, sec=''):
    D.slide(inner, sec)

def steps_note(title, items):
    return f'<h3>{title}</h3>' + ''.join(
        f'<div style="display:flex;gap:12px;margin:14px 0"><span class="num" style="width:30px;height:30px;font-size:15px">{i + 1}</span><p style="font-size:17px">{x}</p></div>'
        for i, x in enumerate(items))

PK_ST, PK_INT = 'pack-st', 'pack-int'
def pk(name, x, y, h, cls=''):
    return f'<img class="pk {cls}" src="{im(name)}" style="left:{x}px;top:{y}px;height:{h}px">'

# ---------------------------------------------------------------- SCREENS
def scr_symptoms():
    st = [('Сухость и жжение', 'st-ic-drop', True), ('Ощущение «песка», инородного тела', 'st-ic-eye', True),
          ('Покраснение и усталость глаз', 'st-ic-screen', True), ('Бывает только у пожилых', 'st-ic-question', False),
          ('Зуд и раздражение', 'st-ic-flower', False), ('Только при сильной боли', 'st-ic-alert', False)]
    h = ''
    for i, (t, ic, sel) in enumerate(st):
        x = 380 + (i % 2) * 580; y = 185 + (i // 2) * 150
        h += (f'<div class="stmt{" sel" if sel else ""}" style="left:{x}px;top:{y}px"><img class="ib" src="{im(ic)}">'
              f'<span style="flex:1">{t}</span><span class="tick">{"✓" if sel else ""}</span></div>')
    h += mentor('nz-mentor-a-think', role='подсказывает')
    h += '<div class="bubble up" style="left:44px;top:540px;width:300px">Какие жалобы указывают на синдром сухого глаза? Осторожно, есть ловушки!</div>'
    h += '<div style="position:absolute;left:880px;top:650px;z-index:6"><span class="btn" style="font-size:22px;padding:15px 40px">Проверить</span></div>'
    return chrome('Узнайте сухой глаз', 'Отметьте признаки синдрома сухого глаза', hud('<span class="coin"></span> 3 / 4')) + h

def scr_trends():
    cols = [('st-ic-layers', 'Комплексный подход', ['3 компонента в одном флаконе']),
            ('st-ic-shield', 'Переносимость', ['Без агрессивных консервантов¹']),
            ('st-ic-lens', 'Удобство', ['Не нужно снимать линзы'])]
    h = ''
    for i, (ic, t, cards) in enumerate(cols):
        x = 70 + i * 500
        h += (f'<div style="position:absolute;left:{x}px;top:180px;width:470px;height:270px;background:#ffffffc0;border:2.5px dashed #8fbf8f;border-radius:26px;z-index:3;padding:22px;text-align:center">'
              f'<img src="{im(ic)}" style="width:80px;border-radius:50%"><div style="font-size:24px;font-weight:800;color:#0f5b2e;margin:8px 0 16px">{t}</div>')
        for c in cards:
            h += f'<div class="card okc" style="min-width:0;justify-content:center;font-size:19px;height:64px;margin-bottom:12px">{c} ✓</div>'
        h += '</div>'
    pool = ['Для длительного ежедневного применения', 'Увлажнение + восстановление + противовоспалительное', 'Одно средство вместо нескольких']
    h += '<div class="cards" style="left:70px;width:1470px;top:480px;gap:20px">' + ''.join(
        f'<div class="card" style="min-width:0;font-size:18px;height:64px;padding:0 18px">{HDL}{p}</div>' for p in pool) + '</div>'
    h += f'<div class="card drag" style="left:600px;top:330px;font-size:18px;height:64px">{HDL}Подходит для длительного применения</div>'
    h += ('<div style="position:absolute;left:70px;top:590px;width:1470px;z-index:4;background:#fff;border-radius:20px;padding:18px 26px;box-shadow:0 10px 24px #0f5b2e1c;display:flex;gap:20px;align-items:center">'
          f'<img src="{im("nz-mentor-a")}" style="width:70px;height:70px;border-radius:50%;object-fit:cover;object-position:50% 18%">'
          '<div style="flex:1"><div class="qtag">Финал: ваша речь за 30 секунд</div><div style="font-size:20px;color:#9fb6a5;font-style:italic">«Стиллавит — три компонента в одном флаконе, без агрессивных консервантов¹, и линзы снимать не нужно…»</div></div></div>')
    return chrome('Три тренда — три аргумента', 'Разложите свойства Стиллавита по трендам слезозаместительной терапии', hud('3 / 6')) + h

COMP = [('st-med-ha', 'Гиалуронат натрия', 'увлажнение'), ('st-med-panthenol', 'D-пантенол', 'восстановление эпителия'),
        ('st-med-chondroitin', 'Хондроитина сульфат', 'против воспаления и отёка')]

def scr_lab1(state='start'):
    h = '<div class="labbox" style="left:370px;top:175px;width:1170px;height:440px"><div class="labcap">Этап 1 · компоненты и функции</div></div>'
    fns = ['Увлажнение глазной поверхности', 'Восстановление эпителия роговицы', 'Снижение воспаления и отёка']
    for i, ((img, n, f), fn) in enumerate(zip(COMP, fns)):
        cls = ''; slot = '+ перетащите сюда'; mark = ''
        if state == 'ok' and i == 0:
            cls = 'ok'; slot = '<div class="card okc" style="height:56px;min-width:250px;font-size:19px">Гиалуронат натрия</div>'; mark = '<div class="mark y" style="right:42px;top:-6px">✓</div>'
        elif state == 'ok':
            cls = 'dim'
        sl = 'style="border:0;background:none"' if slot.startswith('<div') else ''
        h += (f'<div class="zone {cls}" style="left:{410 + i * 380}px;top:233px">{mark}<div class="c"><img src="{im(img)}"></div>'
              f'<div class="fn">{fn}</div><div class="slot" {sl}>{slot}</div></div>')
    names = ['D-пантенол', 'Хондроитина сульфат', 'Гиалуронат натрия']
    h += '<div class="cards" style="left:370px;width:1170px;top:648px">' + ''.join(
        f'<div class="card{" ghost" if (state == "ok" and n == "Гиалуронат натрия") else ""}">{HDL}{n}</div>' for n in names) + '</div>'
    h += mentor('nz-mentor-a')
    if state == 'start':
        h += '<div class="bubble up" style="left:40px;top:540px;width:300px">Соберём формулу Стиллавита: за что отвечает каждый компонент?</div>'
    else:
        h += ('<div class="shade"></div><div class="pop okp" style="left:820px;top:230px"><h3><i>✓</i>Верно!</h3>'
              '<p><b>Гиалуронат натрия</b> связывает воду и удерживает увлажнение на поверхности глаза.</p>'
              '<p class="small" style="margin-top:10px">Анимация: капли «прилипают» к поверхности глаза</p><span class="btn" style="margin-top:14px">Дальше</span></div>')
    return chrome('Лаборатория трёх компонентов', 'Этап 1: соотнесите компонент с функцией', prog(0 if state == 'start' else 1)) + h

def scr_lab2(state='drag'):
    h = ''
    h += (f'<div style="position:absolute;left:520px;top:165px;width:480px;height:120px;background:#5d7d99;border-radius:22px;z-index:3;display:flex;align-items:center;gap:20px;padding:0 24px;color:#fff;font-size:26px;font-weight:800">'
          f'<img src="{im(PK_ST)}" style="height:100px;border-radius:6px">СТИЛЛАВИТ</div>'
          f'<div style="position:absolute;left:1030px;top:165px;width:500px;height:120px;background:#17507f;border-radius:22px;z-index:3;display:flex;align-items:center;gap:20px;padding:0 24px;color:#fff;font-size:26px;font-weight:800">'
          f'<img src="{im(PK_INT)}" style="height:100px;border-radius:6px">СТИЛЛАВИТ ИНТЕНСИВ</div>')
    rows = [('Гиалуронат натрия', '0,16%', '0,18%'), ('D-пантенол', '1%', '5%'), ('Хондроитина сульфат', '0,05%', '0,07%')]
    for i, (n, a, b) in enumerate(rows):
        y = 315 + i * 120
        h += f'<div style="position:absolute;left:80px;top:{y + 18}px;width:420px;font-size:24px;font-weight:800;color:#0f5b2e;z-index:3"><img src="{im(COMP[i][0])}" style="width:56px;height:56px;border-radius:50%;vertical-align:middle;margin-right:14px">{n}</div>'
        for j, v in enumerate((a, b)):
            x = 520 + j * 510
            filled = state == 'final' or (state in ('drag', 'err') and i == 0)
            bad = state == 'err' and i == 1 and j == 0
            if bad:
                cell = '<b style="color:#c96a14">5% ✕</b>'; st = 'border:3px solid #e8892b;background:#fff6ec'
            elif filled:
                cell = f'<b style="color:#1f8a3f">{v}</b>'; st = 'border:3px solid #1f8a3f;background:#f0faea'
            else:
                cell = '<span style="color:#8aa896">+ перенесите значение</span>'; st = 'border:2.5px dashed #8fbf8f;background:#ffffffc0'
            hl = 'box-shadow:0 0 0 6px #4fb35a55;' if (state == 'final' and i == 1 and j == 1) else ''
            h += f'<div style="position:absolute;left:{x}px;top:{y}px;width:{480 if j == 0 else 500}px;height:92px;border-radius:18px;{st};{hl}display:flex;align-items:center;justify-content:center;font-size:30px;z-index:3">{cell}</div>'
    if state != 'final':
        h += '<div class="cards" style="left:520px;width:1010px;top:690px;gap:16px">' + ''.join(
            f'<div class="card" style="min-width:0;width:110px;justify-content:center;font-size:22px;padding:0">{v}</div>' for v in ['1%', '5%', '0,05%', '0,07%']) + '</div>'
        h += '<div style="position:absolute;left:80px;top:700px;font-size:20px;font-weight:700;color:#13703a;z-index:3">Этап 2 из 2 · концентрации</div>'
    if state == 'drag':
        h += '<div class="card drag" style="left:1180px;top:470px;width:120px;min-width:0;justify-content:center;font-size:24px;padding:0">5%</div>'
    if state == 'err':
        h += ('<div class="shade"></div><div class="pop badp" style="left:560px;top:250px"><h3><i>!</i>Почти, но нет</h3>'
              '<p><b>5% D-пантенола</b> — это Стиллавит Интенсив: усиленная формула для заживления. В Стиллавите — 1%.</p>'
              '<span class="btn o" style="margin-top:16px">Попробовать ещё раз</span></div>')
    if state == 'final':
        h += ('<div style="position:absolute;left:80px;top:690px;width:1450px;z-index:4;background:#fff;border-radius:20px;padding:18px 26px;box-shadow:0 10px 24px #0f5b2e1c;display:flex;align-items:center;gap:24px">'
              '<div style="font-size:22px;font-weight:800;color:#0f5b2e;flex:1">Одинаковый состав — разные концентрации и показания. <span style="color:#1f8a3f">D-пантенол 5%</span> в Интенсиве — фокус на заживлении.</div><span class="btn">Завершить</span></div>')
    sub = {'drag': 'Этап 2: перенесите концентрации в формулы', 'err': 'Этап 2: перенесите концентрации в формулы', 'final': 'Формулы собраны'}[state]
    return chrome('Соберите формулу', sub, prog(2 if state != 'final' else 3)) + h

def scr_micro():
    h = '<div class="labbox" style="left:60px;top:175px;width:860px;height:500px"><div class="labcap">Поверхность глаза под увеличением</div></div>'
    h += f'<img class="circ" src="{im("st-med-dry")}" style="position:absolute;left:110px;top:250px;width:330px;height:330px;z-index:3">'
    h += f'<img class="circ" src="{im("st-med-moist")}" style="position:absolute;left:540px;top:250px;width:330px;height:330px;z-index:3;box-shadow:0 0 0 5px #1f8a3f,0 0 40px 8px #4fb35a88">'
    h += '<div class="lbl" style="left:160px;top:600px">Слёзная плёнка нарушена</div><div class="lbl" style="left:575px;top:600px;background:#1f8a3f;color:#fff">После увлажнения</div>'
    h += '<div style="position:absolute;left:110px;top:205px;z-index:4">' + ''.join(f'<span class="chip s{" g" if i == 0 else ""}">{t}</span>' for i, t in enumerate(['Увлажнение', 'Восстановление', 'Воспаление'])) + '</div>'
    h += '<div style="position:absolute;left:960px;top:180px;width:580px;z-index:4"><div class="qtag">Слой «Увлажнение»</div><div style="font-size:24px;font-weight:800;color:#0f5b2e;margin-bottom:14px">Какой компонент работает в этом слое?</div>'
    for (img, n, f), sel in zip(COMP, [True, False, False]):
        c = 'border-color:#1f8a3f;background:#f0faea' if sel else ''
        h += (f'<div style="display:flex;align-items:center;gap:14px;background:#fff;border:3px solid #fff;border-radius:16px;padding:12px 16px;margin-bottom:12px;font-size:20px;font-weight:700;box-shadow:0 6px 14px #0f5b2e14;{c}">'
              f'<img src="{im(img)}" style="width:52px;height:52px;border-radius:50%">{n}<span class="tick" style="margin-left:auto;width:32px;height:32px;border-radius:9px;border:3px solid {"#1f8a3f" if sel else "#4fb35a"};background:{"#1f8a3f" if sel else "#fff"};color:#fff;display:flex;align-items:center;justify-content:center;font-weight:900">{"✓" if sel else ""}</span></div>')
    h += '<div style="background:#fff;border-radius:16px;padding:14px 18px;font-size:18px;box-shadow:0 6px 14px #0f5b2e14;border-left:6px solid #1f8a3f"><b>Гиалуронат натрия</b> — гидрофильный и мукоадгезивный: связывает воду и «держится» на поверхности глаза.</div></div>'
    return chrome('Под микроскопом', 'Включайте слои и находите, где работает каждый компонент', prog(1)) + h

def scr_risk():
    ppl = [('st-buyer-office', 'Офис'), ('st-buyer-gamer', 'Геймер'), ('st-buyer-flyer', 'Перелёты'), ('st-buyer-lenses', 'Линзы'),
           ('st-buyer-senior', 'Пожилой возраст'), ('st-buyer-lasik', 'После лазерной коррекции')]
    h = ''
    for i, (img, t) in enumerate(ppl):
        x = 90 + (i % 3) * 330; y = 170 + (i // 3) * 270
        on = i in (0, 1, 2, 3, 4)
        h += (f'<div style="position:absolute;left:{x}px;top:{y}px;width:300px;height:250px;border-radius:22px;overflow:hidden;z-index:3;border:5px solid {"#1f8a3f" if on else "#fff"};box-shadow:0 10px 24px #0f5b2e22">'
              f'<img src="{im(img)}" style="width:100%;height:100%;object-fit:cover;object-position:50% 22%"><div class="lbl" style="left:12px;bottom:12px;top:auto">{t}</div>'
              + ('<div class="mark y" style="right:10px;top:10px;width:44px;height:44px;font-size:24px">✓</div>' if on else '') + '</div>')
    h += ('<div style="position:absolute;left:1110px;top:170px;width:430px;z-index:4;background:#fff;border-radius:24px;padding:24px;box-shadow:0 14px 30px #0f5b2e22">'
          '<div class="qtag">Неожиданный финал</div><div style="font-size:24px;font-weight:800;color:#0f5b2e;margin-bottom:10px">В зоне риска — все шестеро</div>'
          '<p>Окружающая среда, экраны, линзы, лазерная коррекция, возраст, пол, курение, лекарства… Потенциальный покупатель увлажняющих средств — <b>любой человек</b>.</p>'
          '<span class="btn" style="margin-top:14px">Дальше</span></div>')
    return chrome('Кто в зоне риска?', 'Отметьте всех, кому может понадобиться увлажнение глаз', hud('5 / 6')) + h

def scr_travel(state='route'):
    h = (f'<div class="buyer" style="left:60px;top:170px;width:260px;height:300px"><img src="{im("st-buyer-flyer")}"></div>'
         '<div class="bubble buyer lf" style="left:350px;top:180px;width:620px">Ольга, 42 года: «После перелётов глаза сухие и усталые»</div>')
    stops = [('08:00', 'Аэропорт', 'Смартфон', 'st-scene-airport'), ('11:00', 'Перелёт', 'Сухой воздух', 'st-scene-plane'), ('16:00', 'Гостиница', 'Ноутбук, кондиционер', 'st-scene-hotel')]
    if state in ('start', 'route'):
        h += '<svg class="route" viewBox="0 0 1600 900"><path d="M200 640 C420 560 560 700 760 610 S1140 540 1400 620" fill="none" stroke="#a8d88a" stroke-width="10" stroke-dasharray="2 18" stroke-linecap="round"/></svg>'
        for i, (t, n, f, img) in enumerate(stops):
            x = 350 + i * 400; found = state == 'route' and i < 2
            h += (f'<div style="position:absolute;left:{x}px;top:300px;width:370px;background:#fff;border-radius:22px;overflow:hidden;z-index:4;box-shadow:0 10px 24px #0f5b2e22;border:3px solid {"#1f8a3f" if found else "#fff"}">'
                  f'<img src="{im(img)}" style="width:100%;height:190px;object-fit:cover"><div style="padding:14px 18px"><b style="color:#4fb35a">{t}</b> <b style="font-size:22px;color:#0f5b2e">{n}</b>'
                  f'<div style="margin-top:8px">{"<span class=&quot;chip s g&quot;>✓ " + f + "</span>" if found else "<span class=&quot;chip s&quot;>+ Отметить фактор</span>"}</div></div></div>')
        h += f'<div class="lbl" style="left:70px;top:500px;font-size:20px">Найдено: {2 if state == "route" else 0} из 3</div>'
    if state == 'choice':
        for i, (n, img, s) in enumerate([('Стиллавит', PK_ST, 'okc'), ('Стиллавит Интенсив', PK_INT, ''), ('К офтальмологу', None, '')]):
            x = 350 + i * 400
            inner = f'<img src="{im(img)}" style="height:150px">' if img else f'<img src="{im("st-ic-doctor")}" style="width:120px;border-radius:50%;margin:15px 0">'
            h += (f'<div style="position:absolute;left:{x}px;top:300px;width:370px;height:300px;background:#fff;border-radius:22px;z-index:4;text-align:center;padding-top:26px;box-shadow:0 10px 24px #0f5b2e22;border:3px solid {"#1f8a3f" if s else "#fff"}">'
                  f'{inner}<div style="font-size:22px;font-weight:800;color:#0f5b2e;margin-top:14px">{n}</div></div>')
        h += '<div class="mark y" style="left:690px;top:280px">✓</div>'
        h += ('<div style="position:absolute;left:350px;top:630px;width:1170px;z-index:5;background:#fff;border-radius:18px;padding:14px 20px;box-shadow:0 8px 20px #0f5b2e1e;font-size:19px">'
              '<b style="color:#0f5b2e">Аргумент:</b> лёгкий дискомфорт без тревожных симптомов → ежедневное увлажнение и стабилизация слёзной плёнки. Боль или снижение зрения — сразу к офтальмологу.</div>')
    if state == 'final':
        h += ('<div style="position:absolute;left:350px;top:290px;width:1180px;z-index:4;background:#fff;border-radius:24px;padding:26px 30px;box-shadow:0 14px 30px #0f5b2e22;display:flex;gap:30px">'
              f'<div style="flex:1"><div class="qtag">Профиль покупателя</div><div style="font-size:26px;font-weight:800;color:#0f5b2e;margin:6px 0 12px">Ольга — «глаза путешественника»</div>'
              '<p>Факторы риска: экраны, сухой воздух в самолёте и гостинице.</p><p style="margin-top:8px">Рекомендация: <b>Стиллавит</b> — ежедневно, в том числе в поездках. Линзы снимать не нужно.</p></div>'
              f'<img src="{im(PK_ST)}" style="height:220px"></div>')
        h += '<div style="position:absolute;left:350px;top:600px;z-index:4"><span class="btn">Завершить</span></div>'
    sub = {'start': 'Пройдите маршрут Ольги и найдите факторы риска', 'route': 'Пройдите маршрут Ольги и найдите факторы риска', 'choice': 'Что вы порекомендуете?', 'final': ''}[state]
    return chrome('Глаза путешественника', sub, hud('Шаг 1 из 2' if state in ('start', 'route') else ('Шаг 2 из 2' if state == 'choice' else 'Готово'))) + h

def scr_detective():
    h = (f'<div class="buyer" style="left:60px;top:170px;width:300px;height:360px"><img src="{im("st-buyer-allergy")}"></div>'
         f'<img src="{im("st-scene-pollen")}" style="position:absolute;left:60px;top:560px;width:300px;height:160px;object-fit:cover;border-radius:18px;border:5px solid #fff;z-index:3">'
         '<div class="bubble buyer lf" style="left:390px;top:175px;width:760px">Ирина, 40 лет: «Весной глаза часто чешутся и раздражены»</div>')
    qs = [('Когда усиливаются жалобы?', 'После прогулок, в период цветения', True), ('Есть ли диагноз и назначения врача?', 'Сезонная аллергия, терапию назначил аллерголог', True),
          ('Есть ли боль или ухудшение зрения?', 'Нет', True), ('Сколько времени проводите за экраном?', '', False)]
    for i, (q, a, sel) in enumerate(qs):
        y = 300 + i * 100
        h += (f'<div style="position:absolute;left:390px;top:{y}px;width:760px;min-height:84px;background:#fff;border-radius:18px;padding:14px 20px;z-index:4;box-shadow:0 6px 14px #0f5b2e14;border:3px solid {"#1f8a3f" if sel else "#fff"};display:flex;gap:14px;align-items:center">'
              f'<span class="tick" style="flex:none;width:32px;height:32px;border-radius:9px;border:3px solid {"#1f8a3f" if sel else "#4fb35a"};background:{"#1f8a3f" if sel else "#fff"};color:#fff;display:flex;align-items:center;justify-content:center;font-weight:900">{"✓" if sel else ""}</span>'
              f'<div><b style="font-size:20px;color:#0f5b2e">{q}</b>' + (f'<div style="font-size:17px;color:#2a4434;margin-top:3px">→ {a}</div>' if a else '') + '</div></div>')
    h += ('<div style="position:absolute;left:1180px;top:175px;width:360px;z-index:4;background:#fff;border-radius:22px;padding:22px;box-shadow:0 14px 30px #0f5b2e22">'
          '<div class="qtag">Приоритетные вопросы: 3 из 3</div><div style="font-size:22px;font-weight:800;color:#0f5b2e;margin:8px 0">Тактика</div>'
          '<p style="font-size:17px"><b>Стиллавит</b> — как дополнительное увлажнение: снижает уровень аллергенов на поверхности глаза. Совместное применение — после согласования с врачом. Не заменяет лечение аллергии.</p>'
          f'<img src="{im(PK_ST)}" style="height:140px;display:block;margin:14px auto 0"></div>')
    return chrome('Фармацевтический детектив', 'Выберите три вопроса, которые нужно задать в первую очередь', hud('Дело № 3')) + h

def scr_triage(state='drag'):
    zones = [(PK_ST, 'Стиллавит', 'ежедневное увлажнение, лёгкие проявления'), (PK_INT, 'Стиллавит Интенсив', 'конъюнктивит, кератит, после операций и травм'), (None, 'К офтальмологу', 'боль, снижение зрения')]
    h = ''
    for i, (p_, n, d) in enumerate(zones):
        x = 90 + i * 480
        hot = state == 'drag' and i == 1; bad = state == 'err' and i == 0
        bc = '#1f8a3f' if hot else ('#e8892b' if bad else '#d5ecc6')
        inner = f'<img src="{im(p_)}" style="height:150px">' if p_ else f'<img src="{im("st-ic-alert")}" style="width:120px;border-radius:50%;margin:15px 0">'
        h += (f'<div style="position:absolute;left:{x}px;top:430px;width:450px;height:330px;background:#fff;border-radius:24px;border:3px solid {bc};box-shadow:0 10px 24px #0f5b2e18;z-index:3;text-align:center;padding-top:22px">'
              f'{inner}<div style="font-size:23px;font-weight:800;color:#0f5b2e;margin-top:10px">{n}</div><div class="small" style="padding:0 20px">{d}</div></div>')
    sx, sy, rot = (620, 220, 'transform:rotate(-3deg);') if state == 'drag' else (520, 190, '')
    h += (f'<div style="position:absolute;left:{sx}px;top:{sy}px;width:560px;background:#0f5b2e;color:#fff;border-radius:22px;padding:20px 26px;z-index:8;box-shadow:0 20px 40px #0f3d2250;{rot}">'
          '<div style="font-size:14px;letter-spacing:.12em;color:#b9e39b;font-weight:800">СИТУАЦИЯ 5 ИЗ 8</div><div style="font-size:26px;font-weight:800;margin-top:6px">Месяц назад операция на глазах, врач рекомендовал увлажнение и восстановление</div></div>')
    if state == 'err':
        h += ('<div class="shade"></div><div class="pop badp" style="left:640px;top:330px"><h3><i>!</i>Не та полка</h3>'
              '<p>После офтальмологических операций нужна поддержка восстановления — это <b>Стиллавит Интенсив</b> с 5% D-пантенола.</p>'
              '<span class="btn o" style="margin-top:14px">Попробовать ещё раз</span></div>')
    return chrome('Стиллавит, Интенсив или врач?', 'Распределите ситуации покупателей', hud('5 / 8')) + h

def scr_forgot(state='hint'):
    h = (f'<div class="buyer" style="left:60px;top:170px;width:300px;height:380px"><img src="{im("st-buyer-postop")}"></div>'
         '<div class="bubble buyer lf" style="left:390px;top:175px;width:760px">Наталья, 56 лет: «Врач назначил Стиллавит, но я забыла, какой именно!»</div>')
    for i, (n, p_, sel) in enumerate([('Стиллавит', PK_ST, False), ('Стиллавит Интенсив', PK_INT, True)]):
        x = 390 + i * 390
        h += (f'<div style="position:absolute;left:{x}px;top:300px;width:360px;height:280px;background:#fff;border-radius:22px;z-index:4;text-align:center;padding-top:22px;box-shadow:0 10px 24px #0f5b2e1e;border:3px solid {"#1f8a3f" if sel and state != "hint" else "#fff"}">'
              f'<img src="{im(p_)}" style="height:160px"><div style="font-size:22px;font-weight:800;color:#0f5b2e;margin-top:12px">{n}</div></div>')
    if state != 'hint':
        h += '<div class="mark y" style="left:1110px;top:280px">✓</div>'
    h += '<div style="position:absolute;left:1180px;top:300px;width:360px;z-index:4"><div class="qtag">Подсказки пациентки</div>'
    for i, t in enumerate(['«Стиллавит»', '«После операции»', '«Врач говорил про 5% D-пантенола»']):
        on = state != 'hint' or i < 2
        key = i == 2 and state != 'hint'
        h += f'<div style="background:{"#e3f5d6" if key else "#fff"};border:3px solid {"#1f8a3f" if key else "#fff"};border-radius:16px;padding:14px 18px;margin-top:10px;font-size:19px;font-weight:700;color:#0f5b2e;box-shadow:0 6px 14px #0f5b2e14;{"" if on else "opacity:.45"}">{t if on else "? открыть подсказку"}</div>'
    h += '</div>'
    if state != 'hint':
        h += ('<div style="position:absolute;left:390px;top:610px;width:1150px;z-index:5;background:#fff;border-radius:18px;padding:16px 22px;box-shadow:0 8px 20px #0f5b2e1e;font-size:19px">'
              '<b style="color:#1f8a3f">Реплика провизора:</b> «Вероятно, это Стиллавит Интенсив — в нём 5% D-пантенола. Давайте сверим с выпиской или уточним у врача».</div>')
    return chrome('Забытое название', 'Сопоставьте подсказки пациентки с одним из двух средств', hud('Подсказки: 3 / 3' if state != 'hint' else 'Подсказки: 2 / 3')) + h

def scr_addon():
    h = (f'<div class="buyer" style="left:60px;top:170px;width:320px;height:420px"><img src="{im("st-buyer-senior")}"></div>'
         '<div class="bubble buyer up" style="left:60px;top:615px;width:320px;font-size:18px">«Мне по рецепту, вот эти капли. Капаю давно»</div>')
    h += ('<div style="position:absolute;left:420px;top:170px;width:520px;z-index:4;background:#fff;border-radius:22px;padding:22px;box-shadow:0 10px 24px #0f5b2e1e">'
          '<div class="qtag">Что важно заметить</div><div style="font-size:22px;font-weight:800;color:#0f5b2e;margin:6px 0 12px">В составе капель — бензалкония хлорид</div>'
          '<p style="font-size:18px">Консервант, который при длительном применении может раздражать глазную поверхность.</p></div>')
    opts = [('A', 'Ничего не предлагать — капли же по рецепту', ''), ('B', 'Предложить Стиллавит Интенсив для защиты глазной поверхности и комфортного продолжения терапии', 'sel'), ('C', 'Посоветовать заменить капли на Стиллавит', '')]
    y = 400
    for L, t, c in opts:
        h += f'<div class="opt {c}" style="left:420px;top:{y}px;width:520px;font-size:18px"><b class="L">{L}</b>{t}</div>'; y += 120 if c else 85
    h += ('<div style="position:absolute;left:980px;top:170px;width:560px;height:480px;z-index:4;background:#fff;border-radius:22px;padding:24px;box-shadow:0 10px 24px #0f5b2e1e;text-align:center">'
          '<div class="qtag">Корзина покупателя</div><div style="display:flex;justify-content:center;align-items:flex-end;gap:30px;margin-top:20px;height:230px">'
          f'<div style="width:90px;height:180px;border-radius:14px;background:linear-gradient(180deg,#e9eef2,#cfd8df);box-shadow:inset 0 0 0 2px #fff"></div><div style="font-size:50px;color:#4fb35a;font-weight:900">+</div><img src="{im(PK_INT)}" style="height:220px"></div>'
          '<div style="font-size:21px;font-weight:800;color:#0f5b2e;margin-top:16px">Его капли + Стиллавит Интенсив</div><p class="small" style="margin-top:6px">Интенсив не заменяет назначенное лечение — он защищает поверхность глаза</p></div>')
    h += '<div class="stamp" style="left:1340px;top:600px">ДОПРОДАЖА</div>'
    return chrome('Защита к каплям', 'Найдите повод для дополнительной рекомендации', hud('Покупатель 2 из 4')) + h

def scr_dialog():
    h = f'<div class="buyer" style="left:60px;top:170px;width:420px;height:560px"><img src="{im("st-buyer-lenses")}"></div>'
    h += '<div class="bubble buyer lf" style="left:510px;top:175px;width:640px">«Я ношу линзы. Мне их каждый раз снимать, чтобы закапать?»</div>'
    opts = [('A', '«Да, линзы всегда нужно снимать»', ''), ('B', '«Нет, Стиллавит не требует снятия линз — его удобно использовать каждый день, в том числе с линзами»¹', 'sel'), ('C', '«Не знаю, посмотрите в интернете»', '')]
    y = 300
    for L, t, c in opts:
        h += f'<div class="opt {c}" style="left:510px;top:{y}px;width:640px"><b class="L">{L}</b>{t}</div>'; y += 140 if c else 95
    h += '<div class="meter" style="left:1190px;top:180px;width:340px"><b style="color:#0f5b2e">Доверие покупателя</b><div class="bar"><i style="width:78%"></i></div></div>'
    h += mentor('nz-mentor-a-think', 'Анна', 'суфлёр-наставник', x=1230, y=290).replace('width:230px;height:230px', 'width:200px;height:200px')
    h += '<div class="bubble up" style="left:1190px;top:570px;width:350px;font-size:17px">Удобство — один из трёх трендов. Назовите его как аргумент</div>'
    return chrome('Вопрос у первого стола', '', hud('Диалог 2 из 4')) + h

def scr_shift(state='play'):
    h = f'<div style="position:absolute;inset:0;z-index:0"><img src="{im("nz-scene-counter")}" style="width:100%;height:100%;object-fit:cover;opacity:.3;filter:hue-rotate(60deg) saturate(.6)"></div>'
    q = ['st-buyer-office', 'st-buyer-gamer', 'st-buyer-lenses', 'st-buyer-postop', 'st-buyer-allergy', 'st-buyer-senior']
    if state != 'final':
        h += '<div style="position:absolute;left:430px;top:150px;display:flex;gap:16px;z-index:4;align-items:center">'
        for i, b in enumerate(q):
            st = 'opacity:.45;filter:grayscale(1)' if i < 2 else ('' if i == 2 else 'opacity:.85')
            ring = 'box-shadow:0 0 0 5px #1f8a3f' if i == 2 else ''
            h += f'<img class="av" src="{im(b)}" style="width:68px;height:68px;{st};{ring}">'
        h += '</div>'
    steps = lambda a: '<div style="position:absolute;left:430px;top:640px;display:flex;gap:12px;z-index:5">' + ''.join(
        f'<span class="chip{" g" if i < a else ""}" style="font-size:18px;padding:9px 18px">{i + 1} · {t}{" ✓" if i < a else ""}</span>' for i, t in enumerate(['Средство', 'Аргумент', 'Дополнительно'])) + '</div>'
    if state == 'start':
        h += mentor('nz-mentor-a', x=120, y=250).replace('width:230px;height:230px', 'width:300px;height:300px')
        h += ('<div class="bubble lf" style="left:500px;top:260px;width:840px;font-size:28px;font-weight:600;line-height:1.4">«Сегодня к вам придут 6 покупателей с жалобами на глаза. '
              'Для каждого: Стиллавит, Интенсив или врач — и сильный аргумент. Удачной смены!»<br><span class="btn" style="margin-top:20px">Начать смену</span></div>')
        h += '<div style="position:absolute;left:500px;top:560px;display:flex;gap:18px;z-index:5">' + ''.join(
            f'<div style="background:#fff;border-radius:20px;padding:16px 20px;display:flex;gap:14px;align-items:center;box-shadow:0 8px 20px #0f5b2e1e;width:260px"><img src="{im(ic)}" style="width:62px;border-radius:50%"><div><b style="color:#0f5b2e;font-size:19px">{t}</b><div class="small">{d}</div></div></div>'
            for ic, t, d in [('st-ic-target', 'Средство', 'Стиллавит или Интенсив'), ('st-ic-chat', 'Аргумент', 'состав, тренды, линзы'), ('st-ic-alert', 'Красный флаг', 'когда к офтальмологу')]) + '</div>'
        hd = hud('🕘 Смена 09:00')
    elif state == 'play':
        h += steps(1)
        h += f'<div class="buyer" style="left:60px;top:250px;width:340px;height:500px"><img src="{im("st-buyer-lenses")}"></div>'
        h += '<div class="bubble buyer lf" style="left:430px;top:260px;width:560px">«К вечеру глаза сухие, ношу линзы. Что посоветуете на каждый день?»</div>'
        for i, (n, c) in enumerate([('Стиллавит', 'sel'), ('Стиллавит Интенсив', ''), ('К офтальмологу', ''), ('Ничего не нужно', '')]):
            h += f'<div class="card {c}" style="position:absolute;left:{430 + (i % 2) * 290}px;top:{420 + (i // 2) * 90}px;min-width:0;width:270px;font-size:20px;z-index:5">{n}</div>'
        h += ('<div class="check" style="left:1060px;top:250px;width:470px;padding-bottom:40px"><h5>Чек смены</h5>'
              '<div class="ln on"><span>1. Офис: Стиллавит ежедневно</span><span>✓</span></div><div class="ln on"><span>2. Геймер: Стиллавит</span><span>✓</span></div>'
              '<div class="ln"><span>3. Линзы: …</span><span></span></div><div class="ln todo"><span>4. После операции</span><span></span></div>'
              '<div class="ln todo"><span>5. Аллергия</span><span></span></div><div class="ln todo"><span>6. Капли с консервантом</span><span></span></div></div>')
        hd = hud('🕘 Смена 11:20', 'Покупатель 3 из 6')
    elif state == 'err':
        h += steps(2)
        h += f'<div class="buyer" style="left:60px;top:250px;width:340px;height:500px"><img src="{im("st-buyer-senior")}"></div>'
        h += '<div class="bubble buyer lf" style="left:430px;top:260px;width:520px">«Мне только мои капли по рецепту, спасибо»</div>'
        h += ('<div class="pop badp" style="left:430px;top:360px;width:640px"><h3><i>!</i>Допродажа пропущена</h3>'
              '<p>В его каплях — бензалкония хлорид. Стиллавит Интенсив защитит глазную поверхность и сделает терапию комфортнее.</p></div>')
        h += mentor('nz-mentor-a-think', 'Анна', 'наставник', x=1170, y=250)
        h += '<div class="bubble up" style="left:1150px;top:560px;width:380px;font-size:18px">«Посмотрите состав его капель — там есть повод для заботы»</div>'
        hd = hud('🕘 Смена 15:40', 'Покупатель 6 из 6')
    else:
        h += ('<div class="check" style="left:120px;top:180px;width:620px;padding:26px 26px 34px"><h5 style="font-size:24px">Чек смены · 6 покупателей</h5>'
              + ''.join(f'<div class="ln on"><span>{t}</span><span>{v}</span></div>' for t, v in
                        [('Выбор средства', '6/6'), ('Стиллавит или Интенсив', '5/6'), ('Аргумент', '5/6'), ('Допродажа к каплям', '0/1'), ('Красные флаги', '1/1')])
              + '<div class="ln" style="font-size:20px;font-weight:800;border:0;padding-top:12px"><span>ИТОГ</span><span>85%</span></div></div>')
        h += '<div class="stamp" style="left:520px;top:600px;font-size:24px">СМЕНА ЗАКРЫТА</div>'
        h += f'<div class="cert" style="left:860px;top:180px;width:640px"><img src="{im("st-ic-medal")}" style="width:110px;border-radius:50%"><div style="font-size:28px;font-weight:800;color:#0f5b2e;margin-top:10px">Эксперт по увлажнению</div><p style="margin-top:8px">Вы верно подобрали средство каждому покупателю и вовремя заметили красный флаг</p><p class="small" style="margin-top:14px">Подтянуть: допродажа Интенсива к каплям с консервантом</p></div>'
        h += '<div style="position:absolute;left:860px;top:590px;display:flex;gap:14px;z-index:5">' + ''.join(
            f'<div style="background:#fff;border-radius:16px;padding:12px 16px;text-align:center;box-shadow:0 8px 20px #0f5b2e1e;width:200px;{"opacity:.45" if not on else ""}"><img src="{im(ic)}" style="width:50px;border-radius:50%"><div style="font-weight:800;color:#0f5b2e;font-size:16px;margin-top:4px">{t}</div></div>'
            for ic, t, on in [('st-ic-drop', 'Эксперт по увлажнению', True), ('st-ic-cart', 'Мастер допродажи', False), ('st-ic-alert', 'Внимание к красным флагам', True)]) + '</div>'
        hd = hud('🕘 Смена 18:00')
    return chrome('Смена в аптеке', '', hd) + h

NOTE_LAB = steps_note('Как идёт пользователь', ['Этап 1: перетаскивает компоненты к функциям', 'Верно: анимация действия на поверхности глаза', 'Этап 2: раскладывает концентрации по двум формулам', 'Ошибка: пояснение, чем формулы отличаются', 'Финал: сравнение формул, акцент на D-пантеноле 5%'])
NOTE_TRAVEL = steps_note('Как идёт пользователь', ['Знакомится с Ольгой и её жалобой', 'Открывает 3 остановки маршрута, отмечает факторы риска', 'Выбирает средство и аргумент', 'При боли или снижении зрения — к офтальмологу', 'Финал: профиль покупателя и рекомендация'])
NOTE_SHIFT = steps_note('Как идёт смена', ['Наставник открывает смену', 'Подходят 6 покупателей с жалобами на глаза', 'Для каждого: средство → аргумент → допродажа', 'Ошибка — короткий разбор наставника', 'Финал: чек смены по навыкам и награда'])

# ---------------------------------------------------------------- DECK
def block_intro(n, t, d, goals, vs):
    h = f'<div style="position:absolute;left:40px;top:60px;font-size:220px;line-height:1;font-weight:900;color:#dcefcd;z-index:1">0{n}</div><h1 class="T" style="top:250px;font-size:58px;width:820px">Блок {n}<br><span style="color:#1f8a3f">{t}</span></h1>'
    h += f'<div class="lead" style="top:{450 if len(t) < 20 else 510}px;width:760px">{d}</div><div style="position:absolute;left:56px;top:{560 if len(t) < 20 else 620}px;width:800px;z-index:3">' + ''.join(f'<span class="chip">{g}</span>' for g in goals) + '</div>'
    h += '<div style="position:absolute;left:960px;top:170px;width:580px;z-index:3">'
    for v, ds, lv_ in vs:
        h += f'<div class="box" style="position:relative;margin-bottom:16px;padding:18px 22px;display:flex;justify-content:space-between;align-items:center"><div><b style="font-size:21px;color:#0f5b2e">{v}</b><div class="small">{ds}</div></div>{lvl(lv_)}</div>'
    return h + '</div>'

def build():
    slide(f'''<h1 class="T" style="top:150px;font-size:70px;width:900px;text-transform:none;line-height:1.04">Стиллавит<span style="color:#1f8a3f">®</span><br>тренажёры для первого стола</h1>
<div class="lead" style="top:410px;width:800px;font-size:26px">Предложение по обучающим SCORM-модулям для провизоров и фармацевтов: варианты механик, блоки, визуальный стиль и анкета выбора</div>
<div style="position:absolute;left:56px;top:580px;z-index:3"><span class="chip">12 вариантов тренажёров</span><span class="chip">3 учебных блока</span><span class="chip">в стилистике бренда</span><span class="chip g">анкета-чек-лист в конце</span></div>
<div class="pod" style="left:1030px;top:640px;width:500px;height:110px"></div>
<img class="pack" src="{im(PK_ST)}" style="left:1090px;top:400px;height:300px">
<img class="pack" src="{im(PK_INT)}" style="left:1300px;top:380px;height:320px">
<img class="circ" src="{im('nz-mentor-a')}" style="position:absolute;left:1180px;top:70px;width:250px;height:250px;object-position:50% 18%;z-index:2">''', 'Предложение · 2027')

    h = '<h1 class="T">Задача обучения</h1><div class="rule"></div><div class="lead" style="top:190px">Покупатель приходит с «глаза устали» и уходит без решения. Тренажёр учит увидеть сухой глаз, подобрать средство и объяснить выбор.</div>'
    steps = [('st-ic-eye', 'Узнать сухой глаз', 'Сухость, жжение, «песок», усталость'), ('st-ic-question', 'Увидеть фактор риска', 'Экраны, линзы, перелёты, кондиционер'),
             ('st-ic-layers', 'Знать линейку', '3 компонента, 2 концентрации, 3 тренда'), ('st-ic-target', 'Выбрать средство', 'Стиллавит, Интенсив или врач'),
             ('st-ic-cart', 'Предложить больше', 'Интенсив к каплям с консервантом')]
    for i, (ic, t, d) in enumerate(steps):
        x = 56 + i * 300
        h += (f'<div class="box" style="left:{x}px;top:330px;width:280px;height:300px;padding:24px;text-align:center"><img src="{im(ic)}" style="width:96px;border-radius:50%">'
              f'<div class="num" style="position:absolute;left:18px;top:18px">{i + 1}</div><h3 style="margin-top:12px;font-size:22px">{t}</h3><p class="small">{d}</p></div>')
        if i < 4: h += f'<div style="position:absolute;left:{x + 282}px;top:460px;font-size:30px;color:#4fb35a;z-index:3;font-weight:900">›</div>'
    h += '<div class="lead" style="top:680px;font-size:20px;width:1400px">Каждый тренажёр в предложении закрывает одну или несколько ступеней — так видно, <b>зачем</b> нужен каждый формат.</div>'
    slide(h, 'Зачем')

    h = '<h1 class="T">Что тренажёры дают бренду</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Ролик рассказывает. Тренажёр закрепляет — фармацевт сам принимает решение и запоминает его.</div>'
    why = [('st-ic-question', 'Каждый покупатель — потенциальный', 'Фармацевт видит факторы риска у любого посетителя, а не только у того, кто жалуется'),
           ('st-ic-layers', 'Две позиции без путаницы', 'Стиллавит — ежедневно, Интенсив — при осложнениях. Каждому своё'),
           ('st-ic-cart', 'Допродажа к каплям', 'Интенсив к любым каплям с бензалкония хлоридом — понятный повод предложить'),
           ('st-ic-lens', 'Сильные аргументы', '3 компонента, без агрессивных консервантов¹, не нужно снимать линзы'),
           ('st-ic-alert', 'Безопасность', 'Фармацевт вовремя замечает красные флаги и направляет к офтальмологу'),
           ('st-ic-medal', 'Измеримый результат', 'Баллы по навыкам в отчёте платформы: видно, что усвоено')]
    for i, (ic, t, d) in enumerate(why):
        x = 56 + (i % 3) * 500; y = 270 + (i // 3) * 215
        h += f'<div class="box" style="left:{x}px;top:{y}px;width:470px;height:190px;padding:26px 26px 26px 120px"><img src="{im(ic)}" style="position:absolute;left:26px;top:30px;width:74px;border-radius:50%"><h3 style="font-size:22px">{t}</h3><p style="font-size:17px">{d}</p></div>'
    slide(h, 'Зачем')

    h = '<h1 class="T">Карта предложения: 3 блока × 4 уровня</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Блок — законченный модуль на платформе. В каждом блоке 4 варианта механики: от быстрого к самому вовлекающему. Выбираете вариант — или объединяете два коротких.</div>'
    blocks = [('1', 'Знаю линейку', 'состав, концентрации, тренды', ['1А Узнайте сухой глаз', '1Б Три тренда', '1В Лаборатория трёх компонентов ★', '1Г Под микроскопом']),
              ('2', 'Узнаю покупателя', 'факторы риска, портреты', ['2А Кто в зоне риска?', '2Б Глаза путешественника ★', '2В Детектив: аллергия ★', '2Г Стиллавит, Интенсив или врач?']),
              ('3', 'Рекомендую у первого стола', 'выбор, аргумент, допродажа', ['3А Забытое название ★', '3Б Защита к каплям', '3В Вопрос у первого стола', '3Г Смена в аптеке'])]
    h += '<div style="position:absolute;left:366px;top:262px;width:1180px;display:flex;justify-content:space-between;z-index:3;font-weight:800;color:#13703a;font-size:15px;letter-spacing:.06em"><span>ПРОСТО · 3–5 мин</span><span>ВОВЛЕКАЮЩЕ · 12–15 мин</span></div>'
    lvls = [[1, 2, 3, 4], [1, 3, 3, 3], [2, 2, 3, 4]]
    for i, (n, t, d, vs) in enumerate(blocks):
        y = 300 + i * 150
        h += f'<div class="box" style="left:56px;top:{y}px;width:290px;height:128px;padding:18px 20px;background:#0f5b2e;border:0"><div style="color:#b9e39b;font-weight:800;font-size:15px">БЛОК {n}</div><div style="color:#fff;font-size:24px;font-weight:800;line-height:1.15">{t}</div><div style="color:#d6eec4;font-size:14px;margin-top:4px">{d}</div></div>'
        for j, v in enumerate(vs):
            star = '★' in v
            h += f'<div class="box" style="left:{366 + j * 298}px;top:{y}px;width:282px;height:128px;padding:18px;display:flex;flex-direction:column;justify-content:center;{"border:2.5px solid #4fb35a" if star else ""}"><div style="font-size:15px;color:#4fb35a;font-weight:800">{v[:2]}</div><div style="font-size:20px;font-weight:800;color:#0f5b2e;line-height:1.2">{v[3:].replace(" ★", "")}</div><div style="margin-top:6px">{lvl(lvls[i][j])}</div></div>'
    h += '<div class="small" style="position:absolute;left:56px;top:760px;z-index:3">Выделены рамкой — базовые концепции, предложенные ранее, в новом дизайне</div>'
    slide(h, 'Карта')

    h = '<h1 class="T">Визуальный стиль: продолжение бренда</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Свежая сине-бирюзовая гамма упаковок, фирменные волны, фотореалистичные люди, научная графика поверхности глаза и иконки в кругах.</div>'
    h += '<div class="box" style="left:56px;top:260px;width:460px;height:470px;padding:24px"><h4>Палитра</h4>'
    for c, n in [('#0f5b2e', 'Тёмно-синий · заголовки'), ('#1f8a3f', 'Синий · кнопки, «верно»'), ('#a8d88a', 'Голубой · волны'), ('#eef7e4', 'Фон'), ('#e8892b', 'Оранжевый · мягкая ошибка')]:
        h += f'<div style="display:flex;align-items:center;gap:14px;margin:12px 0"><span style="width:48px;height:48px;border-radius:12px;background:{c};box-shadow:0 0 0 1px #0002"></span><span style="font-size:17px">{n}</span></div>'
    h += '<h4 style="margin-top:20px">Шрифт</h4><div style="font-size:30px;font-weight:800;color:#0f5b2e">ЗАГОЛОВОК КАПСЛОКОМ</div><div style="font-size:18px">Текст — простой гротеск, крупно и читаемо</div></div>'
    h += '<div class="box" style="left:540px;top:260px;width:480px;height:470px;padding:24px"><h4>Иконки</h4><div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:10px">'
    for ic in ['eye', 'drop', 'screen', 'plane', 'lens', 'wind', 'game', 'flower', 'shield', 'calendar', 'surgery', 'alert']:
        h += f'<img src="{im("st-ic-" + ic)}" style="width:90px;border-radius:50%">'
    h += '</div></div>'
    h += f'<div class="box" style="left:1044px;top:260px;width:500px;height:470px;padding:24px;overflow:hidden"><h4>Средства и научная графика</h4>'
    for i, (img, n, f) in enumerate(COMP):
        h += f'<img class="circ" src="{im(img)}" style="position:absolute;left:{40 + i * 150}px;top:80px;width:120px;height:120px">'
    h += f'<div class="pod" style="left:60px;top:380px;width:380px;height:70px"></div><img class="pack" src="{im(PK_ST)}" style="left:120px;top:230px;height:190px"><img class="pack" src="{im(PK_INT)}" style="left:270px;top:220px;height:200px"></div>'
    slide(h, 'Стиль')

    h = '<h1 class="T">Наставник-фармацевт</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Тот же сквозной наставник, что и в тренажёрах Левомеколя: курс на платформе выглядит единым. Выберите образ:</div>'
    for i, (img, n, d) in enumerate([('nz-mentor-a', 'Вариант 1 · Анна', 'Молодая, энергичная, «старшая коллега»'), ('nz-mentor-b', 'Вариант 2 · Ольга Викторовна', 'Опытный провизор-эксперт, спокойный авторитет'), ('nz-mentor-c', 'Вариант 3 · Алексей', 'Мужчина-провизор, дружелюбный и уверенный')]):
        x = 56 + i * 500
        h += f'<div class="box" style="left:{x}px;top:270px;width:470px;height:480px;padding:26px;text-align:center"><img class="circ" src="{im(img)}" style="width:280px;height:280px;object-position:50% 18%"><h3 style="margin-top:22px">{n}</h3><p class="small">{d}</p></div>'
    slide(h, 'Персонажи')

    h = '<h1 class="T">Портреты покупателей</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Потенциальный покупатель увлажняющих средств — любой человек. Каждый портрет учит своему решению.</div>'
    buyers = [('st-buyer-office', 'Офисный работник', 'глаза устают к вечеру', 'Стиллавит ежедневно'),
              ('st-buyer-gamer', 'Геймер', 'часами у экрана', 'Стиллавит ежедневно'),
              ('st-buyer-flyer', 'Ольга, часто летает', 'сухость после перелётов', 'Стиллавит, в т. ч. в поездках'),
              ('st-buyer-lenses', 'Носит линзы', '«снимать ли линзы?»', 'Стиллавит, линзы не снимать¹'),
              ('st-buyer-allergy', 'Ирина, аллергия', 'весной зуд и раздражение', 'Стиллавит дополнительно, по согласованию с врачом'),
              ('st-buyer-postop', 'Наталья, после операции', 'забыла название', 'Интенсив — сверить с выпиской'),
              ('st-buyer-senior', 'Капли по рецепту', 'с консервантом', '+ Интенсив для защиты'),
              ('st-buyer-lasik', 'После лазерной коррекции', 'фактор риска', 'по рекомендации врача')]
    for i, (img, n, s, r) in enumerate(buyers):
        x = 56 + i * 187
        h += f'<div class="box" style="left:{x}px;top:270px;width:176px;height:480px;overflow:hidden"><img src="{im(img)}" style="width:100%;height:250px;object-fit:cover;object-position:50% 22%"><div style="padding:12px"><h4 style="font-size:16px">{n}</h4><p class="small" style="font-size:13px">{s}</p><p style="font-size:13px;margin-top:8px;color:#13703a;font-weight:700;line-height:1.3">→ {r}</p></div></div>'
    slide(h, 'Персонажи')

    h = '<h1 class="T">Из чего собран экран: слои</h1><div class="rule"></div>'
    h += screen(scr_lab1('ok'), 56, 200, 0.5)
    layers = [('Фон и волны', 'один на все экраны блока'), ('Наставник', '3 позы: объясняет / подсказывает / хвалит'), ('Задание', 'заголовок, подзаголовок, прогресс'),
              ('Интерактивные объекты', 'карточки, зоны, флаконы: обычное · выбрано · верно · ошибка'), ('Слой «Верно»', 'пояснение + короткая анимация действия'),
              ('Слой «Ошибка»', 'мягкая подсказка и повтор'), ('Финал', 'итог, памятка, награда'), ('Обязательные элементы', 'регистрационные данные, пометка для специалистов, сноски')]
    h += '<div style="position:absolute;left:880px;top:190px;width:660px;height:560px;display:flex;flex-direction:column;justify-content:space-between;z-index:3">'
    for i, (t, d) in enumerate(layers):
        h += f'<div style="display:flex;gap:14px;align-items:center"><span class="num">{i + 1}</span><div><b style="font-size:19px;color:#0f5b2e">{t}</b><div class="small">{d}</div></div></div>'
    h += '</div><div class="small" style="position:absolute;left:56px;top:670px;width:780px;z-index:3">Каждый объект — отдельный элемент: экран можно перестраивать, менять тексты и ситуации без перерисовки всего слайда.</div>'
    slide(h, 'Устройство')

    # БЛОК 1
    slide(block_intro(1, 'Знаю линейку', 'Продуктовая база: признаки сухого глаза, три тренда, состав и разница между Стиллавитом и Интенсивом.', ['3 компонента', '2 концентрации', '3 тренда', 'сухой глаз'],
                      [('1А Узнайте сухой глаз', 'симптомы и ловушки', 1), ('1Б Три тренда', 'свойства → аргументы', 2), ('1В Лаборатория трёх компонентов', 'функции и концентрации, базовая концепция', 3), ('1Г Под микроскопом', 'слои поверхности глаза', 4)]), 'Блок 1')
    slide(variant_slide('1А', 'Узнайте сухой глаз', False, 'Научить распознавать жалобы, за которыми стоит синдром сухого глаза.',
                        'Отметить карточки с признаками сухого глаза. Ловушки: «бывает только у пожилых», «только при сильной боли».',
                        'Карточки-симптомы с иконками; после проверки наставник показывает, где ловушка.',
                        ['симптомы', 'сухой глаз'], 1, '3–5 мин', scr_symptoms(), ['фон', 'наставник', '6 карточек × 4 состояния', 'кнопка «Проверить»', 'слой разбора', 'счётчик'],
                        ['наставник: «Какие жалобы указывают на сухой глаз?»', 'отметить карточки, нажать «Проверить»', 'карточки подсвечиваются, +монетка', 'ловушка — короткий разбор', 'памятка «признаки сухого глаза»']), 'Блок 1')
    slide(variant_slide('1Б', 'Три тренда — три аргумента', False, 'Превратить тренды слезозаместительной терапии в аргументы для покупателя.',
                        'Разложить свойства Стиллавита по трём трендам: комплексный подход, переносимость, удобство.',
                        'Три «полки»-тренда заполняются — в финале готовая речь из трёх аргументов.',
                        ['аргументы', 'тренды'], 2, '4–6 мин', scr_trends(), ['3 зоны-тренда', '6 карточек свойств', 'слой разбора', 'итоговая речь'],
                        ['3 пустые зоны и карточки свойств', 'перетащить свойство к тренду', 'карточка встаёт в зону', 'карточка возвращается с подсказкой', '«3 аргумента за 30 секунд»']), 'Блок 1')
    slide(variant_slide('1В', 'Лаборатория трёх компонентов', True, 'Закрепить функции компонентов и концентрации в двух средствах.',
                        'Этап 1 — соотнести компонент с функцией. Этап 2 — перенести концентрации в формулы Стиллавита и Интенсива.',
                        'Научная графика: капли «прилипают» к глазу, эпителий восстанавливается. Финал — сравнение формул, акцент на D-пантеноле 5%.',
                        ['состав', 'концентрации', 'отличие линейки'], 3, '6–8 мин', scr_lab2('drag'), ['3 карточки компонентов', '3 зоны функций', 'таблица 2 формул', '6 карточек-концентраций', 'анимации'],
                        ['3 компонента и 3 функции', 'перетащить компонент, затем концентрацию', 'карточка фиксируется, анимация', 'пояснение и повтор', 'сравнение формул, D-пантенол 5%']), 'Блок 1')
    sb, *_ = storyboard('1В', 'Раскадровка: «Лаборатория трёх компонентов»', [('<b>1</b> Этап 1: компоненты', scr_lab1('start')), ('<b>2</b> Верно', scr_lab1('ok')),
                                                                            ('<b>3</b> Этап 2: концентрации', scr_lab2('drag')), ('<b>4</b> Ошибка', scr_lab2('err')), ('<b>5</b> Финал', scr_lab2('final'))], NOTE_LAB)
    slide(sb, 'Блок 1')
    slide(variant_slide('1Г', 'Под микроскопом', False, 'Глубже: как каждый компонент работает на поверхности глаза.',
                        'Включать слои модели («увлажнение», «восстановление», «воспаление») и выбирать компонент, который работает в этом слое.',
                        '«Индикатор слёзной плёнки»: при ошибке плёнка на модели «рвётся», при верном ответе поверхность глаза становится ровной и влажной.',
                        ['механизм', 'состав'], 4, '6–8 мин', scr_micro(), ['модель: 2 состояния', 'переключатели слоёв', '3 карточки компонентов', 'пояснения', 'финал'],
                        ['поверхность глаза под увеличением', 'включить слой, выбрать компонент', 'слой «оживает» на модели', 'подсказка наставника', 'схема «3 компонента — 3 эффекта»']), 'Блок 1')

    # БЛОК 2
    slide(block_intro(2, 'Узнаю покупателя', 'Факторы риска и портреты: кому нужно ежедневное увлажнение, кому Интенсив, а кого направить к врачу.', ['факторы риска', 'портреты', 'красные флаги'],
                      [('2А Кто в зоне риска?', 'отметить людей', 1), ('2Б Глаза путешественника', 'маршрут, базовая концепция', 3), ('2В Детектив: аллергия', 'вопросы, базовая концепция', 3), ('2Г Стиллавит, Интенсив или врач?', 'сортировка ситуаций', 3)]), 'Блок 2')
    slide(variant_slide('2А', 'Кто в зоне риска?', False, 'Показать, что потенциальный покупатель — любой человек.',
                        'Отметить всех, кому может понадобиться увлажнение глаз. В финале — неожиданный вывод: в зоне риска все.',
                        'Эффект «вау»: фармацевт сам приходит к мысли, что предлагать можно почти каждому.',
                        ['факторы риска', 'портреты'], 1, '3–4 мин', scr_risk(), ['6 портретов × 2 состояния', 'счётчик', 'финальный вывод'],
                        ['6 портретов покупателей', 'отметить тех, кто в зоне риска', 'портрет подсвечивается', '«а этот тоже!» — подсказка', 'вывод: «любой человек»']), 'Блок 2')
    slide(variant_slide('2Б', 'Глаза путешественника', True, 'Найти факторы риска и аргументировать ежедневное увлажнение.',
                        'Пройти день Ольги: аэропорт, перелёт, гостиница — отметить факторы риска, затем выбрать средство и аргумент.',
                        'Маршрут-история с фотографиями остановок; в финале — профиль покупателя.',
                        ['факторы риска', 'аргумент', 'красные флаги'], 3, '6–8 мин', scr_travel('route'), ['фото 3 остановок', 'отметки факторов', 'выбор средства', 'профиль покупателя'],
                        ['жалоба Ольги и маршрут', 'открыть остановки, отметить факторы', 'фактор отмечен, счётчик', 'подсказка и повтор', 'профиль и рекомендация']), 'Блок 2')
    sb, *_ = storyboard('2Б', 'Раскадровка: «Глаза путешественника»', [('<b>1</b> Маршрут', scr_travel('start')), ('<b>2</b> Факторы найдены', scr_travel('route')),
                                                                     ('<b>3</b> Выбор средства', scr_travel('choice')), ('<b>4</b> Профиль покупателя', scr_travel('final'))], NOTE_TRAVEL)
    slide(sb, 'Блок 2')
    slide(variant_slide('2В', 'Детектив: сезонная аллергия', True, 'Отделить дополнительное увлажнение от лечения аллергии.',
                        'Выбрать три приоритетных вопроса, открыть ответы покупательницы, подобрать тактику.',
                        'Формат расследования: каждый вопрос открывает улику, финал — обоснованная рекомендация.',
                        ['вопросы', 'аллергия', 'безопасность'], 3, '6–8 мин', scr_detective(), ['портрет и фото «улики»', '4 карточки вопросов', 'ответы', 'тактика'],
                        ['жалоба Ирины', 'выбрать 3 вопроса', 'вопрос открывает ответ', 'менее важный вопрос — пояснение', 'тактика: увлажнение по согласованию с врачом']), 'Блок 2')
    slide(variant_slide('2Г', 'Стиллавит, Интенсив или врач?', False, 'Чётко разделять показания двух средств и вовремя замечать красные флаги.',
                        'Распределить 8 карточек-ситуаций по трём зонам: Стиллавит, Стиллавит Интенсив, к офтальмологу.',
                        'Три «полки» решений; при ошибке — короткое объяснение разницы.',
                        ['линейка', 'красные флаги'], 3, '6–8 мин', scr_triage('drag'), ['3 зоны', '8 карточек ситуаций', 'слой разбора', 'итог'],
                        ['ситуация в центре', 'перетащить в зону', 'карточка закрепляется', '«не та полка» — объяснение', 'итог по первым попыткам']), 'Блок 2')

    # БЛОК 3
    slide(block_intro(3, 'Рекомендую у первого стола', 'Практика: выбрать средство, найти аргумент, предложить Интенсив к каплям с консервантом.', ['выбор', 'аргумент', 'допродажа', 'диалог'],
                      [('3А Забытое название', 'подсказки пациентки, базовая концепция', 2), ('3Б Защита к каплям', 'допродажа Интенсива', 2), ('3В Вопрос у первого стола', 'диалог с выбором реплики', 3), ('3Г Смена в аптеке', '6 покупателей подряд, чек смены', 4)]), 'Блок 3')
    slide(variant_slide('3А', 'Забытое название', True, 'Восстановить название назначенного средства по признакам, не подменяя назначение врача.',
                        'Открыть подсказки пациентки, сопоставить с двумя флаконами, выбрать наиболее вероятное — и предложить сверить с выпиской.',
                        'Ключевая подсказка «5% D-пантенола» подсвечивается; правильная реплика провизора — часть ответа.',
                        ['концентрации', 'безопасность', 'реплика'], 2, '4–6 мин', scr_forgot('pick'), ['портрет', '2 флакона', '3 подсказки', 'реплика провизора'],
                        ['жалоба Натальи', 'открыть подсказки, выбрать флакон', 'флакон подсвечивается, реплика', 'пояснение про 1% и 5%', '«сверим с выпиской или врачом»']), 'Блок 3')
    slide(variant_slide('3Б', 'Защита к каплям', False, 'Научить допродаже Интенсива к глазным каплям с консервантом.',
                        'Покупатель берёт капли по рецепту. Заметить бензалкония хлорид в составе и выбрать правильное предложение.',
                        'Корзина покупателя собирается на глазах: «его капли + Интенсив», печать «Допродажа».',
                        ['допродажа', 'аргумент'], 2, '4–6 мин', scr_addon(), ['покупатель', 'карточка «что заметить»', '3 варианта', 'корзина', 'печать'],
                        ['покупатель с каплями по рецепту', 'заметить консервант, выбрать предложение', 'корзина пополняется', '«не заменяем лечение» — разбор', 'памятка «когда предлагать Интенсив»']), 'Блок 3')
    slide(variant_slide('3В', 'Вопрос у первого стола', False, 'Отработать короткие ответы на частые вопросы покупателей.',
                        'Покупатель задаёт вопрос — выбрать одну из трёх реплик. 3–4 шага диалога, реакция покупателя меняется.',
                        'Шкала «доверие покупателя» и наставник-суфлёр рядом.',
                        ['вопросы', 'аргументы', 'уверенность'], 3, '8–10 мин', scr_dialog(), ['покупатель: 3 эмоции', 'реплика', '3 варианта', 'шкала доверия', 'суфлёр'],
                        ['покупатель задаёт вопрос', 'выбрать реплику', 'доверие растёт', 'суфлёр подсказывает', 'список сильных фраз']), 'Блок 3')
    slide(variant_slide('3Г', 'Смена в аптеке', False, 'Комплексно отработать всё в потоке реальных ситуаций.',
                        'За «смену» подходят 6 покупателей с жалобами на глаза. Для каждого — средство, аргумент, допродажа или направление к врачу.',
                        'В конце — «чек смены» с разбором по навыкам и награда.',
                        ['всё сразу', 'портреты', 'допродажа', 'красные флаги'], 4, '12–15 мин', scr_shift('play'), ['фон аптеки', 'очередь покупателей', '6 портретов', 'карточки выбора', 'чек смены', 'награды'],
                        ['наставник открывает смену', 'для каждого — полное решение', 'чек пополняется', 'разбор: что упущено', 'чек смены и награда']), 'Блок 3')
    sb, *_ = storyboard('3Г', 'Раскадровка: «Смена в аптеке»', [('<b>1</b> Наставник открывает смену', scr_shift('start')), ('<b>2</b> Покупатель и выбор', scr_shift('play')),
                                                              ('<b>3</b> Пропущенная допродажа', scr_shift('err')), ('<b>4</b> Чек смены и награда', scr_shift('final'))], NOTE_SHIFT)
    slide(sb, 'Блок 3')

    h = '<h1 class="T">Банк вопросов покупателей</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Короткие ответы строим только на утверждённых фактах; формулировки сверяем с инструкцией и медицинским отделом.</div>'
    obj = [('«Глаза просто устали, само пройдёт»', 'Сухость, жжение, «песок» и усталость — признаки сухого глаза. Нужна ежедневная поддержка.'),
           ('«Мне линзы снимать?»', 'Не нужно: средство удобно встроить в день, в том числе с линзами¹.'),
           ('«Можно капать каждый день и долго?»', 'Стиллавит — для длительного ежедневного увлажнения.'),
           ('«Чем Интенсив отличается?»', 'Тот же состав, но 5% D-пантенола вместо 1% — фокус на заживлении.'),
           ('«У меня капли от аллергии»', 'Стиллавит — дополнительное увлажнение, снижает аллергены на поверхности глаза. По согласованию с врачом.'),
           ('«Есть ли консерванты?»', 'Нет агрессивных консервантов вроде бензалкония хлорида¹ — важно при регулярном применении.'),
           ('«Мне уже назначены капли»', 'Интенсив — защита глазной поверхности к каплям с консервантом; лечение не заменяет.'),
           ('«Болит глаз, хуже вижу»', 'Это не про увлажнение: нужно к офтальмологу.')]
    for i, (q, a) in enumerate(obj):
        x = 56 + (i % 2) * 750; y = 250 + (i // 2) * 120
        h += f'<div class="box" style="left:{x}px;top:{y}px;width:730px;height:106px;padding:14px 20px 14px 90px"><img src="{im("st-ic-question" if i % 2 == 0 else "st-ic-chat")}" style="position:absolute;left:16px;top:20px;width:60px;border-radius:50%"><b style="font-size:19px;color:#0f5b2e">{q}</b><div style="font-size:16px;line-height:1.35;margin-top:4px">{a}</div></div>'
    h += '<div class="small" style="position:absolute;left:56px;top:740px;z-index:3;font-size:13px">¹ Формулировки уточняются по инструкциям производителя и материалам бренда.</div>'
    slide(h, 'Контент')

    h = '<h1 class="T">Что можно добавить в любой тренажёр</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Конструктор: эти элементы подключаются к любому варианту — отметьте нужные в анкете.</div>'
    opts = [('st-ic-question', 'Наставник', 'ставит задачу, подсказывает, хвалит'), ('st-ic-target', 'Прогресс', '«3 из 6 покупателей»'),
            ('st-ic-medal', 'Награды', '«Эксперт по увлажнению», «Мастер допродажи»'), ('st-ic-cart', 'Чек рекомендации', 'итог в виде аптечного чека'),
            ('st-ic-layers', 'Баллы по навыкам', 'симптомы · линейка · аргументы · допродажа'), ('st-ic-calendar', 'Памятка в конце', 'кому Стиллавит, кому Интенсив, когда к врачу'),
            ('st-ic-search', 'Таймер', 'только для «Смены в аптеке»'), ('st-ic-chat', 'Озвучка и звуки', 'голос наставника; кнопка «выкл.»'),
            ('st-ic-shield', 'Сертификат / допуск', '«Допуск к рекомендации Стиллавита»'), ('st-ic-route', 'Рейтинг', 'внутри аптечной сети — по запросу')]
    for i, (ic, t, d) in enumerate(opts):
        x = 56 + (i % 5) * 300; y = 260 + (i // 5) * 240
        h += f'<div class="box" style="left:{x}px;top:{y}px;width:280px;height:220px;padding:20px;text-align:center"><img src="{im(ic)}" style="width:80px;border-radius:50%"><h4 style="margin-top:10px">{t}</h4><p class="small">{d}</p></div>'
    slide(h, 'Опции')

    h = '<h1 class="T">Идеи, которые запоминаются</h1><div class="rule"></div>'
    wow = [('«В зоне риска — все»', 'Фармацевт сам приходит к выводу: увлажнение может понадобиться любому покупателю.', 'st-buyer-gamer'),
           ('День путешественника', 'Маршрут из реальных остановок — аэропорт, самолёт, гостиница — вместо списка факторов.', 'st-scene-plane'),
           ('Индикатор слёзной плёнки', 'При ошибке плёнка на модели глаза «рвётся», при верном ответе — снова ровная и влажная.', 'st-med-moist'),
           ('Светофор рекомендации', 'Зелёный — рекомендуем, жёлтый — уточняем, красный — к врачу. Решение видно сразу.', 'st-ic-alert'),
           ('Корзина покупателя', 'Допродажа видна буквально: «его капли + Интенсив» собираются в корзину.', 'pack-int'),
]
    for i, (t, d, img) in enumerate(wow):
        x = 56 + i * 300
        fit = 'contain;padding:20px;background:#f4faef' if (img.startswith('pack') or '-ic-' in img) else 'cover'
        h += f'<div class="box" style="left:{x}px;top:200px;width:280px;height:470px;overflow:hidden"><img src="{im(img)}" style="width:100%;height:240px;object-fit:{fit};object-position:50% 25%"><div style="padding:20px"><div class="num" style="margin-bottom:10px">{i + 1}</div><h4>{t}</h4><p style="font-size:16px">{d}</p></div></div>'
    slide(h, 'Идеи')

    h = '<h1 class="T">Как собрать курс: 3 сценария</h1><div class="rule"></div><div class="lead" style="top:180px;font-size:20px">Блоки можно брать по одному или объединять: две короткие механики со своими целями легко собрать в один блок. Рекомендуем «Оптимум» — полная воронка от знания линейки до практики у первого стола.</div>'
    packs = [('Старт', '2 блока', ['Блок 1 · Знаю линейку', 'Блок 2 · Узнаю покупателя'], 'Быстрый запуск: продуктовая база + портреты', False),
             ('Оптимум', '3 блока', ['Блок 1 · Знаю линейку', 'Блок 2 · Узнаю покупателя', 'Блок 3 · Рекомендую у первого стола'], 'Полная воронка: от знания до практики', True),
             ('Практика', '1 большой сюжет', ['«Смена в аптеке»', 'внутри — мини-задания по составу, портретам, допродаже и вопросам'], 'Один сюжетный тренажёр с максимальным вовлечением', False)]
    for i, (n, c, items, d, rec) in enumerate(packs):
        x = 56 + i * 500; bd = 'border:3px solid #1f8a3f;' if rec else ''
        h += f'<div class="box" style="left:{x}px;top:270px;width:470px;height:300px;padding:28px;{bd}">' + ('<span class="chip g" style="position:absolute;right:20px;top:20px">рекомендуем</span>' if rec else '')
        h += f'<div style="font-size:16px;font-weight:800;color:#4fb35a">{c.upper()}</div><div style="font-size:40px;font-weight:900;color:#0f5b2e">{n}</div><p class="small" style="margin:8px 0 18px">{d}</p>'
        h += ''.join(f'<div style="display:flex;gap:10px;align-items:flex-start;margin-bottom:12px;font-size:18px"><b style="color:#1f8a3f">✓</b>{it}</div>' for it in items) + '</div>'
    slide(h, 'Сценарии')

    h = '<h1 class="T">Как идём к готовому тренажёру</h1><div class="rule"></div>'
    st = [('Выбор', 'вы отмечаете в анкете блоки, механики и стиль'), ('Сценарий', 'тексты ситуаций, реплики, ключи ответов → согласование с мед. отделом'),
          ('Дизайн-макеты', 'все экраны и слои в стиле бренда → согласование'), ('Сборка', 'интерактивный SCORM-модуль для платформы'), ('Запуск', 'проверка на платформе, правки, публикация')]
    for i, (t, d) in enumerate(st):
        x = 56 + i * 300
        h += f'<div class="box" style="left:{x}px;top:200px;width:280px;height:280px;padding:24px"><div class="num" style="width:50px;height:50px;font-size:24px">{i + 1}</div><h3 style="margin-top:16px">{t}</h3><p class="small" style="font-size:16px">{d}</p></div>'
    h += '<div class="lead" style="top:530px;font-size:20px;width:1450px">На каждом экране заранее заложено место под обязательные элементы: регистрационные данные, пометку «Информация для медицинских и фармацевтических сотрудников» и сноски на источники.</div>'
    slide(h, 'Процесс')

    Q = [('Анкета · 1 из 3: что понравилось', [
            ('Блок 1 · Знаю линейку', ['1А Узнайте сухой глаз', '1Б Три тренда', '1В Лаборатория трёх компонентов', '1Г Под микроскопом', 'Блок не нужен']),
            ('Блок 2 · Узнаю покупателя', ['2А Кто в зоне риска?', '2Б Глаза путешественника', '2В Детектив: аллергия', '2Г Стиллавит, Интенсив или врач?', 'Блок не нужен']),
            ('Блок 3 · Рекомендую у первого стола', ['3А Забытое название', '3Б Защита к каплям', '3В Вопрос у первого стола', '3Г Смена в аптеке', 'Блок не нужен']),
            ('Сценарий курса', ['Старт: 2 блока', 'Оптимум: 3 блока', 'Практика: один большой сюжет', 'Начать с пилота на одном блоке'])]),
         ('Анкета · 2 из 3: темы и ситуации', [
            ('Какие темы обязательны', ['Признаки сухого глаза', 'Факторы риска', 'Три тренда', 'Состав: 3 компонента', 'Концентрации 2 средств', 'Стиллавит или Интенсив', 'Допродажа к каплям', 'Когда к офтальмологу']),
            ('Портреты покупателей', ['Офисный работник', 'Геймер', 'Часто летает', 'Носит линзы', 'Сезонная аллергия', 'После операции', 'Капли по рецепту', 'После лазерной коррекции']),
            ('Вопросы покупателей', ['«Само пройдёт»', '«Снимать линзы?»', '«Можно долго?»', '«Чем Интенсив отличается?»', '«Капли от аллергии»', '«Есть консерванты?»', '«Уже назначены капли»', '«Болит, хуже вижу»']),
            ('Что должен уметь фармацевт', ['Узнать сухой глаз', 'Увидеть фактор риска', 'Выбрать средство', 'Дать аргумент', 'Предложить Интенсив к каплям', 'Направить к врачу'])]),
         ('Анкета · 3 из 3: стиль и опции', [
            ('Наставник', ['Вариант 1 · Анна', 'Вариант 2 · Ольга Викторовна', 'Вариант 3 · Алексей', 'Как в Левомеколе — один на курс', 'Без наставника']),
            ('Визуальный стиль', ['Сине-бирюзовая гамма бренда', 'Фотореалистичные покупатели', 'Флаконы на подиумах', 'Научная графика (поверхность глаза)', 'Иконки в кругах', 'Хочется смелее / ярче']),
            ('Опции', ['Прогресс', 'Баллы по навыкам', 'Награды', 'Чек рекомендации', 'Памятка в конце', 'Таймер', 'Озвучка наставника', 'Сертификат / допуск', 'Рейтинг']),
            ('Главный результат обучения', ['Знание линейки', 'Правильный выбор средства', 'Аргументация', 'Допродажа', 'Безопасность: красные флаги', 'Уверенность у первого стола'])])]
    qi = 0
    for pi, (title, groups) in enumerate(Q):
        h = f'<h1 class="T" style="font-size:40px;top:80px">{title}</h1><div class="rule" style="top:140px"></div><div class="small" style="position:absolute;left:56px;top:155px;z-index:3;font-size:16px">Отметьте всё, что подходит — галочки можно ставить прямо в PDF</div>'
        for gi, (gt, items) in enumerate(groups):
            x = 56 + gi * 376
            h += f'<div class="box q" style="left:{x}px;top:200px;width:360px;height:470px;padding:20px 20px"><h4 style="font-size:18px;margin-bottom:14px;min-height:46px">{gt}</h4>'
            for it in items:
                qi += 1
                h += f'<div class="qrow"><span class="cb" data-name="q{qi}"></span>{it}</div>'
            h += '</div>'
        h += f'<div class="box" style="left:56px;top:690px;width:1490px;height:80px;padding:14px 20px;z-index:3"><b style="color:#0f5b2e">Комментарий: что добавить или убрать?</b><div class="tf" data-name="c{pi + 1}" style="position:absolute;left:20px;right:20px;top:42px;height:30px;border-bottom:2px solid #a8d88a"></div></div>'
        slide(h, 'Анкета')

    h = '<h1 class="T" style="top:250px;font-size:70px">Спасибо!</h1><div class="lead" style="top:360px;width:860px;font-size:26px">Отметьте понравившиеся варианты в анкете — и мы подготовим сценарий и макеты выбранных тренажёров.</div>'
    h += f'<div class="pod" style="left:1030px;top:640px;width:500px;height:110px"></div><img class="pack" src="{im(PK_ST)}" style="left:1090px;top:400px;height:300px"><img class="pack" src="{im(PK_INT)}" style="left:1300px;top:380px;height:320px">'
    h += f'<img class="circ" src="{im("nz-mentor-a-praise")}" style="position:absolute;left:1150px;top:70px;width:260px;height:260px;object-position:50% 18%;z-index:2">'
    slide(h, '')

# сине-бирюзовая тема: подмена «зелёных» цветов движка
THEME = {'#0f5b2e': '#12355f', '#13703a': '#174a7c', '#1f8a3f': '#1b6fa8', '#4fb35a': '#2aa3b8', '#5cb85c': '#2aa3b8', '#a8d88a': '#9fd3e0',
         '#b9e39b': '#a9e0ec', '#d6eec4': '#d3ecf3', '#d5ecc6': '#d3e8f0', '#dcefcd': '#dcecf4', '#eef7e4': '#eef6fa', '#d7efc4': '#d6eef5',
         '#e7f2de': '#e3f0f6', '#f0faea': '#ecf7fb', '#effaea': '#ecf7fb', '#f3faee': '#f0f8fb', '#e3f5d6': '#def1f7', '#f4faef': '#f1f8fb',
         '#f1f7ec': '#eef6fa', '#c9e3b9': '#bfe0ea', '#b7d3b9': '#b5d2de', '#8fbf8f': '#8cbccc', '#cfe5c0': '#c9e2ec', '#e4efdc': '#dfecf2',
         '#c9dcc0': '#c4d8e2', '#e4f1da': '#e1eff5', '#fbfef7': '#fbfdfe', '#ebf6e0': '#e8f3f8', '#d8eec5': '#d3e9f2', '#eaf6df': '#e7f3f8',
         '#d7eec3': '#d2e8f1', '#bfe3a0': '#b8e0ea', '#8fcf6f': '#86c9dc', '#3fa356': '#2a87b5', '#2aa04b': '#2389c4', '#168238': '#17639b',
         '#7fae6a': '#6fa3b8', '#b9d99d': '#a9cfe0', '#e9f4dc': '#e6f2f8', '#0f3d22': '#0f2a44', '#8aa896': '#8aa3b0', '#7d9b84': '#7d97a5',
         '#9fb6a5': '#9fb2bd', '#c4d9c6': '#c4d5de', '#5d7565': '#5a6f7d', '#1d3b2a': '#1b2f45', '#2a4434': '#2a3f52', '#21402d': '#21364b',
         '#22402e': '#22374c', '#3d5546': '#3d5262', '#2f4a38': '#2f4558', '#7a9b80': '#7a95a3', '#5f7a66': '#5f7685', '#cfd8cf': '#cfd6dc',
         '#4fc070': '#3fb3c9', '#1b7f3a': '#1a6a9c', '#5d7d99': '#5d7d99', '#a9cfe0': '#a9cfe0', '#e0a92a': '#e0a92a'}

def themed(text):
    for a, b in THEME.items():
        text = text.replace(a, b).replace(a.upper(), b)
    return text

if __name__ == '__main__':
    build()
    html = D.render_html().replace('<title>Левомеколь — тренажёры: предложение</title>', '<title>Стиллавит — тренажёры: предложение</title>').replace('href="deck.css"', 'href="deck-st.css"')
    open('stillavit-deck.html', 'w').write(themed(html))
    open('deck-st.css', 'w').write(themed(open('../presentation/deck.css').read()))
    print(len(SLIDES), 'slides')
