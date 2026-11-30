#!/usr/bin/env python3
"""ToonSprout 'In this town' storytime: a creator's story audio (used with permission)
re-cut over licensed film footage, with word-by-word captions.
usage: storytime.py SPEC.json SOURCE_VIDEO STORY_AUDIO WORDS.json OUT.mp4
spec: {"credit": "...", "cw": 607, "end": seconds of audio to use,
       "shots": [[audio_t, src_ss, cx], ...]}  (shot runs until the next audio_t)
"""
import json, os, re, subprocess, sys, tempfile
F = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
END_CARD = 1.6

def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def norm(w):
    return re.sub(r"(?i)\bhush\b", "huss", w)

def build_ass(words, end, path, total):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Black,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,9,3,5,60,60,0,1
Style: Huss,Inter Black,150,&H0000DEFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,11,4,5,60,60,0,1
Style: End,Inter Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,9,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ws = [dict(x, w=norm(x["w"])) for x in words if x["s"] < end]
    # chunks: up to 3 words, break on punctuation or long gaps; huss words alone
    chunks, cur = [], []
    for i, x in enumerate(ws):
        clean = re.sub(r"[^\w']", "", x["w"]).lower()
        if clean == "huss":
            if cur: chunks.append(cur); cur = []
            chunks.append([x]); continue
        cur.append(x)
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        if len(cur) >= 3 or re.search(r"[.,!?]$", x["w"]) or not nxt or nxt["s"] - x["e"] > 0.35:
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    lines = []
    for j, c in enumerate(chunks):
        st = c[0]["s"]; en = chunks[j + 1][0]["s"] if j + 1 < len(chunks) else min(c[-1]["e"] + 0.5, end)
        en = min(en, c[-1]["e"] + 0.6)
        texts = [re.sub(r"[^\w'$%]", "", x["w"]).lower() for x in c]
        if len(c) == 1 and texts[0] == "huss":
            lines.append(f"Dialogue: 0,{ass_time(st)},{ass_time(en)},Huss,,0,0,0,,{{\\pos(540,1180)\\fscx70\\fscy70\\t(0,80,\\fscx100\\fscy100)}}HUSS!")
            continue
        key = max(range(len(texts)), key=lambda k: len(texts[k]))
        parts = [("{\\c&H00DEFF&}" + t + "{\\c&HFFFFFF&}") if k == key and len(t) >= 4 else t for k, t in enumerate(texts)]
        lines.append(f"Dialogue: 0,{ass_time(st)},{ass_time(en)},Cap,,0,0,0,,{{\\pos(540,1180)\\fscx85\\fscy85\\t(0,70,\\fscx100\\fscy100)}}" + " ".join(parts))
    lines.append(f"Dialogue: 0,{ass_time(end)},{ass_time(total)},End,,0,0,0,,{{\\pos(540,700)}}follow @toonsprout0\\Nfor more {{\\c&H00DEFF&}}huss{{\\c&HFFFFFF&}} stories")
    open(path, "w").write(head + "\n".join(lines) + "\n")

def main(spec_path, src, audio, words_path, out):
    spec = json.load(open(spec_path)); words = json.load(open(words_path))
    end = spec["end"]; total = end + END_CARD; cw = spec.get("cw", 607); ch = int(cw * 16 / 9) // 2 * 2
    shots = spec["shots"]; tmp = tempfile.mkdtemp(); parts = []
    for i, (t, ss, cx) in enumerate(shots):
        d = (shots[i + 1][0] if i + 1 < len(shots) else total) - t
        p = os.path.join(tmp, f"{i:03d}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", src, "-t", f"{d:.3f}", "-an",
                        "-vf", f"crop={cw}:{ch}:{cx}:0,scale=1080:1920,setsar=1,fps=30",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", p], check=True)
        parts.append(p)
    lst = os.path.join(tmp, "l.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    vid = os.path.join(tmp, "v.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    ass = os.path.join(tmp, "c.ass"); build_ass(words, end, ass, total)
    credit = spec["credit"].replace(":", "\\:").replace("'", "’") + " · voice\\: @larpniverse"
    vf = (f"ass={ass}:fontsdir=/usr/share/fonts/opentype/inter,"
          f"drawtext=fontfile={FB}:text='{credit}':fontsize=24:fontcolor=white@0.85:borderw=2:bordercolor=black@0.6:x=(w-tw)/2:y=h-80")
    af = f"[1:a]atrim=0:{end},afade=t=out:st={end-0.2}:d=0.2,asetpts=PTS-STARTPTS,apad,atrim=0:{total},aresample=44100[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", audio, "-filter_complex", f"[0:v]{vf}[v];{af}",
                    "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
    print(out, total)

if __name__ == "__main__":
    main(*sys.argv[1:6])
