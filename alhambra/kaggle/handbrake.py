# HandBrake compression of the finished film
import subprocess,os,glob,time,json,shutil,threading
T0=time.time(); W='/kaggle/working'
def log(*a): print(f'[{(time.time()-T0)/60:5.1f} min]',*a,flush=True)
def sh(c):
    log('$',c[:260]); r=subprocess.run(c,shell=True,capture_output=True,text=True,errors='replace',executable='/bin/bash'); log('   exit',r.returncode,(r.stdout+r.stderr).replace('\r','\n').strip()[-700:]); return r
sh('apt-get update -qq >/dev/null 2>&1; apt-get install -y -qq handbrake-cli >/tmp/apt.log 2>&1; HandBrakeCLI --version 2>/dev/null | tail -1; nproc')
M=glob.glob('/kaggle/input/**/alhambra_master.mp4',recursive=True)[0]; S0=os.path.getsize(M); log(f'MASTER {S0/1e6:.1f} MB')
def enc(q,th):
    out=f'/tmp/rf{q}.mp4'; t=time.time()
    r=subprocess.run(f'HandBrakeCLI -i {M} -o {out} -f av_mp4 --optimize -e x264 -q {q} --encoder-preset slow --encoder-profile high --encopts threads={th} --cfr -r 30 --crop 0:0:0:0 --width 1080 --height 1920 --non-anamorphic -E copy:aac --audio-fallback av_aac -B 192',shell=True,capture_output=True,text=True,errors='replace')
    s=os.path.getsize(out); x=subprocess.run(f"ffmpeg -hide_banner -i {out} -i {M} -lavfi '[0:v][1:v]ssim' -an -f null - 2>&1 | grep -oE 'All:[0-9.]+'",shell=True,capture_output=True,text=True,executable='/bin/bash').stdout.strip()
    log(f'RF {q}: {S0/1e6:.1f} MB -> {s/1e6:.1f} MB = -{100*(1-s/S0):.1f}%  SSIM {x}  ({time.time()-t:.0f} s)'); shutil.copy(out,f'{W}/alhambra_rf{q}.mp4')
T=[threading.Thread(target=enc,args=a) for a in ((21,4),(23,4))]; [t.start() for t in T]; [t.join() for t in T]; log('DONE')
