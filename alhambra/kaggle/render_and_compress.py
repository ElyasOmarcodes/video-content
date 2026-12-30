# HyperFrames render -> HandBrake compression, one notebook
import subprocess,os,glob,time,json,shutil,re
T0=time.time(); W='/kaggle/working'
def log(*a): print(f'[{(time.time()-T0)/60:5.1f} min]',*a,flush=True)
def sh(c,live=False,every=1.0):
    log('$',c[:170]); p=subprocess.Popen(c,shell=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace',executable='/bin/bash'); out=[]; last=0
    buf=''
    while True:
        ch=p.stdout.read(1)
        if not ch: break
        if ch in '\r\n':
            if buf.strip():
                out.append(buf)
                if live and time.time()-last>every: log('   ',buf.strip()[:200]); last=time.time()
            buf=''
        else: buf+=ch
    p.wait(); 
    if not live or p.returncode: log('    exit',p.returncode,' | '.join(out[-(25 if p.returncode else 3):])[-2500:])
    return p.returncode,'\n'.join(out)
log('STEP 1/4  install tools'); sh('nproc; free -g | sed -n 2p; lsb_release -ds; ffmpeg -version | head -1; ls -R /kaggle/input | head -30')
sh('cd /tmp && curl -fsSL https://nodejs.org/dist/v22.24.0/node-v22.24.0-linux-x64.tar.xz | tar xJ && mv node-v22.24.0-linux-x64 node')
os.environ.update(PATH='/tmp/node/bin:'+os.environ['PATH'],DO_NOT_TRACK='1',HYPERFRAMES_NO_TELEMETRY='1',DEBIAN_FRONTEND='noninteractive',PLAYWRIGHT_BROWSERS_PATH='/tmp/pw')
sh('apt-get update -qq; apt-get install -y -qq handbrake-cli xz-utils > /tmp/apt.log 2>&1; HandBrakeCLI --version 2>&1 | tail -1')
sh('npx -y playwright@1.63.0 install --with-deps chromium-headless-shell > /tmp/pw.log 2>&1; tail -n 3 /tmp/pw.log')
sh('mkdir -p /tmp/hf && cd /tmp/hf && npm init -y >/dev/null && npm i --no-fund --no-audit hyperframes@0.10.82 2>&1 | tail -3')
b=[f for f in glob.glob('/tmp/pw/chromium_headless_shell-*/*/*') if os.path.basename(f) in('headless_shell','chrome-headless-shell')]; log('browser',b)
if b: os.environ.update(HYPERFRAMES_BROWSER_PATH=b[0],PRODUCER_HEADLESS_SHELL_PATH=b[0])
v=subprocess.run('ffmpeg -version | head -1',shell=True,capture_output=True,text=True).stdout; m=re.search(r'version n?(\d+)',v)
if not m or int(m.group(1))<6:
    sh('cd /tmp && curl -fsSL https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-n7.1-latest-linux64-gpl-7.1.tar.xz | tar xJ && mv ffmpeg-n7.1-latest-linux64-gpl-7.1 ff && /tmp/ff/bin/ffmpeg -version | head -1')
    if os.path.exists('/tmp/ff/bin/ffmpeg'): os.environ['PATH']='/tmp/ff/bin:'+os.environ['PATH']
t=glob.glob('/kaggle/input/**/film.tar',recursive=True)
if t and os.path.isfile(t[0]): sh(f'mkdir -p /tmp/film && tar xf {t[0]} -C /tmp/film')
else:
    i=[f for f in glob.glob('/kaggle/input/**/index.html',recursive=True)][0]; shutil.copytree(os.path.dirname(i),'/tmp/film')
sh('ls /tmp/film /tmp/film/assets/shots; du -sh /tmp/film')
log('STEP 2/4  HyperFrames render (2025 frames)'); M='/tmp/master.mp4'; HF='cd /tmp/film && /tmp/hf/node_modules/.bin/hyperframes render -q delivery --crf 15 -o '+M
r,o=sh(HF+' -w 4',True,10)
if r or not os.path.exists(M): log('retry'); r,o=sh(HF,True,10)
def probe(f):
    j=json.loads(subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=codec_name,width,height,nb_read_packets,r_frame_rate,duration:format=size,duration','-of','json',f],capture_output=True,text=True).stdout); return j
p=probe(M); log('MASTER',json.dumps(p)); S0=os.path.getsize(M)
shutil.copy(M,W+'/alhambra_master.mp4'); log('STEP 3/4  HandBrake compression'); res=[]
for q in (23,24,25):
    out=f'/tmp/rf{q}.mp4'
    r,o=sh(f'HandBrakeCLI -i {M} -o {out} -f av_mp4 --optimize -e x264 -q {q} --encoder-preset slow --encoder-profile high --cfr -r 30 --crop 0:0:0:0 --width 1080 --height 1920 --non-anamorphic -E copy:aac --audio-fallback av_aac -B 192',True,15)
    s=os.path.getsize(out); x=subprocess.run(f"ffmpeg -hide_banner -i {out} -i {M} -lavfi '[0:v][1:v]ssim' -an -f null - 2>&1 | grep -oE 'All:[0-9.]+'",shell=True,capture_output=True,text=True,executable='/bin/bash').stdout.strip()
    log(f'RF {q}: {S0/1e6:.1f} MB -> {s/1e6:.1f} MB  = -{100*(1-s/S0):.1f}%  SSIM {x}'); res.append((q,s,x))
    if s<=.2*S0 and s<60e6: break
log('STEP 4/4  save'); shutil.copy(out,W+'/alhambra_final.mp4'); log('FINAL',json.dumps(probe(W+'/alhambra_final.mp4')),json.dumps(res)); log('DONE')
