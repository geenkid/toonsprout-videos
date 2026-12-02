"""MindGlitch batch 7 (2026-12-02 run, for Dec 4). Views are still near zero on every format, so Dec 4
stays at 5 posts (same 9 / 12:30 / 3 / 5 / 7 grid as the Dec 3 cadence test) to give a two-day
low-cadence comparison. Illusions were the only format with any reach after the drop, so the new
format is an illusion: the scintillating grid ("how many BLACK dots?" answer: zero) with the Hermann
grid as level 2. Fresh find-the-character pair, squares on a 2x5 strip, odd emoji and a 2x4
rectangles count."""
import math, os, sys
from PIL import Image, ImageDraw
import mg
from batch6 import *
from batch6 import _w, theme


# ---------------- NEW: scintillating grid + Hermann grid ----------------
def v_scintillating(name="mg42_black_dots"):
    N = 8; SP = 112; X0 = (W - SP * (N - 1)) // 2; Y0 = 610   # 8x8 grid of lines
    def sgrid(img, lines=1.0, dots=True):
        d = ImageDraw.Draw(img)
        d.rectangle([X0 - 90, Y0 - 90, X0 + SP * (N - 1) + 90, Y0 + SP * (N - 1) + 90], fill=(0, 0, 0))
        g = int(110 * lines)
        for i in range(N):
            x = X0 + i * SP; y = Y0 + i * SP
            d.line([(x, Y0 - 80), (x, Y0 + SP * (N - 1) + 80)], fill=(g, g, g), width=14)
            d.line([(X0 - 80, y), (X0 + SP * (N - 1) + 80, y)], fill=(g, g, g), width=14)
        if dots:
            for i in range(N):
                for j in range(N):
                    x = X0 + i * SP; y = Y0 + j * SP
                    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=WHITE)

    HN = 6; HS = 130; HG = 26; HX = (W - (HN * HS - HG)) // 2; HY = 540   # Hermann grid
    def hgrid(img, gap=1.0):
        d = ImageDraw.Draw(img)
        span = HN * HS - HG
        d.rectangle([HX - 30, HY - 30, HX + span + 30, HY + span + 30], fill=WHITE)
        g = HG + int(70 * (1 - gap))   # reveal: widen the streets so the grey smudges vanish
        sz = (span - g * (HN - 1)) / HN
        for i in range(HN):
            for j in range(HN):
                x = HX + i * (sz + g); y = HY + j * (sz + g)
                d.rectangle([x, y, x + sz, y + sz], fill=(0, 0, 0))

    def hook(img, lt, t):
        sgrid(img); text(img, "How many BLACK dots?", 260, 84, hl={"BLACK"})
        pill(img, "Count them fast", 1580)
    def think1(img, lt, t):
        sgrid(img); text(img, "Comment your number", 260, 80, hl={"number"})
        countdown(img, 8 - lt, 8, cy=1700, r=85)
    def rev1(img, lt, t):
        k = 1 - ease(max(0, lt - 0.6) / 1.4)
        sgrid(img, lines=k)
        text(img, "Remove the grey lines..." if lt < 2.2 else "ZERO. Every dot is WHITE", 260, 74,
             hl={"ZERO.", "WHITE"})
        if lt > 2.6: text(img, "Your eyes invent the black ones", 1580, 56, weight="ExtraBold")
    def l2(img, lt, t):
        text(img, "LEVEL 2", 760, 140, fill=ACC2); text(img, "NO DOTS AT ALL", 940, 96, fill=YEL)
    def think2(img, lt, t):
        hgrid(img); text(img, "See the GREY spots?", 260, 84, hl={"GREY"})
        text(img, "Comment YES or NO", 1420, 66, fill=YEL)
        countdown(img, 7 - lt, 7, cy=1650, r=80)
    def rev2(img, lt, t):
        hgrid(img, gap=1 - ease(max(0, lt - 0.6) / 1.4))
        text(img, "There are NONE", 260, 84, hl={"NONE"})
        if lt > 2.2: text(img, "Look straight at one and it disappears", 1420, 52, weight="ExtraBold")
    def cta(img, lt, t):
        text(img, "How many black dots", 640, 84)
        text(img, "did YOU count?", 760, 84, hl={"YOU"})
        text(img, "Comment your number", 980, 70, fill=YEL)
        text(img, "Follow for more illusions", 1220, 56, weight="ExtraBold")
    sc = [(0, 2.5, hook), (2.5, 10.5, think1), (10.5, 16, rev1), (16, 17.5, l2),
          (17.5, 24.5, think2), (24.5, 29.5, rev2), (29.5, 33, cta)]
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 8) + [(10.5, "riser"), (12.7, "ding"), (16, "boom")] + \
         ticks(17.5, 7) + [(24.5, "riser"), (26.5, "ding"), (29.5, "whoosh")]
    return name, 33, timeline(sc, 33), ev, 0


def _min30(r):  # hold the final answer frame so short counts still reach 30 s
    name, dur, fn, ev, info = r
    if dur >= 30: return r
    return name, 30, (lambda t: fn(min(t, dur - 0.04))), ev, info


# (theme, style, builder) in slot order: 9 AM, 12:30 PM, 3 PM, 5 PM, 7 PM
ALL = [
    ("forest", "house", lambda: _w(v_findletter(a=("Z", "2"), b=("H", "K"), seed=81, name="mg43_find_char_z2"))),
    ("slate", "suspense", lambda: v_scintillating()),
    ("violet", "phonk", lambda: _min30(v_squares_rect(2, 5, name="mg44_count_squares_2x5", trap=10))),
    ("ocean", "lofi", lambda: v_oddemoji([("😀", "😃", 7, 9), ("😗", "😙", 8, 10)], seed=83, name="mg45_odd_emoji_4")),
    ("ember", "trap", lambda: v_rectangles(2, 4, trap=8, name="mg46_count_rectangles_2x4")),
]

if __name__ == "__main__":
    out = sys.argv[1]; which = [int(x) for x in sys.argv[2:]] or range(len(ALL))
    for i in which:
        th, style, b = ALL[i]; theme(th)
        name, dur, fn, ev, info = b()
        if os.environ.get("PREVIEW"):
            for tt in [float(x) for x in os.environ["PREVIEW"].split(",")]:
                if tt < dur: fn(tt).save(f"{out}/{name}_{tt:05.1f}.png")
            print(name, dur, info); continue
        print(render(name, dur, fn, ev, out, seed=80 + i, style=style), dur, info)
