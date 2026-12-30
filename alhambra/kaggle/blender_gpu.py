"""submit.py slot 'shot:a-b;shot:a-b' pct spp  -> pushes a private CPU kernel"""
import sys,base64,io,tarfile,json,os,subprocess,glob
slot,jobs,pct,spp=sys.argv[1:5]; P='/home/user/video-content/alhambra'
b=io.BytesIO(); t=tarfile.open(fileobj=b,mode='w:gz')
for f in glob.glob(P+'/blender/*.py'): t.add(f,'blender/'+os.path.basename(f))
for f in glob.glob(P+'/data/*'):
    if os.path.isfile(f) and os.path.getsize(f)<20000: t.add(f,'data/'+os.path.basename(f))
t.close()
src=f'''import subprocess,base64,time,os,glob,tarfile,io,sys
def sh(c): 
    r=subprocess.run(c,shell=True,capture_output=True,text=True); print(c[:120],r.returncode,r.stdout[-1500:],r.stderr[-800:],flush=True)
t=time.time(); sh("nproc; grep -m1 'model name' /proc/cpuinfo; find /kaggle/input | head -20")
sh("cd /tmp && wget -q https://download.blender.org/release/Blender5.1/blender-5.1.2-linux-x64.tar.xz && tar xf blender-5.1.2-linux-x64.tar.xz && mv blender-5.1.2-linux-x64 bl && ls /tmp/bl | head -5")
sh("/tmp/bl/5.1/python/bin/python3* -m pip install -q --target /tmp/pylib --no-deps shapely mapbox_earcut scipy pillow")
sh("mkdir -p /tmp/w && cd /tmp/w && f=$(find /kaggle/input -name data.tgz | head -1); if [ -n \\"$f\\" ]; then tar xzf $f; else d=$(dirname $(find /kaggle/input -name terrain.npz | head -1)); cp -r $d/.. /tmp/w/; fi; ls /tmp/w /tmp/w/*")
tarfile.open(fileobj=io.BytesIO(base64.b64decode(B))).extractall('/tmp/w')
print('setup',time.time()-t,flush=True)
import threading,queue
sh("nvidia-smi -L"); Q=queue.Queue(); [Q.put(j) for j in {jobs.split(";")!r}]
def work(g):
    while True:
        try: j=Q.get_nowait()
        except queue.Empty: return
        s,f=j.split(':')
        p=subprocess.Popen(f"CUDA_VISIBLE_DEVICES={{g}} CYCLES_GPU=OPTIX PYTHONPATH=/tmp/pylib /tmp/bl/blender -b --python-use-system-env -P /tmp/w/blender/render.py -- {{s}} {{f}} /tmp/out {pct} {spp} 2>&1 | grep -E --line-buffered 'BUILD|FRAME|DEVICES|Error|error|File'",shell=True,stdout=subprocess.PIPE,text=True)
        for l in p.stdout: print(g,l.strip(),flush=True)
        if time.time()-t<3000: sh("cd /tmp/out && tar cf /tmp/f.tar *.jpg && mv /tmp/f.tar /kaggle/working/frames.tar; ls /tmp/out | wc -l")
T=[threading.Thread(target=work,args=(g,)) for g in (0,1)]; [x.start() for x in T]; [x.join() for x in T]
sh("cd /tmp/out && tar cf /kaggle/working/frames.tar *.jpg && ls | wc -l"); print('total',time.time()-t)
'''
d=f'kg/{slot}'; os.makedirs(d,exist_ok=True)
open(d+'/run.py','w').write('B="'+base64.b64encode(b.getvalue()).decode()+'"\n'+src)
json.dump({"id":f"elyasomar/alh-{slot}","title":f"alh-{slot}","code_file":"run.py","language":"python","kernel_type":"script","is_private":True,"enable_gpu":True,"enable_internet":True,"dataset_sources":["elyasomar/alhambra-scene-data"],"competition_sources":[],"kernel_sources":[]},open(d+'/kernel-metadata.json','w'))
print(subprocess.run(['kaggle','kernels','push','-p',d,'-t','3400','--accelerator','NvidiaTeslaT4'],capture_output=True,text=True))
