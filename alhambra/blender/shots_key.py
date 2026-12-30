"""s11a: January 1492, the Alhambra under snow.  s11b: the key of the city is laid down."""
from common import *
import hero
from numpy.random import default_rng
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity

def add_snow(mat, amount, lo=.45, hi=.80, scale=.25):
    """whiten upward-facing parts of an existing hero material"""
    nt = mat.node_tree; t = NT(nt); g = t.n('ShaderNodeNewGeometry'); nz = t.n('ShaderNodeSeparateXYZ', g.outputs['Normal']).outputs[2]; nz = t.math('ABSOLUTE', nz); n = t.noise(g.outputs['Position'], scale, 5, .62)
    k = t.math('MULTIPLY', t.maprange(t.math('ADD', nz, t.math('MULTIPLY', t.math('SUBTRACT', n, .5), .9)), lo, hi, 0, 1, True), amount)
    for nd in [q for q in nt.nodes if q.type in ('BSDF_PRINCIPLED', 'BSDF_DIFFUSE', 'BSDF_TRANSLUCENT')]:
        sk = nd.inputs['Base Color' if nd.type == 'BSDF_PRINCIPLED' else 'Color']; src = sk.links[0].from_socket if sk.links else tuple(sk.default_value)[:3]; t.set(sk, t.mix(k, src, (.80, .84, .92)))
def s11a():
    s = bpy.context.scene; R = hero.build(); M = hero.mats(); hero.set_green(.35)
    for k, a in (('tapial', .92), ('palace', .92), ('white', .92), ('roof', .93), ('ground', .95), ('trim', .9), ('leafA', .55), ('leafB', .55), ('leafC', .42), ('far', .9)): add_snow(M[k], a, *((.35, .75) if k in ('roof', 'ground', 'far') else (.45, .8)), scale=.004 if k == 'far' else .22)
    sky(cloud_scale=3.0); S = sun(200, 25, 1); c = camera(36); import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); me = bpy.data.meshes.new('fl'); bm.to_mesh(me); bm.free(); me.materials.append(material('flake', lambda t: t.n('ShaderNodeEmission', (.86, .90, 1), .75), fog=False)); fc = hidden_collection('flk'); fc.objects.link(bpy.data.objects.new('fl', me))
    rg = default_rng(3); N = 4200; K = rg.random((N, 6)); B = np.array((52., 46., 110.)); fl = scatter('snow', np.zeros((N, 3)), np.ones(N), np.zeros(N), np.zeros(N, int), fc); fl.visible_shadow = False
    def up(f):
        k = f/125; e = path([(0, (-330, 430, 838)), (125, (-228, 318, 818))], f); g = path([(0, (-70, 30, 800)), (125, (-62, 34, 795))], f); look(c, e, g, lens=36); bpy.context.view_layer.update()
        set_sky(sun_elev=14, sun_rot=90-200, strength=.040, night=0, cover=1.15, tint=(.80, .88, 1.0), cloudlit=(.40, .44, .53), cloudshade=(.17, .19, .26), gi=2.6, cloud_off=(.4+f*.005, .1)); set_fog((.30, .335, .42), 1/2300); sun(205, 28, .9, (.75, .85, 1), 8, ob=S); hero.set_night(3.0*(.85+.15*math.sin(f*.5)), 1.0)
        t = f/30; q = K[:, :3].copy(); q[:, 1] = (q[:, 1]-t*(.13+.10*K[:, 3])) % 1; q[:, 0] = (q[:, 0]+t*.07+.02*np.sin(t*2+K[:, 4]*6)) % 1; P = (q-(.5, .5, 0))*B; P[:, 2] = -1.6-P[:, 2]*K[:, 5]**.5; mw = np.array(c.matrix_world); W = P@mw[:3, :3].T+mw[:3, 3]
        fl.data.vertices.foreach_set('co', W.astype('f4').ravel()); fl.data.attributes['sc'].data.foreach_set('value', (np.minimum(.055, (.0022+.0014*K[:, 4])*-P[:, 2])).astype('f4')); fl.data.update()
    return up

# ---------- the key ----------
def curve2d(name, geom, th, bev, mat, parent=None, seg=3):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = th/2-bev; cu.bevel_depth = bev; cu.bevel_resolution = seg
    for p in (geom.geoms if hasattr(geom, 'geoms') else [geom]):
        for r in [p.exterior]+list(p.interiors):
            c = np.array(r.coords)[:-1]; sp = cu.splines.new('POLY'); sp.points.add(len(c)-1); sp.points.foreach_set('co', np.column_stack([c, np.zeros(len(c)), np.ones(len(c))]).ravel()); sp.use_cyclic_u = True
    ob = bpy.data.objects.new(name, cu); cu.materials.append(mat); ob.parent = parent; bpy.context.scene.collection.objects.link(ob); return ob
