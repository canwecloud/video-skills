#!/bin/bash
# v2/go.sh [shots] : full-quality 3D frames, four processes, resumable
S=/tmp/claude-0/s/981978647391/scratchpad; cd "$(dirname "$0")"
for n in ${1:-hook end parts wave case shape fan blade empty test}; do for p in 0 1; do echo "$n $p/2"; done; done | xargs -P4 -L1 bash -c 'nice -n 5 '$S'/bl/bin/python scene.py $0 --part $1 --w 720 --spp 3 --threads 1 2>&1 | grep -E "s/frame|Error|line "'
