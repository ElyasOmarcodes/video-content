"""build.py : join the finished shots (clips/ID.mp4), sound, captions -> output. Every shot is one file, so a corrected shot only replaces its own file."""
import re,os,subprocess as sp,sys
D=os.path.dirname(os.path.abspath(__file__)); R='/home/user/video-content/hindukush'; O=R+'/output'
L={m[0]:round((float(m[2])-float(m[1]))*30) for m in re.findall(r'(\w+):\[([\d.]+),([\d.]+)\]',open(D+'/film/shots/list.js').read())}
order=['intro']+[k for k in L if k[0]=='s']+['outro']; bad=[]
for k in order:
    f=f'{D}/clips/{k}.mp4'; n=int(sp.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip() or 0) if os.path.exists(f) else 0
    if n!=L[k]: bad.append((k,n,L[k]))
print('frames',sum(L.values()),'bad',bad)
if bad: sys.exit(1)
open(D+'/clips/list.txt','w').write('\n'.join(f"file '{D}/clips/{k}.mp4'" for k in order))
ts=lambda x:f'{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}'
def sh(m): h,mi,s,ms=map(int,m.groups()); t=h*3600000+mi*60000+s*1000+ms+4500; return f'{t//3600000:02d}:{t//60000%60:02d}:{t//1000%60:02d},{t%1000:03d}'
open(D+'/cap.srt','w').write(re.sub(r'(\d\d):(\d\d):(\d\d),(\d{3})',sh,open(R+'/captions.srt').read()))
T=sum(L.values())/30
open(D+'/label.ass','w').write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: L,Quds Black,36,&H60FFFFFF,&H60FFFFFF,&H90000000,&H90000000,0,0,0,0,100,100,0,0,1,1.5,0,7,48,48,150,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
Dialogue: 0,{ts(4.5)},{ts(T-5.5)},L,,0,0,0,,انیمیشن
""")
st="subtitles=cap.srt:force_style='Fontname=Quds Black,Bold=0,Fontsize=16,Outline=0.95,Shadow=0.5,MarginV=54'"
os.makedirs(O,exist_ok=True); os.makedirs(D+'/seg',exist_ok=True)
import hashlib
from concurrent.futures import ThreadPoolExecutor
# each shot is encoded with its captions into its own segment and cached; only a changed shot is encoded again
def seg(a):
    k,t0,vf,tag=a; f=f'{D}/clips/{k}.mp4'; q=os.stat(f); h=hashlib.md5(f'{q.st_size}{open(f,"rb").read(300000)[-4000:]}{t0}{vf}{open(D+"/cap.srt").read() if tag=="c" else ""}{open(D+"/label.ass").read()}v2'.encode()).hexdigest()[:10]; o=f'seg/{tag}_{k}_{h}.mp4'
    if not os.path.exists(D+'/'+o):
        r=sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',f,'-vf',f'setpts=PTS+{t0:.6f}/TB,{vf},setpts=PTS-STARTPTS','-c:v','libx264','-crf','21','-maxrate','7M','-bufsize','14M','-preset','fast','-threads','2','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',D+'/seg/tmp_'+tag+k+'.mp4'],cwd=D,capture_output=True,text=True)
        assert r.returncode==0,r.stderr; os.replace(f'{D}/seg/tmp_{tag}{k}.mp4',D+'/'+o); print(k,end=' ',flush=True)
    return o
def make(vf,tag,out):
    t=0; J=[]
    for k in order: J.append((k,t/30,vf,tag)); t+=L[k]
    with ThreadPoolExecutor(3) as p: S=list(p.map(seg,J))
    open(f'{D}/seg/{tag}.txt','w').write('\n'.join(f"file '{D}/{x}'" for x in S))
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',f'seg/{tag}.txt','-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(T),'-movflags','+faststart',O+'/'+out],cwd=D,check=True)
    print(); sp.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,nb_frames,duration:format=size','-of','csv=p=0',O+'/'+out])
make('subtitles=label.ass,'+st,'c','hindukush_v2_captioned.mp4')
if 'clean' in sys.argv: make('subtitles=label.ass','n','hindukush_v2_clean.mp4')
