"""1238: the red hill before the palace. s03 rider, s04 dry channel, s05 the water arrives, s13 the exiles."""
from common import *
import hero
from numpy.random import default_rng
from shots_hero import moon, face_cam, Birds, FONT

def vnoise(x, y, seed=0):
    """smooth value noise"""
    rg = default_rng(seed); G = rg.random((256, 256)); xi = np.floor(x).astype(int); yi = np.floor(y).astype(int); u = x-xi; v = y-yi
    u = u*u*(3-2*u); v = v*v*(3-2*v); g = lambda i, j: G[(xi+i) % 256, (yi+j) % 256]
    return (g(0, 0)*(1-u)+g(1, 0)*u)*(1-v)+(g(0, 1)*(1-u)+g(1, 1)*u)*v
def fbm(x, y, o=5, seed=0): return sum(vnoise(x*2**i+i*17, y*2**i+i*9, seed+i)*.5**i for i in range(o))/2

def dry_mat(name='dry'):
    def b(t):
        p = t.pos(); n = t.noise(p, .9, 6, .62); n2 = t.noise(p, 14, 5, .7); n0 = t.noise(p, .12, 3)
        c = t.mix(t.maprange(n, .35, .65), (.40, .175, .085), (.60, .335, .175)); c = t.mix(t.maprange(n2, .5, .8), c, (.26, .11, .055)); c = t.mix(t.maprange(n0, .45, .65, 0, .5), c, (.66, .44, .26))
        cr = t.attr('crack'); c = t.mix(cr, c, (.055, .022, .012))
        return dict(color=c, rough=.95, bump=t.bump(t.math('ADD', t.math('MULTIPLY', n2, .5), n), .8, .05), flat=(.45, .23, .12))
    return material(name, b)
def rock_mesh(name, seed, mat, coll):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); rg = default_rng(seed)
    P = np.array([v.co for v in bm.verts]); cuts = rg.normal(size=(16, 3)); cuts /= np.linalg.norm(cuts, axis=1)[:, None]; d = rg.uniform(.55, .95, 16)
    for n, k in zip(cuts, d): h = P@n-k; P -= np.outer(np.maximum(h, 0)*.92, n)
    P *= rg.uniform(.7, 1.15, 3)*(1, 1, .72); P += (fbm(P[:, 0]*3+9, P[:, 1]*3+P[:, 2]*2.3+5, 4, seed)[:, None]-.5)*.16*P
    F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return mesh_obj(name, P, F, [mat], smooth=True, coll=coll)
def tuft_mesh(name, seed, coll, mat, n=70, h=.42):
    rg = default_rng(seed); V = []; F = []
    for i in range(n):
        a = rg.uniform(0, 6.28); l = h*rg.uniform(.5, 1.2); b = rg.uniform(.15, .75); x, y = rg.normal(0, .06, 2); w = .006; dx, dy = math.cos(a), math.sin(a); k = len(V)
        for j in range(4):
            t = j/3; V += [(x+dx*b*l*t*t-dy*w*(1-t), y+dy*b*l*t*t+dx*w*(1-t), l*t*(1-.25*b*t)), (x+dx*b*l*t*t+dy*w*(1-t), y+dy*b*l*t*t-dx*w*(1-t), l*t*(1-.25*b*t))]
        for j in range(3): F.append((k+j*2, k+j*2+1, k+j*2+3, k+j*2+2))
    return mesh_obj(name, V, F, [mat], coll=coll)
def props():
    rk = material('rock', lambda t: dict(color=t.mix(t.noise(t.pos(), 3, 6, .65), (.30, .16, .09), (.58, .40, .26)), rough=.92, bump=t.bump(t.noise(t.pos(), 9, 6, .7), .7, .06), flat=(.42, .27, .16)))
    gr = material('drygrass', lambda t: dict(color=t.mix(t.n('ShaderNodeObjectInfo').outputs['Random'], (.60, .42, .17), (.42, .27, .10)), rough=.9, flat=(.5, .34, .13)))
    rc = hidden_collection('rocks'); [rock_mesh(f'r{i}', 20+i, rk, rc) for i in range(5)]
    gc = hidden_collection('tufts'); [tuft_mesh(f'g{i}', 40+i, gc, gr) for i in range(4)]
    return rc, gc, rk, gr
