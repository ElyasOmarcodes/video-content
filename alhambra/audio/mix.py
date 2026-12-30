"""Sound design + mix. Writes stems: sfx.wav, music.wav (ducked under the voice) and mix.wav for checking."""
import numpy as np, subprocess, os
from scipy.signal import butter, sosfilt, oaconvolve as fftconvolve
from scipy.ndimage import uniform_filter1d, maximum_filter1d
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 67.6; N = int(DUR*SR); C = {}
def load(p, ch=2):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout; return np.frombuffer(r, 'f4').reshape(-1, ch).astype('f8')
def src(n):
    if n not in C: C[n] = load(f'{H}/sfx/{n}.mp3')
    return C[n]
db = lambda x: 10**(x/20); out = np.zeros((N, 2)); rg = np.random.default_rng(1)
ir = rg.normal(size=(int(2.4*SR), 2))*np.exp(-np.arange(int(2.4*SR))/SR*2.6)[:, None]; ir = sosfilt(butter(2, [180, 5200], 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir**2).sum(0))
def put(n, at, a=0, d=None, lv=-30, fi=.05, fo=.2, kind='bed', lo=None, hi=None, wet=0, pan=0, rate=1.0, env=None):
    """lv: target RMS dB for beds, peak dB for hits; at: timeline time where source time `a` lands"""
    x = src(n)[int(a*SR):]; 
    if rate != 1: i = np.arange(0, len(x)-1, rate); k = i.astype(int); x = x[k]+(x[k+1]-x[k])*(i-k)[:, None]
    d = d or len(x)/SR; m = int(d*SR)
    if kind == 'bed' and len(x) < m:     # loop with a crossfade
        xf = int(.6*SR); y = x.copy()
        while len(y) < m: t = np.linspace(0, 1, xf)[:, None]; y = np.vstack([y[:-xf], y[-xf:]*np.sqrt(1-t)+x[:xf]*np.sqrt(t), x[xf:]])
        x = y
    x = x[:m].copy()
    if lo or hi: x = sosfilt(butter(2, [lo, hi] if lo and hi else (lo or hi), 'band' if lo and hi else ('high' if lo else 'low'), fs=SR, output='sos'), x, axis=0)
    r = np.sqrt(np.mean(x**2))+1e-9 if kind == 'bed' else np.abs(x).max()+1e-9; x *= db(lv)/r
    t = np.arange(len(x))/SR; x *= np.clip(t/max(fi, 1e-3), 0, 1)[:, None]*np.clip((len(x)/SR-t)/max(fo, 1e-3), 0, 1)[:, None]
    if env: x *= np.interp(t, [e[0] for e in env], [db(e[1]) for e in env])[:, None]
    if wet: w = fftconvolve(x, ir, axes=0); q = np.zeros_like(w); q[:len(x)] = x*(1-wet*.5); x = q+w*wet
    x = x*np.array([1-max(0, pan), 1+min(0, pan)]); x = x*(db(-2.5) if kind == 'hit' else 1)*(1-.45*wet); i = int(at*SR); j = max(0, -i); i = max(0, i); e = min(N, i+len(x)-j)
    if e > i: out[i:e] += x[j:j+e-i]
