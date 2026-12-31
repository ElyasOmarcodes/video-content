"""Sound of every shot. E[shot] = events [narration second, mixkit id, level dB, options]; the level is the loudest 10 ms of the effect.
options: at (second inside the file that lands on the event time, default its first sound), o/d cut start/length, lp/hp filters, fi/fo fades, sp speed, pan -1..1
bed: [id, average level dB, options] runs under the whole shot. Each shot is rendered to its own stem and cached, so changing one shot redoes one stem.
python sound.py  -> stems in st/, then fx.wav (intro + 49 shots + outro)"""
import numpy as np,subprocess as sp,json,hashlib,os,re,sys
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import butter,sosfilt,resample_poly
D=os.path.dirname(os.path.abspath(__file__)); SR=48000; INTRO=4.5; OUTRO=5.5; END=189.9667
L={m[0]:(float(m[1]),float(m[2])) for m in re.findall(r'(\w+):\[([\d.]+),([\d.]+)\]',open(D+'/../film/shots/list.js').read())}
HUM=[1177,-43,dict(lp=300,o=3)]; ROOM=[1172,-47,{}]; CLOCK=[1072,-47,dict(o=2)]; NIGHT=[2475,-46,dict(o=6,lp=6500)]; WIND=[2658,-41,dict(o=6)]; COLD=[1267,-42,dict(o=2)]
wood=lambda t,l=-20,**k:[t,2933,l,dict(lp=3800,**k)]
step=lambda t,l=-27,**k:[t,3058,l,dict(d=.32,fo=.12,lp=2600,**k)]
E=dict(
 intro=dict(bed=[COLD],ev=[[0.0,1486,-22,dict(fo=1.5)],*[[1.30+i*.085,2933,-27+i,dict(lp=2200,sp=.85+.05*(i%3))] for i in range(6)],[1.75,1143,-13,dict(at=.55)],[1.75,2902,-20,dict(at=.15,fo=2)],[2.4,1489,-27,dict(at=.5)],[4.35,1490,-24,dict(at=.72)]]),
 outro=dict(bed=[COLD],ev=[[.15,1486,-24,dict(fo=1.5)],[1.05,498,-16,{}],[1.5,563,-22,dict(fo=2)]]),
 s01=dict(bed=[HUM],ev=[[.12,498,-19,{}],[1.05,1489,-28,dict(at=.5)],[2.35,565,-22,dict(fo=1.5)]]),
 s02=dict(bed=[HUM],ev=[[4.2,1489,-28,dict(at=.6)],[5.05,2155,-25,dict(lp=1800)],wood(5.42,-17),wood(5.60,-25,sp=1.15),wood(5.74,-30,sp=1.2),[5.45,2299,-20,{}]]),
 s03=dict(bed=[HUM,NIGHT],ev=[wood(8.25,-18),[8.25,2299,-22,{}],[8.5,1530,-27,{}]]),
 s04=dict(bed=[NIGHT],ev=[*[step(10.75+i*.52,-26+i*.2,sp=1+.05*(i%3)) for i in range(5)],[12.0,60,-41,dict(lp=1300,d=3)]]),
 s05=dict(bed=[NIGHT],ev=[*[step(13.95+i*.50,-26-i*1.6,sp=1+.05*(i%3)) for i in range(6)],[15.1,2594,-27,{}],[16.3,2597,-25,{}],[16.95,2585,-20,{}],[16.96,2299,-20,{}]]),
 s06=dict(bed=[WIND],ev=[*[[17.75+i*.45,2161,-30,{}] for i in range(3)],*[step(19.7+i*.46,-25-i*1.5) for i in range(4)]]),
 s07=dict(bed=[HUM],ev=[wood(21.5,-26,sp=1.15),[22.2,1489,-29,dict(at=.6)],wood(23.02,-15,sp=.9),[23.02,2299,-18,{}]]),
 s08=dict(bed=[NIGHT,[364,-31,dict(o=5)]],ev=[]),
 s09=dict(bed=[ROOM,CLOCK],ev=[*[x for i in range(3) for x in ([26.9+i*.55,1530,-29,{}],wood(27.22+i*.55,-24,sp=1.3))],[28.45,2384,-28,{}],wood(28.62,-18,sp=1.2),[28.8,2299,-23,{}]]),
 s10=dict(bed=[ROOM,CLOCK],ev=[[30.55,834,-21,dict(at=.23)],[30.7,191,-26,dict(at=.28,d=1.2,fo=.3)],[31.75,1530,-26,{}],[32.2,2379,-28,dict(d=1.6,fo=.5)],[33.3,1105,-25,{}]]),
 s11=dict(bed=[ROOM,CLOCK],ev=[*[[t+.34,757,-22,dict(lp=2200)] for t in (35.35,36.95,38.35,39.7)],*[[t+.20,2380,-28,{}] for t in (35.35,36.95,38.35,39.7)],[34.75,1104,-28,{}],[37.2,1530,-29,{}]]),
 s12=dict(bed=[ROOM,[1060,-40,{}]],ev=[*[[41.40+i*.235,(1105,1104)[i%2],-22,{}] for i in range(6)],[42.98,2933,-26,dict(lp=1400)]]),
 s13=dict(bed=[WIND],ev=[*[step(44.45+i*.38,-24) for i in range(3)],[45.55,2498,-20,dict(lp=1800)],[45.95,2161,-26,{}],[47.0,2161,-28,{}],[44.3,461,-36,dict(d=3.4,fo=.6,fi=.3)]]),
 s14=dict(bed=[WIND],ev=[*[step(47.98+i*.47,-23,sp=1+.04*(i%2)) for i in range(7)],*[[47.86+(-1.9+i*.98+1.75)/.78-.6,2161,-27,{}] for i in range(1,4)]]),
 s15=dict(bed=[ROOM],ev=[[52.44,1489,-30,dict(at=.6,d=1)],[52.52,757,-13,dict(lp=3000)],[52.52,2299,-15,{}],[53.0,1530,-28,{}]]),
 s16=dict(bed=[ROOM,CLOCK],ev=[*[step(53.95+i*.42,-24-i) for i in range(3)],[55.9,1530,-25,{}],[56.25,2933,-22,dict(lp=1500)],[57.1,1105,-27,{}]]),
 s17=dict(bed=[ROOM,CLOCK],ev=[[58.83,2933,-18,dict(lp=3000)],[58.45,3157,-28,dict(d=1,fo=.3)],*[step(59.2+i*.42,-24-i*2) for i in range(3)],[60.05,194,-26,dict(at=.59,lp=1500)]]),
 s18=dict(bed=[ROOM,CLOCK],ev=[[61.35,1530,-25,{}],[61.75,2933,-23,dict(lp=1500)],[62.75,3158,-27,dict(lp=5000)],[63.2,1993,-31,{}],[63.35,3157,-30,dict(d=.9,fo=.3)]]),
 s19=dict(bed=[ROOM,CLOCK],ev=[x for i in range(7) for x in ([65.2+i*.62+.12,2389,-29,dict(d=.5,fo=.2)],[65.2+i*.62+.50,2933,-22,dict(lp=1700,sp=1.1)],[65.2+i*.62+.50,2384,-26,{}])]),
 s20=dict(bed=[HUM],ev=[[70.2,400,-31,dict(d=2.2,fo=.8)],[71.45,3157,-22,{}],[72.2,400,-26,dict(d=1.2,fo=.4)],[73.0,2958,-15,dict(at=.05,fo=2,d=3)],[73.55,1703,-23,dict(at=1.0,o=.6,d=3,fo=1.5)]]),
 s21=dict(bed=[ROOM,CLOCK],ev=[x for i in range(4) for x in ([74.6+i*1.55+.12,1530,-27,{}],[74.6+i*1.55+.775,757,-19,dict(lp=2800)],[74.6+i*1.55+1.15,2380,-27,{}],[74.6+i*1.55+1.5,2933,-28,dict(lp=1500)])]),
 s22=dict(bed=[WIND,[364,-35,dict(o=30)]],ev=[[81.6,2653,-32,dict(d=2.5,fo=.8,lp=5000)],[83.2,1986,-40,dict(lp=1500,d=1.2,fo=.4)]]),
 s23=dict(bed=[ROOM],ev=[[85.55,2933,-20,dict(lp=1600)],[84.85,1105,-26,{}],[85.8,1063,-24,dict(d=2.0,fo=.5)],[86.3,1489,-31,dict(at=.6)]]),
 s24=dict(bed=[WIND,HUM],ev=[*[[87.9+i*.55,3058,-27,dict(d=.3,fo=.1,lp=1600)] for i in range(7)],[87.75,565,-23,dict(lp=500,fo=2)]]),
 s25=dict(bed=[WIND],ev=[[92.2,2161,-29,{}],[92.9,2161,-28,{}],[93.6,469,-60,{}]][:2]),
 s26=dict(bed=[HUM],ev=[wood(95.6,-23,sp=1.1),[96.9,1489,-28,dict(at=.6)],wood(99.05,-17),wood(99.2,-20,sp=1.12),wood(99.38,-24,sp=.92),[99.05,3136,-25,dict(d=.7,fo=.4)]]),
 s27=dict(bed=[HUM],ev=[[100.0+i*.83,k,-24,{}] for i,k in enumerate((178,176,179,178))]+[[100.3+i*.83,2933,-31,dict(sp=1.4)] for i in range(4)]),
 s28=dict(bed=[HUM],ev=[x for i in range(6) for x in ([103.45+i*.24+.25,1461,-33,dict(sp=1.3,d=.3,fo=.1)],wood(103.45+i*.24+.52,-20-(i%2)*2,sp=1.1+.05*i))]),
 s29=dict(bed=[ROOM,CLOCK],ev=[[106.02,1357,-19,dict(d=1.03,fo=.03)],[107.08,2849,-22,{}],[108.75,2561,-36,dict(d=1.1,fo=.3,lp=2500)],[110.42,2849,-17,{}],[110.43,757,-22,dict(lp=1500)]]),
 s30=dict(bed=[ROOM,[458,-34,dict(o=4,lp=1800)]],ev=[[111.72,757,-14,dict(lp=2200)],[111.72,2299,-20,{}],[113.0,2161,-28,{}]]),
 s31=dict(bed=[ROOM],ev=[[114.0,1489,-30,dict(at=.5,d=.9)],[114.22,757,-12,dict(lp=2600)],[114.22,2299,-14,{}],[114.3,2388,-29,dict(d=1.0,fo=.6)]]),
 s32=dict(bed=[HUM],ev=[[115.15,498,-18,dict(fo=1)],[115.95,490,-20,{}]]),
 s33=dict(bed=[ROOM,CLOCK],ev=[x for i in range(4) for x in ([116.62+i*.52+.05,2384,-27,{}],[116.62+i*.52+.36,2933,-19,dict(lp=2600,sp=1.1)])]),
 s34=dict(bed=[NIGHT],ev=[*[step(120.1+i*.52,-24,sp=1+.05*(i%3)) for i in range(11)],*[[122.35+i*.55,3058,-35,dict(d=.3,fo=.1,lp=900)] for i in range(6)],[121.9,60,-42,dict(lp=1300,d=3)],[122.1,2300,-26,dict(at=1.07,d=2.6,fo=.4)]]),
 s35=dict(bed=[NIGHT,[2132,-42,{}]],ev=[[125.95,3117,-24,dict(d=1.9,fo=.4)],*[[125.8+i*.52,3058,-33,dict(d=.3,fo=.1,lp=1500)] for i in range(4)],[127.4,2582,-30,{}]]),
 s36=dict(bed=[NIGHT],ev=[*[[128.3+i*.62,3058,-27,dict(d=.32,fo=.12,lp=1300)] for i in range(5)],[130.4,1668,-28,dict(lp=3000)],[131.2,2594,-25,{}],[131.75,2585,-18,{}],[131.76,498,-14,dict(fo=.8)]]),
 s37=dict(bed=[[2132,-40,{}],ROOM],ev=[[132.6,201,-28,dict(lp=1200)],[133.0,3157,-33,dict(d=1.2,fo=.4,lp=2000)],step(132.85,-25),step(133.3,-24),[133.9,1530,-24,{}],[134.18,2933,-18,dict(lp=2000)],[135.02,565,-24,dict(lp=700,fo=1.5)],[135.4,2838,-30,dict(lp=5000)],*[[134.9+i*.785,830,-29,dict(lp=1800)] for i in range(2)],[137.6,2838,-32,dict(lp=4000,d=.6,fo=.2)]]),
 s38=dict(bed=[HUM],ev=[x for i in range(6) for x in ([140.9+i*1.1+.30,2933,-21,dict(sp=1.25)],[140.9+i*1.1+.33,2585,-25,{}],[140.9+i*1.1+.35,2299,-24,dict(sp=1.2)])]),
 s39=dict(bed=[HUM],ev=[x for i in range(11) for x in (wood(147.95+i*.36+.50,-19+(i%3),sp=.92+.05*(i%4)),)]+[[152.3,2299,-17,{}],[152.32,757,-20,dict(lp=1500)]]),
 s40=dict(bed=[WIND],ev=[*[step(153.1+i*.55,-24) for i in range(3)],[154.65,2177,-27,dict(lp=5000)],*[step(155.4+i*.55,-26) for i in range(3)],[156.0,1,-40,dict(lp=1200)]]),
 s41=dict(bed=[WIND,[910,-36,{}]],ev=[x for q in (158.55,159.0,159.45) for x in ([q-.10,2585,-19,{}],[q,2594,-22,{}],[q,490,-17,{}])]),
 s42=dict(bed=[ROOM],ev=[[160.07,1446,-27,dict(d=.95,fo=.35,lp=4500)],[160.95,2849,-20,{}],[161.05,1808,-19,{}],[161.1,2299,-24,{}]]),
 s43=dict(bed=[ROOM,CLOCK],ev=[*[[163.0+i*.62,2998,-20,{}] for i in range(4)],*[[163.0+i*.62,2372,-26,{}] for i in range(4)],[165.1,2299,-20,{}]]),
 s44=dict(bed=[HUM],ev=[[166.0,563,-21,dict(lp=700,fo=2)],[167.2,3157,-29,dict(lp=1500)],[167.9,2933,-24,dict(lp=1200)]]),
 s45=dict(bed=[HUM],ev=[[169.4+i*.75,k,-24,{}] for i,k in enumerate((178,176,179,178,176))]+[[169.55+i*.52,3058,-30,dict(d=.25,fo=.1,lp=1800)] for i in range(6)]),
 s46=dict(bed=[HUM],ev=[[173.6,2933,-24,dict(sp=.8)],[174.35,1489,-29,dict(at=.6)],wood(174.05,-17),wood(174.5,-18,sp=1.1),wood(174.95,-17,sp=.88),wood(175.2,-24,sp=1.2),[174.05,2299,-21,{}]]),
 s47=dict(bed=[HUM],ev=[[176.8,1489,-23,dict(at=.6)],[176.95,3136,-15,dict(d=1.4,fo=.5)],*[wood(176.9+i*.13,-20+(i%3),sp=.88+.06*(i%5)) for i in range(8)],[177.1,2299,-17,{}]]),
 s48=dict(bed=[HUM],ev=[x for p in (179.5,180.9,182.2) for x in (wood(p+.45,-17,sp=.8),wood(p+.55,-20,sp=.86),[p+.45,2299,-18,{}],[p+.30,3058,-30,dict(d=.3,fo=.1,lp=1400)])]),
 s49=dict(bed=[COLD],ev=[[184.3,490,-23,{}],[185.5,490,-24,{}],[186.9,2161,-31,{}],[187.55,2590,-28,dict(o=.3,d=.8,fo=.4)],[187.56,1461,-30,dict(lp=2500)],[187.9,498,-20,dict(fo=1.5)]]),
)
C={}
def load(i):
    if i not in C:
        x=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f'{D}/raw/{i}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2); C[i]=x
    return C[i]
