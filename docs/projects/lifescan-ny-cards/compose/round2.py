"""Вторая волна (выбор клиента, письмо от 14.12.2026): только выбранные открытки → v4-client-choice/cards/.
Запуск из корня репозитория: python3 docs/projects/lifescan-ny-cards/compose/round2.py
- Партнёрам: фон К1 (ветки ели), на шаре логотип OneTouch® вместо значка; 3 текста
  (К1 текст 1, К2 текст 2, К2 текст 3); каждый — в горизонтальном и вертикальном формате.
- Врачам: В1 как есть (верт. 4:5 + гориз.).
- Глобальным коллегам: К7 горизонтальная как есть.
- Сотрудникам: С2 горизонтальная, текст 3."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import kit as K
import series as S
from texts import CARDS, SHORT
from onetouch_bauble import onetouch_bauble

OUT = K.ROOT + "v4-client-choice/cards/"
S.REPORT.clear()


def _card(i): return next(c for c in CARDS if c["id"] == i)


# Тексты партнёров по выбору клиента
PARTNER_TEXTS = [_card("care")["texts"][0], _card("create")["texts"][1], _card("create")["texts"][2]]
for n, t in enumerate(PARTNER_TEXTS, 1):
    cid = f"partner{n}"
    CARDS.append(dict(_card("care"), id=cid, code=f"П{n}", title=f"Партнёрам · текст {n}", texts=[t]))
    SHORT[cid] = t                                   # без сокращённой версии: текст печатается целиком
CARDS.append(dict(_card("gifts"), id="gifts3", texts=[_card("gifts")["texts"][2]]))
SHORT["gifts3"] = _card("gifts")["texts"][2]


def partner(n, o):
    return S.simple_bauble(f"partner{n}", onetouch_bauble(), o, plate_name=f"pl-care-{o}")


# Предложение 15.12: другой фон под зелёный логотип OneTouch (Nano Banana, jobs-onetouch-bg.json)
NEW_BG = {"V": "pl-ot-V-emerald", "H": "pl-ot-H-gradient"}


def partner_newbg(n, o):
    pn = NEW_BG[o]
    if pn not in S.CENTERS:
        W, H = S.SZ[o]; c = S.plate(pn, W, H)
        d = (600, 50 + S.BALL_C * 680) if o == "V" else (1240, 90 + S.BALL_C * 640)
        cx, cy = S.halo_center(c, o, d); S.CENTERS[pn] = (cx, cy, 680 if o == "V" else 600)
    return S.simple_bauble(f"partner{n}", onetouch_bauble(), o, plate_name=pn)


def gifts3(o):
    W, H = S.SZ[o]; c = S.plate(f"pl-gifts-{o}", W, H); S.calm(c, o)
    S.finish(c, o, "gifts3"); return c


JOBS = [(f"П{n}_партнёры_текст{n}_{o}", (lambda n=n, o=o: partner(n, o))) for n in (1, 2, 3) for o in ("H", "V")] + [
    ("В1_врачи_H", lambda: S.doctor("H", 1)), ("В1_врачи_V", lambda: S.doctor("V", 1)),
    ("К7_глобальные_коллеги_H", lambda: S.english("H")),
    ("С2_сотрудники_текст3_H", lambda: gifts3("H")),
    ("НовыйФон_П1_партнёры_текст1_V", lambda: partner_newbg(1, "V")),
    ("НовыйФон_П1_партнёры_текст1_H", lambda: partner_newbg(1, "H")),
]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]
    for name, fn in JOBS:
        if only and not any(name.startswith(p) for p in only): continue
        fn().convert("RGB").save(OUT + name + ".png", optimize=True); print("ok", name, flush=True)
    rp = OUT + "report.json"; old = json.load(open(rp)) if os.path.exists(rp) else {}
    old.update(S.REPORT); json.dump(old, open(rp, "w"), ensure_ascii=False, indent=1)
    for k, v in S.REPORT.items():
        flag = "" if v["text"] == "full" and v["contrast"] >= 4.5 else "  <-- проверить"
        print(k, v, flag)
