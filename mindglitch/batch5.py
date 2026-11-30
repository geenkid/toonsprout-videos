"""MindGlitch batch 5 (2026-11-30 run, for Dec 2). Still weighted toward counting and
find-the-odd (best early performers). Two new formats: count the RECTANGLES and the
cafe wall illusion (are the lines straight or tilted?). Fresh squares (3x5), triangles
(5 rays x 2 bars), find-the-character, odd emoji, trick questions and colour test."""
import math, os, random, sys
from PIL import Image, ImageDraw
from batch4 import *
from batch4 import _w


# ---------------- NEW: count the rectangles on an R x C grid ----------------
def v_rectangles(R=2, C=3, trap=6, name="mg30_count_rectangles"):
    c = 260; S_w, S_h = C * c, R * c
    G0 = ((W - S_w) // 2, 560 + (760 - S_h) // 2)
    rects = []  # (h, w, r, q), ordered by size so the reveal builds up
    for h in range(1, R + 1):
        for w in range(1, C + 1):
            for r in range(R - h + 1):
                for q in range(C - w + 1):
                    rects.append((h, w, r, q))
    rects.sort(key=lambda x: (x[0] * x[1], x[0], x[1]))
    total = len(rects)
    assert total == (R * (R + 1) // 2) * (C * (C + 1) // 2)

    def grid(img):
        d = ImageDraw.Draw(img)
        for i in range(C + 1):
            d.line([G0[0] + i * c, G0[1], G0[0] + i * c, G0[1] + S_h], fill=WHITE, width=10)
        for i in range(R + 1):
            d.line([G0[0], G0[1] + i * c, G0[0] + S_w, G0[1] + i * c], fill=WHITE, width=10)

    def hl(img, k):
        h, w, r, q = rects[k]; x0 = G0[0] + q * c; y0 = G0[1] + r * c
        return overlay(img, lambda d: d.rectangle([x0, y0, x0 + w * c, y0 + h * c],
                                                  fill=(0, 240, 255, 90), outline=ACC2 + (255,), width=16))

    def hook(img, lt, t):
        text(img, "How many RECTANGLES?", 260, 86, hl={"RECTANGLES?"}); grid(img)
        pill(img, f"Most people say {trap}", 1420)
    def think(img, lt, t):
        text(img, "How many RECTANGLES?", 260, 86, hl={"RECTANGLES?"}); grid(img)
        text(img, "Squares count too! Comment first", 1400, 52, weight="ExtraBold")
        countdown(img, 10 - lt, 10, cy=1640, r=85)
    def sus(img, lt, t):
        grid(img); text(img, f"It's NOT {trap}...", 280, 88, hl={"NOT"})
        text(img, rev_in(lt), 1450, 80, fill=YEL)
    STEP = 0.5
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
        text(img, "Every square is a rectangle too", 280, 64)
        if lt > 1.5: text(img, f"Got {total}? Follow for a harder one", 1680, 50, weight="ExtraBold")
    Rv = 15; rt = total * STEP
    sc = [(0, 2.5, hook), (2.5, 12.5, think), (12.5, Rv, sus), (Rv, Rv + rt, rev), (Rv + rt, Rv + rt + 6, final)]
    dur = Rv + rt + 6
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 10) + [(12.5, "riser"), (Rv, "whoosh")] + \
         [(Rv + i * STEP, "pop") for i in range(total)] + [(Rv + rt, "ding")]
    return name, dur, timeline(sc, dur), ev, total


# ---------------- NEW: cafe wall illusion ----------------
def v_cafewall(name="mg34_cafe_wall"):
    T = 120; ROWS = 8; Y0 = 520; M = 6            # tile size, rows, top, mortar width
    pattern = [0, 0.3, 0.6, 0.3, 0, 0.3, 0.6, 0.3]  # row shifts (fraction of a tile)

    def wall(img, shift=1.0, rulers=0.0):
        d = ImageDraw.Draw(img)
        d.rectangle([0, Y0, W, Y0 + ROWS * (T + M)], fill=(128, 128, 128))
        for r in range(ROWS):
            y = Y0 + r * (T + M) + M / 2
            off = pattern[r] * T * shift
            x = -2 * T + off
            k = 0
            while x < W + T:
                if k % 2 == 0: d.rectangle([x, y, x + T - 1, y + T - 1], fill=(0, 0, 0))
                else: d.rectangle([x, y, x + T - 1, y + T - 1], fill=(255, 255, 255))
                x += T; k += 1
        if rulers > 0:
            for r in range(ROWS + 1):
                y = Y0 + r * (T + M) + M / 2 - M / 2
                d.line([(0, y), (W * rulers, y)], fill=ACC2, width=6)

    def hook(img, lt, t):
        wall(img); text(img, "Are the gray lines TILTED?", 240, 80, hl={"TILTED?"})
        pill(img, "Your eyes will say yes", 1640)
    def think(img, lt, t):
        wall(img); text(img, "STRAIGHT or TILTED?", 240, 84, hl={"STRAIGHT", "TILTED?"})
        text(img, "Comment before the reveal", 1560, 54, weight="ExtraBold")
        countdown(img, 8 - lt, 8, cy=1720, r=75)
    def rev1(img, lt, t):
        wall(img, rulers=ease(lt / 1.5))
        text(img, "Put a ruler on them..." if lt < 1.8 else "PERFECTLY straight!", 240, 84, hl={"PERFECTLY"})
    def rev2(img, lt, t):
        s = 1 - ease(max(0, lt - 0.6) / 2.0)
        wall(img, shift=s)
        text(img, "Line the tiles up..." if lt < 2.8 else "Still the same lines", 240, 84, fill=YEL)
    def why(img, lt, t):
        wall(img, shift=0 if lt < 0.6 else ease((lt - 0.6) / 1.2))
        text(img, "Shifted black & white tiles", 240, 66)
        text(img, "trick your brain into seeing slopes", 1580, 52, weight="ExtraBold")
    def cta(img, lt, t):
        text(img, "Did your eyes fall for it?", 700, 88)
        text(img, "Comment FOOLED or NOT FOOLED", 960, 64, fill=YEL)
        text(img, "Follow for more illusions", 1220, 56, weight="ExtraBold")
    sc = [(0, 2.5, hook), (2.5, 10.5, think), (10.5, 15, rev1), (15, 20, rev2), (20, 25, why), (25, 30, cta)]
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 8) + [(10.5, "riser"), (12.3, "ding"), (15, "whoosh"),
                                                          (17.8, "ding"), (20, "whoosh"), (25, "whoosh")]
    return name, 30, timeline(sc, 30), ev, None


