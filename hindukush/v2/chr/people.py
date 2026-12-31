from face import *
import time,re
def cloth(name,v,prox,sub=1,push=None,edit=None):
    pr=geo.Proxy(mh.A+f'/clothes/{prox}/{prox}'); p=pr.part(name,v,{'_c':CANON}); 
    if push is not None: p.V=p.V+geo.normals(p.V,p.F)*push(p)[:,None]
    for _ in range(sub): p=geo.cc(p)
    return pr,p
def hairs(q,cfg,rng):
    sk=hair.Skin(q.V,q.F,q.N,q.W,{k:m for k,m in q.M.items() if k[0]!='_'},q.M['_c']); hs=[hair.grow(sk,rng=rng,name=n,**kw) for n,kw in cfg['strands'].items()]
    for h in hs:
        if h['name']=='hair': h['M']={}
    return hs
def eyes(v):
    pr=geo.Proxy(mh.A+'/eyes/high-poly/high-poly'); p=pr.part('eyes',v,{'_c':CANON}); l=p.M['_c'][:,0]>0; p.W[:]=0; p.W[l,geo.BONES.index('EyeL')]=1; p.W[~l,geo.BONES.index('EyeR')]=1; p.M={}; c=(p.UV[p.FUV].mean(1)[:,0]>.86)&(p.UV[p.FUV].mean(1)[:,1]<.14); a=geo.sub(p,~c); b=geo.sub(p,c); b.name='cornea'; return a,b
def lashes(v):
    pr=geo.Proxy(mh.A+'/eyelashes/eyelashes02/eyelashes02'); return pr.part('lashes',v,MORPH)
rng=np.random.default_rng(7); nz=Noise(11)
def general():
    line=[(0,30),(9,30),(17,33),(25,37),(34,33),(43,22),(53,12),(60,0),(69,-9),(84,-9),(100,-12),(120,-32),(180,-38)]; hm=hairmask(line,2.5,nz)
    cfg=dict(fit='general',weight=.64,muscle=.62,height=.52,skull=.055,t={'neck/neck-scale-horiz-incr':.55,'neck/neck-scale-depth-incr':.35,'neck/neck-double-incr':.2,'stomach/stomach-pregnant-incr':.22,'torso/torso-scale-horiz-incr':.35,'head/head-fat-incr':.45,'cheek/l-cheek-volume-incr':.3,'cheek/r-cheek-volume-incr':.3,'nose/nose-scale-depth-incr':.12,'nose/nose-point-down':.0},expr={'browDown':.55,'squint':.10},
        skin='middleage_lightskinned_male_diffuse.png',tone=(196,146,112),haircol=(24,19,17),hairdens=lambda C:hm(C)*.97,beardshade=lambda C:np.maximum(beardarea(C)*.75,goatee()(C)),shade=.62,wrinkle=1.15,glab=1.5,naso=1.35,red=.6,eyebag=.3,tee=(158,134,100))
    top=lambda C:np.interp(sph(C)[1],[-40,0,30,60],[.06,.10,.19,.30])
    cfg['strands']=dict(hair=dict(dens=hm,n=52000,comb=headcomb(.25),length=top,up=.55,off=(.01,.07),width=.0026,noise=.13,clump=.45,clumps=2600,seg=5),brows=dict(dens=lambda C:brow(C,1.05,-.035),n=4600,comb=browcomb,length=lambda C:np.interp(np.abs(C[:,0]),[.08,.3,.45,.6],[.08,.10,.07,.04]),up=.45,off=(.008,.03),width=.0022,noise=.2,seg=4),
        moustache=dict(dens=moust(.11,.345),n=36000,comb=moustcomb,length=lambda C:np.interp(np.abs(C[:,0]),[0,.2,.37],[.18,.22,.20]),up=.75,off=(.02,.09),width=.0026,noise=.24,seg=5,clump=.4,clumps=900,gravity=.25),
        goatee=dict(dens=goatee(),n=9000,comb=beardcomb,length=lambda C:.055+0*C[:,0],up=.9,off=(.008,.035),width=.0023,noise=.25,seg=3))
    return cfg
