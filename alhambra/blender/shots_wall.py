"""s14: the motto carved on the wall. Raking light, then the letters fill with gold as they are spoken."""
from common import *
from numpy.random import default_rng
from PIL import Image
TEX = os.path.join(DATA, 'tex'); WW, WH = 3.6, 6.4
# word -> (frame lit, x range on the wall in 0..1 from the right, line)
def wall_mat():
    def b(t):
        uv = t.n('ShaderNodeUVMap').outputs[0]; tx = lambda n: image_tex(t, os.path.join(TEX, n+'.jpg'), uv, colorspace='Non-Color', proj='FLAT'); h = tx('wall_h'); big = tx('wall_m'); sm = tx('wall_m2'); p = t.pos(); n = t.noise(p, 1.3, 6, .62); n2 = t.noise(p, 26, 5, .7); s = t.n('ShaderNodeSeparateXYZ', uv)
        base = t.mix(t.maprange(h, .08, .55), (.30, .15, .075), (.80, .625, .43)); base = t.mix(t.maprange(n, .48, .75, 0, .5), base, (.50, .33, .19)); base = t.mix(t.maprange(n2, .58, .8, 0, .4), base, (.42, .27, .16)); deep = t.maprange(h, .24, .08); base = t.mix(t.math('MULTIPLY', deep, t.maprange(n, .35, .6, .25, .85)), base, (.045, .085, .19))
        zc = image_tex(t, os.path.join(TEX, 'zellij.jpg'), t.mapping(uv, (WW/.9, WH/.9, 1)), proj='FLAT'); zh = image_tex(t, os.path.join(TEX, 'zellij_h.jpg'), t.mapping(uv, (WW/.9, WH/.9, 1)), colorspace='Non-Color', proj='FLAT'); dado = t.math('LESS_THAN', s.outputs[1], .2085); base = t.mix(dado, base, t.mix(.12, zc, (.4, .3, .2)))
        # word-by-word order: right to left, upper line then lower
        pr = t.n('ShaderNodeValue'); pr.name = 'prog'; pr2 = t.n('ShaderNodeValue'); pr2.name = 'prog2'
        u = t.math('SUBTRACT', 1, s.outputs[0]); low = t.math('LESS_THAN', s.outputs[1], .4906); od = t.math('ADD', u, low); g = t.math('MULTIPLY', big, t.maprange(t.math('SUBTRACT', pr.outputs[0], od), 0, .10, 0, 1, True)); edge = t.math('MULTIPLY', big, t.math('EXPONENT', t.math('MULTIPLY', t.math('ABSOLUTE', t.math('SUBTRACT', t.math('SUBTRACT', pr.outputs[0], od), .05)), -14)))
        g2 = t.math('MULTIPLY', sm, t.maprange(t.math('SUBTRACT', pr2.outputs[0], t.math('ADD', u, t.math('MULTIPLY', t.math('GREATER_THAN', s.outputs[1], .5), .35))), 0, .3, 0, 1, True)); G = t.math('MAXIMUM', g, t.math('MULTIPLY', g2, .85))
        em = t.math('ADD', t.math('ADD', t.math('MULTIPLY', g, .62), t.math('MULTIPLY', edge, 4)), t.math('MULTIPLY', g2, .35)); gl = t.n('ShaderNodeValue'); gl.name = 'glow'; gl.outputs[0].default_value = 1
        c = t.mix(G, base, (1.0, .56, .13)); return dict(color=c, rough=t.math('SUBTRACT', t.maprange(G, 0, 1, .82, .27), t.math('MULTIPLY', dado, .6)), metal=t.math('MULTIPLY', G, .85), spec=.35, emit=(1, .40, .055), strength=t.math('MULTIPLY', em, gl.outputs[0]), bump=t.bump(t.math('ADD', t.math('ADD', h, t.math('MULTIPLY', t.math('MULTIPLY', dado, zh), .35)), t.math('MULTIPLY', n2, .05)), .55, .012), flat=(.62, .46, .30))
    return material('wall', b, fog=False)
