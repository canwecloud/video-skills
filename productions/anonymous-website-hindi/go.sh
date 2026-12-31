#!/bin/bash
# go.sh : full-quality render, four shots at a time. Resumable.
S=/tmp/claude-0/s/981978647391/scratchpad; cd "$(dirname "$0")"
printf '%s\n' ${1:-onion domain truth track photo server hook end four} | xargs -P4 -I{} bash -c 'nice -n 5 '$S'/bl/bin/python scene.py {} --w 576 --spp 9 2>&1 | grep -E "s/frame|Error"'
