"""parts, proxies, Catmull-Clark, rig and a small GLB writer"""
import json,struct,numpy as np,scipy.sparse as sp,mh
RIG=json.load(open(mh.D+'/rigs/standard/rig.mixamo.json'))['bones']
_order=[];
def _add(b):
    if b in _order: return
    p=RIG[b]['parent']
    if p: _add(p)
    _order.append(b)
for b in RIG: _add(b)
BONES=[b.split(':')[1] for b in _order]; PAR=[_order.index(RIG[b]['parent']) if RIG[b]['parent'] else -1 for b in _order]
_w=json.load(open(mh.D+'/rigs/standard/weights.mixamo.json')); _w=_w.get('weights',_w)
W0=np.zeros((len(mh.V0),len(BONES)))
for k,l in _w.items():
    for i,x in l: W0[int(i),BONES.index(k.split(':')[1])]=x
W0/=np.maximum(W0.sum(1,keepdims=True),1e-9)
HEAD=BONES.index('Head'); BONES+=['EyeL','EyeR']; PAR+=[HEAD,HEAD]; W0=np.c_[W0,np.zeros((len(W0),2))]
def joints(v):
    def pt(s): return v[mh.VG[s['cube_name']]].mean(0) if s['strategy']=='CUBE' else v[s['vertex_indices']].mean(0)
    ec=[(v[mh.VG[g]].min(0)+v[mh.VG[g]].max(0))/2 for g in ('helper-l-eye','helper-r-eye')]
    return np.array([pt(RIG[b]['head']) for b in _order]+ec),np.array([pt(RIG[b]['tail']) for b in _order]+ec)
class Part:
    def __init__(s,name,V,F,UV,FUV,W,M=None): s.name,s.V,s.F,s.UV,s.FUV,s.W,s.M=name,np.asarray(V,float),np.asarray(F),np.asarray(UV,float),np.asarray(FUV),np.asarray(W,float),dict(M or {})
def base_part(name,v,morphs,groups=('body',),keep=None):
    F=np.array([[a[0] for a in (f if len(f)==4 else f+[f[2]])] for f in mh.F]); U=np.array([[a[1] for a in (f if len(f)==4 else f+[f[2]])] for f in mh.F])
    m=np.isin(mh.G,groups)
    if keep is not None: m&=keep[F].all(1)
    F,U=F[m],U[m]; return compact(Part(name,v,F,mh.VT,U,W0,morphs))
def compact(p):
    iv,F=np.unique(p.F,return_inverse=True); iu,U=np.unique(p.FUV,return_inverse=True)
    q=Part(p.name,p.V[iv],F.reshape(p.F.shape),p.UV[iu],U.reshape(p.FUV.shape),p.W[iv],{k:m[iv] for k,m in p.M.items()}); q.src=getattr(p,'src',np.arange(len(p.V)))[iv]; return q
def sub(p,keep=None): q=Part(p.name,p.V,p.F[keep],p.UV,p.FUV[keep],p.W,p.M); q.src=getattr(p,'src',np.arange(len(p.V))); return compact(q)
class Proxy:
    def __init__(s,path):
        a=np.load(path+'.mhpxy'); b=np.load(path+'.npz'); s.ref=a['ref_vIdxs'].astype(int); s.w=a['weights'].astype(float); s.off=a['offsets'].astype(float); s.ts=a['tmat_scale']; s.ti=a['tmat_scale_idx'].astype(int)
        s.dele=a['deleteVerts'] if 'deleteVerts' in a.files else np.zeros(len(mh.V0),bool); s.F=b['fvert'].astype(int); s.UV=b['texco'].astype(float); s.FUV=b['fuvs'].astype(int)
    def fit(s,v):
        sc=np.array([abs(v[s.ti[2*k],k]-v[s.ti[2*k+1],k])/s.ts[k] for k in range(3)]); return (v[s.ref]*s.w[...,None]).sum(1)+s.off*sc
    def part(s,name,v,morphs={}): return Part(name,s.fit(v),s.F,s.UV,s.FUV,s.weights(),{k:(m[s.ref]*s.w[...,None]).sum(1) for k,m in morphs.items()})
    def weights(s): w=np.maximum((W0[s.ref]*np.abs(s.w)[...,None]).sum(1),0); return w/np.maximum(w.sum(1,keepdims=True),1e-9)
