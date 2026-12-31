// 750 kW three-stage, three-point-suspension turbine after the NREL Gearbox Reliability Collaborative machine.
// Gear teeth, helix angles, face widths and layout: NREL/TP-5000-51885 (fig. 3-5) and NREL/TP-5000-54530 (table 2.1).
import {T} from './core.js';import * as M from './mech.js';
const {TAU,V2,V3,turn,ring,extrude,circle,rrect,gear,ringGear,box,merge,at,bolts,mesh,bearing,Cut,metal,pitchR,toothOutline}=M;
const D=Math.PI/180;
export const Z={ring:99,planet:39,sun:21,lg:82,lp:23,hg:88,hp:22},MN={ps:.010,ls:.00825,hs:.005},B={ps:7.4947*D,ls:14*D,hs:14*D},RATIO=(1+99/21)*(82/23)*(88/22);
const aP=pitchR(39,MN.ps,B.ps)+pitchR(21,MN.ps,B.ps),aL=pitchR(82,MN.ls,B.ls)+pitchR(23,MN.ls,B.ls),aH=pitchR(88,MN.hs,B.hs)+pitchR(22,MN.hs,B.hs);
const psi1=Math.atan2(-.198,.40),IM=[aL*Math.cos(psi1),aL*Math.sin(psi1)],psi2=Math.atan2(.18,.22),HS=[IM[0]+aH*Math.cos(psi2),IM[1]+aH*Math.sin(psi2)];
export const DIM={aP,aL,aH,IM,HS,HUBX:-2.42,GX:.40,GEN:[2.98,4.42],TOWER:50,TIP:24.1};
// all shaft angles from the rotor angle, in mesh
export function angles(th){
  const s=th*(1+Z.ring/Z.sun),pl=[0,1,2].map(i=>{const f=th+i*TAU/3,fs=(f-s)*Z.sun/TAU;return f+Math.PI-(.5-fs)*TAU/Z.planet;});
  const f1=(psi1-s)*Z.lg/TAU,im=psi1+Math.PI-(.5-f1)*TAU/Z.lp,f3=(psi2-im)*Z.hg/TAU,hs=psi2+Math.PI-(.5-f3)*TAU/Z.hp;return{carrier:th,sun:s,planet:pl,ls:s,im,hs};
}
export const ringPhase=(()=>{const a=angles(0),g=(0-a.planet[0])*Z.planet/TAU;return -g*TAU/Z.ring;})();
export function buildTurbine({lod=1}={}){
  const T0=new T.Group(),nac=new T.Group();nac.position.y=DIM.TOWER;T0.add(nac);const gb=new T.Group();gb.position.x=DIM.GX;nac.add(gb);const rotor=new T.Group();rotor.position.x=DIM.HUBX;nac.add(rotor);
  const cN=new Cut(nac),cG=new Cut(gb),cX=new Cut(gb),cE=new Cut(nac),cB=new Cut(rotor),cT=new Cut(T0),cM=new Cut(gb),cuts=[cN,cG,cX,cE,cB,cT,cM];cuts.forEach(c=>c.off());cX.u.cB0=cG.u.cB0;cX.u.cB1=cG.u.cB1;cM.u.cB0=cG.u.cB0;cM.u.cB1=cG.u.cB1;
  const m={
    gel:metal({color:0xe9ebea,metal:0,rough:.34,grain:.12,scale:3,coat:.35}),cover:metal({color:0xeceeed,metal:0,rough:.36,grain:.12,scale:3,coat:.35,cut:cN,cap:0xd9a441}),
    blade:metal({color:0xeef0ef,metal:0,rough:.32,grain:.1,scale:2,coat:.4,cut:cB,cap:0xd8b56a}),web:metal({color:0xcdbb86,metal:0,rough:.7,grain:.3,cut:cB,cap:0xc98f3a}),
    tower:metal({color:0xe6e8e8,metal:0,rough:.42,grain:.12,scale:2,cut:cT,cap:0x9aa3ab}),
    hub:metal({color:0x8d949a,metal:.15,rough:.5}),frame:metal({color:0x6d747d,metal:.1,rough:.55}),frameG:metal({color:0x6d747d,metal:.1,rough:.55,cut:cG,cap:0x9aa3ad}),
    blue:metal({color:0x0d5f9e,metal:.12,rough:.42,coat:.3,cut:cG,cap:0x2f8fd6}),blueX:metal({color:0x0d5f9e,metal:.12,rough:.42,coat:.3,cut:cX,cap:0x2f8fd6}),
    red:metal({color:0xa51d1c,metal:.12,rough:.42,coat:.25,cut:cX,cap:0xd84a3c}),
    steel:metal({color:0xb3b8bd,metal:.95,rough:.36,cut:cX,cap:0xc9ced4}),steelN:metal({color:0xaeb4ba,metal:.95,rough:.38}),dark:metal({color:0x5a6067,metal:.85,rough:.45,cut:cX,cap:0x8b9298}),
    sun:metal({color:0xd8a53c,metal:.9,rough:.34,cut:cX,cap:0xf0b93e}),planet:metal({color:0xb9c0c6,metal:.95,rough:.33,cut:cX,cap:0xd5dade}),
    race:metal({color:0xc9cdd2,metal:.95,rough:.22,cut:cX,cap:0xb9c4cc}),raceG:metal({color:0xc9cdd2,metal:.95,rough:.22,cut:cG,cap:0xb9c4cc}),raceM:metal({color:0xc9cdd2,metal:.95,rough:.22,cut:cM,cap:0xb9c4cc}),roller:metal({color:0xe3e6e9,metal:.95,rough:.14,cut:cX,cap:0xe8edf0}),rollerN:metal({color:0xe3e6e9,metal:.95,rough:.14}),raceN:metal({color:0xc9cdd2,metal:.95,rough:.22}),
    house:metal({color:0x4f7f8f,metal:.12,rough:.45,cut:cM,cap:0x7fb6c4}),bolt:metal({color:0x8f959b,metal:.9,rough:.4}),boltB:metal({color:0x8f959b,metal:.9,rough:.4,cut:cX,cap:0xb9bec4}),boltX:metal({color:0x8f959b,metal:.9,rough:.4,cut:cG,cap:0xb9bec4}),
    green:metal({color:0x2f8a3d,metal:.1,rough:.42,coat:.3,cut:cE,cap:0x58c06a}),lam:metal({color:0x7d848b,metal:.8,rough:.42,grain:.8,scale:60,cut:cE,cap:0x9aa4ad}),copper:metal({color:0xc8672a,metal:.95,rough:.32,cut:cE,cap:0xe58a45}),rotorLam:metal({color:0x565c63,metal:.85,rough:.42,grain:.7,scale:70}),alu:metal({color:0xd2d6da,metal:.95,rough:.34}),
    disc:metal({color:0xa2a7ac,metal:.95,rough:.3,grain:.7,scale:40}),caliper:metal({color:0xd08a16,metal:.15,rough:.45}),tube:metal({color:0xd9c98f,metal:0,rough:.45,coat:.3}),rubber:metal({color:0x15171a,metal:0,rough:.8,cut:cG,cap:0x24282c}),black:metal({color:0x17191c,metal:0,rough:.6}),cable:metal({color:0x101214,metal:0,rough:.55}),grey:metal({color:0x9ba3aa,metal:.1,rough:.5}),redS:metal({color:0xb3261e,metal:0,rough:.4,coat:.3})};
  const A=[];// things that turn: fn(angles)
  const spin=(o,f)=>A.push(a=>{o.rotation.x=f(a);});
  // ---------- rotor: hub casting with three flanges, spinner, blades
  {const hub=merge([turn([[-.60,.0],[-.60,.30],[-.52,.44],[-.30,.60],[0,.66],[.30,.60],[.52,.46],[.62,.40],[.62,.0]],64),ring(.60,.70,0,.44,.01),...[0,1,2].flatMap(i=>[at(ring(.35,.80,.34,.50,.012,56),0,0,0,0,0,Math.PI/2).applyMatrix4(new T.Matrix4().makeRotationX(i*TAU/3)),at(ring(.735,.80,.33,.56,.01,56),0,0,0,0,0,Math.PI/2).applyMatrix4(new T.Matrix4().makeRotationX(i*TAU/3))])]);mesh(hub,m.hub,rotor);
   for(let i=0;i<3;i++){const g=new T.Group();g.rotation.x=i*TAU/3;rotor.add(g);mesh(at(bolts(36,.525,.735,-1,.014),0,0,0,0,0,Math.PI/2),m.bolt,g);blade(g,m,i===0);}
   const sp=[],sq=[];for(let i=0;i<=22;i++){const u=i/22*Math.PI/2,x=-1.12*Math.cos(u),r=1.02*Math.sin(u);sp.push([x-.05,r]);sq.unshift([x-.05+.022*Math.cos(u)+.002,Math.max(0,r-.022*Math.sin(u))]);}
   const spg=turn([...sp,[.42,1.06],[.42,1.035],...sq],96,.4),ms=metal({color:0xeceeed,metal:0,rough:.34,grain:.1,coat:.4,cut:cN,cap:0xd9a441});mesh(spg,ms,rotor);}
  // ---------- main shaft + spherical roller main bearing in its pillow block
  const shaft=new T.Group();nac.add(shaft);spin(shaft,a=>a.carrier);
  mesh(turn([[-1.72,.09],[-1.72,.42],[-1.64,.42],[-1.60,.27],[-1.42,.235],[-1.38,.225],[-.98,.225],[-.94,.215],[-.55,.195],[.16,.17],[.16,.09]],96),m.steel,shaft);mesh(bolts(28,.365,-1.64,1,.018),m.boltB,shaft);
  const mb=bearing(-1.33,-1.05,.225,.42,{race:m.race,raceCut:m.raceM,roller:m.roller},nac,{rows:2,barrel:.10,n:22});A.push(a=>mb.spin(a.carrier));
  {const O=[];const n=40;for(let i=0;i<=n;i++){const t=-.5*Math.PI*.62+i/n*(Math.PI*1.24);O.push(V2(.53*Math.cos(t),.53*Math.sin(t)));}O.push(V2(-.34,.70),V2(-.52,.74),V2(-.52,-.74),V2(-.34,-.70));
   mesh(extrude(O,[circle(.42,64)],-1.37,-1.01),m.house,nac);for(const s of[-1,1])mesh(merge([ring(s<0?-1.41:-.97,s<0?-1.37:-1.01+.04,.24,.46,.006)].map(g=>g)),m.house,nac);
   mesh(at(bolts(12,.44,-1.41,-1,.013),0),m.bolt,nac).visible=false;}
  // ---------- gearbox
  const [ps0,ps1]=[.24,.47],pm=(ps0+ps1)/2;
  const carr=new T.Group();gb.add(carr);spin(carr,a=>a.carrier);
  {const holes=[0,1,2].map(i=>circle(.075,32,aP*Math.cos(i*TAU/3),aP*Math.sin(i*TAU/3)));
   mesh(turn([[-.36,.17],[-.36,.262],[-.02,.262],[.0,.25],[.12,.25],[.15,.29],[.15,.17]],96),m.dark,carr); // hollow input shaft of the carrier
   mesh(ring(-.40,-.20,.262,.43,.012),m.steel,carr);mesh(bolts(20,.35,-.40,-1,.016),m.boltB,carr); // shrink disc
   mesh(extrude(circle(.455,96),[circle(.12,48),...holes],.15,.215),m.red,carr);mesh(extrude(circle(.455,96),[circle(.17,48),...holes],.495,.555),m.red,carr);
   mesh(ring(.555,.66,.17,.225,.005),m.red,carr);
   // webs between the planets
   for(let i=0;i<3;i++){const c=(i+.5)*TAU/3,w=.30,O=[];for(let k=0;k<=8;k++)O.push(V2(.452*Math.cos(c-w+2*w*k/8),.452*Math.sin(c-w+2*w*k/8)));for(let k=8;k>=0;k--)O.push(V2(.30*Math.cos(c-w*.45+.9*w*k/8),.30*Math.sin(c-w*.45+.9*w*k/8)));mesh(extrude(O,[],.21,.50),m.red,carr);}
   const plA=[];for(let i=0;i<3;i++){const g=new T.Group();g.position.set(0,aP*Math.cos(i*TAU/3),aP*Math.sin(i*TAU/3));carr.add(g);mesh(ring(.135,.57,.02,.075,.006),m.dark,g);const p=mesh(gear(39,MN.ps,B.ps,-1,ps0+.001,ps1-.001,.135),m.planet,g);
     const b1=bearing(.245,.352,.075,.135,{race:m.race,roller:m.roller},g,{n:15}),b2=bearing(.358,.465,.075,.135,{race:m.race,roller:m.roller},g,{n:15});A.push(a=>{const r=a.planet[i]-a.carrier;p.rotation.x=r;b1.spin(0,r);b2.spin(0,r);});}
   const pa=bearing(.03,.12,.25,.35,{race:m.race,raceCut:m.raceG,roller:m.roller},gb,{}),pb=bearing(.575,.645,.225,.30,{race:m.race,raceCut:m.raceG,roller:m.roller},gb,{});A.push(a=>{pa.spin(a.carrier);pb.spin(a.carrier);});}
  // two copies of the housing exist: one obeys the side cut, one the cross-section cut; only one is shown
  const hous={g:new T.Group()};gb.add(hous.g);
  {const arm=(()=>{const O=[],s=.93,c=-.06,R=.60,r=.155;const N=30,f=Math.asin(.36);for(let i=0;i<=N;i++){const t=-(Math.PI/2-f)+i/N*2*(Math.PI/2-f);O.push(V2(R*Math.cos(t),R*Math.sin(t)));}for(let i=0;i<=14;i++){const t=-.12+i/14*(Math.PI+.12);O.push(V2(c+r*Math.cos(t),s+r*Math.sin(t)));}for(let i=1;i<N;i++){const t=Math.PI-(Math.PI/2-f)+i/N*2*(Math.PI/2-f);O.push(V2(R*Math.cos(t),R*Math.sin(t)));}for(let i=0;i<=14;i++){const t=-Math.PI+i/14*(Math.PI+.12);O.push(V2(c+r*Math.cos(t),-s+r*Math.sin(t)));}return O;})();
   const front=()=>[turn([[.0,.275],[.0,.40],[.03,.41],[.10,.44],[.205,.575],[.205,.60],[.238,.60],[.238,.515],[.225,.515],[.135,.385],[.135,.35],[.022,.35],[.022,.275]],120),extrude(arm,[circle(.43,72),circle(.085,28,-.06,.93),circle(.085,28,-.06,-.93)],.10,.205)];
   const rg=ringGear(99,MN.ps,B.ps,-1,.24,.47,.60,{layers:8});rg.applyMatrix4(new T.Matrix4().makeRotationX(ringPhase));
   front().forEach(g=>mesh(g,m.blue,hous.g));mesh(rg,m.blue,hous.g);
   mesh(bolts(36,.572,.205-.105,-1,.014),m.boltX,hous.g);
   // rear case: walls follow the three shaft centres
   const [iy,iz]=IM,[hy,hz]=HS,hull=(r,o=0)=>{const P=[];for(const[y,z,R]of[[0,0,.60-o],[-.30,.30,.30-o],[-.30,-.30,.30-o],[iy,iz,.30-o],[hy,hz,.20-o],[.30,.26,.24-o],[-.42,.24,.2-o],[-.42,-.24,.2-o]])for(let i=0;i<48;i++)P.push([y+R*Math.cos(i/48*TAU),z+R*Math.sin(i/48*TAU)]);P.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const cr=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]),L=[],U=[];for(const p of P){while(L.length>1&&cr(L.at(-2),L.at(-1),p)<=0)L.pop();L.push(p);}for(const p of P.reverse()){while(U.length>1&&cr(U.at(-2),U.at(-1),p)<=0)U.pop();U.push(p);}return[...L.slice(0,-1),...U.slice(0,-1)].map(p=>V2(...p));};
   const W=hull(0),I=hull(0,.03);
   const back=[extrude(W,[circle(.52,72)],.472,.50),extrude(W,[I],.50,1.235),extrude(W,[circle(.13,40),circle(.095,36,iy,iz),circle(.085,36,hy,hz)],1.235,1.275),
     // inner wall that carries the upwind bearings
     extrude(I,[circle(.30,56),circle(.085,36,iy,iz),circle(.075,36,hy,hz)],.565,.655),
     ring(1.20,1.262,.115+.02,.21,.004)];
   for(let i=0;i<9;i++){const y=-.50+i*.125;for(const s of[-1,1]){let z=0;for(let k=0;k<I.length;k++){const p=W[k],q=W[(k+1)%W.length];if((p.x-y)*(q.x-y)<=0&&p.x!==q.x){const v=p.y+(q.y-p.y)*(y-p.x)/(q.x-p.x);if(v*s>z*s)z=v;}}back.push(box(.52,1.24,y-.013,y+.013,Math.min(z-.02*s,z+.045*s),Math.max(z-.02*s,z+.045*s),.008));}}
   back.forEach(g=>mesh(g,m.blue,hous.g));mesh(merge([[0,0,.18,14],[iy,iz,.125,8],[hy,hz,.115,8]].map(([y,z,R,n])=>at(bolts(n,R,1.275,1,.011),0,y,z))),m.boltX,hous.g);
   for(const s of[-1,1]){mesh(at(ring(.06,.245,.04,.085,.004,40),0,-.06,s*.93),m.rubber,hous.g);mesh(at(ring(-.02,.33,0,.04,.004,28),0,-.06,s*.93),m.boltX,gb);
     for(const x of[-.02,.25])mesh(extrude([...rrect(.26,.80,.03,-.42,s*.93)],[],x,x+.055),m.frameG,gb);mesh(box(-.06,.35,-.86,-.80,s*.93-.17,s*.93+.17),m.frame,gb);}
  }
  // sun shaft (floats, splined into the hollow low-speed shaft)
  const sunG=new T.Group();gb.add(sunG);spin(sunG,a=>a.sun);mesh(gear(21,MN.ps,B.ps,1,ps0+.004,ps1-.004,0),m.sun,sunG);mesh(turn([[.474,0],[.474,.085],[.50,.078],[.98,.07],[1.0,.066],[1.0,0]],56),m.sun,sunG);mesh(ring(.20,.236,0,.085,.006),m.sun,sunG);mesh(extrude(toothOutline(30,.0045,0),[],1.0,1.14),m.sun,sunG);
  const lsG=new T.Group();gb.add(lsG);spin(lsG,a=>a.ls);{const h=[];for(let i=0;i<8;i++)h.push(circle(.035,20,.235*Math.cos(i/8*TAU),.235*Math.sin(i/8*TAU)));mesh(gear(82,MN.ls,B.ls,1,.93,1.10,.125,{holes:h}),m.steel,lsG);mesh(turn([[.66,.09],[.66,.115],[.90,.125],[.925,.16],[1.105,.16],[1.115,.115],[1.262,.115],[1.262,.072],[1.0,.072],[.98,.09]],64),m.dark,lsG);}
  const imG=new T.Group();imG.position.set(0,...IM);gb.add(imG);spin(imG,a=>a.im);mesh(gear(23,MN.ls,B.ls,-1,.922,1.108,0),m.sun,imG);mesh(gear(88,MN.hs,B.hs,-1,.70,.81,.075),m.steel,imG);mesh(turn([[.57,0],[.57,.045],[.655,.045],[.66,.055],[.69,.075],[.90,.075],[.918,.08],[1.11,.08],[1.12,.055],[1.262,.05],[1.262,0]],48),m.dark,imG);mesh(ring(.672,.698,.074,.12,.004),m.steel,imG);
  const hsG=new T.Group();hsG.position.set(0,...HS);gb.add(hsG);spin(hsG,a=>a.hs);mesh(gear(22,MN.hs,B.hs,1,.695,.815,0),m.sun,hsG);mesh(turn([[.57,0],[.57,.036],[.655,.036],[.69,.044],[.695,.048],[.815,.048],[.84,.05],[1.12,.05],[1.13,.045],[1.62,.04],[1.62,0]],48),m.dark,hsG);
  const R3={race:m.race,raceCut:m.raceG,roller:m.roller};
  const add=(c,x0,x1,ri,ro,k,o)=>{const g=new T.Group();if(c)g.position.set(0,...c);gb.add(g);const b=bearing(x0,x1,ri,ro,R3,g,o);A.push(a=>b.spin(a[k]));};
  add(IM,.57,.65,.045,.085,'im',{});add(HS,.57,.65,.036,.075,'hs',{});add(null,.67,.74,.118,.175,'ls',{});
  for(const[c,ri,ro,k]of[[null,.115,.18,'ls'],[IM,.05,.095,'im'],[HS,.045,.085,'hs']])for(const x of[1.135,1.20])add(c,x,x+.058,ri,ro,k,{taper:.18});
  // ---------- brake disc + caliper, coupling
  {const g=hsG;mesh(ring(1.47,1.56,.04,.11,.005),m.steelN,g);const h=[];for(let r=0;r<2;r++)for(let i=0;i<18;i++){const a=(i+r*.5)/18*TAU,R=.225+r*.06;h.push(circle(.011,10,R*Math.cos(a),R*Math.sin(a)));}mesh(extrude(circle(.33,96),[circle(.045,32),...h],1.50,1.53),m.disc,g);mesh(bolts(10,.085,1.56,1,.009),m.bolt,g);
   const cal=new T.Group();cal.position.set(1.515,...HS);gb.add(cal);cal.rotation.x=-Math.PI*.62;mesh(merge([box(-.095,-.022,.215,.40,-.11,.11,.03),box(.022,.095,.215,.40,-.11,.11,.03),box(-.095,.095,.345,.42,-.10,.10,.02),at(ring(-.15,-.09,0,.05),0,.28,0),at(ring(.09,.15,0,.05),0,.28,0)]),m.caliper,cal);mesh(box(-.018,.018,.225,.335,-.085,.085),m.black,cal);
   const cp=new T.Group();cp.position.set(DIM.GX,...HS);nac.add(cp);spin(cp,a=>a.hs);const x0=1.62,x1=2.44;
   for(const[x,s]of[[x0-.05,1],[x1+.05,-1]]){mesh(turn([[x,0],[x,.075],[x+s*.05,.075],[x+s*.055,.13],[x+s*.085,.13],[x+s*.085,0]],48),m.steelN,cp);mesh(ring(Math.min(x+s*.092,x+s*.106),Math.max(x+s*.092,x+s*.106),.05,.125,.002),m.alu,cp);mesh(ring(Math.min(x+s*.112,x+s*.14),Math.max(x+s*.112,x+s*.14),0,.13,.004),m.steelN,cp);mesh(bolts(6,.105,x+s*.14,s,.011),m.bolt,cp);}
   mesh(ring(x0+.09,x1-.09,.078,.09,.002),m.tube,cp);mesh(ring((x0+x1)/2-.05,(x0+x1)/2-.02,.09,.0915,.001),m.redS,cp);}
  // ---------- generator (4/6-pole induction, two windings)
  {const g=new T.Group();g.position.set(0,...HS);nac.add(g);const [a,b]=DIM.GEN,x0=a+.24,x1=b-.24;
   mesh(turn([[a+.05,.30],[a+.05,.44],[a+.09,.47],[b-.09,.47],[b-.05,.44],[b-.05,.30],[b-.09,.30],[b-.09,.43],[a+.09,.43],[a+.09,.30]],96),m.green,g);
   for(const x of[a+.14,b-.14,(a+b)/2])mesh(ring(x-.02,x+.02,.468,.492,.004),m.green,g);
   for(const[x,s]of[[a,1],[b,-1]]){mesh(turn([[x,.09],[x,.17],[x+s*.04,.20],[x+s*.05,.31],[x+s*.08,.31],[x+s*.08,.19],[x+s*.11,.17],[x+s*.11,.09]],72),m.green,g);mesh(bolts(12,.275,x+s*.05,-s,.011),m.bolt,g);}
   mesh(extrude(toothOutline(1,1,0).length?slotted(.212,.424,48):[],[],x0,x1),m.lam,g);
   // coils: straight copper in every slot, end turns that lean over to the slot one pole-pitch away
   {const L=[];for(let i=0;i<48;i++){const t=(i+.5)/48*TAU;L.push(at(box(x0-.02,x1+.02,.222,.288,-.0088,.0088,.004),0,0,0,t));}
    const n=48;for(const s of[-1,1])for(let i=0;i<n;i++){const t0=(i+.5)/n*TAU,xe=s<0?x0:x1,P=[];for(let k=0;k<=12;k++){const u=k/12,ang=t0+u*TAU*11/48,r=.24+.038*u,x=xe+s*(.015+.125*Math.sin(Math.PI*u));P.push(V3(x,r*Math.cos(ang),r*Math.sin(ang)));}const tg=new T.TubeGeometry(new T.CatmullRomCurve3(P),22,.0125,7);L.push(tg);}
    mesh(merge(L),m.copper,g);const lash=[];for(const s of[-1,1])lash.push(ring((s<0?x0:x1)+s*.095-.006,(s<0?x0:x1)+s*.095+.006,.225,.292,.003));mesh(merge(lash),metal({color:0xe8dfc8,metal:0,rough:.8,cut:cE}),g);}
   const r=new T.Group();g.add(r);spin(r,a=>a.hs);mesh(extrude(slotted2(.2075,40),[],x0+.005,x1-.005,{twist:.16,layers:10,sm:.4}),m.rotorLam,r);
   {const L=[];for(const s of[-1,1]){const x=s<0?x0+.005:x1-.005;L.push(ring(Math.min(x,x+s*.03),Math.max(x,x+s*.03),.12,.203,.003));for(let i=0;i<12;i++)L.push(at(box(Math.min(x+s*.03,x+s*.075),Math.max(x+s*.03,x+s*.075),.13,.198,-.004,.004,.002),0,0,0,i/12*TAU));}for(let i=0;i<40;i++){const O=rrect(.0105,.03,.004,.190,0,2);L.push(extrude(O,[],x0+.0,x1-.0,{twist:.16,layers:10}).applyMatrix4(new T.Matrix4().makeRotationX(i/40*TAU)));}mesh(merge(L),m.alu,r);}
   mesh(turn([[a-.17,0],[a-.17,.048],[a-.01,.048],[a+.0,.055],[a+.10,.055],[a+.12,.07],[x0,.075],[x0,.125],[x1,.125],[x1,.075],[b-.12,.07],[b-.10,.055],[b+.02,.055],[b+.02,0]],56),m.steelN,r);
   for(const x of[a+.02,b-.09]){const bb=bearing(x,x+.07,.055,.10,{race:m.raceN,roller:m.rollerN},g,{n:11});A.push(q=>bb.spin(q.hs));}
   mesh(merge([box(a+.35,b-.35,.42,.70,-.62,-.36,.02)]),m.green,g).position.y=-.35;
   for(const s of[-1,1])mesh(merge([box(a+.12,b-.12,-.50,-.44,s*.42-.12,s*.42+.12),box(a+.12,a+.17,-.47,-.12,s*.40-.09,s*.40+.09),box(b-.17,b-.12,-.47,-.12,s*.40-.09,s*.40+.09)]),m.green,g);
   for(const s of[-1,1])mesh(merge([box(a,b,-1.36-.02,-.50,s*.42-.13,s*.42-.10,.004),box(a,b,-1.38,-.5,s*.42+.10,s*.42+.13,.004),box(a,b,-.53,-.5,s*.42-.15,s*.42+.15,.004)].map(g=>g)),m.frame,g);}
  // ---------- bedplate, yaw, cabinets, cover, instruments
  {const L=[];for(const s of[-1,1]){const O=[[-1.55,-.52],[-.55,-.80],[4.75,-.80],[4.75,-1.0],[.95,-1.18],[-.95,-1.18],[-1.55,-.80]].map(p=>V2(...p));
     const e=(w0,w1)=>{const g=extrude(O.map(p=>V2(p.x,p.y)),[],w0,w1);const p=g.attributes.position.array,n=g.attributes.normal.array;for(const q of[p,n])for(let i=0;i<q.length;i+=3){const[x,y,z]=[q[i],q[i+1],q[i+2]];q[i]=y;q[i+1]=z;q[i+2]=x;}return g;};L.push(e(s*.93-.13,s*.93-.10),e(s*.93+.10,s*.93+.13));}
     for(const s of[-1,1])L.push(box(-.55,4.75,-.82,-.785,s*.93-.16,s*.93+.16,.006));for(const x of[-1.5,-.62,.95,2.2,3.2,4.65])L.push(box(x,x+.06,-1.04,-.80,-.80,.80,.008));L.push(box(-1.58,-.80,-.56,-.52,-1.05,1.05,.01),box(-1.0,1.0,-1.2,-1.12,-1.02,1.02,.02));mesh(merge(L),m.frame,nac);
   const v=new T.Group();v.position.y=-1.3;v.rotation.z=Math.PI/2;nac.add(v);const yg=mesh(gear(120,.0155,0,0,-.10,.04,.80,{layers:1}),m.steelN,v);mesh(ring(.045,.10,.80,.99,.006),m.steelN,v);
   for(const[x,z]of[[-.45,-.94],[.55,-.94],[.55,.90]]){const r=Math.hypot(x,z),k=(.93+.112)/r,g=new T.Group();g.position.set(x*k,-1.3,z*k);nac.add(g);const p=new T.Group();p.rotation.z=Math.PI/2;g.add(p);mesh(gear(14,.0155,0,0,-.10,.04,0,{layers:1}),m.steelN,p);mesh(merge([ring(.05,.40,0,.12,.01),ring(.40,.62,0,.10,.01),ring(.62,.98,0,.125,.015)]),z<0?m.grey:m.grey,p);if(z>0)g.visible=false;}
   mesh(merge([box(3.0,4.3,-.78,-.55,-.78,-.70)]),m.black,nac).visible=false;
   mesh(box(1.7,2.5,-.78,.55,-1.02,-.70,.02),m.grey,nac);mesh(box(1.78,2.42,-.60,.45,-.705,-.695,.004),m.black,nac).visible=false; // top controller cabinet
   mesh(merge([box(.95,1.45,-.78,-.42,-1.0,-.62,.02),at(ring(0,.30,0,.09),1.05,-.30,-.82,0,0,0)]),m.redS,nac).visible=false;
   // power cables: terminal box -> down through the tower
   const C=[];for(let i=0;i<4;i++){const z=-.50+i*.045,c=new T.CatmullRomCurve3([V3(3.6,.25,HS[1]-.5),V3(3.5,-.35,-.62+i*.03),V3(3.1,-.72,-.55+i*.04),V3(1.5,-.76,-.45+i*.045),V3(.5,-.80,-.30+i*.045),V3(.12,-1.15,-.1+i*.05),V3(.05,-1.9,-.08+i*.05),V3(.05,-4,-.08+i*.05),V3(.05,-46,-.08+i*.05)],false,'catmullrom',.35);C.push(new T.TubeGeometry(c,260,.019,8));}mesh(merge(C),m.cable,nac);
   A.cable=C;
   // cover
   const S=[[-1.56,.98,1.04,-1.06],[-1.35,1.12,1.16,-1.12],[-.6,1.20,1.27,-1.16],[1.2,1.22,1.32,-1.16],[3.4,1.18,1.27,-1.12],[4.7,1.05,1.12,-1.02],[4.98,.90,.96,-.90]];
   const sec=(s,o)=>{const[x,w,t,b]=s,P=[],n=64;for(let i=0;i<n;i++){const a=i/n*TAU,c=Math.cos(a),d=Math.sin(a),e=2/4.6,q=v=>Math.sign(v)*Math.abs(v)**e;P.push([x,(t+b)/2+((t-b)/2-o)*q(c),(w-o)*q(d)]);}return P;};
   const fine=[];for(let i=0;i<S.length-1;i++)for(let k=0;k<6;k++)fine.push(S[i].map((v,j)=>v+(S[i+1][j]-v)*k/6));fine.push(S.at(-1));
   mesh(shell(fine.map(s=>sec(s,0)),fine.map(s=>sec(s,.045)),{open0:.80,cy0:0}),m.cover,nac);
   for(let i=0;i<3;i++){}
   // roof: hatch, wind vane, cup anemometer, light
   const roof0=nac.children.length;const rf=(x)=>1.325-(x>1.2?(x-1.2)*.028:0);mesh(box(1.5,2.4,rf(2)-.02,rf(2)+.035,-.45,.45,.02),m.gel,nac);
   const mast=(x,z,h)=>mesh(at(ring(0,h,0,.018,.002,16),x,rf(x)-.05,z,0,0,Math.PI/2),m.grey,nac);mast(4.3,-.35,.75);mast(4.3,.35,.75);mesh(at(ring(-.36,.36,0,.015,.002,14),4.3,rf(4.3)+.25,0,0,Math.PI/2,0),m.grey,nac);
   const cup=new T.Group();cup.position.set(4.3,rf(4.3)+.72,.35);nac.add(cup);const K=[];for(let i=0;i<3;i++){const a=i*TAU/3;const s=new T.SphereGeometry(.045,18,10,0,TAU,0,Math.PI/2);s.rotateX(Math.PI/2);s.rotateY(a);s.translate(.15*Math.cos(a),0,-.15*Math.sin(a));K.push(s.index?s:s);const r=ring(0,.15,0,.006,.001,8);r.rotateY(a);K.push(r);}mesh(merge(K),metal({color:0x1c1f22,metal:.1,rough:.5,side:T.DoubleSide}),cup);A.push((a,w)=>{cup.rotation.y=-(w||0);});
   const vane=new T.Group();vane.position.set(4.3,rf(4.3)+.74,-.35);nac.add(vane);mesh(merge([ring(-.20,.16,0,.008,.001,8),box(.10,.32,-.075,.075,-.003,.003,.001),ring(-.25,-.20,0,.02,.004,12)]),m.black,vane);A.push((a,w)=>{vane.rotation.y=.06*Math.sin((w||0)*.21);});nac.userData.roof=nac.children.slice(roof0);}
  // ---------- tower: tapered steel tube, flanges, door, ladder
  {const H=DIM.TOWER-1.45,P=[[0,1.62],[.02,1.62],[H-.12,.95],[H-.12,1.0],[H,1.0],[H,.80],[H-.12,.80],[H-.12,.925],[0,1.595]],g=turn(P.map(([x,r])=>[x,r]),96);const t=at(g,0,0,0,0,0,Math.PI/2);mesh(t,m.tower,T0);
   const rr=y=>1.62-(1.62-.95)*y/H;for(const y of[H*.34,H*.68])mesh(at(ring(-.006,.006,rr(y)-.01,rr(y)+.004,.001,96),0,y,0,0,0,Math.PI/2),m.tower,T0);
   mesh(at(ring(0,.35,0,2.3,.03,72),0,-.15,0,0,0,Math.PI/2),metal({color:0x9d9c97,metal:0,rough:.85,grain:.8,scale:6}),T0);
   const L=[];for(const s of[-1,1])L.push(at(ring(0,H-1,0,.02,.002,10),.62,1,s*.2-.35,0,0,Math.PI/2));for(let i=0;i<60;i++)L.push(at(ring(-.2,.2,0,.012,.001,8),.62,H-1-i*.3,-.35,0,Math.PI/2,0));mesh(merge(L),m.grey,T0);
   mesh(at(ring(0,.03,.30,.90,.004,48),0,H-2.4,0,0,0,Math.PI/2),m.tower,T0);}
  const api={root:T0,nac,gb,rotor,shaft,carr,sunG,lsG,imG,hsG,hous,cuts,cut:{N:cN,G:cG,X:cX,E:cE,B:cB,T:cT,M:cM},m,DIM,
    set(th,w=0){const a=angles(th);rotor.rotation.x=a.carrier;for(const f of A)f(a,w);},sync(){cuts.forEach(c=>c.sync());}};
  return api;
}
// stator lamination with semi-closed slots, as one outline ring cut at the bottom is avoided by a hole-free polygon fan: outer circle then inner slotted circle joined by a zero-width seam
function slotted(ri,ro,n){const O=[],k=96;for(let i=0;i<=k;i++)O.push(V2(ro*Math.cos(i/k*TAU-.0),ro*Math.sin(i/k*TAU)));const I=[];for(let i=0;i<n;i++){const a=(i+.5)/n*TAU,w=.0095,d=.29,o=.004,p=(r,h)=>V2(r*Math.cos(a+h/r),r*Math.sin(a+h/r));I.push(V2(ri*Math.cos(i/n*TAU),ri*Math.sin(i/n*TAU)),p(ri,-o),p(ri+.006,-o),p(ri+.009,-w),p(d,-w),p(d,w),p(ri+.009,w),p(ri+.006,o),p(ri,o));}I.push(I[0].clone());return[...O,...I.reverse()];}
function slotted2(r,n){const O=[];for(let i=0;i<n;i++){const a=i/n*TAU,p=(q,h)=>V2(q*Math.cos(a+h/q),q*Math.sin(a+h/q));O.push(p(r,-.0135),p(r,-.0018),p(r-.003,-.0018),p(r-.003,.0018),p(r,.0018),p(r,.0135));}return O;}
// closed shell between an outer and an inner stack of equal loops; front end carries a round opening, back end is closed
export function shell(O,I,{open0=0,cy0=0}={}){const m=new M.Mesher(),n=O[0].length,sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],nm=v=>{const l=Math.hypot(...v)||1;return v.map(x=>x/l);};
  const side=(S,f)=>{const o=m.p.length/3;for(let j=0;j<S.length;j++)for(let i=0;i<n;i++){const a=S[j][(i+1)%n],b=S[j][(i-1+n)%n],c=S[Math.min(j+1,S.length-1)][i],d=S[Math.max(j-1,0)][i];let N=nm(cr(sub(c,d),sub(a,b)));m.v(S[j][i],f?N.map(v=>-v):N);}
    for(let j=0;j<S.length-1;j++)for(let i=0;i<n;i++){const a=o+j*n+i,b=o+j*n+(i+1)%n,c=a+n,d=b+n;f?m.i.push(a,c,b,b,c,d):m.i.push(a,b,c,b,d,c);}};
  side(O,true);side(I,false);
  const cap=(P,Q,s)=>{const o=m.p.length/3;for(let i=0;i<n;i++){m.v(P[i],[s,0,0]);m.v(Q[i],[s,0,0]);}for(let i=0;i<n;i++){const a=o+i*2,b=o+((i+1)%n)*2;s>0?m.i.push(a,b,a+1,b,b+1,a+1):m.i.push(a,a+1,b,b,a+1,b+1);}};
  const hole=(L,x,r)=>L.map(p=>{const d=Math.hypot(p[1]-cy0,p[2]);return[x,cy0+(p[1]-cy0)/d*r,p[2]/d*r];}),x0=O[0][0][0],x1=O.at(-1)[0][0];
  cap(O[0],hole(O[0],x0,open0),-1);cap(I[0].map(p=>[x0+.045,p[1],p[2]]),hole(O[0],x0+.045,open0),1);
  cap(O.at(-1),hole(O.at(-1),x1,.001),1);cap(I.at(-1).map(p=>[x1-.045,p[1],p[2]]),hole(O.at(-1),x1-.045,.001),-1);return m.done();}
