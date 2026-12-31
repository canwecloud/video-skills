#!/usr/bin/env bash
# final.sh OUT [samples]  all 801 full-size frames, four workers, 20 frames at a time. Run again after a stop: finished frames are kept.
cd "$(dirname "$0")"; O=$1; S=${2:-40}; mkdir -p "$O"; export KIT O S
part() { L=; for ((i=$1;i<$1+20&&i<801;i++)); do f=$(printf '%s/%04d.png' "$O" "$i"); [ -s "$f" ] && python3 -c "import sys;d=open(sys.argv[1],'rb').read()[-12:];sys.exit(b'IEND' not in d)" "$f" || L+="$i,"; done; [ -z "$L" ] || "$KIT/.venv/bin/python" reel.py "$O" 100 "$S" 1 "${L%,}" 2>&1 | grep -E "RENDER|rror:" ; }
export -f part; seq 0 20 800 | xargs -P 4 -I{} bash -c 'part {}'; echo FINISHED
