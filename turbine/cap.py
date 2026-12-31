# captions: short phrases from the aligned words
import json,re
W=json.load(open('vo/words.json'));G=[]
def split(c):
    n=len(c);L=lambda x:len(' '.join(w['w'] for w in x));k=max(1,-(-L(c)//19))
    from itertools import combinations
    best=min(((max(L(c[i:j]) for i,j in zip((0,)+q,q+(n,)))+(9 if any(j-i<2 for i,j in zip((0,)+q,q+(n,))) else 0)+(3 if any(c[i-1]['w'] in ('د','په','له','یې','چې','او','که','خو','نو','یو','دا') for i in q) else 0)+(12 if any(c[i]['w'].strip('.،؟!:') in ('کې','ته','څخه','یې','کوي','شي','ځله') for i in q) else 0)),q) for q in combinations(range(1,n),k-1)) if n>=k else (0,())
    q=best[1];return [c[i:j] for i,j in zip((0,)+q,q+(n,))]
c=[]
for i,w in enumerate(W):
    c.append(w);nx=W[i+1] if i+1<len(W) else None
    if not nx or nx['line']!=w['line'] or w['w'][-1] in '.؛:؟!' or (w['w'][-1]=='،' and len(c)>1 and sum(len(x['w'])+1 for x in c)+sum(len(x['w'])+1 for x in W[i+1:i+3])>14): G+=split(c);c=[]
ts=lambda x:f'{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}'
o="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: C,IBM Plex Sans Arabic,84,&H00FFFFFF,&H00FFFFFF,&H00141008,&H80000000,-1,0,0,0,100,100,0,0,1,5.5,2.5,2,70,70,400,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
for i,g in enumerate(G):
    a=g[0]['s']-.05;b=G[i+1][0]['s']-.05 if i+1<len(G) and G[i+1][0]['s']-g[-1]['e']<.7 else g[-1]['e']+.35;t=re.sub('[.،؛]$','',' '.join(x['w'] for x in g));print(round(a,2),round(b,2),t)
    o+=f"Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{{\\fscx88\\fscy88\\t(0,110,\\fscx100\\fscy100)}}\u202b{t}\u202c\n"
open('cap.ass','w').write(o)
