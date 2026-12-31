import subprocess as sp,numpy as np,sys,glob,os
from concurrent.futures import ThreadPoolExecutor
def f(p):
    x=np.frombuffer(sp.run(['ffmpeg','-nostdin','-v','error','-i',p,'-vf','scale=108:192','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout,np.uint8).reshape(-1,192,108).astype(np.float32)
    d=np.abs(np.diff(x,axis=0)).mean((1,2)); m=np.median(d)+.25; h=[(i+1,round(float(v),1)) for i,v in enumerate(d) if v>4*m and v>2.2 and (i==0 or v>1.8*d[i-1]) and (i+1>=len(d) or v>1.8*d[i+1])]
    return f'{os.path.basename(p)[:-4]:>6} n{len(x)} mean{x.mean():5.0f} still{int((d<.05).sum()):3d} pops{h}'
with ThreadPoolExecutor(2) as p: print('\n'.join(p.map(f,sorted(glob.glob('clips/*.mp4')))))
