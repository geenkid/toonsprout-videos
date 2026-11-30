"""ToonSprout original: "In This Town" (Huss Huss Huss trend riff, Nov 2026).
Original characters and art drawn with PIL; original synthesized audio (mgaudio.py, copied from the
MindGlitch toolkit). No meme audio or third-party assets. Usage: python3 huss_town.py OUTDIR [1|2] [--preview t,t]"""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mgaudio import W, H, FPS, font, render, ease, glitch

YEL = (255, 222, 0); WHITE = (255, 255, 255); BLACK = (0, 0, 0)
ACCENT = (255, 140, 40)
GY = 1450                     # ground line
HOOP = (150, 880)             # backboard x, rim y
RIM = (175, 300)              # rim x range
LAMP = (880, 640)

# ---------------- drawing helpers ----------------
def textc(img, s, y, size=80, fill=WHITE, stroke=7, maxw=960, weight="Black"):
    d = ImageDraw.Draw(img); f = font(size, weight)
    words = s.split(" "); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    for i, ln in enumerate(lines):
        d.text(((W - d.textlength(ln, font=f)) / 2, y + i * size * 1.15), ln, font=f, fill=fill,
               stroke_width=stroke, stroke_fill=BLACK)

def caption(img, speaker, line):
    d = ImageDraw.Draw(img); f = font(56, "ExtraBold"); fs = font(40, "Black")
    words = line.split(" "); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= 900: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    h = 40 + (50 if speaker else 0) + 68 * len(lines)
    y0 = 1560
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle([50, y0, W - 50, y0 + h], radius=36, fill=(0, 0, 0, 185))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))
    y = y0 + 22
    if speaker:
        d.text((90, y), speaker.upper(), font=fs, fill=YEL); y += 50
    for ln in lines:
        d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=WHITE); y += 68

def sky(img, dark=0.0):
    a = np.linspace(0, 1, H)[:, None, None]
    top = np.array((12, 10, 45)); bot = np.array((70, 40, 110))
    arr = (top * (1 - a) + bot * a).repeat(W, axis=1) * (1 - dark)
    img.paste(Image.fromarray(arr.astype(np.uint8)))
    d = ImageDraw.Draw(img); rng = random.Random(3)
    for _ in range(70):
        x, y = rng.randrange(W), rng.randrange(60, 900)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=tuple(int(c * (1 - dark)) for c in (230, 230, 255)))
    d.ellipse([780, 180, 900, 300], fill=tuple(int(c * (1 - dark)) for c in (250, 245, 210)))

PARTY = [(255, 60, 170), (60, 220, 255), (255, 220, 40), (140, 255, 90)]
def town(img, t, off=0):
    d = ImageDraw.Draw(img); rng = random.Random(9)
    x = -off % 260 - 260; i = int(off // 260)
    while x < W + 260:
        k = i % 5; h = [420, 520, 380, 600, 460][k]; w = 240
        base = [(90, 70, 120), (70, 90, 130), (110, 80, 100), (60, 60, 110), (100, 90, 140)][k]
        d.rectangle([x, GY - h, x + w - 10, GY], fill=base)
        d.polygon([(x - 10, GY - h), (x + w / 2 - 5, GY - h - 110), (x + w, GY - h)], fill=(50, 35, 70))
        party = k in (1, 3)
        for r in range(int((h - 80) / 110)):
            for q in range(2):
                wx = x + 40 + q * 100; wy = GY - h + 50 + r * 110
                col = PARTY[(int(t * 4) + r + q + i) % 4] if party else (255, 215, 120) if rng.random() < .5 else (40, 40, 70)
                d.rectangle([wx, wy, wx + 60, wy + 70], fill=col)
        if party:
            for n in range(2):
                ny = GY - h - 140 - ((t * 120 + n * 60) % 160)
                d.text((x + 60 + n * 70, ny), "♪", font=font(60, "Black"), fill=PARTY[(i + n) % 4])
        x += 260; i += 1
    d.rectangle([0, GY, W, H], fill=(35, 30, 50))

def court(img, lamp_on=1.0):
    d = ImageDraw.Draw(img)
    d.rectangle([0, GY, W, H], fill=(70, 55, 60))
    d.line([(0, GY + 140), (W, GY + 140)], fill=(230, 230, 230), width=8)
    d.arc([300, GY + 40, 900, GY + 330], 180, 360, fill=(230, 230, 230), width=8)
    # hoop
    d.rectangle([120, HOOP[1] - 60, 140, GY], fill=(120, 120, 130))
    d.rectangle([140, HOOP[1] - 150, 165, HOOP[1] + 20], fill=(240, 240, 240))
    for k in range(6):
        x0 = RIM[0] + k * (RIM[1] - RIM[0]) / 5
        d.line([(x0, HOOP[1]), (RIM[0] + 20 + k * (RIM[1] - RIM[0] - 40) / 5, HOOP[1] + 110)], fill=WHITE, width=4)
    d.line([(RIM[0], HOOP[1]), (RIM[1], HOOP[1])], fill=(255, 90, 20), width=12)
    # streetlight
    d.rectangle([LAMP[0] + 30, LAMP[1], LAMP[0] + 48, GY], fill=(60, 60, 70))
    d.rectangle([LAMP[0] - 40, LAMP[1] - 20, LAMP[0] + 60, LAMP[1] + 10], fill=(80, 80, 90))
    if lamp_on > 0:
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.polygon([(LAMP[0] - 30, LAMP[1] + 10), (LAMP[0] + 50, LAMP[1] + 10), (LAMP[0] + 330, GY + 60), (180, GY + 60)],
                   fill=(255, 230, 140, int(70 * lamp_on)))
        img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))
        d = ImageDraw.Draw(img)
        d.ellipse([LAMP[0] - 20, LAMP[1] - 5, LAMP[0] + 40, LAMP[1] + 25], fill=(255, 240, 170))

