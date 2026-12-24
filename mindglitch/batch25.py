"""MindGlitch batch 25 (2026-12-20 run, for Dec 22). 7-day data (views lag 24-48 h; Dec 17 5/7 PM, Dec 18
9/11 AM/7 PM and all of Dec 19 5/7 PM still read 0-5): triangles still lead (Dec 15 3 PM 641/10c, Dec 16
9 AM 591/7c, Dec 17 3 PM 322, Dec 18 3 PM 310/6c), squares 3x8 217, 11 AM missing number 145-272/5c,
7 PM rectangles 163-234. Counting formats only.
NEW format for the 5 PM test slot: count the RECTANGLES in an L-shaped grid (a 3x4 grid with the top-right
1x2 corner cut away). Rectangles are proven at 7 PM; the cut corner breaks the usual formula, so the
answer is counted by brute force.
Dec 22: triangles 6 rays x 7 bars (105) 9 AM, missing number 1-84 11 AM, triangles 9 rays x 2 bars (72)
3 PM, L-grid rectangles 5 PM, rectangles 4x6 (210) 7 PM."""
import os, sys
from PIL import ImageDraw
import mg
from batch24 import *
from batch24 import _w, _min30, _speed, _recta, theme, _END


# ---------------- NEW: count the rectangles inside an irregular (L-shaped) grid ----------------
LSHAPE = ["XX..",
          "XXXX",
          "XXXX"]


def rects_in_mask(mask):
    R, C = len(mask), len(mask[0]); ok = lambda r, c: mask[r][c] == "X"
    out = []
    for h in range(1, R + 1):
        for w in range(1, C + 1):
            for r in range(R - h + 1):
                for q in range(C - w + 1):
                    if all(ok(r + i, q + j) for i in range(h) for j in range(w)):
                        out.append((h, w, r, q))
    out.sort(key=lambda x: (x[0] * x[1], x[0], x[1]))
    return out


def v_rects_mask(mask=LSHAPE, name="mg_lgrid_rectangles", c=230, trap=None, STEP=0.5,
                 note="The missing corner breaks the formula"):
    R, C = len(mask), len(mask[0]); S_w, S_h = C * c, R * c
    G0 = ((W - S_w) // 2, 560 + (760 - S_h) // 2)
    rects = rects_in_mask(mask); total = len(rects)
    cells = sum(row.count("X") for row in mask)
    trap = trap or cells

    def grid(img):
        d = ImageDraw.Draw(img)
        for r in range(R):
            for q in range(C):
                if mask[r][q] == "X":
                    x0, y0 = G0[0] + q * c, G0[1] + r * c
                    d.rectangle([x0, y0, x0 + c, y0 + c], outline=WHITE, width=10)

    def hl(img, k):
        h, w, r, q = rects[k]; x0 = G0[0] + q * c; y0 = G0[1] + r * c
        return overlay(img, lambda d: d.rectangle([x0, y0, x0 + w * c, y0 + h * c],
                                                  fill=(0, 240, 255, 90), outline=ACC2 + (255,), width=16))
    Q = "How many RECTANGLES?"
    def hook(img, lt, t):
        text(img, Q, 260, 86, hl={"RECTANGLES?"}); grid(img)
        pill(img, f"Most people say {trap}", 1420)
    def think(img, lt, t):
        text(img, Q, 260, 86, hl={"RECTANGLES?"}); grid(img)
        text(img, "Squares count too! Comment first", 1400, 52, weight="ExtraBold")
        countdown(img, 10 - lt, 10, cy=1640, r=85)
    def sus(img, lt, t):
        grid(img); text(img, f"It's NOT {trap}...", 280, 88, hl={"NOT"})
        text(img, rev_in(lt), 1450, 80, fill=YEL)
    def rev(img, lt, t):
        k = min(total - 1, int(lt / STEP)); img = hl(img, k); grid(img)
        h, w = rects[k][:2]
        text(img, f"{h} x {w} shapes", 280, 80, fill=YEL)
        text(img, f"{k + 1}", 1430, 140)
        return img
    def final(img, lt, t):
        grid(img)
        s = 1 + 0.15 * max(0, 1 - lt * 3)
        text(img, f"= {total}", 1380, int(130 * s), fill=YEL)
        text(img, "RECTANGLES", 1530, 80, fill=YEL)
        text(img, note, 280, 58)
        if lt > 1.5: text(img, f"Got {total}? Follow for a harder one", 1680, 50, weight="ExtraBold")
    Rv = 15; rt = total * STEP
    sc = [(0, 2.5, hook), (2.5, 12.5, think), (12.5, Rv, sus), (Rv, Rv + rt, rev), (Rv + rt, Rv + rt + 6, final)]
    dur = Rv + rt + 6
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 10) + [(12.5, "riser"), (Rv, "whoosh")] + \
         [(Rv + i * STEP, "pop") for i in range(total)] + [(Rv + rt, "ding")]
    return name, dur, timeline(sc, dur), ev, total


# (theme, style, builder): Dec 22 9 AM, 11 AM, 3, 5, 7 PM
ALL = [
    ("ember", "trap", lambda: _speed(v_triangles_rays(6, 7, trap=42, name="mg136_count_triangles_26"),
                                     15, 15 + 105 * 0.45, 0.28)),
    ("violet", "lofi", lambda: _min30(_recta(v_missingnum([("missing", 84)], seed=1003,
                                                          name="mg137_missing_number_8"), _END))),
    ("ember", "house", lambda: _speed(v_triangles_rays(9, 2, trap=18, name="mg138_count_triangles_27"),
                                      15, 15 + 72 * 0.45, 0.42)),
    ("ocean", "phonk", lambda: v_rects_mask(LSHAPE, name="mg139_lgrid_rectangles")),
    ("slate", "hyperpop", lambda: _speed(v_rectangles(4, 6, trap=24, name="mg140_count_rectangles_4x6", c=160),
                                         15, 15 + 210 * 0.5, 0.13)),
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
        print(render(name, dur, fn, ev, out, seed=260 + i, style=style), dur, info)
