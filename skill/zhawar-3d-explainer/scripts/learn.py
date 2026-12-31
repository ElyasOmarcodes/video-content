"""What did the user change in the text? Learn it.
python3 learn.py DRAFT.txt RETURNED.txt "topic"   -> prints every change, adds them to learned/words.json and learned/history.md
python3 learn.py check DRAFT.txt                  -> run before sending a draft: words whose vowel marks the user has corrected before
A learned word is a hint, not a law: the same letters can need other marks in another sentence."""
import sys,re,json,os,difflib
L=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','learned');J=L+'/words.json'
M=re.compile('[\u064b-\u0652\u0670]');bare=lambda w:M.sub('',w)
toks=lambda p:[w for w in re.sub(r'[،؛؟!.,:«»"()…]',' ',open(p,encoding='utf-8').read()).split()]
db=json.load(open(J,encoding='utf-8')) if os.path.exists(J) else {}
def learn(a,b,topic):
    A,B=toks(a),toks(b);marks=[];text=[]
    for op,i,j,k,l in difflib.SequenceMatcher(None,[bare(x) for x in A],[bare(x) for x in B],autojunk=False).get_opcodes():
        if op=='equal': marks+=[(x,y) for x,y in zip(A[i:j],B[k:l]) if x!=y]
        else: text.append((' '.join(A[i:j]) or '-',' '.join(B[k:l]) or '-'))
    for x,y in marks:
        e=db.setdefault(bare(y),{'forms':{},'wrong':[]});e['forms'][y]=e['forms'].get(y,0)+1
        if x not in e['wrong']: e['wrong'].append(x)
    os.makedirs(L,exist_ok=True);json.dump(db,open(J,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    s=f'\n## {topic}\nWording changed (mine -> user):\n'+''.join(f'- {x} -> {y}\n' for x,y in text)+'Marks changed (mine -> user):\n'+''.join(f'- {x} -> {y}\n' for x,y in dict.fromkeys(marks))
    open(L+'/history.md','a',encoding='utf-8').write(s);print(s,len(text),'wording,',len(marks),'marks')
def check(a):
    n=0
    for w in dict.fromkeys(toks(a)):
        e=db.get(bare(w))
        if e and w not in e['forms']: n+=1;print(w,'-> user wrote',' / '.join(e['forms']))
    print(n,'to look at')
a=sys.argv
if len(a)==3 and a[1]=='check': check(a[2])
elif len(a)==4: learn(*a[1:])
else: sys.exit(__doc__)
