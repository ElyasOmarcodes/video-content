"""s10: Hall of the Two Sisters. Muqarnas dome built on an eightfold (Ammann-Beenker) tiling; every tile is one stalactite cell."""
from common import *
from numpy.random import default_rng
TEX = os.path.join(DATA, 'tex')
R0 = 4.0
def tiling(N=9):
    """8-fold rhomb tiling by de Bruijn grid. returns list of 4-corner arrays (unit edge)"""
    e = np.array([(math.cos(k*math.pi/4), math.sin(k*math.pi/4)) for k in range(4)]); g = np.array([.5]*4); T = []
    for a in range(4):
        for b in range(a+1, 4):
            D = e[a, 0]*e[b, 1]-e[a, 1]*e[b, 0]
            for i in range(-N, N+1):
                for j in range(-N, N+1):
                    ra, rb = i+g[a], j+g[b]; x = (ra*e[b, 1]-rb*e[a, 1])/D; y = (rb*e[a, 0]-ra*e[b, 0])/D
                    K = np.array([math.floor(e[k, 0]*x+e[k, 1]*y-g[k])+1 for k in range(4)]); K[a] = i; K[b] = j
                    c = [K.copy() for _ in range(4)]; c[1][a] += 1; c[2][a] += 1; c[2][b] += 1; c[3][b] += 1
                    T.append(np.array([k@e for k in c]))
    return T
def profile(r):
    """height above springing for radius r (m): tall pointed bell of the real vault"""
    q = np.clip(r/R0, 0, 1); return 3.65*(1-q**1.75)**.9
def dome(cell=.262, nq=5):
    T = tiling(12); V = []; F = []; A = {k: [] for k in ('e', 'tone', 'rad', 'hh')}; base = 0; rg = default_rng(3); cnt = 0; ctr = np.mean([t.mean(0) for t in T], 0)*0
    # symmetric centre of the generalised grid with offsets 1/2 is the origin
    q = np.linspace(0, 1, nq); P = lambda x: np.sqrt(np.clip(1-(1-x)**2, 0, 1))
    apo = R0*math.cos(math.pi/8)
    for t in T:
        p = t*cell; c = p.mean(0); r = np.hypot(*c); oc = max(c[0]*math.cos(k*math.pi/4)+c[1]*math.sin(k*math.pi/4) for k in range(8))
        if oc > apo+.05: continue
        k = int(np.argmax(np.hypot(p[:, 0], p[:, 1]))); a, b, cc, d = p[k], p[(k+1) % 4], p[(k+2) % 4], p[(k+3) % 4]
        if (b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]) < 0: b, d = d, b
        # tiers: quantised profile makes the storeys of the vault
        z0 = profile(np.hypot(*a)*.55+np.hypot(*cc)*.45); st = .145; z0 = round(z0/st)*st+(.03 if int(k) % 2 else 0); hc = .30
        U, W = np.meshgrid(q, q); xy = a[None, None]+(b-a)[None, None]*U[..., None]+(d-a)[None, None]*W[..., None]; h = hc*np.minimum(P(U*.98+.0), P(W*.98)); Z = z0+h
        n = nq*nq; idx = np.arange(n).reshape(nq, nq)+base; V.append(np.column_stack([xy.reshape(-1, 2), Z.ravel()])); F.append(np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)); base += n
        ed = np.minimum(np.minimum(U, 1-U), np.minimum(W, 1-W)); tone = (math.sin(round(r/cell*12)*78.233+round(oc/cell*12)*12.9898)*43758.5453) % 1; A['e'].append(ed.ravel()); A['tone'].append(np.full(n, tone)); A['rad'].append(np.hypot(xy[..., 0], xy[..., 1]).ravel()); A['hh'].append((h/hc).ravel()); cnt += 2
        # skirts: outer walls drop below, inner fronts close the arch down to the next tier
        for E0, E1, zz, hh in ((a, b, Z[0, :], h[0]), (d, a, Z[::-1, 0], h[::-1, 0]), (b, cc, Z[:, -1], h[:, -1]), (cc, d, Z[-1, ::-1], h[-1, ::-1])):
            s = q[:, None]; l = E0[None]+(E1-E0)[None]*s; lo = np.full(nq, z0-.07) if zz is Z[0, :] or hh.max() < .01 else np.full(nq, z0+hc+.02)
            i0 = base; V.append(np.column_stack([l, zz])); V.append(np.column_stack([l, lo])); base += 2*nq
            F.append(np.array([(i0+i, i0+i+1, i0+nq+i+1, i0+nq+i) for i in range(nq-1)])); 
            for kk, v in (('e', np.zeros(2*nq)), ('tone', np.full(2*nq, tone)), ('rad', np.hypot(l[:, 0], l[:, 1]).repeat(2)), ('hh', np.r_[hh/hc, np.full(nq, 1.4)])): A[kk].append(v)
            cnt += 1 if hh.max() > .01 else 0
    return np.vstack(V), np.vstack(F), {k: np.concatenate(v) for k, v in A.items()}, cnt
