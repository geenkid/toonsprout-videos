"""MindGlitch batch 24 (2026-12-19 run, for Dec 21). 7-day data (views lag ~24-48 h, several Dec 17-18
posts still read 0): triangles lead again (3 PM 640/10c, 9 AM 589/7c, Dec 17 3 PM 319, 9 AM 227),
squares 3x8/4x8 146-214, 11 AM missing number 133-272, 7 PM rectangles 162-233, letters/find-char 35-142.
Counting formats only. 5 PM keeps testing new counting shapes: today the triangle grid grows to 5 rows (48).
Dec 21: triangles 4 rays x 9 bars (54) 9 AM, missing number 1-78 11 AM, triangles 8 rays x 3 bars (84)
3 PM, triangle grid n=5 (48) 5 PM, rectangles 3x8 (216) 7 PM."""
import os, sys
import mg
from batch23 import *
from batch23 import _w, _min30, _speed, _recta, theme, _END

# (theme, style, builder): Dec 21 9 AM, 11 AM, 3, 5, 7 PM
ALL = [
    ("ember", "house", lambda: _speed(v_triangles_rays(4, 9, trap=36, name="mg131_count_triangles_24"),
                                      15, 15 + 54 * 0.45, 0.55)),
    ("violet", "lofi", lambda: _min30(_recta(v_missingnum([("missing", 78)], seed=997,
                                                          name="mg132_missing_number_7"), _END))),
    ("ember", "phonk", lambda: _speed(v_triangles_rays(8, 3, trap=24, name="mg133_count_triangles_25"),
                                      15, 15 + 84 * 0.45, 0.36)),
    ("forest", "trap", lambda: v_trigrid(5, trap=25, name="mg134_triangle_grid_5", step=0.25)),
    ("slate", "hyperpop", lambda: _speed(v_rectangles(3, 8, trap=24, name="mg135_count_rectangles_3x8", c=120),
                                         15, 15 + 216 * 0.5, 0.13)),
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
        print(render(name, dur, fn, ev, out, seed=250 + i, style=style), dur, info)
