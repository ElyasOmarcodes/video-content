import sys; sys.path.insert(0,'.')
import dem,numpy as np,cv2,math
la,lo=47.355,9.45
def box(km): dy=km/111.2; dx=km/(111.32*math.cos(math.radians(la))); return lo-dx,la-dy,lo+dx,la+dy
a=dem.area(*box(26),12); b=dem.area(*box(3.2),14); print(a.shape,a.min(),a.max(),b.shape,b.min(),b.max()); np.save('ph/far.npy',a); np.save('ph/near.npy',b)
def hs(m,px): gy,gx=np.gradient(m,px); s=(-gx*.6+gy*.6+1)/np.sqrt(1+gx**2+gy**2)/1.36; return (np.clip(s,0,1)*255).astype(np.uint8)
cv2.imwrite('view_dem.jpg',np.hstack([cv2.resize(hs(a,52000/a.shape[1]),(900,900)),cv2.resize(hs(b,6400/b.shape[1]),(900,900))]))
