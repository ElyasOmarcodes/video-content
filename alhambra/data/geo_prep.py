import json,math,requests,io,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
LAT0,LON0=37.1772,-3.5890
def tile(lat,lon,z):
    n=2**z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def dem(z,N,W,S,E):
    x0,y0=tile(N,W,z); x1,y1=tile(S,E,z); X=range(int(x0),int(x1)+1);Y=range(int(y0),int(y1)+1)
    def g(t):
        for k in range(5):
            try:
                r=requests.get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png',timeout=20)
                if r.ok: return t,np.array(Image.open(io.BytesIO(r.content)).convert('RGB')).astype(float)
            except Exception: pass
        raise SystemExit(('miss',t))
    with ThreadPoolExecutor(16) as p: res=list(p.map(g,[(x,y) for x in X for y in Y]))
    H=np.zeros((len(Y)*256,len(X)*256))
    for (x,y),a in res: H[(y-Y[0])*256:(y-Y[0]+1)*256,(x-X[0])*256:(x-X[0]+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
    return H,X[0]*256,Y[0]*256
kx=111320*math.cos(math.radians(LAT0)); ky=110950
def xy(lon,lat): return ((lon-LON0)*kx,(lat-LAT0)*ky)
def grid(H,px,py,z,xmin,xmax,ymin,ymax,step):
    from scipy.ndimage import map_coordinates
    xs=np.arange(xmin,xmax+step/2,step); ys=np.arange(ymin,ymax+step/2,step); XX,YY=np.meshgrid(xs,ys)
    lon=LON0+XX/kx; lat=LAT0+YY/ky; n=2**z*256
    u=(lon+180)/360*n-px-.5; v=(1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-py-.5
    return map_coordinates(H,[v,u],order=3,mode='nearest').astype('f4')
if __name__=='__main__':
    H,px,py=dem(15,37.205,-3.625,37.155,-3.52); print(H.shape,H.min(),H.max())
    near=grid(H,px,py,15,-2400,2400,-2000,2000,8.0); 
    d=np.load('geo/dem13.npz'); 
    far=grid(d['H'],int(d['x0'])*256,int(d['y0'])*256,13,-5500,26000,-16500,8500,50.0)
    valley=grid(d['H'],int(d['x0'])*256,int(d['y0'])*256,13,-2500,9500,-3500,5500,15.0)
    np.savez_compressed('geo/terrain.npz',near=near,far=far,valley=valley)
    print(near.shape,near.min(),near.max(),far.shape,far.max(),valley.shape)
    w=json.load(open('geo/q2.2.json'))['elements']
    for e in w:
        t=e.get('tags',{})
        if t.get('name','') in('Acequia Real de la Alhambra','Presa Real del S. XIII') or t.get('waterway')=='ditch' and 'Real' in t.get('name',''):
            g=[xy(p['lon'],p['lat']) for p in e.get('geometry',[])] ; print(e['type'],e['id'],t.get('name'),[(round(a),round(b)) for a,b in g][:60], [len(m.get('geometry',[])) for m in e.get('members',[])][:20])
