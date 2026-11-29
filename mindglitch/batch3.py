"""MindGlitch batch 3: five new formats (color vision test, count the triangles,
trick questions, line/circle size illusions, spot the difference) plus fresh
sequence, memory and find-the-letter puzzles."""
import math, os, random, sys
from PIL import Image, ImageDraw
from batch1 import *


def overlay(img, draw_fn):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(ov))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def rev_in(lt):
    return f"Reveal in {max(1, 3 - int(lt / (2.5 / 3)))}"


# ---------------- color vision test ----------------
def v_colortest(name="mg13_color_test", seed=21, levels=None):
    rng = random.Random(seed)
    # (grid size, base colour, shade difference)
    levels = levels or [(4, (40, 150, 230), 34), (6, (230, 70, 120), 20), (8, (60, 200, 110), 12)]
    G0, S = 120, 840
    boards = []
    for n, base, diff in levels:
        pos = (rng.randrange(n), rng.randrange(n))
        odd = tuple(min(255, c + diff) for c in base)
        boards.append((n, base, odd, pos))

    def board(img, b, y0=560):
        n, base, odd, pos = b; c = S / n; gap = max(6, int(c * 0.08))
        d = ImageDraw.Draw(img)
        for r in range(n):
            for q in range(n):
                x = G0 + q * c; y = y0 + r * c
                d.rounded_rectangle([x + gap / 2, y + gap / 2, x + c - gap / 2, y + c - gap / 2],
                                    radius=int(c * 0.12), fill=odd if (r, q) == pos else base)
        return (G0 + pos[1] * c + c / 2, y0 + pos[0] * c + c / 2, c)

    def mk(i):
        b = boards[i]; lvl = f"LEVEL {i + 1}"
        def think(img, lt, t):
            text(img, "Find the ODD color", 250, 80, hl={"ODD"})
            text(img, lvl, 380, 60, fill=ACC, weight="ExtraBold")
            board(img, b); countdown(img, 6 - lt, 6, cy=1590, r=80)
        def rev(img, lt, t):
            text(img, f"Row {b[3][0] + 1}, column {b[3][1] + 1}", 250, 74, fill=YEL)
            cx, cy, c = board(img, b)
            r = c * 0.62 + 30 * (1 - ease(lt * 2))
            ImageDraw.Draw(img).ellipse([cx - r, cy - r, cx + r, cy + r], outline=YEL, width=12)
        return think, rev

    def hook(img, lt, t):
        text(img, "Only 1% see all 3", 250, 84, hl={"1%"})
        board(img, boards[0]); pill(img, "Color vision test", 1500)

    sc = [(0, 2.5, hook)]; ev = [(0, "boom")]; t0 = 2.5
    for i in range(3):
        th, rv = mk(i)
        sc += [(t0, t0 + 6, th), (t0 + 6, t0 + 8.5, rv)]
        ev += [(t0, "whoosh")] + ticks(t0, 6) + [(t0 + 6, "ding")]
        t0 += 8.5

    def cta(img, lt, t):
        text(img, "How many did you get?", 700, 90)
        text(img, "Comment 1, 2 or 3", 950, 90, fill=YEL)
        text(img, "3/3 = eagle eyes. Follow for more tests", 1220, 52, weight="ExtraBold")
    sc.append((t0, t0 + 5, cta)); ev.append((t0, "whoosh"))
    dur = t0 + 5
    return name, dur, timeline(sc, dur), ev


