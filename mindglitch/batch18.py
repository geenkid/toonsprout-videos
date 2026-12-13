"""MindGlitch batch 18 (2026-12-13 run, for Dec 15). 5-day data: evening search/count posts still lead
(9 PM letters V-in-W 291/8 comments, 7 PM hidden word 245, 7 PM rectangles 236/186/146 with 1-5
comments), 3 PM missing number 192 was the best afternoon post, and 5 PM has slipped (94, 72, 131).
Dec 12 numbers were low across both accounts (likely 24 h metric lag). Dec 15 keeps 5 posts at the
Dec 14 times (11 AM, 3, 5, 7, 9 PM) so the 11 AM move can be judged.
NEW format: spot the difference (two emoji scenes, 5 changes, 15 s timer), a search format, put at 5 PM
where find-char has faded. Fresh: missing number (one round, 1-48, ~30 s since 45-55 s posts underperform) at 11 AM,
triangles 4 rays x 7 bars (fast reveal) at 3 PM, rectangles 4x4 (fast) at 7 PM, letters K-in-H /
R-in-P+B at 9 PM."""
import os, random, sys
from PIL import Image, ImageDraw
import mg
from batch17 import *
from batch17 import _w, _min30, _speed, theme


# ---------------- NEW: spot the difference ----------------
def v_spotdiff(n_obj=14, kinds=("swap", "gone", "bigger", "moved", "swap"), seed=901, T=15,
               name="mg_spot_difference"):
    """Two emoji scenes (A on top, B below). B differs from A in len(kinds) places.
    info = list of (kind, emoji) for each difference."""
    rng = random.Random(seed)
    POOL = list("🍎🍌🍇🍓🍒🍋🥕🌽🍄🌵🌻⭐🎈🎁⚽🏀🎲🔑🐟🐢🦋🐙🍩🧀")
    PX, PW, PH = 60, 960, 560; YA, YB = 360, 1000; S = 92
    def place():
        while True:
            objs = []; tries = 0
            while len(objs) < n_obj and tries < 3000:
                tries += 1
                x, y = rng.uniform(70, PW - 70), rng.uniform(70, PH - 70)
                if all((x - a) ** 2 + (y - b) ** 2 > 128 ** 2 for _, a, b, _s in objs):
                    objs.append([rng.choice(POOL), x, y, S])
            if len(objs) == n_obj: return objs
    A = place()
    # no emoji more than twice, so a swap/gone is unambiguous to spot
    while max(sum(1 for o in A if o[0] == e) for e in POOL) > 2:
        A = place()
    B = [list(o) for o in A]
    idx = rng.sample(range(n_obj), len(kinds)); info = []; marks = []
    for i, k in zip(idx, kinds):
        o = B[i]
        if k == "swap":
            o[0] = rng.choice([e for e in POOL if e not in {p[0] for p in A}])
        elif k == "gone":
            o[3] = 0
        elif k == "bigger":
            o[3] = int(S * 1.5)
        elif k == "moved":
            import math as _m
            for _ in range(2000):
                a = rng.uniform(0, 2 * _m.pi); dd = rng.uniform(110, 180)
                nx, ny = o[1] + dd * _m.cos(a), o[2] + dd * _m.sin(a)
                if 60 < nx < PW - 60 and 60 < ny < PH - 60 and all(
                        (nx - p[1]) ** 2 + (ny - p[2]) ** 2 > 120 ** 2 for j, p in enumerate(B) if j != i): break
            else: raise RuntimeError("no room to move")
            marks.append((nx, ny)); o[1], o[2] = nx, ny
        info.append((k, A[i][0]))
        marks.append((A[i][1], A[i][2]))
    def scene(objs, y0):
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        d.rounded_rectangle([PX, y0, PX + PW, y0 + PH], radius=36, fill=(250, 246, 235, 255),
                            outline=(255, 255, 255, 255), width=6)
        for e, x, y, s in objs:
            if s:
                im = emoji_img(e, s); L.paste(im, (int(PX + x - im.width / 2), int(y0 + y - im.height / 2)), im)
        return L
    LA = scene(A, YA); LB = scene(B, YB)
    fl = font(54)
    def board(img):
        img.paste(LA, (0, 0), LA); img.paste(LB, (0, 0), LB)
    def circles(img, n, lt_last):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        seen = set()
        for j, (x, y) in enumerate(marks_by_diff[:n]):
            for (mx, my) in y:
                for y0 in (YA, YB):
                    key = (round(mx), round(my), y0)
                    if key in seen: continue
                    seen.add(key)
                    r = 78 + (30 * (1 - ease(lt_last * 3)) if j == n - 1 else 0)
                    cx, cy = PX + mx, y0 + my
                    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ACC2 + (255,), width=12)
        return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    # group marks per difference (moved has two spots)
    marks_by_diff = []; m = iter(marks)
    for k in kinds:
        pts = [next(m)]
        if k == "moved": pts.append(next(m))
        marks_by_diff.append((k, pts))
    marks_by_diff = [(k, pts) for k, pts in marks_by_diff]
    N = len(kinds); STEP = 1.2
    title = f"Spot {N} DIFFERENCES"
    def hook(img, lt, t):
        board(img); text(img, title, 200, 86, hl={"DIFFERENCES"}); pill(img, f"Only 3% find all {N} in {T}s", 1660)
    def think(img, lt, t):
        board(img); text(img, title, 200, 86, hl={"DIFFERENCES"}); countdown(img, T - lt, T, cy=1730, r=78)
    def sus(img, lt, t):
        board(img); text(img, "How many did you find?", 200, 74); text(img, rev_in(lt), 1660, 84, fill=YEL)
    def rev(img, lt, t):
        board(img); n = min(N, int(lt / STEP) + 1)
        img = circles(img, n, lt - (n - 1) * STEP)
        text(img, f"Difference {n} of {N}", 200, 80, fill=YEL); return img
    def cta(img, lt, t):
        board(img); img = circles(img, N, 1)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 215)); img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        text(img, "How many did you get?", 700, 92)
        text(img, f"Comment 0 to {N}", 960, 96, fill=YEL)
        text(img, "Follow for daily brain games", 1250, 56, weight="ExtraBold")
        return img
    t1 = 2.5; t2 = t1 + T; t3 = t2 + 2.5; t4 = t3 + N * STEP + 1.5; dur = t4 + 4
    sc = [(0, t1, hook), (t1, t2, think), (t2, t3, sus), (t3, t4, rev), (t4, dur, cta)]
    ev = [(0, "boom"), (t1, "whoosh")] + ticks(t1, T) + [(t3 - 2.5 + 0, "riser")] + \
         [(t3 + i * STEP, "ding") for i in range(N)] + [(t4, "whoosh")]
    return name, dur, timeline(sc, dur), ev, info


