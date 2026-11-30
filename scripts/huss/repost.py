#!/usr/bin/env python3
"""ToonSprout repost of an @larpniverse 'In this town' animation (animation + voice used
with the creator's permission): upscale to 1080x1920, credit line, 1.6 s follow end card.
usage: repost.py SOURCE.mp4 OUT.mp4"""
import subprocess, sys
F = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
src, out = sys.argv[1:3]
d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
E = 1.6
end = f"enable='gte(t,{d:.3f})'"
vf = (f"[0:v]scale=1080:1920:flags=lanczos,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration={E},"
      f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.55:t=fill:{end},"
      f"drawtext=fontfile={F}:text='follow @toonsprout0':fontsize=84:fontcolor=white:borderw=9:bordercolor=black:x=(w-tw)/2:y=820:{end},"
      f"drawtext=fontfile={F}:text='for more huss stories':fontsize=84:fontcolor=0xFFDE00:borderw=9:bordercolor=black:x=(w-tw)/2:y=930:{end},"
      f"drawtext=fontfile={FB}:text='animation and voice\\: @larpniverse (used with permission)':fontsize=28:fontcolor=white@0.9:borderw=2:bordercolor=black@0.7:x=(w-tw)/2:y=h-70[v];"
      f"[0:a]apad=pad_dur={E},aresample=44100[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", vf, "-map", "[v]", "-map", "[a]", "-t", f"{d + E:.3f}",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
print(out, round(d + E, 2))