# ---------------- count the triangles ----------------
def v_triangles(name="mg14_count_triangles"):
    A = (540, 470); BL, BR = (120, 1290), (960, 1290)
    MIDY = 880
    base_pts = [BL[0] + (BR[0] - BL[0]) * k / 4 for k in range(5)]   # 5 rays from apex

    def ray_x(xb, y):  # x of the ray from apex to (xb, base) at height y
        return A[0] + (xb - A[0]) * (y - A[1]) / (BL[1] - A[1])

    def fig(img):
        d = ImageDraw.Draw(img)
        for xb in base_pts: d.line([A, (xb, BL[1])], fill=WHITE, width=9)
        d.line([BL, BR], fill=WHITE, width=9)
        d.line([(ray_x(BL[0], MIDY), MIDY), (ray_x(BR[0], MIDY), MIDY)], fill=WHITE, width=9)

    # every triangle = 2 of the 5 rays + one horizontal line (mid or base): 2 x C(5,2) = 20
    tris = []
    for y in (MIDY, BL[1]):
        for i in range(5):
            for j in range(i + 1, 5):
                tris.append([A, (ray_x(base_pts[i], y), y), (ray_x(base_pts[j], y), y)])
    assert len(tris) == 20

    def hook(img, lt, t):
        text(img, "How many TRIANGLES?", 230, 88, hl={"TRIANGLES?"}); fig(img)
        pill(img, "Most people say 8", 1450)
    def think(img, lt, t):
        text(img, "How many TRIANGLES?", 230, 88, hl={"TRIANGLES?"}); fig(img)
        text(img, "Comment your answer first", 1400, 54, weight="ExtraBold")
        countdown(img, 10 - lt, 10, cy=1640, r=85)
    def sus(img, lt, t):
        fig(img); text(img, "It's NOT 8...", 250, 88, hl={"NOT"})
        text(img, rev_in(lt), 1450, 80, fill=YEL)
    STEP = 0.4
    def rev(img, lt, t):
        k = min(19, int(lt / STEP))
        img = overlay(img, lambda d: d.polygon(tris[k], fill=(0, 240, 255, 110), outline=ACC2 + (255,), width=10))
        fig(img)
        top = min(k + 1, 10); bot = max(0, k + 1 - 10)
        text(img, "Top half: " + str(top) + ("" if k < 10 else f"   Full height: {bot}"), 260, 64, fill=YEL)
        text(img, f"{k + 1}", 1430, 140, fill=WHITE)
        return img
    def final(img, lt, t):
        fig(img)
        text(img, "10 + 10", 260, 90)
        s = 1 + 0.15 * max(0, 1 - lt * 3)
        text(img, "= 20 TRIANGLES", 1400, int(108 * s), fill=YEL)
        if lt > 1.5: text(img, "Did you get 20? Follow for a harder one", 1580, 50, weight="ExtraBold")
    R = 15; rt = 20 * STEP
    sc = [(0, 2.5, hook), (2.5, 12.5, think), (12.5, R, sus), (R, R + rt, rev), (R + rt, R + rt + 7, final)]
    dur = R + rt + 7
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 10) + [(12.5, "riser"), (R, "whoosh")] + \
         [(R + i * STEP, "pop") for i in range(20)] + [(R + rt, "ding")]
    return name, dur, timeline(sc, dur), ev


# ---------------- trick questions ----------------
def v_trick(qs, name="mg15_trick_questions"):
    def mk(i, q, ans, why):
        def think(img, lt, t):
            text(img, f"QUESTION {i + 1}", 330, 64, fill=ACC, weight="ExtraBold")
            text(img, q, 520, 80, hl={"ALL", "BUT", "SECOND", "28"})
            countdown(img, 7 - lt, 7, cy=1500, r=85)
        def rev(img, lt, t):
            text(img, f"QUESTION {i + 1}", 330, 64, fill=ACC, weight="ExtraBold")
            text(img, q, 520, 64, fill=(190, 190, 215), stroke=4)
            s = 1 + 0.15 * max(0, 1 - lt * 3)
            text(img, ans, 1150, int(104 * s), fill=YEL)
            text(img, why, 1420, 52, weight="ExtraBold")
        return think, rev
    def hook(img, lt, t):
        text(img, "3 TRICK questions", 640, 110, hl={"TRICK"})
        text(img, "Only 2% get all 3 right", 900, 76, fill=ACC)
        pill(img, "Answer before the reveal", 1200)
    sc = [(0, 2.5, hook)]; ev = [(0, "boom")]; t0 = 2.5
    for i, (q, a, w) in enumerate(qs):
        th, rv = mk(i, q, a, w)
        sc += [(t0, t0 + 7, th), (t0 + 7, t0 + 11, rv)]
        ev += [(t0, "whoosh")] + ticks(t0, 7) + [(t0 + 7, "ding")]
        t0 += 11
    def cta(img, lt, t):
        text(img, "How many did you get?", 700, 90)
        text(img, "Be honest: comment 0-3", 950, 84, fill=YEL)
        text(img, "Tag a friend who'd fall for #1", 1220, 54, weight="ExtraBold")
    sc.append((t0, t0 + 5, cta)); ev.append((t0, "whoosh"))
    dur = t0 + 5
    return name, dur, timeline(sc, dur), ev


