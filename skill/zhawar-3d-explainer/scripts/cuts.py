# Hard cuts in a film, and whether each one is allowed.  python3 cuts.py film.mp4 [allowed.txt]
# allowed.txt: one line per wanted cut: "41.0 why it has to be a cut". Every other cut must become a camera move.
import sys,subprocess,numpy as np
f=sys.argv[1];W,H=54,96
r=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H}:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
fps=eval(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=r_frame_rate','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','))
a=np.frombuffer(r,np.uint8).reshape(-1,H,W,3).astype(np.float32)[:,:int(H*.72)]
d=np.r_[0,np.abs(a[1:]-a[:-1]).mean((1,2,3))]
ok=[]
if len(sys.argv)>2:
    for l in open(sys.argv[2],encoding='utf8'):
        if l.strip():ok.append((float(l.split()[0]),l.strip()))
n=0;cut=[]
for i in range(1,len(d)):
    near=np.r_[d[max(1,i-5):i],d[i+1:i+6]];m=np.median(near) if len(near) else 0
    if d[i]>9 and d[i]>3.2*m+3 and d[i]==d[max(0,i-3):i+4].max():
        t=i/fps;w=[x for x in ok if abs(x[0]-t)<.15];cut.append(t);n+=not w;print(f'{t:7.2f} s  cut', 'allowed: '+w[0][1] if w else '<- NOT ALLOWED: join these two places by a camera move')
L=len(d)/fps;print(f'{len(cut)} cuts, {n} without permission, in {L:.0f} s');sys.exit(1 if n else 0)
