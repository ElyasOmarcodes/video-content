"""clothes: uniform with insignia for the general, parka and pakol for Qaderi"""
from face import *
from people import cloth
from PIL import Image,ImageDraw,ImageFont,features
FONT=lambda n:ImageFont.truetype('/home/user/video-content/hindukush/scene/quds_black.ttf',n,layout_engine=ImageFont.Layout.RAQM)
def tri(F): return np.r_[F[:,[0,1,2]],F[:,[0,2,3]]]
def patch(name,p,c,u,d,w,h,nu=14,nv=10,off=.03,up=None,shape=None,N=None,far=1e9):
    """shrink-wrap a w*h rectangle on garment p: centre c, right axis u, looking along d (towards the cloth)"""
    d=hair.unit(np.array(d,float)); u=np.array(u,float); u=hair.unit(u-d*(u@d)); v=hair.unit(np.cross(u,d)); v=v if v[1]>=0 or up=='any' else -v
    T=tri(p.F); a=p.V-np.array(c,float); q=np.stack([a@u,a@v,a@d],1); A,B,Cc=q[T[:,0]],q[T[:,1]],q[T[:,2]]; N=geo.normals(p.V,p.F) if N is None else N
    D=(B[:,0]-A[:,0])*(Cc[:,1]-A[:,1])-(Cc[:,0]-A[:,0])*(B[:,1]-A[:,1]); D=np.where(np.abs(D)<1e-9,1e-9,D)
    s,t=np.meshgrid(np.linspace(-.5,.5,nu+1),np.linspace(-.5,.5,nv+1)); G=np.stack([s.ravel()*w,t.ravel()*h],1)
    if shape is not None: G=shape(G)
    P=[];W=[];Nn=[];ok=[]; fc=((N[T].mean(1))@d)<.15
    for g in G:
        x=((g[0]-A[:,0])*(Cc[:,1]-A[:,1])-(Cc[:,0]-A[:,0])*(g[1]-A[:,1]))/D; y=((B[:,0]-A[:,0])*(g[1]-A[:,1])-(g[0]-A[:,0])*(B[:,1]-A[:,1]))/D; m=(x>=-1e-4)&(y>=-1e-4)&(x+y<=1.0001)&fc
        z=A[:,2]*(1-x-y)+B[:,2]*x+Cc[:,2]*y; z=np.where(m&(np.abs(z)<far),z,1e9); i=np.argmin(z)
        if z[i]>1e8: ok.append(False); P.append([0,0,0]); W.append(p.W[0]*0); Nn.append(-d); continue
        b=np.array([1-x[i]-y[i],x[i],y[i]])[:,None]; ok.append(True); P.append((p.V[T[i]]*b).sum(0)); W.append((p.W[T[i]]*b).sum(0)); Nn.append((N[T[i]]*b).sum(0))
    P,W,Nn,ok=np.array(P),np.array(W),np.array(Nn),np.array(ok)
    if not ok.all():
        print(name,'missed',(~ok).sum(),'of',len(ok)); j=np.nonzero(ok)[0]
        for i in np.nonzero(~ok)[0]: k=j[np.argmin(((G[j]-G[i])**2).sum(1))]; P[i]=P[k]+u*(G[i,0]-G[k,0])+v*(G[i,1]-G[k,1]); W[i]=W[k]; Nn[i]=Nn[k]
    g=lambda X:X.reshape(nv+1,nu+1,-1); K=g(P).copy()
    for _ in range(3): Kp=np.pad(K,((1,1),(1,1),(0,0)),'edge'); K=(Kp[1:-1,1:-1]*2+Kp[:-2,1:-1]+Kp[2:,1:-1]+Kp[1:-1,:-2]+Kp[1:-1,2:])/6
    Nn=hair.unit(g(Nn)); K=K+Nn*(off+np.maximum(((g(P)-K)*Nn).sum(-1),0)[...,None])
    # the front face plus a skirt that goes down into the cloth
    idx=np.arange((nu+1)*(nv+1)).reshape(nv+1,nu+1); F=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4); rim=np.r_[idx[0,:-1],idx[:-1,-1],idx[-1,::-1][:-1],idx[::-1,0][:-1]]; V=K.reshape(-1,3); n0=len(V); r2=np.roll(rim,-1); V=np.r_[V,V[rim]-Nn.reshape(-1,3)[rim]*(off*1.6)]; W=np.r_[W,W[rim]]; k=np.arange(len(rim)); F2=np.stack([rim,n0+k,n0+np.roll(k,-1),r2],1)
    if np.cross(v,u)@d<0: F=F[:,::-1]; F2=F2[:,::-1]
    uv=np.stack([s.ravel()+.5,t.ravel()+.5],1); uv=np.r_[uv,uv[rim]]; F=np.r_[F,F2]
    fn=np.cross(V[F[0,2]]-V[F[0,0]],V[F[0,3]]-V[F[0,1]])
    if fn@d>0: F=F[:,::-1]
    return geo.Part(name,V,F,uv,F,W)