def cc(p,smooth=True):
    """one Catmull-Clark step; uv is split linearly"""
    F=p.F; n=len(p.V); m=len(F); e=np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2); es=np.sort(e,1); E,inv,cnt=np.unique(es,axis=0,return_inverse=True,return_counts=True); inv=inv.reshape(-1); k=len(E); f=np.repeat(np.arange(m),4)
    C=lambda r,c,d,sh:sp.csr_matrix((d,(r,c)),shape=sh)
    FP=C(np.repeat(np.arange(m),4),F.ravel(),np.full(4*m,.25),(m,n)); mid=C(np.repeat(np.arange(k),2),E.ravel(),np.full(2*k,.5),(k,n)); bd=cnt!=2
    if smooth:
        EF=C(inv,f,np.ones(4*m)/cnt[inv],(k,m)); d=sp.diags((~bd).astype(float)); b=sp.diags(bd.astype(float)); EP=d@(.5*mid+.5*(EF@FP))+b@mid
        val=np.bincount(F.ravel(),minlength=n); VF=C(F.ravel(),f,1/np.maximum(val[F.ravel()],1),(n,m)); ev=np.bincount(E.ravel(),minlength=n); VE=C(E.ravel(),np.repeat(np.arange(k),2),1/np.maximum(ev[E.ravel()],1),(n,k))
        vb=np.zeros(n,bool); vb[E[bd].ravel()]=1; N=np.maximum(ev,3); inn=sp.diags(np.where(vb,0,1/N))@(VF@FP)+sp.diags(np.where(vb,0,2/N))@(VE@mid)+sp.diags(np.where(vb,0,(N-3)/N))
        Eb=E[bd]; nb=np.bincount(Eb.ravel(),minlength=n); B=C(np.r_[Eb[:,0],Eb[:,1]],np.r_[Eb[:,1],Eb[:,0]],np.ones(2*len(Eb)),(n,n)); vv=sp.diags(np.where(vb,np.where(nb==2,.75,1.),0))+sp.diags(np.where(vb&(nb==2),.125,0))@B; VP=inn+vv
    else: EP=mid; VP=sp.identity(n)
    S=sp.vstack([VP,EP,FP]).tocsr(); ei=n+inv.reshape(m,4); fi=n+k+np.arange(m)
    NF=np.stack([np.stack([F[:,i],ei[:,i],fi,ei[:,i-1]],1) for i in range(4)],1).reshape(-1,4)
    U=p.FUV; u=len(p.UV); ue=np.stack([U,np.roll(U,-1,1)],-1).reshape(-1,2); us=np.sort(ue,1); UE,ui=np.unique(us,axis=0,return_inverse=True); ui=ui.reshape(m,4)
    NU=np.r_[p.UV,p.UV[UE].mean(1),p.UV[U].mean(1)]; ufi=u+len(UE)+np.arange(m); NFU=np.stack([np.stack([U[:,i],u+ui[:,i],ufi,u+ui[:,i-1]],1) for i in range(4)],1).reshape(-1,4)
    q=Part(p.name,S@p.V,NF,NU,NFU,S@p.W,{a:S@b for a,b in p.M.items()}); return q
def normals(V,F):
    n=np.zeros_like(V); d=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]); [np.add.at(n,F[:,i],d) for i in range(4)]; return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def split(p,N=None):
    N=normals(p.V,p.F) if N is None else N; c=np.stack([p.F.ravel(),p.FUV.ravel()],1); u,i=np.unique(c,axis=0,return_inverse=True); Q=i.reshape(-1,4)
    T=np.r_[Q[:,[0,1,2]],Q[:,[0,2,3]]]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    return dict(name=p.name,P=p.V[u[:,0]],N=N[u[:,0]],UV=p.UV[u[:,1]],W=p.W[u[:,0]],M={k:m[u[:,0]] for k,m in p.M.items()},T=T)
def glb(path,parts,J,scale=.1):
    """parts: dicts from split(). Bones carry no bind rotation, so posing is done in world axes."""
    buf=bytearray(); bv=[];ac=[]
    def add(a,t,comp,target=None,mm=False):
        while len(buf)%4: buf.append(0)
        o=len(buf); b=a.tobytes(); buf.extend(b); bv.append(dict(buffer=0,byteOffset=o,byteLength=len(b),**({'target':target} if target else {}))); d=dict(bufferView=len(bv)-1,componentType=comp,count=len(a),type=t)
        if mm: d.update(min=[float(x) for x in a.min(0)],max=[float(x) for x in a.max(0)])
        ac.append(d); return len(ac)-1
    nb=len(BONES); nodes=[]; Js=J*scale
    for i,b in enumerate(BONES): nodes.append(dict(name=b,translation=[float(x) for x in (Js[i]-(Js[PAR[i]] if PAR[i]>=0 else 0))],children=[k for k in range(nb) if PAR[k]==i])); 
    for n in nodes:
        if not n['children']: del n['children']
    ib=np.tile(np.eye(4,dtype=np.float32),(nb,1,1)); ib[:,3,:3]=-Js; ibm=add(ib.reshape(nb,16),'MAT4',5126); meshes=[];top=[0]
    for p in parts:
        w=p['W']; o=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,o,1); ww/=np.maximum(ww.sum(1,keepdims=True),1e-9)
        at=dict(POSITION=add((p['P']*scale).astype(np.float32),'VEC3',5126,34962,True),NORMAL=add(p['N'].astype(np.float32),'VEC3',5126,34962),TEXCOORD_0=add(np.c_[p['UV'][:,0],1-p['UV'][:,1]].astype(np.float32),'VEC2',5126,34962),JOINTS_0=add(o.astype(np.uint8),'VEC4',5121,34962),WEIGHTS_0=add(ww.astype(np.float32),'VEC4',5126,34962))
        if 'C' in p: at['COLOR_0']=add(p['C'].astype(np.float32),'VEC3',5126,34962)
        pr=dict(attributes=at,indices=add(p['T'].astype(np.uint32).reshape(-1),'SCALAR',5125,34963)); me=dict(name=p['name'],primitives=[pr])
        ks=[k for k,m in p['M'].items()]
        if ks: pr['targets']=[dict(POSITION=add((p['M'][k]*scale).astype(np.float32),'VEC3',5126,34962,True)) for k in ks]; me['extras']=dict(targetNames=ks); me['weights']=[0]*len(ks)
        meshes.append(me); nodes.append(dict(name=p['name'],mesh=len(meshes)-1,skin=0)); top.append(len(nodes)-1)
    while len(buf)%4: buf.append(0)
    g=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=top)],nodes=nodes,meshes=meshes,skins=[dict(joints=list(range(nb)),inverseBindMatrices=ibm,skeleton=0)],accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(buf))])
    j=json.dumps(g,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(path,'wb').write(struct.pack('<III',0x46546C67,2,20+len(j)+8+len(buf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(buf),0x004E4942)+bytes(buf))
