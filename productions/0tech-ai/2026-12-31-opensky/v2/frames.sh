#!/usr/bin/env bash
# frames.sh OUT SIZE% SAMPLES STEP : clear-background frames, four workers, 12 at a time. Run again after a stop: finished frames are kept.
cd "$(dirname "$0")"; export KIT O=$1 P=$2 S=$3 D=${4:-1}; mkdir -p "$O"
part() { L=; for ((i=$1;i<$1+12*D&&i<1602;i+=D)); do f=$(printf '%s/%04d.png' "$O" "$i"); [ -s "$f" ] && tail -c 12 "$f" | grep -qa IEND || L+="$i,"; done; [ -z "$L" ] || "$KIT/.venv/bin/python" reel.py "$O" "$P" "$S" 1 "${L%,}" 2>&1 | grep --line-buffered -E "RENDER|rror:"; }
export -f part; seq 0 $((12*D)) 1601 | xargs -P 4 -I{} bash -c 'part {}'; echo FINISHED
