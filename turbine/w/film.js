// one unbroken camera move: meadow -> blade -> nacelle cut open -> shaft -> gearbox -> generator -> cables -> wide
import {T} from './core.js';import * as TB from './turbine.js';import {setup} from './stage.js';import {airy} from './world.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),TAU=2*Math.PI,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*x*(x*(x*6-15)+10);};
export const LEN=66;
// keys: time, camera, target, fov, light radius, light point (defaults to target), lens aperture
const H=50,K=[
 [0,   [-49.6,1.05,43.4],[-14,9,10],58,30,.016,9],
 [3.2, [-46.2,2.6,39.4],[-8,24,5],56,32,.010,20],
 [6.2, [-30,30,38],[-2,44,3],50,40,.0,40],
 [8.6, [-6.2,51.6,20.5],[-2.6,50.0,9.0],44,16,.0,11],
 [10.2,[-3.7,50.9,14.3],[-2.45,49.95,9.5],43,5,.012,5],
 [14.0,[-2.2,51.0,14.2],[-2.35,49.95,9.4],41,5,.012,5],
 [16.2,[2.2,52.9,12.8],[1.3,50.0,0],42,9,.0,12],
 [19.2,[4.9,52.5,12.4],[1.75,50.0,0],42,8,.0,12],
 [21.2,[.2,51.25,4.1],[-.75,50.0,0],40,3,.010,4.2],
 [24.6,[-.8,51.0,3.7],[-.72,50.02,0],39,2.6,.010,3.6],
 [27.2,[2.3,51.35,4.0],[1.0,50.12,0],40,3,.010,4.2],
 [29.4,[1.5,51.0,3.5],[1.05,50.18,0],39,2.6,.009,3.5],
 [31.6,[-1.22,50.50,.78],[.74,50.0,0],44,2.2,.005,2.1],
 [35.2,[-1.05,50.30,.36],[.74,50.0,0],43,2.2,.005,1.9],
 [37.4,[1.95,51.15,2.75],[1.32,50.26,-.05],39,2.2,.008,2.9],
 [40.6,[2.45,51.02,2.15],[1.42,50.36,-.08],38,2.0,.008,2.5],
 [43.2,[3.0,51.35,2.75],[2.55,50.56,-.02],39,2.4,.008,2.9],
 [45.6,[4.3,51.5,3.1],[3.45,50.5,-.02],39,2.6,.008,3.3],
 [48.6,[2.95,51.15,2.25],[3.62,50.52,-.05],39,2.0,.007,2.5],
 [51.8,[2.55,50.95,1.75],[3.45,50.52,-.08],38,2.0,.007,2.1],
 [53.6,[4.6,49.8,6.6],[.6,47.9,-.1],42,6,.0,7],
 [56.6,[2.4,36.5,10.5],[0,36.5,0],46,9,.0,10],
];
const K2=[[56.6,[-25,17,37],[2,33,-12],58,45,.0,40],[61,[-43,39,50],[1,40,-14],55,48,.0,60],[66.2,[-60,47,59],[2,42,-14],54,50,.0,60]];
export function path(KS,t){let i=0;while(i<KS.length-2&&KS[i+1][0]<=t)i++;const a=KS[i],b=KS[i+1],p=KS[Math.max(0,i-1)],n=KS[Math.min(KS.length-1,i+2)],h=b[0]-a[0],u=cl((t-a[0])/h),u2=u*u,u3=u2*u;
  const f=(g,flat)=>{const A=g(a),B=g(b),P=g(p),N=g(n),d=(x0,t0,x1,t1,x2,t2)=>{if(t0===t1||t1===t2)return(t0===t1?(x2-x1)/(t2-t1):(x1-x0)/(t1-t0))*.0;const s0=(x1-x0)/(t1-t0),s1=(x2-x1)/(t2-t1);return s0*s1<=0?0:2*s0*s1/(s0+s1);};/* monotone: no overshoot into the machine */const ma=d(P,p[0],A,a[0],B,b[0]),mb=d(A,a[0],B,b[0],N,n[0]);return(2*u3-3*u2+1)*A+(u3-2*u2+u)*h*ma+(-2*u3+3*u2)*B+(u3-u2)*h*mb;};
  return{p:[0,1,2].map(j=>f(k=>k[1][j])),a:[0,1,2].map(j=>f(k=>k[2][j])),fov:f(k=>k[3]),R:Math.exp(f(k=>Math.log(k[4]))),ap:f(k=>k[5]),fo:f(k=>k[6])};}
