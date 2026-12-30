#!/usr/bin/env bash
# Shots + voice + music + effects -> one 1080x1920 MP4.
#   make.sh PROJECT_DIR OUT.mp4
# PROJECT_DIR holds shotlist.json, cues.json (see repo-of-the-day/scripts/sound.py) and voice.wav.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"; p="$(cd "$1" && pwd)"; out="$2"
[ -d "$here/engine/node_modules" ] || (cd "$here/engine" && npm i --no-audit --no-fund --ignore-scripts >/dev/null)
node "$here/engine/render.mjs" "$p/shotlist.json" --out "$p/out" &
r=$!
python3 "$here/../repo-of-the-day/scripts/sound.py" --cues "$p/cues.json" --voice "$p/voice.wav" --out "$p/out"
wait $r
ffmpeg -y -v error -i "$p/out/silent.mp4" -i "$p/out/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$out"
echo "made $out"
