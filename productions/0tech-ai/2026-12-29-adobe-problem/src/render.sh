#!/bin/bash
cd "$(dirname "$0")"; export PAGE=adobe.html FPS=120
for i in 0 1 2 3; do a=$((i*822)); b=$((a+822)); node shot.js range $a $b frames > render_$i.log 2>&1 & done; wait
ls frames | wc -l
