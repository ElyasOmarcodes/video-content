import json
W=json.load(open('words.json')); N=len(W); end='،؛.؟:'
small=set('د په له او چې تر پر که نو یا خو بې یې ځکه یو دا هغه ور نه کوم کومې هر دغه دغو هغو خپلو تېره کله ښايي هیڅ ملا قول هم'.split())
def cost(i,j):
    n=j-i; t=' '.join(W[k][0] for k in range(i,j)); L=len(t); c=0
    if n>6 or L>31: return 1e9
    d=(W[j][1] if j<N else W[j-1][2]+.4)-W[i][1]
    c+=(L-20)**2*.035+ (7 if n==1 else 0)+max(0,.85-d)*14+max(0,d-2.8)*4
    for k in range(i,j-1):
        w=W[k][0]; g=W[k+1][1]-W[k][2]
        if w[-1] in end or w.endswith('(!)'): c+=16
        if g>.4: c+=10
    if j<N:
        if (W[j-1][0].strip('\u200c'),W[j][0].strip('\u200c')) in {('حسین','خېل'),('۱۳۹۸','کال'),('تش','په'),('قانوني','تعقیب'),('کېدو','قضیه'),('آزادۍ','جبهې'),('۲۰۳','تندر'),('وژل','کېدل'),('انساني','اصول')}: c+=40
        w=W[j-1][0]; g=W[j][1]-W[j-1][2]
        if w[-1] in end: c-=3
        elif w in small: c+=14
        elif g<.12: c+=3
        if W[j][0] in ('کې','کړ،','دي.','شوی','شوې','و.','و','کوي؛','کوي،','وه','وو.','کېږي','کېږي.','ته','سره','شول،','شي،','ده','ځي.','لري،','امله','امله،','هم','مخ','لپاره','توسط','مهال'): c+=9
    return c
best=[0]+[1e18]*N; pv=[0]*(N+1)
for j in range(1,N+1):
    for i in range(max(0,j-6),j):
        v=best[i]+cost(i,j)
        if v<best[j]: best[j]=v; pv[j]=i
g=[];j=N
while j: g.append((pv[j],j)); j=pv[j]
g.reverse(); ts=lambda x:(lambda ms:f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}')(round(x*1000)); o=[]
for n,(i,j) in enumerate(g):
    a=max(0,W[i][1]-.06); nx=W[g[n+1][0]][1]-.06 if n+1<len(g) else 189.9; b=min(nx,W[j-1][2]+.6); b=nx if nx-b<.12 else b
    o.append((a,b,'\u200f'+' '.join(W[k][0] for k in range(i,j)).replace('ادارې(','ادارې (')+'\u200f'))
open('/home/user/video-content/hindukush/captions.srt','w').write('\n'.join(f'{k+1}\n{ts(a)} --> {ts(b)}\n{t}\n' for k,(a,b,t) in enumerate(o)))
print(len(o),max(len(t) for *_,t in o),round(min(b-a for a,b,_ in o),2)); print(' | '.join(t for *_,t in o))