def load(n, mat, parent=None):
    d = np.load(os.path.join(DATA, n+'.npz')); o = mesh_obj(n, d['v'], d['f'], [mat], smooth=True); o.parent = parent; return o
def rider_mats():
    M = {}
    M['horse'] = material('m_horse', lambda t: dict(color=t.mix(t.noise(t.pos(), 6), (.035, .018, .011), (.075, .036, .02)), rough=.42, spec=.4))
    for k, c in dict(robe=(.72, .62, .46), white=(.86, .82, .74), skin=(.40, .22, .13), tack=(.10, .045, .02), beard=(.02, .013, .01)).items():
        M[k] = material('m_'+k, lambda t, c=c: dict(color=t.mix(t.noise(t.pos(), 9, 4), c, tuple(.7*x for x in c)), rough=.85))
    M['cloak'] = material('m_cloak', lambda t: dict(color=t.mix(t.noise(t.pos(), 5, 5), (.40, .018, .016), (.24, .010, .012)), rough=.8))
    M['dark'] = material('m_dark', lambda t: dict(color=(.045, .03, .03), rough=.9))
    return M
class Flag:
    """red Nasrid banner on a pole, cloth waved per frame"""
    def __init__(s, parent, base=(.31, -.36, .75), H=3.15, w=1.25, h=.95):
        s.w, s.h, s.H, s.b = w, h, H, base; nx, ny = 36, 24; s.nx, s.ny = nx, ny
        U, V = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny)); s.U, s.V = U, V; I = np.arange(nx*ny).reshape(ny, nx)
        F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); uv = np.stack([U, V], -1).reshape(-1, 2)[F.ravel()]
        tx = os.path.join(DATA, 'flag.png')
        def mt(t): c = image_tex(t, tx, t.n('ShaderNodeUVMap').outputs[0], proj='FLAT'); return t.n('ShaderNodeMixShader', .35, t.n('ShaderNodeBsdfDiffuse', c), t.n('ShaderNodeBsdfTranslucent', c))
        s.ob = mesh_obj('flag', np.zeros((nx*ny, 3)), F, [material('m_flag', mt)], uv=uv, smooth=True); s.ob.parent = parent
        mb = MB(); 
        for i in range(8):
            a, b = i*math.pi/4, (i+1)*math.pi/4; r = .018; mb.poly([(base[0]+r*math.cos(a), base[1]+r*math.sin(a), base[2]), (base[0]+r*math.cos(b), base[1]+r*math.sin(b), base[2]), (base[0]+r*math.cos(b), base[1]+r*math.sin(b), base[2]+H), (base[0]+r*math.cos(a), base[1]+r*math.sin(a), base[2]+H)])
        p = mb.obj('pole', [material('m_pole', lambda t: dict(color=(.16, .08, .035), rough=.6))]); p.parent = parent
        import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=.055); me = bpy.data.meshes.new('fin'); bm.to_mesh(me); bm.free(); fo = bpy.data.objects.new('fin', me); me.materials.append(material('m_gold', lambda t: dict(color=(.85, .55, .16), rough=.25, metal=1))); fo.location = (base[0], base[1], base[2]+H+.05); fo.scale = (1, 1, 1.7); fo.parent = parent; bpy.context.scene.collection.objects.link(fo)
    def update(s, f, dirx=(-1, .15), sp=1.0):
        t = f/30*sp; U, V = s.U, s.V; ph = U*7.5-t*8.5+V*1.1; amp = .16*U**.8
        d = np.array(dirx)/np.hypot(*dirx); n = np.array((-d[1], d[0])); L = U*s.w*(1-.06*U)
        off = amp*np.sin(ph)+.05*U*np.sin(ph*2.3+1.3); X = s.b[0]+d[0]*L+n[0]*off; Y = s.b[1]+d[1]*L+n[1]*off
        Z = s.b[2]+s.H-.06-(1-V)*s.h-.16*U**1.5+.05*U*np.sin(ph*.8+V*2)
        s.ob.data.vertices.foreach_set('co', np.stack([X, Y, Z], -1).astype('f4').ravel()); s.ob.data.update()
def make_rider(scale=1.0, banner=True, M=None, silhouette=False):
    M = M or rider_mats(); e = bpy.data.objects.new('rider', None); bpy.context.scene.collection.objects.link(e); e.scale = (scale,)*3
    if banner: load('horse', M['horse'], e)
    for k in ('robe', 'tack', 'skin', 'beard', 'white', 'cloak'): load(('rider_' if banner else 'riderb_')+k, M[k], e)
    return e, M

