"""real relief: open terrain tiles (AWS open data, terrarium encoding) -> height maps"""
import math,sys,urllib.request as u,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor as TP
def xy(lon,lat,z): n=2**z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def get(z,x,y):
    d=u.urlopen(u.Request(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',headers={'User-Agent':'terrain-fetch/1.0'}),timeout=60).read(); a=cv2.imdecode(np.frombuffer(d,np.uint8),1)[...,::-1].astype(np.float32); return a[...,0]*256+a[...,1]+a[...,2]/256-32768
def area(w,s,e,n,z):
    x0,y1=xy(w,s,z); x1,y0=xy(e,n,z); X=range(int(x0),int(x1)+1); Y=range(int(y0),int(y1)+1)
    with TP(12) as p: t=list(p.map(lambda a:get(z,*a),[(x,y) for y in Y for x in X]))
    m=np.vstack([np.hstack(t[i*len(X):(i+1)*len(X)]) for i in range(len(Y))]); k=lambda v,o:int((v-o)*256); return m[k(y0,Y[0]):k(y1,Y[0]),k(x0,X[0]):k(x1,X[0])]
if __name__=='__main__':
    a=area(60,23.2,78.5,39,6); print(a.shape,a.min(),a.max()); np.save('dem/region.npy',a)
    b=area(70.6,35.6,71.9,36.6,10); print(b.shape,b.min(),b.max()); np.save('dem/ridge.npy',b)
    v=lambda m:cv2.applyColorMap(((m-m.min())/(m.max()-m.min())*255).astype(np.uint8),cv2.COLORMAP_BONE); cv2.imwrite('view/t.jpg',np.hstack([cv2.resize(v(a),(700,700)),cv2.resize(v(b),(700,700))]))
