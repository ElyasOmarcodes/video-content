"""Signed-distance-field sculpting (numpy + marching cubes): horse, rider, lion."""
import numpy as np, sys, os
from skimage.measure import marching_cubes
from concurrent.futures import ThreadPoolExecutor
class G:
    def __init__(s, lo, hi, h):
        s.lo = np.array(lo, float); s.h = h; n = np.ceil((np.array(hi)-s.lo)/h).astype(int)+1
        a = [np.arange(k)*h+l for k, l in zip(n, lo)]; s.X, s.Y, s.Z = [q.astype('f4') for q in np.meshgrid(*a, indexing='ij')]
    def mesh(s, d):
        v, f, _, _ = marching_cubes(np.asarray(d, 'f4'), 0, spacing=(s.h,)*3); return v+s.lo, f[:, ::-1]
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)
def smax(a, b, k): return -smin(-a, -b, k)
def U(k, *ds):
    r = ds[0]
    for d in ds[1:]: r = smin(r, d, k)
    return r
def cone(g, a, b, ra, rb, sy=1.0):
    """round cone a->b; sy scales lateral width"""
    a = np.array(a, 'f4'); b = np.array(b, 'f4'); ba = b-a; L2 = float((ba**2).sum())+1e-9
    px, py, pz = g.X-a[0], g.Y-a[1], g.Z-a[2]
    t = np.clip((px*ba[0]+py*ba[1]+pz*ba[2])/L2, 0, 1)
    d = np.sqrt((px-t*ba[0])**2+((py-t*ba[1])/sy)**2+(pz-t*ba[2])**2)
    return d-(ra+(rb-ra)*t)
def chain(g, pts, k=.05, sy=1.0): return U(k, *[cone(g, p[:3], q[:3], p[3], q[3], sy) for p, q in zip(pts, pts[1:])])
def ell(g, c, r, rot=0):
    x, y, z = g.X-c[0], g.Y-c[1], g.Z-c[2]
    if rot: ca, sa = np.cos(rot), np.sin(rot); x, z = x*ca+z*sa, -x*sa+z*ca
    k0 = np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); k1 = np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-9
    return k0*(k0-1)/k1
def rbox(g, c, b, r, rot=0):
    x, y, z = g.X-c[0], g.Y-c[1], g.Z-c[2]
    if rot: ca, sa = np.cos(rot), np.sin(rot); x, z = x*ca+z*sa, -x*sa+z*ca
    q = [np.abs(x)-b[0]+r, np.abs(y)-b[1]+r, np.abs(z)-b[2]+r]
    return np.sqrt(sum(np.maximum(i, 0)**2 for i in q))+np.minimum(np.maximum(q[0], np.maximum(q[1], q[2])), 0)-r

