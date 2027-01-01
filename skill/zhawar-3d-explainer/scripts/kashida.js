// Where may a word of Arabic script be drawn long (kashida, تطویل)? kashida('اوبه') -> 3: the long stroke goes after the 3rd letter. 0: nowhere, leave the word as it is.
// Rules and sources: references/kashida.md. Never write such positions by hand.
// node kashida.js word word ...   |   node kashida.js --test
const F={};const fam=(n,s)=>{for(const c of s)F[c]=n;};
fam('alef','اآأإٱ');fam('beh','بپتټثٹٺ');fam('noon','نڼں');fam('hah','جچحخځڅ');fam('dal','دډذڈ');fam('reh','رړزږژڑ');fam('seen','سشښ');fam('sad','صض');fam('tah','طظ');fam('ain','عغ');fam('feh','ف');fam('qaf','ق');fam('kaf','کكګگڪ');fam('lam','ل');fam('meem','م');fam('heh','هھہۀةۃە');fam('waw','وؤۇۋۆ');fam('yeh','یيېۍئىے');fam('hamza','ء');
const NOJOIN=new Set(['alef','dal','reh','waw','hamza']),NOJOINCH=new Set('ةۃەىےۍ');
const MARK=/[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]/,tooth=f=>f==='beh'||f==='noon'||f==='yeh';
export function points(word){
  const ch=[...word],L=ch.map((c,i)=>({c,i,f:F[c]})).filter(x=>x.f),n=L.length,out=[];
  if(n<3||ch.includes('ـ'))return out;                                       // words of two letters are never stretched; a stroke already there stays the only one
  for(let j=0;j<n-1;j++){const a=L[j],b=L[j+1],between=ch.slice(a.i+1,b.i);
    if(NOJOIN.has(a.f)||NOJOINCH.has(a.c)||b.f==='hamza'||between.some(c=>!MARK.test(c)))continue; // the two letters do not join: there is no stroke to draw long
    const last=j+1===n-1,end=last||NOJOIN.has(b.f);                            // b stands in its final form
    if(a.f==='lam'||a.f==='kaf')continue;                                      // never after lam or kaf (also covers لا)
    if(['hah','sad','ain','waw'].includes(b.f))continue;                       // never before these
    if(last&&['feh','qaf','yeh'].includes(b.f))continue;                       // never before a final fa, qaf or any yeh (ی ي ې ۍ)
    const startsRun=j===0||NOJOIN.has(L[j-1].f),c=L[j+2];
    if(tooth(a.f)&&startsRun&&tooth(b.f)&&c&&(tooth(c.f)||c.f==='reh'||c.f==='noon'))continue; // teeth in a row: reads as another letter
    let s=0;
    if(last&&b.f==='heh')s=9;                                                  // before a final heh: the best place
    else if(a.f==='seen'||a.f==='sad')s=8;                                     // after seen, sad
    else if(b.f==='dal')s=7;
    else if(b.f==='alef')s=['hah','ain','meem'].includes(a.f)?3:6;       // throat letters and meem before alef: allowed, not pretty
    else if(last&&['tah','lam','kaf'].includes(b.f))s=6;
    else if(tooth(b.f)&&c&&c.f==='reh')s=5;
    else if(end&&last)s=3;                                                     // before another last letter
    else if(b.f==='reh'&&['seen','tah','meem'].includes(a.f))s=2;
    if(!s)continue;                                                            // no rule speaks for it: leave it
    if(n===3&&s<6)continue;                                                    // three letters: only at a strong place
    out.push({k:b.i,s});}
  return out;}
export function kashida(word){let best=null;for(const p of points(word))if(!best||p.s>=best.s)best=p;return best?best.k:0;} // equal: the later one
export const show=w=>{const k=kashida(w);return k?[...w].slice(0,k).join('')+'ــ'+[...w].slice(k).join(''):w+' (—)';};
const T={'وچ':0,'وچه':2,'اوبه':3,'اوبو':0,'شپه':2,'ورځ':0,'تونل':3,'کارېز':4,'قاتل':3,'ولې':0,'کلي':0,'لاندې':3,'دښته':3,'بل':0,'شنه':2,'هلمند':4,'لا':0,'لاره':0,'پیل':2,'کړل':0,'باله':1,'سمدستي':4,'ږغ':0,'الکتاب':4,'محمد':3,'ناڅاپه':5,'هــوا':0,'څاڅکی':1,'پرېښود':0,'باید':3,'شرط':1,'اُوبَه':5};
if(typeof process!=='undefined'&&process.argv?.[1]?.endsWith('kashida.js')){const A=process.argv.slice(2);
  if(A[0]==='--test'){let bad=0;for(const[w,k]of Object.entries(T)){const g=kashida(w);if(g!==k){bad++;console.log('WRONG',w,'want',k,'got',g);}}console.log(bad?bad+' wrong':'all '+Object.keys(T).length+' right');process.exit(bad?1:0);}
  else for(const w of A)console.log(show(w));}
