#!/bin/bash
# v2/half.sh : true 60 fps frames for the fast moves (photos and stamp, fan parts, lab assembling, figures landing)
S=/tmp/claude-0/s/981978647391/scratchpad; cd "$(dirname "$0")"
for j in "case 299-387" "parts 1513-1573" "parts 1625-1661" "wave 1758-1812" "test 2201-2263"; do for p in 0 1; do echo "$j $p/2"; done; done | xargs -P4 -L1 bash -c 'nice -n 5 '$S'/bl/bin/python scene.py $0 --half $1 --part $2 --w 720 --spp 3 --threads 1 2>&1 | grep -E "s/frame|Error|line "'
