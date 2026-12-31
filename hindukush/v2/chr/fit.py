"""fit MakeHuman face targets to photo landmarks (several photos per person). python fit.py out.json age weight photo[:exprs] ..."""
import sys,json,re,glob; sys.path.insert(0,'chr'); import mh,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
out,age,wt=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); photos=sys.argv[4:]
c=np.load('ref/corr.npz'); tri,bar=c['tri'],c['bar']
S=lambda v:(v[tri]*bar[...,None]).sum(1)
B0=mh.macro(age=age,weight=wt); base=S(B0)
names=[]
for g in ('head','forehead','eyebrows','eyes','nose','cheek','mouth','chin'):
    for f in sorted(glob.glob(mh.D+f'/targets/{g}/*.gz')):
        n=g+'/'+f.split('/')[-1][:-10]
        if 'head-trans' in n or 'head-age' in n or 'head-angle' in n or 'epicanthus' in n or 'head-scale-depth' in n or 'back-scale' in n or 'nose-trans-f' in n: continue
        names.append(n)
groups=[]           # symmetric pairs share one weight
for n in names:
    m=re.match(r'(.*)/l-(.*)',n)
    if m: groups.append([n,f'{m[1]}/r-{m[2]}'])
    elif not re.match(r'.*/r-',n): 
        if re.search(r'trans-(in|out)$',n) and 'eye' not in n: continue   # sideways shifts
        groups.append([n])
macro=[('asian',S(mh.tgt('macrodetails/asian-male-young')-mh.tgt('macrodetails/caucasian-male-young'))),('african',S(mh.tgt('macrodetails/african-male-young')-mh.tgt('macrodetails/caucasian-male-young')))]
Bs=np.stack([m[1] for m in macro]+[sum(S(mh.tgt(n)) for n in g) for g in groups]); K=len(Bs)
ex=['eyebrows-left-down','eyebrows-right-down','eyebrows-left-inner-up','eyebrows-right-inner-up','eyebrows-left-up','eyebrows-right-up','eye-left-slit','eye-right-slit','eye-left-opened-up','eye-right-opened-up','mouth-open','mouth-part-later','mouth-depression','mouth-corner-puller','mouth-compression','mouth-protusion']
Ex=np.stack([S(mh.tgt('expression/units/caucasian/'+e)) for e in ex]); X=len(Ex)
ctr=base.mean(0)
L=[np.load(f'ref/{p}.npy') for p in photos]
W=np.ones(478); oval=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]; W[oval]=.8
W[[468,469,470,471,472,473,474,475,476,477]]=1.2; fine=np.r_[33,133,159,145,263,362,386,374,1,2,98,327,168,6,197,195,5,4,61,291,0,17,13,14,48,278,64,294,70,63,105,66,107,336,296,334,293,300]; W[fine]=2.2
n=len(L); import os; LAM=float(os.environ.get('LAM','.5'))
def unpack(x): return x[:K],[x[K+i*(7+X):K+(i+1)*(7+X)] for i in range(n)]
def proj(P,q):
    R=Ro.from_rotvec(q[:3]).as_matrix(); Y=(P-ctr)@R.T; d=q[6]; k=q[5]/(1-Y[:,2]/d); return np.stack([q[3]+Y[:,0]*k,q[4]-Y[:,1]*k],1)
from scipy.optimize import lsq_linear
size=[l[:,:2].std() for l in L]; w=np.zeros(K); qs=[np.r_[0,0,0,l[:,0].mean(),l[:,1].mean(),s/base[:,:2].std(),14.,np.zeros(X)] for l,s in zip(L,size)]
for it in range(14):
    P0=base+np.tensordot(w,Bs,1)
    for i,(l,s) in enumerate(zip(L,size)):
        P=P0+np.tensordot(qs[i][7:],Ex,1)
        f=lambda q:np.r_[(((proj(P,q)-l[:,:2])/s)*W[:,None]).ravel()*10,(np.log(q[6]/13))*1.5]
        qs[i][:7]=least_squares(f,qs[i][:7],x_scale=[.3,.3,.3,100,100,100,5],bounds=([-9,-9,-9,-1e5,-1e5,1,10],[9,9,9,1e5,1e5,1e5,40]),max_nfev=40).x
    A=[];y=[]
    for i,(l,s) in enumerate(zip(L,size)):
        q=qs[i]; R=Ro.from_rotvec(q[:3]).as_matrix(); P=P0+np.tensordot(q[7:],Ex,1); k=q[5]/(1-((P-ctr)@R.T)[:,2]/q[6])
        J=lambda Q:np.stack([(Q@R.T)[...,0]*k,-(Q@R.T)[...,1]*k],-1)*W[:,None]*10/s
        M=np.zeros((956,K+n*X)); M[:,:K]=J(Bs).reshape(K,-1).T; M[:,K+i*X:K+(i+1)*X]=J(Ex).reshape(X,-1).T
        A.append(M); y.append(((l[:,:2]-q[3:5])*W[:,None]*10/s-J(base-ctr)).ravel())
    reg=np.r_[np.full(K,LAM),np.full(n*X,LAM*1.1)]; reg[:2]*=1.3
    z=lsq_linear(np.vstack(A+[np.diag(reg)]),np.r_[np.concatenate(y),np.zeros(K+n*X)],bounds=(0,1.15),max_iter=200).x
    w=z[:K]
    for i in range(n): qs[i][7:]=z[K+i*X:K+(i+1)*X]
P0=base+np.tensordot(w,Bs,1)
for p,l,q,sz in zip(photos,L,qs,size):
    e=np.linalg.norm(proj(P0+np.tensordot(q[7:],Ex,1),q)-l[:,:2],axis=1)/np.ptp(l[:,1]); print(p,'mean err % of face height',round(100*e.mean(),2),'rot deg',np.degrees(q[:3]).round(),'dist',round(q[6],1),{ex[i]:round(v,2) for i,v in enumerate(q[7:]) if v>.1})
r={macro[i][0]:float(w[i]) for i in range(2)}; t={}
for g,v in zip(groups,w[2:]):
    if v>.02: 
        for a in g: t[a]=round(float(v),3)
json.dump(dict(age=age,weight=wt,race=r,targets=t),open(out,'w'),indent=1); print(r,len(t),sorted([(v,k) for k,v in t.items() if '/r-' not in k])[-28:])
