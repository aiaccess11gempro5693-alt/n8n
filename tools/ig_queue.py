"""Очередь отложенных публикаций Instagram.

Файл docs/landing/insta/queue.json: [{"post": "docs/landing/insta/posts/142-support.json", "at": "2026-12-16 18:30"}, ...]
Время — московское. Запускается по расписанию из .github/workflows/ig-queue.yml:
публикует всё, у чего время наступило и ещё нет результата (scratch/ig/<имя>.result.json с permalink).
Пропущенное больше чем на 6 ч не публикуется (помечается stale) — чтобы ролик не вылетел ночью.
"""
import datetime as dt
import json
import os
import subprocess

Q = "docs/landing/insta/queue.json"
MSK = dt.timezone(dt.timedelta(hours=3))
now = dt.datetime.now(MSK)
os.makedirs("scratch/ig", exist_ok=True)
for it in json.load(open(Q)):
    name = os.path.splitext(os.path.basename(it["post"]))[0]
    res = f"scratch/ig/{name}.result.json"
    if os.path.exists(res):
        try:
            r = json.load(open(res))
            if (isinstance(r, dict) and (r.get("permalink") or r.get("stale"))):
                continue
        except Exception:
            pass
    at = dt.datetime.strptime(it["at"], "%Y-%m-%d %H:%M").replace(tzinfo=MSK)
    if now < at:
        continue
    if now - at > dt.timedelta(hours=6):
        json.dump({"stale": True, "at": it["at"], "checked": now.isoformat()}, open(res, "w"))
        print("stale", name)
        continue
    print("post", name, "scheduled", it["at"], "now", now.strftime("%H:%M"))
    subprocess.run(["python3", "tools/ig_post.py", "post", it["post"]])
