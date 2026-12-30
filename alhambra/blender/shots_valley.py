"""s06: six kilometres of canal. Real valley of the Darro (AWS terrain tiles), water line runs from the old dam to the hill."""
from common import *
import hero, json
from numpy.random import default_rng
from scipy.ndimage import map_coordinates
V = hero.T['valley']; X0, Y0, D = -2500., -3500., 15.
def vz(x, y): return map_coordinates(V, [(np.asarray(y, float)-Y0)/D, (np.asarray(x, float)-X0)/D], order=1, mode='nearest')
J = json.load(open(os.path.join(DATA, 'valley_paths.json')))
EX = 1.45          # vertical exaggeration about z = 760
def ez(z): return 760+(z-760)*EX
TRACK = {}
class Ribbon:
    """camera-facing strip whose width follows distance, so it reads as a clean drawn line"""
    def __init__(s, pts, mat, n=700, lift=1.0):
        s.lift = lift
        P = np.array(pts, float); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s.L = q[-1]; s.q = np.linspace(0, s.L, n); s.P = np.stack([np.interp(s.q, q, P[:, k]) for k in range(3)], 1); s.n = n
        s.ob = mesh_obj('rib', np.zeros((n*2, 3)), np.array([(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n-1)]), [mat], attrs={'s': ('POINT', 'FLOAT', np.repeat(s.q, 2)), 'w': ('POINT', 'FLOAT', np.tile([-1, 1], n))}); s.ob.visible_shadow = False
    def at(s, d): return np.array([np.interp(d, s.q, s.P[:, k]) for k in range(3)])
    def update(s, eye, front, px, minw=2.0, tail=0):
        d = np.clip(s.q, tail, max(tail, front)); P = np.stack([np.interp(d, s.q, s.P[:, k]) for k in range(3)], 1); T = np.gradient(s.P, axis=0); v = P-np.array(eye); r = np.linalg.norm(v, axis=1)[:, None]; sd = np.cross(T, v); sd /= np.linalg.norm(sd, axis=1)[:, None]+1e-9
        w = np.maximum(minw, r*px)/2; w = w*np.where(s.q[:, None] > front, 0, 1); Q = P-v/r*np.minimum(70, r*.06)*s.lift; s.ob.data.vertices.foreach_set('co', np.stack([Q-sd*w, Q+sd*w], 1).astype('f4').ravel()); s.ob.data.update()
