"""farm.py assets            : upload the heavy files (models, textures) as a private dataset
farm.py go NAME shot[@fps/n] ... : render whole shots on the GPU kernel; the light files (js, html) travel inside the script"""
import sys,os,io,tarfile,base64,json,subprocess as sp,time
R=os.path.dirname(os.path.abspath(__file__)); F=R+'/w'; K=R+'/kg'; DS='elyasomar/film-wt-assets'
E={**os.environ,'KAGGLE_USERNAME':'x','KAGGLE_KEY':'0123456789abcdef0123456789abcdef'}
kg=lambda *a,**k:sp.run(['kaggle',*a],env=E,capture_output=True,text=True,**k)
LIGHT=('.js','.html','.json')
def assets(first=False):
    d=K+'/assets'; os.makedirs(d,exist_ok=True); n=0
    with tarfile.open(d+'/film.tar','w') as t:
        for top in ('lib','ph','tex','hdr','fonts'):
            for r,_,fs in os.walk(F+'/'+top,followlinks=True):
                for f in fs:
                    p=os.path.join(r,f)
                    if f.endswith(('.js','.ttf','.bin','.glb','.jpg','.png','.hdr','.gltf','.bin','.json')): t.add(os.path.realpath(p),os.path.relpath(p,F)); n+=1
    json.dump({'title':'film-wt-assets','id':DS,'licenses':[{'name':'other'}]},open(d+'/dataset-metadata.json','w')); print(n,os.path.getsize(d+'/film.tar')>>20,'MB')
    r=kg('datasets','create','-p',d) if first else kg('datasets','version','-p',d,'-m','u','-d'); print((r.stdout+r.stderr)[-300:])
def go(name,shots,w=1080,h=1920):
    b=io.BytesIO()
    with tarfile.open(fileobj=b,mode='w:gz') as t:
        for r,_,fs in os.walk(F):
            if any(k in r for k in ('/ph','/tex','/lib','/fonts','/hdr')): continue
            for f in fs:
                if f.endswith(LIGHT) and not f.startswith(('labels','over')): p=os.path.join(r,f); t.add(p,os.path.relpath(p,F))
    d=f'{K}/{name}'; os.makedirs(d,exist_ok=True); s=open(R+'/worker.py').read().replace('@@TAR@@',base64.b64encode(b.getvalue()).decode()).replace('@@JOB@@',json.dumps(dict(shots=shots,w=w,h=h,par=3))); open(d+'/run.py','w').write(s)
    json.dump({"id":f"elyasomar/film-wt-{name}","title":f"film-wt-{name}","code_file":"run.py","language":"python","kernel_type":"script","is_private":True,"enable_gpu":True,"enable_internet":True,"machine_shape":"NvidiaTeslaT4","dataset_sources":[DS],"competition_sources":[],"kernel_sources":[]},open(d+'/kernel-metadata.json','w')); r=kg('kernels','push','-p',d,'--accelerator','NvidiaTeslaT4'); print(len(s)>>10,'KB',(r.stdout+r.stderr)[-200:])
def log(name,sec=10):
    try: o=sp.run(['kaggle','kernels','logs','-f',f'elyasomar/film-wt-{name}'],env=E,capture_output=True,timeout=sec).stdout
    except sp.TimeoutExpired as e: o=e.stdout or b''
    print('\n'.join(l for l in o.decode(errors='replace').replace('\\n','\n').splitlines() if 'Warning' not in l)[-2500:]); print(kg('kernels','status',f'elyasomar/film-wt-{name}').stdout)
def get(name): d=f'{K}/{name}/out'; os.makedirs(d,exist_ok=True); r=kg('kernels','output',f'elyasomar/film-wt-{name}','-p',d,'-o'); print((r.stdout+r.stderr)[-300:]); print(os.listdir(d))
a=sys.argv
dict(assets=lambda:assets(len(a)>2),go=lambda:go(a[2],a[3:]),log=lambda:log(a[2],int(a[3]) if len(a)>3 else 10),get=lambda:get(a[2]))[a[1]]()
