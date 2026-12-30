"""MindGlitch batch 35 (2026-12-30 run, for Jan 1). 7-day data: 35 posts, 6,091 views (~174/post), 46 comments.
Missing number is nearly out of fresh boards, so 11 AM twists it: every number is there and ONE shows up twice.
Fans keep fading (227, 105, 131), so 3 PM swaps the single fan for two overlapping peaks.
NEW figures: house, two peaks, snowflake star (six points on the triangle grid), stepped diamond of squares.
Jan 1: house 9 AM, double number 1-53 11 AM, stepped diamond squares 1 PM, two peaks 3 PM, snowflake star 5 PM."""
import itertools, math, os, sys
from batch34 import *
from batch34 import _min30, _recta, theme, _END
from batch23 import v_squares_mask, squares_in_mask

STEP_DIAMOND = ["..XX..", ".XXXX.", "XXXXXX", "XXXXXX", ".XXXX.", "..XX.."]


def house(x0=170, x1=910, top=490, eave=780, base=1330):
    """House: walls, floor, eaves and roof, both wall diagonals, and one line from the roof tip to the floor."""
    A, L, R, P, Q = (540, top), (x0, eave), (x1, eave), (x0, base), (x1, base)
    return [(A, L), (A, R), (L, R), (P, Q), (L, P), (R, Q), (L, Q), (R, P), (A, (540, base))]


def two_peaks(tips=(250, 830), feet=(75, 385, 695, 1005), top=490, base=1310):
    """Two peaks over one floor: every foot on the floor is joined to both tips."""
    return [((feet[0], base), (feet[-1], base))] + [((a, top), (x, base)) for a in tips for x in feet]


def snowflake_star(cx=540, cy=925, R=465):
    """Six-point star whose middle hexagon has its three long diagonals drawn."""
    O = [(cx + R * math.sin(math.pi * k / 3), cy - R * math.cos(math.pi * k / 3)) for k in range(6)]
    r = R / math.sqrt(3)
    I = [(cx + r * math.sin(math.pi * (k + .5) / 3), cy - r * math.cos(math.pi * (k + .5) / 3)) for k in range(6)]
    return [(O[k], O[(k + 2) % 6]) for k in range(6)] + [(I[k], I[k + 3]) for k in range(3)]


if __name__ == "__main__" and sys.argv[1] == "count":
    from batch28 import line_tris
    for f in (house, two_peaks, snowflake_star):
        s = f(); t = line_tris(s); V = sorted({(round(x), round(y)) for a in t for x, y in a})
        near = [(p, q, round(math.dist(p, q))) for p, q in itertools.combinations(V, 2) if math.dist(p, q) < 60]
        print(f.__name__, len(t), brute_triangles(s), "min area", line_tris(s) and round(min(
            abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2 for a, b, c in t)), near)
    print([(k, len(q)) for k, q in squares_in_mask(STEP_DIAMOND)])
    sys.exit()


# (theme, style, builder): Jan 1 9 AM, 11 AM, 1, 3, 5 PM
ALL = [
    ("ember", "house", lambda: v_linetris(house(), 17, 10, "mg186_house_triangles", T=13, step=0.55)),
    ("violet", "trap", lambda: _min30(_recta(v_missingnum([("double", 53)], seed=1104,
                                                          name="mg187_double_number"), _END))),
    ("ocean", "hyperpop", lambda: _min30(v_squares_mask(STEP_DIAMOND, name="mg188_step_diamond_squares", c=142))),
    ("ember", "phonk", lambda: v_linetris(two_peaks(), 38, 12, "mg189_two_peaks_triangles", T=12, step=0.36)),
    ("forest", "lofi", lambda: v_linetris(snowflake_star(), 20, 12, "mg190_snowflake_star_triangles", T=13,
                                          step=0.5, snow=True)),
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
        print(render(name, dur, fn, ev, out, seed=360 + i, style=style), dur, info)
