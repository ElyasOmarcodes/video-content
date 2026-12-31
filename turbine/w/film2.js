// second film: three secrets, a bicycle, the opened machine seen from both sides
import {T} from './core.js';import {setup} from './stage.js';import {path,streams} from './film.js';import * as P from './props.js';import {angles} from './turbine.js';import {airy} from './world.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),TAU=2*Math.PI,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*x*(x*(x*6-15)+10);};
export const LEN=101;
export let CUTZ=.0163;export const BIKE=[-43.1,38.4,3.72];// place of the bicycle and its heading
// camera runs. [time,[position],[target],fov,light radius,aperture,focus]. x is down the wind, +z the sunny side
const K=(bL,gd)=>[
 [0,[-49.6,1.05,43.4],[-13,15,10],64,34,0,20],[2.0,[-47.5,2.4,43],[-6,29,4],63,38,0,40],[4.2,[-46.5,6,43],[-3,36,3],62,40,0,40],[6.0,[-49,16,36],[-3,43,1],58,40,0,40],
 [7.3,[-40,42,-6],[-3,50,0],50,36,0,40],[8.4,[-14,51,-41],[-3,50.5,0],44,34,0,40],[9.6,[-3.6,51.6,-46],[-2.6,51,0],40,34,0,40],[10.8,[-19,50,-50],[-2.6,50,0],46,34,0,40],
 [12.8,[-58,49,-36],[-2.6,50,0],54,36,0,60],[15.6,[-92,50,-5],[-2,50,0],52,38,0,90],[18.2,[-95,52,6],[-2,50,0],52,38,0,90],
 [20.2,[-58,60,66],[0,49,0],54,38,0,90],[24.2,[-12,57,84],[3,49.5,0],50,38,0,90],
 [25.6,[-15,59,78],[-9,53.0,30],46,34,0,60],[27.3,[-9,58,60],[-1,52.6,26],45,26,0,40],[28.7,[-5.6,51.7,20],[-2.6,50.2,9.2],43,12,0,12],[29.5,[-3.6,51.0,14.6],[-2.42,50.0,9.5],42,5,.004,5],[31.0,[-2.5,51.1,14.3],[-2.38,50.0,9.45],41,5,.004,5],
 [32.3,[-24,53,52],[-2.4,50,0],50,32,0,60],[33.9,[-86,51,24],[-2,50,0],52,38,0,90],[36.5,[-95,50,2],[-2,49.6,0],52,38,0,90],[40.3,[-91,49,-12],[-2,49.8,0],52,38,0,90],
 [41.6,[-30,60,-62],[0,50,0],46,20,0,60],[42.7,[3.6,55.5,-19],[1.6,50.1,0],42,9,0,18],[43.7,[2.6,53.4,-12.2],[1.45,50.1,0],42,8,0,12],[45.2,[-.2,51.7,-4.3],[-.65,50.02,0],41,3.4,.004,4.5],[48.0,[-.9,51.35,-3.5],[-.62,50.05,0],40,3,.004,3.7],
 [49.4,[1.9,52.1,-4.4],[1.7,50.3,0],41,4.4,.0,4.6],[50.8,[4.6,51.9,-3.9],[3.35,50.55,0],40,3,.0,4],[51.75,[4.9,51.8,-3.6],[3.5,50.55,0],41,3,.0,3.8],
 // down to the bicycle without a cut
 [52.3,[-8,60,22],bL(0,.5,0),60,30,0,40],[53.0,bL(2.6,1.35,.55),bL(0,.45,-.08),44,4,.0,2.5],[54.3,bL(1.95,.62,.10),bL(.03,.34,-.17),40,2.4,.0,1.9],[56.9,bL(1.66,.50,-.38),bL(.04,.33,-.21),39,2.2,.0,1.65],
 // and up again to the gears
 [57.45,[-20,56,24],[1,50.4,0],58,16,0,30],[57.95,[1.6,52.7,5.4],[1.1,50.3,0],48,3,.0,5],[58.7,[-.80,50.70,.95],[1.33,50.31,-.06],43,2.2,.0,2.3],[59.7,[-.42,50.62,.62],[1.33,50.33,-.07],42,2.2,.002,1.85],[63.5,[-.25,50.46,-.42],[1.33,50.33,-.08],42,2.2,.002,1.65],
 [64.4,[-1.05,50.42,-.16],[.74,50.10,0],44,2.2,.002,1.85],[65.25,[-.62,50.5,.2],[1.2,50.24,-.05],42,2.2,.002,1.9],[66.0,[-.55,50.72,.36],[1.1,50.52,-.06],40,2.2,.002,1.75],
 [67.3,[.35,51.45,3.7],[1.15,50.2,0],42,2.6,.0,3.8],[69.7,[1.3,51.45,4.1],[1.3,50.22,0],42,3,.0,4.2],
 [71.0,[3.3,52.2,3.1],[2.9,50.6,0],41,3,.0,3.6],[72.2,[4.1,52.9,.2],[3.5,50.6,0],42,3,.0,2.5],[73.6,[3.0,51.6,-3.0],[3.6,50.6,0],40,2.6,.0,3.1],[76.7,[2.75,51.25,-2.35],[3.55,50.62,0],38,2.2,.0,2.5],
 [78.4,[2.78,51.16,-1.62],[3.36,50.66,-.06],37,1.7,.002,1.8],[82.6,[2.95,51.02,-1.50],[3.46,50.66,-.08],36,1.7,.002,1.7],
 [83.5,[5.2,50.2,-7.0],[.5,48.2,0],43,6,.0,8],[84.3,[3.4,40.5,-11.4],[0,38.0,0],46,9,.0,11],
 // on to the village and back
 [85.2,[72,gd(72,-452)+15,-452],[37,gd(26,-345)+11,-345],54,85,0,110],[86.6,[62,gd(62,-446)+11,-446],[36,gd(24,-345)+13,-345],50,80,0,100],[86.95,[10,gd(10,-330)+45,-330],[8,10,-120],56,60,0,100],
 [87.5,[-60,20,58],[2,36,-10],58,46,0,60],[90.0,[-66,34,62],[1,43,-6],55,48,0,60],[93.0,[-72,40,66],[1,44,-8],54,50,0,60],[101,[-76,42,70],[1,44,-8],54,50,0,60]];
