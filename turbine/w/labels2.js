// names and numbers of the second film. text may be a function of (t, turns): numbers are read from the real shaft angles
const D='۰۱۲۳۴۵۶۷۸۹',fa=n=>String(n).replace(/[0-9]/g,c=>D[c]).replace('.','٫');
// the display font has its own forms for these figures
export const dg=s=>/[۴۵۶]/.test(s)?s:s.replace(/[۰۱۲۳۷۸۹]/g,c=>'٠١٢٣٤٥٦٧٨٩'[D.indexOf(c)]);
export const LAB=[
 [14.3,16.6,'measure',null,[.30,.34],'۲۴ متـــره','د یوه وزر اوږدوالـی',0xffc23a],
 [26.2,27.7,'plane',[-1.4,0,6.5],[.74,.61],'د الوتکـــې وزر','',0xffffff],
 [29.2,31.3,'rotor',[.36,9.55,.2],[.74,.29],'ګړنـــدی باد','',0xffa23a],
 [30.0,31.3,'rotor',[.0,9.7,1.4],[.26,.70],'وزر دې خـــوا ته ځي','',0x35e06a],
 [36.0,38.4,'down',null,[.80,.30],'ښکتـــه ځي','',0xff7a3f],
 [36.8,40.2,'up',null,[.20,.30],'پورتــه ځي','',0x46e67a],
 [43.2,44.6,'nac',[1.0,.62,-.2],[.62,.24],'ګیربکـــس','',0x4fb0ff],
 [43.2,44.5,'nac',[3.7,1.08,-.2],[.27,.33],'جنـــراټور','',0x6fe082],
 [43.9,47.0,'nac',[-.5,.19,-.03],[.72,.66],'غټه میـــله','وزرونـه یې ګرځوي',0xffffff],
 [47.2,49.0,null,null,[.5,.20],'۲۲ تــاوونه','په یوه دقیقـــه کې',0xffffff,'big'],
 [49.6,52.1,null,null,[.5,.20],'۱۸۰۰ تــاوونه','جنـراټور دومره غــواړي',0x6fe082,'big'],
 [54.0,57.15,'bike',[.05,.29,-.0],[.28,.20],'یو تاو','لــوی څرخ',0xffc23a],
 [54.7,57.15,'bike',[.05,.35,-.43],[.72,.20],(t,n)=>fa(Math.max(1,Math.min(3,Math.ceil(n.bike*3-.03))))+(n.bike*3<=1.03?' تاو':' تاوونه'),'کوچنـــی څرخ',0x46e67a],
 [59.3,63.6,'gb',[.925,.06,.17],[.30,.665],'یو تاو','لوی څرخ: ۸۲ غاښونه',0xffffff],
 [60.5,63.6,'gb',[.925,.40,-.198],[.72,.24],(t,n)=>fa((n.im).toFixed(1))+' تاو','کوچنی: ۲۳ غاښونه',0xffc23a],
 [64.35,65.15,null,null,[.5,.135],'۱','نږدې شپږ برابـــره',0xffc23a,'big'],
 [65.2,65.95,null,null,[.5,.135],'۲','شل برابـــره',0xffc23a,'big'],
 [66.0,66.75,null,null,[.5,.135],'۳','یو اتیا برابـــره',0xffc23a,'big'],
 [67.0,70.2,'nac',[.74,.12,.36],[.26,.665],'یو تاو','وزرونه',0xffffff],
 [67.2,70.2,'nac',[2.0,.69,.05],[.70,.27],(t,n)=>fa(Math.min(81,Math.floor(n.hsr)))+' تاوونه','ګړنـــدۍ میله',0x46e67a],
 [74.2,76.8,'nac',[3.8,.72,-.19],[.70,.63],'مقناطیـــس','ګرځـــي',0xff5a4a],
 [76.0,78.0,'nac',[3.14,.88,-.03],[.30,.26],'د مســـو تارونه','ولاړ دي',0xffa055],
 [80.3,82.5,'nac',[3.2,.90,-.03],[.30,.26],'برېښـــنا','په تـار کې پیـــدا کېږي',0xffc23a],
 [83.3,84.4,'root',[.06,40,.02],[.70,.38],'کېبـــلونه','',0xffb040],
 [68.4,70.3,null,null,[.5,.15],'۱ تاو ← ۸۱ تـــاوونه','',0xffc23a,'big'],
];
const F='Asal,PlexAr',FX=F;export async function fonts(){for(const[n,w,u]of[['Asal','400 900','asal'],['PlexAr','700','IBMPlexSansArabic-Bold'],['PlexAr','600','IBMPlexSansArabic-SemiBold']]){const f=new FontFace(n,`url(fonts/${u}.ttf)`,{weight:w});document.fonts.add(await f.load());}}
const ez=x=>{x=Math.min(1,Math.max(0,x));return 1-Math.pow(1-x,3);};
export function drawLabels(g,W,H,t,M,n={}){const u=W/1080*.72;g.textAlign='center';g.textBaseline='middle';g.direction='rtl';
 for(const[a,b,node,p,[lx,ly],S1,s2_,col,big]of LAB){if(t<a||t>b)continue;const s2=dg(s2_),s1=dg(typeof S1=='function'?S1(t,n):S1);const k=ez((t-a)/.45),o=k*Math.min(1,(b-t)/.25),C='#'+col.toString(16).padStart(6,'0');g.save();g.globalAlpha=o;
  if(big){const f=112*u;g.font=`700 ${f}px ${F}`;const w1=g.measureText(s1).width;g.font=`700 ${42*u}px ${FX}`;const w2=s2?g.measureText(s2).width:0,bw=Math.max(w1,w2)+110*u,bh=(s2?250:176)*u,X=W/2,Y=ly*H;g.translate(X,Y);g.scale(.86+.14*k,.86+.14*k);g.fillStyle='rgba(10,16,24,.82)';g.beginPath();g.roundRect(-bw/2,-bh/2,bw,bh,38*u);g.fill();g.lineWidth=3*u;g.strokeStyle=C;g.globalAlpha=o*.55;g.stroke();g.globalAlpha=o;g.fillStyle=C;g.font=`700 ${f}px ${F}`;g.fillText(s1,0,s2?-34*u:2*u);if(s2){g.fillStyle='#fff';g.font=`700 ${42*u}px ${FX}`;g.fillText(s2,0,74*u);}g.restore();continue;}
  g.font=`700 ${58*u}px ${F}`;const w1=g.measureText(s1).width;g.font=`600 ${35*u}px ${FX}`;const w2=s2?g.measureText(s2).width:0,w=Math.max(w1,w2)+56*u,h=(s2?144:96)*u,X=Math.min(W-w/2-40*u,Math.max(w/2+40*u,lx*W)),Y=ly*H;
  const q=M(p,node);if(q){const ax=q[0]*W,ay=q[1]*H,dy=ay>Y?h/2:-h/2,ex=X+(ax-X)*k,ey=Y+dy+(ay-Y-dy)*k;g.lineWidth=5*u;g.strokeStyle='rgba(0,0,0,.45)';g.beginPath();g.moveTo(X,Y+dy);g.lineTo(ex,ey);g.stroke();g.lineWidth=2.6*u;g.strokeStyle='#fff';g.stroke();if(k>.9){g.fillStyle='rgba(0,0,0,.4)';g.beginPath();g.arc(ax,ay,13*u,0,7);g.fill();g.fillStyle=C;g.beginPath();g.arc(ax,ay,8.5*u,0,7);g.fill();g.lineWidth=2.5*u;g.stroke();}}
  g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=18*u;g.fillStyle='rgba(14,20,28,.80)';g.beginPath();g.roundRect(X-w/2,Y-h/2,w,h,20*u);g.fill();g.shadowBlur=0;g.fillStyle=C;g.beginPath();g.roundRect(X+w/2-11*u,Y-h/2+16*u,5*u,h-32*u,3*u);g.fill();
  g.fillStyle='#fff';g.font=`700 ${58*u}px ${F}`;g.fillText(s1,X,Y-(s2?24*u:-1*u));if(s2){g.fillStyle=C==='#ffffff'?'#c9d6e2':C;g.font=`600 ${35*u}px ${FX}`;g.fillText(s2,X,Y+36*u);}g.restore();}
 // honest note: inside views are slowed down
 const sl=[[29.4,31.3],[59.2,66.4],[74.2,82.8]].map(([a,b])=>Math.min(1,Math.max(0,(t-a)/.4),Math.max(0,(b-t)/.4))).reduce((a,b)=>Math.max(a,b),0);if(sl>0){g.save();g.globalAlpha=sl*.82;g.font=`600 ${36*u}px ${FX}`;g.fillStyle='#fff';g.shadowColor='rgba(0,0,0,.8)';g.shadowBlur=10*u;g.fillText('حرکـــت ورو ښودل شوی',W/2,H*.055);g.restore();}
}
