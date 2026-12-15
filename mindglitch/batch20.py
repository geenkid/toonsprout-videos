"""MindGlitch batch 20 (2026-12-15 run, for Dec 17). 3-day data (views lag ~24 h): 3 PM triangles 231/5
comments (Dec 14) and 7 PM rectangles 176/137 lead; 9 AM triangles 142; letters at 9 PM slipped
(115); 11 AM hidden word flopped (47); 5 PM find-char gets few views (49-117) but the most comments
per view (6 on 49 views). Dec 17 keeps 9 AM, 11 AM, 5, 7, 9 PM.
NEW format: count the circles (overlapping, nested and tiny rings, numbered one by one in the reveal),
a counting format like the winners, at 5 PM. Fresh: triangles 6 rays x 5 bars (75) at 9 AM,
squares 3x8 (44, the original 1k-view format) at 11 AM, rectangles 3x7 (168) at 7 PM,
find-char P-in-R / 1-in-7 at 9 PM (moves letters out after two weak nights)."""
import math, os, random, sys
from PIL import Image, ImageDraw
import mg
from batch19 import *
from batch19 import _w, _min30, _speed, _recta, theme


# ---------------- NEW: count the circles ----------------
def v_circles(n=14, trap=9, seed=951, T=15, name="mg_count_circles", step=0.5):
    """n outline circles in a panel: some overlap, some nest (concentric pairs), some are tiny.
    Every pair differs clearly (centre gap or radius gap >= 30 px) so the count is unambiguous.
    info = n."""
    rng = random.Random(seed)
    X0, Y0, PW, PH = 70, 480, 940, 1040
    circ = []
    def ok(x, y, r):
        if x - r < X0 + 16 or x + r > X0 + PW - 16 or y - r < Y0 + 16 or y + r > Y0 + PH - 16: return False
        for a, b, s in circ:
            dc = math.hypot(x - a, y - b)
            if abs(dc - abs(r - s)) < 26 or abs(dc - (r + s)) < 26: return False  # no near-tangent rings
            if dc < 30 and abs(r - s) < 40: return False
        return True
    # 3 concentric pairs (the trap), then free circles with a few tiny ones
    while len(circ) < 6:
        r = rng.uniform(110, 220); x = rng.uniform(X0 + r, X0 + PW - r); y = rng.uniform(Y0 + r, Y0 + PH - r)
        r2 = r * rng.uniform(0.45, 0.6)
        if ok(x, y, r):
            circ.append((x, y, r))
            if ok(x, y, r2): circ.append((x, y, r2))
            else: circ.pop()
    tries = 0
    while len(circ) < n:
        tries += 1; assert tries < 200000
        r = rng.choice([rng.uniform(35, 60), rng.uniform(90, 230)])
        x = rng.uniform(X0 + r, X0 + PW - r); y = rng.uniform(Y0 + r, Y0 + PH - r)
        if ok(x, y, r): circ.append((x, y, r))
    order = sorted(range(n), key=lambda i: (circ[i][1] - circ[i][2], circ[i][0]))  # top to bottom
    PAL = [(0, 240, 255), (255, 222, 0), (255, 80, 160), (120, 255, 120), (255, 150, 40)]
    def panel(img, upto=0, last_lt=1.0):
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        d.rounded_rectangle([X0, Y0, X0 + PW, Y0 + PH], radius=36, fill=(18, 18, 28, 235),
                            outline=(255, 255, 255, 120), width=4)
        for x, y, r in circ:
            d.ellipse([x - r, y - r, x + r, y + r], outline=(245, 245, 245, 255), width=9)
        fn = font(44)
        for k in range(upto):
            x, y, r = circ[order[k]]; c = PAL[k % len(PAL)]
            w = 14 if k < upto - 1 else int(14 + 10 * (1 - ease(min(1, last_lt * 3))))
            d.ellipse([x - r, y - r, x + r, y + r], outline=c + (255,), width=w)
            # label on the top of the ring
            s = str(k + 1); tw = d.textlength(s, font=fn); lx, ly = x, y - r
            d.ellipse([lx - 30, ly - 30, lx + 30, ly + 30], fill=c + (255,))
            d.text((lx - tw / 2, ly - 27), s, font=fn, fill=(0, 0, 0))
        img.paste(L, (0, 0), L)
    title = "How many CIRCLES?"
    def hook(img, lt, t):
        panel(img); text(img, title, 240, 84, hl={"CIRCLES?"}); pill(img, f"Most people say {trap}...", 1640)
    def think(img, lt, t):
        panel(img); text(img, title, 240, 84, hl={"CIRCLES?"}); countdown(img, T - lt, T, cy=1700, r=80)
    def sus(img, lt, t):
        panel(img); text(img, "Comment your number first", 230, 72); text(img, rev_in(lt), 1660, 84, fill=YEL)
    def rev(img, lt, t):
        k = min(n, int(lt / step) + 1); panel(img, k, lt - (k - 1) * step)
        text(img, f"{k}", 1660, 150, fill=YEL); text(img, "Counting...", 230, 80)
    def ans(img, lt, t):
        panel(img, n); text(img, f"{n} CIRCLES", 1660, 120, fill=YEL); text(img, "Rings inside rings count too!", 240, 70)
    def cta(img, lt, t):
        text(img, "Did you get it right?", 700, 96); text(img, "Comment your number", 960, 88, fill=YEL)
        text(img, "Follow for daily brain games", 1250, 56, weight="ExtraBold")
    t1 = 2.5; t2 = t1 + T; t3 = t2 + 2.5; t4 = t3 + n * step + 0.3; t5 = t4 + 3; dur = t5 + 4
    sc = [(0, t1, hook), (t1, t2, think), (t2, t3, sus), (t3, t4, rev), (t4, t5, ans), (t5, dur, cta)]
    ev = [(0, "boom"), (t1, "whoosh")] + ticks(t1, T) + [(t2, "riser")] + \
         [(t3 + i * step, "pop") for i in range(n)] + [(t4, "ding"), (t5, "whoosh")]
    return name, dur, timeline(sc, dur), ev, n


# (theme, style, builder) in slot order: 9 AM, 11 AM, 5, 7, 9 PM
ALL = [
    ("ember", "phonk", lambda: _speed(v_triangles_rays(6, 5, trap=30, name="mg110_count_triangles_18"),
                                      15, 15 + 75 * 0.45, 0.36)),
    ("ocean", "house", lambda: _min30(v_squares_rect(3, 8, name="mg111_count_squares_3x8", trap=24, c=120))),
    ("violet", "lofi", lambda: v_circles(n=14, trap=9, seed=953, name="mg112_count_circles")),
    ("forest", "trap", lambda: _speed(v_rectangles(3, 7, trap=21, name="mg113_count_rectangles_3x7", c=130),
                                      15, 15 + 168 * 0.5, 0.12)),
    ("slate", "hyperpop", lambda: _w(v_findletter(a=("R", "P"), b=("7", "1"), seed=959,
                                                  name="mg114_find_char_pr"))),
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
        print(render(name, dur, fn, ev, out, seed=210 + i, style=style), dur, info)
