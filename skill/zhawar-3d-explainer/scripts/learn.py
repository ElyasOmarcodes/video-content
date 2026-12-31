"""What did the user change in the text? Learn it: the changes, and every word as the user approved it.
python3 learn.py DRAFT.txt RETURNED.txt "topic"   -> prints every change; updates learned/words.json and learned/history.md
python3 learn.py check DRAFT.txt                  -> run before sending a draft: words whose vowel marks differ from the user's
If the user approves without editing, run it with the same file twice: approved words are lessons too.
A learned word is a hint, not a law: the same letters can need other marks in another sentence. The newest form counts most."""
import sys,re,json,os,difflib
L=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','learned');J=L+'/words.json'
M=re.compile('[\u064b-\u0652\u0670]');bare=lambda w:M.sub('',w).replace('ي','ی')
toks=lambda p:[w for w in re.sub(r'[،؛؟!.,:«»"()…]',' ',open(p,encoding='utf-8').read()).split()]
db=json.load(open(J,encoding='utf-8')) if os.path.exists(J) else {}
def learn(a,b,topic):
    A,B=toks(a),toks(b);marks=[];text=[]
    for op,i,j,k,l in difflib.SequenceMatcher(None,[bare(x) for x in A],[bare(x) for x in B],autojunk=False).get_opcodes():
        if op=='equal': marks+=[(x,y) for x,y in zip(A[i:j],B[k:l]) if x!=y]
        else: text.append((' '.join(A[i:j]) or '-',' '.join(B[k:l]) or '-'))
    for y in B:
        e=db.setdefault(bare(y),{'forms':{},'last':y,'wrong':[]});e['forms'][y]=e['forms'].get(y,0)+1;e['last']=y
    for x,y in marks:
        e=db[bare(y)]
        if x not in e['wrong'] and x not in e['forms']: e['wrong'].append(x)
    os.makedirs(L,exist_ok=True);json.dump(db,open(J,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    s=f'\n## {topic}\nWording changed (mine -> user):\n'+''.join(f'- {x} -> {y}\n' for x,y in text)+'Marks changed (mine -> user):\n'+''.join(f'- {x} -> {y}\n' for x,y in dict.fromkeys(marks))
    open(L+'/history.md','a',encoding='utf-8').write(s);print(s,len(text),'wording,',len(set(marks)),'marks,',len(db),'words known')
def check(a):
    T=list(dict.fromkeys(toks(a)));n=0;new=[]
    for w in T:
        e=db.get(bare(w))
        if not e: new.append(w)
        elif w not in e['forms']: n+=1;print(w,'-> user writes',e['last'],'' if len(e['forms'])==1 else '(also '+' / '.join(f for f in e['forms'] if f!=e['last'])+')')
    print(n,'differ from the user;',len(new),'words never seen, mark them by the rules in references/text.md:',' '.join(new))
a=sys.argv
if len(a)==3 and a[1]=='check': check(a[2])
elif len(a)==4: learn(*a[1:])
else: sys.exit(__doc__)
