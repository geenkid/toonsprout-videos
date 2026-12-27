"""MindGlitch batch 32 (2026-12-27 run, for Dec 29). 7-day data: 35 posts, 6,252 views (~179/post), 40 comments.
Missing number on boards under 60 is the steadiest format (263/3c, 227/3c, 215/1c). 3 PM fans with few bars still
lead (8x3 319, 8x4 256/3c), but Dec 26 9x3 opened at 104 in a day, so the fan gets a new twist: two bars that cross.
7 PM stays weakest. Every plain few-bar fan is used up.
NEW format: squares hidden in a grid with extra overlapping squares (v_linesquares, brute-force list = 51).
NEW figures: crossed-bar fan, cut diamond (gem), triangle-grid rhombus.
Dec 29: gem triangles 9 AM, missing number 1-53 11 AM, overlapping squares 1 PM, crossed fan 3 PM, rhombus 5 PM."""
import itertools, math, os, sys
from PIL import ImageDraw
from batch31 import *
from batch31 import _min30, _speed, _recta, theme, _END


def gem(cx=540, y0=500, y1=760, y2=1330):
    """Cut diamond: flat top, zigzag crown, girdle, and facets running to the bottom point."""
    T = [(cx + dx, y0) for dx in (-260, 0, 260)]; G = [(cx + dx, y1) for dx in (-450, -150, 150, 450)]; B = (cx, y2)
    zig = [(T[0], G[0]), (T[0], G[1]), (T[1], G[1]), (T[1], G[2]), (T[2], G[2]), (T[2], G[3])]
    return [(T[0], T[2]), (G[0], G[3])] + zig + [(g, B) for g in G] + [(T[1], B)]


def crossed_fan(rays=6, apex=(540, 470), base=1310, half=450):
    """Fan of lines from the top, a base, and two slanted bars that cross each other."""
    at = lambda x, f: (apex[0] + (x - apex[0]) * f, apex[1] + (base - apex[1]) * f)
    xs = [540 - half + 2 * half * i / (rays - 1) for i in range(rays)]
    return [(apex, (x, base)) for x in xs] + [((xs[0], base), (xs[-1], base)),
                                              (at(xs[0], .5), at(xs[-1], .8)), (at(xs[0], .8), at(xs[-1], .5))]


def rhombus(n=3, s=165, cx=540, cy=915):
    """Rhombus of side n ruled with the triangle grid, standing on its point."""
    a, b = (s / 2, s * math.sqrt(3) / 2), (-s / 2, s * math.sqrt(3) / 2)
    P = lambda i, j: (cx + i * a[0] + j * b[0], cy - n * a[1] + i * a[1] + j * b[1])
    out = [(P(i, 0), P(i, n)) for i in range(n + 1)] + [(P(0, j), P(n, j)) for j in range(n + 1)]
    return out + [(P(min(k, n), max(0, k - n)), P(max(0, k - n), min(k, n))) for k in range(1, 2 * n)]


# ---------------- NEW: squares in a grid with extra overlapping squares ----------------
def overlap_figure(n=4, spots=((1, 1), (2, 2), (3, 3))):
    """n x n grid plus a cell-sized square centred on each of the given grid corners. Units are half cells."""
    seg = [((0, 2 * i), (2 * n, 2 * i)) for i in range(n + 1)] + [((2 * i, 0), (2 * i, 2 * n)) for i in range(n + 1)]
    for r, c in spots:
        x0, x1, y0, y1 = 2 * c - 1, 2 * c + 1, 2 * r - 1, 2 * r + 1
        seg += [((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))]
    return seg


def line_squares(n, seg):
    """Every upright square whose four sides are fully drawn, smallest first."""
    unit = set()
    for (x0, y0), (x1, y1) in seg:
        if y0 == y1: unit |= {("h", x, y0) for x in range(x0, x1)}
        else: unit |= {("v", x0, y) for y in range(y0, y1)}
    out = []
    for k in range(1, 2 * n + 1):
        for y, x in itertools.product(range(2 * n - k + 1), repeat=2):
            if all(("h", x + i, yy) in unit for i in range(k) for yy in (y, y + k)) and \
               all(("v", xx, y + i) in unit for i in range(k) for xx in (x, x + k)): out.append((k, x, y))
    return out


