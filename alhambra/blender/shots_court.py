"""Court of the Lions: 124 slender columns, two pavilions, twelve marble lions. s08, s09"""
from common import *
from numpy.random import default_rng
import mapbox_earcut as earcut
from shapely.geometry import Polygon
TEX = os.path.join(DATA, 'tex')
LX, LY = 14.0, 7.9           # half size of the open court
PAV = 4.6                    # pavilion depth into the court
ZC, ZT = 3.02, 6.35          # impost top, frieze bottom
M = {}
def tx(n): return os.path.join(TEX, n+'.jpg')
def mats():
    if M: return M
    def marble(t):
        p = t.pos(); n = t.noise(p, 2.1, 7, .62, 1.2); n2 = t.noise(p, 11, 5, .65)
        c = t.mix(t.maprange(n, .46, .56), (.80, .745, .655), (.70, .635, .55)); c = t.mix(t.maprange(n2, .55, .8, 0, .5), c, (.52, .43, .33))
        return dict(color=c, rough=.42, spec=.4, bump=t.bump(n2, .15, .01), flat=(.76, .70, .61))
    M['marble'] = material('marble', marble, fog=False)
    def floor(t):
        p = t.pos(); s = t.n('ShaderNodeSeparateXYZ', p); a = t.math('FRACT', t.math('MULTIPLY', s.outputs[0], 1/.9)); b = t.math('FRACT', t.math('ADD', t.math('MULTIPLY', s.outputs[1], 1/.6), .5))
        j = t.math('MAXIMUM', t.math('LESS_THAN', a, .016), t.math('LESS_THAN', b, .022)); wn = t.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); t.set(wn.inputs['Vector'], t.n('ShaderNodeCombineXYZ', t.math('FLOOR', t.math('MULTIPLY', s.outputs[0], 1/.9)), t.math('FLOOR', t.math('ADD', t.math('MULTIPLY', s.outputs[1], 1/.6), .5)), 0))
        n = t.noise(p, 1.4, 6, .62, 1.0); c = t.mix(wn.outputs[0], (.78, .725, .635), (.68, .62, .53)); c = t.mix(t.maprange(n, .45, .7, 0, .6), c, (.60, .52, .42)); c = t.mix(j, c, (.27, .21, .16))
        return dict(color=c, rough=t.maprange(n, .3, .7, .16, .42), spec=.5, flat=(.72, .66, .57))
    M['floor'] = material('floor', floor, fog=False)
    def stucco(tex, sc, col, dark, alpha=None, strength=.9, dist=.03, paint=None):
        def b(t):
            uv = t.n('ShaderNodeUVMap').outputs[0]; h = image_tex(t, tx(tex), t.mapping(uv, (sc[0], sc[1], 1)), colorspace='Non-Color', proj='FLAT')
            n = t.noise(t.pos(), 1.7, 5, .6); c = t.mix(t.maprange(h, .1, .75), dark, col); c = t.mix(t.maprange(n, .5, .8, 0, .45), c, (.52, .36, .21))
            r = dict(color=c, rough=.85, bump=t.bump(h, strength, dist), flat=tuple(.75*x for x in col))
            if alpha:
                a = image_tex(t, tx(alpha), t.mapping(uv, (sc[0], sc[1], 1)), colorspace='Non-Color', proj='FLAT'); r['alpha'] = a
            return r
        return b
    CR, DK = (.80, .655, .465), (.40, .235, .125)
    M['sebka'] = material('sebka', stucco('sebka_h', (1/1.5, 1/2.0), CR, (.60, .41, .24), 'sebka_a'), fog=False)
    M['arab'] = material('arab', stucco('arab_h', (1/.8, 1/.8), CR, (.36, .19, .10)), fog=False)
    M['frieze'] = material('frieze', stucco('frieze_h', (1/1.72, 1/.43), (.84, .70, .48), (.10, .12, .20)), fog=False)
    M['basin'] = material('basin', stucco('basin_h', (1/1.72, 1/.43), (.80, .745, .655), (.27, .185, .12), strength=.7, dist=.012), fog=False)
    def zel(t):
        uv = t.n('ShaderNodeUVMap').outputs[0]; q = t.mapping(uv, (1/.62, 1/.62, 1)); c = image_tex(t, tx('zellij'), q, proj='FLAT'); h = image_tex(t, tx('zellij_h'), q, colorspace='Non-Color', proj='FLAT')
        return dict(color=c, rough=.18, spec=.55, bump=t.bump(h, .35, .008), flat=(.22, .22, .20))
    M['zellij'] = material('zellij', zel, fog=False)
    M['plaster'] = material('plaster', lambda t: dict(color=t.mix(t.noise(t.pos(), .8, 6, .6), (.78, .62, .44), (.66, .49, .33)), rough=.9, flat=(.7, .55, .38)), fog=False)
    M['wood'] = material('wood', lambda t: dict(color=t.mix(t.noise(t.mapping(t.pos(), (3, 3, 14)), 2, 5, .6), (.16, .075, .032), (.30, .15, .065)), rough=.6, bump=t.bump(t.noise(t.pos(), 18, 4), .4, .02), flat=(.2, .1, .045)), fog=False)
    def tile(t):
        uv = t.n('ShaderNodeUVMap').outputs[0]; s = t.n('ShaderNodeSeparateXYZ', uv); u, v = s.outputs[0], s.outputs[1]; w = t.math('ABSOLUTE', t.math('SINE', t.math('MULTIPLY', u, math.pi/.20))); row = t.math('FRACT', t.math('MULTIPLY', v, 1/.34))
        wn = t.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); t.set(wn.inputs['Vector'], t.n('ShaderNodeCombineXYZ', t.math('FLOOR', t.math('MULTIPLY', u, 1/.20)), t.math('FLOOR', t.math('MULTIPLY', v, 1/.34)), 0))
        c = t.mix(wn.outputs[0], (.40, .17, .085), (.62, .33, .19)); c = t.mix(t.maprange(w, 0, .5, .8, 0), c, (.08, .035, .02)); c = t.mix(t.maprange(row, .0, .10, .7, 0), c, (.10, .045, .025))
        return dict(color=c, rough=.85, bump=t.bump(t.math('ADD', w, t.math('MULTIPLY', row, .5)), 1, .06), flat=(.45, .22, .12))
    M['tile'] = material('tile', tile, fog=False)
    def lionm(t):
        p = t.n('ShaderNodeTexCoord').outputs['Object']; n = t.noise(p, 3.2, 7, .65, .8); n2 = t.noise(p, 22, 5, .7); g = t.n('ShaderNodeNewGeometry')
        cav = t.maprange(g.outputs['Pointiness'], .44, .505, 1, 0)
        c = t.mix(t.maprange(n, .42, .62), (.80, .745, .65), (.69, .61, .51)); c = t.mix(t.maprange(n2, .52, .78, 0, .55), c, (.50, .40, .30)); c = t.mix(t.math('MULTIPLY', cav, .75), c, (.22, .145, .09))
        nz = t.n('ShaderNodeSeparateXYZ', g.outputs['Normal']).outputs[2]; c = t.mix(t.maprange(nz, -.2, -.9, 0, .5), c, (.33, .25, .18))
        return dict(color=c, rough=.55, spec=.35, bump=t.bump(t.math('ADD', n2, t.math('MULTIPLY', n, .5)), .35, .008), flat=(.72, .65, .55))
    M['lion'] = material('lion', lionm, fog=False)
    M['bronze'] = material('bronze', lambda t: dict(color=(.20, .13, .06), rough=.4, metal=.8), fog=False)
    def water(t):
        p = t.pos(); tv = t.n('ShaderNodeValue'); tv.name = 'time'; q = t.n('ShaderNodeVectorMath', p, t.n('ShaderNodeCombineXYZ', tv, tv, 0), operation='ADD').outputs[0]
        n = t.noise(q, 9, 3, .55); return dict(color=(.05, .125, .125), rough=.04, spec=.7, bump=t.bump(n, .25, .03), flat=(.1, .18, .18))
    M['water'] = material('cwater', water, fog=False)
    def jet(t):
        lw = t.n('ShaderNodeLayerWeight', .45).outputs[1]; g = t.n('ShaderNodeBsdfGlossy', (.95, .98, 1), .08); d = t.n('ShaderNodeBsdfTranslucent', (.80, .90, .95)); d2 = t.n('ShaderNodeBsdfDiffuse', (.80, .88, .92)); tr = t.n('ShaderNodeBsdfTransparent')
        a = t.n('ShaderNodeMixShader', .5, d, d2); b = t.n('ShaderNodeMixShader', .35, a, g); return t.n('ShaderNodeMixShader', t.maprange(lw, .0, .7, .35, .95), tr, b)
    M['jet'] = material('jet', jet, fog=False)
    M['dark'] = material('dark', lambda t: dict(color=(.03, .02, .015), rough=1), fog=False)
    M['leafp'] = material('leafp', lambda t: dict(color=t.mix(t.n('ShaderNodeObjectInfo').outputs['Random'], (.05, .10, .02), (.12, .17, .04)), rough=.7, flat=(.08, .12, .03)), fog=False)
    return M

