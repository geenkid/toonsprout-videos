"""MindGlitch batch 16 (2026-12-11 run, for Dec 13). 7-day data: the Dec 9 zeros (3 PM squares 4x7,
5 PM digits, 9 PM letters) are still 0 two days later, so they are real, not lag; Dec 10 9 AM triangles
also stalled at 2 views. Posts of 30-36 s (Dec 4-6) averaged ~270 views while 45-55 s posts averaged
~150, and average watch time is only 5-10 s, so this batch keeps every video near 30-40 s by speeding
up long count reveals. Dec 13 stays at 5 posts (9 AM, 3, 5, 7, 9 PM).
NEW format: tangled lines ("which line gets the trophy?"), a visual-tracing search puzzle, in the 3 PM
slot where squares keep failing. Fresh: triangles 8 rays x 2 bars, find-char Y-in-V / G-in-6,
rectangles 2x7 (fast reveal), letters M-in-N / G-in-C+O."""
import os, random, sys
from PIL import Image, ImageDraw
import mg
from batch15 import *
from batch15 import _w, _min30, theme


def _speed(r, t0, t1, k):
    """Play the [t0, t1] stretch of a video k times as long (k < 1 = faster); shift what follows."""
    name, dur, fn, ev, info = r
    cut = (t1 - t0) * (1 - k)
    def g(t):
        if t < t0: return fn(t)
        if t < t0 + (t1 - t0) * k: return fn(t0 + (t - t0) / k)
        return fn(t + cut)
    ev2 = [((t0 + (t - t0) * k) if t0 <= t < t1 else (t - cut if t >= t1 else t), s) for t, s in ev]
    return name, dur - cut, g, ev2, info


# ---------------- NEW: tangled lines, which start reaches the trophy ----------------
def v_tangled(rounds, seed=701, name="mg_tangled_lines"):
    """rounds: list of n_lines. Each line runs from a lettered start (top) to an end (bottom);
    one end holds the trophy. info = list of winning letters."""
    rng = random.Random(seed)
    YT, YB = 660, 1420; LV = 7
    def catmull(pts, n=18):
        out = []
        P = [pts[0]] + pts + [pts[-1]]
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            for s in range(n):
                u = s / n; u2, u3 = u * u, u * u * u
                out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u2
                                        + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u3) for j in (0, 1)))
        out.append(pts[-1]); return out
    def mk(n):
        xs = [130 + (820) * i / (n - 1) for i in range(n)]
        perm = list(range(n))
        while any(perm[i] == i or abs(perm[i] - i) < 1 for i in range(n)): rng.shuffle(perm)
        paths = []
        for i in range(n):
            pts = [(xs[i], YT)]
            for lv in range(1, LV - 1):
                pts.append((rng.uniform(110, 970), YT + (YB - YT) * lv / (LV - 1)))
            pts.append((xs[perm[i]], YB)); paths.append(catmull(pts))
        win_end = rng.randrange(n); win = perm.index(win_end)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        for p in paths: d.line(p, fill=(235, 235, 245, 255), width=11, joint="curve")
        fl = font(64, "Black");
        for i, x in enumerate(xs):
            d.ellipse([x - 52, YT - 140, x + 52, YT - 36], fill=ACC2 + (255,))
            s = "ABCDEF"[i]; tw = d.textlength(s, font=fl)
            d.text((x - tw / 2, YT - 128), s, font=fl, fill=(0, 0, 0, 255))
            d.line([(x, YT - 36), (x, YT)], fill=(235, 235, 245, 255), width=11)
        for j, x in enumerate(xs):
            e = emoji_img("🏆" if j == win_end else "💣", 96)
            layer.paste(e, (int(x - e.width / 2), YB + 20), e)
        return layer, paths, win, "ABCDEF"[win]
    R = [mk(n) for n in rounds]
    def put(img, L): img.paste(L, (0, 0), L)
    def round_(L, paths, win, letter, k):
        title = "Which line gets the TROPHY?"; hlw = {"TROPHY?"}
        T = 8 if k == 0 else 10
        def hook(img, lt, t):
            put(img, L); text(img, title, 230, 82, hl=hlw); pill(img, "Follow it with your eyes only", 1640, size=50)
        def think(img, lt, t):
            put(img, L); text(img, title, 230, 78, hl=hlw); countdown(img, T - lt, T, cy=1720, r=75)
        def sus(img, lt, t):
            put(img, L); text(img, "Comment your letter first", 230, 70); text(img, rev_in(lt), 1640, 80, fill=YEL)
        def rev(img, lt, t):
            put(img, L); p = paths[win]
            m = max(2, int(len(p) * min(1, lt / 3)))
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            d.line(p[:m], fill=YEL + (255,), width=17, joint="curve")
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            text(img, "Tracing it...", 230, 74, fill=YEL)
            if lt > 3.1: text(img, f"It's {letter}!", 1640, 120, fill=YEL)
            return img
        return [(2.5, hook), (T, think), (2.5, sus), (4.5, rev)], T
    sc = []; ev = []; t0 = 0
    for k, rr in enumerate(R):
        if k:
            def lvl(img, lt, t): text(img, "ROUND 2", 760, 140, fill=ACC2); text(img, "MORE LINES", 940, 110, fill=YEL)
            sc.append((t0, t0 + 1.5, lvl)); ev.append((t0, "boom")); t0 += 1.5
        parts, T = round_(*rr, k); starts = []
        for d_, fn in parts:
            sc.append((t0, t0 + d_, fn)); starts.append(t0); t0 += d_
        ev += [(starts[0], "boom" if k == 0 else "whoosh"), (starts[1], "whoosh")] + ticks(starts[1], T) + \
              [(starts[2], "riser"), (starts[3], "whoosh"), (starts[3] + 3.1, "ding")]
    def cta(img, lt, t):
        text(img, "Did you get BOTH?", 700, 96, hl={"BOTH?"})
        text(img, "Comment your two letters", 960, 84, fill=YEL)
        text(img, "Follow for daily brain games", 1250, 56, weight="ExtraBold")
    sc.append((t0, t0 + 3.5, cta)); ev.append((t0, "whoosh")); t0 += 3.5
    return name, t0, timeline(sc, t0), ev, [r[3] for r in R]


# (theme, style, builder) in slot order: 9 AM, 3, 5, 7, 9 PM
ALL = [
    ("violet", "trap", lambda: _speed(v_triangles_rays(8, 2, trap=16, name="mg90_count_triangles_14"),
                                      15, 15 + 56 * 0.45, 0.6)),
    ("ocean", "phonk", lambda: v_tangled([4, 5], seed=703, name="mg91_tangled_lines")),
    ("ember", "house", lambda: _w(v_findletter(a=("V", "Y"), b=("6", "G"), seed=709,
                                               name="mg92_find_char_vy"))),
    ("forest", "lofi", lambda: _speed(v_rectangles(2, 7, trap=14, name="mg93_count_rectangles_2x7", c=135),
                                      15, 15 + 84 * 0.5, 0.5)),
    ("slate", "hyperpop", lambda: v_countdigits([("N", "M", 9), ("CO", "G", 11)], seed=713,
                                                name="mg94_count_letters_4")),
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
        print(render(name, dur, fn, ev, out, seed=170 + i, style=style), dur, info)
