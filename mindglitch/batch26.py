"""MindGlitch batch 26 (2026-12-21 run, for Dec 23). 7-day data: triangles still lead (Dec 15 3 PM 658/10c,
Dec 16 9 AM 631/7c, Dec 18 3 PM 485/7c, Dec 20 3 PM 263/4c, Dec 21 9 AM 229/3c). The 5 PM test slot has a
winner: the triangle grid (Dec 19, 306 views/5c) beat circles (1), cross squares (111) and find-char (67),
so 5 PM keeps the triangle grid and grows it to 6 rows (78). 11 AM missing number holds 143-192, 7 PM
rectangles 104-210. Counting formats only.
Dec 23: triangles 4 rays x 8 bars (48) 9 AM, missing number 1-90 11 AM, triangles 5 rays x 9 bars (90)
3 PM, triangle grid n=6 (78) 5 PM, rectangles 3x9 (270) 7 PM."""
import os, sys
import mg
from batch25 import *
from batch25 import _w, _min30, _speed, _recta, theme, _END

# (theme, style, builder): Dec 23 9 AM, 11 AM, 3, 5, 7 PM
ALL = [
    ("ember", "phonk", lambda: _speed(v_triangles_rays(4, 8, trap=32, name="mg141_count_triangles_28"),
                                      15, 15 + 48 * 0.45, 0.6)),
    ("violet", "lofi", lambda: _min30(_recta(v_missingnum([("missing", 90)], seed=1009,
                                                          name="mg142_missing_number_9"), _END))),
    ("ember", "trap", lambda: _speed(v_triangles_rays(5, 9, trap=45, name="mg143_count_triangles_29"),
                                     15, 15 + 90 * 0.45, 0.33)),
    ("forest", "house", lambda: v_trigrid(6, trap=36, name="mg144_triangle_grid_6", step=0.16)),
    ("slate", "hyperpop", lambda: _speed(v_rectangles(3, 9, trap=27, name="mg145_count_rectangles_3x9", c=110),
                                         15, 15 + 270 * 0.5, 0.105)),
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
        print(render(name, dur, fn, ev, out, seed=270 + i, style=style), dur, info)
