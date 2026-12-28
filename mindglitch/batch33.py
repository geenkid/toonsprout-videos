"""MindGlitch batch 33 (2026-12-28 run, for Dec 30). 7-day data: 35 posts, 6,105 views (~174/post), 42 comments.
Missing number under 60 is now the steadiest format (264/3c, 227/3c, 226/2c, 255/3c in a day), so 11 AM keeps it.
3 PM fans slide as plain ones repeat (319, 270, 258, then 166, 151), so the fan gets a slanted line.
Triangle grids lead 5 PM (317, 221), so the new format is built on that grid.
NEW format: diamonds hidden in a triangle grid (v_diamonds, brute-force list checked against the formula = 21).
NEW figures: hexagon with every corner joined (110), fan with one slanted line, staircase for squares (34).
Dec 30: joined hexagon 9 AM, missing number 1-57 11 AM, staircase squares 1 PM, slanted fan 3 PM, diamonds 5 PM."""
import itertools, math, os, sys
from PIL import ImageDraw
from batch32 import *
from batch32 import _min30, _speed, _recta, theme, _END
from batch23 import v_squares_mask

STAIRS = ["X.....", "XX....", "XXX...", "XXXX..", "XXXXX.", "XXXXXX"]


def full_hexagon(cx=540, cy=910, R=455):
    """Regular hexagon with every pair of corners joined: 6 sides and 9 diagonals."""
    P = [(cx + R * math.sin(math.pi * k / 3), cy - R * math.cos(math.pi * k / 3)) for k in range(6)]
    return [(P[a], P[b]) for a, b in itertools.combinations(range(6), 2)]


def slant_fan(rays=5, apex=(540, 470), base=1310, half=450):
    """Fan of lines from the top, a base, one level bar, and one line climbing from the bottom-left corner."""
    at = lambda x, f: (apex[0] + (x - apex[0]) * f, apex[1] + (base - apex[1]) * f)
    xs = [540 - half + 2 * half * i / (rays - 1) for i in range(rays)]
    return [(apex, (x, base)) for x in xs] + [((xs[0], base), (xs[-1], base)), (at(xs[0], .42), at(xs[-1], .42)),
                                              ((xs[0], base), at(xs[-1], .62))]


# ---------------- NEW: diamonds in a triangle grid ----------------
def diamonds(n):
    """Every rhombus ruled on an n-row triangle grid, as (row, col) corners, smallest first."""
    inside = lambda p: 0 <= p[1] <= p[0] <= n
    out = []
    for k in range(1, n + 1):
        for u, v in (((1, 0), (1, 1)), ((1, 0), (0, 1)), ((1, 1), (0, -1))):
            for r, c in itertools.product(range(n + 1), repeat=2):
                P = [(r, c), (r + k * u[0], c + k * u[1]), (r + k * (u[0] + v[0]), c + k * (u[1] + v[1])),
                     (r + k * v[0], c + k * v[1])]
                if all(map(inside, P)): out.append((k, P))
    want = sum(3 * (n - 2 * k + 1) * (n - 2 * k + 2) // 2 for k in range(1, n // 2 + 1))
    assert len(out) == want == len({frozenset(p) for _, p in out}), (len(out), want)
    return out


def v_diamonds(n=4, trap=18, T=12, step=0.55, name="mg_diamonds"):
    dia = diamonds(n); N = len(dia); s = 940 / n; h = s * math.sqrt(3) / 2; Y0 = 500
    P = lambda p: (W / 2 + (p[1] - p[0] / 2) * s, Y0 + p[0] * h)
    seg = [((r, 0), (r, r)) for r in range(1, n + 1)] + [((c, c), (n, c)) for c in range(n)] + \
          [((c, 0), (n, n - c)) for c in range(n)]
    PAL = [(0, 150, 175), (215, 50, 125), (70, 160, 80)]

    def fig(img, k=None):
        d = ImageDraw.Draw(img)
        if k is not None: q = [P(p) for p in dia[k][1]]; d.polygon(q, fill=PAL[k % 3])
        for a, b in seg: d.line([P(a), P(b)], fill=WHITE, width=9)
        if k is not None: d.line(q + q[:2], fill=YEL, width=14, joint="curve")
    Q = "How many DIAMONDS?"
    def hook(img, lt, t):
        fig(img); text(img, Q, 250, 84, hl={"DIAMONDS"}); pill(img, "NOT triangles. Diamonds!", 1450)
    def think(img, lt, t):
        fig(img); text(img, Q, 250, 84, hl={"DIAMONDS"})
        text(img, "Comment your answer first", 1410, 54, weight="ExtraBold"); countdown(img, T - lt, T, cy=1640, r=85)
    def sus(img, lt, t):
        fig(img); text(img, f"Most people say {trap}...", 270, 84); text(img, rev_in(lt), 1450, 80, fill=YEL)
    def rev(img, lt, t):
        k = min(N - 1, int(lt / step)); fig(img, k)
        text(img, "Now the BIG ones" if dia[k][0] > 1 else "Small ones first", 270, 72, fill=YEL)
        text(img, f"{k + 1}", 1430, 140)
    def final(img, lt, t):
        fig(img, N - 1); text(img, "Did you miss the big ones?", 250, 80)
        text(img, f"= {N} DIAMONDS", 1410, int(104 * (1 + 0.15 * max(0, 1 - lt * 3))), fill=YEL)
        if lt > 1.5: text(img, f"Got {N}? Follow for a harder one", 1590, 50, weight="ExtraBold")
    t1 = 2.5; t2 = t1 + T; t3 = t2 + 2.5; t4 = t3 + N * step; dur = t4 + 5
    sc = [(0, t1, hook), (t1, t2, think), (t2, t3, sus), (t3, t4, rev), (t4, dur, final)]
    ev = [(0, "boom"), (t1, "whoosh")] + ticks(t1, T) + [(t2, "riser")] + \
         [(t3 + i * step, "pop") for i in range(N)] + [(t4, "ding")]
    return name, dur, timeline(sc, dur), ev, N


# (theme, style, builder): Dec 30 9 AM, 11 AM, 1, 3, 5 PM
ALL = [
    ("ember", "trap", lambda: v_linetris(full_hexagon(), 110, 24, "mg176_full_hexagon_triangles", T=11, step=0.17)),
    ("violet", "lofi", lambda: _min30(_recta(v_missingnum([("missing", 57)], seed=1063,
                                                          name="mg177_missing_number_16"), _END))),
    ("ocean", "house", lambda: _min30(v_squares_mask(STAIRS, name="mg178_staircase_squares", c=150))),
    ("ember", "phonk", lambda: v_linetris(slant_fan(6), 50, 30, "mg179_slanted_fan_triangles", T=12, step=0.29)),
    ("forest", "hyperpop", lambda: v_diamonds(name="mg180_diamonds")),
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
        print(render(name, dur, fn, ev, out, seed=340 + i, style=style), dur, info)
