"""MindGlitch batch 29 (2026-12-24 run, for Dec 26). 7-day data: 38 posts, 6,196 views (~163/post), 44 comments.
Medium-sized boards lead (tri 7x4 486/7c, trigrid n=4 379/5c, tri 4x9 330/3c, 4x8 322); 9 AM fans faded (41, 121, 48),
so 9 AM keeps getting new figures, and the fan stays at 3 PM with few bars.
NEW figures: the "window" (square, both midlines, all diagonals of the four panes = 44 triangles) and a staircase
grid for rectangles (35).
Dec 26: window triangles (44) 9 AM, missing number 1-56 11 AM, triangles 9 lines x 3 bars (108) 3 PM,
staircase rectangles (35) 5 PM, squares 5x8 (100) 7 PM."""
import os, sys
from batch28 import *
from batch28 import _min30, _speed, _recta, theme, _END
from batch25 import v_rects_mask

STAIRS = ["X...", "XX..", "XXX.", "XXXX"]


def window(cx=540, cy=900, h=400):
    """Square with both midlines, both long diagonals and the inner diamond (whole lines, none collinear)."""
    x0, x1, y0, y1 = cx - h, cx + h, cy - h, cy + h
    return [((x0, y), (x1, y)) for y in (y0, cy, y1)] + [((x, y0), (x, y1)) for x in (x0, cx, x1)] + \
           [((x0, y0), (x1, y1)), ((x0, y1), (x1, y0))] + \
           [((cx, y0), (x1, cy)), ((x1, cy), (cx, y1)), ((cx, y1), (x0, cy)), ((x0, cy), (cx, y0))]


# (theme, style, builder): Dec 26 9 AM, 11 AM, 3, 5, 7 PM
ALL = [
    ("ember", "trap", lambda: v_linetris(window(), 44, 16, "mg156_window_triangles", T=12, step=0.3)),
    ("violet", "house", lambda: _min30(_recta(v_missingnum([("missing", 56)], seed=1021,
                                                           name="mg157_missing_number_12"), _END))),
    ("ember", "phonk", lambda: _speed(v_triangles_rays(9, 3, trap=27, name="mg158_count_triangles_33"),
                                      15, 15 + 108 * 0.45, 0.28)),
    ("forest", "lofi", lambda: v_rects_mask(STAIRS, name="mg159_staircase_rectangles", c=185, STEP=0.45,
                                            note="The steps hide the big ones")),
    ("ocean", "hyperpop", lambda: _min30(v_squares_rect(5, 8, name="mg160_count_squares_5x8", trap=40, c=115))),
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
        print(render(name, dur, fn, ev, out, seed=300 + i, style=style), dur, info)