def qaderi():
    line=[(0,26),(20,27),(38,27),(48,20),(56,8),(62,-4),(70,-13),(84,-10),(100,-14),(120,-34),(180,-40)]; hm=hairmask(line,3,nz)
    dens=lambda C:beardarea(C)
    cfg=dict(fit='qaderi',weight=.72,muscle=.6,height=.5,skull=.03,t={'neck/neck-scale-horiz-incr':.8,'neck/neck-scale-depth-incr':.5,'neck/neck-double-incr':.35,'stomach/stomach-pregnant-incr':.2,'nose/nose-scale-depth-incr':.1,'mouth/mouth-lowerlip-volume-incr':.55,'mouth/mouth-upperlip-volume-incr':.45,'head/head-fat-incr':.55,'cheek/l-cheek-volume-incr':.35,'cheek/r-cheek-volume-incr':.35,'nose/nose-width3-incr':.25},expr={'browSad':.22,'browUp':.22,'smile':.22},
        skin='middleage_lightskinned_male_diffuse2.png',tone=(163,112,84),haircol=(17,14,13),hairdens=lambda C:hm(C)*.97,beardshade=dens,shade=.62,wrinkle=.6,glab=.45,naso=1.,red=.55,eyebag=.28,lip=[.86,.74,.74],tee=(60,94,118))
    cfg['strands']=dict(hair=dict(dens=hm,n=40000,comb=lambda C,P:np.where((sph(C)[0]<48)[:,None],np.array([.25,-.75,.45]),headcomb()(C,P)),length=lambda C:np.interp(sph(C)[0],[0,48,60,180],[.46,.42,.14,.12]),up=.55,off=(.015,.09),width=.0027,noise=.2,curl=.75,curlf=1.3,clump=.75,clumps=700,seg=8),
        brows=dict(dens=lambda C:brow(C,.72)*.75,n=2300,comb=browcomb,length=lambda C:np.interp(np.abs(C[:,0]),[.08,.3,.45,.6],[.065,.075,.055,.03]),up=.4,off=(.006,.02),width=.0019,noise=.22,seg=4),
        moustache=dict(dens=moust(.05,.29),n=5200,comb=moustcomb,length=lambda C:.032+0*C[:,0],up=.7,off=(.008,.04),width=.0022,noise=.25,seg=3),
        goatee=dict(dens=lambda C:dens(C)*np.interp(np.abs(C[:,0]),[0,.3,.6],[1,.5,.25]),n=15000,comb=beardcomb,length=lambda C:.016+0*C[:,0],up=1.,off=(.006,.025),width=.0018,noise=.3,seg=2))
    return cfg
def someone(seed,age=.68,weight=.6,race=dict(asian=.12,african=.10),amp=.38,n=16):
    """an invented face: random mild shape targets, nobody in particular"""
    r=np.random.default_rng(seed); D=mh.D+'/targets/'; import glob
    L=[f"{g}/{os.path.basename(f)[:-10]}" for g in ('head','forehead','nose','mouth','chin') for f in sorted(glob.glob(D+g+'/*.target.gz')) if not any(b in f for b in ('trans-in','trans-out','trans-back','trans-forw','angle','age','scale-horiz-decr','cleft','dimple','flar','greek'))]
    t={}
    for k in r.permutation(len(L)):
        b=re.sub('-(incr|decr|up|down|in|out|concave|convex|compress|uncompress)$','',L[k])
        if len(t)<n and not any(x.startswith(b) for x in t): t[L[k]]=float(r.uniform(.1,amp))
    return dict(age=age,weight=weight,race=race,targets=t)
