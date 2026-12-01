"""MindGlitch batch 6 (2026-12-01 run, for Dec 3). Both accounts' views collapsed from Nov 29 when
cadence went to 8/day, so Dec 3 runs at 5 posts to test a lower cadence. The only MindGlitch post
with real views after the drop was "which line is longer" (63), so this batch adds a NEW illusion
format: the railroad (Ponzo) illusion plus the vertical-horizontal illusion. Every video also gets
its own background colour theme so the feed looks less templated."""
import math, os, random, sys
from PIL import Image, ImageDraw
import mg
from batch5 import *
from batch4 import _w

THEMES = {  # top, bottom gradient colours
    "violet": ((18, 8, 40), (6, 4, 18)),
    "ocean": ((4, 30, 52), (2, 8, 20)),
    "ember": ((52, 12, 8), (16, 4, 4)),
    "forest": ((6, 40, 24), (2, 12, 8)),
    "slate": ((28, 30, 38), (8, 8, 12)),
}

def theme(name):
    mg.BG1, mg.BG2 = THEMES[name]
    mg._BG = None


# ---------------- NEW: railroad (Ponzo) + vertical-horizontal illusion ----------------
def v_ponzo(name="mg37_railroad_illusion"):
    L = 300; YT, YB = 760, 1240                       # two equal bars; top one sits "further away"
    VX = 540; VY = 420                                # vanishing point
    def tracks(img, k=1.0):
        d = ImageDraw.Draw(img)
        col = tuple(int(c * k + 20 * (1 - k)) for c in (150, 150, 170))
        for xb in (160, 920):
            d.line([(VX, VY), (xb, 1620)], fill=col, width=12)
        for i in range(1, 12):                         # sleepers, closer together near the top
            f = (i / 12) ** 1.6; y = VY + (1620 - VY) * f
            hw = (920 - 160) / 2 * f
            d.line([(VX - hw, y), (VX + hw, y)], fill=col, width=max(2, int(8 * f)))
    def bars(img, guides=0.0, slide=0.0):
        d = ImageDraw.Draw(img)
        yt = YT + (YB - 90 - YT) * slide
        d.rectangle([VX - L / 2, yt - 18, VX + L / 2, yt + 18], fill=YEL)
        d.rectangle([VX - L / 2, YB - 18, VX + L / 2, YB + 18], fill=YEL)
        if guides > 0:
            for x in (VX - L / 2, VX + L / 2):
                d.line([(x, YT - 80), (x, YT - 80 + (YB - YT + 160) * guides)], fill=ACC2, width=6)

    TX, TY, TL = 540, 1260, 420                       # inverted T: both lines are TL long
    def tee(img, rot=0.0):
        d = ImageDraw.Draw(img)
        d.line([(TX - TL / 2, TY), (TX + TL / 2, TY)], fill=WHITE, width=16)
        # vertical line rotates down onto the horizontal one during the reveal
        if rot == 0:
            d.line([(TX, TY), (TX, TY - TL)], fill=ACC, width=16)
        else:
            px, py = TX - TL / 2 * ease(rot), TY - 30 * ease(rot)
            ang = -math.pi / 2 * (1 - ease(rot))
            d.line([(px, py), (px + TL * math.cos(ang), py + TL * math.sin(ang))], fill=ACC, width=16)

    def hook(img, lt, t):
        tracks(img); bars(img); text(img, "Which yellow bar is LONGER?", 230, 78, hl={"LONGER?"})
        pill(img, "90% get this wrong", 1700)
    def think1(img, lt, t):
        tracks(img); bars(img); text(img, "Comment TOP or BOTTOM", 230, 78, hl={"TOP", "BOTTOM"})
        countdown(img, 7 - lt, 7, cy=1720, r=75)
    def rev1(img, lt, t):
        k = 1 - ease(max(0, lt - 0.4) / 1.2)
        tracks(img, k); bars(img, guides=ease(max(0, lt - 1.8) / 1.0), slide=ease(max(0, lt - 3.2) / 1.2))
        text(img, "Remove the tracks..." if lt < 1.8 else "EXACTLY the same length!", 230, 76, hl={"EXACTLY"})
    def why1(img, lt, t):
        tracks(img); bars(img)
        text(img, "Your brain thinks the top bar", 230, 64)
        text(img, "is further away, so it 'grows' it", 1700, 52, weight="ExtraBold")
    def l2(img, lt, t):
        text(img, "LEVEL 2", 760, 140, fill=ACC2); text(img, "EVEN SNEAKIER", 940, 100, fill=YEL)
    def think2(img, lt, t):
        tee(img); text(img, "Which line is LONGER?", 230, 80, hl={"LONGER?"})
        text(img, "Comment BLUE or WHITE", 1420, 64, fill=YEL)
        countdown(img, 7 - lt, 7, cy=1650, r=75)
    def rev2(img, lt, t):
        tee(img, rot=min(1.0, max(0.0, (lt - 0.5) / 1.5)))
        text(img, "Lay it flat..." if lt < 2.2 else "SAME length again!", 230, 80, hl={"SAME"})
        if lt > 2.5: text(img, "Vertical lines always look taller", 1420, 54, weight="ExtraBold")
    def cta(img, lt, t):
        text(img, "How many did you get right?", 700, 84)
        text(img, "Comment 0, 1 or 2", 960, 70, fill=YEL)
        text(img, "Follow for more illusions", 1220, 56, weight="ExtraBold")
    sc = [(0, 2.5, hook), (2.5, 9.5, think1), (9.5, 15, rev1), (15, 18, why1), (18, 19.5, l2),
          (19.5, 26.5, think2), (26.5, 31.5, rev2), (31.5, 35, cta)]
    ev = [(0, "boom"), (2.5, "whoosh")] + ticks(2.5, 7) + [(9.5, "riser"), (11.5, "ding"), (15, "whoosh"),
          (18, "boom")] + ticks(19.5, 7) + [(26.5, "riser"), (28.5, "ding"), (31.5, "whoosh")]
    return name, 35, timeline(sc, 35), ev, None


# (theme, style, builder) in slot order: 9 AM, 12:30 PM, 3 PM, 5 PM, 7 PM
ALL = [
    ("ocean", "lofi", lambda: _w(v_findletter(a=("P", "R"), b=("3", "8"), seed=71, name="mg38_find_char_pr"))),
    ("violet", "suspense", lambda: v_ponzo()),
    ("ember", "phonk", lambda: v_squares_rect(4, 5, name="mg39_count_squares_4x5", trap=20)),
    ("forest", "house", lambda: v_oddemoji([("😐", "😑", 7, 9), ("🙈", "🙊", 8, 10)], seed=73, name="mg40_odd_emoji_3")),
    ("slate", "trap", lambda: v_triangles_rays(6, 2, trap=12, name="mg41_count_triangles_4")),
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
        print(render(name, dur, fn, ev, out, seed=70 + i, style=style), dur, info)
