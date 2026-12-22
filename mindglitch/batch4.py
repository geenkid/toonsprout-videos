"""MindGlitch batch 4 (2026-11-29 run). Weighted toward what worked on the first day
(count-the-squares: 903 views, 13 comments; find-the-letter: 287 views). New format:
odd emoji out (Noto Color Emoji, SIL OFL). Fresh puzzles for squares (3x4 grid),
triangles (4 rays x 3 bars), sequences, trick questions, afterimage and colour test."""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFont
from batch3 import *

EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


# ---------------- count the squares on an R x C grid ----------------
def v_squares_rect(R=3, C=4, name="mg21_count_squares_3x4", trap=None, c=200):
    S_w, S_h = C * c, R * c
    G0 = ((W - S_w) // 2, 520 + (840 - S_h) // 2)
    plan = []
    for k in range(1, min(R, C) + 1):
        n = (R - k + 1) * (C - k + 1)
        plan.append((k, n, 3.0 if n > 4 else 2.0))
    total = sum(p[1] for p in plan)
    trap = trap or R * C

    def grid(img):
        d = ImageDraw.Draw(img)
        for i in range(C + 1):
            d.line([G0[0] + i * c, G0[1], G0[0] + i * c, G0[1] + S_h], fill=WHITE, width=10)
        for i in range(R + 1):
            d.line([G0[0], G0[1] + i * c, G0[0] + S_w, G0[1] + i * c], fill=WHITE, width=10)

    def hl(img, k, idx):
        cols = C - k + 1; r, q = divmod(idx, cols)
        x0 = G0[0] + q * c; y0 = G0[1] + r * c
        return overlay(img, lambda d: d.rectangle([x0, y0, x0 + k * c, y0 + k * c],
                                                  fill=(0, 240, 255, 90), outline=ACC2 + (255,), width=16))

    def hook(img, lt, t):
        text(img, "How many SQUARES do you see?", 260, 84, hl={"SQUARES"}); grid(img)
        pill(img, f"It's NOT {trap}", 1420)
    def think(img, lt, t):
        text(img, "How many SQUARES do you see?", 260, 84, hl={"SQUARES"}); grid(img)
        text(img, "Comment your answer before the reveal", 1400, 54, weight="ExtraBold")
        countdown(img, 10 - lt, 10, cy=1640, r=85)
    def sus(img, lt, t):
        grid(img); text(img, f"Most people say {trap}...", 300, 84)
        text(img, rev_in(lt), 1450, 80, fill=YEL)
    def reveal(img, lt, t):
        grid(img); tt = lt; parts = []
        for k, n, dd in plan:
            if tt < dd:
                i = min(n - 1, int(tt / dd * n)); img = hl(img, k, i); grid(img)
                text(img, f"{k}x{k} squares: {i + 1}", 290, 84, fill=YEL)
                break
            tt -= dd; parts.append(str(n))
        if parts: text(img, " + ".join(parts), 1450, 90)
        return img
    def final(img, lt, t):
        grid(img)
        text(img, " + ".join(str(p[1]) for p in plan), 300, 84)
        s = 1 + 0.15 * max(0, 1 - lt * 3)
        text(img, f"= {total} SQUARES", 1420, int(110 * s), fill=YEL)
        if lt > 1.5: text(img, "Did you get it? Follow for a harder one", 1600, 52, weight="ExtraBold")
    Rv = 15; rt = sum(p[2] for p in plan)
    sc = [(0, 2.5, hook), (2.5, 12.5, think), (12.5, Rv, sus), (Rv, Rv + rt, reveal), (Rv + rt, Rv + rt + 7, final)]
    dur = Rv + rt + 7
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 10) + [(12.5, "riser"), (Rv, "whoosh")]
    tt = Rv
    for k, n, dd in plan:
        ev += [(tt + i * dd / n, "pop") for i in range(n)]; tt += dd
    ev += [(Rv + rt, "ding")]
    return name, dur, timeline(sc, dur), ev, total


