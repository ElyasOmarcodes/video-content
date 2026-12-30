"""canal route (least-cost, gently falling contour line from the 13th-century dam to the Alhambra) + the Darro, saved for shot s06
usage: valley_paths.py overpass_waterways.json"""
import numpy as np, json, math, os, sys
from skimage.graph import MCP_Geometric
from scipy.ndimage import gaussian_filter1d
H=os.path.dirname(os.path.abspath(__file__)); V=np.load(H+'/terrain.npz')['valley']; X0,Y0,D=-2500,-3500,15
ij=lambda x,y:(int(round((y-Y0)/D)),int(round((x-X0)/D)))
a,b=(5070,214),(650,150); za,zb=V[ij(*a)],V[ij(*b)]; ny,nx=V.shape; xs=X0+np.arange(nx)*D; ys=Y0+np.arange(ny)*D
t=np.clip((a[0]-xs)/(a[0]-b[0]),0,1); zt=za+4+(zb-za-4)*t; dz=V-zt[None,:]
gy,gx=np.gradient(V,D); cost=1+(dz/11.)**2+4*np.clip(dz,0,None)/20+.8*np.hypot(gx,gy); cost[ys>420]*=6
m=MCP_Geometric(cost); m.find_costs([ij(*a)],[ij(*b)]); P=np.array(m.traceback(ij(*b)),float); P=np.stack([X0+P[:,1]*D,Y0+P[:,0]*D],1)
P=np.vstack([P,[(357,136),(240,60),(120,0),(20,10)]]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; u=np.arange(0,s[-1],12); P=np.stack([np.interp(u,s,P[:,k]) for k in (0,1)],1); P=np.stack([gaussian_filter1d(P[:,k],2.2,mode='nearest') for k in (0,1)],1)
L=np.hypot(*np.diff(P,axis=0).T).sum(); print('canal length m',round(L),'fall',float(za),float(zb))
E=json.load(open(sys.argv[1]))['elements']; R=[]
for e in E:
    if e.get('type')=='way' and e.get('tags',{}).get('name')=='Río Darro' and 'geometry' in e:
        R.append([(round((n['lon']+3.5890)*111320*math.cos(math.radians(37.1772)),1),round((n['lat']-37.1772)*110990,1)) for n in e['geometry']])
json.dump(dict(canal=P.round(1).tolist(),darro=R),open(H+'/valley_paths.json','w')); print(len(P),[len(r) for r in R], P[0],P[-1])
