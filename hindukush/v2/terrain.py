"""height maps -> film/geo: heights (uint16), colour, normal, glow textures"""
import numpy as np,cv2,json,math
from scipy.ndimage import gaussian_filter as G
O='film/geo/'; rng=np.random.default_rng(2)
def fbm(h,w,ks,seed=1): r=np.random.default_rng(seed); n=sum(cv2.resize(r.random((k*h//w+1,k)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)/(i+1.5) for i,k in enumerate(ks)); return (n-n.min())/(n.max()-n.min())
def nm(h,k): gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*k/8; gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)*k/8; n=np.dstack([-gx,gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=-1,keepdims=True); return n
def out(name,h,c,e=None,N=700,k=1.,q=93):
    lo,hi=h.min(),h.max(); a=cv2.resize(G(h,.8),(N,N),interpolation=cv2.INTER_AREA); ((a-lo)/(hi-lo)*65535).astype('<u2').tofile(O+name+'_h.bin'); n=nm(h,k); cv2.imwrite(O+name+'_n.jpg',((n*.5+.5)*255).astype(np.uint8)[...,::-1],[1,q]); cv2.imwrite(O+name+'_c.jpg',np.clip(c,0,255).astype(np.uint8)[...,::-1],[1,q])
    if e is not None: cv2.imwrite(O+name+'_e.jpg',np.clip(e,0,255).astype(np.uint8)[...,::-1],[1,q])
def shade(h,s): return np.clip(.5+(h-G(h,s))/(h.std()*.55),0,1)
S=2048
# --- region map: a relief table model
h=cv2.resize(np.load('dem/region.npy'),(S,S),interpolation=cv2.INTER_CUBIC); sea=h<0; h=np.maximum(h,-60); lon0,lon1,la0,la1=60,78.5,23.2,39; my=lambda l:math.asinh(math.tan(math.radians(l))); px=lambda a,b:((a-lon0)/(lon1-lon0)*S,(my(la1)-my(b))/(my(la1)-my(la0))*S)
D=json.load(open('/home/user/video-content/hindukush/scene/map.json')); M={}
for k,v in D.items():
    m=np.zeros((S,S),np.uint8)
    for p in v: cv2.fillPoly(m,[np.array([px(*q) for q in p]).round().astype(np.int32)],255,cv2.LINE_AA)
    M[k]=m.astype(np.float32)/255
z=np.clip(h/5200,0,1)[...,None]; det=(.62+.55*shade(h,10))[...,None]; gr=(.92+.16*fbm(S,S,(40,160,600)))[...,None]
def ramp(cs,t): t=np.clip(t[...,0]*(len(cs)-1),0,len(cs)-1.001); i=t.astype(int); f=(t-i)[...,None]; cs=np.array(cs,float); return cs[i]*(1-f)+cs[i+1]*f
af=ramp([(196,150,92),(176,122,70),(150,104,66),(168,140,116),(236,232,226)],z**.8); pk=ramp([(120,140,98),(108,126,86),(116,112,84),(150,140,124),(236,234,230)],z**.75); el=ramp([(88,86,80),(84,80,74),(92,88,82),(120,118,114),(190,190,190)],z**.8)*.62
c=el*(1-M['Afghanistan'][...,None]-M['Pakistan'][...,None]).clip(0,1)+af*M['Afghanistan'][...,None]+pk*M['Pakistan'][...,None]; c=c*det*gr; c[sea]=np.array([22,40,54])*(.9+.2*fbm(S,S,(30,90)))[...,None][sea]
line=lambda m,w:np.clip(1-np.abs(cv2.distanceTransform((m>.5).astype(np.uint8),2,5)-cv2.distanceTransform((m<=.5).astype(np.uint8),2,5))/w,0,1)
e=(line(M['Afghanistan'],3.2)**.7)[...,None]*np.array([255,178,84])+(line(M['Pakistan'],2.6)**.7)[...,None]*np.array([120,220,180])*.6; b=e.max(-1)/255; c=c*(1-.6*np.clip(b,0,1))[...,None]
out('region',np.where(sea,-60,h),c,e,760,.0045); print('region',h.max())
# --- the Hindu Kush itself, around Tirich Mir
import sys; from dem import area
try: r=np.load('dem/peak.npy')
except Exception: r=area(71.45,36.02,72.10,36.52,12); np.save('dem/peak.npy',r)
r=cv2.resize(r,(S,S),interpolation=cv2.INTER_AREA); n=nm(r,1/18.); slope=1-n[...,2]; ns=fbm(S,S,(14,50,180,700),5); snow=1/(1+np.exp(-((r-4250+900*(ns-.5))/170-slope*9+1.2))); strat=.5+.5*np.sin(r/38+6*ns)
rock=np.array([96,84,74])*(.72+.5*ns)[...,None]*(.9+.16*strat)[...,None]; dirt=np.array([124,104,80])*(.8+.4*ns)[...,None]; k=np.clip((slope-.12)/.2,0,1)[...,None]; g=dirt*(1-k)+rock*k; c=g*(1-snow[...,None])+np.array([232,238,247])*(.93+.07*ns)[...,None]*snow[...,None]; c*=(.72+.4*shade(r,14))[...,None]; out('peak',r,c,None,900,1/14.); print('peak',r.min(),r.max())