// rotor speed in turns per second; inside views run in slow motion so that teeth can be followed
const SP=[[0,.37],[6.8,.37],[9.4,.0035],[14.6,.0035],[17,.10],[20.2,.37],[25.4,.37],[28.6,.05],[31,.028],[35.2,.028],[37.2,.0052],[40.8,.0052],[42.4,.30],[45.8,.30],[48,.0036],[52.6,.0036],[55,.2],[56.55,.37],[67,.37]];
const TH=(()=>{const n=67*240,A=new Float64Array(n+1);let j=0;for(let i=0;i<n;i++){const t=(i+.5)/240;while(j<SP.length-2&&SP[j+1][0]<t)j++;const a=SP[j],b=SP[j+1],u=sm(a[0],b[0],t);A[i+1]=A[i]+(a[1]+(b[1]-a[1])*u)/240*TAU;}const at=t=>{const x=cl(t*240,0,n-1e-6),i=x|0;return A[i]+(A[i+1]-A[i])*(x-i);};
  const off=Math.PI/2-.03-at(9.6);return t=>at(t)+off;})();
// ---- air past the blade section: vortex panels, so the faster flow over the curved side is computed, not drawn
function flow(th,al){const F=TB.foil(th,36),P=F.map(p=>[p[0],p[1]]).reverse(),n=P.length,X=[...P,P[0]];const cx=[],cy=[],S=[],T_=[];for(let i=0;i<n;i++){const[a,b]=[X[i],X[i+1]];cx.push((a[0]+b[0])/2);cy.push((a[1]+b[1])/2);S.push(Math.hypot(b[0]-a[0],b[1]-a[1]));T_.push(Math.atan2(b[1]-a[1],b[0]-a[0]));}
  const ind=(j,x,y)=>{const c=Math.cos(T_[j]),s=Math.sin(T_[j]),dx=x-X[j][0],dy=y-X[j][1],xi=dx*c+dy*s,et=-dx*s+dy*c,L=S[j],r1=xi*xi+et*et+1e-12,r2=(xi-L)**2+et*et+1e-12,lg=.5*Math.log(r1/r2),at=Math.atan2(et*L,et*et+xi*(xi-L)),us=lg/(TAU),vs=at/(TAU);return[us*c-vs*s,us*s+vs*c,vs*c+us*s,vs*s-us*c];};// source u,v ; vortex u,v
  const N=n+1,A=Array.from({length:N},()=>new Float64Array(N+1)),U=Math.cos(al),W=Math.sin(al);for(let i=0;i<n;i++){const nx=-Math.sin(T_[i]),ny=Math.cos(T_[i]);let g=0;for(let j=0;j<n;j++){let[u,v,p,q]=ind(j,cx[i],cy[i]);if(i===j){u=.5*nx;v=.5*ny;p=.5*ny*1;q=-.5*nx;}A[i][j]=u*nx+v*ny;g+=i===j?0:p*nx+q*ny;}A[i][n]=g;A[i][N]=-(U*nx+W*ny);}
  for(const i of[0,n-1]){const tx=Math.cos(T_[i]),ty=Math.sin(T_[i]);let g=0;for(let j=0;j<n;j++){let[u,v,p,q]=ind(j,cx[i],cy[i]);const nx=-Math.sin(T_[i]),ny=Math.cos(T_[i]);if(i===j){u=.5*nx;v=.5*ny;p=.5*ny;q=-.5*nx;}A[n][j]+=u*tx+v*ty;g+=p*tx+q*ty;}A[n][n]+=g;A[n][N]-=U*tx+W*ty;}
  for(let i=0;i<N;i++){let m=i;for(let k=i;k<N;k++)if(Math.abs(A[k][i])>Math.abs(A[m][i]))m=k;[A[i],A[m]]=[A[m],A[i]];for(let k=0;k<N;k++)if(k!==i){const f=A[k][i]/A[i][i];for(let j=i;j<=N;j++)A[k][j]-=f*A[i][j];}}
  const q=A.map((r,i)=>r[N]/r[i]),g=q[n];return(x,y)=>{let u=U,v=W;for(let j=0;j<n;j++){const[a,b,c,d]=ind(j,x,y);u+=q[j]*a+g*c;v+=q[j]*b+g*d;}return[u,v];};}
