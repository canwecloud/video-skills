#!/bin/bash
# motion/render.sh [shot ...] : index.html -> motion/seg/<shot>.mov (ProRes 4444 + alpha, 60 fps), then motion/overlay.mov. HF=path of the hyperframes CLI
cd "$(dirname "$0")"; export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1; HF=${HF:-"npx hyperframes"}; mkdir -p seg
python3 - > seg/plan.txt <<'P'
import json
t=json.load(open("../timeline.json")); c=[0]+[s["start"]-.12 for s in t["segs"][1:]]+[t["dur"]]; c.insert(6,next(w[1] for s in t["segs"] if s["id"]=="s6" for w in s["words"] if w[0]=="नया")-.12)
c=[round(x*60) for x in c]
for n,a,b in zip("hook case shape empty blade fan parts wave test end".split(),c,c[1:]): print(n,a,b)
P
W=${*:-$(cut -d" " -f1 seg/plan.txt | xargs)}
while read -r n a b <&3; do
  [[ " $W " == *" $n "* ]] || continue
  nice -n 5 $HF render --format mov --fps 60 --workers "${WORKERS:-1}" --start "$(awk "BEGIN{printf \"%.6f\",$a/60}")" --end "$(awk "BEGIN{printf \"%.6f\",$b/60}")" -o "seg/$n.mov" > "seg/$n.log" 2>&1 < /dev/null
  k=$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "seg/$n.mov" | tr -d ,); echo "$n $k frames, expected $((b-a))"
done 3< seg/plan.txt
cut -d' ' -f1 seg/plan.txt | sed "s/.*/file 'seg\/&.mov'/" > list.txt; for f in $(cut -d"'" -f2 list.txt); do [ -e "$f" ] || exit 0; done
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy overlay.mov && ls -la overlay.mov; rm list.txt
