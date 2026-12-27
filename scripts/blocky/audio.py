"""Original music + sound effects for the blocky series, all synthesized with numpy, mixed under the narration.
Usage: audio.py TIMING_DIR INFO.json MOOD OUT.wav"""
import json, sys
import numpy as np
import soundfile as sf

SR = 48000
rng = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def env(n, a=.005, r=.05):
    e = np.ones(n); A, R_ = max(1, int(a * SR)), max(1, int(r * SR)); A, R_ = min(A, n // 2), min(R_, n // 2)
    e[:A] = np.linspace(0, 1, A); e[-R_:] *= np.linspace(1, 0, R_); return e


def lp(x, fc):  # FFT low pass with a soft slope
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 6), len(x))


def hp(x, fc):
    return x - lp(x, fc)


def sweep(f0, f1, d, curve=1.0):
    t = T(d); f = f0 * (f1 / f0) ** ((t / d) ** curve); return np.sin(2 * np.pi * np.cumsum(f) / SR)


noise = lambda d: rng.standard_normal(int(d * SR))
dec = lambda d, k: np.exp(-T(d) * k)


def swell_noise(d, lo, hi, peak=.6):
    t = T(d) / d; n = noise(d); a = lp(n, lo); b = lp(n, hi) - a * .5; w = np.sin(np.pi * np.clip(t, 0, 1) ** (np.log(.5) / np.log(peak)))
    return (a * (1 - t) + b * t) * w ** 2 / 1.2


def babble(d, base, rate, up=1.0):
    """little cartoon voices made of formant-ish tones"""
    out = np.zeros(int(d * SR))
    for k in range(7):
        t0 = rng.random() * .12
        while t0 < d - .15:
            L = .07 + rng.random() * .05; f = base * (1 + rng.random() * .9) * up; t = T(L); f_ = f * (1 + .18 * np.sin(np.pi * t / L))
            ph = 2 * np.pi * np.cumsum(f_) / SR; s = (np.sin(ph) + .6 * np.sin(2 * ph) + .45 * np.sin(3 * ph) + .2 * np.sin(5 * ph)) * np.sin(np.pi * t / L) ** 1.2
            i = int(t0 * SR); out[i:i + len(s)] += s[:len(out) - i] * .09; t0 += rate * (.8 + rng.random() * .5)
    return out * env(len(out), .03, .25)


