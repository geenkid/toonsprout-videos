"""MindGlitch batch 1: seven original brain-game videos."""
import math, random, sys
from PIL import Image, ImageDraw
from mg import *

def timeline(scenes, dur):
    """scenes: list of (start, end, fn(img, lt, t)). Glitch at each scene start."""
    def frame(t):
        img = bg()
        for s, e, fn in scenes:
            if s <= t < e:
                r = fn(img, t - s, t)
                if r is not None: img = r
                if t - s < 0.15 and s > 0: img = glitch(img, 1 - (t - s) / 0.15)
                break
        progress(img, t, dur)
        return img
    return frame

def ticks(start, n):  # one tick per second
    return [(start + i, "tock" if n - i <= 3 else "tick") for i in range(n)]

# ---------------- V5: count the squares ----------------
def v_squares(N=4, name="mg01_count_squares"):
    G0, S = (180, 560), 720; c = S // N
    plan = [(k, (N - k + 1) ** 2, {1: 3.0, 2: 4.0}.get(k, 3.0) if k < N else 2.0) for k in range(1, N + 1)]
    total = sum(p[1] for p in plan)
    def grid(img, alpha=255):
        d = ImageDraw.Draw(img)
        for i in range(N + 1):
            d.line([G0[0] + i * c, G0[1], G0[0] + i * c, G0[1] + S], fill=WHITE, width=10)
            d.line([G0[0], G0[1] + i * c, G0[0] + S, G0[1] + i * c], fill=WHITE, width=10)
    def hl(img, k, idx):
        cnt = N + 1 - k; r, q = divmod(idx, cnt)
        x0 = G0[0] + q * c; y0 = G0[1] + r * c
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rectangle([x0, y0, x0 + k * c, y0 + k * c], fill=(0, 240, 255, 90), outline=ACC2 + (255,), width=16)
        img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))
    def hook(img, lt, t):
        text(img, "How many SQUARES do you see?", 260, 84, hl={"SQUARES"}); grid(img)
        pill(img, "99% get this wrong", 1360)
    def think(img, lt, t):
        text(img, "How many SQUARES do you see?", 260, 84, hl={"SQUARES"}); grid(img)
        text(img, "Comment your answer before the reveal", 1330, 54, weight="ExtraBold")
        countdown(img, 10 - lt, 10)
    def sus(img, lt, t):
        grid(img)
        text(img, f"Most people say {N*N}...", 300, 84)
        n = 3 - int(lt / (2.5 / 3))
        text(img, f"Revealing in {max(1,n)}", 1400, 80, fill=YEL)
    def reveal(img, lt, t):
        grid(img); acc = 0; tt = lt; parts = []
        for k, n, d in plan:
            if tt < d:
                i = min(n - 1, int(tt / d * n)); hl(img, k, i)
                text(img, f"{k}x{k} squares: {i+1}", 290, 84, fill=YEL)
                break
            tt -= d; parts.append(str(n))
        if parts: text(img, " + ".join(parts), 1380, 90)
    def final(img, lt, t):
        grid(img)
        text(img, " + ".join(str(p[1]) for p in plan), 300, 84)
        s = 1 + 0.15 * max(0, 1 - lt * 3)
        text(img, f"= {total} SQUARES", 1340, int(110 * s), fill=YEL)
        if lt > 1.5: text(img, "Did you get it? Follow for a harder one", 1520, 52, weight="ExtraBold")
    R = 2.5 + 10 + 2.5
    rt = sum(p[2] for p in plan)
    scenes = [(0, 2.5, hook), (2.5, 12.5, think), (12.5, R, sus), (R, R + rt, reveal), (R + rt, R + rt + 6, final)]
    dur = R + rt + 6
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 10) + [(12.5, "riser"), (R, "whoosh")]
    tt = R
    for k, n, d in plan:
        ev += [(tt + i * d / n, "pop") for i in range(n)]; tt += d
    ev += [(R + rt, "ding")]
    return name, dur, timeline(scenes, dur), ev

