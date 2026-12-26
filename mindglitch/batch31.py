"""MindGlitch batch 31 (2026-12-26 run, for Dec 28). 7-day data: 36 posts, 6,562 views (~182/post), 49 comments.
Settled posts (Dec 19-24) by slot: 5 PM 251, 3 PM 217, 11 AM 199, 9 AM 152, 7 PM 136, so 7 PM stays dropped.
Triangle grids lead 5 PM (384, 317), so a hexagon cut from the same grid goes there. Missing number holds ~220-260
on boards under 60. NEW figures: the envelope (two crossed panels plus the big cross = 66), the triangle-grid hexagon (38)
and a step pyramid for squares (18 + 9 + 2 = 29).
Dec 28: envelope triangles 9 AM, missing number 1-55 11 AM, pyramid squares 1 PM, triangles 10 lines x 3 bars (135)
3 PM, hexagon triangles (38) 5 PM."""
import math, os, sys
from batch30 import *
from batch30 import _min30, _speed, _recta, theme, _END
from batch23 import v_squares_mask

PYRAMID = ["..XX..", ".XXXX.", "XXXXXX", "XXXXXX"]


def envelope(x0=80, x1=1000, y0=560, y1=1240):
    """Rectangle split by its midline, each half crossed, plus both long diagonals."""
    m = (x0 + x1) / 2; A, B, C, D, M, N = (x0, y0), (x1, y0), (x1, y1), (x0, y1), (m, y0), (m, y1)
    return [(A, B), (B, C), (C, D), (D, A), (M, N), (A, N), (D, M), (M, C), (N, B), (A, C), (B, D)]


def hexagon(cx=540, cy=900, s=235):
    """Regular hexagon of side 2 ruled with the triangle grid: 5 lines in each of 3 directions."""
    h = s * math.sqrt(3) / 2; out = []
    for k in range(-2, 3):
        half = (4 - abs(k)) * s / 2
        for a in (0, math.pi / 3, 2 * math.pi / 3):
            rot = lambda x, y: (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
            out.append((rot(-half, k * h), rot(half, k * h)))
    return out


# (theme, style, builder): Dec 28 9 AM, 11 AM, 1, 3, 5 PM
ALL = [
    ("ember", "trap", lambda: v_linetris(envelope(), 66, 16, "mg166_envelope_triangles", T=12, step=0.26)),
    ("violet", "house", lambda: _min30(_recta(v_missingnum([("missing", 55)], seed=1033,
                                                           name="mg167_missing_number_14"), _END))),
    ("ocean", "lofi", lambda: _min30(v_squares_mask(PYRAMID, name="mg168_pyramid_squares", c=160))),
    ("ember", "phonk", lambda: _speed(v_triangles_rays(10, 3, trap=30, name="mg169_count_triangles_35"),
                                      15, 15 + 135 * 0.45, 0.23)),
    ("forest", "hyperpop", lambda: v_linetris(hexagon(), 38, 24, "mg170_hexagon_triangles", T=12, step=0.36)),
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
        print(render(name, dur, fn, ev, out, seed=320 + i, style=style), dur, info)
