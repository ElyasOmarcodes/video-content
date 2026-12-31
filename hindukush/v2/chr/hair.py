"""strand hair grown on a surface. Every strand is a tapered ribbon that inherits skin weights and face morphs from its root."""
import numpy as np
from scipy.spatial import cKDTree
class Skin:
    def __init__(s,V,F,N,W,M,C):   # C: canonical coordinates (same for every person) used by the masks
        s.V,s.N,s.W,s.M,s.C=V,N,W,M,C; s.T=np.r_[F[:,[0,1,2]],F[:,[0,2,3]]]; a,b,c=(V[s.T[:,i]] for i in range(3)); s.A=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; s.kd=cKDTree(V)
    def sample(s,dens,n,rng):
        d=dens(s.C[s.T].mean(1))*s.A; 
        if d.sum()<=0: raise SystemExit('empty hair mask')
        i=rng.choice(len(d),n,p=d/d.sum()); r=np.sqrt(rng.random(n)); q=rng.random(n); b=np.stack([1-r,r*(1-q),r*q],1); k=dens((s.C[s.T[i]]*b[...,None]).sum(1)); ok=rng.random(n)<k/np.maximum(d[i]/s.A[i],1e-9).clip(k.max()*.0+1e-9)
        f=lambda X:(X[s.T[i]]*b[...,None]).sum(1); return i[ok],b[ok],{k:v for k,v in dict(P=f(s.V),N=f(s.N),C=f(s.C)).items()} if ok.all() else {k:v[ok] for k,v in dict(P=f(s.V),N=f(s.N),C=f(s.C)).items()}
    def lift(s,p,off):
        d,j=s.kd.query(p,k=3); w=1/(d+1e-4); w/=w.sum(1,keepdims=True); q=(s.V[j]*w[...,None]).sum(1); n=(s.N[j]*w[...,None]).sum(1); n/=np.linalg.norm(n,axis=1)[:,None]; h=((p-q)*n).sum(1); return p+n*np.maximum(off-h,0)[:,None],n
def unit(x): return x/(np.linalg.norm(x,axis=-1,keepdims=True)+1e-9)
def grow(skin,dens,n,comb,length,rng,seg=6,up=.5,off=(.01,.06),width=.006,noise=.12,curl=0,curlf=2.,clump=0,clumps=300,gravity=0,rootcol=None,name='hair',down=None):
    """comb(C,P)->direction, length(C)->dm; up: how far the root stands off the skin"""
    i,b,r=skin.sample(dens,n,rng); m=len(i); P,N,C=r['P'],unit(r['N']),r['C']; L=length(C)*(.75+.5*rng.random(m)); D=unit(comb(C,P)); D=unit(D-(D*N).sum(1)[:,None]*N*.9)
    o=rng.uniform(off[0],off[1],m); jit=rng.normal(size=(m,3))*noise; pts=[P-N*.01]; p=P.copy(); ph=rng.random(m)*6.28; e1=unit(np.cross(D,N)); 
    for k in range(1,seg+1):
        t=k/seg; d=unit(D+N*up*(1-t)**1.5+jit*(.4+t)+np.array([0,-gravity*t,0]));
        if curl: a=ph+t*6.28*curlf; d=unit(d+curl*(np.cos(a)[:,None]*e1+np.sin(a)[:,None]*N))
        p=p+d*(L/seg)[:,None]; p,nn=skin.lift(p,o*min(1,t*2)); pts.append(p); 
        if down is None: D=unit(D-(D*nn).sum(1)[:,None]*nn*.8)
    X=np.stack(pts,1)
    if clump:
        c=rng.choice(m,min(clumps,m),replace=False); _,j=cKDTree(P[c]).query(P); tt=np.linspace(0,1,seg+1)[None,:,None]**1.4; X=X+(X[c[j]]-X)*clump*tt*(.6+.4*rng.random((m,1,1)))
    # ribbons
    Tn=unit(np.gradient(X,axis=1)); _,NN=skin.lift(X.reshape(-1,3),0); NN=NN.reshape(X.shape); s=unit(np.cross(Tn,NN)+.55*rng.normal(size=(m,1,3))*.6); w=width*(.7+.6*rng.random((m,1,1)))*np.array([.8]+[1]*(seg-2)+[.75,.12])[None,:seg+1,None]
    V=np.stack([X-s*w,X+s*w],2).reshape(-1,3); nr=unit(NN+s[...,:]*rng.normal(size=(m,1,1))*.45+Tn*.12); Nv=np.repeat(nr,2,1).reshape(-1,3) if 0 else np.stack([unit(nr-s*.5),unit(nr+s*.5)],2).reshape(-1,3)
    q=(np.arange(m)[:,None]*(2*(seg+1))+2*np.arange(seg)[None]).reshape(-1); T=np.stack([np.stack([q,q+1,q+3],1),np.stack([q,q+3,q+2],1)],1).reshape(-1,3)
    f=lambda A:np.repeat((A[skin.T[i]]*b[...,None]).sum(1),2*(seg+1),0); t=np.tile(np.repeat(np.linspace(0,1,seg+1),2),m); g=np.repeat(rng.random(m),2*(seg+1))
    Tg=np.repeat(Tn,2,1).reshape(-1,3)
    return dict(name=name,P=V,N=Nv,UV=np.stack([g,1-t],1),W=f(skin.W),M={k:f(v) for k,v in skin.M.items()},T=T,C=Tg*.5+.5)
