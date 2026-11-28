#!/usr/bin/env python3
"""Branded 1080x1920 cover for one episode.

cover.py SRC START END "TITLE" PART TOTAL OUT.png [--at SECONDS] [--accent RRGGBB]

Picks the most colourful, sharp, well-lit frame in [START, END] (or uses --at),
fills the 9:16 canvas with it, and adds the ToonSprout layout:
title at the top, a big yellow "PART n" badge, "of N" and the brand line.
All text sits inside the centre 1080x1440 area, which is what the TikTok
profile grid shows (3:4 crop), so the grid reads well.
"""
import argparse, subprocess, tempfile, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat, ImageOps

FD = '/usr/share/fonts/opentype/inter/'
BLACK, BOLD = FD + 'InterDisplay-Black.otf', FD + 'Inter-Bold.otf'
YELLOW = (255, 213, 74)

def frames(src, start, end, n=24):
    d = tempfile.mkdtemp()
    step = max((end - start) / n, 0.5)
    out = []
    t = start + step / 2
    while t < end - 0.3:
        p = f'{d}/{len(out):03d}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', src, '-frames:v', '1', p], check=True)
        if os.path.exists(p):
            out.append((t, p))
        t += step
    return out

def score(path):
    im = Image.open(path).convert('RGB')
    small = im.resize((320, int(320 * im.height / im.width)))
    hsv = small.convert('HSV')
    sat = ImageStat.Stat(hsv).mean[1]
    val = ImageStat.Stat(hsv).mean[2]
    edges = ImageStat.Stat(small.convert('L').filter(ImageFilter.FIND_EDGES)).mean[0]
    light = 1.0 if 70 < val < 215 else 0.4      # skip near-black / washed-out frames
    return sat * edges * light

def fit_font(draw, text, path, size, maxw):
    while size > 30:
        f = ImageFont.truetype(path, size)
        if draw.textlength(text, font=f) <= maxw:
            return f
        size -= 4
    return ImageFont.truetype(path, size)

def wrap(draw, text, path, size, maxw, max_lines=2):
    words, lines = text.split(), []
    f = ImageFont.truetype(path, size)
    cur = ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if draw.textlength(test, font=f) <= maxw or not cur:
            cur = test
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    if len(lines) > max_lines:
        return wrap(draw, text, path, size - 8, maxw, max_lines)
    return lines, f

def build(frame_path, title, part, total, out, accent):
    W, H = 1080, 1920
    src = Image.open(frame_path).convert('RGB')
    # full-bleed: fill 9:16 from the frame's centre, zoomed
    canvas = ImageOps.fit(src, (W, H), Image.LANCZOS, centering=(0.5, 0.45))
    canvas = ImageOps.autocontrast(canvas, cutoff=1)
    # sharp frame band in the middle, so the 4:3 picture is fully visible too
    zoom = 1.2   # crop the sides a little so characters read bigger on a phone grid
    band_h = int(W * zoom * src.height / src.width)
    band = ImageOps.fit(src.resize((int(W * zoom), band_h), Image.LANCZOS), (W, band_h), Image.LANCZOS)
    bg = canvas.filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * 0.55))
    by = 470
    bg.paste(band, (0, by))
    im = bg
    d = ImageDraw.Draw(im)
    # accent rules around the band
    d.rectangle([0, by - 10, W, by - 1], fill=accent)
    d.rectangle([0, by + band_h, W, by + band_h + 9], fill=accent)
    # title (top, inside grid-safe area y>=240)
    lines, f = wrap(d, title.upper(), BLACK, 96, W - 120)
    y = 300 if len(lines) == 1 else 245
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y), ln, font=f, fill='white', stroke_width=8, stroke_fill='black')
        y += f.size + 10
    # PART badge
    label = f'PART {part}' if total > 1 else 'FULL STORY'
    pf = ImageFont.truetype(BLACK, 190 if total > 1 else 140)
    tw = d.textlength(label, font=pf)
    bx0, by0 = (W - tw) / 2 - 50, by + band_h - 150
    d.rounded_rectangle([bx0, by0, bx0 + tw + 100, by0 + 240], radius=48, fill=YELLOW, outline='black', width=8)
    d.text(((W - tw) / 2, by0 + 8), label, font=pf, fill='black')
    of = ImageFont.truetype(BOLD, 64)
    s = f'of {total}' if part < total else ('FINALE' if total > 1 else 'in one video')
    tw = d.textlength(s, font=of)
    d.text(((W - tw) / 2, by0 + 270), s, font=of, fill='white', stroke_width=5, stroke_fill='black')
    # brand line
    bf = ImageFont.truetype(BLACK, 46)
    s = 'TOONSPROUT  ·  CLASSIC CARTOON STORIES'
    tw = d.textlength(s, font=bf)
    d.text(((W - tw) / 2, by0 + 360), s, font=bf, fill=accent, stroke_width=4, stroke_fill='black')
    im.save(out)
    return out

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('start', type=float); ap.add_argument('end', type=float)
    ap.add_argument('title'); ap.add_argument('part', type=int); ap.add_argument('total', type=int)
    ap.add_argument('out')
    ap.add_argument('--at', type=float, help='use the frame at this source time instead of auto-picking')
    ap.add_argument('--accent', default='FFD54A', help='series accent colour, hex')
    a = ap.parse_args()
    accent = tuple(int(a.accent[i:i + 2], 16) for i in (0, 2, 4))
    if a.at is not None:
        cand = frames(a.src, a.at - 0.25, a.at + 0.8, 1)
    else:
        # skip the first/last 10% (fades, transitions)
        pad = (a.end - a.start) * 0.1
        cand = frames(a.src, a.start + pad, a.end - pad)
    best = max(cand, key=lambda c: score(c[1]))
    build(best[1], a.title, a.part, a.total, a.out, accent)
    print(a.out, f'frame_at={best[0]:.2f}')