def ball(d, x, y, r=48):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 120, 20), outline=(70, 25, 0), width=6)
    d.line([(x - r, y), (x + r, y)], fill=(70, 25, 0), width=5)
    d.arc([x - r * .6, y - r, x + r * .6, y + r], 90, 270, fill=(70, 25, 0), width=5)

def person(d, x, s=1.0, hoodie=ACCENT, skin=(150, 95, 60), t=0, talk=False, arms="down", hair=(30, 20, 15),
           bolt=False, gray=False, walk=0.0):
    g = GY
    sw = math.sin(walk * 8) * 30 * s if walk else 0
    d.line([(x - 35 * s, g - 250 * s), (x - 60 * s + sw, g)], fill=(40, 40, 60), width=int(26 * s))
    d.line([(x + 35 * s, g - 250 * s), (x + 60 * s - sw, g)], fill=(40, 40, 60), width=int(26 * s))
    for fx in (x - 60 * s + sw, x + 60 * s - sw):
        d.ellipse([fx - 30 * s, g - 18 * s, fx + 30 * s, g + 10 * s], fill=WHITE)
    d.rounded_rectangle([x - 100 * s, g - 540 * s, x + 100 * s, g - 230 * s], radius=int(55 * s), fill=hoodie)
    if bolt:
        d.polygon([(x + 10 * s, g - 470 * s), (x - 35 * s, g - 380 * s), (x, g - 380 * s), (x - 15 * s, g - 300 * s),
                   (x + 40 * s, g - 400 * s), (x + 5 * s, g - 400 * s)], fill=YEL)
    sh = (x, g - 500 * s)
    if arms == "down":
        hands = [(x - 150 * s, g - 300 * s), (x + 150 * s, g - 300 * s)]
    elif arms == "dribble":
        hands = [(x - 150 * s, g - 300 * s), (x + 190 * s, g - 330 * s + 40 * s * abs(math.sin(t * 7)))]
    elif arms == "shoot":
        hands = [(x - 40 * s, g - 760 * s), (x + 40 * s, g - 780 * s)]
    elif arms == "cheer":
        hands = [(x - 170 * s, g - 760 * s), (x + 170 * s, g - 760 * s)]
    elif arms == "point":
        hands = [(x - 150 * s, g - 300 * s), (x - 260 * s, g - 560 * s)]
    for hx, hy in hands:
        d.line([(sh[0] + (40 if hx > x else -40) * s, sh[1]), (hx, hy)], fill=hoodie, width=int(38 * s))
        d.ellipse([hx - 20 * s, hy - 20 * s, hx + 20 * s, hy + 20 * s], fill=skin)
    hy = g - 650 * s
    d.ellipse([x - 92 * s, hy - 95 * s, x + 92 * s, hy + 95 * s], fill=skin)
    hc = (200, 200, 205) if gray else hair
    d.chord([x - 95 * s, hy - 100 * s, x + 95 * s, hy + 60 * s], 180, 360, fill=hc)
    for ex in (-35, 35):
        d.ellipse([x + (ex - 11) * s, hy - 5 * s, x + (ex + 11) * s, hy + 20 * s], fill=BLACK)
    mo = (8 + 22 * abs(math.sin(t * 10))) if talk else 8
    d.ellipse([x - 22 * s, hy + 40 * s, x + 22 * s, hy + (40 + mo) * s], fill=(90, 25, 35))
    return hands

