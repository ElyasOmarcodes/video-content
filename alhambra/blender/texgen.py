"""Procedural Nasrid ornament: zellij strapwork, sebka lattice, arabesque scrolls, carved inscriptions."""
import numpy as np, math, os, sys
from PIL import Image, ImageDraw, ImageFont, features
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'data', 'tex'); os.makedirs(OUT, exist_ok=True)
FD = os.path.join(HERE, '..', 'assets', 'fonts')
RAQM = features.check('raqm')
def shape(t):
    if RAQM: return t
    raise SystemExit('Pillow needs raqm for Arabic shaping')
def save(n, a, q=92):
    a = np.clip(a, 0, 1); Image.fromarray((a*255+.5).astype('u1')).save(f'{OUT}/{n}.jpg', quality=q); print(n, a.shape, flush=True)
def font(n, s): return ImageFont.truetype(f'{FD}/{n}.ttf', s, layout_engine=ImageFont.Layout.RAQM)

# ---------- zellij: polygons-in-contact on the 4.8.8 tiling ----------
def strap(N=1024, reps=2, ang=67.5, lw=.026, period=None):
    """returns label image + strap mask, seamless"""
    ss = 2; M = N*ss; T = M/reps; im = Image.new('L', (M, M), 0); d = ImageDraw.Draw(im); W = max(2, int(lw*T))
    R = T/2/math.cos(math.pi/8)   # octagon circumradius when octagons touch
    def poly(cx, cy, n, r, rot): return [(cx+r*math.cos(rot+2*math.pi*i/n), cy+r*math.sin(rot+2*math.pi*i/n)) for i in range(n)]
    def pic(P):
        n = len(P); th = math.radians(ang); rays = []
        for i in range(n):
            a, b = np.array(P[i]), np.array(P[(i+1) % n]); m = (a+b)/2; e = (b-a)/np.linalg.norm(b-a); nrm = np.array((-e[1], e[0]))
            c = np.mean(P, 0); nrm = nrm if (c-m)@nrm > 0 else -nrm
            rays.append((m, e*math.cos(th)+nrm*math.sin(th), -e*math.cos(th)+nrm*math.sin(th)))
        for i in range(n):
            m0, r0, _ = rays[i]; m1, _, l1 = rays[(i+1) % n]
            A = np.array([r0, -l1]).T
            if abs(np.linalg.det(A)) < 1e-9: continue
            s = np.linalg.solve(A, m1-m0); X = m0+r0*s[0]
            for q in (m0, m1): d.line([tuple(q), tuple(X)], fill=255, width=W); 
            d.ellipse([X[0]-W/2, X[1]-W/2, X[0]+W/2, X[1]+W/2], fill=255)
    side = 2*R*math.sin(math.pi/8)
    for i in range(-1, reps+1):
        for j in range(-1, reps+1):
            pic(poly((i+.5)*T, (j+.5)*T, 8, R, math.pi/8)); pic(poly(i*T, j*T, 4, side/math.sqrt(2), 0))
            # inner 8-star rosette
            c = ((i+.5)*T, (j+.5)*T); r = T*.155
            for q in (0, math.pi/4): d.polygon(poly(*c, 4, r, q), outline=255, width=max(2, int(W*.6)))
    m = np.asarray(im.resize((N, N), Image.LANCZOS))/255.
    return m
def zellij(N=1024):
    m = strap(N); lab, n = ndi.label(np.pad(m, 0) < .35); ar = ndi.sum(np.ones_like(lab), lab, np.arange(1, n+1)); 
    # classes by area away from borders
    cls = {}; pal = [(.03, .13, .36), (.02, .30, .22), (.75, .42, .07), (.045, .045, .06), (.10, .36, .55), (.62, .20, .05)]
    big = sorted({int(round(math.log(max(a, 1))*4)) for a in ar if a > 60}, reverse=True); col = np.ones((N, N, 3))*.88; rg = np.random.default_rng(3)
    for i, a in enumerate(ar):
        k = int(round(math.log(max(a, 1))*4)); c = np.array(pal[big.index(k) % len(pal)] if k in big else pal[3]); msk = lab == i+1; col[msk] = c*(.85+.3*rg.random())
    sm = np.clip((m-.25)/.3, 0, 1)[..., None]; col = col*(1-sm)+np.array((.86, .82, .74))*sm
    h = np.clip(1-ndi.gaussian_filter((np.abs(m-.3) < .16).astype(float), 1.0)*1.2, 0, 1)
    save('zellij', col); save('zellij_h', h)
