// machine parts from numbers: involute gears, turned parts, bearings, castings; and materials that can be cut open.
// Every machine lives on the x axis (upwind = -x). Angles turn y toward z, the same sense as rotation.x.
import {T} from './core.js';
export const TAU=2*Math.PI,V2=(x,y)=>new T.Vector2(x,y),V3=(x,y,z)=>new T.Vector3(x,y,z);
export class Mesher{ // flat list builder
  constructor(){this.p=[];this.n=[];this.i=[];}
  v(p,n){this.p.push(p[0],p[1],p[2]);this.n.push(n[0],n[1],n[2]);return this.p.length/3-1;}
  q(a,b,c,d){this.i.push(a,b,c,a,c,d);}
  done(){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(this.p,3));g.setAttribute('normal',new T.Float32BufferAttribute(this.n,3));g.setIndex(this.i);return g;}
}
const area=P=>{let a=0;for(let i=0;i<P.length;i++){const p=P[i],q=P[(i+1)%P.length];a+=p[0]*q[1]-q[0]*p[1];}return a/2;};
// closed outline [[x,r]..] turned round the x axis
export function turn(P,seg=72,smooth=.5){
  if(area(P)<0)P=[...P].reverse();const m=new Mesher(),n=P.length,E=P.map((p,i)=>{const q=P[(i+1)%n],dx=q[0]-p[0],dy=q[1]-p[1],l=Math.hypot(dx,dy)||1;return[dy/l,-dx/l];});
  const N=(i,j)=>{const a=E[i],b=E[(j+n)%n];if(a[0]*b[0]+a[1]*b[1]>Math.cos(smooth)){const x=a[0]+b[0],y=a[1]+b[1],l=Math.hypot(x,y);return[x/l,y/l];}return a;};
  for(let i=0;i<n;i++){const p=P[i],q=P[(i+1)%n];if(p[1]<1e-6&&q[1]<1e-6)continue;const np=N(i,i-1),nq=N(i,i+1),o=m.p.length/3;
    for(let s=0;s<=seg;s++){const a=s/seg*TAU,c=Math.cos(a),d=Math.sin(a);m.v([p[0],p[1]*c,p[1]*d],[np[0],np[1]*c,np[1]*d]);m.v([q[0],q[1]*c,q[1]*d],[nq[0],nq[1]*c,nq[1]*d]);}
    for(let s=0;s<seg;s++){const a=o+s*2;m.i.push(a,a+2,a+1,a+1,a+2,a+3);}}
  return m.done();
}
// tube or disc with small chamfers
export const ring=(x0,x1,ri,ro,b=.004,seg=72)=>{b=Math.min(b,(x1-x0)/3,(ro-ri)/3);return turn(ri>0?[[x0+b,ri],[x1-b,ri],[x1,ri+b],[x1,ro-b],[x1-b,ro],[x0+b,ro],[x0,ro-b],[x0,ri+b]]:[[x0,0],[x1,0],[x1,ro-b],[x1-b,ro],[x0+b,ro],[x0,ro-b]],seg);};
// outline (Vector2 list, x->y axis, y->z axis of the machine) with holes, extruded along x, optional twist (rad/m); smooth normals under `sm`
export function extrude(O,holes,x0,x1,{twist=0,layers=1,sm=.6,bev=0}={}){
  const m=new Mesher(),cc=P=>T.ShapeUtils.isClockWise(P)?[...P].reverse():P;O=cc(O);holes=holes.map(h=>cc(h).reverse());const xm=(x0+x1)/2,rot=(p,x)=>{const a=twist*(x-xm),c=Math.cos(a),s=Math.sin(a);return[p.x*c-p.y*s,p.x*s+p.y*c];};
  for(const P of[O,...holes]){const n=P.length,E=P.map((p,i)=>{const q=P[(i+1)%n],dx=q.x-p.x,dy=q.y-p.y,l=Math.hypot(dx,dy)||1;return V2(dy/l,-dx/l);});
    const N=(i,j)=>{const a=E[i],b=E[(j+n)%n];return a.dot(b)>Math.cos(sm)?a.clone().add(b).normalize():a;};
    for(let i=0;i<n;i++){const p=P[i],q=P[(i+1)%n],np=N(i,i-1),nq=N(i,i+1),o=m.p.length/3;
      for(let l=0;l<=layers;l++){const x=x0+(x1-x0)*l/layers,a=rot(p,x),b=rot(q,x),c=rot(np,x),d=rot(nq,x);m.v([x,...a],[0,...c]);m.v([x,...b],[0,...d]);}
      for(let l=0;l<layers;l++){const a=o+l*2;m.i.push(a,a+1,a+2,a+1,a+3,a+2);}}}
  const tri=T.ShapeUtils.triangulateShape(O,holes),A=[...O,...holes.flat()];
  for(const[x,s]of[[x0,-1],[x1,1]]){const o=m.p.length/3;for(const p of A){m.v([x,...rot(p,x)],[s,0,0]);}for(const t of tri)s>0?m.i.push(o+t[0],o+t[1],o+t[2]):m.i.push(o+t[0],o+t[2],o+t[1]);}
  return m.done();
}
export const circle=(r,n=48,cy=0,cz=0)=>Array.from({length:n},(_,i)=>V2(cy+r*Math.cos(i/n*TAU),cz+r*Math.sin(i/n*TAU)));
export const rrect=(w,h,r,cy=0,cz=0,n=6)=>{const o=[];for(const[a,b,s]of[[1,1,0],[-1,1,1],[-1,-1,2],[1,-1,3]])for(let i=0;i<=n;i++){const t=(s+i/n)*Math.PI/2;o.push(V2(cy+a*(h/2-r)+r*Math.cos(t),cz+b*(w/2-r)+r*Math.sin(t)));}return o;};
const inv=a=>Math.tan(a)-a;
export const pitchR=(z,mn,beta)=>z*mn/Math.cos(beta)/2;
// true involute tooth form. tooth 0 is centred on angle 0. internal=true gives the ring gear's inner outline (gap 0 centred on angle 0 + half pitch)
export function toothOutline(z,mn,beta,{internal=false,flank=6,al=20*Math.PI/180,slack=.012}={}){
  const mt=mn/Math.cos(beta),at=Math.atan(Math.tan(al)/Math.cos(beta)),r=z*mt/2,rb=r*Math.cos(at),ra=internal?r+1.25*mn:r+mn,rf=internal?r-mn:r-1.25*mn,rs=Math.max(rb*1.0005,rf),half=p=>Math.PI/(2*z)*(internal?1+slack:1-slack)+inv(at)-inv(Math.acos(Math.min(1,rb/p))),O=[],st=TAU/z;
  for(let k=0;k<z;k++){const c=k*st,L=[];if(rf<rs)L.push([rf,half(rs)*1.12]);for(let i=0;i<=flank;i++){const p=rs+(ra-rs)*i/flank;L.push([p,half(p)]);}
    for(const[p,h]of L)O.push(V2(p*Math.cos(c-h),p*Math.sin(c-h)));O.push(V2(ra*Math.cos(c),ra*Math.sin(c)));for(const[p,h]of L.reverse())O.push(V2(p*Math.cos(c+h),p*Math.sin(c+h)));const g=c+st/2;O.push(V2(rf*Math.cos(g),rf*Math.sin(g)));}
  return O;
}
// hand +1 = right, -1 = left
export function gear(z,mn,beta,hand,x0,x1,bore,{layers=8,holes=[]}={}){const tw=hand*Math.tan(beta)/pitchR(z,mn,beta);return extrude(toothOutline(z,mn,beta),[...(bore?[circle(bore,64)]:[]),...holes],x0,x1,{twist:tw,layers,sm:.55});}
export function ringGear(z,mn,beta,hand,x0,x1,ro,{layers=8}={}){const tw=hand*Math.tan(beta)/pitchR(z,mn,beta);const O=toothOutline(z,mn,beta,{internal:true});return extrude(circle(ro,144),[O],x0,x1,{twist:tw,layers,sm:.55});}
export const box=(x0,x1,y0,y1,z0,z1,r=.02)=>extrude(rrect(z1-z0,y1-y0,Math.min(r,(z1-z0)/2.2,(y1-y0)/2.2),(y0+y1)/2,(z0+z1)/2,3),[],x0,x1);
export function merge(L){let p=[],n=[],i=[],o=0;for(const g of L){const a=g.attributes.position.array;p.push(a);n.push(g.attributes.normal.array);const ix=g.index.array;const t=new Uint32Array(ix.length);for(let k=0;k<ix.length;k++)t[k]=ix[k]+o;i.push(t);o+=a.length/3;}
  const cat=(A,K)=>{const r=new K(A.reduce((s,a)=>s+a.length,0));let q=0;for(const a of A){r.set(a,q);q+=a.length;}return r;};const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(cat(p,Float32Array),3));g.setAttribute('normal',new T.BufferAttribute(cat(n,Float32Array),3));g.setIndex(new T.BufferAttribute(cat(i,Uint32Array),1));return g;}