def lathe(prof, n=28):
    V = []; F = []
    for r, z in prof: V += [(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), z) for i in range(n)]
    for k in range(len(prof)-1): F += [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for i in range(n)]
    return V, F
def column_mesh():
    """base, shaft with ring astragals, cylindrical+cubic capital, impost"""
    m = mats(); r = .083
    prof = [(.15, 0), (.15, .05), (.135, .06), (.15, .09), (.145, .12), (.115, .135), (.12, .155), (.10, .175), (r, .19), (r*.98, 1.62)]
    z = 1.63
    for i in range(6): prof += [(r*.98, z), (r*1.24, z+.008), (r*1.24, z+.024), (r*.98, z+.032)]; z += .048
    prof += [(r, z), (r*1.02, z+.02), (.115, z+.05), (.12, z+.16), (.105, z+.19)]
    V, F = lathe(prof, 32); mb = MB(); mb.v = [tuple(v) for v in V]; mb.f = [tuple(f) for f in F]; mb.uv = [(0, 0)]*(4*len(F)); mb.m = [0]*len(F); mb.r = [0.]*len(F)
    zc = z+.17
    # flared cubic capital
    def frust(a, b, z0, z1, mt=0):
        q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for i in range(4):
            p0, p1 = q[i], q[(i+1) % 4]; mb.poly([(p0[0]*a, p0[1]*a, z0), (p1[0]*a, p1[1]*a, z0), (p1[0]*b, p1[1]*b, z1), (p0[0]*b, p0[1]*b, z1)], [(0, 0), (.4, 0), (.4, .4), (0, .4)], mt)
    frust(.105, .172, zc, zc+.13, 1); frust(.172, .178, zc+.13, zc+.27, 1); frust(.19, .19, zc+.27, zc+.31, 0); frust(.165, .165, zc+.31, ZC-.07, 1); frust(.20, .20, ZC-.07, ZC, 0)
    mb.poly([(-.2, -.2, ZC), (.2, -.2, ZC), (.2, .2, ZC), (-.2, .2, ZC)], None, 0)
    ob = mb.obj('col', [m['marble'], m['arab']]); bpy.context.scene.collection.objects.unlink(ob)
    me = ob.data; sm = np.zeros(len(me.polygons), bool); sm[:len(F)] = True; me.polygons.foreach_set('use_smooth', sm); return me