export function streams(rotor){const r=9.5,[,ch,th,tw]=TB.station(r),f=flow(th,8.5*Math.PI/180),G=[],mat=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{t:{value:0},o:{value:0}},vertexShader:'attribute float tt,sp,en;varying float vt,vs,ve;varying vec3 vn,vv;void main(){vt=tt;vs=sp;ve=en;vn=normalMatrix*normal;vec4 m=modelViewMatrix*vec4(position,1.);vv=m.xyz;gl_Position=projectionMatrix*m;}',
   fragmentShader:'uniform float t,o;varying float vt,vs,ve;varying vec3 vn,vv;void main(){float d=fract(vt*1.15-t*1.25);float k=smoothstep(.0,.55,d)*smoothstep(1.,.93,d);float f=smoothstep(.92,1.45,vs);vec3 c=mix(vec3(.25,.62,1.),vec3(1.,.55,.12),f);float r=pow(abs(normalize(vn).z),1.2);gl_FragColor=vec4(c*(.16+2.1*k)*r*ve*o,1.);}'});
  for(let i=0;i<27;i++){let x=-1.35,y=-1.02+i*.075+.0;const P=[],tt=[],sp=[];let tm=(i*.37)%1;const h=.012;for(let k=0;k<330&&x<2.3;k++){const[u,v]=f(x,y),s=Math.hypot(u,v),[u2,v2]=f(x+u*h/2,y+v*h/2);P.push(V(...TB.place(r,ch,tw,x,y)));tt.push(tm);sp.push(s);x+=u2*h;y+=v2*h;tm+=h;}
    if(P.length<30)continue;const c=new T.CatmullRomCurve3(P),n=P.length,g=new T.BufferGeometry(),p=[],N=[],a1=[],a2=[],a3=[],I=[],q=6,R=.0052*ch,ax=V(0,1,0);for(let k=0;k<n;k++){const d=P[Math.min(n-1,k+1)].clone().sub(P[Math.max(0,k-1)]).normalize(),b=ax.clone().cross(d).normalize();for(let m=0;m<q;m++){const a=m/q*TAU,o=ax.clone().multiplyScalar(Math.cos(a)).addScaledVector(b,Math.sin(a));p.push(P[k].x+o.x*R,P[k].y+o.y*R+.03,P[k].z+o.z*R);N.push(o.x,o.y,o.z);a1.push(tt[k]);a2.push(sp[k]);a3.push(Math.min(1,k/50)*Math.min(1,(n-1-k)/60));if(k<n-1){const e=k*q+m,w=k*q+(m+1)%q;I.push(e,w,e+q,w,w+q,e+q);}}}
    for(const[k,A,s]of[['position',p,3],['normal',N,3],['tt',a1,1],['sp',a2,1],['en',a3,1]])g.setAttribute(k,new T.Float32BufferAttribute(A,s));g.setIndex(I);const m=new T.Mesh(g,mat);m.frustumCulled=false;m.renderOrder=5;rotor.add(m);G.push(m);}
  return{mat,show:v=>G.forEach(m=>m.visible=v),ch,tw,r};}