def dim(img, a):
    ov = Image.new("RGBA", img.size, (0, 0, 0, int(255 * a)))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")

def shot(t, make, x0=700, y0=GY - 800):
    """ball position for a shot that started t seconds ago (1.1 s flight)."""
    T = 1.1; tx, ty = (RIM[0] + RIM[1]) / 2 + (0 if make else 70), HOOP[1] - 30
    if t < T:
        u = t / T; x = x0 + (tx - x0) * u; y = y0 + (ty - y0) * u - 520 * 4 * u * (1 - u)
        return x, y
    u = t - T
    if make:
        return tx, min(GY - 50, ty + 900 * u * u + 150 * u)
    return tx + 380 * u, min(GY - 50, ty - 300 * u + 1400 * u * u)

# ---------------- ToonSprout chrome ----------------
def chrome(img, t, dur, part, total, hook=None):
    d = ImageDraw.Draw(img)
    d.rectangle([0, H - 14, int(W * t / dur), H], fill=YEL)
    d.text((40, 60), f"IN THIS TOWN  ·  PART {part} of {total}", font=font(40, "Black"), fill=WHITE, stroke_width=4, stroke_fill=BLACK)
    if hook and t < 3.5:
        textc(img, hook, 260, 92, fill=YEL)
    mid = dur / 2
    if mid <= t < mid + 3:
        msg = "Follow so you don't miss Part 2" if part < total else "Follow for a new story every day"
        f = font(48, "Black"); tw = d.textlength(msg, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 30, 160, (W + tw) / 2 + 30, 240], radius=40, fill=YEL)
        d.text(((W - tw) / 2, 172), msg, font=f, fill=BLACK)

def endcard(img, part, total):
    img = dim(img, 0.6)
    if part < total:
        textc(img, "TO BE CONTINUED...", 680, 84)
        textc(img, f"FOLLOW for PART {part + 1}", 880, 90, fill=YEL)
        textc(img, "Tap + on our profile picture", 1060, 54)
    else:
        textc(img, "THE END", 720, 130)
        textc(img, "FOLLOW for a new story every day", 920, 80, fill=YEL)
    return img

def cover(frame_img, part, total):
    img = dim(frame_img, 0.35); d = ImageDraw.Draw(img)
    textc(img, "IN THIS TOWN", 380, 130, fill=WHITE)
    f = font(120, "Black"); s = f"PART {part}"; tw = d.textlength(s, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 40, 1150, (W + tw) / 2 + 40, 1320], radius=40, fill=YEL)
    d.text(((W - tw) / 2, 1165), s, font=f, fill=BLACK)
    textc(img, "FINALE" if part == total else f"of {total}", 1340, 64)
    textc(img, "TOONSPROUT · CARTOON STORIES", 1460, 44, fill=ACCENT, stroke=4)
    return img

# ---------------- story ----------------
HERO = dict(hoodie=ACCENT, bolt=True)
MAYA = dict(hoodie=(200, 60, 160), skin=(235, 190, 150), hair=(110, 50, 20))
TEO = dict(hoodie=(40, 170, 110), skin=(200, 150, 100))
REGGIE = dict(hoodie=(90, 90, 110), skin=(120, 80, 55), gray=True)

