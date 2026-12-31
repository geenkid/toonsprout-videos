"""MindGlitch batch 36 (2026-12-31 run, for Jan 2). 7-day data: 35 posts, 6,400 views (~183/post), 52 comments.
Missing number 1-57 led Dec 30 again (255 against 124-164 for the figures), so 11 AM is a missing number on a small
board. Rectangles held attention longest of all counting formats (staircase, 11 s watched), so they return at 3 PM.
Triangle figures people can name (tree 304, medians 258) beat abstract ones (joined hexagon 124, rhombus 118),
so both triangle slots use a drawn object.
NEW figures: kite, heart of squares, brick pyramid of rectangles, sailboat.
Jan 2: kite 9 AM, missing number 1-51 11 AM, heart squares 1 PM, pyramid rectangles 3 PM, sailboat 5 PM."""
import itertools, math, os, sys
from batch35 import *
from batch35 import _min30, _recta, theme, _END
from batch23 import v_squares_mask, squares_in_mask
from batch25 import v_rects_mask, rects_in_mask

HEART = [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]
PYRAMID = ["..X..", ".XXX.", "XXXXX"]


def kite():
    """Kite: four sides, both diagonals, and two lines from the bottom tip to the upper edges."""
    T, L, R, B = (540, 490), (150, 820), (930, 820), (540, 1340)
    m = lambda p, q, f: (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
    return [(T, L), (T, R), (L, B), (R, B), (T, B), (L, R), (B, m(T, L, .5)), (B, m(T, R, .5))]


def sailboat():
    """Sailboat: a sail with a mast, one level seam and a line from each lower corner; below the deck a hull with an X."""
    T, L, R = (540, 490), (190, 1080), (890, 1080)
    D, E, K, M = (90, 1080), (990, 1080), (270, 1340), (810, 1340)
    m = lambda p, q, f: (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
    return [(T, L), (T, R), (D, E), (T, (540, 1080)), (m(T, L, .4), m(T, R, .4)), (L, m(T, R, .7)), (R, m(T, L, .7)),
            (D, K), (E, M), (K, M), (D, M), (E, K)]


if __name__ == "__main__" and sys.argv[1] == "count":
    from batch28 import line_tris
    for f in (kite, sailboat):
        s = f(); t = line_tris(s); V = sorted({(round(x), round(y)) for a in t for x, y in a})
        near = [(p, q, round(math.dist(p, q))) for p, q in itertools.combinations(V, 2) if math.dist(p, q) < 60]
        print(f.__name__, len(t), brute_triangles(s), "min area", round(min(
            abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2 for a, b, c in t)), near)
    print([(k, len(q)) for k, q in squares_in_mask(HEART)], len(rects_in_mask(PYRAMID)))
    sys.exit()


# (theme, style, builder): Jan 2 9 AM, 11 AM, 1, 3, 5 PM
ALL = [
    ("ember", "trap", lambda: v_linetris(kite(), 21, 12, "mg191_kite_triangles", T=13, step=0.5)),
    ("violet", "lofi", lambda: _min30(_recta(v_missingnum([("missing", 51)], seed=1117,
                                                          name="mg192_missing_number_18"), _END))),
    ("ocean", "house", lambda: _min30(v_squares_mask(HEART, name="mg193_heart_squares", c=135))),
    ("slate", "phonk", lambda: v_rects_mask(PYRAMID, name="mg194_pyramid_rectangles", c=190, trap=14,
                                            note="The steps break the formula")),
    ("forest", "hyperpop", lambda: v_linetris(sailboat(), 27, 14, "mg195_sailboat_triangles", T=12, step=0.42)),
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
        print(render(name, dur, fn, ev, out, seed=370 + i, style=style), dur, info)
