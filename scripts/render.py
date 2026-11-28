#!/usr/bin/env python3
"""Render one vertical ToonSprout episode.

render.py SRC SRT START END TITLE "PART n of N" "Hook|line 2" "Credit line" OUT.mp4
          [--part n --total N] [--cover cover.png] [--next-label "Part 3"]

Layout (1080x1920, 24 fps, H.264 <= 3.5 Mbps so files stay under 100 MB):
  * cover.png (from scripts/cover.py) as the first 3 frames (0.125 s). TikTok uses
    the first frame as the default cover and Buffer's thumbnailOffset=0 points at it,
    so the profile grid shows the branded cover. Too short for viewers to notice.
  * blurred full-frame background, picture in the middle, title + part label at the top
  * hook text for the first 3.5 s (follow-the-story question/threat)
  * burned-in dialogue subtitles (empty SRT for no-dialogue films)
  * thin yellow progress bar at the bottom (people stay when they can see the end)
  * follow nudge at the halfway mark for 3 s: "Follow so you don't miss Part n+1"
  * 2.5 s cliffhanger end card on the frozen last frame:
      "TO BE CONTINUED..." + "FOLLOW for PART n+1"  (finale: "THE END" + "FOLLOW for a new story every day")
  * credit line at the very bottom the whole time
"""
import argparse, subprocess, tempfile, re

ap = argparse.ArgumentParser()
for a in ['src', 'srt', 'start', 'end', 'title', 'part_label', 'hook', 'credit', 'out']:
    ap.add_argument(a)
ap.add_argument('--part', type=int)
ap.add_argument('--total', type=int)
ap.add_argument('--cover', help='PNG from scripts/cover.py to use as the first frames')
ap.add_argument('--next-label', help='override the end-card text, e.g. "Part 3"')
ap.add_argument('--endcard', type=float, default=2.5)
A = ap.parse_args()
start, end = float(A.start), float(A.end)
D = end - start
if A.part is None:   # parse "PART 2 of 5"
    m = re.search(r'(\d+)\D+(\d+)', A.part_label)
    A.part, A.total = (int(m.group(1)), int(m.group(2))) if m else (1, 1)
final = A.part >= A.total

def ts(x):
    h, m, r = x.split(':'); s, ms = r.split(','); return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
def ass(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f"{h}:{m:02d}:{s:05.2f}"

ev = []
txt = open(A.srt).read().replace('\r', '').strip()
for b in (txt.split('\n\n') if txt else []):
    L = b.split('\n')
    if len(L) < 3: continue
    a, c = [ts(x) for x in L[1].split(' --> ')]
    if c <= start or a >= end: continue
    a = max(a, start) - start; c = min(c, end) - start
    ev.append(f"Dialogue: 0,{ass(a)},{ass(c)},Main,,0,0,0,," + '\\N'.join(L[2:]))
d = tempfile.mkdtemp()
open(f'{d}/s.ass', 'w').write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Inter,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,5,0,2,70,70,520,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(ev) + '\n')

nxt = A.next_label or f'Part {A.part + 1}'
texts = {
    'title': A.title, 'part': A.part_label, 'hook': A.hook.replace('|', '\n'), 'credit': A.credit,
    'nudge': 'Follow for a new story every day' if final else f"Follow so you don't miss {nxt}",
    'end1': 'THE END' if final else 'TO BE CONTINUED...',
    'end2': 'FOLLOW for a new' if final else 'FOLLOW for',
    'end3': 'story every day' if final else nxt.upper(),
    'end4': 'Tap + on our profile picture  →',
}
for k, v in texts.items():
    open(f'{d}/{k}.txt', 'w').write(v)

F = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
mid = round(D * 0.5, 2)
from PIL import ImageFont
def fit(text, path, size, maxw=1000):
    while size > 40 and ImageFont.truetype(path, size).getlength(max(text.split('\n'), key=len)) > maxw:
        size -= 2
    return size
