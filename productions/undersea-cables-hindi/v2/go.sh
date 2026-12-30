#!/bin/bash
# go.sh "shot shot" [half ranges]: resumable full-quality render; frames already on disk are skipped
S=/tmp/claude-0/s/981978647391/scratchpad; export TEX=$S/tex/package/example/img/
for s in $1; do nice -n 5 $S/bl/bin/python scene.py $s --w 576 --spp 9 2>&1 | grep -E "s/frame|Error:|build"; [ -n "$2" ] && nice -n 5 $S/bl/bin/python scene.py $s --w 576 --spp 9 --half $2 2>&1 | grep -E "half|Error:"; done; true
