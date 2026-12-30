# render frames a..b of the scene with the skill's page protocol (window.ready / window.frame)
import sys,base64,time,functools,http.server,threading,pathlib
sys.path.insert(0,'/home/user/video-content/.claude/skills/7x-3d-shorts/scripts')
from render import Local
from playwright.sync_api import sync_playwright
scene,out,a,b,step,h=sys.argv[1],pathlib.Path(sys.argv[2]),*map(int,sys.argv[3:7]); out.mkdir(parents=True,exist_ok=True)
with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Local,directory=scene)) as sv, sync_playwright() as pw:
    threading.Thread(target=sv.serve_forever,daemon=True).start(); br=pw.chromium.launch(channel='chrome',headless=True); pg=br.new_page(); er=[]
    pg.on('pageerror',lambda e:er.append(str(e))); o=f'http://127.0.0.1:{sv.server_port}'; pg.route('**/*',lambda r:r.continue_() if r.request.url.startswith(o+'/') else r.abort())
    pg.goto(f'{o}/index.html?h={h}'); pg.wait_for_function("window.ready===true",timeout=120000); t0=time.time(); n=0
    for i in range(a,b,step):
        p=out/f'{i:06d}.jpg'
        if p.exists() and p.stat().st_size>1000: continue
        d=base64.b64decode(pg.evaluate('t=>window.frame(t)',i/30)); 
        if er: raise RuntimeError(er[:3])
        q=p.with_suffix('.tmp'); q.write_bytes(d); q.rename(p); n+=1
    print(sys.argv[2:],'frames',n,'s/frame',round((time.time()-t0)/max(1,n),3),flush=True); br.close(); sv.shutdown()
