"""MindGlitch batch 21 (2026-12-16 run, for Dec 18). Data Dec 13-15 (views lag ~24 h): 3 PM triangles
lead again (325, 213/9 comments), 11 AM missing number 227/5c (best 11 AM since moving there),
7 PM rectangles steady (133-186), 5 PM find-char / spot-diff ~80-120 with comments, 9 PM letters
collapsed (115 -> 34). Dec 18 drops 9 PM and brings back 3 PM triangles: slots 9 AM, 11 AM, 3, 5, 7 PM.
Fresh: squares 4x8 (70) at 9 AM, missing number 1-60 at 11 AM, triangles 7 rays x 4 bars (84) at 3 PM,
find-char X-in-K / 3-in-E at 5 PM, rectangles 4x5 (150) at 7 PM."""
import os, sys
import mg
from batch20 import *
from batch20 import _w, _min30, _speed, _recta, theme
from batch19 import _END

# (theme, style, builder) in slot order: 9 AM, 11 AM, 3, 5, 7 PM
ALL = [
    ("ocean", "phonk", lambda: _min30(v_squares_rect(4, 8, name="mg115_count_squares_4x8", trap=32, c=115))),
    ("violet", "house", lambda: _min30(_recta(v_missingnum([("missing", 60)], seed=967,
                                                           name="mg116_missing_number_4"), _END))),
    ("ember", "trap", lambda: _speed(v_triangles_rays(7, 4, trap=40, name="mg117_count_triangles_19"),
                                     15, 15 + 84 * 0.45, 0.32)),
    ("slate", "hyperpop", lambda: _w(v_findletter(a=("K", "X"), b=("E", "3"), seed=971,
                                                  name="mg118_find_char_kx"))),
    ("forest", "lofi", lambda: _speed(v_rectangles(4, 5, trap=20, name="mg119_count_rectangles_4x5", c=150),
                                      15, 15 + 150 * 0.5, 0.15)),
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
        print(render(name, dur, fn, ev, out, seed=220 + i, style=style), dur, info)
