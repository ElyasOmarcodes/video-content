import subprocess as sp,sys,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
out,per,*ids=sys.argv[1:]; per=int(per); fr=[.25,.5,.85]
def g(a):
    b,k=a; f=f'clips/{b}.mp4'; d=float(sp.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout); r=sp.run(['ffmpeg','-nostdin','-v','error','-ss',str(d*k),'-i',f,'-frames:v','1','-vf','scale=216:384','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    i=Image.frombytes('RGB',(216,384),r); ImageDraw.Draw(i).text((5,4),f'{b} {k}',fill=(255,255,0)); return i
J=[(b,k) for b in ids for k in fr]
with ThreadPoolExecutor(4) as p: I=list(p.map(g,J))
for n in range(0,len(I),per*3):
    c=I[n:n+per*3]; W=9; H=-(-len(c)//W); s=Image.new('RGB',(W*218,H*386)); [s.paste(x,((i%W)*218,(i//W)*386)) for i,x in enumerate(c)]; s.save(f'{out}{n//(per*3)+1}.jpg',quality=88)
