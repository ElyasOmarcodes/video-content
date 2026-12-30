"""The Alhambra hill: real DEM + OpenStreetMap footprints, 13-15th century dressing."""
import json, sys
from common import *
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union
from shapely.prepared import prep
import mapbox_earcut as earcut

T = np.load(os.path.join(DATA, 'terrain.npz')); NEAR = T['near']; FAR = T['far']
from numpy.random import default_rng
def zt(x, y):
    u = (np.asarray(x, float)+2400)/8; v = (np.asarray(y, float)+2000)/8
    u = np.clip(u, 0, NEAR.shape[1]-1.001); v = np.clip(v, 0, NEAR.shape[0]-1.001)
    i = u.astype(int); j = v.astype(int); a = u-i; b = v-j
    return (NEAR[j, i]*(1-a)*(1-b)+NEAR[j, i+1]*a*(1-b)+NEAR[j+1, i]*(1-a)*b+NEAR[j+1, i+1]*a*b)

OSM = json.load(open(os.path.join(DATA, 'osm.json')))
def by(k, n=None): return [w for w in OSM if w['k'] == k and (n is None or w['n'] == n)]
def poly(w):
    p = Polygon(w['g'])
    if not p.is_valid: p = p.buffer(0)
    if isinstance(p, MultiPolygon): p = max(p.geoms, key=lambda q: q.area)
    return p

# height above the lowest ground point, crown style
TOWERS = {'Torre de Comares': 47, 'Torre de la Vela': 29, 'Torre del Homenaje': 30, 'Torre Quebrada': 25, 'Torre Hueca': 21,
 'Torre de las Armas': 19, 'Torre de los Hidalgos': 14, 'Torre de la Pólvora': 15, 'Torre de la Sultana': 11, 'Torre del Cubo': 16,
 'Torre de Mohamed': 21, 'Torre de Machuca': 20, 'Torre del Peinador de la Reina': 27, 'Torre de las Damas': 24, 'Torre de los Picos': 24,
 'Torre del Cadí': 18, 'Torre de la Cautiva': 23, 'Torre de las Infantas': 24, 'Torre del Cabo de la Carrera': 15, 'Torre del Agua': 19,
 'Torre de la Justicia': 23, 'Torre de Barba': 14, 'Torre de los Carros': 14, 'Torre de los Abencerrajes': 17, 'Torre de las Cabezas': 18,
 'Torre de la Bruja': 15, 'Torre del Capitán': 15, 'Torre de Siete Suelos': 22, 'Torre de Baltasar de la Cruz': 14, 'Torre de Juan de Arce': 14, 'Torre de las Rocas': 12}
SKIP = {'Alcazaba', 'Palacios Nazaríes', 'Iglesia de Santa María de la Alhambra', 'Los Aljibes', 'Torres Bermejas'}

