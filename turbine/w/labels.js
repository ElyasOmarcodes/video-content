// names and numbers that stay on their part: t0,t1, node, anchor, label place (fraction of the frame), text, small text, colour
export const LAB=[
 [10.9,14.3,'rotor',[.50,9.5,.0],[.74,.30],'ګړندی باد','',0xffa23a],
 [11.6,14.3,'rotor',[-.02,9.5,-.05],[.25,.66],'وزر دننه خالي دی','سپک او کلک',0xffffff],
 [18.7,20.3,'nac',[-.2,.12,.0],[.20,.62],'اصلي میله','',0xffffff],
 [18.9,20.3,'nac',[1.2,.55,.0],[.50,.27],'ګیربکس','',0x4fb0ff],
 [19.1,20.3,'nac',[3.7,.95,.0],[.78,.36],'جنراټور','',0x6fe082],
 [22.3,25.3,'nac',[-1.2,.33,.05],[.24,.30],'اصلي بېرینګ','',0x9fe3f5],
 [24.1,25.7,'nac',[-.4,.19,.0],[.68,.64],'۲۲ ځله','په دقیقه کې',0xffffff],
 [31.5,35.3,'gb',[.34,.06,.0],[.74,.69],'د لمر ګیر','۲۱ غاښونه',0xf0b93e],
 [32.0,35.3,'planet',[.34,.0,.0],[.25,.27],'سیاره ګیر','۳۹ غاښونه',0xffffff],
 [32.5,35.3,'gb',[.34,-.42,-.38],[.25,.68],'ولاړه کړۍ','۹۹ غاښونه',0x4fb0ff],
 [34.3,35.9,null,null,[.5,.155],'سرعت × ۵٫۷','',0xf0b93e,'big'],
 [37.3,40.9,'gb',[1.01,.2,.28],[.72,.66],'۸۲ ← ۲۳ غاښونه','سرعت × ۳٫۶',0xffffff],
 [38.0,40.9,'gb',[.755,.60,.0],[.26,.215],'۸۸ ← ۲۲ غاښونه','سرعت × ۴',0xf0b93e],
 [39.2,41.2,null,null,[.5,.155],'ټول سرعت × ۸۱','',0xf0b93e,'big'],
 [42.0,43.0,'nac',[1.915,.86,.1],[.30,.30],'برېک','ماشین ولاړ ساتي',0xffb040],
 [42.75,44.3,'nac',[2.45,.68,.05],[.70,.66],'۱۸۰۰ ځله','په دقیقه کې',0xffffff],
 [48.6,52.3,'nac',[3.05,.84,.0],[.32,.27],'مسي تارونه','ولاړ وي',0xff9a55],
 [49.3,52.3,'nac',[3.7,.62,.2],[.70,.68],'روټور','ګرځي',0xffffff],
 [54.2,56.4,'root',[.06,39,.02],[.72,.40],'کېبلونه','۷۵۰ کیلوواټه',0xffb040],
];
const F='PlexAr';export async function fonts(){for(const[w,n]of[[700,'Bold'],[600,'SemiBold']]){const f=new FontFace(F,`url(fonts/IBMPlexSansArabic-${n}.ttf)`,{weight:w});document.fonts.add(await f.load());}}
const ez=x=>{x=Math.min(1,Math.max(0,x));return 1-Math.pow(1-x,3);};
export function drawLabels(g,W,H,t,M){const u=W/1080;g.textAlign='center';g.textBaseline='middle';g.direction='rtl';
 for(const[a,b,node,p,[lx,ly],s1,s2,col,big]of LAB){if(t<a||t>b)continue;const k=ez((t-a)/.45),o=k*Math.min(1,(b-t)/.25),C='#'+col.toString(16).padStart(6,'0');g.save();g.globalAlpha=o;
  if(big){const f=104*u*(1+.18*(1-k));g.font=`700 ${f}px ${F}`;const bw=g.measureText(s1).width+90*u,bh=170*u;g.fillStyle='rgba(14,20,28,.84)';g.beginPath();g.roundRect(W/2-bw/2,ly*H-bh/2-4*u,bw,bh,34*u);g.fill();g.fillStyle=C;g.fillText(s1,W/2,ly*H);g.restore();continue;}
  g.font=`700 ${50*u}px ${F}`;const w1=g.measureText(s1).width;g.font=`600 ${34*u}px ${F}`;const w2=s2?g.measureText(s2).width:0,w=Math.max(w1,w2)+56*u,h=(s2?128:84)*u,X=Math.min(W-w/2-40*u,Math.max(w/2+40*u,lx*W)),Y=ly*H;
  const q=M(p,node);if(q){const ax=q[0]*W,ay=q[1]*H,dy=ay>Y?h/2:-h/2,ex=X+(ax-X)*k,ey=Y+dy+(ay-Y-dy)*k;g.lineWidth=5*u;g.strokeStyle='rgba(0,0,0,.45)';g.beginPath();g.moveTo(X,Y+dy);g.lineTo(ex,ey);g.stroke();g.lineWidth=2.6*u;g.strokeStyle='#fff';g.stroke();if(k>.9){g.fillStyle='rgba(0,0,0,.4)';g.beginPath();g.arc(ax,ay,13*u,0,7);g.fill();g.fillStyle=C;g.beginPath();g.arc(ax,ay,8.5*u,0,7);g.fill();g.lineWidth=2.5*u;g.stroke();}}
  g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=18*u;g.fillStyle='rgba(14,20,28,.80)';g.beginPath();g.roundRect(X-w/2,Y-h/2,w,h,20*u);g.fill();g.shadowBlur=0;g.fillStyle=C;g.beginPath();g.roundRect(X+w/2-11*u,Y-h/2+16*u,5*u,h-32*u,3*u);g.fill();
  g.fillStyle='#fff';g.font=`700 ${50*u}px ${F}`;g.fillText(s1,X,Y-(s2?24*u:-1*u));if(s2){g.fillStyle=C==='#ffffff'?'#c9d6e2':C;g.font=`600 ${34*u}px ${F}`;g.fillText(s2,X,Y+34*u);}g.restore();}
 // honest note: inside views are slowed down
 const sl=[[28.8,41.4],[47.2,52.4]].map(([a,b])=>Math.min(1,Math.max(0,(t-a)/.4),Math.max(0,(b-t)/.4))).reduce((a,b)=>Math.max(a,b),0);if(sl>0){g.save();g.globalAlpha=sl*.82;g.font=`600 ${30*u}px ${F}`;g.fillStyle='#fff';g.shadowColor='rgba(0,0,0,.8)';g.shadowBlur=10*u;g.fillText('حرکت ورو ښودل شوی',W/2,H*.075);g.restore();}
}