def horse(phase=None, h=.013, headdown=0.0):
    """phase None: standing, front leg lifted. 0..1: walk cycle"""
    g = G((-1.35, -.45, -.02), (1.75, .45, 2.15), h)
    body = U(.12, cone(g, (-.52, 0, 1.17), (.42, 0, 1.13), .285, .275), ell(g, (-.62, 0, 1.19), (.34, .27, .30)), ell(g, (.50, 0, 1.12), (.27, .235, .33)), ell(g, (-.05, 0, 1.03), (.50, .275, .24)), cone(g, (.30, 0, 1.36), (-.2, 0, 1.33), .10, .10))
    hz = -.30*headdown; hx = .05*headdown
    neck = chain(g, [(.50, 0, 1.22, .24), (.78, 0, 1.50, .170), (.98+hx, 0, 1.78+hz, .125), (1.06+hx, 0, 1.87+hz, .105)], .10, .72)
    head = U(.035, cone(g, (1.06+hx, 0, 1.885+hz), (1.34+hx, 0, 1.615+hz), .098, .058, .74), ell(g, (1.105+hx, 0, 1.79+hz), (.125, .078, .125)), ell(g, (1.375+hx, 0, 1.565+hz), (.066, .060, .064)), cone(g, (1.14+hx, 0, 1.72+hz), (1.33+hx, 0, 1.545+hz), .055, .040, .8))
    head = smax(head, -U(.01, *[ell(g, (1.42+hx, y*.035, 1.585+hz), (.020, .014, .018)) for y in (1, -1)]), .012)
    head = smin(head, U(.01, *[ell(g, (1.135+hx, y*.074, 1.845+hz), (.030, .016, .022)) for y in (1, -1)]), .012)
    ears = np.minimum(*[cone(g, (1.01+hx, sy*.050, 1.95+hz), (1.035+hx, sy*.060, 2.065+hz), .030, .008) for sy in (1, -1)])
    def leg_f(sy, sw):   # sw: forward swing
        up = max(0, sw-.35)*.5 if phase is not None else 0
        if phase is None and sy > 0: P = [(.46, .13*sy, 1.02, .145), (.62, .135*sy, .74, .072), (.66, .135*sy, .68, .066), (.52, .135*sy, .40, .040), (.50, .135*sy, .34, .046), (.47, .135*sy, .25, .034), (.50, .135*sy, .19, .055)]
        else: P = [(.46, .13*sy, 1.02, .145), (.47+sw*.22, .135*sy, .60+up*.2, .070), (.47+sw*.25, .135*sy, .55+up*.2, .064), (.47+sw*.42, .135*sy, .18+up*.4, .038), (.47+sw*.43, .135*sy, .13+up*.4, .048), (.50+sw*.46, .135*sy, .07+up*.4, .042), (.52+sw*.46, .135*sy, .03+up*.4, .060)]
        return chain(g, P, .035)
    def leg_h(sy, sw):
        up = max(0, sw-.35)*.4 if phase is not None else 0
        P = [(-.62, .14*sy, 1.12, .20), (-.50+sw*.16, .155*sy, .82, .125), (-.70+sw*.30, .145*sy, .58+up*.2, .068), (-.72+sw*.32, .145*sy, .52+up*.2, .058), (-.67+sw*.42, .145*sy, .18+up*.4, .042), (-.665+sw*.43, .145*sy, .13+up*.4, .050), (-.63+sw*.45, .145*sy, .07+up*.4, .044), (-.61+sw*.46, .145*sy, .03+up*.4, .062)]
        return chain(g, P, .04)
    if phase is None: sws = (0, 0, .08, -.10)
    else: sws = [np.sin(2*np.pi*(phase+o))*.62 for o in (0, .5, .75, .25)]
    legs = [leg_f(1, sws[0]), leg_f(-1, sws[1]), leg_h(1, sws[2]), leg_h(-1, sws[3])]
    d = U(.09, body, neck); d = smin(d, head, .06); d = smin(d, ears, .02)
    for l in legs: d = smin(d, l, .07)
    w = 0 if phase is None else .06*np.sin(2*np.pi*phase)
    tail = chain(g, [(-.90, 0, 1.30, .05), (-1.04, .01+w, 1.20, .075), (-1.12, .02+w*2, .92, .088), (-1.10, .03+w*3, .62, .072), (-1.05, .03+w*3, .40, .02)], .06, .8)
    ang = np.arctan2(g.Y, g.X+1.08); tail = tail+.010*np.sin(ang*9+g.Z*7)
    mane = U(.03, chain(g, [(1.10+hx, 0, 1.99+hz, .03), (1.00+hx, 0, 2.0+hz, .05), (.88, .03, 1.86+hz*.8, .075), (.68, .05, 1.64, .085), (.46, .05, 1.44, .05)], .04, .62), chain(g, [(.93, .09, 1.76+hz*.8, .045), (.76, .125, 1.52, .055), (.60, .15, 1.36, .035)], .03, .6))+.012*np.sin((g.X*.6-g.Z)*60+g.Y*20)
    d = U(.015, d, tail, mane); d = smax(d, -(g.Z), .01)
    return g.mesh(d)

