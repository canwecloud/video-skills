#!/bin/bash
# st.sh out.jpg "shot:0.2,0.8" ... : preview stills 360x640 (0..1 = position in the shot), tiled in $S/out.jpg. Waits for the shared render lock.
S=/tmp/claude-0/s/981978647391/scratchpad; o=$1; shift; D=$(mktemp -d $S/st.XXXX); export TEX=$S/tex/package/example/img/
exec 9>$S/render.lock; flock 9
printf '%s\n' "$@" | xargs -P2 -I{} bash -c 'x={}; '$S'/bl/bin/python scene.py ${x%%:*} --stills ${x#*:} --w ${PW:-360} --spp ${SPP:-8} --out '$D' 2>&1 | grep -vE "CUEW|Saved|Deprec|use_nodes" | grep -E "Error|s/frame|line "'
$S/bl/bin/python $S/sheet.py $S/$o $(for x in "$@"; do ls $D/${x%%:*}_*.jpg; done); echo $S/$o
