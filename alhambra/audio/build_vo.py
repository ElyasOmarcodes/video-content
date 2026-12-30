"""Splices the best take of every line onto the timeline -> audio/vo.wav + audio/words.json (word times for the captions)."""
import json, subprocess, numpy as np, os
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000
L = [l for l in json.load(open(H+'/script.json'))['lines']]
#      line: (take, line index inside the take, start on the timeline)
PLAN = dict(L1=('n2', 0, .35), L2=('n2', 1, 5.2), L3=('n2', 2, 8.5), L4=('n2', 3, 13.9), L5=('n1', 4, 15.9), L6=('r0', 1, 18.1), L7=('n3', 6, 23.5), L8=('n3', 7, 28.3), L9=('n3', 8, 31.9), L10=('n3', 9, 35.2), L11=('n3', 10, 36.85), L12=('n3', 11, 41.3), L13=('n3', 12, 48.6), L14=('n3', 13, 50.8), L15=('n3', 14, 53.4), L16=('n0', 15, 56.7), L17=('n0', 16, 59.0), L18=('n1', 17, 62.5), L19=('n1', 18, 63.7))
A = {}; W = {}
for t in {p[0] for p in PLAN.values()}:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{H}/takes/{t}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout; A[t] = np.frombuffer(raw, 'f4').copy(); W[t] = json.load(open(f'{H}/takes/{t}.align.json'))
DUR = 67.6; out = np.zeros(int(DUR*SR), 'f4'); words = []; env = lambda x: np.sqrt(np.convolve(x**2, np.ones(960)/960, 'same'))
seg = {}
for l in L:
    t, i, at = PLAN[l['id']]; w = [x for x in W[t] if x['line'] == i]; a = A[t]; s, e = w[0]['s'], w[-1]['e']; nx = [x['s'] for x in W[t] if x['line'] == i+1]; pv = [x['e'] for x in W[t] if x['line'] == i-1]
    lim = min(nx[0]-.06 if nx else len(a)/SR, e+.75); en = env(a[int(e*SR):int(lim*SR)]); q = np.where(en < .004)[0]; e2 = e+(q[0]/SR if len(q) else lim-e)+.05; e2 = min(e2, lim)
    b = s-.14; eb = env(a[int(max(0, s-.35)*SR):int(s*SR)]); q = np.where(eb < .004)[0]; b = max(max(0, s-.35)+(q[-1]/SR if len(q) else .2)-.02, pv[-1]+.08 if pv else 0); b = min(b, s-.03)
    x = a[int(b*SR):int(e2*SR)].copy(); n = int(.012*SR); m = int(.05*SR); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); v = x[np.abs(x) > .02]; seg[l['id']] = (x, at-(s-b), float(np.sqrt(np.mean(v**2)))); d = at-s
    words += [dict(id=l['id'], w=k['w'], s=round(k['s']+d, 3), e=round(k['e']+d, 3)) for k in w]
ref = np.median([v[2] for v in seg.values()])
for k, (x, at, r) in seg.items():
    g = np.clip(ref/r, .8, 1.25); i = max(0, int(at*SR)); out[i:i+len(x)] += x*g; print(k, round(at, 2), round(at+len(x)/SR, 2), 'gain', round(g, 2))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'highpass=f=70,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=140:makeup=2,alimiter=limit=.89', '-c:a', 'pcm_s16le', H+'/vo.wav'], input=out.tobytes(), check=True)
json.dump(words, open(H+'/words.json', 'w'), ensure_ascii=False, indent=0)
