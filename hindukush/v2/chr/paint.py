import numpy as np,cv2
from scipy.ndimage import map_coordinates,gaussian_filter
class Noise:
    def __init__(s,seed,n=48): s.n=n; s.g=np.random.default_rng(seed).random((n,n,n))
    def __call__(s,p,f):
        q=(p*f)%s.n; return map_coordinates(s.g,q.T,order=1 if len(p)>3e6 else 3,mode='grid-wrap')
    def fbm(s,p,f,o=3): return sum(s(p+17.3*i,f*2**i)*.5**i for i in range(o))/sum(.5**i for i in range(o))
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def posmap(F,FUV,UV,attrs,size,grow=6):
    """rasterise quads in uv space; attrs: list of (n,k) per-vertex arrays -> list of maps, mask"""
    A=np.concatenate(attrs,1).astype(np.float32); k=A.shape[1]; out=np.zeros((size,size,k),np.float32); m=np.zeros((size,size),bool)
    T=np.r_[F[:,[0,1,2]],F[:,[0,2,3]]]; U=np.r_[FUV[:,[0,1,2]],FUV[:,[0,2,3]]]
    P=UV[U].copy(); P[...,1]=1-P[...,1]; P=P*size-.5
    lo=np.floor(P.min(1)-.5).astype(int).clip(0,size-1); hi=np.ceil(P.max(1)+.5).astype(int).clip(0,size-1)
    for i in range(len(T)):
        a,b,c=P[i]; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        x=np.arange(lo[i,0],hi[i,0]+1); y=np.arange(lo[i,1],hi[i,1]+1); X,Y=np.meshgrid(x,y)
        u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; e=.02
        ok=(u>=-e)&(v>=-e)&(u+v<=1+e)
        if ok.any(): u=u[ok][:,None]; v=v[ok][:,None]; t=A[T[i]]; out[Y[ok],X[ok]]=t[0]*(1-u-v)+t[1]*u+t[2]*v; m[Y[ok],X[ok]]=1
    r=[];s=0
    for a in attrs: r.append(out[...,s:s+a.shape[1]]); s+=a.shape[1]
    return r,m
def bleed(img,m,n=12):
    """extend colours past the uv islands so filtering never shows seams"""
    img=img.astype(np.float32); m=m.copy(); k=np.ones((3,3),np.float32)
    for _ in range(n):
        w=cv2.filter2D(m.astype(np.float32),-1,k,borderType=cv2.BORDER_CONSTANT); s=cv2.filter2D(img*m[...,None],-1,k,borderType=cv2.BORDER_CONSTANT)
        g=(~m)&(w>0); img[g]=(s/np.maximum(w,1e-6)[...,None])[g]; m|=g
    return img
def nmap(h,strength,m=None):
    gx=cv2.Sobel(h.astype(np.float32),cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(h.astype(np.float32),cv2.CV_32F,0,1,ksize=3)/8
    n=np.stack([-gx*strength,gy*strength,np.ones_like(h)],-1).astype(np.float32); n/=np.linalg.norm(n,axis=-1,keepdims=True); return n
def addn(a,b):
    n=np.stack([a[...,0]+b[...,0],a[...,1]+b[...,1],a[...,2]*b[...,2]],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
def savergb(p,x,q=93): cv2.imwrite(p,np.clip(x[...,::-1],0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,q])
def saven(p,n): savergb(p,(n*.5+.5)*255,95)
def multicam(P,seed=5,k=1.9):
    """P (n,3) in dm -> rgb. Soft gradients of tan/green/brown with small sharp dark and light twigs"""
    P=P*k; N=Noise(seed); M=Noise(seed+1); w=np.stack([N.fbm(P,1.1),N.fbm(P+9,1.1),N.fbm(P+31,1.1)],1)-.5; Q=P*np.array([.62,1.55,.62])+w*1.5
    tan=np.array([166,149,116.]); g=np.array([106,108,78.]); lg=np.array([140,136,102.]); br=np.array([104,82,62.]); dk=np.array([60,50,42.]); cr=np.array([190,179,150.])
    c=np.tile(tan,(len(P),1)); mix=lambda c,k,a: c+(k-c)*a[:,None]
    c=mix(c,lg,smooth(.44,.60,M.fbm(Q,.62,2))); c=mix(c,g,smooth(.53,.60,M.fbm(Q+40,.72,3))); c=mix(c,br,smooth(.565,.60,N.fbm(Q+80,.82,3)))
    R=Q*np.array([.8,2.0,.8]); c=mix(c,dk,smooth(.64,.655,M.fbm(R+120,1.25,3))); c=mix(c,cr,smooth(.645,.66,N.fbm(R+160,1.35,3))); return c