def arch_curve(w, zs, h, kind='lobed', n=44):
    """opening outline from left foot up over to right foot, coordinates (u, z); scalloped mocarabe edge"""
    pts = []; a = w/2
    for i in range(n+1):
        th = math.pi*(1-i/n); u = a*math.cos(th); z = zs+h*math.sin(th)**.86
        k = 1-.055*abs(math.sin(th*(9 if w > 1.8 else 7))) if kind == 'lobed' else 1
        pts.append((u*k, zs+(z-zs)*k))
    return pts
def arcade(mb, p0, p1, nrm, supports, thick=.30, zt=ZT, big=None):
    """wall panel standing on columns between p0 and p1 with arched openings; supports: distances along the line"""
    L = math.dist(p0, p1); d = ((p1[0]-p0[0])/L, (p1[1]-p0[1])/L); nx, ny = nrm
    W = lambda u, z, o: (p0[0]+d[0]*u+nx*o, p0[1]+d[1]*u+ny*o, z)
    for i, (a, b) in enumerate(zip(supports, supports[1:])):
        w = b-a-.36; c = (a+b)/2; h = min(1.05*w, 2.45) if w > 1.6 else 1.02*w; zs = ZC+(.55 if w < 1.5 else .62)
        o = arch_curve(w, zs, h); hole = [(c-w/2, ZC)]+[(c+u, z) for u, z in o]+[(c+w/2, ZC)]
        out = [(a, ZC), (c-w/2, ZC)]+[(c+u, z) for u, z in o]+[(c+w/2, ZC), (b, ZC), (b, zt), (a, zt)]
        v = np.array(out, 'f4'); idx = earcut.triangulate_float32(v, np.array([len(v)], 'u4')).reshape(-1, 3)
        for side, off in ((1, thick/2), (-1, -thick/2)):
            for t in idx:
                q = [out[k] for k in t]; ar = (q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[2][0]-q[0][0])*(q[1][1]-q[0][1])
                # orientation: front face towards nrm
                front = (d[1]*nx-d[0]*ny) > 0; ccw = ar > 0
                if (ccw == front) != (side > 0): q = q[::-1]
                mb.poly([W(u, z, off) for u, z in q], [(u, z) for u, z in q], 0)
        s = 0
        for k in range(len(hole)-1):   # soffit
            (u0, z0), (u1, z1) = hole[k], hole[k+1]; l = math.hypot(u1-u0, z1-z0); mb.poly([W(u0, z0, thick/2), W(u1, z1, thick/2), W(u1, z1, -thick/2), W(u0, z0, -thick/2)], [(s, 0), (s+l, 0), (s+l, thick), (s, thick)], 1); s += l
        # archivolt moulding
        for e0, e1, m_, of in ((0, .10, 1, .035),):
            sc = lambda u, z, e: (c+(u-c)*(1+2*e/w), zs+(z-zs)*(1+e/h) if z > zs else z)
            for k in range(1, len(hole)-2):
                a0, a1 = hole[k], hole[k+1]; b0, b1 = sc(*a0, e1), sc(*a1, e1)
                for sg in (1, -1): mb.poly([W(*a0, sg*(thick/2+of)), W(*a1, sg*(thick/2+of)), W(*b1, sg*(thick/2+of)), W(*b0, sg*(thick/2+of))], [(k*.1, 0), (k*.1+.1, 0), (k*.1+.1, .1), (k*.1, .1)], 1)
