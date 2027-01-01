#!/bin/bash
# go.sh : full-quality render, four processes, resumable. Each process takes every 4th missing frame of a shot.
S=/tmp/claude-0/s/981978647391/scratchpad; cd "$(dirname "$0")"
printf '%s\n' ${1:-end hook shape empty blade fan wave test case} | xargs -P4 -I{} bash -c 'nice -n 5 '$S'/bl/bin/python scene.py {} --w 540 --spp 4 --threads 1 2>&1 | grep -E "s/frame|Error|line "'