def s10():
    s = bpy.context.scene; s.world.light_settings.distance = 1.1; V, F, A, cnt = dome(); print('PIECES', cnt)
    def m(t):
        e, tone, hh, rad = t.attr('e'), t.attr('tone'), t.attr('hh'), t.attr('rad'); n = t.noise(t.pos(), 9, 5, .6); n2 = t.noise(t.pos(), 60, 3, .6)
        iv = t.mix(n, (.88, .77, .60), (.74, .60, .43)); deep = t.maprange(hh, .30, .86, 1, 0, True)
        bl = t.mix(t.math('GREATER_THAN', tone, .62), (.025, .085, .30), (.36, .045, .025)); bl = t.mix(t.math('GREATER_THAN', tone, .86), bl, (.02, .20, .16)); c = t.mix(t.math('MULTIPLY', deep, t.maprange(n, .2, .6, .6, .95)), iv, bl)
        lin = t.maprange(e, .02, .07, 1, 0); gold = t.math('MULTIPLY', t.math('MULTIPLY', lin, t.maprange(hh, 1.05, .98)), .9); c = t.mix(gold, c, (.92, .56, .16))
        fr = t.n('ShaderNodeValue'); fr.name = 'wave'; w = t.math('ABSOLUTE', t.math('SUBTRACT', rad, fr.outputs[0])); wv = t.maprange(w, 0, .5, 1, 0, True)
        em = t.math('MULTIPLY', gold, t.math('MULTIPLY', wv, 3.0))
        return dict(color=c, rough=t.maprange(gold, 0, 1, .75, .3), metal=t.math('MULTIPLY', gold, .55), emit=(1, .70, .30), strength=em, bump=t.bump(n2, .25, .006), flat=(.80, .66, .47))
    mt = material('muq', m, fog=False); D = mesh_obj('muq', V, F, [mt], attrs={k: ('POINT', 'FLOAT', v) for k, v in A.items()})
    # plaster shell behind the cells closes the gaps along the rim
    rr = np.r_[np.linspace(0, 1.0, 16), 1.045, 1.05]*R0; th = np.arange(8)*math.pi/4+math.pi/8; VV = []
    for i_, q_ in enumerate(rr): VV += [(q_*math.cos(a), q_*math.sin(a), float(profile(max(0, q_-.55)))+.46 if i_ < 16 else (.5 if i_ == 16 else -.02)) for a in th]
    mesh_obj('shell', VV, np.array([(i*8+k, i*8+(k+1) % 8, i*8+8+(k+1) % 8, i*8+8+k) for i in range(len(rr)-1) for k in range(8)]), [material('shell', lambda t: dict(color=t.mix(t.noise(t.pos(), 6, 5), (.20, .085, .035), (.32, .16, .07)), rough=.8, flat=(.25, .12, .05)), fog=False)])
    # stars: tiny lamps on cell tips, lit before the daylight comes in
    rs = default_rng(9); pk = np.where((A['hh'] < .02) & (A['rad'] < 3.7))[0]; pk = pk[rs.permutation(len(pk))[:520]]; sp = V[pk]*(.985, .985, 1)-(0, 0, .035); K = rs.random((len(pk), 3))
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); me = bpy.data.meshes.new('st'); bm.to_mesh(me); bm.free(); me.materials.append(material('star', lambda t: t.n('ShaderNodeEmission', (.95, .92, 1), 14), fog=False)); stc = hidden_collection('st'); o_ = bpy.data.objects.new('st', me); stc.objects.link(o_); ST = scatter('stars', sp, np.ones(len(pk)), np.zeros(len(pk)), np.zeros(len(pk), int), stc)
    # drum: octagon with paired windows, frieze, squinch stars
    CR = (.80, .655, .465); mb = MB(); Rv = R0; H = 1.75; pts = [(Rv*math.cos(math.pi/8+k*math.pi/4), Rv*math.sin(math.pi/8+k*math.pi/4)) for k in range(8)]
    def stucco(tex, sc, alpha=None):
        def b(t):
            uv = t.n('ShaderNodeUVMap').outputs[0]; h = image_tex(t, os.path.join(TEX, tex+'.jpg'), t.mapping(uv, (sc[0], sc[1], 1)), colorspace='Non-Color', proj='FLAT'); c = t.mix(t.maprange(h, .1, .75), (.09, .085, .14) if tex == 'frieze_h' else (.42, .24, .13), (.86, .72, .52)); return dict(color=c, rough=.8, bump=t.bump(h, .8, .03), flat=CR)
        return b
    ml = [material('d_ar', stucco('arab_h', (1/.9, 1/.9)), fog=False), material('d_fr', stucco('frieze_h', (1/1.53, 1/.40)), fog=False), None]
    def wg(t): v = t.n('ShaderNodeValue'); v.name = 'g'; v.outputs[0].default_value = 5; return t.n('ShaderNodeEmission', (1, .86, .62), v)
    gl = material('glass', wg, fog=False); ml[2] = gl
    import mapbox_earcut as earcut
    for k in range(8):
        a, b = pts[k], pts[(k+1) % 8]; L = math.dist(a, b); d = ((b[0]-a[0])/L, (b[1]-a[1])/L); nx, ny = -d[1], d[0]; W = lambda u, z, o=0: (a[0]+d[0]*u+nx*o, a[1]+d[1]*u+ny*o, z)
        rings = [[(0, -H+.45), (L, -H+.45), (L, .03), (0, .03)]]; arcs = []
        for c in (L*.30, L*.70):
            w, zs, hh = .74, -H+1.05, .42; o = [(c-w/2, -H+.62)]+[(c-w/2*math.cos(th)*(1-.05*abs(math.sin(th*7))), zs+hh*math.sin(th)**.85*(1-.05*abs(math.sin(th*7)))) for th in np.linspace(0, math.pi, 25)]+[(c+w/2, -H+.62)]; arcs.append(o); rings.append(o)
        v = np.array([p for r in rings for p in r], 'f4'); e = np.cumsum([len(r) for r in rings]).astype('u4')
        for t in earcut.triangulate_float32(v, e).reshape(-1, 3): q = [v[i] for i in t]; mb.poly([W(*map(float, p)) for p in q], [(float(p[0]), float(p[1])) for p in q], 0)
        for o in arcs:
            for i in range(len(o)): p0, p1 = o[i], o[(i+1) % len(o)]; mb.poly([W(*p0), W(*p1), W(*p1, -.45), W(*p0, -.45)], [(i*.08, 0), (i*.08+.08, 0), (i*.08+.08, .45), (i*.08, .45)], 0)
            cx = sum(p[0] for p in o)/len(o); mb.poly([W(p[0], p[1], -.45) for p in o], None, 2)
        mb.poly([W(0, -H, .03), W(L, -H, .03), W(L, -H+.45, .03), W(0, -H+.45, .03)], [(0, 0), (L, 0), (L, .40), (0, .40)], 1); mb.poly([W(-.2, -H, .16), W(L+.2, -H, .16), W(L+.2, -H, -.3), W(-.2, -H, -.3)], None, 0); mb.poly([W(0, -H+.45, .10), W(L, -H+.45, .10), W(L, -H+.45, 0), W(0, -H+.45, 0)], None, 0); mb.poly([W(-.1, -H, .16), W(L+.1, -H, .16), W(L+.1, -H+.05, .16), W(-.1, -H+.05, .16)], None, 0)
    # square hall below with corner squinches
    q = 3.75; zz = -H; zb = -7.2
    for k in range(4):
        a = math.pi/2*k; r = lambda x, y, z: (x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a), z); mb.poly([r(q, -q, zb), r(q, q, zb), r(q, q, zz), r(q, -q, zz)], [(0, 0), (2*q, 0), (2*q, zz-zb), (0, zz-zb)], 0)
        c = (q, q); aa = (q, pts[0][1] if pts[0][1] < q else 1.53); bb = (1.53, q)
        for j in range(4):   # stepped corner
            f0, f1 = j/4, (j+1)/4; z0 = zz-.9*(1-f0)**1.4; z1 = zz-.9*(1-f1)**1.4; P0 = lambda f: ((c[0]+(aa[0]-c[0])*f, c[1]+(aa[1]-c[1])*f), (c[0]+(bb[0]-c[0])*f, c[1]+(bb[1]-c[1])*f)); (u0, v0), (u1, v1) = P0(f0), P0(f1)
            mb.poly([r(*u1, z0), r(*v1, z0), r(*v0, z0), r(*u0, z0)] if j else [r(*u1, z0), r(*v1, z0), r(*c, z0)], None, 0); w = math.dist(u1, v1); mb.poly([r(*u1, z0), r(*v1, z0), r(*v1, z1), r(*u1, z1)], [(0, 0), (w, 0), (w, z1-z0), (0, z1-z0)], 0)
    mb.obj('drum', ml)
    sky(); set_sky(sun_elev=20, strength=.0, night=0, gi=1, gimix=1, gicol=(.10, .085, .075)); WL = []
    for k in range(16):
        a = math.pi/8*k+math.pi/16; WL.append(light('SPOT', (3.35*math.cos(a), 3.35*math.sin(a), -1.05), 60, (1, .80, .54), .25, (-.8*math.cos(a), -.8*math.sin(a), 2.9), 95))
    key = light('SPOT', (2.6, -1.6, -5.5), 900, (1, .78, .52), .35, (-.5, .3, 2.2), 70); fill = light('AREA', (0, 0, -6.6), 110, (.75, .82, 1), 5, (0, 0, 2)); c = camera(24)
    def up(f):
        k = f/193; on = ss((f-6)/62); a = math.radians(-24+62*k); off = lerp(2.5, .9, ss(k))
        look(c, (off*math.cos(a-1.2), off*math.sin(a-1.2), lerp(-6.6, -3.9, ss(k)*.45+k*.55)), (.0, .0, 2.4), lens=lerp(25, 27, k)); c.rotation_euler.rotate_axis('Z', a+.3)
        for i, l in enumerate(WL): l.data.energy = 74*on*(1+.10*math.sin(f*.05+i))
        ka = math.radians(-31+f*.55); key.location = (3.0*math.cos(ka), 3.0*math.sin(ka), -5.5); key.rotation_euler = (Vector((-.9*math.cos(ka), -.9*math.sin(ka), 2.4))-key.location).to_track_quat('-Z', 'Y').to_euler(); key.data.energy = 1900*on+10; fill.data.energy = lerp(16, 42, on); gl.node_tree.nodes['g'].outputs[0].default_value = lerp(.12, 6.5, on)
        set_sky(gicol=lerp((.012, .016, .035), (.085, .066, .052), on)); N = mt.node_tree.nodes; N['wave'].outputs[0].default_value = lerp(-.6, 6.5, clamp01((f-70)/70)) if f < 150 else lerp(-.6, 6.5, clamp01((f-150)/55)); tw = .35+.65*np.sin(f*.11*(1+K[:, 0])+K[:, 1]*6.28)**2; ST.data.attributes['sc'].data.foreach_set('value', ((.004+.013*K[:, 2]**3)*tw*lerp(1, .22, on)).astype('f4')); ST.data.update()
    return up
SHOTS = dict(s10=(s10, 193))
