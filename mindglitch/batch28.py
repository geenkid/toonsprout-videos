"""MindGlitch batch 28 (2026-12-23 run, for Dec 25). 7-day data: triangles still lead (Dec 16 632/7c,
Dec 18 7x4 486/7c, Dec 21 4x9 330/3c and 8x3 315/3c), but Dec 22-23 9 AM fan triangles fell to 40 and 102 as the
bar count grew. 11 AM missing number fell with the bigger boards (1-72 262, 1-78 215, 1-84 117, 1-90 109).
So: 9 AM swaps the fan for a NEW figure, 11 AM stays on a small board, 3 PM keeps the fan with few bars.
NEW format: triangles in any line figure (v_linetris). The list is built by brute force over every triple of lines,
so the answer is computed, not typed. Used for a triangle with lines from two corners (64) and a five-point
Christmas star inside a pentagon (35).
Dec 25: two-corner triangles (64) 9 AM, missing number 1-52 11 AM, triangles 8 lines x 4 bars (112) 3 PM,
Christmas star (35) 5 PM, squares 4x9 (80) 7 PM."""
import itertools, math, os, random, sys
from PIL import ImageDraw
import mg
from batch27 import *
from batch27 import _w, _min30, _speed, _recta, theme, _END


# ---------------- NEW: triangles in any line figure ----------------
def line_tris(segs):
    """Every triangle whose three sides each lie on one drawn line, smallest first (no collinear segments)."""
    def meet(s, t):
        (x1, y1), (x2, y2) = s; (x3, y3), (x4, y4) = t
        d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(d) < 1e-6: return None
        a = x1 * y2 - y1 * x2; b = x3 * y4 - y3 * x4
        p = ((a * (x3 - x4) - (x1 - x2) * b) / d, (a * (y3 - y4) - (y1 - y2) * b) / d)
        on = lambda q, u: min(u[0][0], u[1][0]) - .01 <= q[0] <= max(u[0][0], u[1][0]) + .01 and \
            min(u[0][1], u[1][1]) - .01 <= q[1] <= max(u[0][1], u[1][1]) + .01
        return p if on(p, s) and on(p, t) else None
    out = []
    for s, t, u in itertools.combinations(segs, 3):
        p, q, r = meet(s, t), meet(t, u), meet(s, u)
        if p and q and r:
            area = abs((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])) / 2
            if area > 1: out.append((round(area), [p, q, r]))
    out.sort(key=lambda x: x[0])
    return [t for _, t in out]


def two_corner(m=3, n=3):
    """Triangle with m extra lines from the left corner and n from the right corner."""
    A, B, C = (540, 480), (90, 1300), (990, 1300)
    mix = lambda p, q, f: (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
    return [(A, B), (B, C), (A, C)] + [(B, mix(C, A, k / (m + 1))) for k in range(1, m + 1)] + \
           [(C, mix(B, A, k / (n + 1))) for k in range(1, n + 1)]


def star(cx=540, cy=920, R=465):
    """Five-point star with its outer pentagon."""
    P = [(cx + R * math.sin(2 * math.pi * k / 5), cy - R * math.cos(2 * math.pi * k / 5)) for k in range(5)]
    return [(P[a], P[b]) for a, b in itertools.combinations(range(5), 2)]


def v_linetris(segs, want, trap, name, T=13, step=0.36, snow=False, note="Big ones count too!"):
    tris = line_tris(segs); N = len(tris)
    assert N == want == brute_triangles(segs), (N, want)
    rng = random.Random(28)
    fl = [(rng.randrange(W), rng.randrange(H), rng.randint(3, 7), rng.uniform(60, 150)) for _ in range(70)]
    PAL = [(0, 190, 215), (225, 175, 0), (215, 50, 125), (70, 185, 80)]

    def fig(img, t, k=None):
        d = ImageDraw.Draw(img)
        if snow:
            for x, y, r, v in fl:
                yy = (y + v * t) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(150, 175, 190))
        if k is not None: d.polygon(tris[k], fill=PAL[k % 4])
        for a, b in segs: d.line([a, b], fill=WHITE, width=9)
        if k is not None: d.line(tris[k] + tris[k][:2], fill=ACC2, width=13, joint="curve")
    Q = "How many TRIANGLES?"
    def hook(img, lt, t):
        fig(img, t); text(img, Q, 250, 84, hl={"TRIANGLES"}); pill(img, f"Most people say {trap}", 1450)
    def think(img, lt, t):
        fig(img, t); text(img, Q, 250, 84, hl={"TRIANGLES"})
        text(img, "Comment your answer first", 1410, 54, weight="ExtraBold"); countdown(img, T - lt, T, cy=1640, r=85)
    def sus(img, lt, t):
        fig(img, t); text(img, f"It's NOT {trap}...", 250, 88, hl={"NOT"}); text(img, rev_in(lt), 1450, 80, fill=YEL)
    def rev(img, lt, t):
        k = min(N - 1, int(lt / step)); fig(img, t, k)
        text(img, "Smallest to biggest", 260, 70, fill=YEL); text(img, f"{k + 1}", 1430, 140)
    def final(img, lt, t):
        fig(img, t); text(img, note, 260, 72)
        s = 1 + 0.15 * max(0, 1 - lt * 3)
        text(img, f"= {N} TRIANGLES", 1410, int(104 * s), fill=YEL)
        if lt > 1.5: text(img, f"Got {N}? Follow for a harder one", 1590, 50, weight="ExtraBold")
    t1 = 2.5; t2 = t1 + T; t3 = t2 + 2.5; t4 = t3 + N * step; dur = t4 + 6
    sc = [(0, t1, hook), (t1, t2, think), (t2, t3, sus), (t3, t4, rev), (t4, dur, final)]
    ev = [(0, "boom"), (t1, "whoosh")] + ticks(t1, T) + [(t2, "riser")] + \
         [(t3 + i * step, "pop") for i in range(N)] + [(t4, "ding")]
    return name, dur, timeline(sc, dur), ev, N


# (theme, style, builder): Dec 25 9 AM, 11 AM, 3, 5, 7 PM
ALL = [
    ("ember", "house", lambda: v_linetris(two_corner(), 64, 16, "mg151_two_corner_triangles", T=11, step=0.24)),
    ("violet", "lofi", lambda: _min30(_recta(v_missingnum([("missing", 52)], seed=1019,
                                                          name="mg152_missing_number_11"), _END))),
    ("ember", "phonk", lambda: _speed(v_triangles_rays(8, 4, trap=32, name="mg153_count_triangles_32"),
                                      15, 15 + 112 * 0.45, 0.27)),
    ("forest", "trap", lambda: v_linetris(star(), 35, 10, "mg154_christmas_star_triangles", snow=True)),
    ("ocean", "hyperpop", lambda: _min30(v_squares_rect(4, 9, name="mg155_count_squares_4x9", trap=36, c=110))),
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
        print(render(name, dur, fn, ev, out, seed=290 + i, style=style), dur, info)