// ---------- blade: 44xx-family sections, twist and chord like a 23 m stall blade; hollow, two shear webs
export const STA=[[.80,1.0,1,0],[1.6,1.02,1,2],[3.0,1.35,.62,14],[4.8,1.92,.34,15.5],[7,1.80,.27,11],[10,1.52,.225,7.2],[14,1.20,.19,4],[18,.92,.17,1.8],[21.5,.70,.155,.6],[23.4,.50,.145,.1],[23.95,.28,.14,0],[24.1,.08,.13,0]];
export const station=r=>{let i=0;while(i<STA.length-2&&STA[i+1][0]<r)i++;const a=STA[i],b=STA[i+1],u=Math.min(1,Math.max(0,(r-a[0])/(b[0]-a[0]))),s=u*u*(3-2*u);return[r,...[1,2,3].map(k=>a[k]+(b[k]-a[k])*(i>1&&i<9?u:s))];};
export function foil(t,n=40,m=.04,p=.4){const O=[];const f=(x,s)=>{const y=5*t*(.2969*Math.sqrt(x)-.126*x-.3516*x*x+.2843*x**3-.1036*x**4),c=x<p?m/p**2*(2*p*x-x*x):m/(1-p)**2*(1-2*p+2*p*x-x*x),d=x<p?2*m/p**2*(p-x):2*m/(1-p)**2*(p-x),a=Math.atan(d);return[x-s*y*Math.sin(a),c+s*y*Math.cos(a)];};
  for(let i=0;i<=n;i++)O.push(f(.5*(1+Math.cos(i/n*Math.PI)),1));for(let i=1;i<n;i++)O.push(f(.5*(1-Math.cos(i/n*Math.PI)),-1));return O;} // TE -> upper -> LE -> lower