# ---------------- size illusions: Muller-Lyer + Ebbinghaus ----------------
def v_sizeillusion(name="mg16_which_is_longer"):
    L = 560; X0 = (W - L) // 2; Y1, Y2 = 760, 1160
    def lines(img, fins=1.0, guides=0.0):
        d = ImageDraw.Draw(img)
        d.line([(X0, Y1), (X0 + L, Y1)], fill=WHITE, width=14)
        d.line([(X0, Y2), (X0 + L, Y2)], fill=WHITE, width=14)
        if fins > 0:
            f = 110; col = tuple(int(c * fins + 18 * (1 - fins)) for c in WHITE)
            for x, s in ((X0, -1), (X0 + L, 1)):
                # top line: fins point outward (looks longer); bottom: inward (looks shorter)
                d.line([(x, Y1), (x + s * f * .7, Y1 - f * .7)], fill=col, width=12)
                d.line([(x, Y1), (x + s * f * .7, Y1 + f * .7)], fill=col, width=12)
                d.line([(x, Y2), (x - s * f * .7, Y2 - f * .7)], fill=col, width=12)
                d.line([(x, Y2), (x - s * f * .7, Y2 + f * .7)], fill=col, width=12)
        if guides > 0:
            for x in (X0, X0 + L):
                d.line([(x, Y1 - 160), (x, Y1 - 160 + (Y2 - Y1 + 320) * guides)], fill=ACC2, width=6)
    R0 = 70; C1, C2 = (330, 1000), (800, 1000)
    def circles(img, ring=1.0):
        d = ImageDraw.Draw(img); orange = (255, 140, 0)
        if ring > 0:
            g = tuple(int(c * ring + 18 * (1 - ring)) for c in (120, 140, 255))
            for k in range(6):  # big ring around the left circle
                a = 2 * math.pi * k / 6; x = C1[0] + 200 * math.cos(a); y = C1[1] + 200 * math.sin(a)
                d.ellipse([x - 105, y - 105, x + 105, y + 105], fill=g)
            for k in range(8):  # small ring around the right circle
                a = 2 * math.pi * k / 8; x = C2[0] + 115 * math.cos(a); y = C2[1] + 115 * math.sin(a)
                d.ellipse([x - 30, y - 30, x + 30, y + 30], fill=g)
        for c in (C1, C2): d.ellipse([c[0] - R0, c[1] - R0, c[0] + R0, c[1] + R0], fill=orange)

    def hook(img, lt, t):
        text(img, "Which line is LONGER?", 260, 84, hl={"LONGER?"}); lines(img)
        pill(img, "Your brain will lie", 1450)
    def think1(img, lt, t):
        text(img, "Comment TOP or BOTTOM", 260, 78, hl={"TOP", "BOTTOM"}); lines(img)
        countdown(img, 7 - lt, 7, cy=1580, r=85)
    def rev1(img, lt, t):
        f = 1 - ease(max(0, lt - 0.5) / 1.5); g = ease(max(0, lt - 2.2) / 1.2)
        lines(img, fins=f, guides=g)
        text(img, "Remove the arrows..." if lt < 2.2 else "They're EXACTLY the same!", 260, 76, hl={"EXACTLY"})
    def l2(img, lt, t):
        text(img, "LEVEL 2", 760, 140, fill=ACC2); text(img, "HARDER", 940, 120, fill=YEL)
    def think2(img, lt, t):
        text(img, "Which ORANGE circle is bigger?", 260, 76, hl={"ORANGE"}); circles(img)
        text(img, "Comment LEFT or RIGHT", 1380, 62, fill=YEL)
        countdown(img, 7 - lt, 7, cy=1620, r=80)
    def rev2(img, lt, t):
        circles(img, ring=1 - ease(max(0, lt - 0.5) / 1.5))
        text(img, "Same size. Every time.", 260, 80, fill=YEL)
        if lt > 2.3: text(img, "Big neighbours make things look smaller", 1380, 52, weight="ExtraBold")
    def cta(img, lt, t):
        text(img, "Did your brain fall for it?", 700, 88)
        text(img, "Comment FOOLED or NOT FOOLED", 960, 64, fill=YEL)
        text(img, "Follow for more illusions", 1220, 56, weight="ExtraBold")
    sc = [(0, 2.5, hook), (2.5, 9.5, think1), (9.5, 15, rev1), (15, 16.5, l2),
          (16.5, 23.5, think2), (23.5, 29, rev2), (29, 33, cta)]
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 7) + [(9.5, "riser"), (12, "ding"), (15, "boom")] + \
         ticks(16.5, 7) + [(23.5, "riser"), (25.5, "ding"), (29, "whoosh")]
    return name, 33, timeline(sc, 33), ev