export async function film(f,{q,W,H:HH}){const S=await setup(f,{q,W,H:HH}),tb=S.tb,c=tb.cut,w=S.world,st=streams(tb.rotor);
  // a village below, where the power goes
  let k=0;for(const[x,z,a]of[[118,-330,.3],[140,-352,-.4],[162,-338,.9],[104,-362,.1],[130,-386,1.2],[158,-377,-.2],[186,-362,.5],[182,-398,-.7],[92,-398,.8],[212,-338,.2],[205,-420,1.],[150,-418,.4],[118,-424,-.5],[232,-380,.7]])w.chalet(x,z,a,.9+.05*(k++%4));
  // current: a travelling glow in coils and cables
  const cu=tb.m.copper,o0=cu.onBeforeCompile,U={cT:{value:0},cI:{value:0}};cu.onBeforeCompile=(s,r)=>{o0(s,r);Object.assign(s.uniforms,U);s.fragmentShader='uniform float cT,cI;\n'+s.fragmentShader.replace('#include <aomap_fragment>',`{float a=atan(vObj.z,vObj.y);float w=pow(.5+.5*sin(a*2.-cT*3.2),3.);totalEmissiveRadiance+=vec3(1.,.42,.08)*w*cI*(isCap?.8:1.);}\n#include <aomap_fragment>`);};cu.customProgramCacheKey=()=>'cu';
  const cb=tb.m.cable,o1=cb.onBeforeCompile,U2={cT:U.cT,cJ:{value:0}};cb.onBeforeCompile=(s,r)=>{o1(s,r);Object.assign(s.uniforms,U2);s.fragmentShader='uniform float cT,cJ;\n'+s.fragmentShader.replace('#include <aomap_fragment>',`{float w=pow(fract(vObj.y*.22+cT*.9),5.);totalEmissiveRadiance+=vec3(1.,.55,.12)*w*cJ*2.6;}\n#include <aomap_fragment>`);};cb.customProgramCacheKey=()=>'cb';
  const big=[1e4,1e4,1e4],pose=t=>{const z=t<56.6?path(K,t):path(K2,t),dr=.012;// a breath of hand-held life
    const nx=Math.sin(t*.9)*.6+Math.sin(t*2.1+1)*.3,ny=Math.sin(t*1.13+2)*.6+Math.sin(t*2.6)*.25,d=Math.hypot(...z.p.map((v,i)=>v-z.a[i]));S.look([z.p[0],z.p[1]+ny*dr*.05*d,z.p[2]],[z.a[0]+nx*dr*.06*d,z.a[1],z.a[2]],z.fov);
    S.rig3(z.R);S.z=z;
    // cuts
    const bl=sm(9.0,10.2,t),bl2=sm(14.6,15.4,t);if(t>8.9&&t<15.5)c.B.a([-6,9.5+15*(1-bl)+15*bl2,-3],[6,60,3]);else c.B.off();
    st.mat.uniforms.t.value=t;st.mat.uniforms.o.value=sm(9.9,10.9,t)*(1-sm(13.9,14.7,t));st.show(t>9.8&&t<14.8);
    const n=sm(16.7,19.0,t);t>16.6&&t<56.6?c.N.a([-3.9,-3,0],[-3.8+(5.6+3.8)*n,4,5]):c.N.off();c.N.u.cGlow.value=(1-sm(19,19.6,t))*sm(16.6,16.9,t);
    const m=sm(20.6,22.2,t);t>20.5&&t<52.6?c.M.a([-1.9,-1.2,.0],[-1.9+.75*m,1.2,2]):c.M.a(big,big);c.M.u.cGlow.value=m<1?1:0;
    const g=sm(27.0,28.9,t);t>26.9&&t<56.6?c.G.a([-.6,-1.3,0],[-.6+2.2*g,1.6,2]):c.G.a(big,big);
    const x=sm(29.9,31.2,t)*(1-sm(35.3,36.9,t));x>0?c.G.b([-2.25,-2,-2],[-2.1+2.44*x,2,2]):c.G.b(big,big);c.G.u.cGlow.value=(1-sm(28.9,29.4,t))*sm(26.9,27.2,t);
    const e=sm(46.0,47.8,t);t>45.9&&t<56.6?c.E.a([2.6,-2,-.02],[2.6+2.1*e,3,2]):c.E.off();c.E.u.cGlow.value=(1-sm(47.8,48.3,t))*sm(45.9,46.2,t);
    const j=sm(52.6,54.0,t);t>52.5&&t<56.6?c.T.a([-3,48.3-26*j,.0],[3,48.75,4]):c.T.off();
    U.cT.value=t;U.cI.value=sm(48.2,49.4,t)*1.5*(1-sm(52.2,53.2,t));U2.cJ.value=sm(50.5,52.2,t)*(1-sm(56.4,56.6,t));
    f.look.exposure=1+.10*sm(26,30,t)*(1-sm(52,54,t));f.look.bloom=.30;S.scene.environmentIntensity=.85+.25*sm(17,20,t)*(1-sm(52,55,t));
    S.pose(TH(t),t);};
  const proj=(p,node)=>{const v=V(...p);node.localToWorld(v);const d=v.distanceTo(S.cam.position);v.project(S.cam);return[(v.x*.5+.5),(.5-v.y*.5),d,v.z<1];};
  return{S,pose,proj,tb,TH,shutter:.5};}
