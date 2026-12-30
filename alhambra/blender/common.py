"""Shared helpers: scene reset, node DSL, materials, sky, scatter, mesh building."""
import bpy, math, random, os, numpy as np
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
ASSETS = os.environ.get('ALH_ASSETS', os.path.join(HERE, '..', 'assets'))

def reset(samples=32, w=1080, h=1920, pct=100):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    c = s.cycles
    c.device = 'CPU'; c.samples = samples
    c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03; c.adaptive_min_samples = 8
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 3
    c.use_fast_gi = True; c.fast_gi_method = 'REPLACE'; c.ao_bounces = 1; c.ao_bounces_render = 1
    s.world = bpy.data.worlds.new('W'); s.world.light_settings.distance = 30
    c.transparent_max_bounces = 8; c.volume_bounces = 0
    c.sample_clamp_indirect = 3.0; c.sample_clamp_direct = 0
    c.caustics_reflective = False; c.caustics_refractive = False
    s.render.use_persistent_data = True
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = pct
    s.render.fps = 30
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    return s

# ---------- node DSL ----------
class NT:
    def __init__(s, tree): s.t = tree
    def n(s, typ, *ins, **kw):
        nd = s.t.nodes.new(typ)
        named = kw.pop('ins', {})
        for k, v in kw.items(): setattr(nd, k, v)
        for i, v in enumerate(ins):
            if v is not None: s.set(nd.inputs[i], v)
        for k, v in named.items(): s.set(nd.inputs[k], v)
        return nd
    def set(s, sock, v):
        if hasattr(v, 'outputs'): v = v.outputs[0]
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        else:
            if sock.type == 'RGBA' and hasattr(v, '__len__') and len(v) == 3: v = (*v, 1)
            sock.default_value = v
    def math(s, op, a, b=None, c=None, clamp=False):
        nd = s.t.nodes.new('ShaderNodeMath'); nd.operation = op; nd.use_clamp = clamp
        s.set(nd.inputs[0], a)
        if b is not None: s.set(nd.inputs[1], b)
        if c is not None: s.set(nd.inputs[2], c)
        return nd.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        nd = s.t.nodes.new('ShaderNodeMix'); nd.data_type = 'RGBA'; nd.blend_type = mode
        s.set(nd.inputs[0], f); s.set(nd.inputs[6], a); s.set(nd.inputs[7], b)
        return nd.outputs[2]
    def ramp(s, f, stops, interp='LINEAR'):
        nd = s.t.nodes.new('ShaderNodeValToRGB'); nd.color_ramp.interpolation = interp
        el = nd.color_ramp.elements
        while len(el) < len(stops): el.new(0.5)
        for e, (p, c) in zip(el, stops):
            e.position = p; e.color = (*c, 1) if hasattr(c, '__len__') and len(c) == 3 else ((c, c, c, 1) if not hasattr(c, '__len__') else c)
        s.set(nd.inputs[0], f); return nd.outputs[0]
    def noise(s, vec, scale, detail=4, rough=0.55, dist=0, out=0, dim='3D'):
        nd = s.t.nodes.new('ShaderNodeTexNoise'); nd.noise_dimensions = dim
        if vec is not None: s.set(nd.inputs['Vector'], vec)
        nd.inputs['Scale'].default_value = scale; nd.inputs['Detail'].default_value = detail
        nd.inputs['Roughness'].default_value = rough; nd.inputs['Distortion'].default_value = dist
        return nd.outputs[out]
    def maprange(s, v, a, b, c=0, d=1, smooth=False):
        nd = s.t.nodes.new('ShaderNodeMapRange')
        if smooth: nd.interpolation_type = 'SMOOTHSTEP'
        s.set(nd.inputs[0], v)
        for i, x in enumerate((a, b, c, d)): s.set(nd.inputs[i+1], x)
        return nd.outputs[0]
    def mapping(s, vec, scale=(1,1,1), loc=(0,0,0), rot=(0,0,0)):
        nd = s.t.nodes.new('ShaderNodeMapping'); s.set(nd.inputs[0], vec)
        nd.inputs[1].default_value = loc; nd.inputs[2].default_value = rot; nd.inputs[3].default_value = scale
        return nd.outputs[0]
    def attr(s, name, out='Fac'): return s.n('ShaderNodeAttribute', attribute_name=name).outputs[out]
    def pos(s): return s.n('ShaderNodeNewGeometry').outputs['Position']
    def bump(s, h, strength=0.5, dist=0.1):
        nd = s.t.nodes.new('ShaderNodeBump'); s.set(nd.inputs['Height'], h)
        nd.inputs['Strength'].default_value = strength; nd.inputs['Distance'].default_value = dist
        return nd.outputs[0]

