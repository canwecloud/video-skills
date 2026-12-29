#!/bin/bash
cd "$(dirname "$0")"; export PAGE=bento.html FPS=120
for i in 0 1 2 3; do a=$((i*900)); b=$((a+900)); node shot.js range $a $b frames > render_$i.log 2>&1 & done; wait
ls frames | wc -l
