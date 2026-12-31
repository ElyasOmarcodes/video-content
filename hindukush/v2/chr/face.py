"""skin texture (colour, normal, roughness) and all facial hair of one person"""
from build import *
def stroke(h,X,Y,ok,pts,w,d):
    pts=np.array(pts,float); m=np.full(X.shape,9.,np.float32)
    for a,b in zip(pts[:-1],pts[1:]):
        t=np.clip(((X-a[0])*(b[0]-a[0])+(Y-a[1])*(b[1]-a[1]))/((b-a)**2).sum(),0,1); m=np.minimum(m,np.hypot(X-a[0]-t*(b[0]-a[0]),Y-a[1]-t*(b[1]-a[1])))
    e=np.where(ok,1,0); return h-d*np.exp(-(m/w)**2)*e+d*.45*np.exp(-((m-2.1*w)/(1.3*w))**2)*e
def weave(S,f=1.): y,x=np.indices((S,S)); return (np.sin(x*2.1*f+y*2.1*f)+np.sin(y*3.1*f)*.4).astype(np.float32)
def headtex(q,cfg,name,S=2048):
    lo,hi=q.UV.min(0),q.UV.max(0); ouv=q.UV.copy(); s=(hi-lo).max(); q.UV=(q.UV-lo)/s
    # uv is per uv-vertex, positions per vertex: rasterise corner-wise
    n=q.F.size; idx=np.arange(n).reshape(-1,4); C=q.M['_c'][q.F.ravel()]; 
    (P,U),m=posmap(idx,idx,q.UV[q.FUV.ravel()],[C,ouv[q.FUV.ravel()]],S)
    X,Y,Z=P[...,0],P[...,1],P[...,2]; AX=np.abs(X); front=Z>.55
    src=cv2.imread(mh.A+'/skins/textures/'+cfg['skin'])[...,::-1].astype(np.float32); b=lookup(src,U); p=P[m]; N1,N2=Noise(3),Noise(4)
    lin=(b/255)**2.2; ck=m&(AX>.3)&(AX<.55)&(Y>7.55)&(Y<7.8)&front; mean=np.median(lin[ck],0); tgt=(np.array(cfg['tone'])/255)**2.2
    lum=lin.mean(-1,keepdims=True); lin=lum*(mean/mean.mean())*.35+lin*.65           # calmer hue variation than the photo skin
    r=np.clip(lin/mean,0,3); r=r**cfg.get('contrast',.9); c=r*tgt
    g=lambda x0,y0,sx,sy:np.exp(-((AX-x0)/sx)**2-((Y-y0)/sy)**2)*front
    red=g(0,7.6,.16,.14)*.9+g(.42,7.66,.17,.15)*.75+(AX>.68)*.6*(Y>7.4)*(Y<8.3); c*=1+(np.array([1.10,.86,.82])-1)*(red*cfg.get('red',1))[...,None]
    eye=g(.29,7.93,.19,.075); c*=1-(eye*cfg.get('eyebag',.22))[...,None]*np.array([.8,1.,.9]); c*=1-(g(.29,8.06,.2,.05)*.18)[...,None]
    mot=np.zeros(m.shape,np.float32); mot[m]=N1.fbm(p,5,4); c*=(1+(mot-.5)*.28)[...,None]; mo2=np.zeros(m.shape,np.float32); mo2[m]=N2.fbm(p,1.6,2); c*=1+((mo2-.5)*.25)[...,None]*np.array([.4,1.,1.1])
    # height: pores, fine creases, wrinkles
    rng=np.random.default_rng(1); fine=gaussian_filter(rng.random((S,S)).astype(np.float32),.8)-.5; fine2=gaussian_filter(rng.random((S,S)).astype(np.float32),2.2)-.5
    det=lum[...,0]/np.maximum(cv2.GaussianBlur(lum[...,0].astype(np.float32),(0,0),9),1e-4)-1; h=fine*1.3+fine2*3.2+np.clip(det,-.4,.4)*2.2*cfg.get('detail',1)
    W=cfg.get('wrinkle',1.)
    for y0,a in ((8.36,.9),(8.47,1.),(8.585,.8)): h=stroke(h,X,Y+.018*np.sin(X*9+y0*7)-.05*(1-(X/.45)**2)*0,front&(AX<.47),[(-.42,y0-.03),(-.18,y0+.018),(0,y0-.006),(.18,y0+.018),(.42,y0-.03)],.011,.55*a*W)
    for sx in (-1,1):
        h=stroke(h,X,Y,front,[(sx*.062,8.06),(sx*.075,8.17),(sx*.066,8.27)],.011,1.1*cfg.get('glab',1.))
        h=stroke(h,X,Y,front,[(sx*.19,7.60),(sx*.27,7.47),(sx*.33,7.32),(sx*.335,7.22)],.017,1.2*cfg.get('naso',1.))
        h=stroke(h,X,Y,front,[(sx*.15,7.90),(sx*.25,7.855),(sx*.37,7.875)],.013,.55*W)
        for a in (.10,.0,-.10): h=stroke(h,X,Y,Z>.3,[(sx*.47,8.0+a*.35),(sx*.56,8.0+a*1.0)],.007,.4*W)
    # lips
    lip=smooth(.27,.21,AX)*smooth(7.215,7.245,Y)*smooth(7.405,7.37,Y)*front; c=c*(1-lip[...,None])+lip[...,None]*(c*np.array(cfg.get('lip',[.86,.62,.60])))
    rough=np.full(m.shape,.62,np.float32)-.13*g(0,7.7,.14,.3)-.12*g(0,8.45,.4,.2)-.07*g(.42,7.75,.15,.12)-.1*lip+(mot-.5)*.12
    if cfg.get('tee'):                                # undershirt painted on the chest
        yl=np.interp(AX,[0,.3,.55,.8,1.2],[6.27,6.33,6.48,6.6,6.7]); yl=np.where(Z>.2,yl,6.7); k=smooth(.02,-.02,Y-yl)*m; rib=np.exp(-((Y-yl+.07)/.05)**2); c=c*(1-k[...,None])+(np.array(cfg['tee'])/255)**2.2*(1+.0*k[...,None])*k[...,None]*(1-.25*np.exp(-((Y-yl+.14)/.012)**2))[...,None]; h=h*(1-k)+k*(weave(S)*.8+rib*np.sin(X*220)*.6-6*np.exp(-((Y-yl+.14)/.014)**2)); rough=rough*(1-k)+.92*k
    # under the hair: shadowed scalp, and beard shadow
    hc=(np.array(cfg['haircol'])/255)**2.2; sc=np.zeros(m.shape,np.float32); sc[m]=cfg['hairdens'](p); c=c*(1-.86*sc[...,None])+hc*.8*.86*sc[...,None]
    bd=np.zeros(m.shape,np.float32); bd[m]=cfg['beardshade'](p); st=(gaussian_filter(rng.random((S,S)).astype(np.float32),.75)-.5)*5; dots=smooth(-.1,.75,st)
    c=c*(1-(bd*(.42+.45*dots)*cfg.get('shade',.5))[...,None]*(1-hc*3).clip(.5,1)); h+=bd*dots*.3; rough+=bd*.1
    rgb=np.clip(c,0,1)**(1/2.2)*255; savergb(OUT+name+'_skin.jpg',bleed(rgb,m)); nm=nmap(cv2.GaussianBlur(h.astype(np.float32),(0,0),.7),cfg.get('bump',.95)); nm[~m]=[0,0,1]; saven(OUT+name+'_skin_n.jpg',nm); R=np.clip(rough,.3,1); savergb(OUT+name+'_skin_r.jpg',bleed(np.stack([np.zeros_like(R),R*255,np.zeros_like(R)],-1),m)); return P,m