def v_linesquares(want, trap=16, n=4, T=11, step=0.32, name="mg_overlap_squares", u=108):
    seg = overlap_figure(n); sq = line_squares(n, seg); N = len(sq); assert N == want, (N, want)
    x0 = W / 2 - n * u; y0 = 910 - n * u; at = lambda x, y: (x0 + x * u, y0 + y * u)
    PAL = [(0, 150, 175), (215, 50, 125), (70, 160, 80)]

    def fig(img, k=None):
        d = ImageDraw.Draw(img)
        if k is not None:
            s, x, y = sq[k]; d.rectangle([*at(x, y), *at(x + s, y + s)], fill=PAL[k % 3])
        for a, b in seg:
            (xa, ya), (xb, yb) = at(*a), at(*b); d.rectangle([xa - 5, ya - 5, xb + 5, yb + 5], fill=WHITE)
        if k is not None: d.rectangle([*at(x, y), *at(x + s, y + s)], outline=YEL, width=13)
    Q = "How many SQUARES do you see?"
    def hook(img, lt, t):
        fig(img); text(img, Q, 250, 84, hl={"SQUARES"}); pill(img, f"Most people say {trap}", 1450)
    def think(img, lt, t):
        fig(img); text(img, Q, 250, 84, hl={"SQUARES"})
        text(img, "Comment your answer first", 1410, 54, weight="ExtraBold"); countdown(img, T - lt, T, cy=1640, r=85)
    def sus(img, lt, t):
        fig(img); text(img, f"It's NOT {trap}...", 280, 88, hl={"NOT"}); text(img, rev_in(lt), 1450, 80, fill=YEL)
    def rev(img, lt, t):
        k = min(N - 1, int(lt / step)); fig(img, k)
        text(img, "Smallest to biggest", 290, 70, fill=YEL); text(img, f"{k + 1}", 1430, 140)
    def final(img, lt, t):
        fig(img); text(img, "Did you miss the tiny ones?", 250, 80)
        text(img, f"= {N} SQUARES", 1410, int(104 * (1 + 0.15 * max(0, 1 - lt * 3))), fill=YEL)
        if lt > 1.5: text(img, f"Got {N}? Follow for a harder one", 1590, 50, weight="ExtraBold")
    t1 = 2.5; t2 = t1 + T; t3 = t2 + 2.5; t4 = t3 + N * step; dur = t4 + 5
    sc = [(0, t1, hook), (t1, t2, think), (t2, t3, sus), (t3, t4, rev), (t4, dur, final)]
    ev = [(0, "boom"), (t1, "whoosh")] + ticks(t1, T) + [(t2, "riser")] + \
         [(t3 + i * step, "pop") for i in range(N)] + [(t4, "ding")]
    return name, dur, timeline(sc, dur), ev, N


# (theme, style, builder): Dec 29 9 AM, 11 AM, 1, 3, 5 PM
ALL = [
    ("ember", "house", lambda: v_linetris(gem(), 19, 11, "mg171_gem_triangles", T=13, step=0.52)),
    ("violet", "trap", lambda: _min30(_recta(v_missingnum([("missing", 53)], seed=1039,
                                                          name="mg172_missing_number_15"), _END))),
    ("ocean", "lofi", lambda: v_linesquares(51, trap=30, step=0.3, name="mg173_overlap_squares")),
    ("ember", "phonk", lambda: v_linetris(crossed_fan(), 51, 30, "mg174_crossed_fan_triangles", T=11, step=0.28)),
    ("forest", "hyperpop", lambda: v_linetris(rhombus(), 28, 18, "mg175_rhombus_triangles", T=12, step=0.42)),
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
        print(render(name, dur, fn, ev, out, seed=330 + i, style=style), dur, info)