def patch(cx, cy, half, step, zf, crack=0.0, seed=3, mat=None, hole=None):
    n = int(2*half/step)+1; a = np.linspace(-half, half, n); X, Y = np.meshgrid(cx+a, cy+a)
    Z = zf(X, Y); cr = np.zeros_like(X)
    if crack:   # voronoi mud cracks
        rg = default_rng(seed); cs = crack; gx = X/cs+.5*(fbm(X*1.7, Y*1.7, 3, 5)-.5); gy = Y/cs+.5*(fbm(X*1.7+40, Y*1.7, 3, 6)-.5); ix = np.floor(gx).astype(int); iy = np.floor(gy).astype(int); J = rg.random((128, 128, 2)); d1 = np.full(X.shape, 9.); d2 = d1.copy()
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                p = J[(ix+i) % 128, (iy+j) % 128]; d = np.hypot(ix+i+p[..., 0]-gx, iy+j+p[..., 1]-gy); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1)
        e = np.clip((d2-d1)/.13, 0, 1); cr = (1-e)**1.5; Z = Z-cr*crack*.16+(1-e)*0+np.clip(d1, 0, .5)**2*-.0-.02*crack*np.clip((d2-d1), 0, .5)*-1.5
    I = np.arange(n*n).reshape(n, n); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    if hole is not None: F = F[~hole(X, Y).ravel()[F].all(1)]
    return mesh_obj('patch', np.stack([X, Y, Z], -1), F, [mat or dry_mat()], smooth=True, attrs={'crack': ('POINT', 'FLOAT', cr.ravel())})

def dry_world():
    R = hero.build(city=False, precinct=False, forest=False, trees=False); hero.set_green(.12); return R

def s03():
    """a rider with a red banner looks at the bare red hill"""
    s = bpy.context.scene; dry_world(); sky(cloud_scale=2.6); S = sun(150, 14, 5); c = camera(34); M = rider_mats()
    ox, oy = -318, 322; oz = float(hero.zt(ox, oy))+34
    def zf(X, Y): r = np.hypot(X-ox, Y-oy); return oz-.0-np.clip(r-9, 0, None)**1.25*.55+(fbm(X*.35+50, Y*.35+20, 5, 7)-.5)*1.5*np.clip(r/3-.6, .06, 1)+(fbm(X*2.2, Y*2.2, 3, 8)-.5)*.10
    patch(ox, oy, 40, .16, zf, mat=dry_mat()); rc, gc, *_ = props(); rg = default_rng(8)
    n = 420; a = rg.uniform(0, 6.28, n); r = 2.3+rg.random(n)**.8*22; x, y = ox+r*np.cos(a), oy+r*np.sin(a); sc = .05+.42*rg.random(n)**5
    scatter('rk', np.column_stack([x, y, zf(x, y)+sc*.1]), sc, rg.uniform(0, 6.28, n), rg.integers(0, 5, n), rc)
    n = 900; a = rg.uniform(0, 6.28, n); r = 1.8+rg.random(n)**.7*20; x, y = ox+r*np.cos(a), oy+r*np.sin(a); keep = fbm(x*.5, y*.5, 3, 9) > .47; x, y = x[keep], y[keep]; n = len(x)
    scatter('tf', np.column_stack([x, y, zf(x, y)-.02]), .7+rg.random(n)*.9, rg.uniform(0, 6.28, n), rg.integers(0, 4, n), gc)
    # sparse shrubs on the hill
    tc = hidden_collection('trees'); hero.make_trees(tc); rt = default_rng(4); n = 1500; x = rt.uniform(-700, 1200, n); y = rt.uniform(-900, 260, n)
    scatter('shr', np.column_stack([x, y, hero.zt(x, y)]), .5+rt.random(n)*1.1, rt.uniform(0, 6.28, n), rt.choice([7, 7, 7, 0, 2], n), tc)
    e, _ = make_rider(1.0, True, M); yaw = math.atan2(-285, 262); e.location = (ox, oy, zf(np.array(ox*1.), np.array(oy*1.))+.02); e.rotation_euler[2] = yaw+.30; fl = Flag(e)
    fw = Vector((math.cos(yaw), math.sin(yaw), 0)); rt_ = Vector((fw.y, -fw.x, 0)); O = Vector((ox, oy, oz)); B = Birds(9, 9, .9)
    def up(f):
        k = f/170; e0 = O-fw*lerp(6.9, 5.6, k)+rt_*lerp(2.7, .9, k)+Vector((0, 0, lerp(1.0, 2.35, k))); g0 = O+rt_*lerp(1.10, .95, k)+Vector((0, 0, lerp(2.75, 2.45, k)))
        look(c, e0, g0, lens=31); fl.update(f, (.25, -1)); 
        set_sky(sun_elev=11, sun_rot=0, strength=.14, night=0, cover=.52, tint=(1, .84, .68), cloudlit=(1, .80, .60), cloudshade=(.52, .42, .44), cloud_off=(.2+f*.0022, .1), gi=1.05); set_fog((.90, .66, .48), 1/14000)
        sun(158, 14, 5.4, (1, .66, .38), .7, ob=S); B.update(f, (ox+130, oy-20, oz+38), (-10, -13, .5))
    return up