def handtex(q,cfg,name,S=1024):
    src=cv2.imread(mh.A+'/skins/textures/'+cfg['skin'])[...,::-1].astype(np.float32); src=cv2.resize(src,(S,S),interpolation=cv2.INTER_AREA); lin=(src/255)**2.2; uv=q.UV; px=lin[((1-uv[:,1])*S).astype(int).clip(0,S-1),(uv[:,0]*S).astype(int).clip(0,S-1)]; mean=np.median(px,0); tgt=(np.array(cfg['tone'])/255)**2.2
    lum=lin.mean(-1,keepdims=True); l=(lum*(mean/mean.mean())*.4+lin*.6)/mean; c=np.clip(l,0,2.5)*tgt*.94; savergb(OUT+name+'_hand.jpg',np.clip(c,0,1)**(1/2.2)*255); g=lum[...,0].astype(np.float32); saven(OUT+name+'_hand_n.jpg',nmap(np.clip(g/np.maximum(cv2.GaussianBlur(g,(0,0),7),1e-4)-1,-.4,.4),4.))
# ---- facial hair masks/combs
def brow(C,k=1.,slant=0.):
    ax=np.abs(C[:,0]); yc=np.interp(ax,[.09,.2,.33,.46,.58],[8.10,8.14,8.172,8.165,8.115])+slant*np.interp(ax,[.09,.33],[1,0]); t=np.interp(ax,[.07,.1,.2,.33,.46,.58,.62],[0,.034,.040,.036,.028,.012,0])*k; return np.where((C[:,2]>.8)&(t>0),smooth(1.,.55,np.abs(C[:,1]-yc)/np.maximum(t,1e-4)),0.)