# ---------------- materials ----------------
MATS = {}
def mats():
    if MATS: return MATS
    def tapial(base, dark, light, bands=1.0):
        def b(t):
            p = t.pos(); r = t.attr('rnd')
            n1 = t.noise(p, .16, 5, .6); n2 = t.noise(p, 2.2, 5, .65)
            streak = t.noise(t.mapping(p, (1.1, 1.1, .07)), 1.0, 5, .65)
            z = t.n('ShaderNodeSeparateXYZ', p).outputs[2]
            saw = t.math('FRACT', t.math('ADD', t.math('MULTIPLY', z, 1/.88), t.math('MULTIPLY', n2, .12)))
            line = t.math('MULTIPLY', t.maprange(saw, .0, .09, 1, 0), bands)
            c = t.mix(t.maprange(n1, .3, .7), base, light)
            c = t.mix(t.maprange(streak, .48, .78), c, dark)
            c = t.mix(t.math('MULTIPLY', line, .45), c, dark)
            c = t.mix(t.math('MULTIPLY', r, .28), c, dark)
            c = t.mix(t.maprange(n2, .35, .75, 0, .35), c, light)
            h = t.math('ADD', t.math('MULTIPLY', n2, .6), t.math('MULTIPLY', line, -.35))
            return dict(color=c, rough=.92, bump=t.bump(h, .7, .25), flat=base)
        return b
    MATS['tapial'] = material('tapial', tapial((.50, .235, .125), (.27, .115, .06), (.64, .36, .21)))
    MATS['palace'] = material('palace', tapial((.60, .36, .22), (.36, .19, .11), (.74, .51, .34), .35))
    MATS['white'] = material('white', lambda t: _house(t))
    def roof(t):
        uv = t.n('ShaderNodeUVMap').outputs[0]; s = t.n('ShaderNodeSeparateXYZ', uv); u, v = s.outputs[0], s.outputs[1]
        r = t.attr('rnd')
        w = t.math('ABSOLUTE', t.math('SINE', t.math('MULTIPLY', u, math.pi/.42)))
        row = t.math('FRACT', t.math('MULTIPLY', v, 1/.55))
        cell = t.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
        cv = t.n('ShaderNodeCombineXYZ', t.math('FLOOR', t.math('MULTIPLY', u, 1/.42)), t.math('FLOOR', t.math('MULTIPLY', v, 1/.55)), 0)
        t.set(cell.inputs['Vector'], cv)
        n = t.noise(t.pos(), .5, 4, .6)
        c = t.mix(cell.outputs[0], (.40, .165, .085), (.58, .30, .17))
        c = t.mix(t.maprange(n, .42, .7), c, (.33, .20, .13))
        c = t.mix(t.math('MULTIPLY', r, .35), c, (.62, .40, .26))
        c = t.mix(t.maprange(w, 0, .5, .75, 0), c, (.10, .045, .03))
        h = t.math('ADD', t.math('MULTIPLY', w, 1), t.math('MULTIPLY', row, -.35))
        return dict(color=c, rough=.85, bump=t.bump(h, .9, .16), flat=(.42, .2, .11))
    MATS['roof'] = material('roof', roof)
    def win(t):
        e = t.n('ShaderNodeValue'); e.name = 'lit'; e.outputs[0].default_value = 0
        r = t.attr('rnd'); n = t.noise(t.pos(), 3.0, 2)
        uv = t.n('ShaderNodeUVMap').outputs[0]; s = t.n('ShaderNodeSeparateXYZ', uv)
        g1 = t.math('ABSOLUTE', t.math('SINE', t.math('MULTIPLY', t.math('ADD', s.outputs[0], s.outputs[1]), 9)))
        g2 = t.math('ABSOLUTE', t.math('SINE', t.math('MULTIPLY', t.math('SUBTRACT', s.outputs[0], s.outputs[1]), 9)))
        lat = t.maprange(t.math('MINIMUM', g1, g2), .25, .4, .25, 1)
        em = t.mix(r, (1, .42, .11), (1, .62, .26))
        st = t.math('MULTIPLY', t.math('MULTIPLY', e.outputs[0], lat), t.maprange(r, .12, .22, .05, 1))
        return dict(color=(.018, .013, .012), rough=.5, emit=em, strength=st)
    MATS['win'] = material('win', win)
    MATS['trim'] = material('trim', lambda t: dict(color=t.mix(t.noise(t.pos(), 1.5), (.70, .55, .40), (.55, .38, .25)), rough=.85))
    def ground(t):
        p = t.pos(); n = t.noise(p, .035, 6, .6); n2 = t.noise(p, .6, 6, .65)
        nz = t.n('ShaderNodeSeparateXYZ', t.n('ShaderNodeNewGeometry').outputs['Normal']).outputs[2]
        g = t.n('ShaderNodeValue'); g.name = 'green'; g.outputs[0].default_value = 1
        dry = t.mix(t.maprange(n, .35, .65), (.42, .23, .12), (.55, .36, .20)); dry = t.mix(t.maprange(n2, .45, .7), dry, (.30, .15, .075))
        grn = t.mix(t.maprange(n2, .35, .7), (.075, .095, .03), (.17, .16, .06))
        c = t.mix(t.math('MULTIPLY', g.outputs[0], t.maprange(n, .28, .5)), dry, grn)
        c = t.mix(t.maprange(nz, .75, .6), c, (.34, .20, .12))
        return dict(color=c, rough=.95, bump=t.bump(t.math('ADD', n2, t.math('MULTIPLY', n, 2)), .8, .8), flat=(.18, .15, .07))
    MATS['ground'] = material('ground', ground)
    def far(t):
        p = t.pos(); z = t.n('ShaderNodeSeparateXYZ', p).outputs[2]
        n = t.noise(p, .0011, 8, .62); n2 = t.noise(p, .008, 6, .65)
        nz = t.n('ShaderNodeSeparateXYZ', t.n('ShaderNodeNewGeometry').outputs['Normal']).outputs[2]
        low = t.mix(t.maprange(n2, .4, .62), (.13, .13, .06), (.36, .26, .15))
        rock = t.mix(n2, (.20, .155, .125), (.33, .27, .22))
        c = t.mix(t.maprange(z, 1100, 1900), low, rock)
        c = t.mix(t.maprange(nz, .86, .7), c, rock)
        sn = t.math('ADD', z, t.math('MULTIPLY', t.math('SUBTRACT', n2, .5), 1300))
        snow = t.math('MULTIPLY', t.maprange(sn, 1900, 2300, 0, 1, True), t.maprange(nz, .45, .7))
        c = t.mix(snow, c, (.86, .89, .95))
        return dict(color=c, rough=.9, bump=t.bump(t.math('ADD', n2, n), 1.0, 60), flat=(.3, .27, .22))
    MATS['far'] = material('far', far)
    def leaf(a, b_, c_):
        def f(t):
            r = t.n('ShaderNodeObjectInfo').outputs['Random']; n = t.attr('rnd')
            c = t.mix(r, a, b_); c = t.mix(n, c, c_)
            d = t.n('ShaderNodeBsdfDiffuse', c); tr = t.n('ShaderNodeBsdfTranslucent', t.mix(.5, c, (.35, .42, .05)))
            return t.n('ShaderNodeMixShader', .28, d, tr)
        return f
    MATS['leafA'] = material('leafA', leaf((.055, .095, .022), (.13, .15, .035), (.045, .07, .02)))
    MATS['leafB'] = material('leafB', leaf((.10, .125, .03), (.24, .19, .045), (.07, .09, .025)))
    MATS['leafC'] = material('leafC', leaf((.022, .045, .018), (.035, .06, .022), (.015, .03, .012)))
    MATS['bark'] = material('bark', lambda t: dict(color=(.12, .08, .055), rough=.95))
    MATS['water'] = material('water', lambda t: dict(color=(.02, .05, .05), rough=.08, spec=.6, bump=t.bump(t.noise(t.pos(), 1.2, 3), .12, .1)))
    return MATS
