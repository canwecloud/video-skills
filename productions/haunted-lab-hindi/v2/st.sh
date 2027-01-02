#!/bin/bash
# v2/st.sh out.jpg "shot:.2,.8" ... : preview stills, tiled into one sheet
S=/tmp/claude-0/s/981978647391/scratchpad; cd "$(dirname "$0")"; O=$S/st2_$$; mkdir -p $O; out=$1; shift
printf '%s\n' "$@" | xargs -P4 -I{} bash -c 'q="{}"; '$S'/bl/bin/python scene.py ${q%%:*} --stills ${q#*:} --w ${W:-432} --spp 3 --threads 1 --out '$O' 2>&1 | grep -E "s/frame|Error|line [0-9]+, in"'
$S/bl/bin/python - $O $out <<'P'
import cv2,glob,sys,numpy as np
f=sorted(glob.glob(sys.argv[1]+"/*.jpg"),key=lambda x:x[-9:]); o=[]
for x in f: im=cv2.resize(cv2.imread(x),(360,640)); im=np.clip(im*1.35,0,255).astype(np.uint8); cv2.putText(im,f"{x.split('/')[-1][:-10]} {int(x[-9:-4])/30:.1f}",(6,630),0,.55,(0,255,255),1,cv2.LINE_AA); o.append(im)
c=6; o+=[o[0]*0]*(-len(o)%c); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[k:k+c]) for k in range(0,len(o),c)]))
P