# ---------- relief helpers ----------
def rounded(mask, r):
    dt = ndi.distance_transform_edt(mask > .5); x = np.clip(dt/r, 0, 1); return np.sqrt(1-(1-x)**2)
def leaf_poly(x, y, a, L, w, curl=.35, n=14):
    pts = []
    for sgn in (1, -1):
        rr = range(n+1) if sgn > 0 else range(n, -1, -1)
        for i in rr:
            t = i/n; wd = w*math.sin(math.pi*t**.75)*(1-.25*t); u = L*t; v = sgn*wd+curl*L*t*t; pts.append((x+u*math.cos(a)-v*math.sin(a), y+u*math.sin(a)+v*math.cos(a)))
    return pts
def scrolls(W, H, cell, mask=None, seed=1, ss=2, mirror=True, lw=.045):
    """interlocking spiral vines with palmettes; optional mask restricts drawing"""
    w, h = W*ss, H*ss; c = cell*ss; im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); hw = w/2 if mirror else w; cols = int(math.ceil(hw/c))+1; rows = int(math.ceil(h/(c*.86)))+1; lwp = max(2, int(lw*c))
    def P(poly_, fill=255):
        d.polygon(poly_, fill=fill)
        if mirror: d.polygon([(w-x, y) for x, y in poly_], fill=fill)
    def Ln(p):
        d.line(p, fill=255, width=lwp, joint='curve')
        if mirror: d.line([(w-x, y) for x, y in p], fill=255, width=lwp, joint='curve')
    for r in range(-1, rows+1):
        for k in range(-1, cols+1):
            cx = (k+.5+(r % 2)*.5)*c; cy = (r+.5)*c*.86; s = 1 if (k+r) % 2 else -1; a0 = (k*2.1+r*1.3)
            pts = []
            for i in range(70):
                t = i/69; rad = c*.50*(1-t)**.85+c*.05; a = a0+s*t*4.3*math.pi*.92; pts.append((cx+rad*math.cos(a), cy+rad*math.sin(a)))
            Ln(pts)
            for i in range(4, 62, 7):
                x, y = pts[i]; x2, y2 = pts[i+1]; ta = math.atan2(y2-y, x2-x); L = c*(.23-.13*i/69)
                P(leaf_poly(x, y, ta+s*.95, L, L*.27, .30*s)); 
                if i % 2 == 0: P(leaf_poly(x, y, ta-s*.85, L*.85, L*.23, -.30*s))
            for q in range(5): P(leaf_poly(cx, cy, a0+q*2*math.pi/5, c*.125, c*.034, 0))
            d.ellipse([cx-c*.028, cy-c*.028, cx+c*.028, cy+c*.028], fill=0)
    return np.asarray(im.resize((W, H), Image.LANCZOS))/255.
def text_mask(W, H, t, fnt, size, cx, cy, stretch=1.0, width=None):
    f = font(fnt, size); bb = f.getbbox(t); w, h = bb[2]-bb[0], bb[3]-bb[1]; im = Image.new('L', (w+40, h+40), 0); ImageDraw.Draw(im).text((20-bb[0], 20-bb[1]), t, font=f, fill=255)
    if width: k = width/w; im = im.resize((int(im.width*k), int(im.height*k*stretch)), Image.LANCZOS)
    elif stretch != 1: im = im.resize((im.width, int(im.height*stretch)), Image.LANCZOS)
    o = Image.new('L', (W, H), 0); o.paste(im, (int(cx-im.width/2), int(cy-im.height/2))); return np.asarray(o)/255.