export const place=(r,ch,tw,c,y)=>{const b=(tw+2)*D,s=Math.sin(b),k=Math.cos(b),q=(.3-c)*ch,h=y*ch;return[-s*q+k*h,r,k*q+s*h];};
function loops(r,off){const[,ch,th,tw]=station(r),n=40,F=foil(Math.min(th,.45),n,.04*Math.min(1,(1-th)*1.5)),w=Math.min(1,Math.max(0,(th-.34)/.66));
  const P=F.map(([c,y],i)=>{const a=i/n*Math.PI,cc=.3+.5*Math.cos(a)*1.0,cy=.5*Math.sin(a);return[c*(1-w)+cc*w,y*(1-w)+cy*w];});
  if(off){const o=off/ch,N=P.length,Q=P.map((p,i)=>{const a=P[(i+1)%N],b=P[(i-1+N)%N],dx=a[0]-b[0],dy=a[1]-b[1],l=Math.hypot(dx,dy)||1;return[p[0]-dy/l*o,p[1]+dx/l*o];});const te=Math.max(...Q.map(q=>q[0]))-o*3;return Q.map(([x,y])=>place(r,ch,tw,Math.min(x,te),x>te?y*.2+Q[0][1]*0:y));}
  return P.map(([x,y])=>place(r,ch,tw,x,y));}
