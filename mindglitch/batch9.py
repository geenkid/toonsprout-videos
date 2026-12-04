"""MindGlitch batch 9 (2026-12-04 run, for Dec 6). First measured 5/day day (Dec 3): counting puzzles
broke out again (count squares 4x5 at 3 PM: 243 views/4 comments; triangles 6x2 at 7 PM: 156/2), while
morning posts and non-counting formats stayed at 0-2. Dec 6 drops the 9 AM slot (MG mornings have been
~0 every day) and posts 12:30, 3, 5, 7, 9 PM, three of them counting puzzles. NEW format: count the
hidden digits (two rounds, highlighted one by one on reveal), a counting twist on find-the-letter."""
import os, random, sys
from PIL import Image, ImageDraw
import mg
from batch8 import *
from batch8 import _w, _min30, theme


# ---------------- NEW: count the hidden digits ----------------
def v_countdigits(rounds, seed=101, name="mg_count_digits", cols=8, rows=11, cell=104):
    """rounds: list of (base_chars, target, n_target). Returns info = list of true counts."""
    rng = random.Random(seed)
    x0 = (W - cols * cell) // 2; y0 = 400
    def mk(base, tgt, n):
        cells = [(r, q) for r in range(rows) for q in range(cols)]
        pos = sorted(rng.sample(cells, n))
        grid = {c: (tgt if c in pos else rng.choice(base)) for c in cells}
        assert sum(1 for v in grid.values() if v == tgt) == n
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        f = font(int(cell * 0.8), "Bold")
        for (r, q), ch in grid.items():
            tw = d.textlength(ch, font=f)
            d.text((x0 + q * cell + (cell - tw) / 2, y0 + r * cell), ch, font=f, fill=WHITE)
        centers = [(x0 + q * cell + cell / 2, y0 + r * cell + cell * 0.5) for r, q in pos]
        return layer, centers
    R = [(mk(b, t, n), t, n) for b, t, n in rounds]
    def put(img, L): img.paste(L, (0, 0), L)
    STEP = 0.5
    def round_(L, C, tgt, n, k):
        title = f"How many {tgt}s?"
        def hook(img, lt, t):
            put(img, L); text(img, title, 230, 100, hl={f"{tgt}s?"})
            pill(img, "Count them in 10 seconds", 1610)
        def think(img, lt, t):
            put(img, L); text(img, title, 230, 92, hl={f"{tgt}s?"})
            countdown(img, 10 - lt, 10, cy=1680, r=80)
        def sus(img, lt, t):
            put(img, L); text(img, "Comment your number first", 230, 70)
            text(img, rev_in(lt), 1640, 80, fill=YEL)
        def rev(img, lt, t):
            put(img, L); m = min(n, int(lt / STEP) + 1)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 140)); d = ImageDraw.Draw(ov)
            for cx, cy in C[:m]:
                d.ellipse([cx - 50, cy - 50, cx + 50, cy + 50], outline=YEL + (255,), width=10)
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            dd = ImageDraw.Draw(img); f = font(int(cell * 0.8), "Bold")
            for cx, cy in C[:m]:
                dd.text((cx - dd.textlength(tgt, font=f) / 2, cy - cell * 0.5), tgt, font=f, fill=YEL)
            text(img, f"{m}", 230, 130, fill=YEL)
            if lt >= n * STEP: text(img, f"{n} {tgt}s", 1660, 100, fill=YEL)
            return img
        return [(2.5, hook), (10, think), (2.5, sus), (n * STEP + 2.5, rev)]
    sc = []; ev = []; t0 = 0
    for k, ((L, C), tgt, n) in enumerate(R):
        if k:
            def lvl(img, lt, t): text(img, "ROUND 2", 760, 140, fill=ACC2); text(img, "HARDER", 940, 120, fill=YEL)
            sc.append((t0, t0 + 1.5, lvl)); ev.append((t0, "boom")); t0 += 1.5
        parts = round_(L, C, tgt, n, k)
        starts = []
        for d_, fn in parts:
            sc.append((t0, t0 + d_, fn)); starts.append(t0); t0 += d_
        ev += [(starts[0], "boom" if k == 0 else "whoosh"), (starts[1], "whoosh")] + ticks(starts[1], 10) + \
              [(starts[2], "riser")] + [(starts[3] + i * STEP, "pop") for i in range(n)] + \
              [(starts[3] + n * STEP, "ding")]
    def cta(img, lt, t):
        text(img, "Did you get BOTH right?", 700, 90, hl={"BOTH"})
        text(img, "Comment your two numbers", 960, 84, fill=YEL)
        text(img, "Follow for daily brain games", 1250, 56, weight="ExtraBold")
    sc.append((t0, t0 + 4, cta)); ev.append((t0, "whoosh")); t0 += 4
    return name, t0, timeline(sc, t0), ev, [n for _, _, n in R]


# (theme, style, builder) in slot order: 12:30, 3, 5, 7, 9 PM
ALL = [
    ("violet", "house", lambda: _w(v_trick([
        ("A man builds a house with 4 walls, all facing SOUTH. A bear walks by. What color is it?", "WHITE",
         "Only at the North Pole can every wall face south"),
        ("Before Mount Everest was discovered, what was the TALLEST mountain on Earth?", "EVEREST",
         "It was still the tallest, just not found yet"),
        ("If you're running a race and pass the LAST person, what place are you in?", "IMPOSSIBLE",
         "Nobody is behind the last person"),
    ], name="mg52_trick_questions_5"))),
    ("ocean", "phonk", lambda: v_squares_rect(4, 6, name="mg53_count_squares_4x6", trap=24, c=160)),
    ("ember", "lofi", lambda: v_countdigits([("1", "7", 7), ("98", "6", 9)], seed=203,
                                            name="mg54_count_digits")),
    ("forest", "trap", lambda: v_triangles_rays(4, 4, trap=12, name="mg55_count_triangles_6")),
    ("slate", "suspense", lambda: _w(v_riddles([
        ("What has KEYS but can't open a single lock?", "A PIANO", "Its keys only play notes"),
        ("What can you CATCH but never throw?", "A COLD", "You catch it, you can't throw it"),
        ("What has ONE EYE but can't see?", "A NEEDLE", "The eye is where the thread goes"),
    ], name="mg56_riddles_2", hlw={"KEYS", "CATCH", "ONE", "EYE"}))),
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
        print(render(name, dur, fn, ev, out, seed=100 + i, style=style), dur, info)