def s14():
    s = bpy.context.scene; s.world.light_settings.distance = .5; im = Image.open(os.path.join(TEX, 'wall_h.jpg')).convert('L'); nx, ny = 760, 1350; a = np.asarray(im.resize((nx, ny), Image.LANCZOS), 'f4')/255.; a = a[::-1]
    X, Z = np.meshgrid(np.linspace(-WW/2, WW/2, nx), np.linspace(0, WH, ny)); I = np.arange(nx*ny).reshape(ny, nx); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); uvp = np.stack([np.tile(np.linspace(0, 1, nx), ny), np.repeat(np.linspace(0, 1, ny), nx)], 1); D = .050
    m = wall_mat(); ob = mesh_obj('wall', np.stack([X, -a*D, Z], -1), F, [m], uv=uvp[F.ravel()], smooth=True)
    for k in (-1, 1): o = bpy.data.objects.new('w', ob.data); o.location = (k*WW, 0, 0); s.collection.objects.link(o)
    fl = material('fl', lambda t: dict(color=(.10, .07, .05), rough=.35, flat=(.2, .14, .09)), fog=False); mesh_obj('floor', [(-9, -9, .0), (9, -9, .0), (9, .3, .0), (-9, .3, .0)], [(0, 1, 2, 3)], [fl])
    sky(); set_sky(strength=0, gi=1, gimix=1, gicol=(.055, .052, .060)); c = camera(32)
    beam = light('SPOT', (-3.2, -1.1, 6.3), 500, (1, .74, .44), .10, (0, 0, 3), 60); front = light('AREA', (1.5, -4.5, 5.5), 40, (1, .80, .58), 2.0, (0, 0, 3)); cool = light('AREA', (3.5, -2.6, 1.0), 30, (.45, .62, 1), 1.5, (0, 0, 2.5))
    # dust in the beam
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); me = bpy.data.meshes.new('d'); bm.to_mesh(me); bm.free(); me.materials.append(material('dust', lambda t: t.n('ShaderNodeEmission', (1, .74, .42), 1.1), fog=False)); dc = hidden_collection('dst'); dc.objects.link(bpy.data.objects.new('d', me)); rg = default_rng(4); ND = 420; K = rg.random((ND, 6)); du = scatter('dust', np.zeros((ND, 3)), np.ones(ND), np.zeros(ND), np.zeros(ND, int), dc)
    W = [(108, .18), (118, .52), (121, .54), (135, .90), (141, 1.22), (150, 1.56), (152, 1.60), (165, 2.0), (175, 2.1)]      # frame -> progress, follows the spoken words
    def up(f):
        e = path([(0, (-1.75, -1.15, 1.35)), (52, (-.95, -1.55, 2.10)), (106, (.10, -4.45, 3.02)), (280, (0, -4.98, 3.14))], f); g = path([(0, (.55, 0, 1.78)), (52, (.40, 0, 2.55)), (106, (.02, 0, 3.12)), (280, (0, 0, 3.17))], f); look(c, e, g, lens=32)
        N = m.node_tree.nodes; pr = path([(100, -.3)]+[(a, b) for a, b in W], f, False) if f > 100 else -.5; pr = float(np.interp(f, [a for a, b in W], [b for a, b in W])) if f >= 108 else -.5; N['prog'].outputs[0].default_value = pr
        N['prog2'].outputs[0].default_value = lerp(-.4, 2.2, clamp01((f-8)/88)); N['glow'].outputs[0].default_value = 1+.10*math.sin(f*.21)+.06*math.sin(f*.47)
        k = clamp01(f/280); a = lerp(-3.0, 2.4, ss(k)*.55+k*.45); beam.location = (a, -1.15, 6.2); beam.rotation_euler = (Vector((a*.25+.15, 0, 2.6))-beam.location).to_track_quat('-Z', 'Y').to_euler(); beam.data.energy = 1500+90*math.sin(f*.13); front.data.energy = lerp(22, 80, ss((f-60)/60))
        t = f/30; P = np.stack([(K[:, 0]*5-2.5+.10*np.sin(t*.6+K[:, 3]*6)), -.15-K[:, 1]*3.2, (K[:, 2]*5.2+.6+t*.05*(K[:, 4]-.3)) % 6], 1); du.data.vertices.foreach_set('co', P.astype('f4').ravel()); du.data.attributes['sc'].data.foreach_set('value', ((.0008+.0016*K[:, 5]**3)*(.55+.45*np.sin(t*1.7+K[:, 3]*9))).astype('f4')); du.data.update()
    return up
SHOTS = dict(s14=(s14, 282))