def _house(t):
    uv = t.n('ShaderNodeUVMap').outputs[0]; s = t.n('ShaderNodeSeparateXYZ', uv); u, v = s.outputs[0], s.outputs[1]
    r = t.attr('rnd'); e = t.n('ShaderNodeValue'); e.name = 'lit'; e.outputs[0].default_value = 0
    fu = t.math('FRACT', t.math('ADD', t.math('MULTIPLY', u, 1/3.1), t.math('MULTIPLY', r, 7))); fv = t.math('FRACT', t.math('MULTIPLY', v, 1/3.0))
    a = t.math('MULTIPLY', t.math('GREATER_THAN', fu, .36), t.math('LESS_THAN', fu, .64)); b = t.math('MULTIPLY', t.math('GREATER_THAN', fv, .36), t.math('LESS_THAN', fv, .78))
    w = t.math('MULTIPLY', a, b)
    wn = t.n('ShaderNodeTexWhiteNoise', noise_dimensions='3D')
    t.set(wn.inputs['Vector'], t.n('ShaderNodeCombineXYZ', t.math('FLOOR', t.math('ADD', t.math('MULTIPLY', u, 1/3.1), t.math('MULTIPLY', r, 7))), t.math('FLOOR', t.math('MULTIPLY', v, 1/3.0)), r))
    n = t.noise(t.pos(), .4, 5, .6)
    c = t.mix(r, (.74, .66, .55), (.80, .75, .68)); c = t.mix(t.math('GREATER_THAN', r, .82), c, (.66, .44, .28))
    c = t.mix(t.maprange(n, .45, .75, 0, .5), c, (.45, .35, .26))
    exists = t.math('GREATER_THAN', wn.outputs[0], .35)
    w = t.math('MULTIPLY', w, exists)
    c = t.mix(w, c, (.05, .035, .03))
    lit = t.math('MULTIPLY', t.math('MULTIPLY', w, t.math('GREATER_THAN', wn.outputs[0], .68)), e.outputs[0])
    return dict(color=c, rough=.9, emit=(1, .55, .2), strength=lit, bump=t.bump(n, .3, .1), flat=(.7, .6, .5))

def set_night(v, city=None):
    MATS['win'].node_tree.nodes['lit'].outputs[0].default_value = v
    MATS['white'].node_tree.nodes['lit'].outputs[0].default_value = v if city is None else city
def set_green(v): MATS['ground'].node_tree.nodes['green'].outputs[0].default_value = v

# ---------------- building blocks ----------------
def ring(p):
    c = list(p.exterior.coords)[:-1]
    if p.exterior.is_ccw is False: c = c[::-1]
    return c
def walls(mb, p, z0, z1, mat, rnd):
    for rg in [ring(p)]+[list(i.coords)[:-1][::(-1 if i.is_ccw else 1)] for i in p.interiors]:
        u = 0
        for a, b in zip(rg, rg[1:]+rg[:1]):
            L = math.dist(a, b)
            mb.poly([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], [(u, 0), (u+L, 0), (u+L, z1-z0), (u, z1-z0)], mat, rnd); u += L
