"""MindGlitch batch 2: variants of the batch-1 formats with new puzzles."""
import os, sys
from batch1 import *

ALL = [
    lambda: v_squares(N=3, name="mg08_count_squares_3x3"),
    lambda: v_findletter(a=("F", "E"), b=("S", "5"), seed=11, name="mg09_find_letter_ef"),
    lambda: v_afterimage(kind="star", name="mg10_afterimage_star"),
    lambda: v_sequence(
        L1=("Only 1 in 20 can solve this", "7, 10, 8, 11, 9, 12, ?", ["+3", "-2", "+3", "-2", "+3", "-2"], 10, "Hint: up, then down", "Plus 3, minus 2"),
        L2=("", "1, 1, 2, 3, 5, 8, ?", ["1 + 1 = 2", "1 + 2 = 3", "2 + 3 = 5", "3 + 5 = 8", "5 + 8 = 13"], 13, "Hint: look at the last two", "Add the last two numbers"),
        name="mg11_number_sequence_2"),
    lambda: v_memory(
        items=[("square", "BLUE", "4"), ("star", "ORANGE", None), ("circle", "GREEN", None),
               ("diamond", "RED", "8"), ("triangle", "YELLOW", None), ("star", "PURPLE", None)],
        qs=[("What color was the TRIANGLE?", ["Yellow", "Red", "Orange", "Green"], 0),
            ("What number was in the RED shape?", ["4", "6", "8", "2"], 2),
            ("How many STARS were there?", ["0", "1", "2", "3"], 2),
            ("What shape was GREEN?", ["Square", "Circle", "Star", "Diamond"], 1)],
        name="mg12_memory_test_2"),
]
if __name__ == "__main__":
    out = sys.argv[1]; which = [int(x) for x in sys.argv[2:]] or range(len(ALL))
    for i in which:
        name, dur, fn, ev = ALL[i]()
        if os.environ.get("PREVIEW"):
            for tt in [float(x) for x in os.environ["PREVIEW"].split(",")]:
                if tt < dur: fn(tt).save(f"{out}/{name}_{tt:05.1f}.png")
            print(name, dur); continue
        print(render(name, dur, fn, ev, out, seed=10 + i), dur)
