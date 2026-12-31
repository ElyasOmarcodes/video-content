#!/bin/bash
# look.sh DIR "t,t,t" ["t,t,t" ...] : each list in its own browser
cd "$(dirname "$0")"; d=view/$1; shift; mkdir -p $d; for l in "$@"; do NODE_PATH=$(npm root -g) timeout 115 node looks.js $l ${W:-360} ${H:-640} ${N:-2} ${Q:-.35} $d & done; wait
../v/bin/python - $d <<'P'
import cv2,glob,sys,numpy as np
d=sys.argv[1];f=sorted(glob.glob(d+'/*.jpg'));I=[cv2.putText(cv2.imread(x),x.split('/')[-1][:-4],(6,18),0,.5,(0,255,255),1) for x in f];n=min(len(I),6);I+=[I[0]*0]*((-len(I))%n);cv2.imwrite(d+'.png',np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
P