def tri(mb, p, zf, mat, rnd, uvf=None):
    rings = [list(p.exterior.coords)[:-1]]+[list(i.coords)[:-1] for i in p.interiors]
    v = np.array([c[:2] for r in rings for c in r], 'f4'); e = np.cumsum([len(r) for r in rings]).astype('u4')
    if len(v) < 3: return
    idx = earcut.triangulate_float32(v, e).reshape(-1, 3)
    for t in idx:
        pts = [Vector((*map(float, v[k]), zf(*v[k]))) for k in t]
        n = (pts[1]-pts[0]).cross(pts[2]-pts[0])
        if n.z < 0: pts = pts[::-1]; n = -n
        if n.length < 1e-6: continue
        n.normalize(); g = Vector((n.x, n.y, 0))
        if g.length > 1e-3:
            g.normalize(); s = Vector((-g.y, g.x, 0)); uv = [(q.dot(s), -q.dot(g)/max(.2, n.z)) for q in pts]
        else: uv = [(q.x, q.y) for q in pts]
        mb.poly([tuple(q) for q in pts], uv, mat, rnd)
def parts_of(g): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if not q.is_empty and q.area > .02 and q.geom_type == 'Polygon']
def hip(mb, p, z, slope=.5, eave=.55, mat=0, rnd=0, steps=3, wallmat=None):
    P = p.simplify(.25).buffer(eave, join_style=2, mitre_limit=2.5)
    lo, hi = 0, 60
    for _ in range(16):
        m = (lo+hi)/2
        if P.buffer(-m, join_style=2, mitre_limit=2.5).is_empty: hi = m
        else: lo = m
    r = lo*.99; ds = [r*k/steps for k in range(steps+1)]
    walls(mb, P.parts[0] if hasattr(P, 'parts') else parts_of(P)[0], z-.22, z, wallmat if wallmat is not None else mat, rnd)
    cur = P
    for k in range(steps):
        nx = P.buffer(-ds[k+1], join_style=2, mitre_limit=2.5); z0 = z+ds[k]*slope; z1 = z+ds[k+1]*slope
        bd = cur.boundary
        for q in parts_of(cur.difference(nx)):
            tri(mb, q, lambda x, y: z0 if bd.distance(Point(x, y)) < 1e-3 else z1, mat, rnd)
        cur = nx
    for q in parts_of(cur): tri(mb, q, lambda x, y: z+r*slope, mat, rnd)
    return z+r*slope
def merlons(mb, line, ztop, w=.85, gap=.85, h=1.0, d=.55, mat=0, cap=.55, rnd=0):
    """line: closed or open list of (x,y); ztop: fn(x,y)->z or float"""
    for a, b in zip(line, line[1:]):
        L = math.dist(a, b)
        if L < w: continue
        n = max(1, int(L/(w+gap))); st = L/n; ang = math.atan2(b[1]-a[1], b[0]-a[0])
        for i in range(n):
            s = (i+.5)*st/L; x = a[0]+(b[0]-a[0])*s; y = a[1]+(b[1]-a[1])*s
            z = ztop(x, y) if callable(ztop) else ztop
            mb.box((x, y), w, d, z-.1, z+h, ang, mat, rnd, cap)
def arch_window(mb, a, b, s, z, w, h, mat_w, mat_f, rnd, twin=False, out=.07, frame=.22):
    """horseshoe-ish arched window on wall a->b (ccw ring, outside is to the right)"""
    L = math.dist(a, b); dx, dy = (b[0]-a[0])/L, (b[1]-a[1])/L; nx, ny = dy, -dx
    def P(u, v, o): return (a[0]+dx*(s*L+u)+nx*o, a[1]+dy*(s*L+u)+ny*o, z+v)
    def outline(w, h, u0=0):
        r = w/2; k = 9; sp = h-r
        pts = [(u0-r, 0), (u0+r, 0)]
        for i in range(k+1):
            th = math.pi*i/k; pts.append((u0+r*1.0*math.cos(th), sp+r*1.12*math.sin(th)))
        return pts
    ws = [(-w*.27, w*.44), (w*.27, w*.44)] if twin else [(0, w)]
    for u0, ww in ws:
        o = outline(ww, h, u0); mb.poly([P(u, v, out) for u, v in o], [(u, v) for u, v in o], mat_w, rnd)
        oi = outline(ww, h, u0); oo = outline(ww+frame*2, h+frame, u0)
        for i in range(1, len(oi)):
            j = (i+1) % len(oi)
            if i == len(oi)-1: j = 0
            mb.poly([P(*oi[i], out+.1), P(*oo[i], out+.1), P(*oo[j], out+.1), P(*oi[j], out+.1)], None, mat_f, rnd)
            mb.poly([P(*oi[i], out), P(*oi[i], out+.1), P(*oi[j], out+.1), P(*oi[j], out)], None, mat_f, rnd)

