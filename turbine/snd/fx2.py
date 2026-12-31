import numpy as np,subprocess as sp,soundfile as sf
R='snd/raw/';SR=48000;N=101*SR;C={};O=np.zeros((N,2),np.float32)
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
bed(1238,[(0,-27),(7,-31),(25,-35),(42,-36),(44,-44),(52,-44),(53,-28),(57,-28),(58,-46),(84,-46),(85.2,-30),(87.5,-36),(101,-44)],st=8)
bed(2658,[(0,-36),(7,-30),(19,-29),(20,-24),(24.5,-25),(26,-32),(42,-33),(44,-40),(52,-40),(52.8,-36),(57.5,-36),(58.5,-46),(83,-46),(85,-36),(88,-28),(89.5,-19),(91.5,-20),(93.5,-30),(96,-40),(101,-44)])
bed(2504,[(0,o),(42.5,o),(44,-35),(51.7,-33),(52.5,o),(57.6,o),(58.6,-36),(66,-35),(66.8,-29),(70,-29),(72.4,-37),(83,-38),(84.5,o)],r=.8)
bed(2132,[(0,o),(74,o),(75.5,-38),(79.4,-34),(82.6,-32),(84.4,-36),(85.4,-56),(86,o)])
# blades going round in the outside views
for k in range(7): hit(1461,.7+k*.905,-22+min(k,6)*.6,r=.42)
for k in range(7): hit(1461,19.2+k*.905,-25,r=.42)
for k in range(3): hit(1461,87.3+k*.8,-22,r=.45)
for t,i,db,r in[(7.0,2632,-15,.6),(10.7,2632,-17,.7),(19.0,1492,-16,.8),(25.4,1474,-16,.8),(28.2,2632,-15,.7),(31.8,1492,-14,.8),(41.2,2632,-13,.7),(52.2,1474,-9,.8),(57.3,1474,-9,.9),(63.9,2632,-18,.9),(64.9,2632,-18,1.),(65.8,2632,-18,1.1),(72.0,1492,-15,.8),(84.8,1474,-10,.75),(87.0,1474,-11,.8),(94.0,1492,-13,.7)]: hit(i,t,db,r)
for t,d in[(28.5,1.2),(42.3,2.),(44.7,1.4),(66.3,1.3),(72.5,1.5)]: hit(2596,t+.2,-20,r=2.2/max(1.2,d)*.9)
# the three secrets, drawn long
for t in[11.78,25.37,31.71]: hit(1143,t+.05,-10,r=1.1,d=2.4);hit(2350,t+.35,-17)
for t in[51.6,91.83]: hit(1143,t,-13,r=.9,d=2.2)
for i,t in enumerate([1.95,14.35,20.0,26.25,29.25,30.05,36.05,36.85,43.25,43.35,43.95,47.25,49.65,54.05,54.75,59.35,60.55,64.4,65.25,66.05,67.05,67.25,68.45,74.25,76.05,80.35,83.35]): hit(2582,t+.06,-21,r=1.25)
hit(2602,1.95,-20,d=2.6);hit(2350,4.5,-17);hit(2350,68.6,-15);hit(2350,80.3,-18);hit(2350,85.6,-17)
rng=np.random.default_rng(4)
def ticks(a,b,f,db):
    t=a
    while t<b: hit(2858 if rng.random()<.5 else 2856,t,db+rng.uniform(-3,1),r=rng.uniform(.75,.95),d=.18);t+=1/f*rng.uniform(.97,1.03)
ticks(54.6,57.1,9,-25);ticks(58.7,63.6,4,-26);ticks(64.4,66.3,5,-27);ticks(72.8,82.6,1.6,-32)
# end card: portrait, name, button, press
hit(2582,94.15,-15,r=.9);hit(2582,94.7,-20,r=1.3);hit(2582,95.0,-17,r=1.1);hit(2582,96.05,-9,r=.75);hit(2350,96.2,-13)
ticks(95.6,97.5,11,-28)
sf.write('snd/fx.wav',O,SR);print('peak',20*np.log10(np.abs(O).max()))
