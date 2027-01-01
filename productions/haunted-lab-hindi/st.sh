#!/bin/bash
# st.sh out.jpg "shot:0.2,0.8" ... : preview stills, tiled
S=/tmp/claude-0/s/981978647391/scratchpad; o=$1; shift; D=$(mktemp -d $S/st.XXXX)
printf '%s\n' "$@" | xargs -P4 -I{} bash -c 'x={}; '$S'/bl/bin/python scene.py ${x%%:*} --stills ${x#*:} --w 360 --spp 10 --out '$D' 2>&1 | grep -E "Error|s/frame|line "'
$S/bl/bin/python $S/sheet.py $S/$o $(for x in "$@"; do ls $D/${x%%:*}_*.jpg; done)