const FAST=[[51.9,52.9],[57.0,58.1],[84.4,85.2],[86.7,87.5]];
// speed of the rotor, turns a second. .3682 is the true 22.09 a minute
const W0=.3682,SP=[[0,W0],[6.2,W0],[7.6,.05],[10.6,.05],[12,.02],[15.4,.02],[16.6,.22],[18.2,.22],[19.4,W0],[25,W0],[28.6,.0035],[31.2,.0035],[33,.055],[40.4,.055],[42.4,W0],[52,W0],[53,.04],[63.4,.04],[64.2,.034],[66.1,.034],[66.5,W0],[70,W0],[72.6,.0040],[83,.0040],[84.6,W0],[89,W0],[89.8,.62],[90.4,.55],[92.2,0],[101,0]];
const TH=(()=>{const n=LEN*240,A=new Float64Array(n+1);let j=0;for(let i=0;i<n;i++){const t=(i+.5)/240;while(j<SP.length-2&&SP[j+1][0]<t)j++;const a=SP[j],b=SP[j+1];A[i+1]=A[i]+(a[1]+(b[1]-a[1])*sm(a[0],b[0],t))/240*TAU;}const at=t=>{const x=cl(t*240,0,n-1e-6),i=x|0;return A[i]+(A[i+1]-A[i])*(x-i);};const off=((Math.PI/2-.03-at(29.4))%TAU+TAU)%TAU;return t=>at(t)+off;})();
export {TH};
export async function film(f,{q,W,H:HH}){
  const S=await setup(f,{q,W,H:HH}),tb=S.tb,c=tb.cut,w=S.world,st=streams(tb.rotor),scene=S.scene;
  let k=0;for(const[x,z,a]of[[118,-330,.3],[140,-352,-.4],[162,-338,.9],[104,-362,.1],[130,-386,1.2],[158,-377,-.2],[186,-362,.5],[182,-398,-.7],[92,-398,.8],[212,-338,.2],[205,-420,1.],[150,-418,.4],[118,-424,-.5],[232,-380,.7]]){const K=.9+.05*(k++%4);let ok=0;for(let n=0;n<900&&!ok;n++){const R=n*.12,g=n*2.4,X=x-105+R*Math.cos(g),Z=z+R*Math.sin(g);if(Math.hypot(X-67,Z+450)>62&&w.site(X,Z,a,K)){w.chalet(X,Z,a,K);ok=1;}}}
  // copper lights up where a pole of the turning part passes; the turning part shows its two kinds of poles
  const U={hs:{value:0},cI:{value:0},mI:{value:0},cT:{value:0},cJ:{value:0}},HS=tb.DIM.HS;
  const patch=(m,code,key)=>{const o=m.onBeforeCompile;m.onBeforeCompile=(s,r)=>{o(s,r);Object.assign(s.uniforms,U);s.fragmentShader='uniform float hs,cI,mI,cT,cJ;\n'+s.fragmentShader.replace('#include <aomap_fragment>',code+'\n#include <aomap_fragment>');};m.customProgramCacheKey=()=>key;};
  const ang='float an=atan(vObj.z,vObj.y)-hs;float pl=cos(an*2.);';
  patch(tb.m.copper,`{${ang}float g=smoothstep(.45,1.,abs(pl));totalEmissiveRadiance+=vec3(1.,.50,.10)*g*cI*(isCap?.8:1.);}`,'cu2');
  patch(tb.m.rotorLam,`{float an=atan(vObj.z,vObj.y);float pl=cos(an*2.);vec3 cc=pl>0.?vec3(1.,.05,.03):vec3(.03,.16,1.);diffuseColor.rgb=mix(diffuseColor.rgb,cc,mI*smoothstep(.0,.25,abs(pl))*.8);totalEmissiveRadiance+=cc*mI*smoothstep(.0,.3,abs(pl))*.34;}`,'rl2');
  patch(tb.m.cable,`{float w=pow(fract(vObj.y*.22+cT*.9),5.);totalEmissiveRadiance+=vec3(1.,.55,.12)*w*cJ*2.6;}`,'cb2');
  const glass=[];scene.traverse(o=>{if(o.isMesh&&o.material?.name==='houseGlass'&&!glass.includes(o.material))glass.push(o.material);});
  const dsc=P.disc(tb.rotor),ar=P.air(scene),ms=P.measure(tb.rotor);ar.o.position.y=50.12;
  const AR=[0,1,2].map(()=>P.arrow(scene,0xffa21a,.62)),push=P.arrow(tb.rotor,0x35e06a,.045);
  const pl=P.plane(scene);
  const bk=P.bicycle(scene),sB=Math.sin(BIKE[2]),cB=Math.cos(BIKE[2]),wf=w.gd(BIKE[0]+.6*sB,BIKE[1]+.6*cB),wr=w.gd(BIKE[0]-.43*sB,BIKE[1]-.43*cB),by=wr+(wf-wr)*.43/1.03;bk.G.position.set(BIKE[0],by-.012,BIKE[1]);bk.G.rotation.set(-Math.atan2(wf-wr,1.03),BIKE[2],0,'YXZ');bk.G.updateMatrixWorld(true);
  const bL=(x,y,z)=>bk.G.localToWorld(V(x,y,z)).toArray();
  const KS=K(bL,w.gd),big=[1e4,1e4,1e4],inn=t=>t>42.2&&t<84.6&&!(t>=52.35&&t<57.5);const fill=new T.DirectionalLight(0xdfeaff,0);scene.add(fill,fill.target);
  const base={...f.look};
  const pose=(t,tc=t)=>{const z=path(KS,t),nx=Math.sin(t*.9)*.6+Math.sin(t*2.1+1)*.3,ny=Math.sin(t*1.13+2)*.6+Math.sin(t*2.6)*.25,d=Math.hypot(...z.p.map((v,i)=>v-z.a[i]))*.0006;
    S.look([z.p[0],z.p[1]+ny*d,z.p[2]],[z.a[0]+nx*d*1.2,z.a[1],z.a[2]],z.fov);S.rig3(z.R);S.z=z;S.t=t;const th=TH(t);
    // blade section with air
    const bl=sm(28.5,29.4,t),bl2=sm(31.1,31.8,t);if(t>28.4&&t<31.9)c.B.a([-6,9.5+15*(1-bl)+15*bl2,-3],[6,60,3]);else c.B.off();
    st.mat.uniforms.t.value=t;st.mat.uniforms.o.value=sm(28.9,29.6,t)*(1-sm(31,31.4,t));st.show(t>28.8&&t<31.4);
    push.set(V(-.05,9.9,.80),V(.12,0,1),.95*sm(29.9,30.5,t)*(1-sm(31.0,31.3,t)));
    // circle
    const s0=TH(1.75),one=cl((th-s0)/TAU,0,1.02);if(t<6.4){dsc.u.n.value=1;dsc.u.a.value=0;dsc.u.s.value=t>1.75?Math.min(TAU,one*TAU):0;dsc.u.o.value=t>1.75?1-sm(5.6,6.3,t):0;}
    else{const u=sm(16.3,17.8,t);dsc.u.n.value=3;dsc.u.a.value=0;dsc.u.s.value=u*TAU/3;dsc.u.o.value=sm(16.2,16.6,t)*(1-.45*sm(19,20,t))*(1-sm(24.4,25.2,t));}
    dsc.o.visible=dsc.u.o.value>.002;
    ms.set(sm(14.1,15.1,t)*(1-sm(16.2,16.7,t)));
    ar.u.t.value=t*.085;const sto=sm(88.7,89.8,t);ar.u.o.value=t<30?sm(18.9,19.9,t)*(1-sm(24.6,25.3,t))*1.15:sto*.75*(1-sm(92.4,93.4,t));if(t>80)ar.u.t.value=t*.34;ar.o.visible=ar.u.o.value>.002;
    // weights
    AR.forEach((a,i)=>{const o=sm(33.6+i*.12,34.2+i*.12,t)*(1-sm(40.3,40.9,t)),q=th+i*TAU/3,y=Math.cos(q),zz=Math.sin(q),v=-Math.sin(q);const dn=v<0;const g=sm(35.4,36,t);const p=V(-4.2,50.12+13*y,13*zz),L=7*o*(1-g)+g*o*(2.2+6.4*Math.abs(zz));a.set(p,V(0,g<.5?-1:(zz>0?-1:1),0),L*(Math.abs(g-.5)<.5?Math.abs(2*g-1):1));const C=g<.5?0xffa21a:(zz>0?0xff5a1f:0x35e06a);a.G.children.forEach(o=>o.castShadow=false);a.m.color.setHex(C);a.m.emissive.setHex(C);});
    // aircraft
    pl.visible=t>24.6&&t<28.6;pl.position.set(-12+7.5*(t-26.2)+(t>27.6?30*(t-27.6)**2:0)-(t<25.6?40*(25.6-t)**2:0),53.2,31);pl.rotation.set(.62,-.12,.05);
    bk.G.visible=t<7||(t>51.7&&t<58)||t>84.5;bk.set(t>50?(t-54.75)/2.35*TAU*sm(54.2,55.0,t)+(t<54.75?0:0):0);if(t>50){const u=cl((t-54.6)/2.5,-1,2);const e=u<=0?0:u;bk.set(e*TAU);}
    // cover rolls back: afterwards the machine stands free in the open air
    const n=sm(42.2,44.0,t);inn(t)?c.N.a([-1.75,-.50,-5],[-1.75+7.6*n,5,5]):c.N.off();tb.nac.userData.roof.forEach((o,i)=>o.visible=!(inn(t)&&-1.75+7.6*n>(i?4.1:1.5)));c.N.u.cGlow.value=sm(42.2,42.5,t)*(1-sm(44,44.5,t));
    const m=sm(44.6,45.8,t);t>44.5&&t<52.2?c.M.a([-1.9,-1.2,-2],[-1.9+.75*m,1.2,0]):c.M.a(big,big);c.M.u.cGlow.value=m<1?1:0;
    const gz=t>66.2;const g=sm(66.2,67.2,t);t>57&&t<84.7&&gz?c.G.a([-.6,-1.3,0],[-.6+2.2*g,1.6,2]):c.G.a(big,big);
    let x=-3;if(t>57&&t<67.4){x=.925;x+=(.34-.925)*sm(63.7,64.4,t);x+=(.925-.34)*sm(64.9,65.4,t);x+=(.69-.925)*sm(65.7,66.1,t);x+=(-2.3-.69)*sm(66.4,67.3,t);}t>57&&t<67.3?c.G.b([-3,-2,-2],[x,2,2]):c.G.b(big,big);c.G.u.cGlow.value=t<66?.0:(1-sm(67,67.4,t));
    const e=sm(72.4,73.7,t);t>72.3&&t<84.7?c.E.a([2.6,-2,-2],[2.6+2.1*e,3,HS[1]+CUTZ]):c.E.off();c.E.u.cGlow.value=sm(72.4,72.7,t)*(1-sm(73.7,74.2,t));
    const j=sm(83.0,84.3,t);t>82.9&&t<84.75?c.T.a([-3,48.3-26*j,-4],[3,48.75,.0]):c.T.off();
    U.cT.value=t;U.hs.value=angles(th).hs;U.mI.value=sm(73.4,74.4,t)*(1-sm(82.8,83.4,t));U.cI.value=(.35*sm(75.0,75.9,t)+1.9*sm(79.4,80.4,t))*(1-sm(82.7,83.3,t));U.cJ.value=sm(82.8,83.6,t);
    const du=sm(84.6,85.3,t)*(1-sm(86.7,87.3,t)),gl=t>84.6&&t<87.4?5.5*sm(85.35,85.9,t)*(1-sm(86.8,87.2,t)):0;fill.position.copy(S.cam.position).add(V(0,1.5,0));fill.target.position.copy(S.at);fill.target.updateMatrixWorld();fill.intensity=1.5*(inn(t)?sm(42.4,43.4,t)*(1-sm(83.4,84.4,t)):0)+1.3*du;glass.forEach(a=>a.emissiveIntensity=gl);
    f.look.exposure=(1+.10*sm(42,44,t)*(1-sm(83,85,t)))*(1-.42*sto)*(1-.50*du);f.look.sat=base.sat*(1-.38*sto);f.look.tint=[1-.10*sto-.12*du,1-.03*sto-.05*du,1+.05*sto+.14*du];f.look.bloom=.22;f.look.vig=.24+.25*sto;f.look.grain=.010;scene.environmentIntensity=.85+.2*(inn(t)?1:0);
    S.pose(th,t);};
  S.check=()=>{const h=w.houses,o=[];const low=[];for(let t=0;t<LEN;t+=.1){const p=path(KS,t).p,c=p[1]-w.gd(p[0],p[2]);if(c<.35)low.push(t.toFixed(1)+':'+c.toFixed(1));}if(low.length)o.push('camera under ground '+low.join(' '));h.forEach((a,i)=>{const gap=a.base-a.lo;if(gap>0)o.push('floats '+i+' '+gap.toFixed(2));if(a.hi-a.y0>1.6)o.push('buried '+i);h.slice(i+1).forEach(b=>{if(Math.hypot(a.x-b.x,a.z-b.z)<13)o.push('overlap '+i);});w.trees.forEach(t=>{if(Math.hypot(a.x-t[0],a.z-t[1])<6)o.push('tree in house '+i);});});return{houses:h.length,problems:o,h:h.map(a=>[a.x,a.z,a.lo,a.hi].map(v=>+v.toFixed(1)))};};const proj=(p,node)=>{let v;if(node==='measure')v=tb.rotor.localToWorld(V(-1.6,13,0));else if(node==='up'||node==='down'){let b=node==='up'?9:-9,Q=0;for(let i=0;i<3;i++){const q=TH(S.t)+i*TAU/3,z=Math.sin(q);if(node==='up'?z<b:z>b){b=z;Q=q;}}v=V(-4.2,50.12+13*Math.cos(Q),13*Math.sin(Q));}else if(!node||!p)return null;else{v=V(...p);node.localToWorld(v);}const d=v.distanceTo(S.cam.position);v.project(S.cam);return[(v.x*.5+.5),(.5-v.y*.5),d,v.z<1];};
  return{S,pose,proj,tb,TH,bike:bk,plane:pl,sh:t=>FAST.reduce((m,[a,b])=>Math.max(m,.5*sm(a,a+.15,t)*(1-sm(b-.15,b,t))),0)};}
