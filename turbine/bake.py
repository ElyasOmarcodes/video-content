"""height maps -> hgt binaries + ground colour maps (rgb = colour, a = 1 land / 0 water) and the tree list"""
import numpy as np,cv2,json
rng=np.random.default_rng(4)
F=np.load('ph/far.npy'); N=np.load('ph/near.npy'); FK,NK=52000.,6400.
F=cv2.resize(F,(2048,2048),interpolation=cv2.INTER_CUBIC); N=cv2.resize(cv2.GaussianBlur(N,(0,0),2.2),(1024,1024),interpolation=cv2.INTER_CUBIC)
def noise(n,octs,seed):
    r=np.random.default_rng(seed); o=np.zeros((n,n),np.float32)
    for c,a in octs: o+=a*cv2.resize(r.random((c,c)).astype(np.float32)-.5,(n,n),interpolation=cv2.INTER_CUBIC)
    return o
# far map: small relief on the near one so slopes are not glassy
N=N+noise(1024,[(40,3),(90,1.6),(200,.7)],3)
c=slice(340,684); q=N[c,c]; i=np.unravel_index(np.argmax(cv2.GaussianBlur(q,(0,0),6)),q.shape); py,px=i[0]+340,i[1]+340
sx=(px/1024-.5)*NK; sz=(py/1024-.5)*NK; h0=float(N[py,px]); print('summit',sx,sz,h0)
def paint(m,K,seed):
    n=m.shape[0]; s=K/n; gy,gx=np.gradient(cv2.GaussianBlur(m,(0,0),1.2),s); sl=np.hypot(gx,gy)
    a=noise(n,[(max(4,int(K/900)),.9),(max(8,int(K/300)),.6),(min(n,int(K/90)),.45)],seed); b=noise(n,[(int(K/2200)+3,1.)],seed+1); f=noise(n,[(n//2,1.),(n,.8)],seed+2)
    meadow=np.array([.115,.19,.032])[None,None]*(1+.55*b[...,None])+np.array([.05,.035,.0])[None,None]*np.clip(a+.2,0,1)[...,None]
    forest=np.array([.018,.042,.014])[None,None]*(1+.7*f[...,None]); rock=np.array([.30,.285,.26])[None,None]*(1+.5*f[...,None]); snow=np.array([.86,.89,.95])[None,None]
    S=lambda x,e,g:np.clip((x-e)/(g-e),0,1)**2*(3-2*np.clip((x-e)/(g-e),0,1))
    wf=S(a*1.1+sl*1.15,.30,.44)*(1-S(m,1500,1750)); wr=S(sl+(m-1500)/3500+.15*a,.62,.95)*S(m,1050,1500); ws=S(m+260*a-420*sl,1850,2250)
    alp=np.array([.16,.17,.06])[None,None]; meadow=meadow*(1-S(m,1300,1900)[...,None])+alp*S(m,1300,1900)[...,None]
    C=meadow; 
    for w,k in((wf,forest),(wr,rock),(ws,snow)): C=C*(1-w[...,None])+k*w[...,None]
    water=(cv2.GaussianBlur((sl<.0006).astype(np.float32),(0,0),2)>.93)&(m<430)
    C=np.where(water[...,None],np.array([.02,.055,.085])[None,None],C); return np.clip(C,0,1),wf,(~water).astype(np.uint8)
def srgb(c): return (np.where(c<.0031308,c*12.92,1.055*np.clip(c,1e-6,1)**(1/2.4)-.055)*255+.5).astype(np.uint8)
CF,wF,lF=paint(F,FK,20); CN,wN,lN=paint(N,NK,40)
# clearing round the turbine
Y,X=np.mgrid[0:1024,0:1024]; d=np.hypot((X-px)*NK/1024,(Y-py)*NK/1024); k=np.clip((d-170)/120,0,1)[...,None]; mead=np.array([.115,.19,.032])*(1+.3*noise(1024,[(60,1.)],9)[...,None]); wN=wN*k[...,0]; CN=CN*k+mead*(1-k)
for nm,C in(('far',CF),('near',CN)): cv2.imwrite(f'w/tex/{nm}_c.jpg',srgb(C)[...,::-1],[1,93])
cv2.imwrite('w/tex/far_l.png',lF*255)
F.astype('<f4').tofile('w/tex/far.bin'); N.astype('<f4').tofile('w/tex/near.bin')
# trees in the near square, thick where the forest colour is
M=260000; u=rng.random((M,2)); ix=(u*1023).astype(int); p=wN[ix[:,1],ix[:,0]]; r=np.hypot((u[:,0]-px/1024)*NK,(u[:,1]-py/1024)*NK); keep=(rng.random(M)<p*.95)&(r<2600)|((rng.random(M)<.0022)&(r>150)&(r<1500))
t=np.c_[(u[keep]-.5)*NK]; print('trees',len(t)); t.astype('<f4').tofile('w/tex/trees.bin')
json.dump(dict(FK=FK,NK=NK,sx=sx,sz=sz,h0=h0,trees=len(t)),open('w/tex/world.json','w')); cv2.imwrite('view_col.jpg',np.hstack([cv2.resize(srgb(C)[...,::-1],(900,900)) for C in(CF,CN)]))
