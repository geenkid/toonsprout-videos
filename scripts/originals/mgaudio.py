"""MindGlitch video toolkit: original 9:16 1080p brain-game videos.
All visuals are drawn with PIL, all audio is synthesized with numpy, so every asset is original."""
import math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, SR = 1080, 1920, 30, 44100
FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def font(size, weight="Black"):
    k = (size, weight)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + f"Inter-{weight}.otf", size)
    return _fc[k]

BG1, BG2 = (18, 8, 40), (6, 4, 18)
ACC = (0, 240, 255)      # cyan
ACC2 = (255, 46, 136)    # magenta
YEL = (255, 222, 0)
WHITE = (255, 255, 255)

def _make_bg():
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array(BG1)[None, None, :]; b = np.array(BG2)[None, None, :]
    arr = (a * (1 - y) + b * y).repeat(W, axis=1)
    # subtle scanlines
    arr[::6] *= 0.9
    return Image.fromarray(arr.astype(np.uint8))
_BG = None
def bg():
    global _BG
    if _BG is None:
        _BG = _make_bg()
        d = ImageDraw.Draw(_BG)
        txt = "MIND"; f = font(46)
        w1 = d.textlength("MIND", font=f); w2 = d.textlength("GLITCH", font=f)
        x = (W - w1 - w2) / 2
        d.text((x + 3, 120), "MINDGLITCH", font=f, fill=ACC2)
        d.text((x - 3, 120), "MINDGLITCH", font=f, fill=ACC)
        d.text((x, 120), "MIND", font=f, fill=WHITE)
        d.text((x + w1, 120), "GLITCH", font=f, fill=WHITE)
    return _BG.copy()

def wrap(d, text, f, maxw):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split(" "):
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= maxw: cur = t
            else:
                if cur: lines.append(cur)
                cur = w
        lines.append(cur)
    return lines

def text(img, s, y, size=84, fill=WHITE, weight="Black", maxw=920, stroke=6, hl=None, center_y=False):
    """Centered wrapped text. Words in hl (set) get yellow."""
    d = ImageDraw.Draw(img); f = font(size, weight)
    lines = wrap(d, s, f, maxw); lh = int(size * 1.18)
    if center_y: y = y - lh * len(lines) // 2
    for i, ln in enumerate(lines):
        x = (W - d.textlength(ln, font=f)) / 2
        if hl:
            for w in ln.split(" "):
                c = YEL if w.strip("?!.,").upper() in hl else fill
                d.text((x, y + i * lh), w, font=f, fill=c, stroke_width=stroke, stroke_fill=(0, 0, 0))
                x += d.textlength(w + " ", font=f)
        else:
            d.text((x, y + i * lh), ln, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
    return y + lh * len(lines)

def pill(img, s, y, size=54, fg=(0, 0, 0), bgc=YEL):
    d = ImageDraw.Draw(img); f = font(size)
    tw = d.textlength(s, font=f); pad = 34
    x0 = (W - tw) / 2 - pad
    d.rounded_rectangle([x0, y, x0 + tw + 2 * pad, y + size * 1.6], radius=40, fill=bgc)
    d.text(((W - tw) / 2, y + size * 0.25), s, font=f, fill=fg)

def countdown(img, remaining, total, cx=W // 2, cy=1560, r=95):
    d = ImageDraw.Draw(img)
    frac = max(0.0, remaining / total)
    col = ACC if remaining > 3 else ACC2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 0, 0), outline=(60, 60, 90), width=14)
    d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * frac, fill=col, width=14)
    n = str(max(0, math.ceil(remaining)))
    f = font(96); tw = d.textlength(n, font=f)
    d.text((cx - tw / 2, cy - 60), n, font=f, fill=WHITE)

def progress(img, t, dur):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, int(W * t / dur), 14], fill=ACC2)

def ease(x):
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3

def glitch(img, amt):
    """RGB split + slice shift for transitions."""
    if amt <= 0: return img
    a = np.array(img)
    s = int(30 * amt)
    out = a.copy()
    out[:, :, 0] = np.roll(a[:, :, 0], s, axis=1)
    out[:, :, 2] = np.roll(a[:, :, 2], -s, axis=1)
    rng = np.random.default_rng(int(amt * 1000))
    for _ in range(int(8 * amt)):
        y0 = rng.integers(0, H - 80); h = rng.integers(10, 80)
        out[y0:y0 + h] = np.roll(out[y0:y0 + h], rng.integers(-60, 60), axis=1)
    return Image.fromarray(out)

