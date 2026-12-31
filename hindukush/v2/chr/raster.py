import numpy as np, cv2
def draw(P,Z,T,C,size,bg=(90,110,130)):
    """painter's raster. P Nx2 px, Z depth (bigger=nearer), T tris, C per-tri rgb"""
    s=4; im=np.full((size[1],size[0],3),bg,np.uint8); a=(P[T[:,1]]-P[T[:,0]]); b=(P[T[:,2]]-P[T[:,0]])
    front=(a[:,0]*b[:,1]-a[:,1]*b[:,0])<0
    o=np.argsort(Z[T].mean(1)); 
    for i in o[front[o]]: cv2.fillConvexPoly(im,np.round(P[T[i]]*2**s).astype(np.int32),[int(x) for x in C[i]],cv2.LINE_AA,s)
    return im
def tricolor(tex,uv):
    h,w=tex.shape[:2]; c=0
    for k in ((.6,.2,.2),(.2,.6,.2),(.2,.2,.6),(1/3,1/3,1/3)):
        p=(uv*np.array(k)[None,:,None]).sum(1); c=c+tex[np.clip(((1-p[:,1])*h).astype(int),0,h-1),np.clip((p[:,0]*w).astype(int),0,w-1)].astype(float)
    return c/4
