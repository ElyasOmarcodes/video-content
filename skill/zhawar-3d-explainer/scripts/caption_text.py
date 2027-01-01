"""Two texts for every film. The VOICE text is spelled for the speech model (marks, no hamza, sometimes a letter left out); the CAPTION text is correct Pashto without marks.
python3 caption_text.py VOICE.txt CAPTION.txt ['voice word=caption word' ...]   -> writes the caption text, prints every word whose letters changed: read that list.
Word number stays the same in both, so word times of the voice fit the captions.
'word@3=...' changes only the 3rd time the word stands there (same letters, other meaning: نه شی = نه شئ, but دروند شی = thing)."""
import sys,re
M=re.compile('[\u064b-\u0652\u0670]')
# spelled for the voice -> right on the screen. Only words that mean nothing else; others by hand
FIX={'وینی':'وینئ','کوی':'کوئ','راځی':'راځئ','غواړی':'غواړئ','واخلی':'واخلئ','وکړی':'وکړئ','کېږی':'کېږئ','ولیکی':'ولیکئ','یولس':'یوولس'}
def main(a,b,extra):
    t=M.sub('',open(a,encoding='utf-8').read());t=re.sub(r' +([،.؟!:])',r'\1',t);one={};fix=dict(FIX)
    for e in extra:
        k,v=e.split('=');w,_,n=k.partition('@');(one.__setitem__((w,int(n)),v) if n else fix.__setitem__(w,v))
    seen={};ch=[]
    def r(m):
        w=m[0];seen[w]=seen.get(w,0)+1;n=one.get((w,seen[w]),fix.get(w,w))
        if n!=w:ch.append(f'{w}@{seen[w]} -> {n}')
        return n
    t=re.sub(r'[\u0620-\u064a\u066e-\u06d3]+',r,t);open(b,'w',encoding='utf-8').write(t);print('\n'.join(ch))
    for w in ('شی','کړی','وی','یی'):
        if seen.get(w):print(f'look at each: {w} stands {seen[w]} times',[t[max(0,m.start()-14):m.end()+8].replace(chr(10),' ') for m in re.finditer(rf'(?<!\w){w}(?!\w)',t)])
main(sys.argv[1],sys.argv[2],sys.argv[3:])