def rider(h=.013, banner=True, bow=0.0):
    """returns dict of meshes: robe, cloak, white(turban), skin, tack"""
    g = G((-1.05, -.62, .45), (.75, .62, 2.55), h); O = {}
    bx = .10*bow
    torso = U(.10, cone(g, (-.02, 0, 1.45), (.0+bx*.5, 0, 1.72), .20, .175), cone(g, (.0+bx*.5, 0, 1.72), (.02+bx, 0, 1.98-bow*.03), .175, .165), ell(g, (.02+bx, 0, 2.0-bow*.03), (.13, .225, .10)))
    legs = U(.05, *[chain(g, [(-.02, s*.14, 1.42, .15), (.20, s*.30, 1.16, .115), (.12, s*.34, .92, .085), (.10, s*.34, .80, .07)], .05) for s in (1, -1)])
    skirt = U(.06, *[cone(g, (.0, s*.2, 1.40), (-.02, s*.36, 1.02), .16, .14) for s in (1, -1)])
    armL = chain(g, [(.02+bx, .22, 1.98, .085), (.14+bx, .30, 1.74, .075), (.36, .10, 1.62, .055)], .04)
    armR = chain(g, [(.02+bx, -.22, 1.98, .085), (.10+bx, -.36, 1.78, .075), (.28, -.36, 1.70, .058)], .04) if banner else chain(g, [(.02+bx, -.22, 1.98, .085), (.14+bx, -.30, 1.74, .075), (.36, -.06, 1.62, .055)], .04)
    robe = U(.07, torso, legs, skirt); robe = U(.05, robe, armL, armR)+.006*np.sin(g.Z*38+g.Y*20+g.X*12)
    O['robe'] = g.mesh(robe)
    boots = U(.03, *[chain(g, [(.10, s*.34, .84, .068), (.08, s*.34, .66, .058), (.20, s*.35, .60, .045)], .03) for s in (1, -1)]); O['tack'] = g.mesh(boots)
    hx, hz = .05+bx*1.7, 2.24-bow*.08
    skin = U(.03, ell(g, (hx, 0, hz), (.105, .085, .125)), cone(g, (.03+bx, 0, 2.05), (hx, 0, hz-.05), .06, .055), ell(g, (hx+.10, 0, hz-.02), (.025, .018, .03)), ell(g, (.38, .10, 1.62), (.05, .04, .05)), ell(g, (.31, -.36, 1.70), (.05, .045, .05) if banner else (.01, .01, .01))); O['skin'] = g.mesh(skin)
    beard = ell(g, (hx+.055, 0, hz-.115), (.065, .06, .075)); O['beard'] = g.mesh(beard)
    a = np.arctan2(g.Y, g.X-hx+.01)
    tur = U(.03, ell(g, (hx-.01, 0, hz+.105), (.155, .150, .105)), ell(g, (hx-.01, 0, hz+.18), (.09, .09, .07)), chain(g, [(hx-.12, 0, hz+.08, .05), (hx-.17, .01, hz-.08, .05), (hx-.20, .02, hz-.26, .035)], .03, 1.3))
    tur = tur+.010*np.sin((g.Z-hz)*70+a*3); O['white'] = g.mesh(tur)
    # cloak: lofted shell falling from the shoulders over the croup
    t = np.clip((2.04-g.Z)/1.12, 0, 1); cx = -.02+bx*(1-t)-.62*t**1.25; rx = .13+.20*t; ry = .235+.20*t**.8
    an = np.arctan2(g.Y/ry, (g.X-cx)/rx); fold = 1+.075*t*np.sin(an*11+1.2*t*3)+.03*np.sin(an*5)
    rr = np.sqrt(((g.X-cx)/rx)**2+(g.Y/ry)**2)/fold; so = (rr-1)*np.minimum(rx, ry)
    croup = smin(ell(g, (-.62, 0, 1.19), (.40, .33, .345)), cone(g, (-.52, 0, 1.17), (.2, 0, 1.15), .335, .32), .1)+.008*np.sin(an*13)
    so = smin(so, croup, .10); sh = np.abs(so)-.020
    front = (g.X-cx)-(.02+.02*np.sin(g.Z*20)); hem = 1.02+.03*np.sin(an*4)-g.Z
    cl = smax(smax(smax(sh, front, .02), hem, .02), g.Z-2.07, .02); O['cloak'] = g.mesh(cl*.7)
    return O