# ---- the stone channel (acequia) on the red hill ----
CW, CD = .85, .55     # half width, depth
def channel_set(green=False):
    m = dry_mat(); path_x = lambda Y: .55*np.sin(Y*.16)+.0*Y
    def zf(X, Y): d = np.abs(X-path_x(Y)); base = Y*.055+(fbm(X*.4+8, Y*.4+3, 4, 12)-.5)*1.1*np.clip((d-1.6)/3, 0, 1)+(fbm(X*3, Y*3, 3, 13)-.5)*.05; return base+np.clip(d-7, 0, None)**1.3*.10
    def ground(X, Y): d = np.abs(X-path_x(Y)); z = zf(X, Y); return np.where(d < CW+.25, z-CD-.12+.03*(fbm(X*4, Y*4, 3, 3)), z)
    ob = patch(0, 11, 15, .042, ground, crack=.42, mat=m)
    rc, gc, rk, gr = props(); rg = default_rng(3); mb = MB(); st = material('chstone', lambda t: dict(color=t.mix(t.math('ADD', t.math('MULTIPLY', t.attr('rnd'), .6), t.math('MULTIPLY', t.noise(t.pos(), 7, 6, .65), .5)), (.34, .19, .105), (.70, .49, .32)), rough=.9, bump=t.bump(t.noise(t.pos(), 16, 6, .7), .8, .03), flat=(.5, .36, .25)))
    y = -5.
    while y < 26:   # rough-cut stone lining, both banks
        L = rg.uniform(.38, .8)
        for sg in (1, -1):
            yy = y+L/2+rg.uniform(-.05, .05); px = float(path_x(yy)); ang = math.atan2(1, .55*.16*math.cos(yy*.16)); z = float(zf(np.array(px+sg*1.0), np.array(yy)))
            mb.box((px+sg*(CW+.17+rg.uniform(-.02, .03)), yy), L*.95, .34, z-CD-.2, z+.10+rg.uniform(-.03, .04), ang+rg.normal()*.03, 0, float(rg.random()))
        y += L
    so = mb.obj('stones', [st]); bv = so.modifiers.new('b', 'BEVEL'); bv.width = .035; bv.segments = 2; bv.limit_method = 'NONE'
    n = 260; x = rg.uniform(-13, 13, n); y = rg.uniform(-3, 25, n); k = abs(x-path_x(y)) > 1.7; x, y = x[k], y[k]; n = len(x); sc = .04+.34*rg.random(n)**4
    scatter('rk', np.column_stack([x, y, zf(x, y)+sc*.1]), sc, rg.uniform(0, 6.28, n), rg.integers(0, 5, n), rc)
    n = 420; x = rg.uniform(-13, 13, n); y = rg.uniform(-3, 25, n); k = (abs(x-path_x(y)) > 1.4) & (fbm(x*.6, y*.6, 3, 2) > .5); x, y = x[k], y[k]; n = len(x)
    scatter('tf', np.column_stack([x, y, zf(x, y)-.02]), .5+rg.random(n)*.7, rg.uniform(0, 6.28, n), rg.integers(0, 4, n), gc)
    return zf, path_x, gc
