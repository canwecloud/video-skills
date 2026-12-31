#!/usr/bin/env bash
# still.sh OUT "t1 t2 .."  half-size test pictures at these seconds, four at a time, and a sheet with captions
set -e; O=$1; mkdir -p "$O"; F=(); for t in $2; do F+=("$(python3 -c "print(round($t*30))")"); done
for j in 0 1 2 3; do L=; for ((i=j;i<${#F[@]};i+=4)); do L+="${F[i]},"; done; [ -n "$L" ] && { timeout 110 "$KIT/.venv/bin/python" reel.py "$O" 50 24 1 "${L%,}" 2>&1 | grep -E "Error|error:|line " || true; } & done; wait
"$KIT/.venv/bin/python" "$KIT/scripts/sheet.py" "$O" "$O.jpg" --words words.json --pages pages.txt --cols 8