def s06():
    s = bpy.context.scene; hero.mats(); s.world.light_settings.distance = 200
    ny, nx = V.shape; xs = X0+np.arange(nx)*D; ys = Y0+np.arange(ny)*D; XX, YY = np.meshgrid(xs, ys); C = np.array(J['canal']); from scipy.spatial import cKDTree
    kd = cKDTree(C); dc, ic = kd.query(np.stack([XX.ravel(), YY.ravel()], 1)); sc = ic*12.; Z = V.ravel(); cz = vz(C[:, 0], C[:, 1])[ic]
    # what the canal can irrigate: ground lower than the canal and close to it, plus the hill itself
    hill = np.exp(-((XX.ravel()-20)/420)**2-((YY.ravel()+60)/230)**2); irr = np.clip(1-dc/260, 0, 1)*np.clip((cz+6-Z)/8, 0, 1); irr = np.maximum(irr, np.clip(hill*1.8-.3, 0, 1)); dl = np.where(hill > .25, 5300+np.hypot(XX.ravel()-330, YY.ravel()-130)*.9, sc+dc*1.2)
    dv = np.concatenate([np.array(r) for r in J['darro']]); dd, _ = cKDTree(np.array([np.array(a)*(1-t)+np.array(b)*t for r in J['darro'] for a, b in zip(r, r[1:]) for t in np.linspace(0, 1, 6)])).query(np.stack([XX.ravel(), YY.ravel()], 1)); rv = np.clip(1-dd/90, 0, 1)
    def m(t):
        p = t.pos(); n = t.noise(p, .004, 8, .62); n2 = t.noise(p, .03, 6, .68); n3 = t.noise(p, .0009, 4, .6); nz = t.n('ShaderNodeSeparateXYZ', t.n('ShaderNodeNewGeometry').outputs['Normal']).outputs[2]
        dry = t.mix(t.maprange(n, .35, .65), (.43, .23, .115), (.58, .39, .22)); dry = t.mix(t.maprange(n2, .5, .75, 0, .7), dry, (.28, .15, .08)); dry = t.mix(t.maprange(n3, .5, .65, 0, .6), dry, (.34, .29, .14)); dry = t.mix(t.maprange(nz, .80, .55), dry, (.40, .27, .18))
        vo = t.n('ShaderNodeTexVoronoi', feature='F1'); t.set(vo.inputs['Vector'], t.mapping(p, (.0045, .0075, 0), rot=(0, 0, .5))); vo.inputs['Scale'].default_value = 1; fc = t.n('ShaderNodeSeparateColor', vo.outputs['Color']); ve = t.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); t.set(ve.inputs['Vector'], t.mapping(p, (.0045, .0075, 0), rot=(0, 0, .5))); ve.inputs['Scale'].default_value = 1
        fld = t.mix(fc.outputs[0], (.30, .27, .10), (.55, .43, .20)); fld = t.mix(t.math('GREATER_THAN', fc.outputs[1], .62), fld, (.12, .17, .05)); fld = t.mix(t.maprange(ve.outputs['Distance'], .02, .05, .7, 0), fld, (.09, .10, .035)); z = t.n('ShaderNodeSeparateXYZ', p).outputs[2]
        dry = t.mix(t.math('MULTIPLY', t.maprange(z, 700, 655), t.maprange(nz, .985, .997)), dry, fld); sp = t.noise(p, .11, 5, .7); dry = t.mix(t.maprange(sp, .54, .62, 0, .75), dry, (.13, .13, .05))
        grn = t.mix(t.maprange(n2, .35, .7), (.035, .070, .018), (.12, .145, .04)); fr = t.n('ShaderNodeValue'); fr.name = 'front'
        g = t.math('MULTIPLY', t.attr('irr'), t.maprange(t.math('SUBTRACT', fr.outputs[0], t.attr('dl')), 0, 260, 0, 1, True)); g = t.math('MAXIMUM', g, t.math('MULTIPLY', t.attr('rv'), .85)); g = t.maprange(t.math('ADD', g, t.math('MULTIPLY', t.math('SUBTRACT', n2, .5), .7)), .22, .5, 0, 1, True)
        return dict(color=t.mix(g, dry, grn), rough=.95, bump=t.bump(t.math('ADD', n2, t.math('MULTIPLY', n, 2)), .9, 9), flat=(.42, .27, .15))
    mt = material('valley', m); I = np.arange(ny*nx).reshape(ny, nx); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    mesh_obj('valley', np.stack([XX.ravel(), YY.ravel(), ez(Z)], 1), F, [mt], smooth=True, attrs={'irr': ('POINT', 'FLOAT', irr), 'dl': ('POINT', 'FLOAT', dl), 'rv': ('POINT', 'FLOAT', rv)})
    # distant plain and mountains
    FAR = hero.FAR; fy, fx = FAR.shape; ax = np.arange(fx)*50.-5500; ay = np.arange(fy)*50.-16500; AX, AY = np.meshgrid(ax, ay); Zf = ez(FAR); ins = np.clip(np.minimum(np.minimum(AX-X0, X0+(nx-1)*D-AX), np.minimum(AY-Y0, Y0+(ny-1)*D-AY))/250., 0, 1); Zf = Zf-ins*130-2*(ins > 0); I = np.arange(fy*fx).reshape(fy, fx); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    mesh_obj('far', np.stack([AX, AY, Zf], -1), F, [mt], smooth=True, attrs={'irr': ('POINT', 'FLOAT', np.zeros(fx*fy)), 'dl': ('POINT', 'FLOAT', np.ones(fx*fy)*1e6), 'rv': ('POINT', 'FLOAT', np.zeros(fx*fy))})
    pm = material('plain', lambda t: dict(color=t.mix(t.noise(t.pos(), .0006, 6), (.34, .26, .13), (.22, .20, .09)), rough=1, flat=(.3, .22, .12))); zm = float(ez(FAR[:, 0].mean())); ye = np.r_[-60000., ay, 60000.]; ed = np.r_[zm, ez(FAR[:, 0]), zm]; cx = [(-5500., 0), (-7500., .45), (-10500., .85), (-16000., 1), (-90000., 1)]
    Vp = [(x, y, z*(1-w)+zm*w) for x, w in cx for y, z in zip(ye, ed)]; ne = len(ye); mesh_obj('plain', Vp, np.array([(a*ne+b, a*ne+b+1, (a+1)*ne+b+1, (a+1)*ne+b) for a in range(4) for b in range(ne-1)]), [mt], smooth=True, attrs={'irr': ('POINT', 'FLOAT', np.zeros(5*ne)), 'dl': ('POINT', 'FLOAT', np.ones(5*ne)*1e6), 'rv': ('POINT', 'FLOAT', np.zeros(5*ne))})
    dc_ = lambda x, y: kd.query(np.stack([x, y], 1))[0]
    # trees
    tc = hidden_collection('trees'); hero.make_trees(tc); rg = default_rng(6)
    def put(name, x, y, sc, delay=None, kinds=(0, 1, 2, 3, 5)): n = len(x); return scatter(name, np.column_stack([x, y, ez(vz(x, y))-.4]), sc, rg.uniform(0, 6.28, n), rg.choice(kinds, n), tc, delay)
    n = 150000; x = rg.uniform(-900, 6300, n); y = rg.uniform(-1300, 1500, n); w = map_coordinates(rg.random((60, 60)), [(y+1300)/48, (x+900)/125], order=1); k = (w+rg.random(n)*.5 > .84) & (dc_(x, y) > 28); k = np.where(k)[0]; put('dry', x[k], y[k], .5+rg.random(len(k))**2*1.3, None, (0, 2, 7, 7, 7))
    # olive groves: rows
    for ox, oy, a, nu, nv in ((3650, -420, .5, 34, 22), (2700, -560, .2, 40, 20), (1650, -420, .35, 40, 18), (4700, 620, -.3, 40, 24), (3300, 620, .3, 40, 24), (1900, 620, .15, 40, 22), (5500, -300, .7, 30, 20)):
        U, W_ = np.meshgrid(np.arange(nu)*13.-nu*6.5, np.arange(nv)*13.-nv*6.5); U = U.ravel()+rg.normal(0, .7, U.size); W_ = W_.ravel()+rg.normal(0, .7, W_.size); xx = ox+U*math.cos(a)-W_*math.sin(a); yy = oy+U*math.sin(a)+W_*math.cos(a); k = dc_(xx, yy) > 28; put('oliv', xx[k], yy[k], .55+rg.random(k.sum())*.25, None, (0, 1))
    R = [np.array(a)*(1-t)+np.array(b)*t for r in J['darro'] for a, b in zip(r, r[1:]) for t in np.linspace(0, 1, 5)]; R = np.array(R); R = R[(R[:, 0] < 7200)]; q = R[rg.integers(0, len(R), 5200)]+rg.normal(0, 26, (5200, 2)); q = q[dc_(q[:, 0], q[:, 1]) > 26]; put('riv', q[:, 0], q[:, 1], .8+rg.random(len(q))*.7, None, (0, 1, 3, 4))
    i = rg.integers(0, len(C), 15000); q = C[i]+rg.normal(0, 60, (15000, 2)); k = (dc_(q[:, 0], q[:, 1]) > 20) & (vz(q[:, 0], q[:, 1]) < vz(C[i, 0], C[i, 1])+3); q, i = q[k], i[k]; G1 = put('can', q[:, 0], q[:, 1], .7+rg.random(len(q))*.7, (i*12.+60)/200, (0, 1, 5, 7, 7))
    n = 7000; x = rg.normal(-10, 250, n); y = rg.normal(-70, 120, n); k = ((x-20)/430)**2+((y+60)/215)**2 < 1; x, y = x[k], y[k]; G2 = put('hill', x, y, .75+rg.random(len(x))*.7, (5300+np.hypot(x-330, y-130)*.9)/200, (0, 1, 3, 5, 6))
    # lines
    P = np.column_stack([C, ez(vz(C[:, 0], C[:, 1]))+5]); P[:, 2] = np.minimum.accumulate(np.maximum(P[:, 2], P[-1, 2]))
    def lm(t):
        a = t.math('ABSOLUTE', t.attr('w')); fr = t.n('ShaderNodeValue'); fr.name = 'front'; tm = t.n('ShaderNodeValue'); tm.name = 'time'; sa = t.attr('s'); q = t.math('SUBTRACT', fr.outputs[0], sa)
        fl = t.maprange(t.math('SINE', t.math('SUBTRACT', t.math('MULTIPLY', sa, .035), tm.outputs[0])), -1, 1, .55, 1.15); hd = t.math('EXPONENT', t.math('MULTIPLY', q, -1/160)); core = t.maprange(a, .25, .75, 1, 0, True)
        e = t.n('ShaderNodeEmission', t.mix(core, (.02, .42, .85), (.45, .95, 1)), t.math('ADD', t.math('MULTIPLY', fl, t.math('ADD', 1.2, t.math('MULTIPLY', core, 2.2))), t.math('MULTIPLY', hd, 9))); return t.n('ShaderNodeMixShader', t.maprange(a, .72, 1, 1, 0, True), t.n('ShaderNodeBsdfTransparent'), e)
    Lm = material('line', lm, fog=False); A = Ribbon(P, Lm, 1100)
    rm = material('river', lambda t: dict(color=(.03, .10, .13), rough=.12, spec=.6, flat=(.05, .12, .15))); RB = [Ribbon([(x, y, float(ez(vz([x], [y])[0]))+2.5) for x, y in r], rm, 200, .12) for r in J['darro'] if len(r) > 1 and min(p[0] for p in r) < 7400]
    TRACK.update(dam=tuple(P[0]), hill=(-40, -20, float(ez(810)))); TRACK['front'] = lambda f: tuple(A.at(front(f)))
    sky(cloud_scale=2.0); S = sun(150, 24, 5); c = camera(30)
    def front(f): return A.L*clamp01(path([(-6, 0), (8, .05), (70, .50), (128, .965), (138, 1.0)], f))
    from scipy.ndimage import gaussian_filter1d as gf
    Q = np.stack([gf(np.r_[np.full(120, A.P[0, i])+(0 if i else np.arange(120, 0, -1)*A.L/1099*.9), A.P[:, i], np.full(120, A.P[-1, i])-(0 if i else np.arange(1, 121)*A.L/1099*.9)], 55, mode='nearest') for i in range(3)], 1); SM = lambda d: tuple(float(np.interp(d, (np.arange(len(Q))-120)*A.L/1099, Q[:, i])) for i in range(3))
    def up(f):
        fr = front(f); k = clamp01(f/166)
        a = SM(fr-190); b = SM(fr); t = ss((f-112)/54); g = lerp((a[0], a[1]+20, a[2]-40), (-30, -40, 778), t); e = lerp((b[0]+640, b[1]+600, b[2]+345), (800, 440, 1035), t)
        look(c, e, g, lens=28); A.update(e, fr, .0075, 6); [r.update(e, 1e9, .0016, 7) for r in RB]
        Lm.node_tree.nodes['front'].outputs[0].default_value = fr; Lm.node_tree.nodes['time'].outputs[0].default_value = f*.55; mt.node_tree.nodes['front'].outputs[0].default_value = fr+max(0, f-128)*16; set_progress(G1, fr/200); set_progress(G2, (fr+max(0, f-128)*22)/200)
        set_sky(sun_elev=16, sun_rot=90-172, strength=.13, night=0, cover=.46, tint=(1, .86, .72), cloudlit=(1, .86, .70), cloudshade=(.56, .54, .62), gi=1.05, cloud_off=(f*.004, .3)); set_fog((.86, .74, .66), 1/15000); sun(152, 27, 5.2, (1, .82, .60), .6, ob=S)
    return up
SHOTS = dict(s06=(s06, 168))