def sfx(n):
    if n == 'pop': return sweep(260, 1100, .09, .6) * env(int(.09 * SR), .002, .05) * .8
    if n == 'boing': t = T(.5); return np.sin(2 * np.pi * np.cumsum(230 + 160 * np.sin(2 * np.pi * 11 * t) * np.exp(-t * 5)) / SR) * np.exp(-t * 7) * .6
    if n == 'whoosh': return swell_noise(.38, 500, 3800) * .9
    if n == 'fire': return lp(noise(1.0), 1400) * np.sin(np.pi * T(1.0)) ** .6 * (1 + .4 * lp(noise(1.0), 18) * 20) * .5
    if n == 'sparkle': return sum(np.pad(np.sin(2 * np.pi * hz(m) * T(.5)) * dec(.5, 9), (int(i * .055 * SR), int((5 - i) * .055 * SR))) for i, m in enumerate([84, 88, 91, 96, 100, 103])) * .2
    if n == 'down': return sweep(520, 190, .3) * env(int(.3 * SR), .005, .12) * .45 + .15 * np.sign(sweep(520, 190, .3)) * dec(.3, 7)
    if n == 'thud': d = .4; return sweep(150, 42, d, .5) * dec(d, 9) * 1.1 + lp(noise(d), 500) * dec(d, 24) * 1.2
    if n == 'boom': d = 1.3; return sweep(110, 30, d, .4) * dec(d, 3.4) * 1.1 + lp(noise(d), 260) * dec(d, 5) * 1.6
    if n == 'honk': t = T(.32); return np.tanh(3 * (np.sin(2 * np.pi * 392 * t) + np.sin(2 * np.pi * 494 * t))) * env(len(t), .01, .05) * .22
    if n == 'tick': return (np.sin(2 * np.pi * 1400 * T(.07)) * dec(.07, 60) + np.sin(2 * np.pi * 700 * T(.07)) * dec(.07, 50)) * .7
    if n == 'riser': d = 1.5; return (sweep(180, 900, d) * .18 + hp(swell_noise(d, 900, 6000, .9), 300) * .7) * np.linspace(0, 1, int(d * SR)) ** 1.4
    if n == 'trombone':  # sad "wah wah waaah"
        o = np.zeros(int(1.35 * SR))
        for i, (m, L) in enumerate([(58, .26), (57, .26), (55, .75)]):
            t = T(L); f = hz(m) * (1 + .014 * np.sin(2 * np.pi * 6 * t)) * (1 - .03 * (t / L if i == 2 else 0)); ph = 2 * np.pi * np.cumsum(f) / SR; s = sum(np.sin(k * ph) / k for k in range(1, 8)); w = .35 + .65 * np.sin(np.pi * np.clip(t / L, 0, 1)); s = lp(s, 700) * (1 - w) + lp(s, 2200) * w
            j = int(i * .29 * SR); s = s * env(len(s), .02, .09) * .32; o[j:j + len(s)] += s[:len(o) - j]
        return o
    if n == 'laugh': return babble(1.5, 330, .15)
    if n == 'cheer': d = 1.9; return babble(d, 420, .1, 1.2) * .8 + (lp(noise(d), 3200) - lp(noise(d), 500)) * np.sin(np.pi * T(d) / d) ** .7 * .16
    if n == 'gasp': return hp(swell_noise(.45, 1200, 5200, .8), 700) * .9 + babble(.45, 500, .3) * .4
    if n == 'zap': d = .45; return np.tanh(4 * np.sin(2 * np.pi * np.cumsum(900 + 700 * lp(noise(d), 90) * 12) / SR)) * dec(d, 9) * .4 + hp(noise(d), 3000) * dec(d, 16) * .4
    if n == 'poof': return lp(noise(.35), 1500) * dec(.35, 13) * 1.1 + sweep(500, 160, .35) * dec(.35, 14) * .3
    if n == 'powerup':
        o = np.zeros(int(.75 * SR))
        for i, m in enumerate([60, 64, 67, 72, 76, 79]):
            s = (np.sin(2 * np.pi * hz(m) * T(.3)) + .3 * np.sign(np.sin(2 * np.pi * hz(m) * T(.3)))) * dec(.3, 10) * .3; j = int(i * .06 * SR); o[j:j + len(s)] += s
        return o
    if n == 'squeak': return sweep(1300, 2100, .12) * env(int(.12 * SR), .01, .05) * .4
    if n == 'launch': return sweep(200, 2400, .8, .7) * env(int(.8 * SR), .01, .3) * .35 + swell_noise(.8, 700, 5000, .3) * .8
    if n == 'whistle': return sweep(2200, 500, .6) * env(int(.6 * SR), .02, .04) * .35
    if n == 'heart': d = .5; return np.pad(sweep(75, 45, .14) * dec(.14, 12), (0, int(d * SR) - int(.14 * SR))) * 1.2 + np.pad(sweep(65, 40, .16) * dec(.16, 12), (int(.2 * SR), int(d * SR) - int(.2 * SR) - int(.16 * SR))) * 1.0
    if n == 'drone': t = T(3.2); return (np.sin(2 * np.pi * 55 * t) + .6 * np.sin(2 * np.pi * 58.3 * t) + .3 * np.sin(2 * np.pi * 110.7 * t)) * env(len(t), .4, 1.2) * .33
    if n == 'stinger':
        t = T(1.9); s = sum(np.sin(2 * np.pi * hz(m) * t) + .3 * np.sin(2 * np.pi * 2 * hz(m) * t) for m in (45, 51, 57, 60, 66)); return s * dec(1.9, 2.2) * .2 + np.pad(sfx('boom'), (0, len(t) - int(1.3 * SR)))[:len(t)] * .7
    if n == 'bell':
        t = T(2.6); return sum(a * np.sin(2 * np.pi * 196 * r * t) * np.exp(-t * k) for r, a, k in ((1, .5, 1.3), (2, .4, 1.8), (2.4, .3, 2.4), (3, .2, 3), (4.5, .15, 5), (.5, .4, 1))) * .6
    if n == 'splash': return hp(lp(noise(.7), 4200), 500) * dec(.7, 6) * .9
    if n == 'crack': return hp(noise(.2), 1500) * dec(.2, 30) * 1.1 + sweep(700, 200, .2) * dec(.2, 26) * .5
    if n == 'rumble': d = 2.2; return lp(noise(d), 95) * np.sin(np.pi * T(d) / d) ** .5 * 4.2
    if n == 'creak': d = .7; t = T(d); return np.tanh(3 * np.sin(2 * np.pi * np.cumsum(120 + 90 * np.sin(2 * np.pi * 1.1 * t) + 25 * np.sin(2 * np.pi * 23 * t)) / SR)) * env(len(t), .05, .2) * .16
    if n == 'ding': return np.sin(2 * np.pi * 1318 * T(.9)) * dec(.9, 5) * .45 + np.sin(2 * np.pi * 2637 * T(.9)) * dec(.9, 8) * .2
    if n == 'burp': d = .9; t = T(d); return lp(np.tanh(5 * np.sin(2 * np.pi * np.cumsum(58 + 18 * np.sin(2 * np.pi * 3 * t) + 14 * np.sin(2 * np.pi * 31 * t)) / SR)), 420) * env(len(t), .04, .25) * 1.1
    if n == 'giggle': return babble(1.1, 170, .13) * 1.3
    if n == 'bark': d = .16; return np.tanh(3 * sweep(520, 260, d, .7) + lp(noise(d), 1800)) * env(int(d * SR), .008, .07) * .5
    if n == 'meow': d = .7; t = T(d); f = 520 + 330 * np.sin(np.pi * (t / d) ** .7); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + .6 * np.sin(2 * ph) + .35 * np.sin(3 * ph)) * env(len(t), .06, .25) * .3
    if n == 'snore': d = 1.6; t = T(d); return lp(noise(d), 380) * (np.sin(2 * np.pi * 26 * t) > -.2) * np.sin(np.pi * t / d) * 2.2
    if n == 'twinkle': return sfx('sparkle') * .6
    if n == 'step': return lp(noise(.1), 900) * dec(.1, 45) * 1.1
    if n == 'heal': return np.pad(sfx('sparkle'), (0, int(.4 * SR))) + sum(np.sin(2 * np.pi * hz(m) * T(len(sfx('sparkle')) / SR + .4)[:len(sfx('sparkle')) + int(.4 * SR)]) for m in (60, 64, 67)) * env(len(sfx('sparkle')) + int(.4 * SR), .2, .5) * .1
    if n == 'freeze': d = .8; return hp(noise(d), 4500) * dec(d, 7) * .35 + np.pad(sfx('sparkle'), (0, max(0, int(d * SR) - len(sfx('sparkle')))))[:int(d * SR)] * .8 + sweep(1800, 600, d) * dec(d, 8) * .15
    if n == 'wind': d = 2.6; return swell_noise(d, 300, 1100, .5) * 1.1
    if n == 'sneeze': return np.concatenate([swell_noise(.3, 900, 4200, .85) * .7, (lp(noise(.9), 5200) * dec(.9, 7) * 1.3 + sweep(420, 90, .9, .4) * dec(.9, 6) * .7)])
    if n == 'pluck': return sweep(180, 620, .16, .5) * env(int(.16 * SR), .002, .06) * .8 + lp(noise(.16), 900) * dec(.16, 30)
    raise KeyError(n)


