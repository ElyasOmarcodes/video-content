"""Shots that use the Alhambra hill (s01 night, s02 dawn, s07 rise, s12 sunset, s15 finale)."""
from common import *
import hero
from numpy.random import default_rng
FONT = os.path.join(ASSETS, 'fonts', 'Amiri-Bold.ttf')

def moon(loc, r, strength=3.0):
    k = 40; o = [(r*math.cos(a), r*math.sin(a)) for a in np.linspace(math.pi*.5, math.pi*1.5, k)]
    i = [(r*.12+r*.80*math.cos(a), r*.98*math.sin(a)) for a in np.linspace(math.pi*1.5, math.pi*.5, k)]
    m = material('moon', lambda t: t.n('ShaderNodeEmission', (1, .93, .78), strength), fog=False)
    f = [(a, a+1, 2*k-2-a, 2*k-1-a) for a in range(k-1)]
    ob = mesh_obj('moon', [(x, y, 0) for x, y in o+i], f, [m]); ob.location = loc
    return ob
def face_cam(ob, cam, roll=0): ob.rotation_euler = ((cam.location-ob.location).to_track_quat('Z', 'Y').to_euler()); ob.rotation_euler.rotate_axis('Z', math.radians(roll))

class Letters:
    """glowing Arabic letters rising out of the palace like embers"""
    def __init__(s, n=52, seed=4, size=12, strength=5.5):
        rg = default_rng(seed); f = bpy.data.fonts.load(FONT); chars = 'ابتجحدرسصطعغفقكلمنهويلاوغبحعقم'
        m = material('ember', lambda t: t.n('ShaderNodeEmission', (1, .50, .10), strength), fog=False)
        s.o = []
        base = {}
        for ch in set(chars):
            c = bpy.data.curves.new('L'+ch, 'FONT'); c.body = ch; c.font = f; c.size = size; c.extrude = .15; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 3
            t = bpy.data.objects.new('tmp', c); bpy.context.scene.collection.objects.link(t); bpy.context.view_layer.update()
            me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.materials.clear(); me.materials.append(m); base[ch] = me; bpy.data.objects.remove(t)
        for i in range(n):
            ob = bpy.data.objects.new(f'let{i}', base[chars[i % len(chars)]]); bpy.context.scene.collection.objects.link(ob)
            ob.visible_shadow = False
            s.o.append((ob, rg.uniform(-95, 20), rg.uniform(-15, 48), rg.random(), rg.uniform(.6, 1.3), rg.uniform(0, 6.28), rg.uniform(.5, 1.5)))
    def update(s, f, cam, z0=770, amount=1.0):
        for ob, x, y, ph, sp, an, sc in s.o:
            life = ((f/200.)*sp+ph) % 1; h = life*125
            ob.location = (x+math.sin(an+life*7)*4+life*10, y+math.cos(an+life*5)*4, z0+h)
            k = sc*ss(life/.12)*(1-ss((life-.6)/.4))*amount
            ob.hide_render = k < .02; ob.scale = (k, k, k); face_cam(ob, cam, 25*math.sin(an+life*4))

class Birds:
    def __init__(s, n=22, seed=2, scale=1.0, col=(.02, .018, .02)):
        rg = default_rng(seed); m = material('bird', lambda t: dict(color=col, rough=1), fog=True); s.b = []
        for i in range(n):
            me = bpy.data.meshes.new('b'); me.from_pydata([(0, 0, 0), (.55, 0, .02), (-.5, 0, 0), (.1, 1.2, .3), (-.25, 1.1, .3), (.1, -1.2, .3), (-.25, -1.1, .3), (-.1, 2.1, .1), (-.1, -2.1, .1)], [], [(0, 1, 3, 4), (0, 6, 5, 1), (0, 4, 2), (0, 2, 6), (4, 3, 7), (6, 8, 5)]); me.materials.append(m)
            ob = bpy.data.objects.new('bird', me); bpy.context.scene.collection.objects.link(ob); ob.scale = (scale,)*3
            s.b.append((ob, rg.normal(size=3)*(16, 16, 5), rg.uniform(0, 6.28), rg.uniform(.8, 1.2)))
    def update(s, f, start, vel):
        yaw = math.atan2(vel[1], vel[0])
        for ob, off, ph, sp in s.b:
            t = f/30; ob.location = tuple(start[i]+off[i]*(1+.1*math.sin(t+ph))+vel[i]*t*sp for i in range(3)); ob.rotation_euler = (0, 0, yaw)
            fl = math.sin(t*11*sp+ph)*(.75 if math.sin(t*.9+ph) > -.4 else .15); v = ob.data.vertices
            for i in (3, 4, 5, 6): v[i].co.z = .75*fl
            for i in (7, 8): v[i].co.z = 1.25*fl-.35*abs(fl)
            ob.data.update()