# ---------------- audio ----------------
def _env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)
def sfx(kind):
    if kind == "tick":
        n = int(0.06 * SR); t = np.arange(n) / SR
        return 0.5 * np.sin(2 * np.pi * 1800 * t) * _env(n, 0.001, 0.015)
    if kind == "tock":
        n = int(0.08 * SR); t = np.arange(n) / SR
        return 0.6 * np.sin(2 * np.pi * 1100 * t) * _env(n, 0.001, 0.02)
    if kind == "whoosh":
        n = int(0.45 * SR); t = np.arange(n) / SR
        noise = np.random.default_rng(1).normal(0, 1, n)
        k = np.exp(-((t - 0.2) ** 2) / 0.01)
        sig = np.convolve(noise, np.ones(8) / 8, "same") * k
        return 0.35 * sig
    if kind == "ding":
        n = int(1.2 * SR); t = np.arange(n) / SR
        return 0.45 * (np.sin(2 * np.pi * 880 * t) + 0.6 * np.sin(2 * np.pi * 1320 * t) + 0.3 * np.sin(2 * np.pi * 1760 * t)) / 1.9 * _env(n, 0.003, 0.4)
    if kind == "pop":
        n = int(0.12 * SR); t = np.arange(n) / SR
        f = 500 + 900 * np.exp(-t / 0.02)
        return 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.04)
    if kind == "buzz":
        n = int(0.4 * SR); t = np.arange(n) / SR
        return 0.25 * np.sign(np.sin(2 * np.pi * 110 * t)) * _env(n, 0.005, 0.2)
    if kind == "riser":
        n = int(2.0 * SR); t = np.arange(n) / SR
        f = 200 + 800 * (t / 2) ** 2
        noise = np.random.default_rng(2).normal(0, 1, n) * 0.15
        return (0.25 * np.sin(2 * np.pi * np.cumsum(f) / SR) + noise) * (t / 2) ** 1.5
    if kind == "boom":
        n = int(0.9 * SR); t = np.arange(n) / SR
        f = 40 + 120 * np.exp(-t / 0.05)
        return 0.9 * np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.3)
    raise ValueError(kind)

def music(dur, bpm=104, seed=0):
    """Light original loop: kick, hat, soft minor pad."""
    n = int(dur * SR); out = np.zeros(n)
    beat = 60 / bpm
    kn = int(0.25 * SR); kt = np.arange(kn) / SR
    kick = np.sin(2 * np.pi * np.cumsum(50 + 100 * np.exp(-kt / 0.03)) / SR) * np.exp(-kt / 0.12)
    hn = int(0.05 * SR)
    hat = np.random.default_rng(seed).normal(0, 1, hn) * np.exp(-np.arange(hn) / SR / 0.01)
    hat = hat - np.convolve(hat, np.ones(4) / 4, "same")
    i = 0
    while i * beat < dur:
        s = int(i * beat * SR)
        e = min(n, s + kn); out[s:e] += 0.5 * kick[:e - s]
        s2 = int((i + 0.5) * beat * SR)
        if s2 < n: e2 = min(n, s2 + hn); out[s2:e2] += 0.18 * hat[:e2 - s2]
        i += 1
    chords = [[220, 261.6, 329.6], [174.6, 220, 261.6], [196, 246.9, 293.7], [164.8, 207.7, 246.9]]
    bar = beat * 4; t = np.arange(n) / SR
    for ci in range(int(dur / bar) + 1):
        s = int(ci * bar * SR); e = min(n, int((ci + 1) * bar * SR))
        if s >= n: break
        tt = t[s:e] - ci * bar
        env = np.minimum(1, tt / 0.3) * np.minimum(1, (bar - tt) / 0.3)
        for fr in chords[ci % 4]:
            out[s:e] += 0.05 * np.sin(2 * np.pi * fr * tt) * env
    return out

