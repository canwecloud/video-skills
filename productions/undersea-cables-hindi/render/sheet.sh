#!/bin/bash
# sheet.sh out.jpg t1 t2 ... : render stills and tile them
o=$1; shift; node still.cjs "$@" 2>&1 | grep -iE "err" ; ins=""; lay=""; i=0; for t in "$@"; do f=$(printf "stills/s_%.2f.jpg" $t); ins="$ins -i $f"; lay="$lay$((i*1080))_0|"; i=$((i+1)); done
ffmpeg -v error -y $ins -filter_complex "xstack=inputs=$#:layout=${lay%|},scale=$(( $# * 360 )):-1" -frames:v 1 stills/$o
