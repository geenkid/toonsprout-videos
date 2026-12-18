"""MindGlitch batch 23 (2026-12-18 run, for Dec 20). 7-day data (views lag ~24 h):
triangles keep winning in any slot (3 PM 640/10c and 326/6c, 9 AM 588/7c), 11 AM missing number
272/5c, 7 PM rectangles 160-231 (4x4 9c), squares 3x8 146/3c, 5 PM find-char/spot-diff/missing 82-141,
9 PM letters 35-142 and hidden word 0-53 (both dropped). So Dec 20 runs triangles at 9 AM AND 3 PM.
NEW format for the weak 5 PM slot: count the squares in a CROSS-shaped grid (a 5x5 grid with the
four corners cut off). Squares are proven; the cut corners make the usual n*m shortcut fail.
Dec 20: triangles 7 rays x 5 bars (105) 9 AM, missing number 1-72 11 AM, triangles 5 rays x 8 bars (80)
3 PM, cross squares (computed) 5 PM, rectangles 2x10 (165) 7 PM."""
import os, sys
from PIL import ImageDraw
import mg
from batch22 import *
from batch22 import _w, _min30, _speed, _recta, theme, _END


# ---------------- NEW: count the squares in an irregular (cross) grid ----------------
CROSS = [".XXX.",
         "XXXXX",
         "XXXXX",
         "XXXXX",
         ".XXX."]


def squares_in_mask(mask):
    R, C = len(mask), len(mask[0]); ok = lambda r, c: mask[r][c] == "X"
    plan = []
    for k in range(1, min(R, C) + 1):
        sq = [(r, c) for r in range(R - k + 1) for c in range(C - k + 1)
              if all(ok(r + i, c + j) for i in range(k) for j in range(k))]
        if sq: plan.append((k, sq))
    return plan


def v_squares_mask(mask=CROSS, name="mg_cross_squares", c=180, T=10):
    R, C = len(mask), len(mask[0]); S_w, S_h = C * c, R * c
    G0 = ((W - S_w) // 2, 520 + (840 - S_h) // 2)
    plan = [(k, sq, 3.0 if len(sq) > 4 else 2.0) for k, sq in squares_in_mask(mask)]
    total = sum(len(p[1]) for p in plan); trap = plan[0][1].__len__()

    def grid(img):
        d = ImageDraw.Draw(img)
        for r in range(R):
            for q in range(C):
                if mask[r][q] == "X":
                    x0, y0 = G0[0] + q * c, G0[1] + r * c
                    d.rectangle([x0, y0, x0 + c, y0 + c], outline=WHITE, width=10)

    def hl(img, k, rc):
        r, q = rc; x0 = G0[0] + q * c; y0 = G0[1] + r * c
        return overlay(img, lambda d: d.rectangle([x0, y0, x0 + k * c, y0 + k * c],
                                                  fill=(0, 240, 255, 90), outline=ACC2 + (255,), width=16))
    Q = "How many SQUARES do you see?"
    def hook(img, lt, t):
        text(img, Q, 260, 84, hl={"SQUARES"}); grid(img); pill(img, f"It's NOT {trap}", 1420)
    def think(img, lt, t):
        text(img, Q, 260, 84, hl={"SQUARES"}); grid(img)
        text(img, "Comment your answer before the reveal", 1400, 54, weight="ExtraBold")
        countdown(img, T - lt, T, cy=1640, r=85)
    def sus(img, lt, t):
        grid(img); text(img, f"Most people say {trap}...", 300, 84); text(img, rev_in(lt), 1450, 80, fill=YEL)
    def reveal(img, lt, t):
        grid(img); tt = lt; parts = []
        for k, sq, dd in plan:
            n = len(sq)
            if tt < dd:
                i = min(n - 1, int(tt / dd * n)); img = hl(img, k, sq[i]); grid(img)
                text(img, f"{k}x{k} squares: {i + 1}", 290, 84, fill=YEL)
                break
            tt -= dd; parts.append(str(n))
        if parts: text(img, " + ".join(parts), 1450, 90)
        return img
    def final(img, lt, t):
        grid(img); text(img, " + ".join(str(len(p[1])) for p in plan), 300, 84)
        s = 1 + 0.15 * max(0, 1 - lt * 3)
        text(img, f"= {total} SQUARES", 1420, int(110 * s), fill=YEL)
        if lt > 1.5: text(img, "Did you get it? Follow for a harder one", 1600, 52, weight="ExtraBold")
    t1 = 2.5; Rv = t1 + T + 2.5; rt = sum(p[2] for p in plan)
    sc = [(0, t1, hook), (t1, t1 + T, think), (t1 + T, Rv, sus), (Rv, Rv + rt, reveal), (Rv + rt, Rv + rt + 7, final)]
    dur = Rv + rt + 7
    ev = [(0, "boom"), (t1, "whoosh")] + ticks(t1, T) + [(t1 + T, "riser"), (Rv, "whoosh")]
    tt = Rv
    for k, sq, dd in plan:
        ev += [(tt + i * dd / len(sq), "pop") for i in range(len(sq))]; tt += dd
    ev += [(Rv + rt, "ding")]
    return name, dur, timeline(sc, dur), ev, total


# (theme, style, builder): Dec 20 9 AM, 11 AM, 3, 5, 7 PM
ALL = [
    ("ember", "phonk", lambda: _speed(v_triangles_rays(7, 5, trap=35, name="mg126_count_triangles_22"),
                                      15, 15 + 105 * 0.45, 0.28)),
    ("violet", "lofi", lambda: _min30(_recta(v_missingnum([("missing", 72)], seed=991,
                                                          name="mg127_missing_number_6"), _END))),
    ("ember", "trap", lambda: _speed(v_triangles_rays(5, 8, trap=40, name="mg128_count_triangles_23"),
                                     15, 15 + 80 * 0.45, 0.38)),
    ("ocean", "hyperpop", lambda: _min30(v_squares_mask(CROSS, name="mg129_cross_squares"))),
    ("slate", "house", lambda: _speed(v_rectangles(2, 10, trap=20, name="mg130_count_rectangles_2x10", c=98),
                                      15, 15 + 165 * 0.5, 0.17)),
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
        print(render(name, dur, fn, ev, out, seed=240 + i, style=style), dur, info)