title_fs = fit(A.title, FB, 92)
hook_fs = fit(texts['hook'], F, 72, 960)
# credit: one line if it fits at 26 px, else split into two lines at a sentence/comma break
cr = A.credit
if ImageFont.truetype(F, 26).getlength(cr) > 1000:
    cuts = [m.end() for m in re.finditer(r'[.,;)] ', cr)] or [len(cr) // 2]
    k = min(cuts, key=lambda c: abs(c - len(cr) / 2))
    cr = cr[:k].strip() + '\n' + cr[k:].strip()
open(f'{d}/credit.txt', 'w').write(cr)
credit_fs = fit(cr, F, 26, 1000)
E0 = round(D, 3)
endon = f"enable='gte(t,{E0})'"
fc = (
    f"[0:v]split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg];"
    f"[b]scale=1500:-2,crop=1080:ih[fg];[bg][fg]overlay=0:(H-h)/2-80,ass={d}/s.ass,"
    f"setsar=1,fps=24,tpad=stop_mode=clone:stop_duration={A.endcard}[base];"
    f"color=c=0xFFD54A:s=1080x12:r=24[bar];"
    f"[base][bar]overlay=x='-W+W*min(t/{E0},1)':y=H-12:shortest=1,"
    f"drawtext=fontfile={FB}:textfile={d}/title.txt:fontsize={title_fs}:fontcolor=white:borderw=5:bordercolor=black:x=(w-tw)/2:y=220,"
    f"drawtext=fontfile={F}:textfile={d}/part.txt:fontsize=56:fontcolor=0xFFD54A:borderw=4:bordercolor=black:x=(w-tw)/2:y=338,"
    f"drawtext=fontfile={F}:textfile={d}/hook.txt:fontsize={hook_fs}:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=24:line_spacing=12:x=(w-tw)/2:y=1330:enable='lt(t,3.5)',"
    f"drawtext=fontfile={F}:textfile={d}/nudge.txt:fontsize=50:fontcolor=black:box=1:boxcolor=0xFFD54A:boxborderw=22:x=(w-tw)/2:y=1220:enable='between(t,{mid},{mid + 3})',"
    f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.62:t=fill:{endon},"
    f"drawtext=fontfile={FB}:textfile={d}/end1.txt:fontsize=96:fontcolor=white:borderw=6:bordercolor=black:x=(w-tw)/2:y=640:{endon},"
    f"drawtext=fontfile={FB}:textfile={d}/end2.txt:fontsize=84:fontcolor=black:box=1:boxcolor=0xFFD54A:boxborderw=26:x=(w-tw)/2:y=860:{endon},"
    f"drawtext=fontfile={FB}:textfile={d}/end3.txt:fontsize=120:fontcolor=0xFFD54A:borderw=6:bordercolor=black:x=(w-tw)/2:y=1010:{endon},"
    f"drawtext=fontfile={F}:textfile={d}/end4.txt:fontsize=46:fontcolor=white:x=(w-tw)/2:y=1210:{endon},"
    f"drawtext=fontfile={F}:textfile={d}/credit.txt:fontsize={credit_fs}:fontcolor=white@0.75:line_spacing=6:x=(w-tw)/2:y=h-50-th,format=yuv420p[main];"
    f"[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5,afade=t=out:st={max(D - 0.8, 0):.2f}:d=0.8,apad=whole_dur={D + A.endcard:.3f}[amain]"
)
inputs = ['-ss', str(start), '-t', f'{D:.3f}', '-i', A.src]
if A.cover:
    inputs += ['-loop', '1', '-t', '0.125', '-framerate', '24', '-i', A.cover]
    fc += (f";[1:v]scale=1080:1920,setsar=1,fps=24,format=yuv420p[cov];"
           f"anullsrc=r=48000:cl=stereo,atrim=duration=0.125[asil];"
           f"[cov][asil][main][amain]concat=n=2:v=1:a=1[v][aout]")
else:
    fc += ";[main]null[v];[amain]anull[aout]"
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc,
                '-map', '[v]', '-map', '[aout]', '-dn', '-map_chapters', '-1',
                '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-maxrate', '3500k', '-bufsize', '7000k',
                '-profile:v', 'high', '-r', '24', '-c:a', 'aac', '-b:a', '160k', '-ac', '2',
                '-movflags', '+faststart', A.out], check=True)
print(A.out, 'ok')
