"""Союзфарма «История одного флакона»: тайминги субтитров и слов.

В отличие от канонического render/compute_word_layout.py (там тайминг слов —
пропорциональная оценка по длине слова), здесь тайминги РЕАЛЬНЫЕ: пословные
метки whisper-1 по готовой озвучке (scratch/soyuz-whisper-NN.json),
выровненные по тексту сценария (difflib), — караоке и появление карточек
совпадают с речью. Геометрия плашки/шрифт/перенос — те же, что в каноне.

Выход: render/soyuz/word_layout.json (+ render/soyuz/text/*.txt).
"""
import difflib
import json
import os
import re
import subprocess

from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
RENDER = os.path.dirname(HERE)
ROOT = os.path.dirname(RENDER)
FONT_PATH = f"{RENDER}/fonts/Inter-Bold.otf"
FONTSIZE, LINE_HEIGHT = 40, 54
PANEL_W, PANEL_Y, PANEL_H = 1300, 900, 150
PANEL_X = (1920 - PANEL_W) // 2
ACCENT_BAR_W, PAD_LEFT, PAD_RIGHT, PAD_TOP = 5, 30, 26, 24
TX = PANEL_X + ACCENT_BAR_W + PAD_LEFT
TY0 = PANEL_Y + PAD_TOP
MAX_TEXT_W = PANEL_W - ACCENT_BAR_W - PAD_LEFT - PAD_RIGHT

font = TTFont(FONT_PATH)
cmap, hmtx, upm = font.getBestCmap(), font["hmtx"], font["head"].unitsPerEm


def text_width(s):
    t = 0.0
    for ch in s:
        name = cmap.get(ord(ch))
        t += hmtx[name][0] * FONTSIZE / upm if name else FONTSIZE * 0.55
    return t


SPACE_W = text_width(" ")


def wrap_into_chunks(words):
    chunks, cur, cur_w = [], [[]], 0.0
    for word in words:
        ww = text_width(word)
        extra = (SPACE_W if cur[-1] else 0.0) + ww
        if cur_w + extra <= MAX_TEXT_W:
            cur[-1].append(word)
            cur_w += extra
        elif len(cur) < 2:
            cur.append([word])
            cur_w = ww
        else:
            chunks.append(cur)
            cur, cur_w = [[word]], ww
    if any(cur):
        chunks.append(cur)
    return chunks


def norm(w):
    return re.sub(r"[^\w]+", "", w.replace("ё", "е").replace("Ё", "Е"), flags=re.UNICODE).lower()


def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout.strip())


def align(script_words, wh_words, duration):
    """Возвращает [(start, end)] на каждое слово сценария. Совпавшие слова берут
    метки whisper; несовпавшие (и «—») — интерполируются между соседями."""
    a = [norm(w) for w in script_words]
    b = [norm(w["word"]) for w in wh_words]
    starts = [None] * len(a)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            if a[blk.a + k]:
                starts[blk.a + k] = wh_words[blk.b + k]["start"]
    # склейки вида «фармаконадзор» ↔ «фармако»+«надзор»: ищем начало по префиксу
    for i, s in enumerate(starts):
        if s is None and a[i]:
            for w in wh_words:
                nw = norm(w["word"])
                if nw and (a[i].startswith(nw) or nw.startswith(a[i])) and len(nw) >= 4:
                    prev = max([x for x in starts[:i] if x is not None], default=0.0)
                    if w["start"] >= prev:
                        starts[i] = w["start"]
                        break
    # интерполяция пропусков
    known = [(i, s) for i, s in enumerate(starts) if s is not None]
    for i in range(len(starts)):
        if starts[i] is None:
            lo = max([k for k in known if k[0] < i], default=(-1, 0.0), key=lambda k: k[0])
            hi = min([k for k in known if k[0] > i], default=(len(starts), duration), key=lambda k: k[0])
            frac = (i - lo[0]) / (hi[0] - lo[0])
            starts[i] = lo[1] + (hi[1] - lo[1]) * frac
    # монотонность
    for i in range(1, len(starts)):
        starts[i] = max(starts[i], starts[i - 1])
    ends = starts[1:] + [duration]
    return list(zip(starts, ends))


def main():
    narration = json.load(open(f"{ROOT}/docs/clients/soyuzfarma/narration.json", encoding="utf-8"))
    os.makedirs(f"{HERE}/text", exist_ok=True)
    manifest = {"panel": {"x": PANEL_X, "y": PANEL_Y, "w": PANEL_W, "h": PANEL_H, "accent_bar_w": ACCENT_BAR_W,
                          "tx": TX, "ty0": TY0, "line_height": LINE_HEIGHT}, "scenes": {}}
    clips_dir = os.environ.get("SOYUZ_CLIPS", "/tmp/soyuz-scenes")
    for n, text in enumerate(narration, 1):
        sid = f"sf{n}"
        clip = f"{clips_dir}/scene-sf{n}.mp4"
        duration = dur(clip) if os.path.exists(clip) else dur(f"{ROOT}/scratch/soyuz-ttsA/{n:02d}.mp3")
        wh = json.load(open(f"{ROOT}/scratch/soyuz-whisper-{n:02d}.json", encoding="utf-8"))["words"]
        words = text.split()
        times = align(words, wh, duration)
        chunks = wrap_into_chunks(words)
        out_chunks, wi = [], 0
        for ci, lines in enumerate(chunks):
            line_files, flat = [], []
            for li, line in enumerate(lines):
                lt = " ".join(line)
                off = max(0.0, (MAX_TEXT_W - text_width(lt)) / 2)
                path = f"{HERE}/text/{sid}-c{ci+1}-line{li+1}.txt"
                open(path, "w", encoding="utf-8").write(lt)
                line_files.append({"file": path, "x_offset": round(off, 1)})
                x = off
                for k, w in enumerate(line):
                    if k:
                        x += SPACE_W
                    s, e = times[wi]
                    flat.append({"text": w, "line": li, "x": round(x, 1), "width": round(text_width(w), 1),
                                 "start": round(s, 3), "end": round(e, 3)})
                    x += text_width(w)
                    wi += 1
            out_chunks.append({"start": flat[0]["start"], "end": flat[-1]["end"], "line_files": line_files,
                               "n_lines": len(lines), "words": flat})
        # чанки встык: первый с 0, каждый до начала следующего
        out_chunks[0]["start"] = 0.0
        for c, nxt in zip(out_chunks, out_chunks[1:]):
            c["end"] = nxt["start"]
        out_chunks[-1]["end"] = duration
        manifest["scenes"][sid] = {"duration": round(duration, 3), "chunks": out_chunks}
        print(f"{sid}: {duration:.2f}s, {len(words)} words, {len(out_chunks)} chunks, last word at {times[-1][0]:.2f}")
    json.dump(manifest, open(f"{HERE}/word_layout.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("written", f"{HERE}/word_layout.json")


if __name__ == "__main__":
    main()
