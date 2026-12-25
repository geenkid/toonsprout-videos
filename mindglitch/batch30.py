"""MindGlitch batch 30 (2026-12-25 run, for Dec 27). 7-day data: 36 posts, 6,295 views (~175/post), 49 comments.
Christmas tree (new figure, 5 PM) 294/6c in a day; missing number 1-50 261/3c; tall fans (9 and 10 bars) flopped at
3 PM (42, 99) while 8x3 and 9x2 made 317 and 270. 7 PM stays weakest (118/post), so its post moves to 1 PM.
NEW format: squares hidden in a dot grid, tilted ones included (v_dotsquares, brute-force list, 4x4 = 20).
NEW figure: triangle with its three medians and the midpoint triangle (47).
Dec 27: medians triangle 9 AM, missing number 1-58 11 AM, squares 3x9 (50) 1 PM, triangles 10 lines x 2 bars (90)
3 PM, dot squares (20) 5 PM."""
import itertools, os, sys
from PIL import ImageDraw
from batch29 import *
from batch29 import _min30, _speed, _recta, theme, _END


def medians():
    """Triangle, its three medians and the triangle joining the side midpoints."""
    A, B, C = (540, 480), (90, 1300), (990, 1300)
    m = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    a, b, c = m(B, C), m(A, C), m(A, B)
    return [(A, B), (B, C), (A, C), (A, a), (B, b), (C, c), (a, b), (b, c), (a, c)]


def dot_squares(n):
    """Every square with its four corners on an n x n dot grid: straight ones by size, then tilted ones by size."""
    out = []
    for dx in range(1, n):
        for dy in range(0, n):
            for x, y in itertools.product(range(n), repeat=2):
                P = [(x, y), (x + dx, y + dy), (x + dx - dy, y + dy + dx), (x - dy, y + dx)]
                if all(0 <= u < n and 0 <= v < n for u, v in P): out.append((dy > 0, dx * dx + dy * dy, P))
    out.sort(key=lambda s: s[:2])
    want = sum(k * (n - k) ** 2 for k in range(1, n))
    assert len(out) == want == len({frozenset(s[2]) for s in out}), (len(out), want)
    return out


def v_dotsquares(n=4, trap=14, T=12, step=0.75, name="mg_dot_squares", c=235):
    sq = dot_squares(n); N = len(sq); straight = sum(not s[0] for s in sq)
    x0 = (W - (n - 1) * c) / 2; y0 = 920 - (n - 1) * c / 2
    at = lambda p: (x0 + p[0] * c, y0 + p[1] * c)

    def fig(img, k=None):
        d = ImageDraw.Draw(img)
        if k is not None:
            P = [at(p) for p in sq[k][2]]
            d.polygon(P, fill=(215, 50, 125) if sq[k][0] else (0, 150, 175))
            d.line(P + P[:2], fill=YEL, width=12, joint="curve")
        for p in itertools.product(range(n), repeat=2):
            x, y = at(p); d.ellipse([x - 24, y - 24, x + 24, y + 24], fill=WHITE)
    Q = "How many SQUARES can you make?"
    def hook(img, lt, t):
        fig(img); text(img, Q, 250, 84, hl={"SQUARES"}); pill(img, "Connect any 4 dots", 1420)
    def think(img, lt, t):
        fig(img); text(img, Q, 250, 84, hl={"SQUARES"})
        text(img, "Comment your answer first", 1410, 54, weight="ExtraBold"); countdown(img, T - lt, T, cy=1640, r=85)
    def sus(img, lt, t):
        fig(img); text(img, f"Most people say {trap}...", 280, 84); text(img, rev_in(lt), 1450, 80, fill=YEL)
    def rev(img, lt, t):
        k = min(N - 1, int(lt / step)); fig(img, k)
        text(img, "TILTED ones count too!" if k >= straight else "Straight squares", 280, 76, fill=YEL)
        text(img, f"{k + 1}", 1420, 140)
    def final(img, lt, t):
        fig(img, N - 1); text(img, "Did you miss the tilted ones?", 250, 80)
        text(img, f"= {N} SQUARES", 1410, int(104 * (1 + 0.15 * max(0, 1 - lt * 3))), fill=YEL)
        if lt > 1.5: text(img, f"Got {N}? Follow for a harder one", 1590, 50, weight="ExtraBold")
    t1 = 2.5; t2 = t1 + T; t3 = t2 + 2.5; t4 = t3 + N * step; dur = t4 + 5
    sc = [(0, t1, hook), (t1, t2, think), (t2, t3, sus), (t3, t4, rev), (t4, dur, final)]
    ev = [(0, "boom"), (t1, "whoosh")] + ticks(t1, T) + [(t2, "riser")] + \
         [(t3 + i * step, "pop") for i in range(N)] + [(t4, "ding")]
    return name, dur, timeline(sc, dur), ev, N


# (theme, style, builder): Dec 27 9 AM, 11 AM, 1, 3, 5 PM
ALL = [
    ("ember", "house", lambda: v_linetris(medians(), 47, 16, "mg161_medians_triangles", T=12, step=0.28)),
    ("violet", "lofi", lambda: _min30(_recta(v_missingnum([("missing", 58)], seed=1031,
                                                          name="mg162_missing_number_13"), _END))),
    ("ocean", "hyperpop", lambda: _min30(v_squares_rect(3, 9, name="mg163_count_squares_3x9", trap=27, c=110))),
    ("ember", "phonk", lambda: _speed(v_triangles_rays(10, 2, trap=20, name="mg164_count_triangles_34"),
                                      15, 15 + 90 * 0.45, 0.3)),
    ("forest", "trap", lambda: v_dotsquares(name="mg165_dot_squares")),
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
        print(render(name, dur, fn, ev, out, seed=310 + i, style=style), dur, info)