# ---------------- V1: find the odd letter ----------------
def v_findletter(a=("O", "Q"), b=("B", "8"), seed=7, name="mg02_find_letter"):
    rng = random.Random(seed)
    def mk(cols, rows, cell, base, odd, y0):
        pos = (rng.randrange(rows // 2, rows), rng.randrange(cols))
        x0 = (W - cols * cell) // 2
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        f = font(int(cell * 0.78), "Bold")
        for r in range(rows):
            for q in range(cols):
                ch = odd if (r, q) == pos else base
                tw = d.textlength(ch, font=f)
                d.text((x0 + q * cell + (cell - tw) / 2, y0 + r * cell), ch, font=f, fill=WHITE)
        center = (x0 + pos[1] * cell + cell / 2, y0 + pos[0] * cell + cell * 0.48)
        return layer, center, pos
    L1, C1, P1 = mk(10, 13, 84, a[0], a[1], 410)
    L2, C2, P2 = mk(10, 13, 84, b[0], b[1], 410)
    def put(img, L): img.paste(L, (0, 0), L)
    def circ(img, C, lt):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 150)); d = ImageDraw.Draw(ov)
        r = 70 + 30 * (1 - ease(lt * 2))
        d.ellipse([C[0] - r, C[1] - r, C[0] + r, C[1] + r], outline=YEL + (255,), width=14)
        return ov
    def round_(L, C, P, title, sub, n):
        def hook(img, lt, t):
            put(img, L); text(img, title, 200, 96, hl={title.split()[-1]})
            pill(img, sub, 1600)
        def think(img, lt, t):
            put(img, L); text(img, title, 200, 86, hl={title.split()[-1]})
            countdown(img, 10 - lt, 10, cy=1660, r=85)
        def sus(img, lt, t):
            put(img, L); text(img, "Found it? Comment the row number", 200, 66)
            text(img, f"Reveal in {max(1, 3 - int(lt / (2.5/3)))}", 1600, 84, fill=YEL)
        def rev(img, lt, t):
            put(img, L); ov = circ(img, C, lt)
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            d = ImageDraw.Draw(img); f = font(int(84 * 0.78), "Bold"); ch = a[1] if L is L1 else b[1]
            d.text((C[0] - d.textlength(ch, font=f) / 2, C[1] - 84 * 0.48), ch, font=f, fill=YEL)
            text(img, f"Row {P[0]+1}, column {P[1]+1}", 220, 76, fill=YEL)
            return img
        return hook, think, sus, rev
    h1, t1, s1, r1 = round_(L1, C1, P1, f"Find the {a[1]}", "Only 10% find it in 10s", 1)
    h2, t2, s2, r2 = round_(L2, C2, P2, f"Now find the {b[1]}", "", 2)
    def lvl(img, lt, t):
        text(img, "ROUND 2", 760, 140, fill=ACC2); text(img, "HARDER", 940, 120, fill=YEL)
    def cta(img, lt, t):
        text(img, "How many did you find?", 700, 90)
        text(img, "Comment 0, 1 or 2", 960, 90, fill=YEL)
        text(img, "Follow for daily brain games", 1250, 56, weight="ExtraBold")
    sc = [(0, 2, h1), (2, 12, t1), (12, 14.5, s1), (14.5, 18, r1), (18, 19.5, lvl),
          (19.5, 29.5, t2), (29.5, 32, s2), (32, 35.5, r2), (35.5, 40, cta)]
    ev = [(0, "boom"), (2, "whoosh")] + ticks(2, 10) + [(12, "riser"), (14.5, "ding"), (18, "boom")] + \
         ticks(19.5, 10) + [(29.5, "riser"), (32, "ding"), (35.5, "whoosh")]
    return name, 40, timeline(sc, 40), ev

