"""Torn-paper edge: PNG strip + matching jagged outline (JSON) used by the tear transition."""
import numpy as np, cv2, json, sys, os
H = os.path.dirname(os.path.abspath(__file__)); w, h = 300, 2200; rg = np.random.default_rng(1238)
def rough(n, octs, amp, seed):
    g = np.random.default_rng(seed); y = np.zeros(n); x = np.arange(n)
    for o in range(octs): k = 3*2**o; y += np.interp(x, np.linspace(0, n, k+1), g.uniform(-1, 1, k+1))*amp*.62**o
    return y
L = 120+rough(h, 8, 30, 5); R = 196+rough(h, 9, 26, 9)       # left = picture side (outline used for the clip), right = fibrous white side
xx = np.arange(w)[None].repeat(h, 0).astype('f4'); a = np.clip(xx-L[:, None], 0, 1)*np.clip(R[:, None]-xx, 0, 1)
t = (xx-L[:, None])/np.maximum(R-L, 8)[:, None]; n = cv2.GaussianBlur(rg.normal(0, 1, (h, w)).astype('f4'), (0, 0), 1.1)*2.2+cv2.GaussianBlur(rg.normal(0, 1, (h, w)).astype('f4'), (0, 0), 5)*5
v = np.clip(.93+.045*n-.16*np.clip(1-t*4, 0, 1)-.10*np.clip(t*3-2, 0, 1), 0, 1); rgb = np.stack([v*.93, v*.965, v], 2)       # BGR, warm white
sh = cv2.GaussianBlur((a > .5).astype('f4'), (0, 0), 16); sh = np.roll(sh, 14, 1)*.62; A = a+(1-a)*sh; C = rgb*(a/np.maximum(A, 1e-4))[..., None]
os.makedirs(H+'/assets', exist_ok=True); cv2.imwrite(H+'/assets/tear.png', (np.dstack([C, A])*255).clip(0, 255).astype('u1')); json.dump([[int(L[y]+10), int(y)] for y in range(0, h, 20)], open(H+'/assets/tear.json', 'w'))
