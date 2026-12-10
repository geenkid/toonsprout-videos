"""MindGlitch batch 15 (2026-12-10 run, for Dec 12). 7-day data: triangles are the most reliable format
(Dec 6 9 PM 278/8c, Dec 9 9 AM 195, Dec 7 9 PM 190, Dec 8 9 AM 163) and rectangles own 7 PM (173-198 with
5-6 comments three days running). Find-char 5 PM 233/8 likes was the best search post. Squares at 3 PM
read 0 views twice (3x7, 4x7), so squares rest again. Dec 12 stays at 5 posts (9 AM, 3, 5, 7, 9 PM) and
doubles up on triangles (9 AM + 9 PM, 12 h apart). Batch 14 added a format, so this batch reuses proven
ones with fresh puzzles: triangles 4 rays x 5 bars and 7 x 3, find-char 2-in-Z / O-in-D, letters
P-in-R / 8-in-B+E, rectangles 3x5."""
import os, sys
import mg
from batch14 import *
from batch14 import _w, _min30, theme

# (theme, style, builder) in slot order: 9 AM, 3, 5, 7, 9 PM
ALL = [
    ("forest", "phonk", lambda: v_triangles_rays(4, 5, trap=20, name="mg85_count_triangles_12")),
    ("ember", "lofi", lambda: _w(v_findletter(a=("Z", "2"), b=("D", "O"), seed=601,
                                              name="mg86_find_char_z2"))),
    ("ocean", "house", lambda: v_countdigits([("R", "P", 8), ("BE", "8", 10)], seed=607,
                                             name="mg87_count_letters_3")),
    ("violet", "hyperpop", lambda: v_rectangles(3, 5, trap=15, name="mg88_count_rectangles_3x5", c=180)),
    ("slate", "trap", lambda: v_triangles_rays(7, 3, trap=21, name="mg89_count_triangles_13")),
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
        print(render(name, dur, fn, ev, out, seed=160 + i, style=style), dur, info)
