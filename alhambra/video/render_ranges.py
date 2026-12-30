"""seg.py KEYS... : renders frame-exact ranges one after another."""
import subprocess,time,os,sys
S='/tmp/claude-0/s/287289496576/scratchpad'; V='/home/user/video-content/alhambra/video'
env=dict(os.environ,HYPERFRAMES_BROWSER_PATH='/opt/pw-browsers/chromium_headless_shell',PRODUCER_HEADLESS_SHELL_PATH='/opt/pw-browsers/chromium_headless_shell',HYPERFRAMES_RENDER_LOCK='off',HYPERFRAMES_NO_TELEMETRY='1')
SEG=dict(d1=(849,1180),d2=(1180,1512),f=(1593,2025),a=(0,162),c=(687,849),e=(1512,1593))
for k in sys.argv[1:]:
    a,b=SEG[k]; o=f'{S}/seg/{k}.mp4'; t=time.time()
    for tr in (1,2):
        p=subprocess.run(['node','/root/.claude/skills/hyperframes/scripts/plugin-cli.mjs','render','-q','delivery','--crf','15','-w','2','--start',f'{a/30:.6f}','--end',f'{b/30:.6f}','-o',o],cwd=V,env=env,capture_output=True,text=True)
        n=subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',o],capture_output=True,text=True).stdout.strip()
        print(time.strftime('%H:%M:%S'),'SEG',k,'frames',n,'expected',b-a,round(time.time()-t),'s','' if n==str(b-a) else (p.stdout+p.stderr)[-500:],flush=True)
        if n==str(b-a): break
print('WORKER DONE',flush=True)