def hill_backdrop():
    """the real red hill, moved behind the channel"""
    R = hero.build(city=False, precinct=False, forest=False, trees=False); hero.set_green(.10); em = bpy.data.objects.new('world', None); bpy.context.scene.collection.objects.link(em)
    for k in ('near', 'far'): R[k].parent = em
    # bring viewpoint (-330,300,z) to origin, looking along +Y toward the hill
    a = math.atan2(-300-20, 330-60); em.rotation_euler[2] = math.pi/2-a; 
    v = Matrix.Rotation(math.pi/2-a, 3, 'Z')@Vector((-318, 322, 0)); em.location = (-v.x, -v.y+30, -float(hero.zt(-318, 322))-30)
    return em
def s04():
    s = bpy.context.scene; hill_backdrop(); zf, px, gc = channel_set(); sky(cloud_scale=2.6); S = sun(35, 30, 5); c = camera(28)
    def up(f):
        k = f/75; look(c, (lerp(.50, .12, k), lerp(-3.2, -2.0, k), lerp(.62, .92, k)), (lerp(.2, .1, k), 14, lerp(1.25, 2.6, k)), lens=lerp(27, 29, k))
        set_sky(sun_elev=32, sun_rot=60, strength=.115, night=0, cover=.25, tint=(1, .92, .80), cloudlit=(1, .95, .88), cloudshade=(.62, .58, .58), cloud_off=(f*.002, 0), gi=1.05); set_fog((.92, .74, .56), 1/9000); sun(38, 34, 5.6, (1, .85, .66), .6, ob=S)
    return up
def water_mat():
    def b(t):
        p = t.pos(); fo = t.attr('foam'); n = t.noise(t.mapping(p, (1, .55, 1)), 9, 5, .62)
        tv = t.n('ShaderNodeValue'); tv.name = 'time'; mp = t.n('ShaderNodeCombineXYZ', 0, tv, 0); q = t.n('ShaderNodeVectorMath', p, mp, operation='ADD').outputs[0]
        w1 = t.noise(t.mapping(q, (1.5, .55, 1)), 3.2, 4, .6, .6); w2 = t.noise(t.mapping(q, (3, 1, 1)), 9, 3, .6)
        st = t.math('ADD', t.maprange(t.noise(t.mapping(q, (4.5, .7, 1)), 2.6, 4, .62), .56, .74, 0, .8), t.math('MULTIPLY', fo, t.maprange(t.noise(t.mapping(q, (1.6, 1, 1)), 7, 6, .72, .5), .36, .60, .12, 1.0)), clamp=True)
        c = t.mix(st, t.mix(w1, (.012, .10, .105), (.05, .25, .235)), (.86, .93, .94))
        return dict(color=c, rough=t.maprange(st, 0, 1, .07, .6), spec=.55, bump=t.bump(t.math('ADD', w1, t.math('MULTIPLY', w2, .35)), .36, .10), flat=(.05, .2, .2))
    return material('flow', b)