# ---------- music ----------
def pluck(m, d=.5, b=5):
    t = T(d); return (np.sin(2 * np.pi * hz(m) * t) + .5 * np.sin(4 * np.pi * hz(m) * t) * np.exp(-t * 8) + .22 * np.sin(8 * np.pi * hz(m) * t) * np.exp(-t * 18)) * np.exp(-t * b) * env(len(t), .002, .03)


def pad(m, d):
    t = T(d); return sum(np.sin(2 * np.pi * hz(m) * x * t + p) for x, p in ((.997, 0), (1.003, 1), (2, 2))) * env(len(t), d * .25, d * .35) * .3


MOODS = {  # bpm, chords (midi roots + quality), melody density, drums
    'quirky': (126, [(48, 'M'), (45, 'm'), (41, 'M'), (43, 'M')], .75, 1.0),
    'sneaky': (112, [(45, 'm'), (45, 'm'), (41, 'M'), (40, 'M')], .5, .7),
    'spooky': (92, [(45, 'm'), (46, 'M'), (45, 'm'), (44, 'd')], .32, .35),
    'sad': (84, [(45, 'm'), (41, 'M'), (48, 'M'), (43, 'M')], .4, .12),
    'epic': (132, [(45, 'm'), (41, 'M'), (48, 'M'), (43, 'M')], .7, 1.2),
    'tense': (120, [(45, 'm'), (44, 'd'), (41, 'M'), (40, 'M')], .4, .9),
    'warm': (104, [(41, 'M'), (43, 'M'), (45, 'm'), (48, 'M')], .6, .5),
}
Q = {'M': (0, 4, 7, 12), 'm': (0, 3, 7, 12), 'd': (0, 3, 6, 12)}