# ---------------- trees ----------------
def make_trees(coll, seed=1):
    M = mats(); rg = default_rng(seed); obs = []
    def leafcloud(name, blobs, n, size, mat, trunk=None, up=0.0):
        """blobs: [(center, radii)]"""
        w = np.array([b[1][0]*b[1][1]*b[1][2] for b in blobs]); w = w**.67; w /= w.sum()
        k = rg.choice(len(blobs), n, p=w)
        d = rg.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d[:, 2] = np.where(d[:, 2] < -.35, -d[:, 2], d[:, 2])
        rad = .72+.33*rg.random(n)**.5
        C = np.array([b[0] for b in blobs])[k]; R = np.array([b[1] for b in blobs])[k]
        p = C+d*R*rad[:, None]; nrm = d/R*R.mean(1)[:, None]; nrm += rg.normal(size=(n, 3))*.55; nrm[:, 2] += .25; nrm /= np.linalg.norm(nrm, axis=1)[:, None]
        a = rg.normal(size=(n, 3)); a[:, 2] += up; t1 = np.cross(nrm, a); t1 /= np.linalg.norm(t1, axis=1)[:, None]; t2 = np.cross(nrm, t1)
        if up: t1, t2 = t2, t1
        s = size*(.6+.8*rg.random(n))[:, None]
        v = np.stack([p-t1*s, p-t2*s*.55, p+t1*s, p+t2*s*.55], 1).reshape(-1, 3)
        f = np.arange(n*4).reshape(-1, 4); shade = np.clip(1.15-rad+(.3*(1-(p[:, 2]-p[:, 2].min())/np.ptp(p[:, 2]))), 0, 1)*.6+rg.random(n)*.4
        nv = len(v); mi = np.zeros(n, int); sh = list(shade)
        if trunk:
            h, r0 = trunk; m = 6; tv = []; tf = []
            for i in range(m): tv += [(r0*math.cos(i*2*math.pi/m), r0*math.sin(i*2*math.pi/m), -.6), (r0*.5*math.cos(i*2*math.pi/m), r0*.5*math.sin(i*2*math.pi/m), h)]
            for i in range(m): j = (i+1) % m; tf.append((nv+i*2, nv+j*2, nv+j*2+1, nv+i*2+1))
            v = np.vstack([v, tv]); f = np.vstack([f, tf]); mi = np.append(mi, np.ones(m, int)); sh += [0]*m
        ob = mesh_obj(name, v, f, [mat, M['bark']], mi, coll=coll, attrs={'rnd': ('FACE', 'FLOAT', sh)}); obs.append(ob)
    for i in range(3):   # broadleaf
        bl = [((rg.normal()*1.0, rg.normal()*1.0, 5+rg.random()*2.8), (1.7+rg.random(), 1.7+rg.random(), 1.4+rg.random()*.9)) for _ in range(7)]
        leafcloud(f't0{i}', bl, 2600, .34, M['leafA' if i < 2 else 'leafB'], (6, .26))
    for i in range(2):   # poplar
        bl = [((rg.normal()*.35, rg.normal()*.35, 3+j*1.9), (1.25*(1-.10*j)+.25, 1.25*(1-.10*j)+.25, 1.6)) for j in range(6)]
        leafcloud(f't1{i}', bl, 2300, .30, M['leafB' if i else 'leafA'], (9, .2))
    for i in range(2):   # cypress
        bl = [((0, 0, 1.2+j*1.25), (.95*(1-(j/9)**2)+.12,)*2+(1.3,)) for j in range(9)]
        leafcloud(f't2{i}', bl, 2300, .27, M['leafC'], (2, .16), up=2.5)
    bl = [((rg.normal()*.6, rg.normal()*.6, .5+rg.random()*.4), (.7, .7, .55)) for _ in range(5)]
    leafcloud('t30', bl, 700, .2, M['leafA'])
    return [o.name for o in obs]   # indices sorted by name: 0-2 broad, 3-4 poplar, 5-6 cypress, 7 shrub