def sebka(N=1024, nx=4, ny=3):
    y, x = np.mgrid[0:N, 0:N]/N; f = np.cos(2*np.pi*x*nx)*1.0+np.cos(2*np.pi*y*ny)+.22*np.cos(4*np.pi*x*nx)*np.cos(4*np.pi*y*ny)
    rib = np.clip(1-np.abs(f)/.24, 0, 1); rib2 = np.clip(1-np.abs(np.abs(f)-1.02)/.16, 0, 1); core = np.clip((np.abs(f)-1.5)/.3, 0, 1)
    h = np.maximum(np.maximum(np.sqrt(np.clip(rib, 0, 1)), .72*np.sqrt(rib2)), .6*np.sqrt(core)); hole = (h < .22).astype(float)
    save('sebka_h', .08+.92*h); save('sebka_a', 1-ndi.gaussian_filter(hole, .8))
def arab(N=1024):
    m = scrolls(N, N, N/3.0, seed=2); save('arab_h', .12+.88*rounded(m, N*.010)*(.75+.25*ndi.gaussian_filter(m, 6)))
def frieze(W=2048, H=512):
    bg = scrolls(W, H, H*.52, ss=2, mirror=False, lw=.035); t = text_mask(W, H, 'ولا غالب إلا الله', 'Amiri-Bold', 300, W/2, H*.52, 1.28, W*.86)
    keep = ndi.gaussian_filter(t, 5) < .10; h = np.maximum(.10+.42*rounded(bg*keep, 5), .10+.90*rounded(t, 7)*(t > .5))
    b = np.zeros((H, W)); 
    for y0 in (10, H-34): b[y0:y0+24] = 1
    h = np.maximum(h, .75*rounded(b, 9)); save('frieze_h', h); save('frieze_m', ndi.gaussian_filter((t > .5).astype(float), .8))