def music(mood, dur, seed):
    bpm, ch, dens, dr = MOODS[mood]; r = np.random.default_rng(seed); q = 60 / bpm / 2; n = int((dur + 3) * SR); L = np.zeros(n); Rr = np.zeros(n)

    def put(s, t, g=1., pan=0.):
        i = int(t * SR)
        if i >= n: return
        s = s[:n - i]; L[i:i + len(s)] += s * g * (1 - max(0, pan)); Rr[i:i + len(s)] += s * g * (1 + min(0, pan))
    motif = [int(r.integers(0, 4)) if r.random() < dens else None for _ in range(8)]; motif[0] = 2
    motif2 = [x if r.random() < .6 else (int(r.integers(0, 4)) if r.random() < dens else None) for x in motif]
    kick = sweep(120, 45, .16, .5) * dec(.16, 16); hat = hp(noise(.04), 6000) * dec(.04, 90); snap = hp(lp(noise(.12), 4000), 900) * dec(.12, 32)
    step, t = 0, 0.
    while t < dur + 1:
        bar = step // 8; root, ql = ch[bar % 4]; s8 = step % 8; tones = [root + x for x in Q[ql]]; mm = motif if bar % 4 < 3 else motif2
        if s8 == 0:
            for x in tones[:3]: put(pad(x + 12, q * 8.4), t, .10 if mood in ('quirky', 'sneaky') else .2)
        if s8 in ((0, 3, 6) if dr > .6 else (0, 4)): put(pluck(root - 12 if root > 44 else root, .4, 6), t, .55)
        if mm[s8] is not None: put(pluck(tones[mm[s8]] + 24, .5, 7 if dr > .5 else 3), t, .30, .35 if s8 % 2 else -.35)
        if dr > .3 and s8 in (0, 4): put(kick, t, .55 * min(1, dr))
        if dr > .6 and s8 in (2, 6): put(snap, t, .30 * dr)
        if dr > .3: put(hat, t, .10 * dr * (1.5 if s8 % 2 else 1), .2)
        t += q * (1.08 if step % 2 == 0 and mood in ('quirky', 'sneaky') else .92 if mood in ('quirky', 'sneaky') else 1); step += 1
    return np.stack([L, Rr], 1)


def main():
    tdir, info, mood, out = sys.argv[1:5]
    info = json.load(open(info)); tm = json.load(open(f'{tdir}/timing.json')); dur = info['frames'] / 30; n = int(dur * SR)
    v, vs = sf.read(f'{tdir}/voice.wav'); m = int(len(v) * SR / vs); v = np.interp(np.arange(m) * vs / SR, np.arange(len(v)), v); v = v[:n]; voice = np.zeros(n); voice[:len(v)] = v
    voice = voice + .35 * hp(voice, 2600)                     # presence
    mu = music(mood, dur, sum(map(ord, mood)) + n % 97)[:n]; mu /= np.abs(mu).max()
    # duck the music under speech, and cut it at 'stopmusic' cues
    a = np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same'); duck = 1 - .5 * np.clip(a / .05, 0, 1); gate = np.ones(n)
    fx = np.zeros((n + SR * 4, 2))
    for c in info['cues']:
        i = max(0, int(c['t'] * SR))
        if c['n'] == 'stopmusic':
            f = int(.12 * SR); gate[i:] = 0; gate[i:i + f] = np.linspace(1, 0, f)[:len(gate[i:i + f])]; continue
        if c['n'] == 'startmusic': gate[i:] = 1; continue
        s = sfx(c['n']) * c['v'] * .5; p = rng.uniform(-.2, .2); fx[i:i + len(s), 0] += s[:len(fx) - i] * (1 - max(0, p)); fx[i:i + len(s), 1] += s[:len(fx) - i] * (1 + min(0, p))
    mix = voice[:, None] * 1.5 + mu * (duck * gate)[:, None] * .26 + fx[:n]
    e = int(.15 * SR); mix[-e:] *= np.linspace(1, 0, e)[:, None]
    sf.write(out, np.tanh(mix * 1.05) * .97, SR)


if __name__ == '__main__': main()