def part1():
    D = 47.5; END = 2.5
    def base(t):
        img = Image.new("RGB", (W, H)); sky(img)
        if t < 6:
            town(img, t, off=t * 90); textc(img, "In this town...", 1250, 70) if t > 3.5 else None
            caption(img, "", "Everybody goes out partying...")
            return img
        court(img, lamp_on=1.0 if t < 38 else (0.0 if t > 39.2 or int(t * 12) % 2 else 1.0))
        d = ImageDraw.Draw(img)
        if t < 14:
            hands = person(d, 640, t=t, arms="dribble", talk=(9.5 < t < 13), **HERO)
            bx = hands[1][0] + 10; by = hands[1][1] + 60 + (GY - 80 - hands[1][1] - 60) * abs(math.sin(t * 7))
            ball(d, bx, by)
            caption(img, "Dash", "...except me." if t < 9.5 else "huss... huss... huss...")
        elif t < 26:
            hands = person(d, 640, t=t, arms="dribble", talk=(19 < t < 23), **HERO)
            ball(d, hands[1][0] + 10, hands[1][1] + 60 + (GY - 80 - hands[1][1] - 60) * abs(math.sin(t * 7)))
            fx = 1250 - min(1, (t - 14) / 2) * 330 if t < 23 else 920 + (t - 23) * 260
            walking = t < 16 or t > 23
            person(d, fx, s=0.8, t=t, talk=(16 < t < 19), walk=t if walking else 0, **MAYA)
            person(d, fx + 170, s=0.75, t=t, talk=(23.3 < t < 25.5), walk=t if walking else 0, **TEO)
            if t < 19: caption(img, "Maya", "Dash! Party at my place tonight. Everybody's coming!")
            elif t < 23: caption(img, "Dash", "Can't. Tryouts are tomorrow.")
            else: caption(img, "Teo", "Your loss! Huss huss huss, ha!")
        elif t < 38:
            lt = (t - 26) % 4
            if lt < 1.0:
                hands = person(d, 640, t=t, arms="down", **HERO); ball(d, 700, GY - 520)
            else:
                person(d, 640, t=t, arms="shoot" if lt < 1.6 else "down", **HERO)
                bx, by = shot(lt - 1.0, make=False, x0=660, y0=GY - 800); ball(d, bx, by)
            k = int((t - 26) // 4)
            caption(img, "Dash", ["Come on... huss huss huss", "Miss again. Huss... huss...", "One more. Just one more."][min(2, k)])
        else:
            person(d, 640, t=t, arms="down", **HERO); ball(d, 700, GY - 520)
            if t > 39.2:
                img = dim(img, 0.8); d = ImageDraw.Draw(img)
                if t > 41:
                    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
                    a = min(1, (t - 41) / 1.5)
                    od.polygon([(1080, 1050), (1080, 1170), (700, 1600), (450, 1300)], fill=(255, 250, 200, int(120 * a)))
                    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"); d = ImageDraw.Draw(img)
                    d.ellipse([1000, 1060, 1060, 1120], fill=(255, 250, 210))
                caption(img, "Dash", "Huh? Who's there?!" if t > 42 else "The light just... died.")
            else:
                caption(img, "Dash", "Wait... what was that?")
        return img
    LAST = [None]
    def frame(t):
        if t < D:
            img = base(t)
            if t >= 6 and t - 6 < 0.12: img = glitch(img, 1 - (t - 6) / 0.12)
            chrome(img, t, D + END, 1, 2, hook="Everybody parties. Except him.")
            LAST[0] = img; return img
        img = endcard(base(D - 0.01), 1, 2); chrome(img, t, D + END, 1, 2); return img
    ev = [(0, "boom")] + [(6 + i / 3.5 * 1.0, "tick") for i in range(0, int(20 * 3.5 / 1.0))]
    ev = [(0, "boom")] + [(6 + k * math.pi / 7, "tock") for k in range(int(20 * 7 / math.pi))]
    for k in range(3): ev += [(27 + 4 * k, "whoosh"), (28.1 + 4 * k, "buzz")]
    ev += [(38, "riser"), (39.2, "boom"), (42, "ding"), (D, "whoosh")]
    return "inthistown_part1", D + END, frame, ev, base, 8.0

def part2():
    D = 46.0; END = 2.5
    def base(t):
        img = Image.new("RGB", (W, H)); sky(img)
        if t < 28:
            court(img, lamp_on=0.0 if t < 3 else min(1, (t - 3) / 0.8)); d = ImageDraw.Draw(img)
            if t < 3:
                person(d, 640, t=t, arms="down", **HERO); ball(d, 700, GY - 520)
                img = dim(img, 0.75); d = ImageDraw.Draw(img)
                person(d, 930, s=0.95, t=t, talk=True, **REGGIE)
                caption(img, "???", "Relax, kid. I've watched you miss all night.")
                return img
            person(d, 930, s=0.95, t=t, talk=(3 < t < 15), arms="point" if 5 < t < 15 else "down", **REGGIE)
            if t < 16:
                person(d, 560, t=t, arms="down", talk=(3.2 < t < 5), **HERO); ball(d, 620, GY - 520)
                lines = [(5, "Dash", "Mr. Reggie?! You fixed the light?"), (9, "Reggie", "Elbow in. Bend your knees."),
                         (12.5, "Reggie", "And follow through. Every. Single. Time."), (16, "Reggie", "")]
                for a, sp, ln in [(3, "Dash", "Mr. Reggie?! You fixed the light?")] + lines:
                    pass
                sp, ln = ("Dash", "Mr. Reggie?! The janitor?") if t < 6 else ("Reggie", "Elbow in. Bend your knees.") if t < 10.5 else ("Reggie", "And follow through. Every. Single. Time.")
                caption(img, sp, ln)
            else:
                lt = (t - 16) % 4; k = int((t - 16) // 4)
                if lt < 1.0:
                    person(d, 560, t=t, arms="down", **HERO); ball(d, 620, GY - 520)
                else:
                    person(d, 560, t=t, arms="shoot" if lt < 1.6 else "down", **HERO)
                    bx, by = shot(lt - 1.0, make=True, x0=580, y0=GY - 800); ball(d, bx, by)
                made = k + (1 if lt > 2.2 else 0)
                textc(img, f"SWISH x{made}" if made else "", 330, 90, fill=YEL)
                caption(img, "Dash", ["Elbow in... huss huss huss", "Again! Huss huss huss!", "THREE IN A ROW!"][min(2, k)])
            return img
        # next day: tryouts
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, H], fill=(205, 160, 105)); d.rectangle([0, GY, W, H], fill=(180, 120, 70))
        for i in range(0, W, 120): d.line([(i, GY), (i - 200, H)], fill=(160, 105, 60), width=4)
        if t < 29.5:
            textc(img, "NEXT DAY", 800, 150, fill=WHITE); return img
        if t < 36:
            d.rounded_rectangle([140, 380, 940, 1000], radius=20, fill=(250, 250, 245), outline=(40, 40, 40), width=8)
            d.text((200, 420), "VARSITY TEAM", font=font(70, "Black"), fill=BLACK)
            names = ["J. RIVERA", "K. OSEI", "M. LIN", "DASH"]
            for i, nm in enumerate(names):
                if t > 30.5 + i * 0.9:
                    d.text((220, 540 + i * 105), nm, font=font(62, "ExtraBold"), fill=(200, 30, 30) if nm == "DASH" else BLACK)
            if t > 34: d.text((600, 855), "✔", font=font(80, "Black"), fill=(20, 160, 60)) if False else d.line([(620, 880), (660, 920), (740, 840)], fill=(20, 160, 60), width=14)
            person(d, 540, s=0.7, t=t, arms="cheer" if t > 34 else "down", talk=t > 34, **HERO)
            caption(img, "Dash", "I made the team!!" if t > 34 else "Please, please, please...")
            return img
        person(d, 540, t=t, arms="cheer", talk=(t < 39.5) or (t > 40), **HERO)
        person(d, 220, s=0.8, t=t, arms="cheer", talk=(36 < t < 38), **MAYA)
        person(d, 870, s=0.78, t=t, arms="cheer", **TEO)
        rng = random.Random(int(t * 10))
        for _ in range(40):
            x, y = rng.randrange(W), rng.randrange(200, 1300)
            d.rectangle([x, y, x + 18, y + 30], fill=PARTY[rng.randrange(4)])
        if t < 38: caption(img, "Maya", "Wait... YOU made varsity?!")
        elif t < 42: caption(img, "Dash", "In this town, everybody goes out partying... except me.")
        else: caption(img, "Everybody", "HUSS! HUSS! HUSS!")
        return img
    def frame(t):
        if t < D:
            img = base(t)
            for s in (3, 28, 36):
                if 0 <= t - s < 0.12: img = glitch(img, 1 - (t - s) / 0.12)
            chrome(img, t, D + END, 2, 2, hook="Who was in the dark?")
            return img
        img = endcard(base(D - 0.01), 2, 2); chrome(img, t, D + END, 2, 2); return img
    ev = [(0, "boom"), (3, "whoosh")]
    for k in range(3): ev += [(17 + 4 * k, "whoosh"), (18.2 + 4 * k, "ding")]
    ev += [(28, "boom"), (34, "ding"), (36, "boom"), (42, "riser"), (44, "boom"), (D, "whoosh")]
    return "inthistown_part2", D + END, frame, ev, base, 13.0

if __name__ == "__main__":
    out = sys.argv[1]; parts = [int(p) for p in sys.argv[2:] if p.isdigit()] or [1, 2]
    prev = os.environ.get("PREVIEW")
    for p in parts:
        name, dur, frame, ev, base, cov_t = (part1 if p == 1 else part2)()
        cov = cover(base(cov_t), p, 2); cov.save(f"{out}/{name}_cover.png")
        if prev:
            for tt in [float(x) for x in prev.split(",")]:
                if tt < dur: frame(tt).save(f"{out}/{name}_{tt:05.1f}.png")
            print(name, dur); continue
        f2 = lambda t, frame=frame, cov=cov: cov if t < 3 / FPS else frame(t)
        print(render(name, dur, f2, ev, out, seed=60 + p, style=["lofi", "house"][p - 1]), dur)