def basin(W=2976, H=512):
    """first verse of Ibn Zamrak's poem, the text actually carved on the rim of the lion fountain (two panels, right to left)"""
    bg = scrolls(W, H, H*.45, ss=2, mirror=False, lw=.03); t = np.maximum(text_mask(W, H, 'تبارك من أعطى الإمام محمدا', 'Amiri-Bold', 260, W*.75, H*.5, 1.25, W*.43), text_mask(W, H, 'مغاني زانت بالجمال المغانيا', 'Amiri-Bold', 260, W*.25, H*.5, 1.25, W*.43))
    keep = ndi.gaussian_filter(t, 5) < .10; h = np.maximum(.16+.26*rounded(bg*keep, 5), .16+.84*rounded(t, 6)*(t > .5)); b = np.zeros((H, W))
    for y0 in (8, H-30): b[y0:y0+22] = 1
    for x0 in (0, W//2-9, W-9): b[:, x0:x0+18 if x0 else 9] = 1
    save('basin_h', np.maximum(h, .7*rounded(b, 8)))
def wall(PX=600):
    """tall carved wall 3.6 m x 6.4 m. height map + text mask + zone map"""
    global rounded
    _r = rounded; rounded = lambda m, r: _r(m, r*PX/400)
    W, H = int(3.6*PX), int(6.4*PX); Y, X = np.mgrid[0:H, 0:W]; h = np.full((H, W), .10); zone = np.zeros((H, W)); u = lambda m: m*PX
    def band(y0, y1, val, r=10):
        m = np.zeros((H, W)); m[int(u(y0)):int(u(y1))] = 1; return val*rounded(m, r)
    def into(y0, y1, arr): 
        a, b = int(u(y0)), int(u(y1)); h[a:b] = np.maximum(h[a:b], arr[:b-a])
    # 0-1.35 m sebka field
    f = (np.cos(2*np.pi*(X/u(.45)))+np.cos(2*np.pi*(Y/u(.62)))+.22*np.cos(4*np.pi*X/u(.45))*np.cos(4*np.pi*Y/u(.62))); rib = np.sqrt(np.clip(1-np.abs(f)/.22, 0, 1)); rib2 = .75*np.sqrt(np.clip(1-np.abs(np.abs(f)-1.0)/.14, 0, 1)); sc = scrolls(W, int(u(1.4)), u(.23), lw=.05)
    into(0, 1.35, np.maximum(np.maximum(rib, rib2)[:int(u(1.35))], .10+.45*rounded(sc, 3)[:int(u(1.35))]))
    # frieze kufic-like repeated motto bands at 1.45-1.85 and 4.35-4.75
    for yb in (1.45, 4.42):
        hh = int(u(.42)); bg = scrolls(W, hh, u(.20), mirror=False, lw=.05); tt = np.zeros((hh, W))
        for k in range(3): tt = np.maximum(tt, text_mask(W, hh, 'ولا غالب إلا الله', 'Amiri-Bold', 200, W*(k+.5)/3, hh*.52, 1.25, W*.30))
        keep = ndi.gaussian_filter(tt, 3) < .1; into(yb, yb+.42, np.maximum(.10+.40*rounded(bg*keep, 3), .10+.85*rounded(tt, 4)*(tt > .5))); a = int(u(yb)); zone[a:a+hh] = np.maximum(zone[a:a+hh], .5*(tt > .5))
    # centre field 1.98 - 4.30 with lobed cartouche
    cy, cx = u(3.14), W/2; th = np.arctan2(Y-cy, X-cx); r = np.hypot((X-cx)/u(1.52), (Y-cy)/u(1.02)); lob = r/(1+.055*np.abs(np.cos(th*8))**.6-.03)
    inside = lob < 1; ring = np.abs(lob-1.0) < .030; ring2 = np.abs(lob-.915) < .014
    a, b = int(u(1.98)), int(u(4.30)); bg = scrolls(W, b-a, u(.40), lw=.04); fine = scrolls(W, b-a, u(.27), lw=.045)
    t1 = text_mask(W, b-a, 'ولا غالب', 'Amiri-Bold', 420, W/2+u(.0), cy-a-u(.37), 1.10, u(2.02)); t2 = text_mask(W, b-a, 'إلا الله', 'Amiri-Bold', 420, W/2-u(.0), cy-a+u(.40), 1.10, u(1.86)); t = np.maximum(t1, t2)
    keep = ndi.gaussian_filter(t, 5) < .10; ins = inside[a:b]
    f_in = np.where(ins & keep, .12+.34*rounded(fine*(keep&ins), 4), 0); f_out = np.where(~ins, .12+.60*rounded(bg*(~ins), 6), 0)
    fld = np.maximum(f_in, f_out); fld = np.maximum(fld, .95*rounded(ring[a:b], 8)); fld = np.maximum(fld, .7*rounded(ring2[a:b], 4)); fld = np.maximum(fld, .14+.86*rounded(t, 9)*(t > .5))
    into(1.98, 4.30, fld); zone[a:b] = np.where(t > .5, 1, zone[a:b])
    # mouldings
    for y0, y1 in ((1.37, 1.44), (1.88, 1.96), (4.32, 4.40), (4.86, 4.95), (5.0, 5.04)): h = np.maximum(h, band(y0, y1, .9, 9))
    h[int(u(5.05)):] = .55
    save('wall_h', h, 95); save('wall_m', ndi.gaussian_filter((zone > .9).astype(float), .8)); save('wall_m2', ndi.gaussian_filter((np.abs(zone-.5) < .1).astype(float), .8))
JOBS = dict(basin=basin, zellij=zellij, sebka=sebka, arab=arab, frieze=frieze, wall=wall)
if __name__ == '__main__':
    for k in (sys.argv[1:] or JOBS): JOBS[k]()
