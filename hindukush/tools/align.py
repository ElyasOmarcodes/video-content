import torch,torchaudio,uroman as ur,re,json,wave,numpy as np
from torchaudio.functional import forced_align,merge_tokens
B=torchaudio.pipelines.MMS_FA; m=B.get_model(with_star=False); D=B.get_dict(star=None)
w=wave.open('a16.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.; x=torch.tensor(x,dtype=torch.float32)[None]
em=[]; n=16000
with torch.inference_mode():
    C=20*n; P=2*n
    for s in range(0,x.shape[1],C):
        a=max(0,s-P); b=min(x.shape[1],s+C+P); e,_=m(x[:,a:b]); f0=(s-a)//320; f1=f0+(min(s+C,x.shape[1])-s)//320; em.append(e[:,f0:f1])
E=torch.cat(em,1).log_softmax(-1) if em[0].max()>0 else torch.cat(em,1); torch.save(E,'E.pt')
t=open('/root/.claude/uploads/8b9a44c1-e22c-5d89-a5bb-bfc404f21a8a/f49889aa-______.txt',encoding='utf8').read()
W=t.split(); U=ur.Uroman(); R=[re.sub("[^a-z']","",U.romanize_string(q,lcode='pus').lower()) for q in W]
R=[r or 'a' for r in R]; T=[D[c] for r in R for c in r]
al,sc=forced_align(E,torch.tensor([T]),blank=0); sp=merge_tokens(al[0],sc[0].exp()); sec=x.shape[1]/n/E.shape[1]; i=0; O=[]
for q,r in zip(W,R):
    g=sp[i:i+len(r)]; i+=len(r); O.append([q,round(g[0].start*sec,2),round(g[-1].end*sec,2),round(float(sum(k.score for k in g)/len(g)),2)])
json.dump(O,open('words.json','w'),ensure_ascii=False)
line=[]; 
for k,(q,a,b,s) in enumerate(O):
    line.append(f'{q}[{a}|{s}]')
    if k%10==9: print(' '.join(line)); line=[]
print(' '.join(line)); print(len(O),'mean',np.mean([o[3] for o in O]))
