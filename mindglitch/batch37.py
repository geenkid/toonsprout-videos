"""MindGlitch batch 37 (2027-01-01 run, for Jan 3). 7-day data (Dec 25-31): 35 posts, 6,294 views (~180/post), 42 comments.
Dec 31 was the weakest day (88-176): plain 3x10 squares 88 and the abstract corner lines 115, while shaped squares
(pyramid 239, staircase 234) and the missing number (267 on Dec 30) held up. So 1 PM stays on a shape people can
name and both triangle slots avoid bare fans.
NEW format: count only the triangles that CONTAIN the star (v_startris). Brute force lists every triangle, then keeps
those with the star strictly inside. NEW figures: rocket, arrow of squares, castle of rectangles.
Jan 3: rocket 9 AM, missing number 1-49 11 AM, arrow squares 1 PM, castle rectangles 3 PM, star triangles 5 PM."""
import itertools, math, os, sys
from PIL import ImageDraw
from batch36 import *
from batch36 import _min30, _recta, theme, _END
from batch28 import line_tris

ARROW = ["...X...", "..XXX..", ".XXXXX.", "XXXXXXX", "..XXX..", "..XXX.."]
CASTLE = ["X.X.X", "XXXXX", "XXXXX"]
STAR_AT = (540, 1198)


def rocket():
    """Rocket: nose, body with an X and a centre line, two fins, and a flame."""
    A, L, R, P, Q = (540, 490), (360, 740), (720, 740), (360, 1130), (720, 1130)
    F, G = (150, 1290), (930, 1290)
    return [(A, L), (A, R), (L, R), (L, P), (R, Q), (P, Q), (L, Q), (R, P), (A, (540, 1340)),
            ((360, 900), F), (F, P), ((720, 900), G), (G, Q), (P, (540, 1340)), (Q, (540, 1340))]


def star_figure():
    """Big triangle, its upside-down middle triangle, and one line from each lower corner."""
    A, B, C = (540, 480), (80, 1300), (1000, 1300)
    m = lambda p, q, f: (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
    D, E, F = m(A, B, .5), m(A, C, .5), m(B, C, .5)
    return [(A, B), (A, C), (B, C), (D, E), (D, F), (E, F), (B, m(A, C, .68)), (C, m(A, B, .68))]


def _inside(p, t):
    s = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) for a, b in zip(t, t[1:] + t[:1])]
    return all(x > 0 for x in s) or all(x < 0 for x in s)


def star_clearance(segs, p):
    """Distance from the star to the nearest drawn line: must exceed the star's radius."""
    def dist(a, b):
        u = max(0, min(1, ((p[0]-a[0])*(b[0]-a[0]) + (p[1]-a[1])*(b[1]-a[1])) / math.dist(a, b) ** 2))
        return math.dist(p, (a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])))
    return min(dist(a, b) for a, b in segs)


def v_startris(segs, p, want, trap, name, T=12, step=1.1, r=34):
    tris = [t for t in line_tris(segs) if _inside(p, t)]; N = len(tris)
    assert N == want and star_clearance(segs, p) > r + 6, (N, star_clearance(segs, p))
    PAL = [(0, 190, 215), (225, 175, 0), (215, 50, 125), (70, 185, 80)]
    pts = [(p[0] + (r if i % 2 == 0 else r * .42) * math.sin(math.pi * i / 5),
            p[1] - (r if i % 2 == 0 else r * .42) * math.cos(math.pi * i / 5)) for i in range(10)]

    def fig(img, k=None):
        d = ImageDraw.Draw(img)
        if k is not None: d.polygon(tris[k], fill=PAL[k % 4])
        for a, b in segs: d.line([a, b], fill=WHITE, width=9)
        if k is not None: d.line(tris[k] + tris[k][:2], fill=ACC2, width=13, joint="curve")
        d.polygon(pts, fill=YEL, outline=(20, 20, 30))
    Q = "How many triangles hold the STAR?"
    def hook(img, lt, t):
        fig(img); text(img, Q, 250, 80, hl={"STAR"}); pill(img, f"Most people say {trap}", 1450)
    def think(img, lt, t):
        fig(img); text(img, Q, 250, 80, hl={"STAR"})
        text(img, "The star must be INSIDE it", 1410, 54, weight="ExtraBold"); countdown(img, T - lt, T, cy=1640, r=85)
    def sus(img, lt, t):
        fig(img); text(img, f"It's NOT {trap}...", 250, 88, hl={"NOT"}); text(img, rev_in(lt), 1450, 80, fill=YEL)
    def rev(img, lt, t):
        k = min(N - 1, int(lt / step)); fig(img, k)
        text(img, "Smallest to biggest", 260, 70, fill=YEL); text(img, f"{k + 1}", 1430, 140)
    def final(img, lt, t):
        fig(img); text(img, "All of them share one star", 260, 68)
        s = 1 + 0.15 * max(0, 1 - lt * 3)
        text(img, f"= {N} TRIANGLES", 1410, int(104 * s), fill=YEL)
        if lt > 1.5: text(img, f"Got {N}? Follow for a harder one", 1590, 50, weight="ExtraBold")
    t1 = 2.5; t2 = t1 + T; t3 = t2 + 2.5; t4 = t3 + N * step; dur = t4 + 6
    sc = [(0, t1, hook), (t1, t2, think), (t2, t3, sus), (t3, t4, rev), (t4, dur, final)]
    ev = [(0, "boom"), (t1, "whoosh")] + ticks(t1, T) + [(t2, "riser")] + \
         [(t3 + i * step, "pop") for i in range(N)] + [(t4, "ding")]
    return name, dur, timeline(sc, dur), ev, N


if __name__ == "__main__" and sys.argv[1] == "count":
    for f in (rocket, star_figure):
        s = f(); t = line_tris(s); V = sorted({(round(x), round(y)) for a in t for x, y in a})
        near = [(p, q, round(math.dist(p, q))) for p, q in itertools.combinations(V, 2) if math.dist(p, q) < 60]
        print(f.__name__, len(t), brute_triangles(s), "min area", round(min(
            abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2 for a, b, c in t)), near)
    s = star_figure(); t = line_tris(s)
    for p in [(x, y) for y in range(560, 1290, 30) for x in range(300, 781, 40)]:
        if star_clearance(s, p) > 40: print(p, sum(_inside(p, q) for q in t), round(star_clearance(s, p)))
    print([(k, len(q)) for k, q in squares_in_mask(ARROW)], sum(len(q) for k, q in squares_in_mask(ARROW)), len(rects_in_mask(CASTLE)))
    sys.exit()


# (theme, style, builder): Jan 3 9 AM, 11 AM, 1, 3, 5 PM
ALL = [
    ("ember", "hyperpop", lambda: v_linetris(rocket(), 24, 13, "mg196_rocket_triangles", T=13, step=0.45)),
    ("violet", "house", lambda: _min30(_recta(v_missingnum([("missing", 49)], seed=1123,
                                                           name="mg197_missing_number_19"), _END))),
    ("ocean", "trap", lambda: _min30(v_squares_mask(ARROW, name="mg198_arrow_squares", c=135))),
    ("slate", "lofi", lambda: v_rects_mask(CASTLE, name="mg199_castle_rectangles", c=190, trap=13, STEP=0.3,
                                           note="The gaps break the formula")),
    ("forest", "phonk", lambda: v_startris(star_figure(), STAR_AT, 9, 4, "mg200_star_triangles")),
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
        print(render(name, dur, fn, ev, out, seed=380 + i, style=style), dur, info)
