"""python -I ph.py [res] kind:name ... : Poly Haven (CC0) models, textures and skies into ../../wt/w/ph"""
import sys,json,os,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as TP
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'w/ph')
def get(url): return u.urlopen(u.Request(url,headers={'User-Agent':'asset-fetch/1.0'}),timeout=90).read()
def save(p,url):
    if not os.path.abspath(p).startswith(O): raise ValueError(p)
    if os.path.exists(p): return 0
    os.makedirs(os.path.dirname(p),exist_ok=True); d=get(url); open(p+'.t','wb').write(d); os.rename(p+'.t',p); return len(d)
def one(a):
    try:
        k,n=a.split(':'); r='1k'
        if '@' in n: n,r=n.split('@')
        f=json.loads(get('https://api.polyhaven.com/files/'+n)); jobs=[]
        if k=='m':
            g=f['gltf'][r]['gltf']; jobs=[(f'{O}/{n}/{n}.gltf',g['url'])]+[(f'{O}/{n}/{p}',v['url']) for p,v in g['include'].items()]
        elif k=='t':
            r=r if '@' in a else '2k'
            for q,s in (('Diffuse','c'),('nor_gl','n'),('arm','a')):
                if q in f: jobs.append((f'{O}/t/{n}_{s}.jpg',f[q][r]['jpg']['url']))
        else: jobs=[(f'{O}/{n}.hdr',f['hdri'][r]['hdr']['url'])]
        return a,sum(save(*j) for j in jobs)//1000
    except Exception as e: return a,'ERR '+repr(e)[:120]
with TP(12) as p:
    for r in p.map(one,sys.argv[1:]): print(*r)
