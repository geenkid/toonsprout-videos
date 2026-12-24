#!/usr/bin/env python3
"""ToonSprout repost of an @larpniverse 'In this town' animation (animation + voice used
with the creator's permission): upscale to 1080x1920, add a short follow nudge early in the video and a 1.6 s
follow end card. No in-video credit (Hunter, 2026-11-30).
The early nudge (2026-12-14): only 2-18% of viewers reach the end card, while average watch time is 15-45 s,
so a 3.5 s "follow" banner at 7 s is seen by most viewers.
--plain only scales to 1080x1920 and re-encodes: no banner, no end card, nothing added or cut. Use it for every creator
whose permission record does not say editing is allowed.
usage: repost.py SOURCE.mp4 OUT.mp4 [--plain]"""
import subprocess, sys
F = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
src, out = sys.argv[1:3]
if "--plain" in sys.argv[3:]:
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
    rate = int(min(6_000_000, 90_000_000 * 8 / dur - 160_000))  # GitHub and Windsor refuse files over 100 MB
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", "0:v:0", "-map", "0:a:0",
                    "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", str(rate), "-bufsize", str(2 * rate), "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", out], check=True)
    sys.exit()
d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
E = 1.6
end = f"enable='gte(t,{d:.3f})'"
nudge = "enable='between(t,7,10.5)'"
vf = (f"[0:v]scale=1080:1920:flags=lanczos,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration={E},"
      f"drawtext=fontfile={F}:text='FOLLOW for more huss stories':fontsize=56:fontcolor=white:box=1:boxcolor=0xE0245E@0.92:boxborderw=22:x=(w-tw)/2:y=250:{nudge},"
      f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.55:t=fill:{end},"
      f"drawtext=fontfile={F}:text='follow @toonsprout0':fontsize=84:fontcolor=white:borderw=9:bordercolor=black:x=(w-tw)/2:y=820:{end},"
      f"drawtext=fontfile={F}:text='for more huss stories':fontsize=84:fontcolor=0xFFDE00:borderw=9:bordercolor=black:x=(w-tw)/2:y=930:{end}[v];"
      f"[0:a]apad=pad_dur={E},aresample=44100[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", vf, "-map", "[v]", "-map", "[a]", "-t", f"{d + E:.3f}",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
print(out, round(d + E, 2))
