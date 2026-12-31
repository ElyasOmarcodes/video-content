import numpy as np,subprocess as sp,soundfile as sf
R='snd/raw/';SR=48000;N=66*SR;C={};O=np.zeros((N,2),np.float32)
def load(i):
    if i not in C:C[i]=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f'{R}{i}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
    return C[i]
def rate(x,r):
    n=int(len(x)/r);p=np.arange(n)*r;i=np.minimum(p.astype(int),len(x)-2);f=(p-i)[:,None];return x[i]*(1-f)+x[i+1]*f
def put(x,t,db):# db = peak level
    k=int(t*SR);x=x[max(0,-k):];k=max(0,k);x=x[:N-k];O[k:k+len(x)]+=x*10**(db/20)/max(1e-6,np.abs(x).max())
def hit(i,t,db,r=1,st=0,d=None):
    x=rate(load(i),r)[int(st*SR):];x=x[:int(d*SR)].copy() if d else x.copy();f=min(len(x)//4,4800);x[-f:]*=np.linspace(1,0,f)[:,None]
    e=np.abs(x).max(1);q=np.argmax(e>e.max()*.35);put(x,t-min(q/SR,.5),db)
def bed(i,pts,r=1,st=0):# pts: (time, rms dB)
    x=rate(load(i)[int(st*SR):],r);xf=SR;y=x.copy()
    while len(y)<N:
        w=np.linspace(0,1,xf)[:,None];y=np.concatenate([y[:-xf],y[-xf:]*(1-w)+x[:xf]*w,x[xf:]])
    y=y[:N];t=np.arange(N)/SR;g=10**(np.interp(t,[p[0] for p in pts],[p[1] for p in pts])/20)/np.sqrt((y**2).mean());O[:]+=(y*g[:,None]).astype(np.float32)
o=-80
bed(1238,[(0,-27),(6,-31),(15.5,-36),(17.5,-48),(56,-48),(57.4,-29),(66,-27)],st=8)
bed(2658,[(0,-37),(6,-30),(9,-28),(16,-31),(18.5,-46),(52,-46),(54,-33),(66,-34)])
bed(2504,[(0,o),(16.6,o),(18.5,-35),(24,-33),(29,-32),(41,-31),(46,-31),(52,-33),(54.5,-50),(56,o)],r=.8)
bed(2132,[(0,o),(47.6,o),(49,-34),(52,-34),(54,-36),(56.6,-60),(57,o)])
# blades passing the tower: 3 per turn at 22 rpm
for k in range(8): hit(1461,.7+k*.905,-21+min(k,6)*.6,r=.42)
for k in range(9): hit(1461,57.6+k*.905,-24,r=.42)
for t,i,db,r in[(8.3,2632,-13,.6),(14.4,2632,-15,.7),(19.9,1492,-13,.8),(25.9,2632,-17,.7),(29.9,1492,-16,.9),(35.9,1492,-14,.8),(41.6,2632,-15,.7),(52.4,1492,-14,.7),(56.6,1474,-10,.8)]: hit(i,t,db,r)
# the glowing cut
for t,d in[(9.0,1.2),(16.7,2.3),(20.6,1.5),(27.0,1.9),(30.0,1.2),(46.0,1.8),(52.6,1.4)]: hit(2596,t+.2,-19,r=2.2/max(1.2,d)*.9)
# labels
for t in[10.9,11.6,18.7,18.9,19.1,22.3,24.1,31.5,32.0,32.5,37.3,38.0,42.0,42.8,48.6,49.3,54.2]: hit(2582,t+.08,-20,r=1.25)
for t in[34.35,39.25]: hit(1143,t,-11,r=1.15,d=2.6);hit(2350,t+.05,-19)
# tooth contact in the slow gear views
rng=np.random.default_rng(4)
def ticks(a,b,f,db):
    t=a
    while t<b: hit(2858 if rng.random()<.5 else 2856,t,db+rng.uniform(-3,1),r=rng.uniform(.75,.95),d=.18);t+=1/f*rng.uniform(.97,1.03)
ticks(30.4,35.3,2.8,-24);ticks(36.8,41.0,3.4,-25)
hit(2602,48.0,-19,d=3)
sf.write('snd/fx.wav',O,SR);print('peak',20*np.log10(np.abs(O).max()));m=len(O)//SR//3
for k in range(0,66,3): print(k,round(20*np.log10(np.sqrt((O[k*SR:(k+3)*SR]**2).mean())+1e-9),1),end=' | ')