def lathe_x(name, prof, mat, parent, n=48):
    """profile (x, r) turned around the X axis"""
    V = [(x, r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n)) for x, r in prof for i in range(n)]; F = np.array([(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(prof)-1) for i in range(n)]); o = mesh_obj(name, V, F, [mat], smooth=True); o.parent = parent; return o
def key(mat, gold):
    e = bpy.data.objects.new('key', None); bpy.context.scene.collection.objects.link(e); C = Point(-1.02, 0)
    ring = C.buffer(.46, 48).difference(C.buffer(.375, 48)); lobes = unary_union([Point(-1.02+.47*math.cos(a), .47*math.sin(a)).buffer(.105, 24) for a in np.arange(8)*math.pi/4]); holes = unary_union([Point(-1.02+.485*math.cos(a), .485*math.sin(a)).buffer(.050, 20) for a in np.arange(8)*math.pi/4])
    sq = lambda r, rot: affinity.rotate(box(-1.02-r, -r, -1.02+r, r), rot, origin=C); st = sq(.262, 0).union(sq(.262, 45)); star = st.difference(st.buffer(-.045, join_style=2)); rose = unary_union([affinity.rotate(affinity.scale(Point(-1.02+.115, 0).buffer(.07, 20), 1, .5), 45*k, origin=C) for k in range(8)]).union(C.buffer(.045, 20)); sp = unary_union([affinity.rotate(box(-1.02+.15, -.014, -1.02+.40, .014), 45*k, origin=C) for k in range(8)])
    curve2d('bow', ring.union(lobes).difference(holes).union(star).union(rose).union(sp), .105, .026, mat, e)
    curve2d('bowg', C.buffer(.425, 48).difference(C.buffer(.405, 48)), .13, .008, gold, e)
    pr = [(-.52, .0), (-.52, .10), (-.49, .13), (-.44, .13), (-.41, .085), (-.36, .075), (-.34, .11), (-.31, .125), (-.28, .11), (-.26, .072)]; x = -.22
    for i in range(5): pr += [(x, .070), (x+.012, .090), (x+.036, .090), (x+.048, .070)]; x += .062
    pr += [(.12, .066), (.62, .062), (.64, .085), (.68, .092), (.72, .085), (.74, .062), (1.38, .060), (1.42, .080), (1.47, .080), (1.52, .045), (1.53, 0)]; lathe_x('shaft', pr, mat, e)
    for x in (-.465, -.31, .68): lathe_x('gr', [(x-.018, .06), (x-.014, .135 if x < 0 else .100), (x+.014, .135 if x < 0 else .100), (x+.018, .06)], gold, e)
    bit = box(.80, -.60, 1.34, -.03); cut = unary_union([box(.86, -.52, .92, -.36), box(.98, -.62, 1.04, -.44), box(1.10, -.62, 1.16, -.44), box(1.22, -.62, 1.28, -.44), box(.98, -.34, 1.28, -.28), box(1.10, -.34, 1.16, -.18), box(.78, -.26, .92, -.20), box(1.24, -.20, 1.36, -.14)]); curve2d('bit', bit.difference(cut), .085, .014, mat, e)
    return e