# ---------------- site ----------------
RISE = []   # (object, order 0..1, height)
def build(city=True, precinct=True, trees=True, far=True, forest=True, medina=True, tree_seed=5, carlos=False):
    M = mats(); ml = [M['tapial'], M['palace'], M['white'], M['roof'], M['win'], M['trim']]
    rg = default_rng(3); R = {}
    # terrain
    ny, nx = NEAR.shape; xs = np.arange(nx)*8.-2400; ys = np.arange(ny)*8.-2000; XX, YY = np.meshgrid(xs, ys)
    V = np.stack([XX, YY, NEAR], -1).reshape(-1, 3); I = np.arange(ny*nx).reshape(ny, nx)
    F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    R['near'] = mesh_obj('near', V, F, [M['ground']], smooth=True)
    if far:
        ny, nx = FAR.shape; xs = np.arange(nx)*50.-5500; ys = np.arange(ny)*50.-16500; XX, YY = np.meshgrid(xs, ys)
        Z = FAR.copy(); Z = Z+np.maximum(0, Z-1000)*.42; m = (abs(XX) < 2300) & (abs(YY) < 1900); Z[m] -= 60
        V = np.stack([XX, YY, Z], -1).reshape(-1, 3); I = np.arange(ny*nx).reshape(ny, nx)
        F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
        R['far'] = mesh_obj('far', V, F, [M['far']], smooth=True)
    precinct_poly = max((poly(w) for w in by('citywall') if len(w['g']) > 100), key=lambda p: p.area)
    hull = precinct_poly.buffer(12)
    foot = []
    if precinct:
        def add(mb, name, order, h):
            v = np.array(mb.v); o = (0, 0, float(v[:, 2].min()))
            ob = mb.obj(name, ml, origin=o); RISE.append((ob, order, h)); return ob
        done = set()
        for w in OSM:
            if w['k'] not in ('part', 'bld') or w['n'] in SKIP or len(w['g']) < 4: continue
            p = poly(w); c = p.centroid
            if p.area < 8 or not hull.contains(c): continue
            key = (round(c.x), round(c.y))
            if key in done: continue
            done.add(key); foot.append(p)
            rr = ring(p); zz = [float(zt(*q)) for q in rr]; z0 = min(zz)-1.5; rnd = float(rg.random()); mb = MB()
            order = (c.x+360)/720
            if w['n'] in TOWERS:
                z1 = min(zz)+TOWERS[w['n']]; walls(mb, p, z0, z1, 0, rnd*.5)
                tri(mb, p, lambda x, y: z1-.9, 0, rnd)
                inner = p.buffer(-.6, join_style=2)
                for q in parts_of(inner): walls(mb, q, z1-.9, z1, 0, rnd)
                rim = p.buffer(-.02, join_style=2).difference(inner)
                for q in parts_of(rim): tri(mb, q, lambda x, y: z1, 0, rnd)
                merlons(mb, rr+rr[:1], z1, mat=0, rnd=rnd*.5, w=1.15 if w['n'] == 'Torre de Comares' else .85, gap=1.0, h=1.25, d=.6)
                if w['n'] == 'Torre de Comares':   # low hipped roof of the Hall of the Ambassadors
                    for q in parts_of(p.buffer(-3.2, join_style=2)): walls(mb, q, z1-1, z1+1.6, 1, rnd); hip(mb, q, z1+1.6, .55, .5, 3, .3, wallmat=1)
                elif w['n'] in ('Torre de las Damas', 'Torre del Peinador de la Reina', 'Torre de las Infantas', 'Torre de la Cautiva', 'Torre de Mohamed'):
                    for q in parts_of(p.buffer(-1.0, join_style=2)): hip(mb, q, z1+.3, .5, .3, 3, .4, wallmat=1)
                for a, b in zip(rr, rr[1:]+rr[:1]):
                    L = math.dist(a, b)
                    if L < 5: continue
                    if w['n'] == 'Torre de Comares' and L > 10:
                        zb = z1-22
                        for i in range(3): arch_window(mb, a, b, .5+(i-1)*.25, zb, 2.1 if i != 1 else 2.6, 3.8 if i != 1 else 4.3, 4, 5, rnd=.4+.2*i, twin=(i == 1))
                        for i in range(5): arch_window(mb, a, b, .5+(i-2)*.13, zb+9.5, .95, 1.9, 4, 5, rnd=.3+.13*i)
                        for i in range(3): arch_window(mb, a, b, .5+(i-1)*.25, zb-7, .7, 1.4, 4, 5, rnd=.3*i+.1)
                    elif L > 6:
                        n = 2 if L > 11 else 1
                        for i in range(n): arch_window(mb, a, b, (i+.5)/n, z1-5.6, 1.25, 2.3, 4, 5, rnd=float(rg.random()), twin=True)
                        if TOWERS[w['n']] > 20: arch_window(mb, a, b, .5, z1-11.5, .7, 1.5, 4, 5, rnd=float(rg.random()))
                add(mb, w['n'], order, TOWERS[w['n']])
            else:
                lv = w['lv']; pal = -140 < c.x < 80 and -45 < c.y < 60
                if not medina and not pal and c.x > -160: continue
                h = (3.1*min(3, float(lv))+.8) if lv else (8.2 if pal else 6.0)
                if pal: h = 7.2+3.2*rnd
                if w['n'] in ('Sala de las Dos Hermanas', 'Sala de los Abencerrajes'): h = 14
                base = max(np.mean(zz), min(zz)+.5); z1 = base+h
                walls(mb, p, z0, z1, 1 if pal else 2, rnd)
                hip(mb, p, z1, .48, .6, 3, rnd, wallmat=5)
                for a, b in zip(rr, rr[1:]+rr[:1]):
                    L = math.dist(a, b)
                    if pal and L > 4:
                        n = max(1, int(L/4.2))
                        for i in range(n): arch_window(mb, a, b, (i+.5)/n, z1-3.4, 1.0, 1.9, 4, 5, rnd=float(rg.random()), twin=(i % 2 == 0))
                add(mb, w['n'] or 'b', order, h)
        # medina: small houses filling the empty upper town
        if medina:
            pal = Polygon([(-150, -48), (100, -48), (100, 70), (-150, 70)]); occ = unary_union([q.buffer(2.2) for q in foot]+[q.buffer(1) for q in (poly(w) for w in by('water'))]+[pal]); po = prep(occ); inn = prep(precinct_poly.buffer(-7)); cells = []
            rm = default_rng(11); cx = np.arange(-150, 330, 11.5)
            for gx in cx:
                for gy in np.arange(-280, 20, 10.5):
                    x = gx+rm.normal()*1.2; y = gy+rm.normal()*1.2-.52*(gx-0)*0
                    if rm.random() > (.72 if x > -40 else .35): continue
                    a = math.radians(-24+rm.normal()*5+(90 if rm.random() < .5 else 0)); sx, sy = rm.uniform(6.5, 10.5), rm.uniform(5.5, 8)
                    q = Polygon([(x+u*math.cos(a)-v*math.sin(a), y+u*math.sin(a)+v*math.cos(a)) for u, v in ((-sx/2, -sy/2), (sx/2, -sy/2), (sx/2, sy/2), (-sx/2, sy/2))])
                    if not inn.contains(q) or po.intersects(q) or any(q.intersects(k) for k in cells[-60:]): continue
                    cells.append(q)
            for q in cells:
                rr = ring(q); zz = [float(zt(*k)) for k in rr]; rnd = float(rm.random()); mb = MB(); hh = float(rm.choice([3.6, 6.2], p=[.5, .5]))+rnd*.6; z1 = np.mean(zz)+hh
                walls(mb, q, min(zz)-1, z1, 2, rnd); hip(mb, q, z1, .42, .45, 3, rnd, steps=1, wallmat=2); foot.append(q); add(mb, 'medina', (q.centroid.x+360)/720, hh)
        # curtain walls
        wls = [(w['g'], 9.0) for w in by('citywall')]+[(w['g'], 10.5) for w in OSM if w['n'] == 'Alcazaba']
        for k, (g, h) in enumerate(wls):
            L = LineString(g)
            if L.length < 30 or not hull.buffer(15).intersects(L): continue
            n = max(2, int(L.length/3)); pts = [L.interpolate(i/n, True).coords[0] for i in range(n+1)]
            pts = [q for q in pts]; z = zt([q[0] for q in pts], [q[1] for q in pts]); kern = np.ones(7)/7
            zs = np.convolve(np.pad(z, 3, 'edge'), kern, 'valid')+h; zs = np.maximum(zs, z+h*.8)
            pa = np.array(pts); tn = np.gradient(pa, axis=0); tn /= np.linalg.norm(tn, axis=1)[:, None]+1e-9; nm = np.stack([tn[:, 1], -tn[:, 0]], 1)
            A = pa+nm*1.1; B = pa-nm*1.1
            CH = 14
            for s in range(0, n, CH):
                mb = MB(); e = min(n, s+CH); u = 0
                for i in range(s, e):
                    d = math.dist(pts[i], pts[i+1]); zb0, zb1 = z[i]-3, z[i+1]-3
                    for X, sg in ((A, 1), (B, -1)):
                        q = [(*X[i], zb0), (*X[i+1], zb1), (*X[i+1], zs[i+1]), (*X[i], zs[i])]; q = q if sg > 0 else q[::-1]
                        mb.poly(q, [(u, 0), (u+d, 0), (u+d, h), (u, h)], 0, .2)
                    mb.poly([(*A[i], zs[i]), (*A[i+1], zs[i+1]), (*B[i+1], zs[i+1]), (*B[i], zs[i])], None, 0, .2); u += d
                    if d > 1.2:
                        ang = math.atan2(pa[i+1][1]-pa[i][1], pa[i+1][0]-pa[i][0]); m = 2 if d > 2.2 else 1
                        for j in range(m):
                            t = (j+.5)/m; zz_ = zs[i]*(1-t)+zs[i+1]*t
                            for X in (A, B):
                                c = X[i]*(1-t)+X[i+1]*t; c = c*.8+(pa[i]*(1-t)+pa[i+1]*t)*.2; mb.box(c, .8, .5, zz_-.1, zz_+.95, ang, 0, .2, .5)
                add(mb, f'wall{k}_{s}', (pa[s][0]+360)/720, h)
    R['foot'] = foot
    if city:
        mb = MB()
        for w in OSM:
            if w['k'] not in ('part', 'bld') or len(w['g']) < 4 or w['n'] in SKIP: continue
            p = poly(w); c = p.centroid
            if p.area < 14 or p.area > 900 or hull.contains(c) or math.hypot(c.x, c.y) > 1100: continue
            lv = float(w['lv'] or 2); lv = min(3, lv)
            rnd = float(rg.random()); z = zt(*np.array(ring(p)).T); h = 2.9*lv+.6+rnd
            zb = float(z.min()); z1 = float(z.mean())+h
            walls(mb, p, zb-1, z1, 2, rnd)
            try: hip(mb, p, z1, .42, .45, 3, rnd, steps=2, wallmat=2)
            except Exception: tri(mb, p, lambda x, y: z1, 3, rnd)
            foot.append(p)
        R['city'] = mb.obj('city', ml)
    if trees:
        tc = hidden_collection('trees'); make_trees(tc)
        fu = prep(unary_union([p.buffer(1.8) for p in foot])) if foot else None
        woods = [poly(w) for w in by('wood')]; gardens = [poly(w) for w in by('garden')]
        rt = default_rng(tree_seed); P = []; Sx = []; Ix = []
        def ok(q): return fu is None or not fu.intersects(Point(q))
        if forest:
            for p in woods:
                a = p.area; x0, y0, x1, y1 = p.bounds
                pp = prep(p); n = int((x1-x0)*(y1-y0)/24)
                for x, y in zip(rt.uniform(x0, x1, n), rt.uniform(y0, y1, n)):
                    if abs(x) > 1000 or abs(y) > 800 or not pp.contains(Point(x, y)): continue
                    dw = precinct_poly.exterior.distance(Point(x, y)); ins = precinct_poly.contains(Point(x, y))
                    if dw < 5 or not ok((x, y)): continue
                    near_wall = max(0, 1-(dw-5)/35)
                    if ins and rt.random() > .25: continue
                    P.append((x, y)); u = rt.random()
                    k = int(rt.choice([0, 1, 2, 3, 4, 5, 6], p=[.24, .24, .14, .12, .12, .07, .07])); s = (.75+.6*rt.random())*(1-.5*near_wall)
                    Ix.append(k); Sx.append(s)
        for p in gardens:
            if p.area < 60: continue
            x0, y0, x1, y1 = p.bounds; n = int(p.area/45)
            for x, y in zip(rt.uniform(x0, x1, n), rt.uniform(y0, y1, n)):
                if p.contains(Point(x, y)) and ok((x, y)) and math.hypot(x, y) < 700:
                    P.append((x, y)); k = int(rt.choice([5, 6, 7, 0, 1], p=[.25, .25, .3, .1, .1])); Ix.append(k); Sx.append(.6+.4*rt.random())
        if forest:   # hills behind + streets
            n = 15000
            for x, y in zip(rt.uniform(-1500, 2300, n), rt.uniform(-1900, 900, n)):
                if precinct_poly.distance(Point(x, y)) < 25 or not ok((x, y)): continue
                if (x < -330 and y < 0) and rt.random() < .8: continue
                P.append((x, y)); Ix.append(int(rt.choice([0, 1, 2, 5, 7], p=[.27, .27, .16, .08, .22]))); Sx.append(.6+.55*rt.random())
        P = np.array(P); Z = zt(P[:, 0], P[:, 1]); PT = np.column_stack([P, Z])
        R['tree_pts'] = PT
        # growth wave: spreads out from the canal entrance in the east (Torre del Agua)
        dl = np.hypot(P[:, 0]-340, P[:, 1]+200)/900+rt.random(len(P))*.25
        R['trees'] = scatter('forest', PT, Sx, rt.uniform(0, 6.28, len(P)), Ix, tc, dl)
        print('trees', len(P))
    # pools of the palaces
    for w in by('water'):
        p = poly(w); c = p.centroid
        if hull.contains(c) and p.area > 20:
            mb = MB(); z = float(zt(c.x, c.y))+.4; tri(mb, p, lambda x, y: z, 0, 0); ob = mb.obj('pool', [M['water']]); RISE.append((ob, .5, 0))
    R['precinct'] = precinct_poly
    return R
