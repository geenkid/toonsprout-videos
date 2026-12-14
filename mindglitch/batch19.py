"""MindGlitch batch 19 (2026-12-14 run, for Dec 16). 7-day data: 9 AM triangles came back (237 Dec 12,
130 Dec 13, top post of Dec 13) while 3 PM stayed weak (77-94 except the missing number at 193).
7 PM rectangles remain the most reliable evening slot (106-186, up to 5 comments); 9 PM letters
dropped (62 Dec 13). Dec 16 moves the 3 PM post to 9 AM: 9 AM, 11 AM, 5, 7, 9 PM.
Fresh puzzles: triangles 5 rays x 6 bars (60, fast) at 9 AM, single-round hidden word GENIUS
(~30 s, since 45 s+ posts underperform) at 11 AM, missing number 1-54 at 5 PM (find-char faded there),
rectangles 3x6 (126, fast) at 7 PM, letters M-in-W / G-in-C+O at 9 PM."""
import os, sys
import mg
from batch18 import *
from batch18 import _w, _min30, _speed, _recta, theme

_END = [("Did you find it?", 700, 96, WHITE), ("Comment the number", 960, 90, YEL),
        ("Follow for daily brain games", 1250, 56, WHITE)]

# (theme, style, builder) in slot order: 9 AM, 11 AM, 5, 7, 9 PM
ALL = [
    ("ember", "trap", lambda: _speed(v_triangles_rays(5, 6, trap=36, name="mg105_count_triangles_17"),
                                     15, 15 + 60 * 0.45, 0.45)),
    ("ocean", "lofi", lambda: _min30(_recta(v_hiddenword([("GENIUS", (2, 5), (1, 0))], seed=931,
                                                         name="mg106_hidden_word_4"),
                                            [("Did you find it?", 700, 96, WHITE),
                                             ("Comment how fast you were", 960, 80, YEL),
                                             ("Follow for daily brain games", 1250, 56, WHITE)]))),
    ("violet", "house", lambda: _min30(_recta(v_missingnum([("missing", 54)], seed=937,
                                                           name="mg107_missing_number_3"), _END))),
    ("forest", "phonk", lambda: _speed(v_rectangles(3, 6, trap=18, name="mg108_count_rectangles_3x6", c=150),
                                       15, 15 + 126 * 0.5, 0.28)),
    ("slate", "hyperpop", lambda: v_countdigits([("W", "M", 9), ("CO", "G", 10)], seed=941,
                                                name="mg109_count_letters_7")),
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
        print(render(name, dur, fn, ev, out, seed=200 + i, style=style), dur, info)
