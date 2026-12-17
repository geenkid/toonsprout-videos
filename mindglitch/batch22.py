"""MindGlitch batch 22 (2026-12-17 run, for Dec 19 + a 3 PM top-up today). 7-day data (views lag ~24 h):
3 PM triangles is the clear winner (639 views / 10 comments Dec 15, 325 Dec 14), 9 AM triangles 237,
11 AM missing number 272/5c, 7 PM rectangles 159-230 (9 comments on 4x4), 5 PM find-char / spot-diff
/ missing number 82-141. Counting formats win, so the 5 PM slot gets a NEW counting format.
NEW format: count the triangles inside a big triangle split into a 4-row grid (27: 16 small up/down,
7 size-2, 3 size-3, 1 whole), each one lit in turn in the reveal.
Dec 17 3 PM (empty, best slot): triangles 5 rays x 7 bars (70).
Dec 19: squares 5x7 (85) 9 AM, missing number 1-66 11 AM, triangles 6 rays x 6 bars (90) 3 PM,
triangle grid (27) 5 PM, rectangles 2x9 (135) 7 PM."""
import math, os, sys
from PIL import Image, ImageDraw
import mg
from batch21 import *
from batch21 import _w, _min30, _speed, _recta, theme, _END


# ---------------- NEW: triangles in a triangle grid ----------------
def tri_grid_list(n):
    """All triangles in an n-row triangular grid, as lattice (row, col) vertex triples, smallest first."""
    up, down = [], []
    for k in range(1, n + 1):
        for r in range(0, n - k + 1):
            for c in range(0, r + 1):
                up.append((k, ((r, c), (r + k, c), (r + k, c + k))))
        for r in range(0, n - k + 1):
            for c in range(0, r - k + 1):
                down.append((k, ((r, c), (r, c + k), (r + k, c + k))))
    tris = sorted(up + down, key=lambda kt: kt[0])
    want = sum((n - k + 1) * (n - k + 2) // 2 for k in range(1, n + 1)) + \
           sum((n - 2 * k + 1) * (n - 2 * k + 2) // 2 for k in range(1, n // 2 + 1))
    assert len(tris) == want, (len(tris), want)
    return [t for _, t in tris]


def v_trigrid(n=4, trap=16, T=15, name="mg_triangle_grid", step=0.42):
    tris = tri_grid_list(n); N = len(tris)
    S = 940; s = S / n; h = s * math.sqrt(3) / 2; Y0 = 560
    def P(rc):
        r, c = rc; return (W / 2 + (c - r / 2) * s, Y0 + r * h)
    PAL = [(0, 240, 255), (255, 222, 0), (255, 80, 160), (120, 255, 120), (255, 150, 40)]
    def panel(img, k=None):
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        if k is not None:
            c = PAL[k % len(PAL)]; pts = [P(v) for v in tris[k]]
            d.polygon(pts, fill=c + (110,))
        for r in range(1, n + 1):  # horizontal lines
            d.line([P((r, 0)), P((r, r))], fill=(245, 245, 245, 255), width=9)
        for c in range(0, n):  # lines parallel to the left edge / right edge
            d.line([P((c, c)), P((n, c))], fill=(245, 245, 245, 255), width=9)
            d.line([P((c, 0)), P((n, n - c))], fill=(245, 245, 245, 255), width=9)
        d.line([P((0, 0)), P((n, n))], fill=(245, 245, 245, 255), width=9)
        if k is not None:
            d.polygon([P(v) for v in tris[k]], outline=PAL[k % len(PAL)] + (255,), width=14)
        img.paste(L, (0, 0), L)
    title = "How many TRIANGLES?"
    def hook(img, lt, t):
        panel(img); text(img, title, 260, 84, hl={"TRIANGLES?"}); pill(img, f"Most people say {trap}...", 1640)
    def think(img, lt, t):
        panel(img); text(img, title, 260, 84, hl={"TRIANGLES?"}); countdown(img, T - lt, T, cy=1700, r=80)
    def sus(img, lt, t):
        panel(img); text(img, "Comment your number first", 250, 72); text(img, rev_in(lt), 1660, 84, fill=YEL)
    def rev(img, lt, t):
        k = min(N - 1, int(lt / step)); panel(img, k)
        text(img, f"{k + 1}", 1660, 150, fill=YEL); text(img, "Counting...", 250, 80)
    def ans(img, lt, t):
        panel(img, N - 1); text(img, f"{N} TRIANGLES", 1660, 120, fill=YEL)
        text(img, "Upside-down ones count too!", 260, 70)
    def cta(img, lt, t):
        text(img, "Did you get it right?", 700, 96); text(img, "Comment your number", 960, 88, fill=YEL)
        text(img, "Follow for daily brain games", 1250, 56, weight="ExtraBold")
    t1 = 2.5; t2 = t1 + T; t3 = t2 + 2.5; t4 = t3 + N * step + 0.3; t5 = t4 + 3; dur = t5 + 4
    sc = [(0, t1, hook), (t1, t2, think), (t2, t3, sus), (t3, t4, rev), (t4, t5, ans), (t5, dur, cta)]
    ev = [(0, "boom"), (t1, "whoosh")] + ticks(t1, T) + [(t2, "riser")] + \
         [(t3 + i * step, "pop") for i in range(N)] + [(t4, "ding"), (t5, "whoosh")]
    return name, dur, timeline(sc, dur), ev, N


# (theme, style, builder): Dec 17 3 PM, then Dec 19 9 AM, 11 AM, 3, 5, 7 PM
ALL = [
    ("ember", "trap", lambda: _speed(v_triangles_rays(5, 7, trap=35, name="mg120_count_triangles_20"),
                                     15, 15 + 70 * 0.45, 0.4)),
    ("ocean", "house", lambda: _min30(v_squares_rect(5, 7, name="mg121_count_squares_5x7", trap=35, c=110))),
    ("violet", "lofi", lambda: _min30(_recta(v_missingnum([("missing", 66)], seed=983,
                                                          name="mg122_missing_number_5"), _END))),
    ("ember", "phonk", lambda: _speed(v_triangles_rays(6, 6, trap=36, name="mg123_count_triangles_21"),
                                      15, 15 + 90 * 0.45, 0.3)),
    ("forest", "hyperpop", lambda: v_trigrid(4, trap=16, name="mg124_triangle_grid")),
    ("slate", "trap", lambda: _speed(v_rectangles(2, 9, trap=18, name="mg125_count_rectangles_2x9", c=110),
                                     15, 15 + 135 * 0.5, 0.2)),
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
        print(render(name, dur, fn, ev, out, seed=230 + i, style=style), dur, info)
