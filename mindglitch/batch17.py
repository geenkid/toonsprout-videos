"""MindGlitch batch 17 (2026-12-12 run, for Dec 14). 7-day data: 9 AM has collapsed (triangles 2, 69 and
0 views on Dec 10-12) while the evening keeps winning: 9 PM letters 289/8 comments (best of the week),
7 PM hidden word 244, 7 PM rectangles 236/184/172 with 5-6 comments each. So Dec 14 moves the morning
post from 9 AM to 11 AM and leads it with a hidden word; triangles move to 3 PM with a fast reveal.
Still 5 posts (11 AM, 3, 5, 7, 9 PM). Batch 16 added a format, so this one reuses proven formats with
fresh puzzles: hidden SHARP/CLEVER, triangles 4 rays x 6 bars, find-char H-in-N / 3-in-8,
rectangles 2x8 (fast), letters U-in-V / Q-in-D+O."""
import os, sys
import mg
from batch16 import *
from batch16 import _w, _min30, _speed, theme

# (theme, style, builder) in slot order: 11 AM, 3, 5, 7, 9 PM
ALL = [
    ("ocean", "lofi", lambda: v_hiddenword([("SHARP", (3, 0), (0, 1)), ("CLEVER", (2, 1), (1, 1))],
                                           seed=811, name="mg95_hidden_word_3")),
    ("ember", "trap", lambda: _speed(v_triangles_rays(4, 6, trap=24, name="mg96_count_triangles_15"),
                                     15, 15 + 36 * 0.45, 0.6)),
    ("violet", "house", lambda: _w(v_findletter(a=("N", "H"), b=("8", "3"), seed=817,
                                                name="mg97_find_char_nh"))),
    ("forest", "phonk", lambda: _speed(v_rectangles(2, 8, trap=16, name="mg98_count_rectangles_2x8", c=120),
                                       15, 15 + 108 * 0.5, 0.45)),
    ("slate", "hyperpop", lambda: v_countdigits([("V", "U", 9), ("DO", "Q", 11)], seed=823,
                                                name="mg99_count_letters_5")),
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
        print(render(name, dur, fn, ev, out, seed=180 + i, style=style), dur, info)