class Flow:
    """water sheet inside the channel with a foaming front moving along +y (uphill!)"""
    def __init__(s, zf, px):
        s.px, s.zf = px, zf; nx, ny = 34, 620; s.nx, s.ny = nx, ny; s.u = np.linspace(-1, 1, nx); I = np.arange(nx*ny).reshape(ny, nx)
        F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
        s.ob = mesh_obj('water', np.zeros((nx*ny, 3)), F, [water_mat()], smooth=True, attrs={'foam': ('POINT', 'FLOAT', np.zeros(nx*ny))})
        dm = material('drop', lambda t: dict(color=(.88, .94, .95), rough=.25, spec=.6)); import bmesh
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); me = bpy.data.meshes.new('d'); bm.to_mesh(me); bm.free(); me.materials.append(dm); me.shade_smooth(); col = hidden_collection('dr'); o = bpy.data.objects.new('d', me); col.objects.link(o)
        rg = default_rng(6); s.N = 2600; s.rg = rg; s.k = rg.random((s.N, 6)); s.dr = scatter('drops', np.zeros((s.N, 3)), np.ones(s.N), np.zeros(s.N), np.zeros(s.N, int), col)
    def update(s, f, front, level=.40):
        t = f/30; y = np.linspace(-6, front, s.ny); U, Y = np.meshgrid(s.u, y); wob = .55*(fbm(U*1.6+5, U*0+t*2.2, 3, 23)-.5)+.28*(fbm(U*5+5, U*0+t*4, 3, 24)-.5); d = np.maximum(front-Y-wob*np.exp(-(front-Y)/2.2)-.30*U**2*np.exp(-(front-Y)/1.0), 0); X = s.px(Y)+U*(CW+.05); fr = np.clip(d/2.6, 0, 1); prof = fr**.42*(1+.16*np.exp(-((d-1.6)/.9)**2))
        nz = fbm(X*2.2+3, Y*1.6-t*5+9, 4, 21)-.5; nf = fbm(X*5, Y*4-t*8, 3, 22)-.5
        bed = s.zf(s.px(Y), Y)-CD-.08; Z = bed+level*prof*(1-.10*U**2)+nz*.13*fr+nf*.13*np.exp(-d/2.2)*np.clip(d/.4, 0, 1)
        X = X+.05*np.sin(Y*6)*(np.abs(U) > .9)*0; Y2 = Y
        foam = np.clip(np.exp(-d/1.5)*1.25+np.clip(nf*4, 0, 1)*np.exp(-d/3)*.8+np.clip(nz*3-.45, 0, 1)*np.exp(-d/6)*1.2+(np.abs(U) > .93)*.35, 0, 1)
        s.ob.data.vertices.foreach_set('co', np.stack([X, Y2, Z], -1).astype('f4').ravel()); s.ob.data.attributes['foam'].data.foreach_set('value', foam.astype('f4').ravel()); s.ob.data.update()
        s.ob.data.materials[0].node_tree.nodes['time'].outputs[0].default_value = -t*2.6
        k = s.k; life = (t*1.7*(.7+k[:, 0]*.6)+k[:, 1]) % 1; yy = front-.25-1.5*k[:, 2]**1.5+life*.22*k[:, 3]; xx = s.px(yy)+(k[:, 4]*2-1)*(CW-.05+life*.35*(k[:, 5] > .5)); zz = s.zf(s.px(yy), yy)-CD+level*1.1+(life*2.2-life**2*2.5)*(.08+.30*k[:, 3])
        me = s.dr.data; me.vertices.foreach_set('co', np.stack([xx, yy, zz], -1).astype('f4').ravel()); me.attributes['sc'].data.foreach_set('value', (.0025+.0085*k[:, 0]**3)*(1-life*.4)); me.update()
def s05():
    """the river climbs the hill"""
    s = bpy.context.scene; hill_backdrop(); zf, px, gc = channel_set(); sky(cloud_scale=2.6); S = sun(35, 30, 5); c = camera(26); W = Flow(zf, px)
    gm = material('sprout', lambda t: dict(color=t.mix(t.n('ShaderNodeObjectInfo').outputs['Random'], (.10, .22, .03), (.26, .36, .06)), rough=.7, flat=(.15, .27, .04))); fm = material('flower', lambda t: dict(color=t.mix(t.n('ShaderNodeObjectInfo').outputs['Random'], (.75, .05, .05), (.95, .55, .10)), rough=.7))
    cc = hidden_collection('sprouts'); [tuft_mesh(f'a{i}', 60+i, cc, gm, 60, .34) for i in range(3)]
    rg = default_rng(5); n = 2600; y = rg.uniform(-4, 25, n); d = (CW+.38+rg.random(n)**1.7*2.9); x = px(y)+d*rg.choice([-1, 1], n)
    G = scatter('spr', np.column_stack([x, y, zf(x, y)-.02]), .45+rg.random(n)*.85, rg.uniform(0, 6.28, n), rg.integers(0, 3, n), cc, y+d*1.3)
    def up(f):
        fr = -1.6+f*.20+max(0, f-40)*.10; k = f/75
        look(c, (lerp(.42, .10, k), lerp(-3.4, -.9, k), lerp(.80, 1.30, k)), (.12, 14, lerp(1.0, 1.5, k)), lens=26); W.update(f, fr); set_progress(G, fr-1.2)
        set_sky(sun_elev=32, sun_rot=60, strength=.12, night=0, cover=.35, tint=(1, .95, .88), cloudlit=(1, .95, .88), cloudshade=(.62, .60, .62), cloud_off=(.2+f*.002, 0), gi=1.1); set_fog((.88, .78, .66), 1/11000); sun(38, 34, 5.6, (1, .88, .72), .6, ob=S)
    return up
