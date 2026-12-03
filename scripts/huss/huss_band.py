#!/usr/bin/env python3
"""Render a ToonSprout "huss huss huss" trend edit from an already-rendered vertical episode
(media/<series>/*_partN.mp4), where the film sits in a band (BAND_Y..BAND_Y+BAND_H) of the 1080x1920
frame. Each shot crops a CW-wide window of that band, scales it to full width and centres it on black,
with the meme text in the black space above/below. Otherwise identical to huss_edit.py.

Original description (huss_edit.py):
Render a ToonSprout "huss huss huss" trend edit.

Cuts licensed film shots to the opening hook of @larpniverse's
"In This Town Everybody Goes Out Partying Except Me" (used with the creator's
permission, see media/huss/LICENSE.md) and adds meme captions.

usage: huss_edit.py SPEC.json SOURCE_VIDEO HOOK_AUDIO OUT.mp4
spec: {"credit": "...", "shots": [{"ss": sec, "dur": sec, "cw": crop_w, "cx": crop_x,
        "cy": crop_y (opt), "text": "...", "text2": "..." (opt), "size": px, "y": px}, ...]}
Shot durations are cut to the hook beats: line 0-1.40, "except me" 1.40-2.33,
then one cut per "huss" (2.36, 2.60, 3.00, 3.22, 3.48), audio ends at 4.33 s.
"""
import json, os, subprocess, sys, tempfile

F = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
HOOK_LEN = 4.33
BAND_Y, BAND_H, CW = 566, 628, 560  # default band (Nov 28+ episodes); spec "band" overrides

def esc(s):
    return s.replace("\\", "\\\\").replace("'", "’").replace(":", "\\:").replace("%", "\\%")

def main(spec_path, src, hook, out):
    spec = json.load(open(spec_path))
    BAND_Y, BAND_H, CW = spec.get("band", [566, 628, 560])
    credit = esc(spec["credit"] + " · sound: @larpniverse")
    tmp = tempfile.mkdtemp()
    parts = []
    for i, s in enumerate(spec["shots"]):
        cw = s.get("cw", CW); sh = int(BAND_H * 1080 / cw) // 2 * 2; top = (1920 - sh) // 2
        txt = f"drawtext=fontfile={F}:text='{esc(s['text'])}':fontsize={s['size']}:fontcolor=white:borderw=10:bordercolor=black:x=(w-tw)/2:y={s['y']}"
        if s.get("text2"):
            txt += f",drawtext=fontfile={F}:text='{esc(s['text2'])}':fontsize={s['size']}:fontcolor=white:borderw=10:bordercolor=black:x=(w-tw)/2:y={s['y'] + int(s['size'] * 1.2)}"
        vf = (f"crop={cw}:{BAND_H}:{s['cx']}:{BAND_Y},scale=1080:{sh},pad=1080:1920:0:{top}:black,setsar=1,fps=30,{txt},"
              f"drawtext=fontfile={FB}:text='{credit}':fontsize=26:fontcolor=white@0.85:borderw=2:bordercolor=black@0.6:x=(w-tw)/2:y=h-90")
        p = os.path.join(tmp, f"{i:02d}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s["ss"]), "-i", src, "-t", str(s["dur"]), "-an",
                        "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", p], check=True)
        parts.append(p)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    vid = os.path.join(tmp, "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid]))
    af = (f"[1:a]atrim=0:{HOOK_LEN},afade=t=out:st={HOOK_LEN - 0.18}:d=0.18,asetpts=PTS-STARTPTS,"
          f"apad,atrim=0:{d},aresample=44100[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", hook, "-filter_complex", af, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
    print(out, round(d, 2), "s")

if __name__ == "__main__":
    main(*sys.argv[1:5])