NIGHT = dict(strength=0, night=1, stars=1, cover=.14, cloudlit=(.10, .13, .24), cloudshade=(.02, .03, .07), nightamb=(.030, .048, .115), gi=1.15)

def west_plain():
    m = material('plain', lambda t: dict(color=(.16, .12, .07), rough=1, flat=(.16, .12, .07)))
    mesh_obj('plain', [(-90000, -60000, 560), (-5400, -60000, 560), (-5400, 60000, 560), (-90000, 60000, 560)], [(0, 1, 2, 3)], [m])

def s01():
    s = bpy.context.scene; R = hero.build(); sky(); set_sky(**NIGHT); hero.set_night(6, 2.4); set_fog((.030, .050, .125), 1/8000)
    S = sun(118, 40, .75, (.45, .60, 1.0), 1.0); c = camera(34); L = Letters(); mo = moon((14500, -15800, 9100), 620, 4.5)
    for (x, y, dz, e) in [(-60, 52, 20, 26000), (-85, 48, 7, 9000), (-20, 52, 9, 9000), (-120, 42, 6, 9000), (43, 34, 8, 9000), (-160, 38, 6, 9000), (-200, 30, 8, 9000)]:
        light('POINT', (x, y+7, float(hero.zt(x, y))+dz-9), e, (1, .50, .18), .6)
    cs = [light('POINT', (x, y, float(hero.zt(x, y))+10), 7000, (1, .55, .22), 1) for x, y in ((-62, 5), (-24, -13), (25, 5), (-100, 10))]
    def up(f):
        t = f/150
        e = path([(0, (-505, 420, 852)), (150, (-262, 236, 806))], f); g = path([(0, (-40, 5, 817)), (150, (-58, 35, 789))], f)
        look(c, e, g, lens=33); L.update(f+60, c); face_cam(mo, c, -28); set_sky(cloud_off=(f*.0006, 0))
    return up
def s02():
    s = bpy.context.scene; R = hero.build(); sky(); S = sun(40, 2, 1); c = camera(33); B = Birds(26, scale=1.15)
    def up(f):
        k = clamp01(f/62); k = ss(k); n = 1-ss(f/26)
        e = path([(-10, (-262, 236, 806)), (104, (-196, 262, 797))], f, False); g = path([(-10, (-58, 35, 789)), (104, (-62, 30, 789))], f, False)
        look(c, e, g, lens=33)
        el = lerp(.5, 17, k); az = lerp(42, 78, k)
        set_sky(sun_elev=max(.5, el), sun_rot=90-az, strength=lerp(.05, .135, k), night=n, stars=n, cover=.52, tint=lerp((1.0, .52, .42), (1.0, .84, .70), k), cloudlit=lerp((.95, .34, .22), (1.0, .72, .50), k), cloudshade=lerp((.20, .12, .26), (.52, .42, .54), k), gi=1.25, cloud_off=(f*.004, f*.002), nightamb=(.03, .048, .115))
        hero.set_night(6*(1-ss(f/45)), 2.4*(1-ss(f/45))); set_fog(lerp((.22, .12, .22), (.88, .64, .52), k), 1/lerp(9000, 19000, k))
        sun(az, el, lerp(.4, 5.2, k), lerp((1, .38, .16), (1, .72, .44), k), .8, ob=S); B.update(f, (-330, 60, 806), (17, -4, 1.3))
    return up