# ---------------- spot the difference ----------------
def v_spotdiff(name="mg17_spot_difference"):
    PW, PH = 900, 640; PX = 90; PY = (300, 1000)

    def scene(d, ox, oy, alt):
        d.rectangle([ox, oy, ox + PW, oy + PH], fill=(120, 200, 255))           # sky
        d.rectangle([ox, oy + 470, ox + PW, oy + PH], fill=(70, 170, 70))       # grass
        sun = (255, 210, 0)
        d.ellipse([ox + 690, oy + 50, ox + 830, oy + 190], fill=sun)
        # house
        d.rectangle([ox + 120, oy + 300, ox + 420, oy + 520], fill=(230, 90, 70))
        d.polygon([(ox + 95, oy + 300), (ox + 270, oy + 170), (ox + 445, oy + 300)], fill=(120, 60, 50))
        d.rectangle([ox + 240, oy + 400, ox + 310, oy + 520], fill=(90, 50, 30))  # door
        d.rectangle([ox + 150, oy + 340, ox + 210, oy + 395], fill=(250, 250, 200))  # window L
        if not alt["window"]:
            d.rectangle([ox + 335, oy + 340, ox + 395, oy + 395], fill=(250, 250, 200))  # window R (missing in B)
        # tree
        d.rectangle([ox + 590, oy + 360, ox + 630, oy + 520], fill=(110, 70, 40))
        d.ellipse([ox + 520, oy + 240, ox + 700, oy + 400], fill=(30, 130, 50))
        apple = (60, 110, 255) if alt["apple"] else (230, 30, 40)                 # apple turns blue in B
        d.ellipse([ox + 640, oy + 290, ox + 670, oy + 320], fill=apple)
        # cloud (moves in B)
        cx = ox + (360 if alt["cloud"] else 200)
        for dx, r in ((0, 40), (45, 52), (95, 40)):
            d.ellipse([cx + dx - r, oy + 90 - r, cx + dx + r, oy + 90 + r], fill=WHITE)
        # flowers
        for fx in (480, 760, 840):
            d.ellipse([ox + fx - 16, oy + 560 - 16, ox + fx + 16, oy + 560 + 16], fill=(255, 120, 200))

    A = {"window": False, "apple": False, "cloud": False}
    B = {"window": True, "apple": True, "cloud": True}
    # difference locations relative to panel origin (x, y, radius)
    diffs = [((365, 367, 70), "Missing window"), ((655, 305, 55), "Blue apple"), ((247, 90, 100), "Cloud moved")]

    def panels(img):
        d = ImageDraw.Draw(img)
        scene(d, PX, PY[0], A); scene(d, PX, PY[1], B)
        for y in PY: d.rectangle([PX, y, PX + PW, y + PH], outline=WHITE, width=6)

    def hook(img, lt, t):
        panels(img); text(img, "Find 3 DIFFERENCES", 170, 84, hl={"DIFFERENCES"})
    def think(img, lt, t):
        panels(img); text(img, "Find 3 DIFFERENCES", 170, 84, hl={"DIFFERENCES"})
        countdown(img, 15 - lt, 15, cy=1790, r=70)
    def sus(img, lt, t):
        panels(img); text(img, "How many did you find?", 170, 76, fill=YEL)
        text(img, rev_in(lt), 1720, 70)
    def rev(img, lt, t):
        panels(img); k = min(3, int(lt / 2.2) + 1); d = ImageDraw.Draw(img)
        for (x, y, r), _ in diffs[:k]:
            for j, oy in enumerate(PY):
                if j == 1 and r == 100: x = 407  # cloud sits further right in panel B
                d.ellipse([PX + x - r, oy + y - r, PX + x + r, oy + y + r], outline=YEL, width=10)
        text(img, f"{k}. {diffs[k - 1][1]}", 170, 76, fill=YEL)
    def cta(img, lt, t):
        text(img, "How many did you spot?", 700, 90)
        text(img, "Comment 0, 1, 2 or 3", 950, 86, fill=YEL)
        text(img, "Follow for a harder one tomorrow", 1220, 54, weight="ExtraBold")
    sc = [(0, 2.5, hook), (2.5, 17.5, think), (17.5, 20, sus), (20, 26.6, rev), (26.6, 31, cta)]
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 15) + [(17.5, "riser")] + \
         [(20 + i * 2.2, "ding") for i in range(3)] + [(26.6, "whoosh")]
    return name, 31, timeline(sc, 31), ev