def lev(x,n=480): m=len(x)//n; return np.sqrt((x[:m*n].reshape(m,-1)**2).mean(1)+1e-14)
def clip(i,db,o,avg=None,need=None):
    x=load(i); a=int(o.get('o',0)*SR); x=x[a:]
    if need: # bed: loop with cross fade until long enough
        while len(x)<need: f=SR; w=np.linspace(0,1,f)[:,None]; y=load(i)[a:]; x=np.concatenate([x[:-f],x[-f:]*np.sqrt(1-w)+y[:f]*np.sqrt(w),y[f:]])
        x=x[:need]
    if 'sp' in o: x=resample_poly(x,1000,int(1000*o['sp']))
    if 'd' in o: x=x[:int(o['d']*SR)]
    x=x.astype(np.float64)
    for k,t in(('lp','low'),('hp','high')):
        if k in o: x=sosfilt(butter(2,o[k],t,fs=SR,output='sos'),x,0)
    e=lev(x); x=x*10**(db/20)/(np.sqrt((e**2).mean()) if avg else e.max()); on=np.argmax(e>e.max()*.08)*.01
    n=min(len(x),int(.004*SR)); x[:n]*=np.linspace(0,1,n)[:,None]; f=min(len(x),int(o.get('fo',.05)*SR)); x[-f:]*=np.linspace(1,0,f)[:,None]**1.5
    if 'pan' in o: x*=np.array([np.sqrt(.5*(1-o['pan'])),np.sqrt(.5*(1+o['pan']))])*1.414
    return x,(o['at']/o.get('sp',1)-(o.get('o',0)) if 'at' in o else on)