function blade(g,m,webs){const R=[];for(let i=0;i<=70;i++){const u=i/70;R.push(.80+(24.1-.80)*(u<.5?u*.9:.45+(u-.5)*1.1));}
  const mk=(off)=>R.map(r=>loops(r,Math.min(off,station(r)[1]*.03)));const O=mk(0),I=mk(.022),q=new M.Mesher(),n=O[0].length,sub=(a,b)=>a.map((v,i)=>v-b[i]),cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],nm=v=>{const l=Math.hypot(...v)||1;return v.map(x=>x/l);};
  const side=(S,f)=>{const o=q.p.length/3;for(let j=0;j<S.length;j++)for(let i=0;i<n;i++){const N=nm(cr(sub(S[Math.min(j+1,S.length-1)][i],S[Math.max(j-1,0)][i]),sub(S[j][(i+1)%n],S[j][(i-1+n)%n])));q.v(S[j][i],f?N:N.map(v=>-v));}for(let j=0;j<S.length-1;j++)for(let i=0;i<n;i++){const a=o+j*n+i,b=o+j*n+(i+1)%n,c=a+n,d=b+n;f?q.i.push(a,c,b,b,c,d):q.i.push(a,b,c,b,d,c);}};
  side(O,true);side(I,false);for(const[j,s]of[[0,-1],[R.length-1,1]]){const o=q.p.length/3;for(let i=0;i<n;i++){q.v(O[j][i],[0,s,0]);q.v(I[j][i],[0,s,0]);}for(let i=0;i<n;i++){const a=o+i*2,b=o+((i+1)%n)*2;s>0?q.i.push(a,b,a+1,b,b+1,a+1):q.i.push(a,a+1,b,b,a+1,b+1);}}
  const geo=q.done();M.fixWinding(geo);mesh(geo,m.blade,g);
  if(webs)for(const c of[.17,.48]){const w=new M.Mesher(),L=[];for(let i=0;i<=40;i++){const r=3.2+i/40*18.5,[,ch,th,tw]=station(r),F=foil(Math.min(th,.45)),up=yAt(F,c,1)-.026/ch,lo=yAt(F,c,-1)+.026/ch,h=.020/ch;L.push([place(r,ch,tw,c-h,up),place(r,ch,tw,c+h,up),place(r,ch,tw,c+h,lo),place(r,ch,tw,c-h,lo)]);}
    for(let k=0;k<4;k++){const o=w.p.length/3;for(const l of L){const a=l[k],b=l[(k+1)%4],N=nm(cr(sub(b,a),[0,1,0]));w.v(a,N);w.v(b,N);}for(let j=0;j<L.length-1;j++){const a=o+j*2;w.i.push(a,a+2,a+1,a+1,a+2,a+3);}}
    for(const[j,s]of[[0,-1],[40,1]]){const o=w.p.length/3;L[j].forEach(p=>w.v(p,[0,s,0]));w.i.push(o,o+1,o+2,o,o+2,o+3);}const wg=w.done();M.fixWinding(wg);mesh(wg,m.web,g);}}
const yAt=(F,c,s)=>{const n=(F.length)/2,A=s>0?F.slice(0,n+1):F.slice(n).concat([F[0]]);for(let i=0;i<A.length-1;i++){const a=A[i],b=A[i+1];if((a[0]-c)*(b[0]-c)<=0&&a[0]!==b[0])return a[1]+(b[1]-a[1])*(c-a[0])/(b[0]-a[0]);}return 0;};
