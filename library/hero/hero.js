// the man of this film: one skin, mixamo bones (fingers too); bones are laid again without turns, so that the poses of people.js fit.
// eyes, lids, brows and mouth live in the skin itself: drawn and moved in the rest pose
import {T,V,PI,cl,mix} from './kit.js';import {model} from './core.js';
const GL=`uniform vec2 gz;uniform vec4 fc;uniform vec3 bl;varying vec3 hp;varying vec3 hn;
float hh(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}float hv(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+1.),f.x),f.y);}
float eyeW=0.,eyeN=0.;uniform float hid;
void face(inout vec3 c){if(hp.y<1.47||hp.y>1.66||hn.z<.15||hp.z<.05)return;
 {float s=sign(hp.x);vec2 e=vec2(hp.x*s-.0397,hp.y-1.595);float R=length(e/vec2(.0218,.0158));if(R<1.15){float bk=s>0.?bl.x:bl.y,wd=bl.z;
  vec3 sk=mix(vec3(.455,.192,.108),vec3(.44,.172,.088),smoothstep(-.012,.014,e.y));sk*=.94+.10*hv(e*2600.);
  float x=clamp(e.x/.0182,-1.,1.),u0=.0108*(1.+.16*wd)*pow(max(0.,1.-x*x*(1.-.12*x)),.62)+.0008,l=-.0102*(1.+.05*wd)*pow(max(0.,1.-x*x),.72),u1=mix(u0,l+.0004,bk);
  float in_=step(abs(e.x),.0182),aa=max(fwidth(e.y),.00012);
  // lid: fuller in the middle, a crease above it, soft shade under the brow
  vec3 lid=sk*(1.-.30*exp(-pow((e.y-u0-.0032)/.0009,2.))*in_*(1.-bk*.6))*(1.+.10*exp(-pow((e.y-mix(u0,0.,bk))/.004,2.))*bk);
  lid*=1.-.16*smoothstep(.006,.0,l-e.y)*step(e.y,l)*in_;
  float op=in_*smoothstep(l-aa,l+aa,e.y)*(1.-smoothstep(u1-aa,u1+aa,e.y));
  vec2 g=vec2(gz.x*s,gz.y)*.0062,d=e-g-vec2(0.,.0006);d.x*=1.;float r=length(d),an=atan(d.y,d.x);
  vec3 w=vec3(.82,.80,.77)*(1.-.45*pow(length(e/vec2(.0190,.0130)),3.));w=mix(w,vec3(.72,.34,.28),.35*smoothstep(.0135,.0185,abs(e.x)));
  float fb=hv(vec2(an*9.,r*900.))*.6+hv(vec2(an*23.,r*400.))*.4;vec3 ir=mix(vec3(.10,.036,.010),vec3(.36,.155,.045),smoothstep(.0035,.0085,r)*.75+.35*fb*smoothstep(.0,-.006,d.y));ir*=.8+.5*fb;
  ir=mix(ir,vec3(.012,.006,.004),smoothstep(.0078,.0094,r));float pr=mix(.0040,.0034,wd);ir=mix(vec3(.002),ir,smoothstep(pr-aa,pr+aa*1.5,r));
  vec3 ey=mix(ir,w,smoothstep(.0092-aa,.0096+aa,r));ey*=mix(.42,1.,smoothstep(.0,-.0048,e.y-u1));
  ey+=vec3(1.3)*smoothstep(.0019+aa,.0019-aa,length(d-vec2(-.0030*s,.0036)))+vec3(.35)*smoothstep(.0011+aa,.0011-aa,length(d-vec2(.0032*s,-.0030)));
  float lash=in_*exp(-pow((e.y-u1)/(.00075+.0007*max(0.,x)),2.));vec3 n=mix(lid,ey,op);n=mix(n,vec3(.012,.008,.006),clamp(lash*1.25,0.,1.));n=mix(n,sk*.55,.55*in_*exp(-pow((e.y-l)/.0005,2.))*(1.-bk));
  float k=1.-smoothstep(.90,1.08,R);c=mix(c,n,k);eyeW=op*k;eyeN=1.-smoothstep(1.,1.15,R);}}
 {float m=fc.w;if(m>.01){vec2 q=vec2(hp.x-.001,hp.y-1.5115);float a=abs(q.x)/.0215;if(a<1.){float h=.0043*pow(1.-a*a,.6)*smoothstep(0.,.25,m);float k=1.-smoothstep(h*.75,h,abs(q.y));vec3 i=mix(vec3(.020,.004,.004),vec3(.60,.56,.50),smoothstep(h*.25,h*.42,q.y)*step(a,.82)*.9);c=mix(c,i,k);}}}
}`;
const VX=`attribute float hk;varying vec3 hp;varying vec3 hn;uniform vec4 fc;uniform float sag;uniform vec3 swy;uniform float hT;
vec3 hmove(vec3 p){vec3 q=p;if(p.y>1.36&&p.z>.0){ // jaw and brows
  float j=(1.-smoothstep(1.5070,1.5160,p.y))*smoothstep(.065,.03,abs(p.x)+.0)*smoothstep(1.43,1.475,p.y)*smoothstep(.02,.08,p.z);q.y-=.021*fc.w*j;q.z-=.006*fc.w*j;
  float b=smoothstep(1.606,1.618,p.y)*(1.-smoothstep(1.632,1.652,p.y))*smoothstep(.05,.10,p.z),in_=smoothstep(.055,.010,abs(p.x));q.y+=b*(.0062*fc.x+fc.y*(.0058*in_-.0035*(1.-in_)));}
 // cloth: on a lying man it comes down and spreads
 if(hk>0.){float s=sag*hk;float f=smoothstep(-.02,.12,p.z);q.z-=s*.022*f*(1.-.6*exp(-p.x*p.x*90.));q.x*=1.+s*.13;q.z+=s*.0045*sin(p.y*41.+p.x*23.+3.*sin(p.x*17.))*f*smoothstep(0.,.1,abs(p.x));
  float lo=smoothstep(.98,.46,p.y)*hk;q.xz+=swy.xz*lo*lo*(.7+.3*sin(p.x*11.+hT*3.));q.y+=.25*length(swy.xz)*lo*lo;}
 return q;}`;
