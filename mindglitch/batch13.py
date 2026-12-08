"""MindGlitch batch 13 (2026-12-08 run, for Dec 10). Dec 7 data: MG ran 6 posts and per-post views fell
from ~215 (Dec 6, 5 posts) to ~133. Best Dec 7: hidden word 9 AM 260/2c and triangles 9 PM 148/3c; worst:
rectangles 3x3 7 PM 42, trick questions 12:30 109, odd emoji 5 PM 112. So Dec 10 drops back to 5 posts
(minimum), drops the weak 12:30 slot and rectangles, and keeps 5 counting/search formats. Batch 12 added a
format (cubes), so this batch reuses proven ones with fresh puzzles: triangles 6x4, squares 5x6,
digits (2 in 5s, 9 in 0/6s), hidden word THINK + GLITCH, letters (V in Ws, B in P/Rs)."""
import os, sys
import mg
from batch12 import *
from batch12 import _w, _min30, theme

# (theme, style, builder) in slot order: 9 AM, 3, 5, 7, 9 PM
ALL = [
    ("ocean", "trap", lambda: v_triangles_rays(6, 4, trap=18, name="mg75_count_triangles_10")),
    ("forest", "house", lambda: v_squares_rect(5, 6, name="mg76_count_squares_5x6", trap=30, c=160)),
    ("ember", "phonk", lambda: v_countdigits([("5", "2", 8), ("06", "9", 10)], seed=401,
                                            name="mg77_count_digits_3")),
    ("violet", "lofi", lambda: v_hiddenword([("THINK", (7, 1), (0, 1)), ("GLITCH", (1, 7), (1, -1))],
                                            seed=409, name="mg78_hidden_word_2")),
    ("slate", "suspense", lambda: v_countdigits([("W", "V", 8), ("PR", "B", 9)], seed=419,
                                                name="mg79_count_letters_2")),
]

if __name__ == "__main__":
    out = sys.argv[1]; which = [int(x) for x in sys.argv[2:]] or range(len(ALL))
    for i in which:
        th, style, b = ALL[i]; theme(th)
        r = b(); name, dur, fn, ev = r[:4]; info = r[4] if len(r) > 4 else None
        if os.environ.get("PREVIEW"):
            for tt in [float(x) for x in os.environ["PREVIEW"].split(",")]:
                if tt < dur: fn(tt).save(f"{out}/{name}_{tt:05.1f}.png")
            print(name, dur, info); continue
        print(render(name, dur, fn, ev, out, seed=140 + i, style=style), dur, info)