# ---------------- count the triangles: rays from apex x horizontal bars ----------------
def v_triangles_rays(rays=4, bars=3, trap=6, name="mg22_count_triangles_2"):
    A = (540, 470); BL, BR = (120, 1290), (960, 1290)
    base_pts = [BL[0] + (BR[0] - BL[0]) * k / (rays - 1) for k in range(rays)]
    ys = [A[1] + (BL[1] - A[1]) * (j + 1) / bars for j in range(bars)]   # last one is the base

    def ray_x(xb, y):
        return A[0] + (xb - A[0]) * (y - A[1]) / (BL[1] - A[1])

    def fig(img):
        d = ImageDraw.Draw(img)
        for xb in base_pts: d.line([A, (xb, BL[1])], fill=WHITE, width=9)
        for y in ys: d.line([(ray_x(BL[0], y), y), (ray_x(BR[0], y), y)], fill=WHITE, width=9)

    tris = []
    for y in ys:
        for i in range(rays):
            for j in range(i + 1, rays):
                tris.append([A, (ray_x(base_pts[i], y), y), (ray_x(base_pts[j], y), y)])
    per = rays * (rays - 1) // 2; total = len(tris)
    assert total == per * bars

    def hook(img, lt, t):
        text(img, "How many TRIANGLES?", 230, 88, hl={"TRIANGLES?"}); fig(img)
        pill(img, f"Most people say {trap}", 1450)
    def think(img, lt, t):
        text(img, "How many TRIANGLES?", 230, 88, hl={"TRIANGLES?"}); fig(img)
        text(img, "Comment your answer first", 1400, 54, weight="ExtraBold")
        countdown(img, 10 - lt, 10, cy=1640, r=85)
    def sus(img, lt, t):
        fig(img); text(img, f"It's NOT {trap}...", 250, 88, hl={"NOT"})
        text(img, rev_in(lt), 1450, 80, fill=YEL)
    STEP = 0.45
    def rev(img, lt, t):
        k = min(total - 1, int(lt / STEP))
        img = overlay(img, lambda d: d.polygon(tris[k], fill=(0, 240, 255, 110), outline=ACC2 + (255,), width=10))
        fig(img)
        band = k // per
        counts = [str(min(per, max(0, k + 1 - b * per))) for b in range(band + 1)]
        text(img, f"Down to line {band + 1}: {counts[-1]}", 260, 70, fill=YEL)
        text(img, f"{k + 1}", 1430, 140, fill=WHITE)
        return img
    def final(img, lt, t):
        fig(img)
        text(img, " + ".join([str(per)] * bars) if bars < 10 else f"{per} per line x {bars} lines", 260, 90 if bars < 10 else 76)
        s = 1 + 0.15 * max(0, 1 - lt * 3)
        text(img, f"= {total} TRIANGLES", 1400, int((108 if total < 100 else 88) * s), fill=YEL)
        if lt > 1.5: text(img, f"Got {total}? Follow for a harder one", 1580, 50, weight="ExtraBold")
    Rv = 15; rt = total * STEP
    sc = [(0, 2.5, hook), (2.5, 12.5, think), (12.5, Rv, sus), (Rv, Rv + rt, rev), (Rv + rt, Rv + rt + 7, final)]
    dur = Rv + rt + 7
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 10) + [(12.5, "riser"), (Rv, "whoosh")] + \
         [(Rv + i * STEP, "pop") for i in range(total)] + [(Rv + rt, "ding")]
    return name, dur, timeline(sc, dur), ev, total


# ---------------- NEW: odd emoji out ----------------
_EF = None
def emoji_img(ch, size):
    global _EF
    if _EF is None: _EF = ImageFont.truetype(EMOJI_FONT, 109)
    im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=_EF, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