def browcomb(C,P): s=np.sign(C[:,0]); ax=np.abs(C[:,0]); u=np.interp(ax,[.08,.2,.35,.55],[1.1,.45,.02,-.30]); return np.stack([s,u,-.2*np.ones(len(s))],1)
def moust(droop=.16,wide=.36,top=7.50):
    def f(C):
        ax=np.abs(C[:,0]); y=C[:,1]; up=np.interp(ax,[0,.1,.2,.3,wide+.03],[top-.03,top,top-.035,top-.085,top-.17]); lo=np.interp(ax,[0,.04,.2,.26,wide,wide+.03],[7.40,7.385,7.375,7.33,7.33-droop,7.36-droop]); return np.where((C[:,2]>.7)&(ax<wide+.03),smooth(up,up-.02,y)*smooth(lo-.012,lo+.012,y),0.)
    return f
def moustcomb(C,P): s=np.sign(C[:,0]+1e-6); ax=np.abs(C[:,0]); return np.stack([s*np.interp(ax,[0,.1,.25,.4],[.0,.5,.66,.12]),-np.interp(ax,[0,.1,.25,.4],[1,.72,.75,1.]),np.full(len(s),.15)],1)
def goatee(w=.27):
    def f(C):
        ax=np.abs(C[:,0]); y=C[:,1]; top=np.interp(ax,[0,.05,.07,.16,.22,w,w+.06],[7.205,7.20,7.13,7.10,7.16,7.24,7.2]); return np.where(C[:,2]>.55,smooth(w+.07,w-.01,ax)*smooth(top,top-.03,y)*smooth(6.80,6.90,y),0.)
    return f
def beardarea(C):
    """whole shaved/stubbled region: moustache, chin, jaw, cheeks up to the sideburns"""
    ax=np.abs(C[:,0]); y,z=C[:,1],C[:,2]; up=np.interp(ax,[0,.12,.22,.30,.42,.55,.66],[7.49,7.50,7.45,7.36,7.42,7.62,7.95]); lip=np.exp(-((ax/.25)**6))*smooth(7.20,7.235,y)*smooth(7.41,7.375,y); lo=np.interp(z,[.2,.8,1.4],[7.02,6.72,6.72]); return smooth(up+.05,up-.05,y)*smooth(lo-.08,lo+.06,y)*(1-lip)*smooth(.25,.45,z)
def beardcomb(C,P): s=np.sign(C[:,0]); ax=np.abs(C[:,0]); return np.stack([s*np.interp(ax,[0,.3,.6],[.1,.15,0]),np.full(len(s),-1.),np.interp(ax,[0,.3,.6],[.25,.2,.35])],1)
def headcomb(part=0.,back=1.):
    def f(C,P):
        az,el=sph(C); t=smooth(25,58,el); s=np.sign(C[:,0]+1e-6); side=np.stack([s*.05,np.full(len(s),-.75),np.full(len(s),-.65)],1); bk=np.stack([s*.05,np.full(len(s),-1.),np.zeros(len(s))],1); top=np.stack([s*.25+part,np.full(len(s),.1),np.full(len(s),-back)],1); k=smooth(95,140,az)[:,None]; return (side*(1-k)+bk*k)*(1-t[:,None])+top*t[:,None]
    return f
