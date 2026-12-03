"""MindGlitch batch 8 (2026-12-03 run, for Dec 5). Still near-zero reach on almost every post, but the
two MindGlitch breakouts since the drop were both text/illusion posts at 12:30 PM (Nov 30 'which line
is longer' 63 views, Dec 2 '3 trick questions for lunch' 98 views). So Dec 5 keeps trick questions at
12:30, and the NEW format is riddles (same question/countdown/reveal rhythm as trick questions, which
held viewers ~6 s vs ~1-2 s for grids). Plus a 3x6 squares count, a fresh colour test and triangles."""
import os, sys
import mg
from batch7 import *
from batch7 import _w, _min30, theme


# ---------------- NEW: riddles ----------------
def v_riddles(qs, name="mg_riddles", hook_top="3 RIDDLES", hook_sub="Only geniuses get all 3", hlw=None):
    hlw = hlw or set()
    def mk(i, q, ans, why):
        def think(img, lt, t):
            text(img, f"RIDDLE {i + 1}", 330, 64, fill=ACC, weight="ExtraBold")
            text(img, q, 520, 80, hl=hlw)
            countdown(img, 7 - lt, 7, cy=1500, r=85)
        def rev(img, lt, t):
            text(img, f"RIDDLE {i + 1}", 330, 64, fill=ACC, weight="ExtraBold")
            text(img, q, 520, 64, fill=(190, 190, 215), stroke=4)
            s = 1 + 0.15 * max(0, 1 - lt * 3)
            text(img, ans, 1150, int(104 * s), fill=YEL)
            text(img, why, 1420, 52, weight="ExtraBold")
        return think, rev
    def hook(img, lt, t):
        text(img, hook_top, 640, 120, hl={"RIDDLES"})
        text(img, hook_sub, 900, 76, fill=ACC)
        pill(img, "Answer before the reveal", 1200)
    sc = [(0, 2.5, hook)]; ev = [(0, "boom")]; t0 = 2.5
    for i, (q, a, w) in enumerate(qs):
        th, rv = mk(i, q, a, w)
        sc += [(t0, t0 + 7, th), (t0 + 7, t0 + 11, rv)]
        ev += [(t0, "whoosh")] + ticks(t0, 7) + [(t0 + 7, "ding")]
        t0 += 11
    def cta(img, lt, t):
        text(img, "How many did you solve?", 700, 88)
        text(img, "Be honest: comment 0-3", 950, 84, fill=YEL)
        text(img, "Follow for a new riddle every day", 1220, 52, weight="ExtraBold")
    sc.append((t0, t0 + 5, cta)); ev.append((t0, "whoosh"))
    dur = t0 + 5
    return name, dur, timeline(sc, dur), ev


# (theme, style, builder) in slot order: 9 AM, 12:30 PM, 3 PM, 5 PM, 7 PM
ALL = [
    ("ocean", "lofi", lambda: v_triangles_rays(5, 3, trap=10, name="mg47_count_triangles_5")),
    ("ember", "house", lambda: _w(v_trick([
        ("A doctor gives you 3 pills, one every half hour. How long until they're ALL gone?", "1 HOUR",
         "Pill 1 now, pill 2 at :30, pill 3 at 1:00"),
        ("Is it legal for a man to marry his WIDOW'S sister?", "NO", "If he has a widow, he's dead"),
        ("How many birthdays does the average person have?", "ONE", "You're only born once"),
    ], name="mg48_trick_questions_4"))),
    ("violet", "phonk", lambda: _min30(v_squares_rect(3, 6, name="mg49_count_squares_3x6", trap=18, c=160))),
    ("forest", "hyperpop", lambda: _w(v_colortest(name="mg50_color_test_4", seed=91,
                           levels=[(5, (60, 120, 240), 28), (7, (240, 200, 40), 16), (9, (230, 60, 90), 10)]))),
    ("slate", "suspense", lambda: _w(v_riddles([
        ("What has HANDS but can't clap?", "A CLOCK", "Its hands only point"),
        ("The more you TAKE, the more you leave behind. What am I?", "FOOTSTEPS", "Every step leaves one behind"),
        ("What gets WETTER the more it dries?", "A TOWEL", "It dries you, it gets wet"),
    ], name="mg51_riddles", hlw={"HANDS", "TAKE,", "WETTER"}))),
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
        print(render(name, dur, fn, ev, out, seed=90 + i, style=style), dur, info)