def s13():
    """the last king and his people ride away"""
    s = bpy.context.scene; sky(cloud_scale=3.0); S = sun(90, 4, 2.0); c = camera(48); M = rider_mats(); m = dry_mat(); hz = lambda X: 1.2*np.sin(X*.06+.6)+.5*np.sin(X*.17)
    for m_ in M.values():
        pass
    def zf(X, Y): return hz(X)-np.abs(Y)**1.35*.16+(fbm(X*.5, Y*.5+7, 4, 31)-.5)*.5*np.clip(np.abs(Y)/1.5-.4, .08, 1)
    n = 520; a = np.linspace(-46, 46, n); b = np.linspace(-13, 13, 150); X, Y = np.meshgrid(a, b); Z = zf(X, Y); I = np.arange(X.size).reshape(X.shape); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    mesh_obj('ridge', np.stack([X, Y, Z], -1), F, [m], smooth=True, attrs={'crack': ('POINT', 'FLOAT', np.zeros(X.size))})
    rc, gc, *_ = props(); rg = default_rng(12); n = 700; x = rg.uniform(-44, 44, n); y = rg.uniform(-7, 5, n); k = abs(y) > .8; x, y = x[k], y[k]; n = len(x); scatter('tf', np.column_stack([x, y, zf(x, y)-.03]), .6+rg.random(n), rg.uniform(0, 6.28, n), rg.integers(0, 4, n), gc)
    WK = []
    for i in range(8): d = np.load(f'{DATA}/walk{i}.npz'); me = mesh_obj(f'wk{i}', d['v'], d['f'], [M['horse']], smooth=True); bpy.context.scene.collection.objects.unlink(me); WK.append(me.data)
    # far mountains as layered silhouettes
    for j, (d, h, sd) in enumerate(((900, 90, 41), (2200, 330, 42), (5200, 980, 43))):
        x = np.linspace(-d*1.2, d*1.2, 260); r = h*(.35+fbm(x/d*3.1+sd, x*0+sd, 6, sd)*1.0); V = np.vstack([np.column_stack([x, x*0+d, x*0-400]), np.column_stack([x, x*0+d, r-h*.75])]); q = 260; mesh_obj('mt', V, [(i, i+1, i+1+q, i+q) for i in range(q-1)], [M['dark']])
    R = []
    for i, (off, col) in enumerate(((0, 1), (4.3, 0), (8.2, 0), (12.6, 0), (16.3, 0), (20.4, 0), (24.3, 0))):
        mm = dict(M); e, _ = make_rider(1, False, mm); h = bpy.data.objects.new('hw', WK[0]); bpy.context.scene.collection.objects.link(h); h.parent = e; R.append((e, h, off, rg.random(), rg.uniform(-.5, .5) if i else 0))
    fe, _, _, _, _ = R[2]; fl = Flag(fe, base=(.22, -.30, .85), H=2.7, w=1.1, h=.8); B = Birds(12, 15, .5)
    def up(f):
        t = f/30
        for e, h, off, ph, dy in R:
            x = 7.5-off+t*1.25; y = dy; e.location = (x, y, float(zf(np.array(x), np.array(y)))-.03+.025*math.sin(t*6.6+ph*6)); h.data = WK[int((t*1.05+ph)*8) % 8]
            sl = float(zf(np.array(x+.6), np.array(y))-zf(np.array(x-.6), np.array(y)))/1.2; e.rotation_euler = (0, -math.atan(sl), 0)
        fl.update(f, (-1, .2), .7)
        look(c, (lerp(.2, 1.6, f/90), -20, 1.6), (lerp(.6, 2.0, f/90), 0, lerp(4.0, 3.7, f/90)), lens=46)
        set_sky(sun_elev=1.0, sun_rot=0, strength=.13, night=0, cover=.72, tint=(1.0, .46, .36), cloudlit=(1.0, .34, .16), cloudshade=(.26, .11, .19), cloud_off=(.7+f*.0025, .2), gi=.55); set_fog((.72, .26, .19), 1/2600); sun(96, 5, 3.2, (1, .38, .15), 1, ob=S); B.update(f, (-6, 60, 17), (3.5, 0, .3))
    return up
SHOTS = dict(s03=(s03, 170), s04=(s04, 75), s05=(s05, 75), s13=(s13, 90))