# ---------------- V7: same color illusion ----------------
def v_samecolor():
    top, bot = 330, 1720; GRAY = (128, 128, 128)
    import numpy as np
    yy = np.linspace(0, 1, bot - top)[:, None, None]
    grad = (np.array([10, 10, 14]) * (1 - yy) + np.array([245, 245, 245]) * yy).repeat(W, axis=1).astype(np.uint8)
    GRAD = Image.fromarray(grad)
    FLAT = Image.new("RGB", (W, bot - top), (40, 40, 50))
    sq = [(410, 520), (410, 1300)]; SZ = 260
    def scene(img, mix=0.0, bar=False):
        g = Image.blend(GRAD, FLAT, mix) if mix > 0 else GRAD
        img.paste(g, (0, top)); d = ImageDraw.Draw(img)
        for x, y in sq: d.rectangle([x, y, x + SZ, y + SZ], fill=GRAY)
        if bar: d.rectangle([W // 2 - 45, sq[0][1] + SZ, W // 2 + 45, sq[1][1]], fill=GRAY)
    def hook(img, lt, t):
        scene(img); text(img, "Which square is LIGHTER?", 190, 74, hl={"LIGHTER"})
    def think(img, lt, t):
        scene(img); text(img, "Comment TOP or BOTTOM", 190, 74, hl={"TOP", "BOTTOM"})
        countdown(img, 8 - lt, 8, cy=1000, r=85)
    def sus(img, lt, t):
        scene(img); text(img, "Now watch the background...", 190, 70)
    def flat(img, lt, t):
        scene(img, ease(lt / 1.5)); text(img, "They are the SAME color!", 190, 74, hl={"SAME"})
    def bar(img, lt, t):
        scene(img, 0, bar=lt > 0.5)
        text(img, "Connected: one solid gray", 190, 70, fill=YEL)
    def why(img, lt, t):
        scene(img, 0, bar=True)
        text(img, "Your brain judges color by what surrounds it", 190, 62)
    def cta(img, lt, t):
        text(img, "Did your eyes fool you?", 720, 92)
        text(img, "Comment FOOLED or NOT FOOLED", 960, 66, fill=YEL)
        text(img, "Follow for more illusions", 1250, 56, weight="ExtraBold")
    sc = [(0, 2.5, hook), (2.5, 10.5, think), (10.5, 13, sus), (13, 18, flat), (18, 23, bar), (23, 28, why), (28, 32, cta)]
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 8) + [(10.5, "riser"), (13.5, "ding"), (18.5, "pop"), (28, "whoosh")]
    return "mg03_same_color", 32, timeline(sc, 32), ev

# ---------------- V4: afterimage ----------------
def v_afterimage(kind="heart", name="mg04_afterimage"):
    def heart(d, cx, cy, s, fill):
        pts = []
        for i in range(200):
            a = 2 * math.pi * i / 200
            x = 16 * math.sin(a) ** 3
            y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
            pts.append((cx + x * s, cy - y * s))
        d.polygon(pts, fill=fill)
    def art(img):
        d = ImageDraw.Draw(img); d.rectangle([0, 300, W, 1760], fill=(235, 235, 235))
        if kind == "heart": heart(d, W // 2, 1010, 30, (0, 255, 255))
        else: shape(d, "star", W // 2, 1000, 430, (0, 0, 255))
        d.ellipse([W // 2 - 12, 1000 - 12, W // 2 + 12, 1000 + 12], fill=(0, 0, 0))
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
        cw, shp, src = ("RED", "heart", "cyan") if kind == "heart" else ("YELLOW", "star", "blue")
        text(img, f"Did you see a {cw} {shp}?", 700, 90, hl={cw})
        text(img, f"Comment {cw} if you did", 950, 70, fill=YEL)
        text(img, f"Your eyes got tired of {src} and filled in the opposite color", 1150, 50, weight="ExtraBold")
    sc = [(0, 2.5, hook), (2.5, 22.5, stare), (22.5, 29.5, blank), (29.5, 35, cta)]
    ev = [(0, "boom")] + ticks(2.5, 20) + [(22.5, "ding"), (29.5, "whoosh")]
    return name, 35, timeline(sc, 35), ev

# ---------------- V6: number sequences ----------------
def v_sequence(L1=None, L2=None, name="mg05_number_sequence"):
    def seq(img, s, y=800, size=92): text(img, s, y, size, maxw=1040)
    def lvl(title, s, gaps, ans, hint, rule):
        def hook(img, lt, t):
            text(img, title, 300, 84, hl={"20"}); seq(img, s)
        def think(img, lt, t):
            text(img, "What comes next?", 300, 84); seq(img, s)
            if lt > 5: pill(img, hint, 1150)
            countdown(img, 10 - lt, 10)
        def sus(img, lt, t):
            seq(img, s); text(img, "Comment your answer!", 300, 80, fill=YEL)
            text(img, f"Reveal in {max(1, 3 - int(lt / (2.5/3)))}", 1400, 80)
        def rev(img, lt, t):
            text(img, rule, 300, 80, fill=YEL)
            k = min(len(gaps), int(lt / 0.8) + 1)
            seq(img, s if lt < len(gaps) * 0.8 else s.replace("?", str(ans)))
            stack = len(gaps[0]) > 4
            text(img, ("\n" if stack else "   ").join(gaps[:k]), 980, 62 if stack else 70, fill=ACC)
            if lt >= len(gaps) * 0.8:
                text(img, f"Answer: {ans}", 1480 if stack else 1300, 110, fill=YEL)
        return hook, think, sus, rev
    L1 = L1 or ("Only 1 in 20 can solve this", "2, 6, 12, 20, 30, ?", ["+4", "+6", "+8", "+10", "+12"], 42, "Hint: look at the gaps", "The gaps grow by 2")
    L2 = L2 or ("", "2, 3, 5, 9, 17, ?", ["2 x 2 - 1 = 3", "3 x 2 - 1 = 5", "5 x 2 - 1 = 9", "9 x 2 - 1 = 17", "17 x 2 - 1 = 33"], 33, "Hint: double it...", "Double it, minus 1")
    h1, t1, s1, r1 = lvl(*L1)
    h2, t2, s2, r2 = lvl(*L2)
    def l2(img, lt, t):
        text(img, "LEVEL 2", 760, 140, fill=ACC2); text(img, "HARDER", 940, 120, fill=YEL)
    def cta(img, lt, t):
        text(img, "Got both?", 720, 100); text(img, "You're in the top 5%", 880, 84, fill=YEL)
        text(img, "Follow for a daily brain workout", 1150, 56, weight="ExtraBold")
    sc = [(0, 2.5, h1), (2.5, 12.5, t1), (12.5, 15, s1), (15, 21, r1), (21, 22.5, l2),
          (22.5, 32.5, t2), (32.5, 35, s2), (35, 41, r2), (41, 45, cta)]
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 10) + [(12.5, "riser")] + [(15 + i * 0.8, "pop") for i in range(5)] + \
         [(19, "ding"), (21, "boom")] + ticks(22.5, 10) + [(32.5, "riser")] + [(35 + i * 0.8, "pop") for i in range(5)] + [(39, "ding"), (41, "whoosh")]
    return name, 45, timeline(sc, 45), ev

# ---------------- V3: memory test ----------------
COL = {"RED": (235, 40, 50), "BLUE": (40, 100, 255), "GREEN": (20, 200, 80), "YELLOW": (255, 215, 0), "PURPLE": (160, 70, 235), "ORANGE": (255, 140, 0)}
def shape(d, kind, cx, cy, r, fill, label=None):
    if kind == "circle": d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    elif kind == "square": d.rectangle([cx - r * .85, cy - r * .85, cx + r * .85, cy + r * .85], fill=fill)
    elif kind == "triangle": d.polygon([(cx, cy - r), (cx + r, cy + r * .8), (cx - r, cy + r * .8)], fill=fill)
    elif kind == "diamond": d.polygon([(cx, cy - r), (cx + r * .8, cy), (cx, cy + r), (cx - r * .8, cy)], fill=fill)
    elif kind == "star":
        pts = [(cx + (r if i % 2 == 0 else r * .45) * math.sin(math.pi * i / 5), cy - (r if i % 2 == 0 else r * .45) * math.cos(math.pi * i / 5)) for i in range(10)]
        d.polygon(pts, fill=fill)
    if label:
        f = font(int(r * 1.0)); tw = d.textlength(label, font=f)
        d.text((cx - tw / 2, cy - r * 0.62), label, font=f, fill=WHITE, stroke_width=4, stroke_fill=(0, 0, 0))

def v_memory(items=None, qs=None, name="mg06_memory_test"):
    items = items or [("triangle", "RED", None), ("circle", "BLUE", "7"), ("star", "GREEN", None),
             ("square", "YELLOW", None), ("diamond", "PURPLE", None), ("circle", "ORANGE", "3")]
    def board(img):
        d = ImageDraw.Draw(img)
        for i, (k, c, l) in enumerate(items):
            cx = 230 + (i % 3) * 310; cy = 720 + (i // 3) * 420
            shape(d, k, cx, cy, 120, COL[c], l)
    qs = qs or [("What color was the STAR?", ["Red", "Green", "Blue", "Yellow"], 1),
          ("What number was in the BLUE circle?", ["3", "9", "7", "1"], 2),
          ("Which shape was PURPLE?", ["Square", "Triangle", "Circle", "Diamond"], 3),
          ("How many CIRCLES were there?", ["1", "2", "3", "4"], 1)]
    def hook(img, lt, t):
        text(img, "MEMORY TEST", 640, 120, fill=YEL); text(img, "You get 5 seconds. Ready?", 820, 76)
    def show(img, lt, t):
        text(img, "Memorize everything!", 250, 76); board(img); countdown(img, 5 - lt, 5, cy=1600, r=85)
    def question(q, opts, ans):
        def fn(img, lt, t):
            text(img, q, 330, 78, hl={w.strip("?") for w in q.split() if w.strip("?").isupper() and len(w.strip("?")) > 1})
            d = ImageDraw.Draw(img); f = font(64, "ExtraBold")
            for i, o in enumerate(opts):
                y = 720 + i * 170; good = lt > 4.5 and i == ans; bad = lt > 4.5 and i != ans
                d.rounded_rectangle([170, y, 910, y + 130], radius=30, fill=(20, 170, 80) if good else (40, 30, 70) if bad else (60, 40, 110), outline=ACC if not bad else None, width=5)
                d.text((220, y + 28), f"{'ABCD'[i]}.  {o}", font=f, fill=WHITE if not bad else (140, 140, 160))
            if lt <= 4.5: countdown(img, 4.5 - lt, 4.5, cy=1580, r=80)
        return fn
    sc = [(0, 2.5, hook), (2.5, 7.5, show)]
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 5)
    t0 = 7.5
    for q, o, a in qs:
        sc.append((t0, t0 + 6.5, question(q, o, a))); ev += [(t0, "whoosh")] + ticks(t0 + 0.5, 4) + [(t0 + 4.5, "ding")]
        t0 += 6.5
    def cta(img, lt, t):
        text(img, "Comment your score out of 4", 700, 84, fill=YEL)
        text(img, "4/4 = photographic memory", 980, 66)
        text(img, "Follow for tomorrow's test", 1220, 56, weight="ExtraBold")
    sc.append((t0, t0 + 5, cta)); ev.append((t0, "whoosh"))
    return name, t0 + 5, timeline(sc, t0 + 5), ev

# ---------------- V2: Stroop ----------------
def v_stroop():
    rng = random.Random(3); names = list(COL)
    def words(n):
        out = []
        for _ in range(n):
            w = rng.choice(names); c = rng.choice([x for x in names if x != w]); out.append((w, c))
        return out
    levels = [("LEVEL 1", 1.25, words(8)), ("LEVEL 2: FAST", 0.6, words(12)), ("LEVEL 3: INSANE", 0.42, words(14))]
    def hook(img, lt, t):
        text(img, "Say the COLOR, not the word", 560, 92, hl={"COLOR"})
        text(img, "Out loud. Your brain WILL glitch.", 900, 64, fill=ACC)
        d = ImageDraw.Draw(img); f = font(170); tw = d.textlength("BLUE", font=f)
        d.text(((W - tw) / 2, 1150), "BLUE", font=f, fill=COL["RED"])
    sc = [(0, 3, hook)]; ev = [(0, "boom")]; t0 = 3.0
    for name, step, ws in levels:
        def card(img, lt, t, name=name):
            text(img, name, 820, 120, fill=YEL)
        sc.append((t0, t0 + 1.5, card)); ev.append((t0, "boom")); t0 += 1.5
        def play(img, lt, t, ws=ws, step=step, name=name):
            i = min(len(ws) - 1, int(lt / step)); w, c = ws[i]
            text(img, name, 260, 60, fill=(170, 170, 200), weight="ExtraBold")
            d = ImageDraw.Draw(img); f = font(190); tw = d.textlength(w, font=f)
            jit = 0 if step > 1 else random.Random(i).randint(-90, 90)
            d.text(((W - tw) / 2 + (jit if tw < 900 else 0), 840 + jit), w, font=f, fill=COL[c], stroke_width=4, stroke_fill=(0, 0, 0))
            text(img, f"{i+1}/{len(ws)}", 1500, 54, fill=(170, 170, 200), weight="ExtraBold")
        L = step * len(ws); sc.append((t0, t0 + L, play)); ev += [(t0 + k * step, "tick") for k in range(len(ws))]; t0 += L
    def cta(img, lt, t):
        text(img, "Which level broke you?", 700, 92); text(img, "Comment 1, 2 or 3", 950, 92, fill=YEL)
        text(img, "Tag a friend who'd fail level 1", 1220, 56, weight="ExtraBold")
    sc.append((t0, t0 + 5, cta)); ev.append((t0, "whoosh"))
    return "mg07_stroop_test", t0 + 5, timeline(sc, t0 + 5), ev

ALL = [v_squares, v_findletter, v_samecolor, v_afterimage, v_sequence, v_memory, v_stroop]
if __name__ == "__main__":
    out = sys.argv[1]; which = [int(x) for x in sys.argv[2:]] or range(len(ALL))
    for i in which:
        name, dur, fn, ev = ALL[i]()
        if os.environ.get("PREVIEW"):
            for tt in [float(x) for x in os.environ["PREVIEW"].split(",")]:
                if tt < dur: fn(tt).save(f"{out}/{name}_{tt:05.1f}.png")
            print(name, dur); continue
        print(render(name, dur, fn, ev, out, seed=i), dur)
