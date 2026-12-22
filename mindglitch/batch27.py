"""MindGlitch batch 27 (2026-12-22 run, for Dec 24). 7-day data: triangles still lead (Dec 18 3 PM 7x4
486/7c, Dec 20 3 PM 5x8 313/4c, Dec 21 9 AM 4x9 292/3c; 6x6 179, 8x3 176, 7x5 124). Shape shows no firm pattern
yet; Dec 24 uses 4 and 5 lines, which have done well lately. 11 AM missing number slid as the board grew (1-72 260, 1-78 176), so it goes back to a small 1-50
board. 7 PM rectangles slid too (2x9 210, 2x10 104, 3x8 88), so 7 PM gets an unused squares grid.
NEW format for the 5 PM slot: count the triangles in a CHRISTMAS TREE (3 stacked fans, 36), checked by brute
force over every triple of lines.
Dec 24: triangles 4 lines x 10 bars (60) 9 AM, missing number 1-50 11 AM, triangles 5 lines x 10 bars (100)
3 PM, tree triangles (36) 5 PM, squares 6x6 (91) 7 PM."""
import itertools, os, random, sys
from PIL import Image, ImageDraw
import mg
from batch26 import *
from batch26 import _w, _min30, _speed, _recta, theme, _END


# ---------------- NEW: triangles in a Christmas tree ----------------
TIERS = [(400, 640, 190), (640, 940, 300), (940, 1300, 420)]   # apex y, base y, half width


def tree_lines(tiers=TIERS, rays=4, bars=2):
    segs = []
    for y0, y1, hw in tiers:
        for k in range(rays):
            segs.append(((W / 2, y0), (W / 2 - hw + 2 * hw * k / (rays - 1), y1)))
        for j in range(1, bars + 1):
            f = j / bars; y = y0 + (y1 - y0) * f
            segs.append(((W / 2 - hw * f, y), (W / 2 + hw * f, y)))
    return segs


def tree_tris(tiers=TIERS, rays=4, bars=2):
    out = []
    for y0, y1, hw in tiers:
        for j in range(1, bars + 1):
            f = j / bars; y = y0 + (y1 - y0) * f
            xs = [W / 2 + (-hw + 2 * hw * k / (rays - 1)) * f for k in range(rays)]
            out += [[(W / 2, y0), (a, y), (b, y)] for a, b in itertools.combinations(xs, 2)]
    return out


def brute_triangles(segs):
    """Count triangles whose three sides each lie on one drawn line (no two drawn lines here are collinear)."""
    def meet(s, t):
        (x1, y1), (x2, y2) = s; (x3, y3), (x4, y4) = t
        d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(d) < 1e-6: return None
        a = x1 * y2 - y1 * x2; b = x3 * y4 - y3 * x4
        p = ((a * (x3 - x4) - (x1 - x2) * b) / d, (a * (y3 - y4) - (y1 - y2) * b) / d)
        on = lambda q, u: min(u[0][0], u[1][0]) - .01 <= q[0] <= max(u[0][0], u[1][0]) + .01 and \
            min(u[0][1], u[1][1]) - .01 <= q[1] <= max(u[0][1], u[1][1]) + .01
        return p if on(p, s) and on(p, t) else None
    n = 0
    for s, t, u in itertools.combinations(segs, 3):
        p, q, r = meet(s, t), meet(t, u), meet(s, u)
        if p and q and r and abs((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])) > 1: n += 1
    return n


def v_treetris(trap=18, T=13, step=0.36, name="mg_tree_triangles"):
    segs = tree_lines(); tris = tree_tris(); N = len(tris); per = N // len(TIERS)
    assert brute_triangles(segs) == N, (brute_triangles(segs), N)
    rng = random.Random(24)
    snow = [(rng.randrange(W), rng.randrange(H), rng.randint(3, 7), rng.uniform(60, 150)) for _ in range(70)]

    def tree(img, t, k=None):
        d = ImageDraw.Draw(img)
        for x, y, r, v in snow:
            yy = (y + v * t) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(150, 175, 190))
        d.rectangle([W / 2 - 55, 1304, W / 2 + 55, 1385], fill=(120, 72, 40))
        for y0, y1, hw in TIERS: d.polygon([(W / 2, y0), (W / 2 - hw, y1), (W / 2 + hw, y1)], fill=(12, 92, 52))
        if k is not None: d.polygon(tris[k], fill=(0, 190, 215))
        for a, b in segs: d.line([a, b], fill=WHITE, width=8)
        if k is not None: d.polygon(tris[k], outline=ACC2, width=12)
        d.ellipse([W / 2 - 26, 356, W / 2 + 26, 408], fill=YEL)
    Q = "How many TRIANGLES?"
    def hook(img, lt, t):
        tree(img, t); text(img, Q, 250, 76, hl={"TRIANGLES"}); pill(img, f"Most people say {trap}", 1450)
    def think(img, lt, t):
        tree(img, t); text(img, Q, 250, 76, hl={"TRIANGLES"})
        text(img, "Comment your answer first", 1420, 54, weight="ExtraBold"); countdown(img, T - lt, T, cy=1640, r=85)
    def sus(img, lt, t):
        tree(img, t); text(img, f"It's NOT {trap}...", 230, 88, hl={"NOT"}); text(img, rev_in(lt), 1450, 80, fill=YEL)
    def rev(img, lt, t):
        k = min(N - 1, int(lt / step)); tree(img, t, k)
        text(img, f"Layer {k // per + 1}: {k % per + 1}", 235, 76, fill=YEL); text(img, f"{k + 1}", 1430, 140)
    def final(img, lt, t):
        tree(img, t); text(img, " + ".join([str(per)] * len(TIERS)), 230, 90)
        s = 1 + 0.15 * max(0, 1 - lt * 3)
        text(img, f"= {N} TRIANGLES", 1430, int(104 * s), fill=YEL)
        if lt > 1.5: text(img, "Did you get it? Follow for a harder one", 1610, 46, weight="ExtraBold")
    t1 = 2.5; t2 = t1 + T; t3 = t2 + 2.5; t4 = t3 + N * step; dur = t4 + 6
    sc = [(0, t1, hook), (t1, t2, think), (t2, t3, sus), (t3, t4, rev), (t4, dur, final)]
    ev = [(0, "boom"), (t1, "whoosh")] + ticks(t1, T) + [(t2, "riser")] + \
         [(t3 + i * step, "pop") for i in range(N)] + [(t4, "ding")]
    return name, dur, timeline(sc, dur), ev, N


# (theme, style, builder): Dec 24 9 AM, 11 AM, 3, 5, 7 PM
ALL = [
    ("ember", "trap", lambda: _speed(v_triangles_rays(4, 10, trap=40, name="mg146_count_triangles_30"),
                                     15, 15 + 60 * 0.45, 0.48)),
    ("violet", "house", lambda: _min30(_recta(v_missingnum([("missing", 50)], seed=1013,
                                                           name="mg147_missing_number_10"), _END))),
    ("ember", "phonk", lambda: _speed(v_triangles_rays(5, 10, trap=50, name="mg148_count_triangles_31"),
                                      15, 15 + 100 * 0.45, 0.3)),
    ("forest", "lofi", lambda: v_treetris(name="mg149_christmas_tree_triangles")),
    ("ocean", "hyperpop", lambda: _min30(v_squares_rect(6, 6, name="mg150_count_squares_6x6", trap=36, c=135))),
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
        print(render(name, dur, fn, ev, out, seed=280 + i, style=style), dur, info)
