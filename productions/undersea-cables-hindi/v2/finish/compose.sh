#!/bin/bash
# finish/compose.sh [out.mp4] : graded picture + text layer + sound -> undersea-cables-v2.mp4
# env: BASE=finish/graded.mkv  TEXT=motion/overlay.mov (or a folder / %05d.png pattern, or "none")  AUDIO=audio/mix.wav  CRF=17  PRESET=slow  FROM=0 LEN= (seconds, for a quick test)
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=${1:-undersea-cables-v2.mp4}; BASE=${BASE:-finish/graded.mkv}; AUDIO=${AUDIO:-audio/mix.wav}; CRF=${CRF:-17}; PRESET=${PRESET:-slow}; FROM=${FROM:-0}; LEN=${LEN:-}
if [ -z "${TEXT:-}" ]; then for f in motion/overlay.mov motion/overlay.webm motion/png motion/frames; do [ -e "$f" ] && TEXT=$f && break; done; fi
[ -n "${TEXT:-}" ] || { echo "no text layer found: set TEXT=... or TEXT=none"; exit 2; }
for f in "$BASE" "$AUDIO"; do [ -e "$f" ] || { echo "missing $f"; exit 2; }; done
N=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$BASE" | tr -d ,)
T=(); [ -n "$LEN" ] && { T=(-t "$LEN"); N=$(awk -v l="$LEN" 'BEGIN{print int(l*60+.5)}'); }
DUR=$(awk -v n="$N" 'BEGIN{printf "%.6f",n/60+.004}')
IN=(-ss "$FROM" "${T[@]}" -i "$BASE" -ss "$FROM" "${T[@]}" -i "$AUDIO")
S709="scale=in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp"
if [ "$TEXT" = none ]; then FC="[0:v]$S709:sws_dither=ed,format=yuv420p[v]"; else
  if [ -d "$TEXT" ]; then
    first=$(ls "$TEXT" | grep -E '\.png$' | sort | head -1); num=$(echo "$first" | grep -oE '[0-9]+' | tail -1); pre=${first%%"$num".png}
    IN+=(-framerate 60 -start_number $((10#$num)) -ss "$FROM" "${T[@]}" -i "$TEXT/$pre%0${#num}d.png")
  elif [[ "$TEXT" == *.webm ]]; then IN+=(-c:v libvpx-vp9 -ss "$FROM" "${T[@]}" -i "$TEXT")   # ffmpeg's own vp9 decoder drops alpha
  elif [[ "$TEXT" == *%*png ]]; then IN+=(-framerate 60 -ss "$FROM" "${T[@]}" -i "$TEXT")
  else IN+=(-ss "$FROM" "${T[@]}" -i "$TEXT"); fi
  # text joins in full chroma, 10 bit, bt709; only then down to 8 bit 4:2:0 with dither, so the gradients stay smooth
  FC="[0:v]$S709,format=yuv444p10le,setpts=PTS-STARTPTS[b];[2:v]format=rgba,fps=60,setpts=PTS-STARTPTS,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuva444p10le[t];[b][t]overlay=format=yuv444p10:alpha=straight:eof_action=pass,$S709:sws_dither=ed,format=yuv420p[v]"
fi
nice ffmpeg -hide_banner -loglevel warning -stats -y "${IN[@]}" -filter_complex "$FC" -map "[v]" -map 1:a -frames:v "$N" -t "$DUR" -r 60 \
  -c:v libx264 -preset "$PRESET" -profile:v high -level 4.2 -pix_fmt yuv420p -crf "$CRF" -maxrate 25M -bufsize 50M -g 120 -keyint_min 30 -bf 3 -aq-mode 3 -aq-strength 0.9 -psy-rd 1.0:0.1 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0 \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart -metadata title="Undersea cables | @canwe.space" "$OUT"
ls -la "$OUT"
