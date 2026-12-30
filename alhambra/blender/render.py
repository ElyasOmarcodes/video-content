"""blender/bpy entry:  python render.py -- SHOT frames(a-b[/step] or list) OUTDIR pct spp"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
def registry():
    R = {}
    for m in ('shots_hero', 'shots_field', 'shots_valley', 'shots_court', 'shots_dome', 'shots_key', 'shots_wall'):
        if os.path.exists(os.path.join(HERE, m+'.py')): R.update(__import__(m).SHOTS)
    return R
def gpu(s):
    d = os.environ.get('CYCLES_GPU')          # OPTIX or CUDA; unset = CPU
    if not d: return
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = d; p.get_devices()
    for x in p.devices: x.use = x.type == d
    s.cycles.device = 'GPU'; s.cycles.denoising_use_gpu = True; print('DEVICES', [(x.name, x.type) for x in p.devices if x.use], flush=True)
def main():
    a = sys.argv[sys.argv.index('--')+1:]; shot, fr, out, pct, spp = a[0], a[1], a[2], int(a[3]), int(a[4])
    s = reset(spp, pct=pct); gpu(s); fn, n = registry()[shot]
    if '-' in fr:
        r, _, st = fr.partition('/'); lo, hi = r.split('-'); F = list(range(int(lo), min(n-1, int(hi or n-1))+1, int(st or 1)))
    else: F = [int(x) for x in fr.split(',')]
    t = time.time(); up = fn(); print('BUILD', shot, round(time.time()-t, 1), flush=True); os.makedirs(out, exist_ok=True)
    for f in F:
        p = f'{out}/{shot}_{f:04d}.jpg'
        if os.path.exists(p): continue
        t = time.time(); up(f); s.frame_current = f; s.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', shot, f, round(time.time()-t, 1), flush=True)
main()
