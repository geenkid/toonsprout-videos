"""MindGlitch batch 10 (2026-12-05 run, for Dec 7). Dec 4 was the first day every MG post was healthy
(111-259 views): squares 2x5 3 PM 259, rectangles 2x4 7 PM 229/4 comments, black-dots illusion 12:30 179,
odd emoji 5 PM 170, find-char 9 AM 111. Two healthy 5/day days, so Dec 7 goes to 6/day and brings the
9 AM slot back. NEW format: find the hidden word (two rounds, letters light up one by one on reveal).
Fresh puzzles: squares 5x5, rectangles 3x3, triangles 6 rays x 3 bars, odd emoji 5, trick questions 6."""
import os, random, sys
from PIL import Image, ImageDraw
import mg
from batch9 import *
from batch9 import _w, _min30, theme

LETTERS = "ABCDEFGHIJKLMNOPRSTUVWY"


# ---------------- NEW: find the hidden word ----------------
def v_hiddenword(rounds, seed=111, name="mg_hidden_word", cols=8, rows=10, cell=110):
    """rounds: list of (word, (r, q), (dr, dq)) placing the word on the grid. info = placements."""
    rng = random.Random(seed)
    x0 = (W - cols * cell) // 2; y0 = 450
    def mk(word, start, step):
        cells = [(start[0] + i * step[0], start[1] + i * step[1]) for i in range(len(word))]
        assert all(0 <= r < rows and 0 <= q < cols for r, q in cells), word
        grid = {}
        for r in range(rows):
            for q in range(cols):
                grid[(r, q)] = rng.choice(LETTERS)
        for (r, q), ch in zip(cells, word): grid[(r, q)] = ch
        # make sure the word appears exactly once in any of the 8 directions
        def count():
            n = 0
            for r in range(rows):
                for q in range(cols):
                    for dr in (-1, 0, 1):
                        for dq in (-1, 0, 1):
                            if not (dr or dq): continue
                            ok = True
                            for i, ch in enumerate(word):
                                rr, qq = r + i * dr, q + i * dq
                                if not (0 <= rr < rows and 0 <= qq < cols) or grid[(rr, qq)] != ch: ok = False; break
                            n += ok
            return n
        assert count() == 1, (word, count())
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        f = font(int(cell * 0.72), "Bold")
        for (r, q), ch in grid.items():
            tw = d.textlength(ch, font=f)
            d.text((x0 + q * cell + (cell - tw) / 2, y0 + r * cell + cell * 0.08), ch, font=f, fill=WHITE)
        centers = [(x0 + q * cell + cell / 2, y0 + r * cell + cell / 2) for r, q in cells]
        return layer, centers, grid
    R = [(mk(w, s, st), w) for w, s, st in rounds]
    def put(img, L): img.paste(L, (0, 0), L)
    STEP = 0.45
    def round_(L, C, word, k):
        title = f"Find the word {word}"
        def hook(img, lt, t):
            put(img, L); text(img, title, 230, 92, hl={word})
            pill(img, "Only 1 in 10 find it fast", 1580)
        def think(img, lt, t):
            put(img, L); text(img, title, 230, 92, hl={word})
            countdown(img, 10 - lt, 10, cy=1680, r=80)
        def sus(img, lt, t):
            put(img, L); text(img, "Found it? Comment FOUND", 230, 72, hl={"FOUND"})
            text(img, rev_in(lt), 1640, 80, fill=YEL)
        def rev(img, lt, t):
            put(img, L); m = min(len(word), int(lt / STEP) + 1)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 150)); d = ImageDraw.Draw(ov)
            for cx, cy in C[:m]:
                d.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], outline=YEL + (255,), width=10)
            if m >= 2:
                d.line([C[0], C[m - 1]], fill=YEL + (120,), width=30)
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            dd = ImageDraw.Draw(img); f = font(int(cell * 0.72), "Bold")
            for (cx, cy), ch in zip(C[:m], word):
                dd.text((cx - dd.textlength(ch, font=f) / 2, cy - cell * 0.42), ch, font=f, fill=YEL)
            text(img, word[:m], 230, 120, fill=YEL)
            return img
        return [(2.5, hook), (10, think), (2.5, sus), (len(word) * STEP + 2.5, rev)]
    sc = []; ev = []; t0 = 0
    for k, ((L, C, _), word) in enumerate(R):
        if k:
            def lvl(img, lt, t): text(img, "ROUND 2", 760, 140, fill=ACC2); text(img, "HARDER", 940, 120, fill=YEL)
            sc.append((t0, t0 + 1.5, lvl)); ev.append((t0, "boom")); t0 += 1.5
        starts = []
        for d_, fn in round_(L, C, word, k):
            sc.append((t0, t0 + d_, fn)); starts.append(t0); t0 += d_
        ev += [(starts[0], "boom" if k == 0 else "whoosh"), (starts[1], "whoosh")] + ticks(starts[1], 10) + \
              [(starts[2], "riser")] + [(starts[3] + i * STEP, "pop") for i in range(len(word))] + \
              [(starts[3] + len(word) * STEP, "ding")]
    def cta(img, lt, t):
        text(img, "Did you find BOTH?", 700, 96, hl={"BOTH?"})
        text(img, "Comment 0, 1 or 2", 960, 90, fill=YEL)
        text(img, "Follow for daily brain games", 1250, 56, weight="ExtraBold")
    sc.append((t0, t0 + 4, cta)); ev.append((t0, "whoosh")); t0 += 4
    return name, t0, timeline(sc, t0), ev, [(w, s, st) for w, s, st in rounds]


# (theme, style, builder) in slot order: 9 AM, 12:30, 3, 5, 7, 9 PM
ALL = [
    ("ocean", "lofi", lambda: v_hiddenword([("BRAIN", (6, 1), (0, 1)), ("FOCUS", (2, 6), (1, -1))],
                                           seed=113, name="mg57_hidden_word")),
    ("ember", "house", lambda: _w(v_trick([
        ("A cowboy rides into town on FRIDAY, stays 3 days, and leaves on Friday. How?", "HORSE",
         "His horse is named Friday"),
        ("What can you hold in your RIGHT hand but never in your left?", "LEFT HAND",
         "Your left hand can't hold itself"),
        ("Do they have a 4TH OF JULY in England?", "YES", "Every country has a July 4th, they just don't celebrate it"),
    ], name="mg58_trick_questions_6"))),
    ("violet", "phonk", lambda: v_squares_rect(5, 5, name="mg59_count_squares_5x5", trap=25, c=160)),
    ("forest", "hyperpop", lambda: v_oddemoji([("😎", "🤓", 7, 9), ("😴", "😪", 8, 10)], seed=119,
                                              name="mg60_odd_emoji_5")),
    ("slate", "trap", lambda: v_rectangles(3, 3, trap=9, name="mg61_count_rectangles_3x3")),
    ("ember", "suspense", lambda: v_triangles_rays(6, 3, trap=15, name="mg62_count_triangles_7")),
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
        print(render(name, dur, fn, ev, out, seed=110 + i, style=style), dur, info)