def s11b():
    s = bpy.context.scene; s.world.light_settings.distance = .8
    def iron(t):
        p = t.n('ShaderNodeTexCoord').outputs['Object']; n = t.noise(p, 5, 7, .65); n2 = t.noise(p, 38, 5, .7); pt = t.maprange(t.n('ShaderNodeNewGeometry').outputs['Pointiness'], .47, .54); c = t.mix(n, (.23, .185, .14), (.40, .33, .25)); c = t.mix(t.maprange(n, .58, .72, 0, .8), c, (.20, .075, .03)); c = t.mix(t.math('MULTIPLY', pt, .5), c, (.72, .64, .52)); return dict(color=c, rough=t.maprange(n2, .3, .7, .24, .52), metal=.95, bump=t.bump(n2, .22, .012), flat=(.2, .15, .1))
    im = material('iron', iron, fog=False); gd = material('kgold', lambda t: dict(color=(.95, .58, .17), rough=.22, metal=1, flat=(.8, .5, .15)), fog=False)
    def velvet(t):
        n = t.noise(t.pos(), 2.2, 5, .6); n2 = t.noise(t.pos(), 240, 2, .6); lw = t.n('ShaderNodeLayerWeight', .35).outputs[1]; c = t.mix(n, (.13, .003, .007), (.22, .006, .012)); c = t.mix(t.math('POWER', lw, 1.6), c, (.70, .085, .075)); return dict(color=c, rough=.95, spec=.08, bump=t.bump(n2, .35, .004), flat=(.24, .01, .012))
    vm = material('velvet', velvet, fog=False); n = 340; u = np.linspace(-1.12, 1.12, n); U, W = np.meshgrid(u, u); HS = 2.15; K = key(im, gd)
    from shots_field import fbm
    prof = lambda a: np.clip(1-np.abs(a)**5.5, 0, 1); base = .85*(prof(U/1.0)*prof(W/1.0))**.42; r = np.hypot(U, W); th = np.arctan2(W, U); fold = (.030*np.sin(th*9+3*fbm(U*2+9, W*2+4, 3, 2))*np.clip(r-.35, 0, 1)**1.3+.075*(fbm(U*1.6+30, W*1.6+20, 4, 5)-.5))*(base > .02)
    I = np.arange(n*n).reshape(n, n); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); X, Y = U*HS*(1-.07*np.clip(np.abs(W), 0, 1)**2*0+.0), W*HS; pinch = 1-.075*(1-np.clip(np.abs(W), 0, 1)**2)*np.clip(np.abs(U), 0, 1)**3; pinch2 = 1-.075*(1-np.clip(np.abs(U), 0, 1)**2)*np.clip(np.abs(W), 0, 1)**3; X, Y = X*pinch, Y*pinch2; KA = math.radians(64); ca, sa = math.cos(KA), math.sin(KA); lx, ly = X*ca+Y*sa, -X*sa+Y*ca
    dk = np.minimum(np.abs(np.hypot(lx+1.02, ly)-.42)-.12, np.where((lx > -.55) & (lx < 1.5), np.abs(ly)-.07, 9)); dk = np.minimum(dk, np.maximum(np.abs(lx-1.07)-.27, np.abs(ly+.31)-.29)); dent = np.exp(-(np.clip(dk, 0, None)/.16)**1.4)
    cu = mesh_obj('cushion', np.stack([X, Y, base+fold], -1), F, [vm], smooth=True)
    # gold cord along the seam + tassels
    pts = [];
    for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        for q in np.linspace(0, 1, 60, False): x, y = a[0]+(b[0]-a[0])*q, a[1]+(b[1]-a[1])*q; pts.append((x*HS*(1-.075*(1-abs(y)**2)*abs(x)**3), y*HS*(1-.075*(1-abs(x)**2)*abs(y)**3), .10))
    P = np.array(pts); m = len(P); cv = []
    for ph in (0, math.pi):
        T = np.roll(P, -1, 0)-np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; nn = np.stack([T[:, 1], -T[:, 0], 0*T[:, 0]], 1); q = np.arange(m)*.9+ph; cu_ = bpy.data.curves.new('cord', 'CURVE'); cu_.dimensions = '3D'; cu_.bevel_depth = .034; sp = cu_.splines.new('POLY'); sp.points.add(m-1); sp.points.foreach_set('co', np.column_stack([P+nn*.03*np.cos(q)[:, None]+np.array((0, 0, 1))*.03*np.sin(q)[:, None], np.ones(m)]).ravel()); sp.use_cyclic_u = True; cu_.materials.append(gd); s.collection.objects.link(bpy.data.objects.new('cord', cu_))
    rg = default_rng(2)
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        mb = MB(); o = np.array((x*HS*1.02, y*HS*1.02, .10)); d = np.array((x, y, 0))/math.sqrt(2)
        for i in range(110):
            a = rg.uniform(0, 6.28); sp_ = rg.random()**.5*.13; q = np.array((-d[1], d[0], 0))*math.cos(a)*sp_+np.array((0, 0, 1))*math.sin(a)*sp_*.6; p0 = o+d*.10+q*.35; p1 = o+d*.34+q-np.array((0, 0, .02)); p2 = o+d*rg.uniform(.55, .66)+q*1.25-np.array((0, 0, .08)); w = np.array((-d[1], d[0], 0))*.006
            mb.poly([tuple(p0-w), tuple(p0+w), tuple(p1+w), tuple(p1-w)]); mb.poly([tuple(p1-w), tuple(p1+w), tuple(p2+w), tuple(p2-w)])
        mb.obj('tas', [gd])
    # table
    wd = material('table', lambda t: dict(color=t.mix(t.noise(t.mapping(t.pos(), (.5, 6, 1)), 1.6, 6, .62), (.05, .022, .012), (.15, .07, .032)), rough=.33, spec=.5, bump=t.bump(t.noise(t.mapping(t.pos(), (.5, 9, 1)), 3, 5), .2, .02), flat=(.09, .04, .02)), fog=False); mesh_obj('table', [(-14, -14, .02), (14, -14, .02), (14, 14, .02), (-14, 14, .02)], [(0, 1, 2, 3)], [wd])
    fm = material('flame', lambda t: t.n('ShaderNodeEmission', (1, .52, .16), 26), fog=False); wx = material('wax', lambda t: dict(color=(.86, .72, .50), rough=.5, emit=(1, .45, .15), strength=.25, flat=(.8, .6, .4)), fog=False); FL = []
    for x, y, h in ((-3.1, 4.2, 1.5), (-2.2, 5.6, 2.1), (1.4, 6.4, 1.7), (3.3, 5.0, 2.3), (.2, 8.2, 2.4), (-4.4, 7.4, 1.9)):
        lathe_ = [(.0, h), (.16, h), (.17, h-.05), (.17, 0)]; V = [(r*math.cos(2*math.pi*i/20)+x, r*math.sin(2*math.pi*i/20)+y, z) for r, z in lathe_ for i in range(20)]; mesh_obj('candle', V, np.array([(k*20+i, k*20+(i+1) % 20, (k+1)*20+(i+1) % 20, (k+1)*20+i) for k in range(3) for i in range(20)]), [wx], smooth=True)
        o = mesh_obj('fl', [(x+.075*math.sin(math.pi*q)**.8*(1-.45*q)*math.cos(a), y+.075*math.sin(math.pi*q)**.8*(1-.45*q)*math.sin(a), h+.05+.40*q) for q in np.linspace(0, 1, 10) for a in np.linspace(0, 6.283, 10, False)], np.array([(k*10+i, k*10+(i+1) % 10, (k+1)*10+(i+1) % 10, (k+1)*10+i) for k in range(9) for i in range(10)]), [fm], smooth=True); FL.append(o)
    sky(); set_sky(strength=0, gi=1, gimix=1, gicol=(.020, .018, .026)); L1 = light('SPOT', (-3.4, 3.2, 4.6), 1700, (1, .60, .28), .35, (0, 0, .8), 60); L2 = light('AREA', (3.6, -2.4, 3.0), 90, (.50, .66, 1), 1.6, (0, 0, .7)); L3 = light('AREA', (2.0, 4.6, 2.6), 240, (1, .55, .25), 1.2, (0, 0, .8)); c = camera(50); top = .85+.10
    def up(f):
        k = f/100; q = clamp01((f-2)/30); z = lerp(1.9, 0, q*q) if f < 32 else .055*abs(math.sin((f-32)/9*math.pi))*math.exp(-(f-32)/6); pr = ss((f-27)/9)*(1+.18*math.exp(-max(0, f-36)/5)*math.cos((f-36)*.8)) if f > 27 else 0
        K.location = (0, 0, top+z-.075*pr); K.rotation_euler = (math.radians(lerp(16, 0, q)), math.radians(lerp(-13, 1.0, q)), KA+math.radians(lerp(-9, 0, ss(q)))); cu.data.vertices.foreach_set('co', np.stack([X, Y, base+fold-dent*.135*pr*(base > .3)], -1).astype('f4').ravel()); cu.data.update()
        fl = 1+.07*math.sin(f*.9)+.05*math.sin(f*2.1+1); dim = 1-.90*ss((f-62)/32); L1.data.energy = 1700*fl*dim; L3.data.energy = 240*fl*dim; L2.data.energy = 90*(1-.45*ss((f-62)/32)); fm.node_tree.nodes['Emission'].inputs[1].default_value = 26*dim*fl
        for i, o in enumerate(FL): o.scale = (1, 1, 1+.02*math.sin(f*.8+i))
        look(c, path([(0, (1.5, -5.3, 5.6)), (100, (.55, -4.7, 5.1))], f), path([(0, (.02, .62, 1.0)), (100, (0, .42, .80))], f), lens=lerp(44, 48, k), focus=lerp(7.0, 6.35, k), fstop=.34)
    return up
SHOTS = dict(s11a=(s11a, 126), s11b=(s11b, 102))