def v_oddemoji(levels, seed=41, name="mg23_odd_emoji"):
    """levels: list of (base, odd, cols, rows). Odd one placed in the lower 2/3 of the grid."""
    rng = random.Random(seed)
    boards = []
    for base, odd, cols, rows in levels:
        cell = 900 // cols; size = int(cell * 0.82)
        pos = (rng.randrange(rows // 3, rows), rng.randrange(cols))
        x0 = (W - cols * cell) // 2; y0 = 430
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        eb, eo = emoji_img(base, size), emoji_img(odd, size)
        for r in range(rows):
            for q in range(cols):
                e = eo if (r, q) == pos else eb
                layer.paste(e, (x0 + q * cell + (cell - e.width) // 2, y0 + r * cell + (cell - e.height) // 2), e)
        center = (x0 + pos[1] * cell + cell / 2, y0 + pos[0] * cell + cell / 2)
        boards.append((layer, center, pos, cell))

    def put(img, L): img.paste(L, (0, 0), L)
    def mk(i):
        L, C, P, cell = boards[i]; title = "Find the ODD one" if i == 0 else "Now find this one"
        def think(img, lt, t):
            put(img, L); text(img, title, 220, 84, hl={"ODD"})
            text(img, f"LEVEL {i + 1}", 330, 54, fill=ACC, weight="ExtraBold")
            countdown(img, 10 - lt, 10, cy=1680, r=80)
        def sus(img, lt, t):
            put(img, L); text(img, "Found it? Comment the row", 220, 70, fill=YEL)
            text(img, rev_in(lt), 1650, 80)
        def rev(img, lt, t):
            put(img, L)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 150)); d = ImageDraw.Draw(ov)
            r = cell * 0.62 + 30 * (1 - ease(lt * 2))
            d.ellipse([C[0] - r, C[1] - r, C[0] + r, C[1] + r], fill=(0, 0, 0, 0), outline=YEL + (255,), width=14)
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            e = emoji_img(levels[i][1], int(cell * 0.82))
            img.paste(e, (int(C[0] - e.width / 2), int(C[1] - e.height / 2)), e)
            text(img, f"Row {P[0] + 1}, column {P[1] + 1}", 220, 76, fill=YEL)
            return img
        return think, sus, rev

    def hook(img, lt, t):
        put(img, boards[0][0]); text(img, "Find the ODD one", 220, 96, hl={"ODD"})
        pill(img, "Only 5% finish level 2", 1640)
    def lvl(img, lt, t):
        text(img, "LEVEL 2", 760, 140, fill=ACC2); text(img, "HARDER", 940, 120, fill=YEL)
    def cta(img, lt, t):
        text(img, "How many did you find?", 700, 90)
        text(img, "Comment 0, 1 or 2", 960, 90, fill=YEL)
        text(img, "Follow for daily brain games", 1250, 56, weight="ExtraBold")
    t1, s1, r1 = mk(0); t2, s2, r2 = mk(1)
    sc = [(0, 2, hook), (2, 12, t1), (12, 14.5, s1), (14.5, 18, r1), (18, 19.5, lvl),
          (19.5, 29.5, t2), (29.5, 32, s2), (32, 35.5, r2), (35.5, 40, cta)]
    ev = [(0, "boom"), (2, "whoosh")] + ticks(2, 10) + [(12, "riser"), (14.5, "ding"), (18, "boom")] + \
         ticks(19.5, 10) + [(29.5, "riser"), (32, "ding"), (35.5, "whoosh")]
    return name, 40, timeline(sc, 40), ev, [b[2] for b in boards]


# ---------------- afterimage: magenta smiley -> green ----------------
def v_afterimage_smiley(name="mg24_afterimage_smiley"):
    MAG = (255, 0, 255)
    def art(img):
        d = ImageDraw.Draw(img); d.rectangle([0, 300, W, 1760], fill=(235, 235, 235))
        cx, cy, r = W // 2, 1000, 380
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=MAG)
        for ex in (-140, 140):
            d.ellipse([cx + ex - 50, cy - 160, cx + ex + 50, cy - 40], fill=(235, 235, 235))
        d.arc([cx - 220, cy - 120, cx + 220, cy + 250], 20, 160, fill=(235, 235, 235), width=40)
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(0, 0, 0))
    def hook(img, lt, t):
        art(img); text(img, "Stare at the dot for 20 seconds", 200, 58, hl={"DOT"}, maxw=1000)
    msgs = [(0, "Keep staring at the dot..."), (7, "Don't look away"), (14, "Don't blink..."), (18, "Almost there")]
    def stare(img, lt, t):
        art(img); m = [s for a, s in msgs if lt >= a][-1]
        text(img, m, 200, 62); countdown(img, 20 - lt, 20, cy=1640, r=80)
    def blank(img, lt, t):
        d = ImageDraw.Draw(img); d.rectangle([0, 0, W, H], fill=(235, 235, 235))
        d.ellipse([W // 2 - 12, 1000 - 12, W // 2 + 12, 1000 + 12], fill=(0, 0, 0))
        text(img, "Keep looking at the dot", 170, 62, fill=(90, 90, 90), stroke=0)
    def cta(img, lt, t):
        text(img, "Did a GREEN face smile at you?", 680, 84, hl={"GREEN"})
        text(img, "Comment GREEN if it did", 950, 70, fill=YEL)
        text(img, "Your eyes got tired of pink and filled in the opposite color", 1150, 50, weight="ExtraBold")
    sc = [(0, 2.5, hook), (2.5, 22.5, stare), (22.5, 29.5, blank), (29.5, 35, cta)]
    ev = [(0, "boom")] + ticks(2.5, 20) + [(22.5, "ding"), (29.5, "whoosh")]
    return name, 35, timeline(sc, 35), ev


def _w(r):  # pad 4-tuples from batch1/3 helpers to the batch4 shape
    return r if len(r) == 5 else r + (None,)

ALL = [
    lambda: _w(v_findletter(a=("U", "V"), b=("C", "G"), seed=31, name="mg25_find_letter_uv")),
    lambda: v_oddemoji([("🙂", "🙃", 7, 9), ("😃", "😄", 8, 10)], seed=41),
    lambda: _w(v_sequence(
        L1=("Only 1 in 20 can solve this", "5, 10, 13, 26, 29, ?", ["x2", "+3", "x2", "+3", "x2"], 58, "Hint: two steps repeat", "Double it, then add 3"),
        L2=("", "2, 3, 5, 7, 11, ?", ["2 is prime", "3 is prime", "5 is prime", "7 is prime", "11 is prime", "next: 13"], 13, "Hint: they share a secret", "Prime numbers"),
        name="mg26_number_sequence_4")),
    lambda: _w(v_trick([
        ("How many animals of each kind did MOSES take on the ark?", "ZERO", "It was Noah, not Moses"),
        ("You have 6 apples and take away 4. How many do YOU have?", "4", "You took 4, so you have 4"),
        ("What weighs more: a pound of feathers or a pound of bricks?", "SAME", "A pound is a pound"),
    ], name="mg27_trick_questions_2")),
    lambda: v_squares_rect(3, 4, name="mg21_count_squares_3x4", trap=12),
    lambda: _w(v_afterimage_smiley()),
    lambda: v_triangles_rays(4, 3, trap=6, name="mg22_count_triangles_2"),
    lambda: _w(v_colortest(name="mg28_color_test_2", seed=57,
                           levels=[(5, (250, 160, 40), 30), (7, (120, 90, 230), 18), (9, (40, 190, 190), 11)])),
]

if __name__ == "__main__":
    out = sys.argv[1]; which = [int(x) for x in sys.argv[2:]] or range(len(ALL))
    for i in which:
        name, dur, fn, ev, info = ALL[i]()
        if os.environ.get("PREVIEW"):
            for tt in [float(x) for x in os.environ["PREVIEW"].split(",")]:
                if tt < dur: fn(tt).save(f"{out}/{name}_{tt:05.1f}.png")
            print(name, dur, info); continue
        print(render(name, dur, fn, ev, out, seed=40 + i), dur, info)
