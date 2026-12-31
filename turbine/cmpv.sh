#!/bin/bash
# cmpv.sh NAME "t,t" "t,t" : picture + written layer, small
cd "$(dirname "$0")"; d=view/$1; shift; rm -rf $d; mkdir -p $d/o; for l in "$@"; do timeout 110 node looks0.js $l 360 640 2 .35 $d & done; A=$(IFS=,; echo "$*"); timeout 100 node ovl.js pngs "$A" $d/o; wait
../v/bin/python - $d <<'P'
import cv2,glob,sys,numpy as np
d=sys.argv[1];I=[]
for x in sorted(glob.glob(d+'/*.jpg')):
    a=cv2.imread(x).astype(float);k=x.split('/')[-1][:-4];o=cv2.resize(cv2.imread(f'{d}/o/{k}.png',-1),(360,640),interpolation=3).astype(float);m=o[...,3:]/255;I.append(np.pad((a*(1-m)+o[...,:3]*m).clip(0,255).astype('u1'),((0,4),(0,4),(0,0))))
n=6;I+=[I[0]*0]*((-len(I))%n);cv2.imwrite(d+'.png',np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
P