ALL = [
    lambda: _w(v_findletter(a=("6", "9"), b=("S", "5"), seed=59, name="mg29_find_char_69")),
    lambda: v_rectangles(2, 3, trap=6, name="mg30_count_rectangles"),
    lambda: v_oddemoji([("😺", "😸", 7, 9), ("🕐", "🕑", 8, 10)], seed=61, name="mg31_odd_emoji_2"),
    lambda: _w(v_trick([
        ("A plane crashes on the US-Canada border. Where do they bury the SURVIVORS?", "NOWHERE", "You don't bury survivors"),
        ("How many times can you subtract 5 from 25?", "ONCE", "After that you're subtracting from 20"),
        ("A rooster lays an egg on a pointy roof. Which way does it roll?", "NEITHER", "Roosters don't lay eggs"),
    ], name="mg32_trick_questions_3")),
    lambda: v_squares_rect(3, 5, name="mg33_count_squares_3x5", trap=15),
    lambda: v_cafewall(),
    lambda: v_triangles_rays(5, 2, trap=10, name="mg35_count_triangles_3"),
    lambda: _w(v_colortest(name="mg36_color_test_3", seed=63,
                           levels=[(5, (230, 90, 60), 28), (7, (80, 170, 90), 17), (9, (200, 80, 200), 10)])),
]

if __name__ == "__main__":
    out = sys.argv[1]; which = [int(x) for x in sys.argv[2:]] or range(len(ALL))
    for i in which:
        name, dur, fn, ev, info = ALL[i]()
        if os.environ.get("PREVIEW"):
            for tt in [float(x) for x in os.environ["PREVIEW"].split(",")]:
                if tt < dur: fn(tt).save(f"{out}/{name}_{tt:05.1f}.png")
            print(name, dur, info); continue
        print(render(name, dur, fn, ev, out, seed=50 + i), dur, info)