def s07():
    """walls and towers grow out of the red hill along its spine"""
    s = bpy.context.scene; R = hero.build(); sky(); S = sun(200, 30, 3); c = camera(34); hero.set_green(.55)
    T0, T1, D = 4, 96, 26
    for ob, o, h in hero.RISE: ob['zb'] = ob.location.z
    def up(f):
        look(c, path([(0, (-560, 95, 872)), (150, (-455, 165, 842))], f), path([(0, (-60, -55, 772)), (150, (-25, -45, 774))], f), lens=33)
        for ob, o, h in hero.RISE:
            t = (f-(T0+(T1-T0)*clamp01(o)))/D
            if t <= 0: ob.hide_render = True; continue
            ob.hide_render = False; k = 1-(1-clamp01(t))**3; k *= 1+.045*math.sin(clamp01(t)*math.pi)*(t < 1); ob.scale = (1, 1, max(.02, k))
        az = 128+f*.62; el = 20+16*math.sin(f/150*math.pi)
        set_sky(sun_elev=el, sun_rot=90-az, strength=.11, night=0, stars=0, cover=.5, tint=(1, .97, .92), cloudlit=(1, .95, .88), cloudshade=(.52, .56, .70), cloud_off=(f*.016, f*.006), gi=1.05)
        hero.set_night(0); set_fog((.72, .72, .78), 1/21000); sun(az, el, 4.9, (1, .80, .57), .6, ob=S)
    return up
def s12():
    """1492: the sun drops behind the towers; seen from the Generalife side"""
    s = bpy.context.scene; R = hero.build(); west_plain(); sky(cloud_scale=3.2); S = sun(180, 3, 3); c = camera(42); B = Birds(18, 7, 1.3)
    disc = mesh_obj('sundisc', [(math.cos(a)*1, math.sin(a)*1, 0) for a in np.linspace(0, 6.2832, 64, False)], [tuple(range(64))], [material('sd', lambda t: t.n('ShaderNodeEmission', (1, .36, .08), 9), fog=False)]); disc.scale = (980,)*3
    def up(f):
        k = f/75; el = lerp(3.4, .55, ss(k)*.7+k*.3)
        look(c, path([(0, (352, -18, 838)), (75, (330, -22, 834))], f), (-140, 12, 806), lens=42)
        az = 176; d = 26000; disc.location = (c.location.x+d*math.cos(math.radians(az)), c.location.y+d*math.sin(math.radians(az)), c.location.z+d*math.tan(math.radians(el))); face_cam(disc, c)
        set_sky(sun_elev=max(.3, el*.6), sun_rot=90-az, strength=lerp(.15, .07, k), night=0, cover=.72, tint=lerp((1, .52, .36), (.95, .36, .34), k), cloudlit=lerp((1.0, .36, .14), (.75, .16, .10), k), cloudshade=lerp((.24, .11, .16), (.10, .05, .11), k), gi=1.0, cloud_off=(.3+f*.0025, 0))
        hero.set_night(lerp(.5, 2.5, k), lerp(.3, 1.2, k)); set_fog(lerp((.78, .27, .12), (.42, .11, .10), k), 1/11000); sun(az, max(1.2, el+1), lerp(3.4, .8, k), (1, .36, .13), .9, ob=S); B.update(f, (60, 40, 838), (-16, -9, 1))
    return up
def s15():
    """finale: the red one, glowing under the snow of the Sierra Nevada"""
    s = bpy.context.scene; R = hero.build(); sky(); S = sun(165, 8, 5); c = camera(34); B = Birds(24, 5, 1.1)
    def up(f):
        k = f/170
        look(c, path([(0, (-205, 214, 800)), (170, (-420, 345, 838))], f), path([(0, (-62, 38, 786)), (170, (-38, 8, 806))], f), lens=34)
        el = lerp(9, 5.2, k)
        set_sky(sun_elev=3.0, sun_rot=0, strength=.15, night=0, stars=0, cover=.62, tint=lerp((1.0, .74, .62), (1.0, .60, .58), k), cloudlit=(1.0, .50, .32), cloudshade=(.42, .26, .40), cloud_off=(.8+f*.0022, .4), gi=1.0)
        hero.set_night(lerp(.6, 2.2, k), lerp(.4, 1.6, k)); set_fog(lerp((.86, .52, .42), (.78, .40, .40), k), 1/19000); sun(168, el, 5.4, lerp((1, .50, .24), (1, .36, .16), k), .8, ob=S); B.update(f, (-215, 110, 802), (15, -3, 1.6))
    return up
SHOTS = dict(s01=(s01, 158), s02=(s02, 104), s07=(s07, 152), s12=(s12, 75), s15=(s15, 170))
