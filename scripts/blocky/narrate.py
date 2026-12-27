"""Narration for the blocky series: script lines -> voice.wav + word timings.

Uses the open Kokoro-82M voices (Apache 2.0) and a pitch-up resample. No real person's voice is cloned.
Usage: narrate.py LINES.json MODEL_DIR OUT_DIR
LINES.json = [{"v": "pip", "t": "text", "gap": 0.12}, ...]
"""
import json, os, re, sys
import numpy as np
import onnxruntime as ort
import soundfile as sf
import espeakng_loader
from phonemizer.backend import EspeakBackend
from phonemizer.backend.espeak.wrapper import EspeakWrapper

EspeakWrapper.set_library(espeakng_loader.get_library_path())
EspeakWrapper.set_data_path(espeakng_loader.get_data_path())

SR = 24000
HOP = 600            # samples per duration unit
FPS = 30
# voice file, pitch factor (also speeds up), synthesis speed, gain
CAST = {
    "pip":   ("af_heart", 1.24, 0.98, 1.0),     # narrator / hero
    "brick": ("am_puck", 1.10, 1.05, 1.0),
    "mayor": ("bf_emma", 1.06, 1.0, 1.0),
    "juno":  ("af_nova", 1.20, 1.05, 1.0),
    "wren":  ("af_sky", 1.22, 0.98, 1.0),
    "mom":   ("af_bella", 1.10, 1.0, 1.0),
    "giant": ("am_onyx", 0.80, 1.05, 1.25),
    "ash":   ("am_michael", 1.30, 1.0, 1.0),
    "moe":   ("bm_george", 0.82, 1.05, 1.2),
    "dot":   ("af_bella", 1.34, 0.95, 1.0),     # tiny girl on the leaf, narrates ep 16
    "crowd": ("af_nova", 1.15, 1.0, 1.0),
}
WEAK = {"a": "ɐ", "an": "ɐn", "the": "ðə", "to": "tə", "of": "əv", "and": "ænd", "in": "ɪn", "on": "ɔn", "at": "æt",
        "for": "fɔɹ", "it": "ɪt", "is": "ɪz", "was": "wʌz", "as": "æz", "that": "ðæt", "my": "maɪ", "his": "hɪz",
        "her": "hɜɹ", "were": "wɜɹ", "from": "fɹʌm", "with": "wɪð", "i": "aɪ", "he": "hiː", "she": "ʃiː", "you": "juː"}
SAY = {"9": "nine"}

_be = EspeakBackend("en-us", with_stress=True, preserve_punctuation=False)


def phon(word, first=False):
    core = re.sub(r"[^\w']", "", word)
    tail = "".join(c for c in word[-3:] if c in ".,!?;:…")
    tail = "…" if tail.startswith("..") else tail[:1]
    low = core.lower()
    if low in WEAK and not tail:
        p = WEAK[low]
    else:
        p = " ".join(re.sub(r"[-]", " ", x) for x in _be.phonemize([SAY.get(low, core)], strip=True))
        for a, b in (("ɚ", "əɹ"), ("r", "ɹ"), ("x", "k"), ("ɬ", "l"), ("_", "")):
            p = p.replace(a, b)
        p = p.replace(" ", "")
    return p + tail


def synth(sess, vocab, styles, text, speed):
    words = text.split()
    ids, owner = [0], [-1]
    for i, w in enumerate(words):
        if i:
            ids.append(vocab[" "]); owner.append(-1)
        for c in phon(w):
            if c in vocab:
                ids.append(vocab[c]); owner.append(i)
    ids.append(0); owner.append(-1)
    style = styles[min(len(ids) - 2, len(styles) - 1)][None]
    wav, dur = sess.run(None, {"input_ids": np.array([ids], np.int64), "style": style.astype(np.float32),
                               "speed": np.array([speed], np.float32)})
    wav, dur = wav[0], dur[0]
    ends = np.cumsum(dur) * HOP
    starts = ends - dur * HOP
    spans = []
    for i, w in enumerate(words):
        k = [j for j, o in enumerate(owner) if o == i]
        spans.append([starts[k[0]] / SR, ends[k[-1]] / SR])
    return wav, words, spans


def main():
    lines = json.load(open(sys.argv[1])); md = sys.argv[2]; out = sys.argv[3]
    vocab = json.load(open(f"{md}/tokenizer.json"))["model"]["vocab"]
    sess = ort.InferenceSession(f"{md}/model.onnx", providers=["CPUExecutionProvider"])
    voices, track, res, t = {}, [], [], 0.0
    for ln in lines:
        vf, pitch, speed, gain = CAST[ln["v"]]
        if vf not in voices:
            voices[vf] = np.fromfile(f"{md}/{vf}.bin", np.float32).reshape(-1, 256)
        wav, words, spans = synth(sess, vocab, voices[vf], ln["t"], speed * ln.get("sp", 1))
        # pitch up by resampling (fractional index interpolation)
        n = int(len(wav) / pitch)
        wav = np.interp(np.arange(n) * pitch, np.arange(len(wav)), wav)
        spans = [[a / pitch, b / pitch] for a, b in spans]
        # trim silence around the line
        loud = np.where(np.abs(wav) > 0.012)[0]
        a, b = max(0, loud[0] - 400), min(len(wav), loud[-1] + 900)
        wav = wav[a:b]; off = a / SR
        rms = np.sqrt(np.mean(wav[np.abs(wav) > 0.02] ** 2))
        wav = np.clip(wav * (0.16 * gain / rms), -0.98, 0.98)
        f = 240; wav[:f] *= np.linspace(0, 1, f); wav[-f:] *= np.linspace(1, 0, f)
        L = len(wav) / SR
        res.append({"v": ln["v"], "t": ln["t"], "start": round(t, 3), "end": round(t + L, 3), "words": [
            {"w": w, "s": round(t + min(L, max(0, s - off)), 3), "e": round(t + min(L, max(0, e - off)), 3)}
            for w, (s, e) in zip(words, spans)]})
        gap = ln.get("gap", 0.17)
        track += [wav, np.zeros(int(gap * SR))]
        t += (len(wav) + int(gap * SR)) / SR
    v = np.concatenate(track)
    os.makedirs(out, exist_ok=True)
    sf.write(f"{out}/voice.wav", v, SR)
    # mouth envelope per video frame
    hop = SR // FPS
    env = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v), hop)])
    env = np.clip(env / (np.percentile(env, 92) + 1e-6), 0, 1)
    json.dump({"dur": round(t, 3), "lines": res, "env": [round(float(x), 2) for x in env]},
              open(f"{out}/timing.json", "w"), ensure_ascii=False)
    print(f"{t:.1f}s, {sum(len(r['words']) for r in res)} words")


main()