export const at=(g,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>g.clone().applyMatrix4(new T.Matrix4().makeRotationFromEuler(new T.Euler(rx,ry,rz)).setPosition(x,y,z));
// hex bolt circle: heads stand on plane x, facing dir
export const bolts=(n,R,x,dir=1,s=.016,a0=0)=>{const h=extrude(circle(s,6),[],0,s*1.1),w=ring(0,s*.25,0,s*1.35,.001,20),L=[];for(let i=0;i<n;i++){const a=a0+i/n*TAU;for(const g of[h,w]){L.push(at(g,dir>0?x:x-(g===h?s*1.1:s*.25),R*Math.cos(a),R*Math.sin(a),i));}}return merge(L);};

// ---- cuts. A Cut is up to two boxes (cut-space metres) that are taken away; solids show a filled, coloured face where the box ends
export class Cut{constructor(node){this.node=node;const b=()=>({value:V3(1e4,1e4,1e4)});this.u={cM:{value:new T.Matrix4()},cA0:b(),cA1:b(),cB0:b(),cB1:b(),cGlow:{value:0}};}
  a(lo,hi){this.u.cA0.value.fromArray(lo);this.u.cA1.value.fromArray(hi);return this;}
  b(lo,hi){this.u.cB0.value.fromArray(lo);this.u.cB1.value.fromArray(hi);return this;}
  off(){return this.a([1e4,1e4,1e4],[1e4,1e4,1e4]).b([1e4,1e4,1e4],[1e4,1e4,1e4]);}
  sync(){this.node.updateWorldMatrix(true,false);this.u.cM.value.copy(this.node.matrixWorld).invert();}}
const HEAD='uniform mat4 cM;uniform vec3 cA0,cA1,cB0,cB1;uniform float cGlow;varying vec3 vCut;bool inb(vec3 p,vec3 a,vec3 b){return all(greaterThan(p,a))&&all(lessThan(p,b));}\n',VH='uniform mat4 cM;varying vec3 vCut;varying vec3 vObj;\n',
 VB='#include <begin_vertex>\n vec4 cw=vec4(transformed,1.);\n#ifdef USE_INSTANCING\n cw=instanceMatrix*cw;\n#endif\n vObj=cw.xyz;vCut=(cM*modelMatrix*cw).xyz;',LF=T.ShaderChunk.lights_fragment_begin;
export function metal({color=0x9aa0a6,metal=.95,rough=.36,cut=null,cap=null,grain=.35,scale=14,env=1,coat=0,emissive=null,side=null}={}){
  const m=new T.MeshPhysicalMaterial({color,metalness:metal,roughness:rough,envMapIntensity:env,clearcoat:coat,clearcoatRoughness:.25,side:cut?T.DoubleSide:side??T.FrontSide});if(emissive)m.emissive.set(emissive);
  const capC=new T.Color(cap??color);
  m.onBeforeCompile=s=>{if(cut)Object.assign(s.uniforms,cut.u);else s.uniforms.cM={value:new T.Matrix4()};s.uniforms.capC={value:capC};s.uniforms.gr={value:V2(grain,scale)};
    s.vertexShader=VH+s.vertexShader.replace('#include <begin_vertex>',VB);
    s.fragmentShader=(cut?HEAD:'varying vec3 vCut;\n')+`uniform vec3 capC;uniform vec2 gr;varying vec3 vObj;bool isCap=false;vec3 capN,capP;
 float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
 float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
 `+s.fragmentShader
     .replace('#include <clipping_planes_fragment>',cut?`
  if(inb(vCut,cA0,cA1)||inb(vCut,cB0,cB1))discard;
  if(!gl_FrontFacing){vec3 o=(cM*vec4(cameraPosition,1.)).xyz,d=vCut-o;float best=-1.;for(int k=0;k<2;k++){vec3 a=k==0?cA0:cB0,b=k==0?cA1:cB1;if(a.x>9e3)continue;vec3 t0=(a-o)/d,t1=(b-o)/d,mx=max(t0,t1),mn=min(t0,t1);float te=min(mx.x,min(mx.y,mx.z)),ts=max(mn.x,max(mn.y,mn.z));if(te>ts&&te<1.&&te>0.&&te>best){best=te;capN=te==mx.x?vec3(-sign(d.x),0,0):te==mx.y?vec3(0,-sign(d.y),0):vec3(0,0,-sign(d.z));}}
   if(best>0.){isCap=true;capP=o+d*best;}}`:'')
     .replace('#include <normal_fragment_begin>',!cut?'#include <normal_fragment_begin>':`#include <normal_fragment_begin>
  if(isCap){normal=normalize((viewMatrix*vec4((transpose(mat3(cM))*capN),0.)).xyz);nonPerturbedNormal=normal;}`)
     .replace('#include <color_fragment>',`if(isCap){diffuseColor.rgb=capC;}`)
     .replace('#include <roughnessmap_fragment>',`float gn=n3(vObj*gr.y)*.6+n3(vObj*gr.y*4.3)*.4;float roughnessFactor=isCap?.62:clamp(roughness*(1.+gr.x*(gn-.5)*1.6),.06,1.);diffuseColor.rgb*=isCap?.96+.08*n3(capP*160.):1.+gr.x*.35*(gn-.5);`)
     .replace('#include <metalnessmap_fragment>',`float metalnessFactor=isCap?.25:metalness;`)
     .replace('#include <lights_fragment_begin>',LF.replace(/receiveShadow \)/g,'receiveShadow && !isCap )'))
     .replace('#include <emissivemap_fragment>',cut?`if(isCap){vec3 e=min(abs(capP-cA1),abs(capP-cA0));float eg=max(exp(-e.x*60.),0.);totalEmissiveRadiance+=cGlow*eg*vec3(6.,2.,.5);}else{vec3 e=min(abs(vCut-cA1),abs(vCut-cA0));bool nr=inb(vCut,cA0-.05,cA1+.05);if(nr)totalEmissiveRadiance+=cGlow*exp(-e.x*70.)*vec3(7.,2.4,.6);}`:'');
    if(cut){s.vertexShader='varying vec3 vWp;\n'+s.vertexShader.replace('vObj=cw.xyz;','vObj=cw.xyz;vWp=(modelMatrix*cw).xyz;');s.fragmentShader='varying vec3 vWp;\n'+s.fragmentShader;}
  };
  m.customProgramCacheKey=()=>'mech'+(cut?1:0);
  if(cut){const d=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide});d.onBeforeCompile=s=>{Object.assign(s.uniforms,cut.u);s.vertexShader=VH+s.vertexShader.replace('#include <begin_vertex>',VB);s.fragmentShader=HEAD+s.fragmentShader.replace('#include <clipping_planes_fragment>','if(inb(vCut,cA0,cA1)||inb(vCut,cB0,cB1))discard;');};d.customProgramCacheKey=()=>'mechd';m.userData.depth=d;}
  return m;
}
export const mesh=(g,m,parent,{cast=true,recv=true}={})=>{if(!g.userData.w){fixWinding(g);g.userData.w=1;}const o=new T.Mesh(g,m);o.castShadow=cast;o.receiveShadow=recv;if(m.userData.depth)o.customDepthMaterial=m.userData.depth;parent?.add(o);return o;};
// roller bearing on the x axis; returns {g, spin(aInner,aOuter)}
export function bearing(x0,x1,ri,ro,mats,parent,{rows=1,n=0,taper=0,barrel=0}={}){
  const g=new T.Group();parent.add(g);const h=(ro-ri),t=h*.23,d=h-2*t,Rm=(ri+ro)/2,L=(x1-x0)/rows;n=n||Math.floor(TAU*Rm/(d*1.08));
  const inner=mesh(ring(x0,x1,ri,ri+t,.002),mats.race,g),outer=mesh(ring(x0,x1,ro-t,ro,.002),mats.raceCut||mats.race,g);
  const w=L*.8,P=[];if(barrel)for(let i=0;i<=8;i++){const u=i/8*2-1;P.push([u*w/2,d/2*(1-barrel*u*u)]);}else P.push([-w/2,d/2*.93],[-w/2+.003,d/2],[w/2-.003,d/2*(1-taper)],[w/2,d/2*.93*(1-taper)]);
  const rg=turn([[-w/2,0],...P,[w/2,0]].reverse(),16),I=new T.InstancedMesh((fixWinding(rg),rg),mats.roller,n*rows);I.castShadow=I.receiveShadow=true;I.frustumCulled=false;if(mats.roller.userData.depth)I.customDepthMaterial=mats.roller.userData.depth;g.add(I);
  const M=new T.Matrix4(),Q=new T.Quaternion(),E=new T.Euler(),k=(Rm-d/2)/(2*Rm);
  return{g,inner,outer,spin(ai,ao=0){const c=ai*k+ao*(1-k),s=-(ai-ao)*(Rm-d/2)*(Rm+d/2)/(Rm*d);inner.rotation.x=ai;outer.rotation.x=ao;for(let r=0;r<rows;r++)for(let i=0;i<n;i++){const a=c+(i+r*.5)/n*TAU;E.set(a,0,barrel?(r?-1:1)*.14:0,'XYZ');Q.setFromEuler(E);M.compose(V3(x0+L*(r+.5),Rm*Math.cos(a),Rm*Math.sin(a)),Q.multiply(new T.Quaternion().setFromAxisAngle(V3(1,0,0),s)),V3(1,1,1));I.setMatrixAt(r*n+i,M);}I.instanceMatrix.needsUpdate=true;}};
}
// make every triangle agree with its vertex normals (front faces must point outwards for the cut faces to be right)
export function fixWinding(g){const p=g.attributes.position.array,n=g.attributes.normal.array,i=g.index.array;let f=0;for(let k=0;k<i.length;k+=3){const[a,b,c]=[i[k]*3,i[k+1]*3,i[k+2]*3],u=[0,1,2].map(j=>p[b+j]-p[a+j]),v=[0,1,2].map(j=>p[c+j]-p[a+j]),N=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],d=N[0]*(n[a]+n[b]+n[c])+N[1]*(n[a+1]+n[b+1]+n[c+1])+N[2]*(n[a+2]+n[b+2]+n[c+2]);if(d<0){const t=i[k+1];i[k+1]=i[k+2];i[k+2]=t;f++;}}return f;}
