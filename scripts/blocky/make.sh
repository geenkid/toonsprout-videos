#!/bin/bash
# Build one episode: ./make.sh ep1 OUT.mp4 [workers]
# Needs: node + playwright, `npm i` here, PY (python with numpy soundfile onnxruntime phonemizer espeakng-loader), KOKORO (model folder, see README)
set -euo pipefail
cd "$(dirname "$0")"; EP=$1; OUT=$2; W=${3:-4}; PY=${PY:-python3}; KOKORO=${KOKORO:?set KOKORO to the voice model folder}; T=${TMPDIR:-/tmp}/blocky_$EP
rm -rf "$T"; mkdir -p "$T"
node render.mjs lines "$EP" "$T/lines.json"
"$PY" narrate.py "$T/lines.json" "$KOKORO" "$T"
node render.mjs frames "$EP" "$T/timing.json" "$T/f" "$W"
MOOD=$(node -e "import('./episodes/$EP.js').then(m=>console.log(m.default.music))")
"$PY" audio.py "$T" "$T/f/info.json" "$MOOD" "$T/mix.wav"
ffmpeg -v error -y -framerate 30 -i "$T/f/%05d.jpg" -i "$T/mix.wav" -af "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,alimiter=limit=0.78:level=false" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset medium -crf 19 -maxrate 12M -bufsize 24M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart "$OUT"
echo "$OUT"