def lion(h=.006):
    g = G((-.72, -.36, -.02), (.95, .36, 1.32), h)
    body = U(.07, rbox(g, (-.08, 0, .72), (.44, .205, .215), .12), ell(g, (.28, 0, .74), (.24, .235, .30)), ell(g, (-.40, 0, .70), (.20, .235, .27)))
    legs = []
    for s in (1, -1):
        legs.append(U(.05, cone(g, (.33, s*.135, .66), (.34, s*.135, .10), .115, .080), rbox(g, (.375, s*.135, .06), (.135, .088, .062), .035)))
        legs.append(U(.05, ell(g, (-.40, s*.15, .56), (.19, .11, .24)), cone(g, (-.45, s*.14, .40), (-.47, s*.14, .10), .092, .075), rbox(g, (-.42, s*.14, .06), (.14, .088, .062), .035)))
    d = body
    for l in legs: d = smin(d, l, .05)
    mane = U(.09, ell(g, (.42, 0, .98), (.255, .245, .29)), ell(g, (.36, 0, .82), (.24, .24, .27)))
    # incised flame locks on the mane
    a = np.arctan2(g.Y, g.Z-.95); r = np.sqrt(g.Y**2+(g.Z-.95)**2)
    lock = np.sin(a*9+np.sin((g.X*26))*1.1)*np.cos((g.X+r*.3)*30)
    mane = mane-.011*np.clip(lock*1.6, -1, 1)
    d = smin(d, mane, .035)
    head = U(.05, rbox(g, (.60, 0, 1.075), (.155, .145, .140), .085), rbox(g, (.735, 0, 1.015), (.115, .098, .085), .05))
    brow = U(.02, *[cone(g, (.70, s*.045, 1.150), (.655, s*.125, 1.165), .026, .020) for s in (1, -1)])
    nose = U(.015, cone(g, (.70, 0, 1.13), (.835, 0, 1.075), .030, .034), rbox(g, (.846, 0, 1.066), (.020, .040, .022), .014))
    ears = U(.02, *[ell(g, (.515, s*.128, 1.205), (.030, .046, .052)) for s in (1, -1)]); ear_h = U(.01, *[ell(g, (.545, s*.132, 1.208), (.018, .026, .032)) for s in (1, -1)])
    d = smin(d, head, .03); d = U(.018, d, brow, nose, ears); d = smax(d, -ear_h, .01)
    eyes = U(.005, *[ell(g, (.715, s*.092, 1.105), (.026, .022, .026)) for s in (1, -1)])
    sock = U(.005, *[ell(g, (.735, s*.092, 1.105), (.030, .034, .034)) for s in (1, -1)]); d = smax(d, -sock, .012); d = smin(d, eyes, .006)
    mouth = cone(g, (.70, 0, .985), (.90, 0, .975), .040, .046); d = smax(d, -mouth, .012)
    cheek = np.sin(np.sqrt((g.X-.70)**2+(g.Z-1.0)**2)*110)*.0035*(np.abs(g.Y) > .07)*(g.X > .60)*(g.Z < 1.10)*(g.Z > .9); d = d+cheek
    wh = np.exp(-((g.X-.36)/.16)**2)
    toes = np.zeros_like(d)
    for s in (1, -1):
        for o in (-.044, 0, .044): toes = np.maximum(toes, .010*np.exp(-((g.Y-s*.137-o)/.008)**2)*(g.Z < .125)*((g.X > .40)|((g.X < -.30)&(g.X > -.42))))
    d = d+toes
    tail = chain(g, [(-.585, 0, .84, .040), (-.655, .02, .66, .034), (-.65, .10, .46, .032), (-.58, .215, .48, .032), (-.46, .262, .62, .034), (-.38, .262, .72, .050), (-.33, .255, .78, .018)], .02); d = smin(d, tail, .018)
    pipe = np.maximum(np.sqrt(g.Y**2+(g.Z-.985)**2)-.024, np.abs(g.X-.84)-.075); pipe = np.maximum(pipe, -(np.sqrt(g.Y**2+(g.Z-.985)**2)-.015)); 
    d = smax(d, -g.Z, .006)
    return g.mesh(d), g.mesh(pipe)
if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
    def save(n, m): np.savez_compressed(f'{out}/{n}.npz', v=m[0].astype('f4'), f=m[1].astype('i4')); print(n, len(m[0]), flush=True)
    what = sys.argv[1:] or ['horse', 'rider', 'lion', 'walk']
    J = []
    if 'horse' in what: J.append(lambda: save('horse', horse()))
    if 'walk' in what: J += [(lambda i=i: save(f'walk{i}', horse(i/8, .018, .55))) for i in range(8)]
    if 'rider' in what: J += [lambda: [save('rider_'+k, m) for k, m in rider().items()], lambda: [save('riderb_'+k, m) for k, m in rider(.018, False, .6).items()]]
    if 'lion' in what: J.append(lambda: [save(n, m) for n, m in zip(('lion', 'lion_pipe'), lion())])
    with ThreadPoolExecutor(3) as ex: [f.result() for f in [ex.submit(j) for j in J]]