def strip(mb, p0, p1, nrm, z0, z1, off, mat, both=True, cap=True):
    L = math.dist(p0, p1); d = ((p1[0]-p0[0])/L, (p1[1]-p0[1])/L); W = lambda u, z, o: (p0[0]+d[0]*u+nrm[0]*o, p0[1]+d[1]*u+nrm[1]*o, z)
    for s in ((1, -1) if both else (1,)):
        q = [W(0, z0, s*off), W(L, z0, s*off), W(L, z1, s*off), W(0, z1, s*off)]; uv = [(0, z0-z0), (L, 0), (L, z1-z0), (0, z1-z0)]
        front = (d[1]*nrm[0]-d[0]*nrm[1])*s > 0
        if not front: q = q[::-1]; uv = uv[::-1]
        mb.poly(q, uv, mat)
    if cap:
        for z in (z0, z1): mb.poly([W(0, z, off), W(L, z, off), W(L, z, -off), W(0, z, -off)], None, mat)
def quad(mb, a, b, c, d, mat, su=1, sv=1):
    U = math.dist(a, b); V = math.dist(b, c); mb.poly([a, b, c, d], [(0, 0), (U*su, 0), (U*su, V*sv), (0, V*sv)], mat)

def build(lions=True):
    m = mats(); ml = [m['sebka'], m['arab'], m['frieze'], m['wood'], m['tile'], m['plaster'], m['zellij'], m['marble'], m['dark'], m['floor'], m['water']]; mb = MB(); cols = []
    # supports along the long sides (x) and short sides (y); 1 = single, 2 = double column
    half = [0.72, 1.85, 2.98, 4.40, 5.52, 6.65, 8.05, 9.20]; X = sorted([-x for x in half]+half)
    sup = [-LX]+X+[LX]
    G = 2.75     # gallery depth
    for sy in (1, -1):
        p0, p1 = (-LX, sy*LY), (LX, sy*LY); s = [x+LX for x in sup]
        # gap next to pavilions
        s = sorted(set(s+[LX-(LX-PAV*0)+0+.0]))
        s = [0]+[x+LX for x in X if abs(x) < LX-PAV]+[2*LX]
        extra = [LX-PAV-.0, ]
        arcade(mb, p0, p1, (0, -sy), sorted([0, 1.55, 3.05]+[x+LX for x in X]+[2*LX-3.05, 2*LX-1.55, 2*LX]))
    A = sorted([0, 1.55, 3.05]+[x+LX for x in X]+[2*LX-3.05, 2*LX-1.55, 2*LX])
    for sy in (1, -1):
        for i, u in enumerate(A):
            x = u-LX; j = min(i, len(A)-1-i)
            if j == 0: cols += [(x, sy*LY), (x-.0, sy*(LY-.40)), (x+math.copysign(-.40, x), sy*LY)]
            elif j not in (4, 8): cols += [(x-.17, sy*LY), (x+.17, sy*LY)]
            else: cols += [(x, sy*LY)]
    B = [0, 1.75, 3.45, 5.6, 2*LY-5.6, 2*LY-3.45, 2*LY-1.75, 2*LY]
    for sx in (1, -1):
        arcade(mb, (sx*LX, -LY), (sx*LX, LY), (-sx, 0), B)
        for i, u in enumerate(B):
            if i in (0, len(B)-1): continue
            y = u-LY; cols += [(sx*LX, y-.17), (sx*LX, y+.17)] if i in (3, 4) else [(sx*LX, y)]
        # pavilion: three open sides
        w = 2*LY-11.2; y0, y1 = -(LY-5.6), LY-5.6; xi = sx*(LX-PAV)
        arcade(mb, (xi, y0), (xi, y1), (-sx, 0), [0, .62, w-.62, w], zt=ZT+.35)
        for yy, n in ((y0, -1), (y1, 1)): arcade(mb, (min(xi, sx*LX), yy), (max(xi, sx*LX), yy), (0, n), [0, 1.5, 3.1, PAV], zt=ZT+.35)
        for yy in (y0, y1):
            cols += [(xi, yy), (xi, yy-math.copysign(.34, yy)), (xi+sx*.34, yy)]+[(xi, yy-math.copysign(.62+.12, yy))]
            cols += [(xi+sx*(PAV-3.1), yy), (xi+sx*(PAV-1.5), yy)]
    n = len(cols)
    # friezes, eaves, roofs
    def top(p0, p1, nrm, zt, depth):
        strip(mb, p0, p1, nrm, zt, zt+.43, .17, 2); strip(mb, p0, p1, nrm, zt+.43, zt+.52, .22, 1); strip(mb, p0, p1, nrm, zt+.52, zt+1.46, .15, 3)
        L = math.dist(p0, p1); d = ((p1[0]-p0[0])/L, (p1[1]-p0[1])/L); k = int(L/.30); ang = math.atan2(d[1], d[0])
        for i in range(k):   # rafters
            u = (i+.5)*L/k; c = (p0[0]+d[0]*u+nrm[0]*.55, p0[1]+d[1]*u+nrm[1]*.55); mb.box(c, .10, 1.0, zt+.80, zt+.93, ang, 3, bottom=True)
        a = [(p[0]+nrm[0]*1.12, p[1]+nrm[1]*1.12, zt+.95) for p in (p0, p1)]; b = [(p[0]-nrm[0]*depth, p[1]-nrm[1]*depth, zt+.95+.42*(depth+1.12)) for p in (p1, p0)]
        quad(mb, a[0], a[1], b[0], b[1], 4); quad(mb, *[(q[0], q[1], q[2]-.05) for q in (a[1], a[0], b[1], b[0])], 3)
        strip(mb, a[0][:2], a[1][:2], nrm, zt+.86, zt+.97, .03, 3)
    for sy in (1, -1): top((-LX, sy*LY), (LX, sy*LY), (0, -sy), ZT, G+1.2)
    for sx in (1, -1): top((sx*LX, -LY), (sx*LX, LY), (-sx, 0), ZT, G+1.2)
    for sx in (1, -1):
        y0, y1 = -(LY-5.6), LY-5.6; xi = sx*(LX-PAV); zt = ZT+.35
        for p0, p1, nr in (((xi, y0), (xi, y1), (-sx, 0)), ((min(xi, sx*LX), y0), (max(xi, sx*LX), y0), (0, -1)), ((min(xi, sx*LX), y1), (max(xi, sx*LX), y1), (0, 1))):
            strip(mb, p0, p1, nr, zt, zt+.43, .17, 2); strip(mb, p0, p1, nr, zt+.43, zt+.52, .22, 1); strip(mb, p0, p1, nr, zt+.52, zt+1.2, .15, 1)
            L = math.dist(p0, p1); d = ((p1[0]-p0[0])/L, (p1[1]-p0[1])/L); k = int(L/.28); ang = math.atan2(d[1], d[0])
            for i in range(k): u = (i+.5)*L/k; mb.box((p0[0]+d[0]*u+nr[0]*.5, p0[1]+d[1]*u+nr[1]*.5), .09, .95, zt+1.06, zt+1.18, ang, 3, bottom=True)
        e = 1.05; x0, x1 = sorted((xi-sx*e, sx*(LX+.5))); yy0, yy1 = y0-e, y1+e; zz = zt+1.2; ap = ((xi+sx*2.1), 0, zz+2.15); C = [(x0, yy0, zz), (x1, yy0, zz), (x1, yy1, zz), (x0, yy1, zz)]
        for i in range(4):
            a, b = C[i], C[(i+1) % 4]; L = math.dist(a, b); mid = ((a[0]+b[0])/2, (a[1]+b[1])/2, zz); H = math.dist(mid, ap); mb.poly([a, b, ap], [(0, 0), (L, 0), (L/2, H)], 4)
        mb.poly([(c[0], c[1], zz-.04) for c in C[::-1]], None, 3)
    # gallery back walls with zellij dado, doorways
    ox, oy = LX+G, LY+G
    for p0, p1, nr in (((-ox, oy), (ox, oy), (0, -1)), ((-ox, -oy), (ox, -oy), (0, 1)), ((ox, -oy), (ox, oy), (-1, 0)), ((-ox, -oy), (-ox, oy), (1, 0))):
        strip(mb, p0, p1, nr, 0, 1.25, .02, 6, False, False); strip(mb, p0, p1, nr, 1.25, 1.34, .05, 7, False, False); strip(mb, p0, p1, nr, 1.34, 1.77, .02, 2, False, False); strip(mb, p0, p1, nr, 1.77, 3.6, .0, 5, False, False); strip(mb, p0, p1, nr, 3.6, 4.03, .02, 2, False, False); strip(mb, p0, p1, nr, 4.03, 6.9, .0, 1, False, False)
        L = math.dist(p0, p1); d = ((p1[0]-p0[0])/L, (p1[1]-p0[1])/L)
        for u in ((L/2,) if L < 24 else (L/2, L*.2, L*.8)):
            o = [(-1.0, 0)]+arch_curve(2.0, 2.2, 1.15, 'round', 24)+[(1.0, 0)]; W = lambda a, z, of: (p0[0]+d[0]*(u+a)+nr[0]*of, p0[1]+d[1]*(u+a)+nr[1]*of, z); q = [W(a, z, .06) for a, z in o]; mb.poly(q, None, 8)
            for k in range(len(o)-1):
                a0, a1 = o[k], o[k+1]; f = lambda a: (a[0]*1.16, a[1]*1.07 if a[1] > 2.2 else a[1]); mb.poly([W(*a0, .10), W(*a1, .10), W(*f(a1), .10), W(*f(a0), .10)], [(k*.1, 0), (k*.1+.1, 0), (k*.1+.1, .16), (k*.1, .16)], 1)
    quad(mb, (-ox, -oy, 5.9), (-ox, oy, 5.9), (ox, oy, 5.9), (ox, -oy, 5.9), 3) if False else None
    for sy in (1, -1): quad(mb, (-ox, sy*LY, 6.37), (ox, sy*LY, 6.37), (ox, sy*oy, 6.37), (-ox, sy*oy, 6.37), 3)
    for sx in (1, -1): quad(mb, (sx*LX, -oy, 6.37), (sx*ox, -oy, 6.37), (sx*ox, oy, 6.37), (sx*LX, oy, 6.37), 3)
    # floor with the four channels
    cw = .16
    for x0, x1, y0, y1 in ((-ox, -cw, cw, oy), (cw, ox, cw, oy), (-ox, -cw, -oy, -cw), (cw, ox, -oy, -cw)): mb.poly([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 9)
    for a in ((-ox, ox, -cw, cw), (-cw, cw, -oy, oy)):
        mb.poly([(a[0], a[2], -.05), (a[1], a[2], -.05), (a[1], a[3], -.05), (a[0], a[3], -.05)], None, 10)
    for sg in (1, -1):
        for a, b in (((-ox, sg*cw), (-cw, sg*cw)), ((cw, sg*cw), (ox, sg*cw)), ((sg*cw, -oy), (sg*cw, -cw)), ((sg*cw, cw), (sg*cw, oy))): mb.poly([(*a, -.12), (*b, -.12), (*b, 0), (*a, 0)], None, 7)
    ob = mb.obj('court', ml)
    me = column_mesh()
    print('COLUMNS', n)
    for x, y in cols:
        c = bpy.data.objects.new('col', me); c.location = (x, y, 0); bpy.context.scene.collection.objects.link(c)
    R = {}
    if lions: R = fountain()
    return R, cols
RL, SL = 1.34, .70
def fountain():
    m = mats(); rg = default_rng(2)
    d = np.load(f'{DATA}/lion.npz'); lm = mesh_obj('lion', d['v'], d['f'], [m['lion']], smooth=True); bpy.context.scene.collection.objects.unlink(lm); d = np.load(f'{DATA}/lion_pipe.npz'); pm = mesh_obj('pipe', d['v'], d['f'], [m['bronze']], smooth=True); bpy.context.scene.collection.objects.unlink(pm)
    J = []
    for i in range(12):
        a = 2*math.pi*(i+.5)/12
        for me in (lm.data, pm.data): o = bpy.data.objects.new('L', me); o.location = (RL*math.cos(a), RL*math.sin(a), 0); o.rotation_euler[2] = a+rg.normal()*.012; o.scale = (SL, SL*(1+rg.normal()*.02), SL*(1+rg.normal()*.012)); bpy.context.scene.collection.objects.link(o)
        J.append(a)
    # dodecagonal basin
    H0 = .665; prof = [(.45, 0), (.45, H0), (1.02, H0), (1.36, H0+.10), (1.40, H0+.15), (1.40, H0+.40), (1.43, H0+.43), (1.43, H0+.47), (1.31, H0+.47), (1.27, H0+.40), (1.05, H0+.25), (0, H0+.22)]
    n = 12; mb = MB()
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for i in range(n):
            a, b = 2*math.pi*i/n, 2*math.pi*(i+1)/n; q = [(r0*math.cos(a), r0*math.sin(a), z0), (r0*math.cos(b), r0*math.sin(b), z0), (r1*math.cos(b), r1*math.sin(b), z1), (r1*math.cos(a), r1*math.sin(a), z1)]; L = 2*r1*math.sin(math.pi/n)
            fr = r0 == 1.40 and r1 == 1.40; mb.poly(q, [(0, 0), (L, 0), (L, .25), (0, .25)] if not fr else [(i*.86, 0), (i*.86+.86, 0), (i*.86+.86, .43), (i*.86, .43)], 1 if fr else 0)
    b = mb.obj('basin', [m['marble'], m['basin']]); bv = b.modifiers.new('b', 'BEVEL'); bv.width = .012; bv.segments = 2
    w = mesh_obj('bw', [(1.26*math.cos(2*math.pi*i/48), 1.26*math.sin(2*math.pi*i/48), H0+.42) for i in range(48)], [tuple(range(48))], [m['water']])
    # water channel ring around the lions
    N = 96; r0, r1 = 2.18, 2.42; V = []; F = []
    for i in range(N): c, s = math.cos(2*math.pi*i/N), math.sin(2*math.pi*i/N); V += [(r0*c, r0*s, .012), (r1*c, r1*s, .012)]
    for i in range(N): j = (i+1) % N; F.append((2*i, 2*i+1, 2*j+1, 2*j))
    mesh_obj('ring', V, F, [m['water']]); V = []
    for r, z in ((2.12, .0), (2.12, .035), (2.18, .035), (2.18, .005)): V += [(r*math.cos(2*math.pi*i/N), r*math.sin(2*math.pi*i/N), z) for i in range(N)]
    mesh_obj('kerb', V, [(k*N+i, k*N+(i+1) % N, (k+1)*N+(i+1) % N, (k+1)*N+i) for k in range(3) for i in range(N)], [m['marble']])
    # jets
    nt, ns = 30, 8; F = []
    for j in range(12):
        for k in range(nt-1):
            for i in range(ns): b0 = j*nt*ns; F.append((b0+k*ns+i, b0+k*ns+(i+1) % ns, b0+(k+1)*ns+(i+1) % ns, b0+(k+1)*ns+i))
    jet = mesh_obj('jets', np.zeros((12*nt*ns, 3)), np.array(F), [m['jet']], smooth=True)
    dm = material('drop2', lambda t: dict(color=(.9, .95, .97), rough=.1, spec=.8), fog=False); import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); me = bpy.data.meshes.new('d'); bm.to_mesh(me); bm.free(); me.materials.append(dm); me.shade_smooth(); col = hidden_collection('dr'); o = bpy.data.objects.new('d', me); col.objects.link(o)
    ND = 1500; K = rg.random((ND, 6)); dr = scatter('spl', np.zeros((ND, 3)), np.ones(ND), np.zeros(ND), np.zeros(ND, int), col)
    # central spout
    cs = mesh_obj('spout', *lathe([(.05, .9), (.05, 1.18), (.035, 1.2), (.02, 1.2)], 12), [m['bronze']])
    r_m, z_m = RL+.915*SL, .978*SL; land = 2.30
    def pos(a, t): r = r_m+(land-r_m)*t; z = z_m+.035*t-(z_m+.02)*t*t; return r, z
    def update(f):
        T = f/30; V = np.zeros((12, nt, ns, 3)); tt = np.linspace(0, 1, nt)
        for j, a in enumerate(J):
            r, z = pos(a, tt); rad = .0115*(1-.25*tt)+.0035*np.sin(tt*26-T*30+j)*tt+.004*np.sin(tt*61-T*47+j*2)*tt**1.5; sw = .010*np.sin(tt*9-T*13+j*1.7)*tt**2
            for i in range(ns):
                q = 2*math.pi*i/ns; lat = np.cos(q)*rad+sw; up = np.sin(q)*rad; V[j, :, i, 0] = (r+up*.55)*math.cos(a)-lat*math.sin(a); V[j, :, i, 1] = (r+up*.55)*math.sin(a)+lat*math.cos(a); V[j, :, i, 2] = z+up*.8
        jet.data.vertices.foreach_set('co', V.astype('f4').ravel()); jet.data.update()
        life = (T*(2.2+K[:, 0]*1.6)+K[:, 1]) % 1; aa = np.array(J)[(K[:, 2]*12).astype(int)]; ang = K[:, 3]*2*math.pi; sp = .05+.17*K[:, 4]; hh = .05+.16*K[:, 5]
        x = land*np.cos(aa)+np.cos(ang)*sp*life; y = land*np.sin(aa)+np.sin(ang)*sp*life; z = .02+hh*4*life*(1-life); up = K[:, 5] > .72   # some around the central spout
        rr = .03+.20*life; x = np.where(up, rr*np.cos(ang), x); y = np.where(up, rr*np.sin(ang), y); z = np.where(up, 1.19+.62*(life*2.2-life**2*2.75)*(.6+.4*K[:, 4]), z)
        dr.data.vertices.foreach_set('co', np.stack([x, y, z], -1).astype('f4').ravel()); dr.data.attributes['sc'].data.foreach_set('value', (.0028+.0055*K[:, 0]**2).astype('f4')); dr.data.update()
        m['water'].node_tree.nodes['time'].outputs[0].default_value = T*.55
    return dict(update=update)
