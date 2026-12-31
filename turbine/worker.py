import subprocess as sp,os,time,json,base64,io,tarfile,glob,threading,sys
T0=time.time(); say=lambda *a:print(round(time.time()-T0),*a,flush=True); J=json.loads('''@@JOB@@'''); W=J['w'];H=J['h']; R='/tmp/film'; os.makedirs(R,exist_ok=True)
os.makedirs('/usr/share/glvnd/egl_vendor.d',exist_ok=True); json.dump({"file_format_version":"1.0.0","ICD":{"library_path":"/usr/local/nvidia/lib64/libEGL_nvidia.so.0"}},open('/usr/share/glvnd/egl_vendor.d/10_nvidia.json','w'))
os.environ['LD_LIBRARY_PATH']='/usr/local/nvidia/lib64:'+os.environ.get('LD_LIBRARY_PATH','')
p=sp.Popen('pip install -q playwright 2>&1 | tail -1; playwright install --with-deps chromium 2>&1 | tail -1',shell=True)
src=glob.glob('/kaggle/input/**/film.tar',recursive=True)
if src: tarfile.open(src[0]).extractall(R)
else:
    g=[x for x in glob.glob('/kaggle/input/**/tex',recursive=True)]; say('unpacked by kaggle',g); sp.run(f'cp -rs {os.path.dirname(g[0])}/. {R}/',shell=True)
tf=tarfile.open(fileobj=io.BytesIO(base64.b64decode('@@TAR@@')))
for m in tf.getmembers():
    if m.isfile():
        q=os.path.join(R,m.name); os.makedirs(os.path.dirname(q),exist_ok=True)
        if os.path.lexists(q): os.remove(q)
        open(q,'wb').write(tf.extractfile(m).read())
say('assets',len(glob.glob(R+'/**',recursive=True))); p.wait(); say('browser')
sp.Popen(['python3','-m','http.server','8123','--bind','127.0.0.1','--directory',R],stdout=sp.DEVNULL,stderr=sp.DEVNULL); time.sleep(1)
open('/tmp/one.py','w').write('''
import sys,base64,time,subprocess as sp,json,os
from playwright.sync_api import sync_playwright
W,H,k,n=map(int,sys.argv[1:5]); shots=sys.argv[5:]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist','--no-sandbox','--disable-dev-shm-usage','--js-flags=--max-old-space-size=8192'])
    for s in shots:
        s,_,o=s.partition('@'); q,_,rng=o.partition(':'); q=int(q or 14); g=b.new_page(viewport=dict(width=W,height=H)); g.on('pageerror',lambda e:print('ERR',s,e,flush=True)); t=time.time()
        try:
            g.goto(f'http://127.0.0.1:8123/shot.html?s={s}&lab=0&w={W}&h={H}&n={q}'); g.wait_for_function('window.done',timeout=240000); L=g.evaluate('window.len'); N=round(L*30); a,z=(map(int,rng.split('-')) if rng else (0,N)); print(s,'gpu',g.evaluate("(()=>{const x=document.createElement('canvas').getContext('webgl2'),e=x.getExtension('WEBGL_debug_renderer_info');return x.getParameter(e.UNMASKED_RENDERER_WEBGL)})()"),'load',round(time.time()-t,1),flush=True); d=f'/tmp/fr/{s}'; os.makedirs(d,exist_ok=True); t=time.time(); c=0
            for i in range(a+k,z,n):
                open(f'{d}/{i:05d}.jpg','wb').write(base64.b64decode(g.evaluate(f'window.frame({i}/30,.985)'))); c+=1
                if k==0 and c%max(1,((z-a)//n)//20)==0: print('PROGRESS',s,round(100*c/((z-a)/n)),'%',flush=True)
            print(s,'part',k,c,'frames',round((time.time()-t)/max(c,1)*1000),'ms',flush=True)
        except Exception as e: print('FAIL',s,str(e)[:400],flush=True)
        g.close()
    b.close()
''')
P=int(J.get('par',2)); ps=[sp.Popen(['python3','/tmp/one.py',str(W),str(H),str(k),str(P),*J['shots']]) for k in range(P)]
for i in range(3): time.sleep(20); say(sp.run('nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader; uptime',shell=True,capture_output=True,text=True).stdout)
for x in ps: x.wait()
for s in J['shots']:
    s=s.partition('@')[0]; fs=sorted(glob.glob(f'/tmp/fr/{s}/*.jpg'))
    if fs: r=sp.run(f"ffmpeg -y -loglevel error -framerate 30 -start_number {int(fs[0][-9:-4])} -i /tmp/fr/{s}/%05d.jpg -c:v libx264 -preset fast -crf 6 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709:out_range=tv /kaggle/working/{s}.mp4",shell=True,capture_output=True,text=True); say(s,len(fs),r.stderr[-200:],os.path.getsize(f'/kaggle/working/{s}.mp4')>>10,'KB')
say('ALL DONE')