ALL = [
    lambda: v_colortest(),
    lambda: v_triangles(),
    lambda: v_trick([
        ("A farmer has 17 sheep. All BUT 9 run away. How many are left?", "9", "\"All but 9\" means 9 stay"),
        ("Some months have 31 days. How many have 28 days?", "ALL 12", "Every month has at least 28"),
        ("You pass the person in SECOND place in a race. What place are you in now?", "SECOND", "You took their spot, not first"),
    ]),
    lambda: v_sizeillusion(),
    lambda: v_sequence(
        L1=("Only 1 in 20 can solve this", "3, 6, 11, 18, 27, ?", ["+3", "+5", "+7", "+9", "+11"], 38, "Hint: odd gaps", "Add the next odd number"),
        L2=("", "4, 9, 16, 25, ?", ["2 x 2 = 4", "3 x 3 = 9", "4 x 4 = 16", "5 x 5 = 25", "6 x 6 = 36"], 36, "Hint: multiply...", "Square numbers"),
        name="mg18_number_sequence_3"),
    lambda: v_spotdiff(),
    lambda: v_memory(
        items=[("diamond", "GREEN", None), ("circle", "RED", "5"), ("triangle", "BLUE", None),
               ("star", "YELLOW", None), ("square", "ORANGE", "2"), ("triangle", "PURPLE", None)],
        qs=[("What color was the STAR?", ["Orange", "Yellow", "Green", "Red"], 1),
            ("What number was in the SQUARE?", ["5", "7", "2", "3"], 2),
            ("How many TRIANGLES were there?", ["1", "2", "3", "0"], 1),
            ("Which shape was GREEN?", ["Circle", "Star", "Diamond", "Square"], 2)],
        name="mg19_memory_test_3"),
    lambda: v_findletter(a=("M", "N"), b=("P", "R"), seed=23, name="mg20_find_letter_mn"),
]

if __name__ == "__main__":
    out = sys.argv[1]; which = [int(x) for x in sys.argv[2:]] or range(len(ALL))
    for i in which:
        name, dur, fn, ev = ALL[i]()
        if os.environ.get("PREVIEW"):
            for tt in [float(x) for x in os.environ["PREVIEW"].split(",")]:
                if tt < dur: fn(tt).save(f"{out}/{name}_{tt:05.1f}.png")
            print(name, dur); continue
        print(render(name, dur, fn, ev, out, seed=20 + i), dur)