def mix_audio(dur, events, path, music_vol=0.5, seed=0, style=None):
    n = int(dur * SR) + SR
    out = np.zeros(n)
    style = style or STYLES[seed % len(STYLES)]
    m = (music(dur, seed=seed) if style == "classic" else music_styled(dur, style, seed)) * music_vol
    out[:len(m)] += m
    for t0, kind in events:
        s = sfx(kind); i = int(t0 * SR)
        e = min(n, i + len(s)); out[i:e] += s[:e - i]
    out = out[:int(dur * SR)]
    out = out / max(1e-6, np.max(np.abs(out))) * 0.89
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

def render(name, dur, frame_fn, events, outdir, seed=0, style=None):
    os.makedirs(outdir, exist_ok=True)
    wav = os.path.join(outdir, name + ".wav"); mp4 = os.path.join(outdir, name + ".mp4")
    mix_audio(dur, events, wav, seed=seed, style=style)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-profile:v", "high", "-c:a", "aac", "-b:a", "160k", "-shortest",
                          "-movflags", "+faststart", mp4], stdin=subprocess.PIPE)
    nf = int(dur * FPS)
    for i in range(nf):
        img = frame_fn(i / FPS)
        if img.mode != "RGB": img = img.convert("RGB")
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    os.remove(wav)
    return mp4

# ---- styled beats (all synthesized, original): modelled on genres that trend on TikTok ----
STYLES = ["phonk", "lofi", "trap", "house", "hyperpop", "suspense"]
_STYLE = {  # bpm, chord roots (Hz), swing, flags
    "phonk":    dict(bpm=130, roots=[110, 110, 98, 103.8], minor=True),
    "lofi":     dict(bpm=82,  roots=[174.6, 164.8, 146.8, 130.8], minor=False),
    "trap":     dict(bpm=140, roots=[87.3, 87.3, 77.8, 82.4], minor=True),
    "house":    dict(bpm=124, roots=[220, 196, 174.6, 196], minor=True),
    "hyperpop": dict(bpm=160, roots=[261.6, 329.6, 293.7, 349.2], minor=False),
    "suspense": dict(bpm=96,  roots=[110, 116.5, 110, 103.8], minor=True),
}

def _tone(f, n, kind="sine"):
    t = np.arange(n) / SR
    if kind == "saw": return 2 * ((t * f) % 1) - 1
    if kind == "square": return np.sign(np.sin(2 * np.pi * f * t))
    if kind == "bell": return np.sin(2 * np.pi * f * t + 1.5 * np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t / 0.3))
    return np.sin(2 * np.pi * f * t)

def _add(out, s, sig):
    if s >= len(out): return
    e = min(len(out), s + len(sig)); out[s:e] += sig[:e - s]

