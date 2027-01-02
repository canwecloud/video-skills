#!/bin/bash
# finish.sh PICTURE.mp4 MIX.wav OUT.mp4 : joins picture and sound for Instagram
ffmpeg -y -v error -i "$1" -i "$2" -vf "noise=alls=3:allf=t" -c:v libx264 -preset medium -crf 19 -maxrate 12M -bufsize 20M -profile:v high -level 4.2 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$3"