def snap(p,x,y,rad=.22):
    """front-most cloth point seen from the front at (x,y), and the mean outward normal around it"""
    N=geo.normals(p.V,p.F); T=tri(p.F); q=p.V[T]; A,B,C=q[:,0],q[:,1],q[:,2]; D=(B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(B[:,1]-A[:,1]); D=np.where(np.abs(D)<1e-9,1e-9,D)
    a=((x-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(y-A[:,1]))/D; b=((B[:,0]-A[:,0])*(y-A[:,1])-(x-A[:,0])*(B[:,1]-A[:,1]))/D; m=(a>=0)&(b>=0)&(a+b<=1); z=np.where(m,A[:,2]*(1-a-b)+B[:,2]*a+C[:,2]*b,-9); c=np.array([x,y,z.max()]); k=np.linalg.norm(p.V-c,axis=1)<rad; n=N[k]; n=n[(n@np.array([np.sign(x)*.4,.3,.85]))>0]; return c,hair.unit(n.mean(0))
def merge(name,ps):
    V=[];F=[];U=[];G=[];W=[];a=b=0
    for p in ps: V.append(p.V);F.append(p.F+a);U.append(p.UV);G.append(p.FUV+b);W.append(p.W);a+=len(p.V);b+=len(p.UV)
    return geo.Part(name,np.concatenate(V),np.concatenate(F),np.concatenate(U),np.concatenate(G),np.concatenate(W))
def atlas(p,box): q=geo.Part(p.name,p.V,p.F,p.UV*np.array([box[2]-box[0],box[3]-box[1]])+np.array(box[:2]),p.FUV,p.W); return q
def weave(S,f=1.): y,x=np.indices((S,S)); return (np.sin(x*2.1*f+y*2.1*f)+np.sin(y*3.1*f)*.4).astype(np.float32)
def maps(p,prox,S,colour,name,normal=1.,weav=.25,extra=None):
    d=mh.A+f'/clothes/{prox}/{prox}'; idx=np.arange(p.F.size).reshape(-1,4); (P,),m=posmap(idx,idx,p.UV[p.FUV.ravel()],[p.M['_c'][p.F.ravel()]],S)
    ao=cv2.resize(cv2.imread(d+'_ao.png',0),(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)/255; n=cv2.resize(cv2.imread(d+'_normal.png')[...,::-1],(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)/127.5-1
    c=np.zeros((S,S,3),np.float32); c[m]=colour(P[m],m); h=weave(S)*weav
    if extra is not None: c,h=extra(c,h,P,m,ao)
    n[...,:2]*=normal; n=addn(n/np.linalg.norm(n,axis=-1,keepdims=True),nmap(h,1.)); lin=(np.clip(c,0,255)/255)**2.2*(.45+.55*ao[...,None]); savergb(OUT+name+'.jpg',bleed(lin**(1/2.2)*255,m)); saven(OUT+name+'_n.jpg',bleed(n,m)); return P,m
def text(w,h,t,fg,bg,border,pt):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); d.rectangle([3,3,w-4,h-4],outline=border,width=5); d.text((w/2,h/2),t,font=FONT(pt),fill=fg,anchor='mm',direction='rtl',language='ps'); return np.array(im)
def laurel(d,cx,cy,r,col):
    for s in (-1,1):
        for k in range(9):
            a=np.radians(-80+k*18); x=cx+s*r*.62*np.cos(a); y=cy-r*np.sin(a)*.95; t=np.radians(90+s*(20-k*9)); L=r*.24
            for q in (-.6,.6): b=t+q; d.ellipse([x+np.cos(b)*L*.5-L*.32,y-np.sin(b)*L*.5-L*.32,x+np.cos(b)*L*.5+L*.32,y-np.sin(b)*L*.5+L*.32],fill=col)
def star(d,x,y,r,col): d.polygon([(x+(r if i%2==0 else r*.45)*np.sin(i*np.pi/5),y-(r if i%2==0 else r*.45)*np.cos(i*np.pi/5)) for i in range(10)],fill=col)

def folds(P,m,seed,amp=1.,f=1.):
    """soft drape: long vertical runs on the body, rings round sleeves and legs"""
    N=Noise(seed); q=P[m]; r=np.zeros(m.shape,np.float32); w=N.fbm(q,.5,2)[:,None]*1.3; ax=np.abs(q[:,0]); arm=smooth(2.0,2.8,ax)*(q[:,1]>-1); leg=smooth(-1.2,-2.6,q[:,1])
    R=lambda s,k,o:(1-np.abs(2*N(q*np.array(s)*f+w+o,k)-1))**2
    body=R([1.5,.42,1.5],.85,0)*.8+R([1.,.8,1.],.6,9)*.7; ring=R([1.3,.9,.8],1.1,5)*.55+R([.9,.6,.9],.7,3)*.5; lg=R([.9,.55,.9],.8,7)*.30+R([1.6,.28,1.6],.7,2)*.60
    r[m]=(body*(1-arm)*(1-leg)+ring*arm+lg*leg*(1-arm))*amp; return cv2.GaussianBlur(r,(0,0),4.*m.shape[0]/2048)*30*m.shape[0]/3072
def cell(img,box,pic): S=img.shape[0]; x0,y0,x1,y1=[int(round(t*S)) for t in (box[0],1-box[3],box[2],1-box[1])]; img[y0:y1,x0:x1]=cv2.resize(pic.astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
def camo(c,u,v,w,h,seed,n=260,stitch=True):
    y,x=np.indices((int(n*h/w),n)); s=x/n-.5; t=.5-y/(n*h/w); P=np.array(c)[None]+np.outer(s.ravel()*w,u)+np.outer(t.ravel()*h,v); im=multicam(P+np.array([seed*3.1,seed*1.7,0])).reshape(y.shape+(3,)); e=np.minimum(np.minimum(x,n-1-x),np.minimum(y,y.shape[0]-1-y)); im*=(.72+.28*np.clip(e/5,0,1))[...,None]
    if stitch: im*=(1-.22*np.exp(-((e-9)/1.6)**2)*((x+y)%7<4))[...,None]
    return im
def insignia(p,HY):
    ps=[];cl=[]; X=np.array([1.,0,0]);Y=np.array([0,1.,0]); tex=np.full((1024,1024,3),120.,np.float32)
    def put(name,box,pic,c,u,d,w,h,**k): q=patch(name,p,c,u,d,w,h,**k); ps.append(atlas(q,(box[0]+.004,box[1]+.004,box[2]-.004,box[3]-.004))); cell(tex,box,pic)
    flapc=lambda G:np.stack([G[:,0],G[:,1]-(G[:,1]<-.2)*(.10*(1-np.abs(G[:,0])/.6))],1)
    for i,s in enumerate((-1,1)):
        c=(s*.80,HY-3.18,2.); put('pk',(i*.25,0,i*.25+.25,.26),camo(c,X,Y,1.16,1.2,3+i),c,X,(0,0,-1),1.16,1.2,off=.045)
        c=(s*.80,HY-2.66,2.); put('fl',(i*.25,.26,i*.25+.25,.40),camo(c,X,Y,1.22,.5,8+i),c,X,(0,0,-1),1.22,.5,off=.085,shape=flapc)
        red=Image.new('RGB',(180,360),(150,14,20)); d=ImageDraw.Draw(red); d.rectangle([5,5,174,354],outline=(203,160,62),width=7); laurel(d,90,135,62,(216,176,80)); star(d,90,135,20,(226,190,96)); d.rectangle([80,205,100,320],fill=(208,166,70)); [d.ellipse([62,y,118,y+20],fill=(216,176,80)) for y in (215,250,285)]
        c,nn=snap(p,s*.72,HY-.60); print('collar',s,c.round(2),nn.round(2)); put('tab',(.5+i*.12,0,.62+i*.12,.25),np.array(red),c,np.array([.88,-s*.47,0]),-nn,.28,.55,off=.03,nu=8,nv=12,far=.35)
        b=Image.new('RGB',(160,400),(146,14,20)); d=ImageDraw.Draw(b); d.rectangle([6,6,153,393],outline=(203,160,62),width=9); [star(d,80,y,40,(226,190,96)) for y in (90,190)]; laurel(d,80,310,56,(216,176,80))
        put('bd',(.76+i*.12,0,.88+i*.12,.3),np.array(b)[::-1] if s>0 else np.array(b)[::-1],(s*1.72,HY+1.,-.16),(0,0,1),(0,-1,0),.44,1.0,off=.05,nu=8,nv=14,up='any')
    put('nm',(0,.42,.3,.50),text(600,160,'عبدالمتین حسین‌خېل',(28,28,22),(122,124,88),(70,72,50),58),(-.80,HY-2.20,2.),X,(0,0,-1),1.14,.27,off=.03)
    put('ar',(.3,.42,.6,.50),text(600,160,'ملي اردو',(28,28,22),(122,124,88),(70,72,50),76),(.80,HY-2.20,2.),X,(0,0,-1),1.14,.27,off=.03)
    fl=np.zeros((200,300,3)); fl[:,:100]=(18,18,18); fl[:,100:200]=(170,18,24); fl[:,200:]=(12,108,52); f=Image.fromarray(fl.astype(np.uint8)); d=ImageDraw.Draw(f); d.ellipse([118,66,182,130],outline=(235,235,235),width=5); d.rectangle([138,86,162,116],fill=(235,235,235)); d.pieslice([136,74,164,100],180,360,fill=(235,235,235)); d.rectangle([0,0,299,199],outline=(60,60,40),width=6)
    put('fg',(.62,.42,.80,.54),np.array(f),(2.95,HY-.2,-.05),(0,0,-1),(0,-1,0),.78,.54,off=.03,up='any')
    m=np.ones((1024,1024),bool); savergb(OUT+'general_badge.jpg',tex,95); g=tex.mean(-1); saven(OUT+'general_badge_n.jpg',nmap(cv2.GaussianBlur(g,(0,0),1.)*.06+weave(1024)*.25,1.)); q=merge('badge',ps); q.M={}; return q
def hem(p): c=p.M['_c']; k=smooth(-5.6,-7.2,c[:,1]); p.V[:,1]-=.62*k
def shoes(v,dele,prox='shoes03'): pr,p=cloth('shoes',v,prox,push=lambda p:np.full(len(p.V),.0)); dele|=pr.dele; p.M={}; return fin(p)
def general(v,dele,cfg):
    out=[]; pr,p=cloth('uniform',v,'male_casualsuit03',push=lambda p:np.where(p.M['_c'][:,1]>-.6,.05,.10)); dele|=pr.dele; hem(p); C=CANON; J,_=geo.joints(v); HY=J[geo.BONES.index('Head')][1]; print('head joint',HY)
    dele[(C[:,1]>4.4)&(C[:,1]<6.6)&(np.abs(C[:,0])<.9)&(C[:,2]>.2)]=False        # chest behind the open collar
    def ex(c,h,P,m,ao): return c,h+folds(P,m,21,.55)
    maps(p,'male_casualsuit03',3072,lambda q,m:multicam(q),'general_uniform',normal=1.25,weav=.35,extra=ex); b=insignia(p,HY); out+=[fin(p),fin(b),shoes(v,dele)]; return out
def islands(p):
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    n=len(p.UV); f=p.FUV; e=np.r_[f[:,:2],f[:,1:3],f[:,2:4]]; return cc(sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)[1]
def pakol(v,cfg):
    C=CANON; b=mh.VG['body']; J,_=geo.joints(v); m=(C[b,1]>8.42)&(C[b,1]<8.62); h=v[b][m]; c=(h.min(0)+h.max(0))/2; ph=np.arctan2(h[:,0]-c[0],h[:,2]-c[2]); r=np.hypot(h[:,0]-c[0],h[:,2]-c[2]); n=96; an=np.linspace(-np.pi,np.pi,n,endpoint=False)
    R=np.array([np.percentile(r[np.abs(np.angle(np.exp(1j*(ph-a))))<.35],92) for a in an])+.075; R=(np.roll(R,1)+R+np.roll(R,-1)+np.roll(R,2)+np.roll(R,-2))/5; rng=np.random.default_rng(3)
    pr=[(-.05,.02),(-.02,-.05)]+[(.20-.235*np.cos(t),.17-.21*np.sin(t)) for t in np.linspace(.5,3.5,10)][0:0]
    t=np.linspace(-2.6,2.45,13); pr=[(-.10,.12),(-.06,.02)]+[(.14+.185*np.cos(a),.17+.185*np.sin(a)) for a in t[1:]]+[(.03,.36),(.06,.43),(.15,.49),(.18,.57),(.10,.64),(-.06,.68)]; k=len(pr); V=[];UV=[]
    for j,(o,y) in enumerate(pr):
        roll=1 if 2<=j<=14 else .55 if j>14 else 0; w=sum(a*np.sin(f*an+p) for a,f,p in ((.022,3,1.),(.020,5,.4),(.010,9,2.),(.004,16,.7))); w2=sum(a*np.sin(f*an+p) for a,f,p in ((.022,2,.3),(.014,6,1.4),(.005,13,.1)))
        rr=R+o+w*roll; V.append(np.stack([np.sin(an)*rr,np.full(n,y)+w2*roll,np.cos(an)*rr],1)); UV.append(np.stack([np.linspace(0,1,n,endpoint=False),np.full(n,j/(k+2))],1))
    for q,(f,y) in enumerate(((.66,.70),(.33,.71),(.03,.71))): V.append(np.stack([np.sin(an)*(R-.06)*f,np.full(n,y)+.02*np.sin(3*an)*f,np.cos(an)*(R-.06)*f],1)); UV.append(np.stack([np.linspace(0,1,n,endpoint=False),np.full(n,(k+q)/(k+2))],1))
    K=len(V); V=np.concatenate(V); UV=np.concatenate(UV); i=np.arange(n); i2=(i+1)%n; F=np.concatenate([np.stack([j*n+i,j*n+i2,(j+1)*n+i2,(j+1)*n+i],1) for j in range(K-1)]); FUV=F.copy()
    a=np.radians(cfg.get('captilt',-21)); Rm=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); V=V@Rm.T+c+np.array([0,cfg.get('capup',.07),0]); W=np.zeros((len(V),len(geo.BONES))); W[:,geo.HEAD]=1; p=geo.cc(geo.Part('pakol',V,F,UV,FUV,W)); N=Noise(9)
    V2=p.V; p.V=V2+geo.normals(V2,F=p.F)*((N.fbm(V2*3,1.2,2)-.5)*.05)[:,None]; return fin(p)
def qaderi(v,dele,cfg):
    pr,p=cloth('parka',v,'male_casualsuit05',push=lambda p:np.where(p.M['_c'][:,1]>-.4,.09,.13)); dele|=pr.dele; hem(p); C=CANON; dele[(C[:,1]>4.4)&(C[:,1]<6.6)&(np.abs(C[:,0])<.75)&(C[:,2]>.2)]=False; S=3072; d=mh.A+'/clothes/male_casualsuit05/male_casualsuit05'; dif=cv2.resize(cv2.imread(d+'_diffuse.png')[...,:3][...,::-1],(S,S),interpolation=cv2.INTER_AREA).astype(np.float32); l=islands(p); px=lookup(dif,p.UV).reshape(-1,3); kind=np.zeros(len(p.UV))
    for i in range(l.max()+1):
        c=np.median(px[l==i],0); s=px[l==i]; kind[l==i]=2 if c[2]>c[0]*1.25+8 else 1 if (s[:,0]-s[:,1]).mean()>8 or s.std()>45 else 0; print('island',i,(l==i).sum(),c.round(),s.std().round(),kind[l==i][0],p.M['_c'][np.unique(p.F[np.isin(l[p.FUV],i)])].mean(0).round(1))
    idx=np.arange(p.F.size).reshape(-1,4); (P,K),m=posmap(idx,idx,p.UV[p.FUV.ravel()],[p.M['_c'][p.F.ravel()],kind[p.FUV.ravel()][:,None]],S); K=np.round(K[...,0]); g=dif.mean(-1); c=np.zeros((S,S,3),np.float32)
    for k,t,s in ((0,(76,82,63),.75),(1,(60,94,118),0.),(2,(92,86,72),.5)): q=m&(K==k); md=np.median(g[q]); r=np.clip(g/md,.45,1.7)**s; c=np.where(q[...,None],np.array(t)*r[...,None],c)
    col=m&(K==1)&((P[...,1]>6.05)|(np.abs(P[...,0])>.42)); c[col]=np.array([176,152,124]); q=P[m]; N=Noise(4); c[m]*=(.86+.28*N.fbm(q,2.2,3))[:,None]
    n=cv2.resize(cv2.imread(d+'_normal.png')[...,::-1],(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)/127.5-1; n[K==1]*=np.array([.15,.15,1]); n[...,:2]*=1.2; ao=cv2.resize(cv2.imread(d+'_ao.png',0),(S,S)).astype(np.float32)/255
    n=addn(n/np.linalg.norm(n,axis=-1,keepdims=True),nmap(folds(P,m,31,.65)+weave(S,.8)*.4,1.)); lin=(c/255)**2.2*(.4+.6*ao[...,None]); savergb(OUT+'qaderi_parka.jpg',bleed(lin**(1/2.2)*255,m)); saven(OUT+'qaderi_parka_n.jpg',bleed(n,m))
    rng=np.random.default_rng(2); w=gaussian_filter(rng.random((1024,1024)).astype(np.float32),(1.0,1.6)); w=(w-w.mean())/w.std(); savergb(OUT+'qaderi_pakol.jpg',np.array([206,192,166])*(1+.05*w[...,None])); saven(OUT+'qaderi_pakol_n.jpg',nmap(w*.35,1.)); return [fin(p),pakol(v,cfg),shoes(v,dele,'shoes01')]

def recolor(p,prox,name,S,fold,seed,fn,normal=1.15,k=1.):
    """keep the garment's own shading, change the cloth: fn(lum,rgb,P,m) -> colour"""
    d=mh.A+f'/clothes/{prox}/{prox}'; dif=cv2.resize(cv2.imread(d+'_diffuse.png')[...,:3][...,::-1],(S,S),interpolation=cv2.INTER_AREA).astype(np.float32); idx=np.arange(p.F.size).reshape(-1,4); (P,),m=posmap(idx,idx,p.UV[p.FUV.ravel()],[p.M['_c'][p.F.ravel()]],S); g=dif.mean(-1)
    c=fn(g,dif,P,m); rd=lambda q,f:cv2.imread(q,f) if os.path.exists(q) else None; n=rd(d+'_normal.png',1); n=nmap(cv2.GaussianBlur(g,(0,0),1.2)*.10,1.) if n is None else cv2.resize(n[...,::-1],(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)/127.5-1; ao=rd(d+'_ao.png',0); ao=np.ones((S,S),np.float32) if ao is None else cv2.resize(ao,(S,S)).astype(np.float32)/255; n[...,:2]*=normal
    n=addn(n/np.linalg.norm(n,axis=-1,keepdims=True),nmap(folds(P,m,seed,fold)+weave(S)*.25*k,1.)); lin=(np.clip(c,0,255)/255)**2.2*(.45+.55*ao[...,None]); savergb(OUT+name+'.jpg',bleed(lin**(1/2.2)*255,m)); saven(OUT+name+'_n.jpg',bleed(n,m)); return P,m
def agent(v,dele,cfg):
    pr,p=cloth('suit',v,'male_elegantsuit01',push=lambda p:np.full(len(p.V),.06)); dele|=pr.dele; hem(p)
    def fn(g,rgb,P,m): md=np.median(g[m]); c=rgb.copy(); dark=g<70; c[dark]=np.array([38,42,52])*np.clip(g[dark]/max(md,1),.5,2.2)[:,None]; return c
    recolor(p,'male_elegantsuit01','agent_suit',2048,.5,41,fn); return [fin(p),shoes(v,dele)]
def soldier(v,dele,cfg):
    pr,p=cloth('uniform',v,'male_casualsuit03',push=lambda p:np.where(p.M['_c'][:,1]>-.6,.05,.11)); dele|=pr.dele; hem(p); N=Noise(8)
    maps(p,'male_casualsuit03',2048,lambda q,m:np.array([124,112,82])*(.88+.24*N.fbm(q,1.8,3))[:,None],'soldier_uniform',normal=1.25,weav=.35,extra=lambda c,h,P,m,ao:(c,h+folds(P,m,22,.8))); out=[fin(p),shoes(v,dele)]; out.append(cap(v)); return out
def ringfit(v,y0,y1,n=96,off=.05):
    C=CANON; b=mh.VG['body']; m=(C[b,1]>y0)&(C[b,1]<y1); h=v[b][m]; c=(h.min(0)+h.max(0))/2; ph=np.arctan2(h[:,0]-c[0],h[:,2]-c[2]); r=np.hypot(h[:,0]-c[0],h[:,2]-c[2]); an=np.linspace(-np.pi,np.pi,n,endpoint=False); R=np.array([np.percentile(r[np.abs(np.angle(np.exp(1j*(ph-a))))<.35],92) for a in an])+off
    for _ in range(3): R=(np.roll(R,1)+R*2+np.roll(R,-1))/4
    return c,an,R
def loft(name,c,an,prof,tilt=0.):
    """rings of (radius function values, height) around the head"""
    n=len(an); k=len(prof); V=np.concatenate([np.stack([np.sin(an)*r,np.broadcast_to(y,(n,)),np.cos(an)*r],1) for r,y in prof]); i=np.arange(n); i2=(i+1)%n; F=np.concatenate([np.stack([j*n+i,j*n+i2,(j+1)*n+i2,(j+1)*n+i],1) for j in range(k-1)]); u=np.linspace(0,1,n,endpoint=False); UV=np.concatenate([np.stack([u,np.full(n,j/k)],1) for j in range(k)])
    a=np.radians(tilt); V=V@np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]).T+c; W=np.zeros((len(V),len(geo.BONES))); W[:,geo.HEAD]=1; return geo.cc(geo.Part(name,V,F,UV,F.copy(),W))
def cap(v):
    """soft patrol cap with a short stiff peak"""
    c,an,R=ringfit(v,8.40,8.58); f=np.clip(np.cos(an),0,1); pk=smooth(.60,.90,np.cos(an)); top=R*.94
    pr=[(R-.03,.0),(R+.01+pk*.02,-.02),(R+.03+pk*.60,-.03-pk*.17),(R+.03+pk*.62,.0-pk*.17),(R+.02+pk*.03,.05),(R+.03,.12),(R+.02,.55),(top,.68),(top*.9,.70),(top*.5,.72),(top*.05,.73)]; return fin(loft('cap',c,an,pr,-9))
def kameez(v,dele,cfg):
    """long loose shirt over wide trousers, cut from a long-sleeved shirt and trousers"""
    pr,p=cloth('kameez',v,'male_casualsuit02',push=lambda p:np.full(len(p.V),.10)); dele|=pr.dele; l=islands(p); c=p.M['_c']; col=np.zeros(len(p.V),int); col[p.F.ravel()]=l[p.FUV.ravel()]; d=mh.A+'/clothes/male_casualsuit02/male_casualsuit02_diffuse.png'
    top=np.zeros(len(p.V),bool)
    for i in range(l.max()+1):
        k=col==i
        if k.any() and c[k][:,1].mean()>.9: top|=k
    ax=np.abs(c[:,0]); body=top&(ax<2.1); y=c[:,1]; lo=y[body].min(); print('hem',lo,top.sum(),body.sum()); t=np.clip((1.6-y)/(1.6-lo),0,1)*body*smooth(2.1,1.7,ax)
    cen=np.array([0,0,p.V[body][:,2].mean()]); dv=p.V-cen; dv[:,1]=0; r=np.linalg.norm(dv,axis=1,keepdims=True); p.V=p.V+dv/np.maximum(r,1e-3)*(t**1.2*.42)[:,None]; p.V[:,1]-=t**1.25*3.3
    # below the hips the cloth follows hips and both thighs
    L,Rr=[geo.BONES.index(b) for b in ('LeftUpLeg','RightUpLeg')]; H=geo.BONES.index('Hips'); s=smooth(-.8,.8,p.V[:,0]); W=np.zeros_like(p.W); q=t**1.1*.62; W[:,H]=1-q; W[:,L]=q*s; W[:,Rr]=q*(1-s); k=smooth(.05,.35,t)[:,None]; p.W=p.W*(1-k)+W*k
    tr=~top; dn=geo.normals(p.V,p.F); p.V+=dn*(tr*np.interp(y,[-8,-6.5,-4,-1,.4],[.05,.22,.28,.02,-.12]))[:,None]; hem(p)
    N=Noise(6); w=np.array(cfg['wear'],float); maps(p,'male_casualsuit02',2048,lambda q,m:w*(.90+.2*N.fbm(q,1.6,3))[:,None],cfg['name']+'_kameez',normal=.35,weav=.3,extra=lambda c,h,P,m,ao:(c,h+folds(P,m,23,.80,.85))); return [fin(p),shoes(v,dele,'shoes01')]
def lap(p,V,n,lam=.6):
    e=np.concatenate([p.F[:,[i,(i+1)%4]] for i in range(4)]); e=np.unique(np.sort(e,1),axis=0); k=np.bincount(e.ravel(),minlength=len(V))[:,None].clip(1)
    for _ in range(n): s=np.zeros_like(V); np.add.at(s,e[:,0],V[e[:,1]]); np.add.at(s,e[:,1],V[e[:,0]]); V=V+lam*(s/k-V)
    return V
def rim(q,n=30,lam=.5):
    """straighten the open edges of a cut piece"""
    e=np.concatenate([q.F[:,[i,(i+1)%4]] for i in range(4)]); u,k=np.unique(np.sort(e,1),axis=0,return_counts=True); b=u[k==1]; V=q.V.copy(); c=np.bincount(b.ravel(),minlength=len(V))[:,None]; m=(c==2)[:,0]
    for i in range(2*n): s=np.zeros_like(V); np.add.at(s,b[:,0],V[b[:,1]]); np.add.at(s,b[:,1],V[b[:,0]]); V[m]+=(lam if i%2==0 else -lam*1.04)*(s[m]/c[m]-V[m]) if i<n else lam*(s[m]/c[m]-V[m])
    q.V=V; return q
def balaclava(v):
    """knitted mask over the whole head with one opening for the eyes"""
    c=CANON; body=np.zeros(len(v),bool); body[mh.VG['body']]=True; p=geo.cc(geo.cc(geo.base_part('mask',v,{'_c':CANON},keep=body&(c[:,1]>6.1)&(np.abs(c[:,0])<1.25)&((np.hypot(c[:,0],c[:,2])<1.6)|(c[:,1]>7))))); C=p.M['_c']; f=p.F; o=((np.abs(C[:,0])/.60)**4+(np.abs(C[:,1]-7.975)/.20)**4<1)&(C[:,2]>.5)&(C[:,1]>7.775+.13*np.exp(-(C[:,0]/.17)**2)); f=~o[f].any(1)
    p0=p.V.copy(); N=geo.normals(p.V,p.F); V=lap(p,p.V+N*.03,60); d=((V-p.V)*N).sum(1); V=V+N*np.maximum(0,.035-d)[:,None]; V=lap(p,V,6,.5); d=((V-p.V)*N).sum(1); V=V+N*np.maximum(0,.028-d)[:,None]; k=(np.exp(-((C[:,0]/.34)**2+((C[:,1]-7.66)/.26)**2)**2)*(C[:,2]>.6))[:,None]; p.V=V*(1-k)+(lap(p,p0,6)+N*.055)*k; p.M['_s']=p0; p.M['_n']=N; q=rim(geo.sub(p,f),14); d=((q.V-q.M['_s'])*q.M['_n']).sum(1); q.V=q.V+q.M['_n']*np.maximum(0,.04-d)[:,None]
    # roll of cloth round the opening
    C=q.M['_c']; r=((np.abs(C[:,0])/.60)**4+(np.abs(C[:,1]-7.975)/.20)**4)**.25; N=geo.normals(q.V,q.F); q.V=q.V+N*(.045*np.exp(-((r-1.10)/.09)**2)*(C[:,2]>.5))[:,None]; az=np.arctan2(C[:,0],C[:,2]-.3); q.UV=np.stack([az*1.1,C[:,1]*1.1],1); q.FUV=q.F.copy(); return fin(q)
def vest(v,push=.16):
    """plate carrier: the shirt's trunk pushed out, with pouches and shoulder straps"""
    pr,p=cloth('vest',v,'male_casualsuit04',push=lambda p:np.full(len(p.V),push)); p=geo.cc(p); C=p.M['_c']; ax=np.abs(C[:,0]); y=C[:,1]; keep=(ax<np.interp(y,[1.5,3.6,4.6,5.2,6.9],[2.2,2.1,1.55,1.35,1.30]))&(y>1.55)&(y<np.interp(ax,[0,.55,.75,1.4],[5.1,5.3,7,7])); f=keep[p.F].all(1); p.V=lap(p,p.V,6); q=rim(geo.sub(p,f),40); q=geo.cc(q); N=geo.normals(q.V,q.F); q.V=q.V+N*.05; q.UV=q.M['_c'][:,:2]*.35; q.FUV=q.F.copy(); return q
def masked(v,dele,cfg):
    pr,p=cloth('uniform',v,'male_casualsuit03',push=lambda p:np.where(p.M['_c'][:,1]>-.6,.05,.11)); dele|=pr.dele; hem(p); C=CANON; r=((np.abs(C[:,0])/.60)**4+(np.abs(C[:,1]-7.99)/.24)**4)**.25; dele|=(C[:,1]>6.75)&(C[:,1]<9.5)&(np.abs(C[:,0])<1.25)&((r>1.22)|(C[:,2]<.5))&((np.hypot(C[:,0],C[:,2])<1.6)|(C[:,1]>7))&(np.arange(len(C))<=mh.VG['body'].max())
    maps(p,'male_casualsuit03',2048,lambda q,m:multicam(q,9)*np.array([.62,.66,.62]),'masked_uniform',normal=1.25,weav=.35,extra=lambda c,h,P,m,ao:(c,h+folds(P,m,27,.7)))
    q=vest(v); X=np.array([1.,0,0]); ps=[]; HY=geo.joints(v)[0][geo.HEAD][1]
    for x in (-.86,-.29,.29,.86): ps.append(patch('po',q,(x,HY-4.05,2.4),X,(0,0,-1),.50,1.05,off=.20)); ps.append(patch('pf',q,(x,HY-3.72,2.5),X,(0,0,-1),.52,.36,off=.245))
    ps.append(patch('pd',q,(-.55,HY-2.55,2.4),X,(0,0,-1),.8,.55,off=.10)); ps.append(patch('ra',q,(.72,HY-2.45,2.4),X,(0,0,-1),.42,.95,off=.24)); m=merge('pouch',ps); m.M={}
    return [fin(p),fin(q),fin(m),balaclava(v),shoes(v,dele)]
def waskat(v,lo=-1.1):
    """sleeveless waistcoat worn open over the long shirt"""
    pr,p=cloth('waskat',v,'male_casualsuit04',push=lambda p:np.full(len(p.V),.19)); p=geo.cc(p); C=p.M['_c']; ax=np.abs(C[:,0]); y=C[:,1]; print('waskat y',y.min(),y.max())
    t=np.clip((1.6-y)/2.7,0,1); cen=np.array([0,0,p.V[ax<2][:,2].mean()]); dv=p.V-cen; dv[:,1]=0; r=np.linalg.norm(dv,axis=1,keepdims=True); p.V=lap(p,p.V,5)+dv/np.maximum(r,1e-3)*(t**1.1*.30)[:,None]
    keep=(ax<np.interp(y,[-1,1.5,3.6,4.6,5.2,6.9],[2.6,2.3,2.15,1.68,1.52,1.45]))&(y>.15)&(y<6.75); front=C[:,2]>.15; keep&=~(front&(ax<np.interp(y,[.1,1.5,3.4,5.2,6.4],[.42,.24,.22,.52,.62])))
    q=rim(geo.sub(p,keep[p.F].all(1)),40); q=geo.cc(q); N=geo.normals(q.V,q.F); q.V=q.V+N*.03; q.UV=q.M['_c'][:,:2]*.35; q.FUV=q.F.copy(); return fin(q)
def pouches(v,q,HY):
    X=np.array([1.,0,0]); ps=[]
    for x in (-.86,-.29,.29,.86): ps.append(patch('po',q,(x,HY-3.95,2.6),X,(0,0,-1),.50,1.05,off=.20)); ps.append(patch('pf',q,(x,HY-3.62,2.7),X,(0,0,-1),.52,.36,off=.245))
    m=merge('pouch',ps); m.M={}; return fin(m)
def topi(v):
    c,an,R=ringfit(v,8.44,8.62); return fin(loft('topi',c,an,[(R-.04,.02),(R+.015,-.01),(R+.025,.05),(R+.02,.28),(R*.97,.36),(R*.80,.41),(R*.45,.44),(R*.05,.45)],-10))
def over(k):
    def f(v,d,c):
        o=kameez(v,d,{**c,'name':k})
        if k=='fighter': q=vest(v,.24); o+=[fin(q),pouches(v,q,geo.joints(v)[0][geo.HEAD][1]),pakol(v,dict(captilt=-17,capup=.05))]
        if k in('fighter2','civ1','civ2'): o.append(waskat(v))
        if k in('civ2','fighter2'): o.append(topi(v))
        return o
    return f
WEAR=dict(masked=masked,general=general,qaderi=qaderi,agent=agent,soldier=soldier,soldier2=soldier,**{k:over(k) for k in ('fighter','fighter2','civ1','civ2','civ3')})