def music_styled(dur, style, seed=0):
    cfg = _STYLE[style]; rng = np.random.default_rng(seed + 100)
    n = int(dur * SR); out = np.zeros(n); beat = 60 / cfg["bpm"]; t16 = beat / 4
    kn = int(0.35 * SR); kt = np.arange(kn) / SR
    kick = np.sin(2 * np.pi * np.cumsum(45 + 140 * np.exp(-kt / 0.025)) / SR) * np.exp(-kt / (0.25 if style in ("trap", "phonk") else 0.12))
    sn = int(0.2 * SR); snare = rng.normal(0, 1, sn) * np.exp(-np.arange(sn) / SR / 0.06)
    clap = snare * (0.6 + 0.4 * np.sin(2 * np.pi * 180 * np.arange(sn) / SR))
    hn = int(0.04 * SR); hat = rng.normal(0, 1, hn) * np.exp(-np.arange(hn) / SR / 0.008)
    hat = hat - np.convolve(hat, np.ones(4) / 4, "same")
    cow = (_tone(560, int(0.25 * SR), "square") + _tone(845, int(0.25 * SR), "square")) * np.exp(-np.arange(int(0.25 * SR)) / SR / 0.07)
    steps = int(dur / t16) + 1
    for i in range(steps):
        s = int(i * t16 * SR); b = i % 16
        if style == "phonk":
            if b in (0, 6, 10): _add(out, s, 0.7 * kick)
            if b in (4, 12): _add(out, s, 0.35 * clap)
            if b % 2 == 0: _add(out, s, 0.12 * hat)
            if b in (0, 3, 6, 10, 13): _add(out, s, 0.10 * cow * (1.0 if b % 2 == 0 else 0.7))
        elif style == "trap":
            if b in (0, 7, 10): _add(out, s, 0.8 * kick)
            if b in (8,): _add(out, s, 0.4 * clap)
            roll = 2 if (i // 16) % 2 and b >= 12 else 1
            for r in range(roll): _add(out, s + int(r * t16 / 2 * SR), 0.12 * hat)
        elif style == "lofi":
            sw = int((t16 * 0.15 if b % 2 else 0) * SR)
            if b in (0, 10): _add(out, s, 0.5 * kick)
            if b in (4, 12): _add(out, s, 0.18 * snare)
            if b % 2 == 0: _add(out, s + sw, 0.06 * hat)
        elif style == "house":
            if b % 4 == 0: _add(out, s, 0.6 * kick)
            if b % 4 == 2: _add(out, s, 0.14 * hat)
            if b in (4, 12): _add(out, s, 0.22 * clap)
        elif style == "hyperpop":
            if b in (0, 4, 8, 11, 12): _add(out, s, 0.6 * kick)
            if b in (4, 12): _add(out, s, 0.3 * clap)
            _add(out, s, 0.08 * hat)
        elif style == "suspense":
            if b in (0, 8): _add(out, s, 0.55 * kick)
            if b % 4 == 2: _add(out, s, 0.05 * hat)
    bar = beat * 4; t = np.arange(n) / SR
    third = 1.189 if cfg["minor"] else 1.26
    for ci in range(int(dur / bar) + 1):
        s = int(ci * bar * SR); e = min(n, int((ci + 1) * bar * SR))
        if s >= n: break
        root = cfg["roots"][ci % 4]; L = e - s; tt = np.arange(L) / SR
        env = np.minimum(1, tt / 0.05) * np.minimum(1, (bar - tt) / 0.1)
        if style in ("phonk", "trap"):  # 808 bass + dark bell melody
            bass = _tone(root / 2, L) * np.exp(-tt / 1.2) * 0.35
            out[s:e] += np.tanh(bass * 3) * 0.3
            for k in range(4):
                ns = int(k * beat * SR)
                if ns < L:
                    f = root * 2 * [1, third, 1.498, 2][(k + ci) % 4]
                    _add(out, s + ns, 0.06 * _tone(f, int(beat * SR), "bell") * np.exp(-np.arange(int(beat * SR)) / SR / 0.25))
        elif style == "lofi":
            for fr in (root, root * third, root * 1.498, root * 1.78):
                out[s:e] += 0.045 * _tone(fr, L) * env * (1 + 0.003 * np.sin(2 * np.pi * 0.7 * tt))
            out[s:e] += 0.18 * _tone(root / 2, L) * env
        elif style == "house":
            for k in range(8):
                ns = int((k * beat / 2 + beat / 4) * SR)
                st = int(beat / 4 * SR)
                for fr in (root, root * third, root * 1.498):
                    _add(out[s:e], ns, 0.04 * _tone(fr * 2, st, "saw") * np.exp(-np.arange(st) / SR / 0.08))
            out[s:e] += 0.2 * _tone(root / 2, L) * env
        elif style == "hyperpop":
            arp = [1, third, 1.498, 2, 1.498, third]
            for k in range(16):
                ns = int(k * t16 * SR); st = int(t16 * SR)
                _add(out[s:e], ns, 0.05 * _tone(root * 2 * arp[k % 6], st, "square") * np.exp(-np.arange(st) / SR / 0.05))
            out[s:e] += 0.15 * _tone(root / 2, L, "saw") * env
        elif style == "suspense":
            out[s:e] += 0.08 * _tone(root, L) * env + 0.05 * _tone(root * 1.06, L) * env
            out[s:e] += 0.12 * _tone(root / 2, L) * env
    if style == "lofi":  # vinyl crackle
        cr = rng.random(n) < 0.0006; out += cr * rng.normal(0, 0.15, n)
    return out / max(1e-6, np.max(np.abs(out))) * 0.9
