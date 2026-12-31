#!/bin/bash
# st.sh "s01@.2,.7 ..." [w h n]: render looks and tile them into view/sheet.jpg
cd "$(dirname "$0")"; rm -f view/st/*.jpg; node stills.js "$@"; ../../v/bin/python - <<'P'
import cv2,glob,numpy as np
f=sorted(glob.glob('view/st/*.jpg')); I=[cv2.putText(cv2.imread(x),x[8:-4],(6,18),0,.5,(0,255,255),1) for x in f]; n=min(len(I),6); I+=[I[0]*0]*((-len(I))%n); cv2.imwrite('view/sheet.jpg',np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,90])
P