def grooming(cfg,line,beard=0,hairlen=.16,stub=.4,seed=0):
    hm=hairmask(line,2.8,nz); cfg.update(hairdens=lambda C:hm(C)*.97,beardshade=lambda C:beardarea(C)*(.95 if beard else stub),shade=.7)
    cfg['strands']=dict(hair=dict(dens=hm,n=34000,comb=headcomb(.4*(-1)**seed),length=lambda C:np.interp(sph(C)[1],[-40,0,30,60],[.05,.08,hairlen,hairlen*1.3]),up=.6,off=(.01,.07),width=.003,noise=.2,clump=.4,clumps=2000,seg=4),
        brows=dict(dens=lambda C:brow(C,.85),n=2600,comb=browcomb,length=lambda C:np.interp(np.abs(C[:,0]),[.08,.3,.45,.6],[.07,.09,.06,.035]),up=.45,off=(.008,.025),width=.0022,noise=.2,seg=3))
    if beard: cfg['strands'].update(moustache=dict(dens=moust(.05,.30),n=9000,comb=moustcomb,length=lambda C:.07+0*C[:,0],up=.7,off=(.01,.05),width=.0026,noise=.25,seg=3),goatee=dict(dens=lambda C:beardarea(C)*.95,n=30000,comb=beardcomb,length=lambda C:beard*np.interp(C[:,1],[6.8,7.1,7.6],[1,.8,.35]),up=.8,off=(.01,.07),width=.0026,noise=.3,seg=3))
    return cfg
STD=[(0,33),(12,33),(24,36),(36,33),(46,22),(55,8),(62,-6),(72,-10),(84,-10),(100,-13),(120,-34),(180,-40)]
def _p(seed,tone,skin='middleage_lightskinned_male_diffuse.png',**k): return dict(base=someone(seed,k.pop('age',.68)),weight=k.pop('weight',.58),muscle=.58,height=k.pop('height',.52),t={},expr=k.pop('expr',{}),skin=skin,tone=tone,haircol=k.pop('haircol',(26,21,18)),wrinkle=.8,glab=.7,red=.5,**k)
def agent(): return grooming(_p(21,(188,142,110),weight=.56,height=.6,expr={'browDown':.35,'squint':.2}),STD,0,.2,.35)
def soldier(): return grooming(_p(33,(170,122,92),age=.6,weight=.52,height=.55),STD,0,.10,.5,1)
def soldier2(): return grooming(_p(58,(178,130,98),age=.7,weight=.6,height=.5),STD,.02,.10,.6)
def fighter2(): return grooming(_p(83,(158,112,84),age=.72,weight=.56,wear=(92,98,92)),STD,.24,.2)
def masked():
    c=grooming(_p(91,(166,118,88),age=.62,weight=.55,height=.6,expr={'browDown':.55,'squint':.25}),STD,0,.05,.1); c['tee']=(24,25,27); c['strands'].pop('hair'); return c
def fighter(): return grooming(_p(45,(164,116,86),age=.66,weight=.5,wear=(118,104,82)),STD,.16,.2)
def civ1(): return grooming(_p(52,(186,138,106),weight=.62,wear=(196,190,176)),STD,.12,.18)
def civ2(): return grooming(_p(67,(172,122,92),age=.85,weight=.6,wear=(108,120,132),haircol=(92,88,84)),STD,.22,.12)
def civ3(): return grooming(_p(78,(180,132,100),age=.58,weight=.48,wear=(128,104,78)),STD,0,.22,.5,1)
if __name__=='__main__':
    t0=time.time(); who=sys.argv[1]; cfg=globals()[who](); v=body(cfg); J,_=geo.joints(v); parts=[]
    dele=np.zeros(len(v),bool)
    if len(sys.argv)<3:
        import dress; parts+=dress.WEAR[who](v,dele,cfg)
    skin=headbody(v,dele,cfg); hs=hairs(skin[0],cfg,rng); print('hair',round(time.time()-t0,1)); headtex(skin[0],cfg,who); handtex(skin[1],cfg,who)
    parts+=[fin(q,q.N) for q in skin]+[fin(e) for e in eyes(v)]+[fin(lashes(v))]+hs; geo.glb(OUT+who+'.glb',parts,J); print(who,round(time.time()-t0,1),[ (p['name'],len(p['T'])) for p in parts])
