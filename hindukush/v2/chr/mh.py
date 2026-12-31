"""MakeHuman base mesh in plain numpy: shape targets, joints, weights, fitted clothes. Units: metres, y up, z forward."""
import gzip,json,os,glob,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.environ.get('MPFB',HERE+'/../mh/x/mpfb/data'); A=os.environ.get('MHA',HERE+'/../mh/x/usr/share/makehuman/data')
def obj(p):
    v=[];vt=[];f=[];g=[];cur=None
    for l in open(p):
        t=l.split()
        if not t: continue
        if t[0]=='v': v.append([float(x) for x in t[1:4]])
        elif t[0]=='vt': vt.append([float(x) for x in t[1:3]])
        elif t[0]=='g': cur=t[1]
        elif t[0]=='f': f.append([[int(a)-1 for a in x.split('/')[:2]] for x in t[1:5]]); g.append(cur)
    return np.array(v),np.array(vt),f,g
V0,VT,F,G=obj(D+'/3dobjs/base.obj'); G=np.array(G)
VG={k:np.concatenate([np.arange(a,b+1) for a,b in v]) for k,v in json.load(open(D+'/mesh_metadata/basemesh_vertex_groups.json')).items()}
_c={}
def tgt(name):
    if name not in _c:
        d=np.zeros_like(V0)
        for l in gzip.open(D+'/targets/'+name+'.target.gz','rt'):
            t=l.split()
            if len(t)==4 and t[0][0]!='#': d[int(t[0])]=[float(x) for x in t[1:]]
        _c[name]=d
    return _c[name]
def macro(age=.75,muscle=.5,weight=.5,height=.5,prop=.5,race=(('caucasian',1.),)):
    """age .5 young .. 1 old; muscle/weight 0..1 with .5 average"""
    ages=[('young',2-2*age if age>.5 else 1.),('old',max(0,2*age-1))]
    def tri(x,n): return [(n[0],max(0,1-2*x)),(n[1],1-abs(2*x-1)),(n[2],max(0,2*x-1))]
    ms=tri(muscle,['minmuscle','averagemuscle','maxmuscle']); ws=tri(weight,['minweight','averageweight','maxweight'])
    d=np.zeros_like(V0)
    for a,wa in ages:
        if wa<=0: continue
        for r,wr in race: d+=wa*wr*tgt(f'macrodetails/{r}-male-{a}')
        for m,wm in ms:
            for w,ww in ws:
                k=wa*wm*ww
                if k<=1e-6: continue
                d+=k*tgt(f'macrodetails/universal-male-{a}-{m}-{w}')
                if abs(height-.5)>1e-3:
                    n=f"macrodetails/height/male-{a}-{m}-{w}-{'max' if height>.5 else 'min'}height"
                    d+=k*abs(height-.5)*2*tgt(n)
                if abs(prop-.5)>1e-3:
                    n=f"macrodetails/proportions/male-{a}-{m}-{w}-{'ideal' if prop>.5 else 'uncommon'}proportions"
                    d+=k*abs(prop-.5)*2*tgt(n)
    return V0+d
def human(base,w):
    v=base.copy()
    for n,x in w.items():
        if abs(x)<1e-6: continue
        v+=x*tgt(n)
    return v
def tris(groups=('body',)):
    m=np.isin(G,groups); t=[];uv=[]
    for i in np.nonzero(m)[0]:
        q=F[i]
        for a,b,c in ((0,1,2),(0,2,3))[:len(q)-2]:
            t.append([q[a][0],q[b][0],q[c][0]]); uv.append([q[a][1],q[b][1],q[c][1]])
    return np.array(t),np.array(uv)
