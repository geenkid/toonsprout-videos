"""MindGlitch batch 34 (2026-12-29 run, for Dec 31). 7-day data: 35 posts, 5,996 views (~171/post), 40 comments.
Squares at 1 PM led the week's grids (3x9: 277), so the same 3-row shape returns one column wider (3x10 = 56).
Missing number under 60 holds (268/3c, 200). Plain fans keep sliding (215, 104), so 3 PM gets a new twist.
NEW figures: triangle with two lines from every corner, fan crossed by a line from each bottom corner,
New Year hourglass. Dot squares are dropped (2 views).
Dec 31: corner lines 9 AM, missing number 1-59 11 AM, squares 3x10 1 PM, X fan 3 PM, hourglass 5 PM."""
import math, os, sys
from batch33 import *
from batch33 import _min30, _recta, theme, _END


def corner_lines(fr=(0.28, 0.72)):
    """Triangle with two lines from every corner to the opposite side; no three inner lines meet."""
    A, B, C = (540, 480), (85, 1310), (995, 1310)
    on = lambda p, q, f: (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
    out = [(A, B), (B, C), (C, A)]
    for p, q, r in ((A, B, C), (B, C, A), (C, A, B)): out += [(p, on(q, r, f)) for f in fr]
    return out


def x_fan(rays=5, apex=(540, 470), base=1310, half=450, f=.5):
    """Fan of lines from the top, a base, and one line climbing from each bottom corner."""
    at = lambda x, k: (apex[0] + (x - apex[0]) * k, apex[1] + (base - apex[1]) * k)
    xs = [540 - half + 2 * half * i / (rays - 1) for i in range(rays)]
    return [(apex, (x, base)) for x in xs] + [((xs[0], base), (xs[-1], base)),
                                              ((xs[0], base), at(xs[-1], f)), ((xs[-1], base), at(xs[0], f + .12))]


def hourglass(lines=4, bars=(0.42, 0.72, 1), cx=540, cy=930, h=410, half=390):
    """Lines crossing at one waist point, with the same level bars above and below it."""
    xs = [-half + 2 * half * i / (lines - 1) for i in range(lines)]
    return [((cx - x, cy - h), (cx + x, cy + h)) for x in xs] + \
           [((cx - half * f, cy + s * h * f), (cx + half * f, cy + s * h * f)) for s in (-1, 1) for f in bars]


# (theme, style, builder): Dec 31 9 AM, 11 AM, 1, 3, 5 PM
ALL = [
    ("ember", "house", lambda: v_linetris(corner_lines(), 72, 16, "mg181_corner_lines_triangles", T=11, step=0.21)),
    ("violet", "trap", lambda: _min30(_recta(v_missingnum([("missing", 59)], seed=1069,
                                                          name="mg182_missing_number_17"), _END))),
    ("ocean", "hyperpop", lambda: _min30(v_squares_rect(3, 10, name="mg183_count_squares_3x10", trap=30, c=98))),
    ("ember", "phonk", lambda: v_linetris(x_fan(), 44, 20, "mg184_x_fan_triangles", T=12, step=0.32)),
    ("forest", "lofi", lambda: v_linetris(hourglass(), 36, 18, "mg185_hourglass_triangles", T=12, step=0.38)),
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
        print(render(name, dur, fn, ev, out, seed=350 + i, style=style), dur, info)
