"""MindGlitch batch 14 (2026-12-09 run, for Dec 11). Dec 8 ran 6 MG posts and averaged ~114 views/post
(three posts at 0-3 views: 12:30 odd emoji, 3 PM squares 3x7), versus ~215 on 5-post days. Best Dec 8:
find-the-char M/N 5 PM 221 views/7 likes, rectangles 2x5 7 PM 173/6 comments, triangles 9 AM 163.
Dec 9 9 AM triangles 128 so far; the 12:30 cubes post got 0. So Dec 11 stays at 5 posts (9 AM, 3, 5, 7,
9 PM), squares rest a day after two weak 3 PM showings, and find-char returns to 5 PM. NEW format:
find the missing number (round 1: one number from 1-30 is missing; round 2: one number from 1-40 appears
twice), a search format like find-char, which is the strongest search post so far. Fresh: triangles
5 rays x 5 bars, rectangles 2x6, find-char O-in-C / Y-in-X, digits 1-in-7 / 5-in-3+8."""
import os, random, sys
from PIL import Image, ImageDraw
import mg
from batch13 import *
from batch13 import _w, _min30, theme


# ---------------- NEW: find the missing / duplicate number ----------------
def v_missingnum(rounds, seed=501, name="mg_missing_number", cols=6):
    """rounds: list of (kind, N). kind 'missing': 1..N with one number left out.
    kind 'double': 1..N with one number shown twice. info = [answer, ...]."""
    rng = random.Random(seed)
    def mk(kind, N):
        ans = rng.randrange(6, N - 3)
        nums = [n for n in range(1, N + 1) if not (kind == "missing" and n == ans)]
        if kind == "double": nums.append(ans)
        rng.shuffle(nums)
        rows = (len(nums) + cols - 1) // cols
        cell = min(150, 1000 // rows); cw = 150
        x0 = (W - cols * cw) // 2; y0 = 420 + (1000 - rows * cell) // 2
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        f = font(int(cell * 0.62), "Bold")
        pos = {}
        for i, n in enumerate(nums):
            r, q = divmod(i, cols); s = str(n); tw = d.textlength(s, font=f)
            cx, cy = x0 + q * cw + cw / 2, y0 + r * cell + cell / 2
            d.text((cx - tw / 2, cy - cell * 0.36), s, font=f, fill=WHITE)
            pos.setdefault(n, []).append((cx, cy))
        if kind == "missing":
            assert ans not in pos and len(nums) == N - 1 and all(len(v) == 1 for v in pos.values())
            hi = pos[ans - 1] + pos[ans + 1]
        else:
            assert len(pos[ans]) == 2 and len(nums) == N + 1
            hi = pos[ans]
        return layer, ans, hi, cell, f
    R = [(kind, N) + mk(kind, N) for kind, N in rounds]
    def put(img, L): img.paste(L, (0, 0), L)
    def round_(kind, N, L, ans, hi, cell, f):
        title = f"Which number is MISSING?" if kind == "missing" else "Which number is there TWICE?"
        hlw = {"MISSING?"} if kind == "missing" else {"TWICE?"}
        sub = f"Numbers 1 to {N}. One is gone." if kind == "missing" else f"Numbers 1 to {N}. One repeats."
        def hook(img, lt, t):
            put(img, L); text(img, title, 210, 88, hl=hlw); pill(img, sub, 1600, size=50)
        def think(img, lt, t):
            put(img, L); text(img, title, 210, 80, hl=hlw)
            countdown(img, 15 - lt, 15, cy=1680, r=80)
        def sus(img, lt, t):
            put(img, L); text(img, "Comment your answer first", 230, 70)
            text(img, rev_in(lt), 1640, 80, fill=YEL)
        def rev(img, lt, t):
            put(img, L)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 150)); d = ImageDraw.Draw(ov)
            rr = cell * 0.5 + 20 * (1 - ease(min(1, lt * 2)))
            for cx, cy in hi:
                d.ellipse([cx - rr * 1.15, cy - rr, cx + rr * 1.15, cy + rr], outline=YEL + (255,), width=10)
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            dd = ImageDraw.Draw(img)
            if kind == "missing":
                for (cx, cy), s in zip(hi, (str(ans - 1), str(ans + 1))):
                    dd.text((cx - dd.textlength(s, font=f) / 2, cy - cell * 0.36), s, font=f, fill=YEL)
                text(img, f"{ans - 1} and {ans + 1} are here...", 220, 70)
                if lt > 1.5: text(img, f"{ans} is MISSING", 1600, 110, fill=YEL)
            else:
                for cx, cy in hi:
                    dd.text((cx - dd.textlength(str(ans), font=f) / 2, cy - cell * 0.36), str(ans), font=f, fill=YEL)
                text(img, f"{ans} shows up TWICE", 1600, 100, fill=YEL)
            return img
        return [(2.5, hook), (15, think), (2.5, sus), (4.5, rev)]
    sc = []; ev = []; t0 = 0
    for k, rr in enumerate(R):
        if k:
            def lvl(img, lt, t): text(img, "ROUND 2", 760, 140, fill=ACC2); text(img, "HARDER", 940, 120, fill=YEL)
            sc.append((t0, t0 + 1.5, lvl)); ev.append((t0, "boom")); t0 += 1.5
        starts = []
        for d_, fn in round_(*rr):
            sc.append((t0, t0 + d_, fn)); starts.append(t0); t0 += d_
        ev += [(starts[0], "boom" if k == 0 else "whoosh"), (starts[1], "whoosh")] + ticks(starts[1], 15) + \
              [(starts[2], "riser"), (starts[3], "pop"), (starts[3] + 1.5, "ding")]
    def cta(img, lt, t):
        text(img, "Did you get BOTH?", 700, 96, hl={"BOTH?"})
        text(img, "Comment your two answers", 960, 84, fill=YEL)
        text(img, "Follow for daily brain games", 1250, 56, weight="ExtraBold")
    sc.append((t0, t0 + 4, cta)); ev.append((t0, "whoosh")); t0 += 4
    return name, t0, timeline(sc, t0), ev, [r[3] for r in R]


# (theme, style, builder) in slot order: 9 AM, 3, 5, 7, 9 PM
ALL = [
    ("ember", "trap", lambda: v_triangles_rays(5, 5, trap=25, name="mg80_count_triangles_11")),
    ("ocean", "lofi", lambda: v_missingnum([("missing", 30), ("double", 40)], seed=503,
                                           name="mg81_missing_number")),
    ("violet", "house", lambda: _w(v_findletter(a=("C", "O"), b=("X", "Y"), seed=509,
                                                name="mg82_find_char_co"))),
    ("forest", "hyperpop", lambda: v_rectangles(2, 6, trap=12, name="mg83_count_rectangles_2x6", c=150)),
    ("slate", "phonk", lambda: v_countdigits([("7", "1", 8), ("38", "5", 10)], seed=521,
                                             name="mg84_count_digits_4")),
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
        print(render(name, dur, fn, ev, out, seed=150 + i, style=style), dur, info)