export async function heroPerson(){const g=(await model('hero.glb')).scene;g.updateMatrixWorld(true);let sk=null;g.traverse(o=>{if(o.isSkinnedMesh)sk=o;});
  const nm=b=>b.name.replace(/^mixamorig:?/,''),old=sk.skeleton.bones,W=Object.fromEntries(old.map(b=>[nm(b),b.getWorldPosition(V())])),bones={},root=new T.Group();
  for(const b of old){const n=new T.Bone();n.name=nm(b);bones[n.name]=n;}for(const b of old){const n=bones[nm(b)],p=b.parent&&bones[nm(b.parent)];n.position.copy(W[nm(b)]);if(p){n.position.sub(W[nm(b.parent)]);p.add(n);}else root.add(n);}
  const G=sk.geometry,ps=G.attributes.position,uv=G.attributes.uv,mt=new T.MeshPhysicalMaterial({map:sk.material.map,normalMap:sk.material.normalMap,roughnessMap:sk.material.roughnessMap,roughness:1,metalness:0,color:0xf0ebe0,specularIntensity:.6,side:2});mt.map.anisotropy=8;
  // which points are cloth: told by their colour in the picture
  {const im=mt.map.image,c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(im,0,0,512,512);const d=x.getImageData(0,0,512,512).data,k=new Float32Array(ps.count);for(let i=0;i<ps.count;i++){const u=Math.min(511,Math.max(0,uv.getX(i)*512|0)),v=Math.min(511,Math.max(0,uv.getY(i)*512|0)),o=(v*512+u)*4,y=ps.getY(i);k[i]=y<1.40&&y>.46&&Math.abs(ps.getX(i))<.235&&Math.min(d[o],d[o+1],d[o+2])>105?cl((1.40-y)/.10)*cl((.235-Math.abs(ps.getX(i)))/.03):0;}G.setAttribute('hk',new T.BufferAttribute(k,1));}
  const hu={gz:{value:new T.Vector2()},fc:{value:new T.Vector4()},bl:{value:new T.Vector3()},sag:{value:0},swy:{value:V()},hT:{value:0},hid:{value:0}};
  const vx=s=>s.replace('#include <common>','#include <common>\n'+VX).replace('#include <begin_vertex>','vec3 transformed=hmove(position);hp=position;hn=normal;');
  mt.onBeforeCompile=q=>{Object.assign(q.uniforms,hu);q.vertexShader=vx(q.vertexShader);q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\n'+GL).replace('#include <map_fragment>','#include <map_fragment>\nif(hid>.5&&hp.y>1.36)discard;face(diffuseColor.rgb);').replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(mix(roughnessFactor,.66,eyeN),.06,eyeW);').replace('#include <normal_fragment_maps>','vec3 n0=normal;\n#include <normal_fragment_maps>\nnormal=normalize(mix(normal,n0,eyeN));');};
  const m=new T.SkinnedMesh(G,mt);m.name='hero';const dp=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});dp.onBeforeCompile=q=>{Object.assign(q.uniforms,hu);q.vertexShader=vx(q.vertexShader);};m.customDepthMaterial=dp;
  root.add(m);root.updateMatrixWorld(true);m.bind(new T.Skeleton(old.map(b=>bones[nm(b)])),new T.Matrix4());m.frustumCulled=false;m.castShadow=m.receiveShadow=true;
  const P={root,bones,mesh:{hero:m},mats:{hero:mt},hu,hero:true,hvx:VX};
  P.face=(k,v)=>{if(k==='blinkL')hu.bl.value.x=v;else if(k==='blinkR')hu.bl.value.y=v;else if(k==='wide')hu.bl.value.z=v;else{const i={browUp:'x',browSad:'y',open:'w'}[k];if(i)hu.fc.value[i]=v;}};
  P.eyes=(x,y)=>hu.gz.value.set(x*1.9,y*1.9);
  // fingers: the turn that closes each of them
  const pn=V(0,0,1);P.flex={};for(const S of['Left','Right'])for(const f of['Index','Middle','Ring','Pinky','Thumb']){const a=W[S+'Hand'+f+'1'],b=W[S+'Hand'+f+'3'],d=b.clone().sub(a).normalize(),to=f==='Thumb'?W[S+'HandPinky1'].clone().sub(a).normalize().multiplyScalar(.8).add(V(0,0,.6)):pn;P.flex[S+f]=d.clone().cross(to).normalize();}
  P.palmN=pn;return P;}
