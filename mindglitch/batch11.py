"""MindGlitch batch 11 (2026-12-06 run, for Dec 8). Dec 5 data: count-triangles 9 AM 346 views/10 comments
(best MG post so far), squares 3x6 3 PM 298/10, riddles 7 PM 177, trick questions 12:30 134 (weakest);
color test 5 PM failed to publish. Dec 4: find-char 9 AM 116, odd emoji 5 PM 192, rectangles 7 PM 265/8.
So: counting puzzle leads the day at 9 AM, trick questions drop out, find-char and odd emoji stay mid-day.
Stays at 6/day until Dec 7 data confirms the step up. Fresh grids: triangles 7 rays x 2 bars,
squares 3x7, rectangles 2x5; new find-char pairs, odd emoji 6, riddles 3."""
import os, sys
import mg
from batch10 import *
from batch10 import _w, _min30, theme

# (theme, style, builder) in slot order: 9 AM, 12:30, 3, 5, 7, 9 PM
ALL = [
    ("ember", "phonk", lambda: v_triangles_rays(7, 2, trap=14, name="mg63_count_triangles_8")),
    ("ocean", "lofi", lambda: v_oddemoji([("😮", "😯", 7, 9), ("😐", "😑", 8, 10)], seed=127,
                                         name="mg64_odd_emoji_6")),
    ("violet", "trap", lambda: v_squares_rect(3, 7, name="mg65_count_squares_3x7", trap=21, c=135)),
    ("forest", "house", lambda: _w(v_findletter(a=("M", "N"), b=("6", "b"), seed=131,
                                                name="mg66_find_char_mn"))),
    ("slate", "hyperpop", lambda: v_rectangles(2, 5, trap=10, name="mg67_count_rectangles_2x5", c=180)),
    ("ember", "suspense", lambda: _w(v_riddles([
        ("What has a NECK but no head?", "A BOTTLE", "The neck is where you pour"),
        ("What goes UP but never comes down?", "YOUR AGE", "It only ever goes up"),
        ("What has lots of TEETH but can't bite?", "A COMB", "Its teeth only go through hair"),
    ], name="mg68_riddles_3", hlw={"NECK", "UP", "TEETH"}))),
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
        print(render(name, dur, fn, ev, out, seed=120 + i, style=style), dur, info)