def stem(s):
    a,b=L[s]; q=E[s]; key=hashlib.md5(json.dumps([a,b,q],sort_keys=True).encode()+open(__file__,'rb').read().split(b'\nC={}')[1]).hexdigest()[:10]; f=f'{D}/st/{s}_{key}.npy'
    if os.path.exists(f): return s,np.load(f)
    for g in os.listdir(D+'/st'):
        if g.startswith(s+'_'): os.remove(f'{D}/st/{g}')
    PRE,TAIL=.4,2.6; n=int((b-a+PRE+TAIL)*SR); y=np.zeros((n,2)); bn=int((b-a+.5)*SR); w=np.ones(bn); r=int(.25*SR); w[:r]=np.linspace(0,1,r); w[-2*r:]=np.linspace(1,0,2*r)
    for i,db,o in q['bed']: x,_=clip(i,db,o,avg=1,need=bn); p=int((PRE-.12)*SR); y[p:p+bn]+=x[:bn]*w[:,None]
    for t,i,db,o in q['ev']:
        x,on=clip(i,db,o); p=int((t-a+PRE-on)*SR)
        if p<0: x=x[-p:]; p=0
        x=x[:n-p]; f2=min(len(x),int(.3*SR)); 
        if p+len(x)>=n: x[-f2:]*=np.linspace(1,0,f2)[:,None]
        y[p:p+len(x)]+=x
    np.save(f,y.astype(np.float32)); return s,y
if __name__=='__main__':
    os.makedirs(D+'/st',exist_ok=True); ids={e[1] for q in E.values() for e in q['ev']}|{e[0] for q in E.values() for e in q['bed']}
    miss=[i for i in ids if not os.path.exists(f'{D}/raw/{i}.mp3')]; print('effects',len(ids),'missing',miss); assert not miss
    with ThreadPoolExecutor(4) as p: list(p.map(load,ids))
    S=dict(map(stem,E)); T=INTRO+END+OUTRO; y=np.zeros((int((T+3)*SR),2))
    for s,x in S.items(): t=(0 if s=='intro' else INTRO+END if s=='outro' else INTRO+L[s][0])-.4; p=int(t*SR); x=x[max(0,-p):]; p=max(0,p); y[p:p+len(x)]+=x
    y=y[:int(T*SR)]; print('peak',20*np.log10(abs(y).max())); sp.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',D+'/fx.wav'],input=y.tobytes(),check=True)
    json.dump(sorted(ids),open(D+'/used.json','w'))