hit = dict(kind='hit', fi=.002, fo=.3)   # peak-normalised one-shots
# s01 night over the palace, the letters rise
put('crickets', 0, 1, 5.6, -34, .05, .9); put('night', 0, 0, 5.6, -38, .05, .9, lo=120); put('hf-impact-bass-1', 0.0, lv=-13, wet=.35, **hit); put('hf-sparkle', 1.0, lv=-24, wet=.7, **hit); put('glass', 2.62, .15, 3.5, -27, wet=.8, rate=.5, **hit); put('hf-sparkle', 3.7, lv=-24, wet=.7, rate=.8, **hit)
# s02 dawn
put('hf-whoosh-cinematic', 4.0, .6, 3.2, -20, .3, .8, 'hit', wet=.2); put('birds2', 4.9, 1, 3.9, -31, .5, .7, lo=700); put('swallows', 5.4, .3, 3.0, -35, .4, .9, lo=900, pan=.4)
# s03 1238
put('hf-whoosh', 8.12, lv=-22, wet=.2, **hit); put('desert', 8.0, 0, 7.9, -32, .4, .5, lo=140); put('hf-impact-bass-2', 9.84, lv=-13, wet=.25, **hit); put('snort', 10.3, 1.0, 1.9, -25, pan=-.25, wet=.12, **hit); put('jingle', 8.3, 0, 5.3, -33, .3, .5, pan=-.2, lo=500)
for i in range(12): put('hf-pop', 8.64+1.2*(1-(1-i/12)**1.6), lv=-33, rate=1.5, **hit)          # tick: the years run back to 1238
for i in range(10): put('hf-pop', 29.66+i*.115, lv=-34, rate=1.5+.05*i, **hit)                    # tick: 124 columns
for i in range(9): put('hf-pop', 37.0+i*.1, lv=-34, rate=1.6+.05*i, **hit)
put('hf-whoosh-short', 5.33, lv=-26, wet=.4, **hit); put('hf-sparkle', 5.75, lv=-25, wet=.6, **hit)
# s04 dry channel
put('debris', 13.7, .5, 2.0, -27, .05, .3, 'hit', lo=300); put('hf-whoosh-short', 13.5, lv=-24, **hit)
# s05-s06 water
put('flood', 15.35, .2, 2.9, -20, .5, .7, lo=90, env=[(0, -8), (.35, 0), (2, -2), (2.9, -8)]); put('stream', 15.6, 1, 7.8, -30, .4, .8, lo=200); put('hf-impact-bass-1', 15.68, lv=-16, wet=.2, **hit); put('hf-whoosh-cinematic', 16.9, .8, 2.4, -21, .2, .8, 'hit'); put('hf-riser', 17.9, 5.0, 4.45, -20, 1.2, .1, 'hit'); put('hf-sparkle', 22.25, lv=-19, wet=.6, **hit); put('birds2', 22.0, 9, 2.6, -31, .5, .9, lo=700); put('fast', 19.5, 0, 4.0, -33, .8, .8, lo=300)
# s07 towers rise
put('hf-whoosh', 23.05, lv=-21, wet=.2, **hit); put('rumble', 23.2, 1.5, 4.9, -25, .5, .9, lo=45, hi=1600)
for i, (t, a, l) in enumerate(((23.55, .25, -18), (24.35, 2.6, -21), (24.95, 6.6, -20), (25.75, .25, -16), (26.35, 2.6, -20), (26.9, 8.4, -17))): put('rock', t, a, .95, l, kind='hit', fi=.002, fo=.4, wet=.3, pan=(-.4, .35, -.1, .3, -.3, 0)[i], hi=4200, rate=(.85, 1, .92, .8, 1.05, .78)[i])
put('ram', 27.05, .35, 1.0, -17, kind='hit', fi=.002, fo=.6, wet=.4, rate=.8); put('hf-whoosh-cinematic', 27.3, .9, 1.9, -23, .2, .6, 'hit')
# s08-s09 courtyard
put('fountain', 27.9, 0, 4.2, -33, .5, .5, lo=250); put('birds2', 28.1, 4, 6.8, -36, .5, .7, lo=900, wet=.35); put('fountain', 31.6, 5, 3.6, -26, .25, .6, lo=200); put('hf-whoosh', 31.42, lv=-22, wet=.2, **hit); put('stream', 31.7, 12, 3.3, -31, .3, .6, lo=500); put('hf-pop', 30.80, lv=-23, wet=.3, **hit); put('hf-pop', 32.08, lv=-23, wet=.3, **hit)
# s10 dome
put('hf-whoosh-cinematic', 34.1, .8, 2.4, -22, .3, .8, 'hit', wet=.3); put('glass', 35.2, .15, 4, -25, wet=.9, rate=.5, **hit); put('hf-sparkle', 35.9, lv=-24, wet=.9, rate=.7, **hit); put('genie', 36.6, .4, 4.2, -30, .8, 1.2, lo=300, wet=.5); put('hf-sparkle', 37.45, lv=-21, wet=.8, **hit); put('glass', 37.3, 9.0, 3, -25, wet=.9, rate=.75, **hit); put('hf-sparkle', 39.9, lv=-22, wet=.9, rate=.85, **hit)
# s11 January 1492
put('winter', 40.75, 2, 4.9, -26, .5, .6, lo=90); put('hf-impact-bass-2', 41.52, lv=-12, wet=.45, **hit); put('rumble', 41.0, 5, 7.6, -29, .6, .8, hi=900)
put('fire', 44.95, 0, 3.4, -36, .3, .4, lo=300); put('hf-whoosh', 44.85, lv=-23, wet=.2, **hit); put('metal', 46.04, .78, .55, -14, kind='hit', fi=.002, fo=.35, wet=.35, lo=350, rate=.9); put('ram', 46.05, .35, .5, -20, kind='hit', fi=.002, fo=.35, hi=320); put('coins', 46.10, 1.45, .6, -26, kind='hit', fi=.002, fo=.4, wet=.4, lo=900, rate=.8); put('hf-whoosh-short', 47.55, lv=-27, wet=.5, rate=.6, **hit)
# s12 sunset, s13 exiles
put('hf-impact-bass-1', 48.18, lv=-13, wet=.5, rate=.8, **hit); put('steady', 48.0, 0, 5.3, -31, .5, .6, lo=120); put('swallows', 48.6, 4, 2.0, -36, .3, .8, lo=900, wet=.4); put('horses2', 50.3, 0, 3.0, -29, .4, .6, lo=120, wet=.1); put('jingle', 50.4, 8, 2.8, -36, .3, .6, lo=600); put('whinny', 52.0, .7, 1.6, -31, wet=.55, pan=.35, **hit)
# s14 the motto
put('hf-whoosh-cinematic', 52.3, .8, 2.6, -22, .3, .8, 'hit', wet=.4); put('fire', 53.2, 0, 9.0, -41, .5, .8, lo=300); put('hf-riser', 54.6, 7.4, 2.05, -25, .6, .05, 'hit')
for t, r, l in ((56.70, .5, -21), (57.12, .56, -21), (57.82, .63, -20), (58.10, .5, -17)): put('glass', t, .15, 5, l, kind='hit', fi=.002, fo=2, wet=.9, rate=r)
put('hf-impact-bass-2', 58.10, lv=-15, wet=.5, rate=.85, **hit)
# s15 the question
put('hf-whoosh-cinematic', 61.4, .8, 2.4, -21, .3, .8, 'hit', wet=.3); put('steady', 62.0, 2, 5.6, -34, .5, 1.2, lo=120); put('swallows', 62.4, .3, 4.5, -35, .4, 1.2, lo=900, wet=.3); put('hf-impact-bass-1', 63.68, lv=-13, wet=.4, **hit); put('hf-pop', 65.05, lv=-19, wet=.1, **hit)
sfx = out.copy()
vo = load(H+'/vo.wav', 1)[:, 0]; vo = np.pad(vo, (0, max(0, N-len(vo))))[:N]
mu = load(H+'/music/score.mp3')[:N]; mu = np.pad(mu, ((0, max(0, N-len(mu))), (0, 0))); t = np.arange(N)/SR
lv = 10*np.log10(uniform_filter1d((mu**2).mean(1), int(2.5*SR))+1e-9); ref = np.median(lv[lv > -50]); mu *= db(np.clip((ref-lv)*.55, -7, 7))[:, None]      # gentle leveller: keeps the arc, tames the extremes
e = np.sqrt(np.maximum(uniform_filter1d(vo**2, 4800), 0)); act = (e > .012).astype(float); k = int(.35*SR); act = uniform_filter1d(uniform_filter1d(act, k//2), k//2); mu *= db(-8*np.clip(act*1.4, 0, 1))[:, None]
mu = sosfilt(butter(2, 45, 'high', fs=SR, output='sos'), mu, axis=0); mu *= db(-17.5)/(np.sqrt(np.mean(mu[int(24*SR):int(44*SR)]**2))+1e-9)*db(-6)
mu *= np.interp(t, [0, .1, 40.9, 41.5, 44, 46, 53, 56.4, 56.65, 58.8, 60, 65.4, 67.5], [.8, 1, 1, .75, .75, .85, .85, .7, .35, .5, .9, 1, 0])[:, None]
fade = np.clip((DUR-.05-t)/1.2, 0, 1)[:, None]; sfx *= fade
def lim(x, c=.89):
    pk = np.abs(x).max(1); w = int(.008*SR); g = np.minimum(1, c/np.maximum(maximum_filter1d(pk, w), 1e-6)); g = uniform_filter1d(g, w); return x*g[:, None]
def save(n, x): subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', f'{H}/{n}.wav'], input=x.astype('f4').tobytes(), check=True)
V = np.stack([vo, vo], 1); save('sfx', lim(sfx, .7)); save('music', lim(mu, .7)); save('mix', lim(V+sfx+mu)); save('mix_nomusic', lim(V+sfx))
R = lambda x: 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
for a, b in ((0, 5), (5, 8.2), (8.2, 13.6), (13.6, 18), (18, 23), (23, 28), (28, 35), (35, 41), (41, 45), (45, 48.2), (48.2, 53), (53, 56.6), (56.6, 62), (62, 67.5)): s = slice(int(a*SR), int(b*SR)); print(f'{a:5}-{b:5}  vo {R(V[s]):6.1f}  sfx {R(sfx[s]):6.1f}  music {R(mu[s]):6.1f}')
