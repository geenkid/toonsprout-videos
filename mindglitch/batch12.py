"""MindGlitch batch 12 (2026-12-07 run, for Dec 9). Dec 6 data (Dec 7 not in yet): count the digits
5 PM 316 views/10 comments (best MG post that day), squares 4x6 3 PM 258/4, triangles 7 PM 224/7,
riddles 9 PM 128/0, trick questions 12:30 84/0. Counting keeps winning and word formats keep losing,
so the 9 PM riddles slot becomes a second hidden-character count (letters this time) and Dec 9 has
5 counting posts out of 6. NEW format: count the cubes (isometric stacks, two rounds; reveal goes
layer by layer, hidden cubes included). Fresh grids: triangles 5 rays x 4 bars, squares 4x7,
rectangles 3x4."""
import os, sys
from PIL import Image, ImageDraw
import mg
from batch11 import *
from batch11 import _w, _min30, theme

COS30, SIN30 = 0.8660254, 0.5


# ---------------- NEW: count the cubes ----------------
def v_cubes(rounds, name="mg_count_cubes", a=100):
    """rounds: list of (heights, trap). heights[y][x], y=0 is the back row. Every cube sits on the one
    below it, so the true count is sum(heights). info = [(total, visible), ...]."""
    TOP = (235, 240, 250); LEFT = (150, 160, 190); RIGHT = (95, 105, 140)

    def build(hm):
        rows, cols = len(hm), len(hm[0]); zmax = max(max(r) for r in hm)
        cubes = [(x, y, z) for y in range(rows) for x in range(cols) for z in range(hm[y][x])]
        cubes.sort(key=lambda c: (c[0] + c[1] + c[2], c[2]))   # painter's order, back to front
        # centre the drawing: screen x = (x - y) * a*cos30, screen y = (x + y) * a*sin30 - z*a
        def P(x, y, z): return ((x - y) * a * COS30, (x + y) * a * SIN30 - z * a)
        pts = [P(x, y, z) for x in (0, cols) for y in (0, rows) for z in (0, zmax)]
        minx = min(p[0] for p in pts); maxx = max(p[0] for p in pts)
        miny = min(p[1] for p in pts); maxy = max(p[1] for p in pts)
        ox = (W - (maxx - minx)) / 2 - minx; oy = 470 + (900 - (maxy - miny)) / 2 - miny
        def S(x, y, z):
            px, py = P(x, y, z); return (ox + px, oy + py)
        def faces(c):
            x, y, z = c
            top = [S(x, y, z + 1), S(x + 1, y, z + 1), S(x + 1, y + 1, z + 1), S(x, y + 1, z + 1)]
            left = [S(x, y + 1, z), S(x + 1, y + 1, z), S(x + 1, y + 1, z + 1), S(x, y + 1, z + 1)]
            right = [S(x + 1, y, z), S(x + 1, y + 1, z), S(x + 1, y + 1, z + 1), S(x + 1, y, z + 1)]
            return top, left, right
        # count cubes with any visible face using an id buffer
        idb = Image.new("RGB", (W, H), (0, 0, 0)); di = ImageDraw.Draw(idb)
        for i, c in enumerate(cubes):
            col = ((i + 1) * 37 % 256, (i + 1) // 7 * 50 % 256, i + 1)
            for f in faces(c): di.polygon(f, fill=col)
        seen = {px[2] for px in idb.get_flattened_data() if px != (0, 0, 0)}
        visible = len(seen)
        return cubes, faces, visible

    def draw(img, cubes, faces, layer=None, upto=None):
        """layer: highlight cubes with z == layer (others dimmed); upto: draw only z <= upto."""
        d = ImageDraw.Draw(img)
        for c in cubes:
            if upto is not None and c[2] > upto: continue
            top, left, right = faces(c)
            if layer is None: cols = (TOP, LEFT, RIGHT)
            elif c[2] == layer: cols = ((255, 240, 120), (230, 190, 40), (190, 150, 20))
            else: cols = ((90, 95, 115), (65, 70, 90), (50, 55, 72))
            for f, cl in zip((top, left, right), cols):
                d.polygon(f, fill=cl, outline=(20, 20, 30), width=4)

    R = []
    for hm, trap in rounds:
        cubes, faces, vis = build(hm)
        total = sum(sum(r) for r in hm); assert total == len(cubes)
        layers = [sum(1 for c in cubes if c[2] == z) for z in range(max(max(r) for r in hm))]
        R.append((cubes, faces, total, vis, trap, layers))

    LSTEP = 2.2
    def round_(cubes, faces, total, vis, trap, layers):
        def hook(img, lt, t):
            draw(img, cubes, faces); text(img, "How many CUBES?", 230, 96, hl={"CUBES?"})
            pill(img, f"It's NOT {trap}", 1500)
        def think(img, lt, t):
            draw(img, cubes, faces); text(img, "How many CUBES?", 230, 96, hl={"CUBES?"})
            text(img, "Hidden cubes count! Comment first", 1470, 52, weight="ExtraBold")
            countdown(img, 10 - lt, 10, cy=1680, r=80)
        def sus(img, lt, t):
            draw(img, cubes, faces); text(img, f"Most people say {trap}...", 240, 80)
            text(img, rev_in(lt), 1560, 80, fill=YEL)
        def rev(img, lt, t):
            k = min(len(layers) - 1, int(lt / LSTEP))
            draw(img, cubes, faces, layer=k, upto=k)
            names = ["Bottom layer", "Layer 2", "Layer 3", "Layer 4", "Layer 5"]
            text(img, f"{names[k]}: {layers[k]}", 240, 84, fill=YEL)
            text(img, " + ".join(str(n) for n in layers[:k + 1]), 1540, 90)
        def fin(img, lt, t):
            draw(img, cubes, faces)
            s = 1 + 0.15 * max(0, 1 - lt * 3)
            text(img, " + ".join(str(n) for n in layers), 240, 80)
            text(img, f"= {total} CUBES", 1520, int(110 * s), fill=YEL)
        return [(2.5, hook), (10, think), (2.5, sus), (len(layers) * LSTEP, rev), (2.5, fin)]

    sc = []; ev = []; t0 = 0
    for k, rr in enumerate(R):
        if k:
            def lvl(img, lt, t): text(img, "ROUND 2", 760, 140, fill=ACC2); text(img, "HARDER", 940, 120, fill=YEL)
            sc.append((t0, t0 + 1.5, lvl)); ev.append((t0, "boom")); t0 += 1.5
        starts = []
        for d_, fn in round_(*rr):
            sc.append((t0, t0 + d_, fn)); starts.append(t0); t0 += d_
        nl = len(rr[5])
        ev += [(starts[0], "boom" if k == 0 else "whoosh"), (starts[1], "whoosh")] + ticks(starts[1], 10) + \
              [(starts[2], "riser")] + [(starts[3] + i * LSTEP, "pop") for i in range(nl)] + [(starts[4], "ding")]
    def cta(img, lt, t):
        text(img, "Did you get BOTH right?", 700, 90, hl={"BOTH"})
        text(img, "Comment your two numbers", 960, 84, fill=YEL)
        text(img, "Follow for daily brain games", 1250, 56, weight="ExtraBold")
    sc.append((t0, t0 + 4, cta)); ev.append((t0, "whoosh")); t0 += 4
    return name, t0, timeline(sc, t0), ev, [(r[2], r[3]) for r in R]


# (theme, style, builder) in slot order: 9 AM, 12:30, 3, 5, 7, 9 PM
ALL = [
    ("forest", "trap", lambda: v_triangles_rays(5, 4, trap=20, name="mg69_count_triangles_9")),
    ("violet", "lofi", lambda: v_cubes([
        ([[3, 2, 2], [2, 1, 1], [1, 1, 0]], 9),
        ([[4, 3, 3, 2], [3, 3, 2, 1], [2, 2, 1, 1], [2, 1, 1, 0]], 17),
    ], name="mg70_count_cubes")),
    ("ember", "house", lambda: v_squares_rect(4, 7, name="mg71_count_squares_4x7", trap=28, c=135)),
    ("ocean", "phonk", lambda: v_countdigits([("3", "8", 8), ("05", "6", 10)], seed=307,
                                            name="mg72_count_digits_2")),
    ("slate", "hyperpop", lambda: v_rectangles(3, 4, trap=12, name="mg73_count_rectangles_3x4", c=200)),
    ("violet", "suspense", lambda: v_countdigits([("F", "E", 7), ("QC", "O", 9)], seed=311,
                                                 name="mg74_count_letters")),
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
        print(render(name, dur, fn, ev, out, seed=130 + i, style=style), dur, info)