FOG = {}   # shared fog parameters, animated through value nodes in one group
def fog_group():
    g = bpy.data.node_groups.get('Fog')
    if g: return g
    g = bpy.data.node_groups.new('Fog', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    t = NT(g); gi = t.n('NodeGroupInput'); go = t.n('NodeGroupOutput')
    col = t.n('ShaderNodeRGB'); col.name = 'fogcol'; col.outputs[0].default_value = (.6, .7, .85, 1)
    den = t.n('ShaderNodeValue'); den.name = 'fogden'; den.outputs[0].default_value = 1/9000
    top = t.n('ShaderNodeValue'); top.name = 'fogtop'; top.outputs[0].default_value = 2500
    dist = t.n('ShaderNodeCameraData').outputs['View Distance']
    z = t.n('ShaderNodeSeparateXYZ', t.pos()).outputs[2]
    hf = t.maprange(z, 600, top.outputs[0], 1, 0.35)
    f = t.math('SUBTRACT', 1, t.math('EXPONENT', t.math('MULTIPLY', t.math('MULTIPLY', dist, den.outputs[0]), t.math('MULTIPLY', hf, -1))))
    cam = t.n('ShaderNodeLightPath').outputs['Is Camera Ray']
    em = t.n('ShaderNodeEmission', col.outputs[0], 1.0)
    m = t.n('ShaderNodeMixShader', t.math('MULTIPLY', f, cam), gi.outputs[0], em)
    t.set(go.inputs[0], m)
    return g
def set_fog(color, density, top=None):
    g = fog_group()
    g.nodes['fogcol'].outputs[0].default_value = (*color, 1); g.nodes['fogden'].outputs[0].default_value = density
    if top: g.nodes['fogtop'].outputs[0].default_value = top

def material(name, build, fog=True):
    """build(nt) -> dict(color, rough, bump, emit, strength, metal, spec) or shader socket"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    m.cycles.emission_sampling = 'NONE'   # fog emission must not turn every mesh into a light
    m.node_tree.nodes.clear(); t = NT(m.node_tree)
    r = build(t)
    if isinstance(r, dict):
        b = t.n('ShaderNodeBsdfPrincipled')
        t.set(b.inputs['Base Color'], r.get('color', (.5, .5, .5)))
        t.set(b.inputs['Roughness'], r.get('rough', .8)); t.set(b.inputs['Metallic'], r.get('metal', 0))
        t.set(b.inputs['Specular IOR Level'], r.get('spec', .25))
        if 'bump' in r: t.set(b.inputs['Normal'], r['bump'])
        if 'emit' in r: t.set(b.inputs['Emission Color'], r['emit']); t.set(b.inputs['Emission Strength'], r.get('strength', 1))
        if 'alpha' in r: t.set(b.inputs['Alpha'], r['alpha'])
        if 'trans' in r: t.set(b.inputs['Transmission Weight'], r['trans'])
        if 'coat' in r: t.set(b.inputs['Coat Weight'], r['coat'])
        flat = r.get('flat'); em = r.get('emit'); r = b.outputs[0]
        if flat:   # secondary rays see a flat diffuse colour: far cheaper on CPU
            r = t.n('ShaderNodeMixShader', t.n('ShaderNodeLightPath').outputs['Is Camera Ray'], t.n('ShaderNodeBsdfDiffuse', flat), r).outputs[0]
    elif hasattr(r, 'outputs'): r = r.outputs[0]
    if fog:
        g = t.n('ShaderNodeGroup'); g.node_tree = fog_group(); t.set(g.inputs[0], r); r = g.outputs[0]
    o = t.n('ShaderNodeOutputMaterial'); t.set(o.inputs[0], r)
    return m

# ---------- mesh ----------
def mesh_obj(name, verts, faces, mats=None, mat_idx=None, uv=None, smooth=False, coll=None, attrs=None):
    me = bpy.data.meshes.new(name)
    verts = np.asarray(verts, 'f4').reshape(-1, 3)
    if isinstance(faces, np.ndarray) and faces.ndim == 2:
        nf, k = faces.shape
        me.vertices.add(len(verts)); me.vertices.foreach_set('co', verts.ravel())
        me.loops.add(nf*k); me.loops.foreach_set('vertex_index', faces.astype('i4').ravel())
        me.polygons.add(nf); me.polygons.foreach_set('loop_start', np.arange(0, nf*k, k, dtype='i4'))
        me.polygons.foreach_set('loop_total', np.full(nf, k, 'i4')); me.update(calc_edges=True)
    else:
        me.from_pydata(verts.tolist(), [], faces); me.update()
    if mats:
        for m in mats: me.materials.append(m)
        if mat_idx is not None: me.polygons.foreach_set('material_index', np.asarray(mat_idx, 'i4'))
    if uv is not None:
        l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.asarray(uv, 'f4').ravel())
    if attrs:
        for k, (dom, typ, arr) in attrs.items():
            a = me.attributes.new(k, typ, dom)
            a.data.foreach_set('color' if 'COLOR' in typ else ('vector' if typ == 'FLOAT_VECTOR' else 'value'), np.asarray(arr, 'f4').ravel())
    if smooth: me.shade_smooth()
    me.validate(verbose=False)
    ob = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(ob)
    return ob

class MB:
    """mesh builder accumulating polys with uv + material index"""
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.m = []; s.r = []
    def poly(s, pts, uvs=None, mat=0, rnd=0.0):
        i = len(s.v); s.v.extend(pts); s.f.append(tuple(range(i, i+len(pts))))
        s.uv.extend(uvs if uvs is not None else [(0, 0)]*len(pts)); s.m.append(mat); s.r.append(rnd)
    def box(s, c, sx, sy, z0, z1, ang=0, mat=0, rnd=0.0, cap=0.0, bottom=False):
        ca, sa = math.cos(ang), math.sin(ang)
        q = [(c[0]+x*ca-y*sa, c[1]+x*sa+y*ca) for x, y in ((-sx/2, -sy/2), (sx/2, -sy/2), (sx/2, sy/2), (-sx/2, sy/2))]
        w = [sx, sy, sx, sy]
        for i in range(4):
            a, b = q[i], q[(i+1) % 4]
            s.poly([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(0, z0), (w[i], z0), (w[i], z1), (0, z1)], mat, rnd)
        if cap:
            t = (c[0], c[1], z1+cap)
            for i in range(4): s.poly([(*q[i], z1), (*q[(i+1) % 4], z1), t], None, mat, rnd)
        else: s.poly([(*p, z1) for p in q], [(p[0], p[1]) for p in q], mat, rnd)
        if bottom: s.poly([(*p, z0) for p in reversed(q)], None, mat, rnd)
    def obj(s, name, mats, coll=None, smooth=False, origin=None):
        v = np.array(s.v, 'f4')
        if origin is not None: v = v-np.array(origin, 'f4')
        ob = mesh_obj(name, v, s.f, mats, s.m, s.uv, smooth, coll, {'rnd': ('FACE', 'FLOAT', s.r)})
        if origin is not None: ob.location = origin
        return ob

def scatter(name, pts, scales, rots, idx, coll, prog_delay=None):
    """instance objects of `coll` on points. returns object; modifier input 'Progress' animates growth."""
    n = len(pts)
    me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set('co', np.asarray(pts, 'f4').ravel())
    for k, arr, typ in (('sc', scales, 'FLOAT'), ('rz', rots, 'FLOAT'), ('ix', idx, 'INT'), ('dl', prog_delay if prog_delay is not None else np.zeros(n), 'FLOAT')):
        a = me.attributes.new(k, typ, 'POINT'); a.data.foreach_set('value', np.asarray(arr, 'i4' if typ == 'INT' else 'f4'))
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    g = bpy.data.node_groups.new(name+'GN', 'GeometryNodeTree')
    g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    pr = g.interface.new_socket('Progress', in_out='INPUT', socket_type='NodeSocketFloat'); pr.default_value = 1000.0
    g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    t = NT(g); gi = t.n('NodeGroupInput'); go = t.n('NodeGroupOutput')
    def at(nm, typ='FLOAT'):
        a = t.n('GeometryNodeInputNamedAttribute', data_type=typ); a.inputs[0].default_value = nm; return a.outputs[0]
    ci = t.n('GeometryNodeCollectionInfo'); ci.inputs[0].default_value = coll; ci.inputs[1].default_value = True; ci.inputs[2].default_value = True
    ip = t.n('GeometryNodeInstanceOnPoints'); t.set(ip.inputs['Points'], gi.outputs[0]); t.set(ip.inputs['Instance'], ci.outputs[0])
    ip.inputs['Pick Instance'].default_value = True; t.set(ip.inputs['Instance Index'], at('ix', 'INT'))
    rot = t.n('ShaderNodeCombineXYZ'); t.set(rot.inputs[2], at('rz')); t.set(ip.inputs['Rotation'], rot)
    grow = t.maprange(t.math('SUBTRACT', gi.outputs[1], at('dl')), 0, 1, 0, 1, True)
    sc = t.math('MULTIPLY', at('sc'), grow); t.set(ip.inputs['Scale'], sc)
    t.set(go.inputs[0], ip)
    md = ob.modifiers.new('GN', 'NODES'); md.node_group = g
    ob['prog_id'] = pr.identifier
    return ob
def set_progress(ob, v):
    ob.modifiers['GN'][ob['prog_id']] = float(v); ob.update_tag()

def hidden_collection(name):
    c = bpy.data.collections.new(name)   # not linked to the scene -> only instanced
    return c

# ---------- sky ----------
def sky(sun_elev=20, sun_rot=0, strength=0.1, clouds=0.0, stars=0.0, tint=None, night=None, cloud_scale=2.2):
    """procedural sky with controllable nodes; returns setter dict"""
    w = bpy.context.scene.world; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); t = NT(nt)
    tc = t.n('ShaderNodeTexCoord').outputs['Generated']
    sk = t.n('ShaderNodeTexSky'); sk.name = 'sky'
    try: sk.sky_type = 'MULTIPLE_SCATTERING'
    except Exception: pass
    sk.sun_disc = False
    z = t.n('ShaderNodeSeparateXYZ', tc).outputs[2]
    # night gradient
    ng = t.ramp(t.maprange(z, -.05, .8), [(0, (.055, .085, .19)), (.25, (.018, .035, .10)), (1, (.003, .006, .025))])
    # stars: voronoi cells
    vo = t.n('ShaderNodeTexVoronoi'); t.set(vo.inputs['Vector'], tc); vo.inputs['Scale'].default_value = 170
    sd = t.maprange(vo.outputs['Distance'], .0, .11, 1, 0)
    rn = t.n('ShaderNodeSeparateColor', vo.outputs['Color']).outputs[0]
    st = t.math('MULTIPLY', t.math('MULTIPLY', sd, sd), t.math('POWER', rn, 7))
    mw = t.maprange(t.noise(t.mapping(tc, (1, 3, 1), rot=(.4, .3, .5)), 1.6, 6, .6), .48, .75, 0, .035)
    sv = t.n('ShaderNodeValue'); sv.name = 'stars'; sv.outputs[0].default_value = stars
    stc = t.n('ShaderNodeVectorMath', operation='SCALE'); t.set(stc.inputs[0], (.8, .9, 1.0)); t.set(stc.inputs['Scale'], t.math('MULTIPLY', t.math('ADD', t.math('MULTIPLY', st, 14), mw), t.math('MULTIPLY', sv.outputs[0], t.maprange(z, 0, .25))))
    nsum = t.n('ShaderNodeVectorMath', ng, stc, operation='ADD')
    # day
    dv = t.n('ShaderNodeValue'); dv.name = 'daystr'; dv.outputs[0].default_value = strength
    day = t.n('ShaderNodeVectorMath', operation='SCALE'); t.set(day.inputs[0], sk); t.set(day.inputs['Scale'], dv.outputs[0])
    tn = t.n('ShaderNodeRGB'); tn.name = 'tint'; tn.outputs[0].default_value = (*(tint or (1, 1, 1)), 1)
    day = t.mix(1.0, day, tn.outputs[0], 'MULTIPLY')
    nv = t.n('ShaderNodeValue'); nv.name = 'night'; nv.outputs[0].default_value = 1.0 if night else 0.0
    base = t.mix(nv.outputs[0], day, nsum)
    # clouds projected on plane
    sx = t.n('ShaderNodeSeparateXYZ', tc)
    zz = t.math('ADD', t.math('MAXIMUM', sx.outputs[2], .0), .09)
    cv = t.n('ShaderNodeCombineXYZ', t.math('DIVIDE', sx.outputs[0], zz), t.math('DIVIDE', sx.outputs[1], zz), 0)
    off = t.n('ShaderNodeMapping'); off.name = 'cloudmap'; t.set(off.inputs[0], cv); off.inputs[3].default_value = (.22*cloud_scale/2.2, .5*cloud_scale/2.2, 1)
    cn = t.noise(off.outputs[0], 2.2, 7, .58, .35)
    cc = t.n('ShaderNodeValue'); cc.name = 'cover'; cc.outputs[0].default_value = clouds
    lo = t.math('SUBTRACT', .78, t.math('MULTIPLY', cc.outputs[0], .5))
    cm = t.math('MULTIPLY', t.maprange(cn, lo, t.math('ADD', lo, .22), 0, 1, True), t.maprange(z, .01, .12, 0, 1, True))
    c1 = t.n('ShaderNodeRGB'); c1.name = 'cloudlit'; c1.outputs[0].default_value = (1, .9, .8, 1)
    c2 = t.n('ShaderNodeRGB'); c2.name = 'cloudshade'; c2.outputs[0].default_value = (.35, .38, .48, 1)
    cn2 = t.noise(t.mapping(off.outputs[0], loc=(.05, .09, 0)), 2.2, 5, .58, .35)
    ccol = t.mix(t.maprange(t.math('SUBTRACT', cn2, cn), -.09, .07), c2.outputs[0], c1.outputs[0])
    fin = t.mix(cm, base, ccol)
    bg = t.n('ShaderNodeBackground', fin, 1.0)
    amb = t.n('ShaderNodeRGB'); amb.name = 'nightamb'; amb.outputs[0].default_value = (.020, .032, .075, 1)
    gl = t.n('ShaderNodeValue'); gl.name = 'giboost'; gl.outputs[0].default_value = 1.0
    gm = t.n('ShaderNodeValue'); gm.name = 'gimix'; gm.outputs[0].default_value = 0.0   # share of a flat ambient colour (warm bounce in courtyards)
    gc = t.n('ShaderNodeRGB'); gc.name = 'gicol'; gc.outputs[0].default_value = (.9, .85, .8, 1)
    bg2 = t.n('ShaderNodeBackground', t.mix(gm.outputs[0], t.mix(nv.outputs[0], day, amb.outputs[0]), gc.outputs[0]), gl.outputs[0])
    t.set(t.n('ShaderNodeOutputWorld').inputs[0], t.n('ShaderNodeMixShader', t.n('ShaderNodeLightPath').outputs['Is Camera Ray'], bg2, bg))
    w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512
    set_sky(sun_elev=sun_elev, sun_rot=sun_rot)
def set_sky(**k):
    nt = bpy.context.scene.world.node_tree; sk = nt.nodes['sky']
    if 'sun_elev' in k: sk.sun_elevation = math.radians(k['sun_elev'])
    if 'sun_rot' in k: sk.sun_rotation = math.radians(k['sun_rot'])
    for a, b in (('strength', 'daystr'), ('stars', 'stars'), ('night', 'night'), ('cover', 'cover'), ('gimix', 'gimix')):
        if a in k: nt.nodes[b].outputs[0].default_value = k[a]
    if 'gi' in k: nt.nodes['giboost'].outputs[0].default_value = k['gi']
    for a in ('tint', 'cloudlit', 'cloudshade', 'nightamb', 'gicol'):
        if a in k: nt.nodes[a].outputs[0].default_value = (*k[a], 1)
    if 'cloud_off' in k: nt.nodes['cloudmap'].inputs[1].default_value = (*k['cloud_off'], 0)

def sun(az, el, energy, color=(1, .95, .85), angle=.6, ob=None):
    """az: compass-like, direction the light comes FROM, degrees CCW from +X"""
    if ob is None:
        l = bpy.data.lights.new('Sun', 'SUN'); ob = bpy.data.objects.new('Sun', l); bpy.context.scene.collection.objects.link(ob)
    d = Vector((math.cos(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el))))
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    ob.data.energy = energy; ob.data.color = color; ob.data.angle = math.radians(angle)
    return ob
def light(kind, loc, energy, color=(1, .7, .4), size=.3, target=None, spot=None):
    l = bpy.data.lights.new(kind, kind); l.energy = energy; l.color = color
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    if spot and kind == 'SPOT': l.spot_size = math.radians(spot); l.spot_blend = .6
    ob = bpy.data.objects.new(kind, l); ob.location = loc; bpy.context.scene.collection.objects.link(ob)
    if target is not None: ob.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob

def camera(lens=35, clip=60000):
    c = bpy.data.cameras.new('Cam'); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.clip_end = clip; c.clip_start = .05
    ob = bpy.data.objects.new('Cam', c); bpy.context.scene.collection.objects.link(ob); bpy.context.scene.camera = ob
    return ob
def look(cam, eye, tgt, roll=0, lens=None, focus=None, fstop=None):
    d = Vector(tgt)-Vector(eye); cam.location = eye
    q = d.to_track_quat('-Z', 'Y'); 
    if roll: q = q @ Euler((0, 0, math.radians(roll))).to_quaternion()
    cam.rotation_euler = q.to_euler()
    if lens: cam.data.lens = lens
    if focus is not None:
        cam.data.dof.use_dof = True; cam.data.dof.focus_distance = focus; cam.data.dof.aperture_fstop = fstop or 2.8

# ---------- easing ----------
def clamp01(x): return max(0., min(1., x))
def ss(x): x = clamp01(x); return x*x*(3-2*x)
def sss(x): x = clamp01(x); return x*x*x*(x*(x*6-15)+10)
def lerp(a, b, t): return tuple(x+(y-x)*t for x, y in zip(a, b)) if hasattr(a, '__len__') else a+(b-a)*t
def path(keys, f, ease=True):
    """keys: [(frame, value/tuple)], Catmull-Rom through keys"""
    if f <= keys[0][0]: return keys[0][1]
    if f >= keys[-1][0]: return keys[-1][1]
    for i in range(len(keys)-1):
        f0, a = keys[i]; f1, b = keys[i+1]
        if f0 <= f <= f1:
            t = (f-f0)/(f1-f0)
            if len(keys) == 2: return lerp(a, b, sss(t)*.6+t*.4 if ease else t)
            p0 = keys[i-1] if i else None; p3 = keys[i+2] if i+2 < len(keys) else None
            sc = not hasattr(a, '__len__')
            A = np.atleast_1d(np.array(a, float)); B = np.atleast_1d(np.array(b, float))
            m0 = (B-np.array(p0[1], float))/(f1-p0[0])*(f1-f0) if p0 else np.zeros_like(A)
            m1 = (np.array(p3[1], float)-A)/(p3[0]-f0)*(f1-f0) if p3 else np.zeros_like(A)
            h = (2*t**3-3*t**2+1)*A+(t**3-2*t**2+t)*m0+(-2*t**3+3*t**2)*B+(t**3-t**2)*m1
            return float(h[0]) if sc else tuple(h)

def image_tex(t, path, vec, scale=None, colorspace='sRGB', proj='BOX', blend=.3):
    im = bpy.data.images.load(path, check_existing=True); im.colorspace_settings.name = colorspace
    nd = t.n('ShaderNodeTexImage', image=im, projection=proj)
    if proj == 'BOX': nd.projection_blend = blend
    if scale: vec = t.mapping(vec, scale)
    t.set(nd.inputs[0], vec); return nd.outputs[0]
