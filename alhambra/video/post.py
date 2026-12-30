"""Rendered frames -> graded 1080x1920 30 fps clip.   python post.py SHOT FRAMES_DIR OUT_DIR [count]
Missing in-between frames (shots rendered on twos) are built with bidirectional optical flow."""
import cv2, numpy as np, sys, os, glob, subprocess
shot, src, dst = sys.argv[1:4]; cv2.setNumThreads(1); W, H = 1080, 1920
F = {int(p[-8:-4]): p for p in glob.glob(f'{src}/{shot}_[0-9][0-9][0-9][0-9].jpg')}; last = max(F); N = int(sys.argv[4]) if len(sys.argv) > 4 else last+1
# look: contrast, saturation, warmth, bloom, vignette, lift
L = dict(s01=(1.10, 1.12, .00, .55, .30, 0), s02=(1.10, 1.14, .02, .40, .26, 0), s03=(1.10, 1.12, .02, .32, .28, 0), s04=(1.10, 1.08, .02, .25, .26, 0), s05=(1.10, 1.12, .00, .32, .26, 0), s06=(1.12, 1.14, .02, .30, .28, 0),
         s07=(1.10, 1.12, .02, .32, .26, 0), s08=(1.08, 1.12, .02, .45, .24, 0), s09=(1.09, 1.12, .02, .42, .26, 0), s10=(1.10, 1.12, .02, .50, .28, 0), s11a=(1.10, 1.00, -.02, .30, .32, 0), s11b=(1.03, 1.08, .01, .40, .26, 0),
         s12=(1.06, 1.12, .02, .50, .22, 1.5), s13=(1.10, 1.12, .02, .45, .30, 0), s14=(1.10, 1.10, .01, .60, .32, 0), s15=(1.12, 1.14, .01, .50, .30, 0))[shot]
h0, w0 = cv2.imread(F[last]).shape[:2]; yy, xx = np.mgrid[0:h0, 0:w0].astype('f4'); r = np.sqrt(((xx-w0/2)/(w0*.72))**2+((yy-h0/2)/(h0*.62))**2); VIG = cv2.merge([1-L[4]*np.clip(r-.35, 0, 1.2)**1.7]*3)
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setUseSpatialPropagation(True); cache = {}
def load(i):
    if i not in cache:
        cache[i] = cv2.imread(F[i])
        for k in [k for k in cache if k < i-3]: del cache[k]
    return cache[i]
def warp(im, fl): h, w = fl.shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype='f4'), np.arange(h, dtype='f4')); return cv2.remap(im, gx+fl[..., 0], gy+fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def between(a, b, t):
    A, B = load(a), load(b); sz = (A.shape[1]//2, A.shape[0]//2); ga, gb = (cv2.resize(cv2.cvtColor(q, 6), sz, interpolation=cv2.INTER_AREA) for q in (A, B)); f, g = (cv2.resize(dis.calc(*q, None), (A.shape[1], A.shape[0]))*2 for q in ((ga, gb), (gb, ga)))
    fm, gm = warp(f, -t*f), warp(g, -(1-t)*g)                               # flow splatted roughly to time t
    a1, b1 = warp(A, -t*fm).astype('f4'), warp(B, -(1-t)*gm).astype('f4')
    h, w = f.shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype='f4'), np.arange(h, dtype='f4')); inside = lambda d: cv2.GaussianBlur(((gx+d[..., 0] >= 1) & (gx+d[..., 0] <= w-2) & (gy+d[..., 1] >= 1) & (gy+d[..., 1] <= h-2)).astype('f4'), (0, 0), 2)**4
    ea, eb = np.abs(fm+warp(g, f*(1-t))).sum(2), np.abs(gm+warp(f, g*t)).sum(2); wa, wb = (1-t)*np.exp(-ea*.6)+1e-3, t*np.exp(-eb*.6)+1e-3; wa, wb = wa*inside(-t*fm)+1e-6, wb*inside(-(1-t)*gm)+1e-6; w = cv2.GaussianBlur(wa/(wa+wb), (0, 0), 1.5)[..., None]     # what leaves the frame comes only from the other side
    return np.clip(a1*w+b1*(1-w), 0, 255).astype('u1')
def frame(i):
    i = min(i, last)
    if i in F: return load(i)
    a = max(k for k in F if k < i); b = min(k for k in F if k > i); return between(a, b, (i-a)/(b-a))
v = np.arange(256)/255; k = L[0]*1.9-1.0; TONE = np.clip(v+k*.42*v*(1-v)*(2*v-1)*1.6, 0, 1).astype('f4'); lw = np.array([.114, .587, .299]); M = (np.diag([1-L[2]*1.6, 1, 1+L[2]*1.6])@(np.eye(3)*L[1]+(1-L[1])*lw[None].repeat(3, 0))).astype('f4')
def grade(im, i):     # soft S curve -> saturation/warmth -> highlight bloom -> vignette; upscale, sharpening and grain happen in ffmpeg
    if L[5]:          # lift dark areas by a blurred mask, so the sky keeps its colour
        m = cv2.GaussianBlur(cv2.resize(cv2.cvtColor(im, 6), (w0//4, h0//4), interpolation=cv2.INTER_AREA), (0, 0), 6).astype('f4')/255; m = 1+L[5]*np.clip(1-m*2.2, 0, 1)**1.5
        im = cv2.convertScaleAbs(cv2.multiply(im.astype('f4'), cv2.merge([cv2.resize(m, (w0, h0))]*3)))
    x = cv2.transform(cv2.LUT(im, TONE), M); sm = cv2.resize(x, (w0//4, h0//4), interpolation=cv2.INTER_AREA); hl = np.clip(sm-.62, 0, 1)*1.5
    g = np.clip(cv2.GaussianBlur(hl, (0, 0), 5)+cv2.GaussianBlur(hl, (0, 0), 19)*.8, 0, 1)*L[3]; x = 1-cv2.multiply(1-np.clip(x, 0, 1), 1-cv2.resize(g, (w0, h0))); return cv2.convertScaleAbs(cv2.multiply(x, VIG), alpha=255)
FINISH = f'scale={W}:{H}:flags=lanczos:out_color_matrix=bt709:out_range=tv,unsharp=5:5:0.75:3:3:0,noise=c0s=5:c0f=t'
if __name__ == '__main__':
    if len(sys.argv) > 5:     # stills for checking: post.py SHOT SRC DST COUNT f1,f2
        for i in map(int, sys.argv[5].split(',')): cv2.imwrite(f'{dst}/{shot}_g{i:04d}.jpg', grade(frame(i), i))
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w0}x{h0}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-g', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', FINISH, '-movflags', '+faststart', f'{dst}/{shot}.part.mp4'], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(grade(frame(i), i).tobytes())
    p.stdin.close(); p.wait(); os.replace(f'{dst}/{shot}.part.mp4', f'{dst}/{shot}.mp4'); print(shot, N, 'frames', os.path.getsize(f'{dst}/{shot}.mp4')//1024, 'KB')
