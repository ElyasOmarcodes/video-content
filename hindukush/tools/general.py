import json,struct,io,sys,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
src,dst=sys.argv[1:3]; VAR=sys.argv[3] if len(sys.argv)>3 else ''; N=2048
b=open(src,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=bytearray(b[28+n:])
CT={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def acc(i):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; c=NC[a['type']]; t=CT[a['componentType']]; st=v.get('byteStride') or c*np.dtype(t).itemsize
    o=v.get('byteOffset',0)+a.get('byteOffset',0); raw=np.frombuffer(B,np.uint8,count=st*(a['count']-1)+c*np.dtype(t).itemsize,offset=o)
    idx=np.arange(a['count'])[:,None]*st+np.arange(c*np.dtype(t).itemsize); return raw[idx].reshape(-1).view(t).reshape(-1,c).copy(),(o,st,c,t)
P=J['meshes'][0]['primitives'][0]; pos,pi=acc(P['attributes']['POSITION']); nor,_=acc(P['attributes']['NORMAL']); uv,_=acc(P['attributes']['TEXCOORD_0']); I=acc(P['indices'])[0].reshape(-1,3).astype(np.int64)
im=next(k for k in J['images'] if 'basecolor' in k['name']); v=J['bufferViews'][im['bufferView']]
base=np.asarray(Image.open(io.BytesIO(bytes(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]))).convert('RGB').resize((N,N)),np.float32)/255
# ---------- texel -> rest position
import os
if os.path.exists('pm.npz'): q=np.load('pm.npz'); pm,nm,hit=q['pm'],q['nm'],q['hit']
else:
    pm=np.zeros((N,N,3),np.float32); nm=np.zeros((N,N,3),np.float32); hit=np.zeros((N,N),bool)
    U=uv*N; T=U[I]; ext=np.ceil((T.max(1)-T.min(1)).max(1)).astype(int); 
    for lo,hi in [(0,3),(3,6),(6,12),(12,25),(25,60),(60,400)]:
        s=np.where((ext>=lo)&(ext<hi))[0]
        if not len(s): continue
        k=int(hi*1.5)+1; g=np.array([(i,j) for i in range(k+1) for j in range(k+1-i)],np.float32)/k; w=np.stack([g[:,0],g[:,1],1-g.sum(1)],1)
        for c in np.array_split(s,max(1,len(s)*len(w)//4000000)):
            t=np.einsum('kv,nvd->nkd',w,T[c]).reshape(-1,2); p=np.einsum('kv,nvd->nkd',w,pos[I[c]]).reshape(-1,3); q=np.einsum('kv,nvd->nkd',w,nor[I[c]]).reshape(-1,3)
            x=np.clip(t[:,0].astype(int),0,N-1); y=np.clip(t[:,1].astype(int),0,N-1); pm[y,x]=p; nm[y,x]=q; hit[y,x]=1
    _,ix=nd.distance_transform_edt(~hit,return_indices=True); pm=pm[ix[0],ix[1]]; nm=nm[ix[0],ix[1]]; 
    np.savez('pm.npz',pm=pm,nm=nm,hit=hit)
X,Y,Z=pm[...,0],pm[...,1],pm[...,2]; ax=abs(X); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rgb=lambda h:np.array([h>>16&255,h>>8&255,h&255],np.float32)/255
rng=np.random.default_rng(7)
def noise(scale,sx=1,sy=1,sz=1):   # smooth random value at the 3D position
    V=nd.gaussian_filter(rng.standard_normal((48,64,48)).astype(np.float32),1.0,mode='wrap'); V/=V.std()
    return nd.map_coordinates(V,[X/scale/sx+20,Y/scale/sy+20,Z/scale/sz+20],order=1,mode='wrap')
def mix(c,col,m): return c*(1-m[...,None])+np.asarray(col)*m[...,None]
# ---------- skin / cloth split from the original paint
dr=base[...,0]-base[...,2]; lum=base.mean(-1)
head=(Y>1.515)|((Y>1.478)&(Z>.03)); neckin=(Y>1.42)&(nd.gaussian_filter(dr,1.5)>.10)&(ax<.12); hand=(ax>.415)&(Y<1.05)&(Y>.6)
skinm=head|neckin
out=np.zeros((N,N,3),np.float32)
# ---------- camouflage (light multicam)
c=np.broadcast_to(rgb(0xb7a27c),(N,N,3)).copy()
f=lambda m,t,w=.10:ss(t-w,t+w,m)
c=mix(c,rgb(0x8d8a5c),f(noise(.030,1.5,.9,1.5),.35)); c=mix(c,rgb(0x5f6a40),f(noise(.026,1.7,.8,1.7),.75)); c=mix(c,rgb(0x6b4d33),f(noise(.022,1.9,.75,1.9),.95)); c=mix(c,rgb(0xdccda6),f(noise(.016,1.8,.8,1.8),1.35)); c=mix(c,rgb(0x3f3022),f(noise(.014,1.9,.7,1.9),1.7))
front=Z>0.0; torso=(Y>.93)&(Y<1.45)&(ax<.2)
def rect(x0,x1,y0,y1,r=.004): return ss(x0-r,x0,X)*(1-ss(x1,x1+r,X))*ss(y0-r,y0,Y)*(1-ss(y1,y1+r,Y))*front
def edge(x0,x1,y0,y1,w=.004): return np.clip(rect(x0,x1,y0,y1,.0015)-rect(x0+w,x1-w,y0+w,y1-w,.0015),0,1)
for s in(-1,1):
    a,bb=sorted((s*.045,s*.15)); c=mix(c,c*.93,rect(a,bb,1.185,1.315)*torso); c=mix(c,rgb(0x3d3322),.75*edge(a,bb,1.185,1.315)*torso); c=mix(c,rgb(0x3d3322),.75*edge(a-.003,bb+.003,1.275,1.32)*torso)
    c=mix(c,rgb(0x4a5230),rect(a-.002,bb+.002,1.330,1.352)*torso); c=mix(c,rgb(0xd9b64a),.9*rect(a+.012,bb-.012,1.338,1.344)*torso*(np.sin(X*900)>-.3))
c=mix(c,rgb(0x3d3322),.7*edge(-.022,.022,.80,1.47,.003)*torso)
belt=(Y>.945)&(Y<.985)&(ax<.24); c[belt]=rgb(0x3a3324); c[belt&(ax<.028)&front]=rgb(0xa98b43)
c=mix(c,c*.55,(ss(.935,.945,Y)-ss(.945,.95,Y))*(ax<.24)); 
# sleeve patch: black / red / green flag on his upper left arm
arm=(ax>.225)&(Y>1.14)&(Y<1.21)&front; c[arm&(X>0)&(ax<.262)]=rgb(0x181818); c[arm&(X>0)&(ax>=.262)&(ax<.292)]=rgb(0xb3202a); c[arm&(X>0)&(ax>=.292)&(ax<.325)]=rgb(0x1f7a45)
if VAR:
    col={'civ1':0xb9ab8c,'civ2':0x6f7f86,'civ3':0x8a7358,'suit':0x16181d}[VAR]; c=np.broadcast_to(rgb(col),(N,N,3)).copy()
    if VAR=='suit':
        c=mix(c,rgb(0xd9d9d6),((ax<.035*(Y-1.18)/.25)&(Y>1.18)&(Y<1.47)&front).astype(np.float32)); c=mix(c,rgb(0x5b1118),((ax<.012+.01*(1.45-Y))&(Y>1.18)&(Y<1.46)&front).astype(np.float32))
    else: c=mix(c,c*.6,((ax<.0025)&front&(Y>1.1)&(Y<1.46)).astype(np.float32))
c*=(.93+.07*np.clip(noise(.05),-2,2)[...,None])
# folds from the original cloth painting give soft wrinkles
g=lum/np.maximum(nd.gaussian_filter(lum,24),.02); c*=np.clip(1+(g-1)*.55,.7,1.25)[...,None]
out=c
# boots
boot=Y<.105; bc=np.broadcast_to(rgb(0x7a5a3a),(N,N,3)).copy(); bc[Y<.026]=rgb(0x2a211a); bc=mix(bc,rgb(0x3b2a1c),((np.sin(Y*420)>.55)&(ax<.16)&(Z>.02)&(Y>.05)).astype(np.float32)*.7); out[boot]=bc[boot]
# ---------- skin
sk=np.broadcast_to(rgb(0xc98d68),(N,N,3)).copy()
face=Z>.0
blush=np.exp(-(((ax-.045)/.022)**2+((Y-1.595)/.022)**2)); sk=mix(sk,rgb(0xc9704f),.33*blush*face)
nose=np.exp(-((X/.017)**2+((Y-1.592)/.018)**2)); sk=mix(sk,rgb(0xc46a4c),.33*nose*face)
sk=mix(sk,rgb(0xdca57e),.35*ss(1.66,1.71,Y)*(1-ss(.03,.07,ax))*face)
sock=np.exp(-(((ax-.034)/.022)**2+((Y-1.637)/.013)**2)); sk=mix(sk,rgb(0x8d5640),.42*sock*face)
stub=(1-ss(1.572,1.592,Y+.10*np.clip(ax-.04,0,1)*0))*ss(1.485,1.50,Y)*ss(-.03,.03,Z); sk=mix(sk,rgb(0x5f473b),.45*stub)
goat=np.exp(-((X/.024)**2+((Y-1.518)/.018)**2)); sk=mix(sk,rgb(0x1c1512),.72*np.clip(goat*1.25,0,1)*face)
lip=np.exp(-((X/.021)**4+((Y-1.5495)/.0065)**4)); sk=mix(sk,rgb(0xa5574a),.8*lip*face); seam=np.exp(-((X/.024)**6+((Y-1.5525)/.0016)**2)); sk=mix(sk,rgb(0x4a201b),.7*seam*face)
ear=(ax>.078)&(Y>1.585)&(Y<1.66)&(Z<.02); sk=mix(sk,rgb(0xb9694e),.35*ear)
for y0,w in((1.690,.0016),(1.704,.0016),(1.717,.0015)): sk=mix(sk,rgb(0x9a6246),.55*np.exp(-((Y-y0-.004*np.cos(X*60))/w)**2)*(1-ss(.03,.045,ax))*face)
for s in(-1,1): sk=mix(sk,rgb(0x8a5139),.5*np.exp(-((X-s*.008)/.0016)**2)*ss(1.652,1.657,Y)*(1-ss(1.668,1.676,Y))*face)
sk*=np.clip(1+(g-1)*.22,.85,1.12)[...,None]
L2=lum[...,None]; eyc=np.where(L2>.42,np.clip(L2*1.45,0,.93)*np.array([1,.97,.94]),base*np.array([.62,.55,.55]))
# eyes: clean cartoon eyes in the lids of the model
ex,ey_=ax-.0345,Y-1.6415; op=np.clip(1-((ex/.0148)**2+(ey_/(.0066-.0012*(ex/.0148)**2))**2),-1,1); wht=ss(0,.12,op)*face
sk=mix(sk,rgb(0x24140f),ss(-.34,-.12,op)*(ey_>-.001)*face); sk=mix(sk,rgb(0x8a4c3c),.5*ss(-.3,-.1,op)*(ey_<=-.001)*face)
r=np.hypot(ex,ey_-.0006); e3=np.broadcast_to(rgb(0xf1ebe2),(N,N,3)).copy()*(1-.35*ss(.0,.006,ey_))[...,None]; e3=mix(e3,rgb(0x24140c),1-ss(.0062,.0067,r)); e3=mix(e3,rgb(0x5d3419),1-ss(.0050,.0058,r)); e3=mix(e3,rgb(0x0c0705),1-ss(.0025,.0031,r))
e3=mix(e3,[1,1,1],1-ss(.0011,.0016,np.hypot(X-np.sign(X)*.0345+.0019,ey_-.0027))); sk=sk*(1-wht[...,None])+e3*wht[...,None]
hairc=np.broadcast_to(rgb(0x15110f),(N,N,3))*(.7+.9*np.clip(lum*3.0,0,1))[...,None]
hairmask=((lum<.30)&(Y>1.60)&~((Z>.045)&(Y<1.68)))|((Y>1.53)&(Z<.012)&(lum<.24)&(Y<1.62)&(ax>.055)&(ax<.088)&(Z>-.02)); hairmask=nd.gaussian_filter(nd.binary_opening(hairmask|((lum<.3)&(Z<-.01)&(Y>1.52)),iterations=2).astype(np.float32),1.2)
sk=mix(sk,0,hairmask*0)*(1-hairmask[...,None])+hairc*hairmask[...,None]
brow=np.exp(-(((ax-.036)/.0245)**4+((Y-1.6605-.10*(ax-.036)+4.0*(ax-.036)**2)/.0062)**4)); sk=mix(sk,rgb(0x100c0b),np.clip(brow*1.5,0,1)*face)
if VAR:
    bm=nd.gaussian_filter(((lum<.50)&(Y<1.60)&(Y>1.485)&(Z>-.03)&~((abs(Y-1.5495)<.007)&(ax<.024))&(dr<.30)).astype(np.float32),2.); bc_={'civ1':0x3a2a20,'civ2':0x8b8580,'civ3':0x1d1613,'suit':0x15110f}[VAR]; sk=mix(sk,rgb(bc_),np.clip(bm*1.2,0,1)); sk*={'civ1':.96,'civ2':1.04,'civ3':.82,'suit':.9}[VAR]
S=nd.gaussian_filter((skinm).astype(np.float32),1)[...,None]; sk=sk*(.035 if VAR=='suit' else 1); out=out*(1-S)+sk*S
hs=np.broadcast_to(rgb(0xc58a66),(N,N,3))*np.clip(1+(g-1)*.5,.8,1.15)[...,None]
# wrist position on this T-pose-ish rig: skin beyond |x|>.40
hm=(ax>.452)[...,None]; out=np.where(hm,hs,out); cuff=(ax>.43)&(ax<=.452); out[cuff]*=.72
out[~hit&(nd.distance_transform_edt(~hit)>12)]=.1
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save(dst+'.png')
# ---------- geometry
x,y,z=pos.T; a=abs(x); p2=pos.copy()
_,wi=np.unique(np.round(pos*2e5).astype(np.int64),axis=0,return_inverse=True); wi=wi.reshape(-1); nw=wi.max()+1; E=wi[I]; e0=np.concatenate([E[:,0],E[:,1],E[:,2],E[:,1],E[:,2],E[:,0]]); e1=np.concatenate([E[:,1],E[:,2],E[:,0],E[:,0],E[:,1],E[:,2]]); cnt=np.maximum(np.bincount(e0,minlength=nw),1)
def weld(v): return np.stack([np.bincount(wi,v[:,k],nw) for k in range(3)],1)/np.bincount(wi,minlength=nw)[:,None]
def smooth(v,m,it):
    q=weld(v); mw=np.bincount(wi,m,nw)/np.bincount(wi,minlength=nw)
    for _ in range(it): q+=(np.stack([np.bincount(e0,q[e1,k],nw) for k in range(3)],1)/cnt[:,None]-q)*mw[:,None]
    return v+(q[wi]-weld(v)[wi])
p2=smooth(p2,(1-ss(1.57,1.60,y))*ss(1.47,1.49,y)*ss(-.05,-.02,z)*(1-np.exp(-((x/.032)**4+((y-1.552)/.016)**4)))*.9,40)
p2=smooth(p2,ss(.18,.205,a)*(1-ss(.33,.36,a))*(y>1.0)*.95,220)
p2=smooth(p2,ss(.33,.35,a)*(1-ss(.455,.47,a))*(y>.8)*.5,10)
f=lambda e0,e1,v:ss(e0,e1,v)
sl=f(.17,.24,a)*(1-f(.446,.453,a))*(y>.7); p2+=nor*(sl*(.010+.013*f(.27,.36,a)))[:,None]                      # loose sleeves
wr=np.sin(y*150+a*60)*.0022*sl; p2+=nor*wr[:,None]
tor=(1-f(.17,.24,a))*f(.93,.99,y)*(1-f(1.40,1.445,y)); p2+=nor*(tor*.010)[:,None]
leg=f(.10,.16,y)*(1-f(.80,.93,y))*(a<.3); p2+=nor*(leg*.008)[:,None]
p2[:,2]+=.030*np.exp(-((x/.13)**2+((y-1.08)/.11)**2))*(z>0)                                 # a little belly
h=y>1.47; hw=f(1.465,1.50,y)
ns=np.exp(-((x/.017)**2))*np.exp(-((y-1.596)/.026)**2)*f(.085,.105,z); p2[:,2]-=ns*.013; p2[:,1]+=ns*.005; p2[:,0]+=np.sign(x)*.0035*np.exp(-(((a-.013)/.008)**2+((y-1.592)/.011)**2))*(z>.07)
p2[:,0]*=1+.075*hw*np.exp(-((y-1.55)/.075)**2)                                             # broader jaw and cheeks
ey=np.exp(-(((a-.0345)/.024)**2+((y-1.6415)/.014)**2))*(z>.03); p2[:,0]+=np.sign(x)*(a-.0345)*.20*ey; p2[:,1]+=(y-1.6415)*.38*ey
q=weld(p2); fn=np.cross(q[E[:,1]]-q[E[:,0]],q[E[:,2]]-q[E[:,0]]); vn=np.stack([sum(np.bincount(E[:,j],fn[:,k],nw) for j in range(3)) for k in range(3)],1); vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9
o,st,cn,tp=acc(P['attributes']['NORMAL'])[1]; arr=np.frombuffer(B,np.uint8).copy(); arr[(o+np.arange(len(p2))[:,None]*st+np.arange(12))]=np.frombuffer(vn[wi].astype(np.float32).tobytes(),np.uint8).reshape(-1,12); B=bytearray(arr.tobytes())
o,st,cn,tp=pi; raw=np.frombuffer(p2.astype(np.float32).tobytes(),np.uint8).reshape(-1,12); arr=np.frombuffer(B,np.uint8).copy(); arr[(o+np.arange(len(p2))[:,None]*st+np.arange(12))]=raw; B=bytearray(arr.tobytes())
# ---------- new GLB: new paint, original normal map, no metal map
buf=io.BytesIO(); Image.open(dst+'.png').save(buf,'JPEG',quality=93); img=buf.getvalue(); J['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':len(img)}); B+=img; B+=b'\0'*(-len(B)%4)
im['bufferView']=len(J['bufferViews'])-1; im['mimeType']='image/jpeg'; J['buffers'][0]['byteLength']=len(B)
m=J['materials'][0]['pbrMetallicRoughness']; J['materials'][0].pop('normalTexture',None); m.pop('metallicRoughnessTexture',None); m['roughnessFactor']=.8; m['metallicFactor']=0
j=json.dumps(J).encode(); j+=b' '*(-len(j)%4); open(dst,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(B))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(B),b'BIN\0')+B)

for yy in(1.44,1.46,1.47,1.48,1.50):
    k=(abs(p2[:,1]-yy)<.004)&(abs(p2[:,0])<.12); q=p2[k]; print(yy,'x',np.abs(q[:,0]).max().round(3),'z',q[:,2].min().round(3),q[:,2].max().round(3), 'front@x0',q[abs(q[:,0])<.01][:,2].max().round(3),'side z',q[np.abs(q[:,0])>np.abs(q[:,0]).max()*.93][:,2].mean().round(3))