def _recta(r, lines, last=4.0):
    """Replace the closing CTA (the last `last` seconds) with new lines [(text, y, size, fill)]."""
    name, dur, fn, ev, info = r
    def g(t):
        if t < dur - last: return fn(t)
        img = mg.bg()
        for s_, y, size, fill in lines: text(img, s_, y, size, fill=fill)
        progress(img, t, dur); return img
    return name, dur, g, ev, info


# (theme, style, builder) in slot order: 11 AM, 3, 5, 7, 9 PM
ALL = [
    ("ocean", "house", lambda: _min30(_recta(v_missingnum([("missing", 48)], seed=907,
                                                          name="mg100_missing_number_2"),
                                             [("Did you find it?", 700, 96, WHITE),
                                              ("Comment the number", 960, 90, YEL),
                                              ("Follow for daily brain games", 1250, 56, WHITE)]))),
    ("ember", "trap", lambda: _speed(v_triangles_rays(4, 7, trap=28, name="mg101_count_triangles_16"),
                                     15, 15 + 42 * 0.45, 0.55)),
    ("violet", "lofi", lambda: v_spotdiff(seed=911, name="mg102_spot_difference")),
    ("forest", "phonk", lambda: _speed(v_rectangles(4, 4, trap=16, name="mg103_count_rectangles_4x4", c=170),
                                       15, 15 + 100 * 0.5, 0.42)),
    ("slate", "hyperpop", lambda: v_countdigits([("H", "K", 9), ("PB", "R", 11)], seed=919,
                                                name="mg104_count_letters_6")),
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
        print(render(name, dur, fn, ev, out, seed=190 + i, style=style), dur, info)