def backdrop():
    """cypress tops + sky above the roofs"""
    import hero
def lightset(az=228, el=36, e=5.2, col=(1, .84, .64), st=.13):
    sky(cloud_scale=2.4); set_sky(sun_elev=el, sun_rot=90-az, strength=st, night=0, cover=.42, tint=(1, .95, .90), cloudlit=(1, .95, .88), cloudshade=(.66, .66, .72), gi=1.0, gimix=.72, gicol=(.62, .52, .41)); return sun(az, el, e, col, .5)
def s08():
    """slide past the columns: 124 of them"""
    s = bpy.context.scene; s.world.light_settings.distance = 4; R, cols = build(); S = lightset(304, 47, 5.6, (1, .80, .56)); c = camera(24)
    def up(f):
        k = f/118; look(c, path([(0, (-11.2, -10.1, 1.40)), (75, (-6.6, -10.0, 1.60)), (118, (-3.9, -8.9, 1.75))], f), path([(0, (-3.6, 1.2, 2.55)), (75, (-1.2, .8, 2.5)), (118, (.1, .6, 2.3))], f), lens=lerp(23, 25, k)); R['update'](f)
        set_sky(cloud_off=(f*.0015, 0))
    return up
def s09():
    """the twelve lions pour water"""
    s = bpy.context.scene; s.world.light_settings.distance = 3; R, cols = build(); S = lightset(318, 52, 5.4, (1, .82, .58)); c = camera(32)
    def up(f):
        k = f/105; a = math.radians(lerp(-114, -78, ss(k)*.5+k*.5)); r = lerp(3.55, 4.3, k)
        look(c, (r*math.cos(a), r*math.sin(a), lerp(.62, 1.05, k)), (0+.25*math.cos(a+1.4), .1, lerp(.98, 1.22, k)), lens=30, focus=r-1.75, fstop=5.0); R['update'](f); set_sky(cloud_off=(f*.0015, 0))
    return up
SHOTS = dict(s08=(s08, 118), s09=(s09, 105))
