// Accumulating renderer: every film frame is the mean of N jittered renders, which gives real antialiasing,
// soft area shadows, sky-dome occlusion, depth of field and motion blur from plain WebGL.
import * as T from 'three';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';
const C=T.ShaderChunk;
// image light gives reflections and a little fill; the diffuse sky comes from the shadowed dome light instead
C.lights_fragment_maps=C.lights_fragment_maps.replace('iblIrradiance += getIBLIrradiance( geometryNormal );','iblIrradiance += IBLD * getIBLIrradiance( geometryNormal );');
C.common+='\n#ifndef IBLD\n#define IBLD .3\n#endif\n';
// skin and wax: light wraps past the terminator, red furthest
C.lights_physical_pars_fragment=C.lights_physical_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;',`#ifdef SKIN
 float rawNL=dot(geometryNormal,directLight.direction); vec3 wr=vec3(.26,.11,.07); vec3 irradiance=saturate((rawNL+wr)/((1.+wr)*(1.+wr)))*directLight.color; vec3 irrS=dotNL*directLight.color;
#else
 vec3 irradiance = dotNL * directLight.color; vec3 irrS=irradiance;
#endif`).replace('reflectedLight.directSpecular += irradiance * BRDF_GGX(','reflectedLight.directSpecular += irrS * BRDF_GGX(');
export const halton=(i,b)=>{let f=1,r=0;for(;i>0;i=Math.floor(i/b)){f/=b;r+=f*(i%b);}return r;};
export class Film{
  constructor(w,h,canvas,ss=1){
    const w0=w,h0=h;w*=ss;h*=ss;this.w=w;this.h=h;this.ss=ss;const r=this.r=new T.WebGLRenderer({canvas,antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
    r.setPixelRatio(1);r.setSize(w0,h0,false);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;r.toneMapping=T.NoToneMapping;r.outputColorSpace=T.LinearSRGBColorSpace;
    const o={type:T.HalfFloatType,minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:true,stencilBuffer:false};
    this.a=new T.WebGLRenderTarget(w,h,o);this.sum=new T.WebGLRenderTarget(w,h,{...o,type:T.FloatType,depthBuffer:false});
    this.b1=new T.WebGLRenderTarget(w>>2,h>>2,{...o,depthBuffer:false});this.b2=this.b1.clone();
    const q=this.q=new T.Mesh(new T.PlaneGeometry(2,2));this.qs=new T.Scene();this.qs.add(q);q.frustumCulled=false;this.qc=new T.OrthographicCamera(-1,1,1,-1,0,1);
    if(ss>1)this.o8=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,minFilter:T.NearestFilter,magFilter:T.NearestFilter,depthBuffer:false});
    // windowed-sinc reduction of the oversized picture, then a light unsharp mask: crisp edges without steps
    this.down=new T.ShaderMaterial({vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`uniform sampler2D t;uniform float ss,am;float k(float x){x=abs(x);if(x<1e-4)return 1.;if(x>=3.)return 0.;float a=3.14159265*x;return 3.*sin(a)*sin(a/3.)/(a*a);}
      void main(){vec2 c=gl_FragCoord.xy*ss;ivec2 b=ivec2(floor(c));vec3 s=vec3(0.),g=vec3(0.),lo=vec3(9.),hi=vec3(-9.);float w=0.,v=0.;int R=int(ceil(3.*ss));for(int y=-R;y<R;y++)for(int x=-R;x<R;x++){vec2 d=(vec2(b+ivec2(x,y))+.5-c)/ss;vec3 q=texelFetch(t,clamp(b+ivec2(x,y),ivec2(0),textureSize(t,0)-1),0).rgb;float a=k(d.x)*k(d.y);s+=q*a;w+=a;float e=exp(-dot(d,d)*.9);g+=q*e;v+=e;if(max(abs(d.x),abs(d.y))<1.6){lo=min(lo,q);hi=max(hi,q);}}s/=w;g/=v;gl_FragColor=vec4(clamp(s+(s-g)*am,lo,hi),1.);}`,uniforms:{t:{value:null},ss:{value:ss},am:{value:.55}},depthTest:false,depthWrite:false});
    const vs='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
    this.add=new T.ShaderMaterial({vertexShader:vs,fragmentShader:'varying vec2 u;uniform sampler2D t;uniform float k,m;void main(){vec3 c=min(texture2D(t,u).rgb,vec3(m));gl_FragColor=vec4(c*k,1.);}',uniforms:{t:{value:null},k:{value:1},m:{value:6}},blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,depthTest:false,depthWrite:false,transparent:true});
    this.blur=new T.ShaderMaterial({vertexShader:vs,fragmentShader:'varying vec2 u;uniform sampler2D t;uniform vec2 d;uniform float th;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-9;i<=9;i++){float g=exp(-float(i*i)/32.);vec3 c=texture2D(t,u+d*float(i)).rgb;if(th>0.){vec2 e=d.yx*.5;c=(c+texture2D(t,u+d*(float(i)+.5)+vec2(0.,d.x*.5)).rgb+texture2D(t,u+d*(float(i)+.25)-vec2(0.,d.x*.5)).rgb)/3.;}if(th>0.){float l=max(c.r,max(c.g,c.b));c*=smoothstep(th,th*2.5,l);}s+=c*g;w+=g;}gl_FragColor=vec4(s/w,1.);}',uniforms:{t:{value:null},d:{value:new T.Vector2()},th:{value:0}},depthTest:false,depthWrite:false});
    this.look={exposure:1,bloom:.35,threshold:1.1,sat:1.04,contrast:1.06,tint:[1,1,1],lift:[0,0,0],vig:.35,grain:.018,fade:1};
    this.out=new T.ShaderMaterial({vertexShader:vs,fragmentShader:`varying vec2 u;uniform sampler2D t,b;uniform float ex,bl,sa,co,vi,gr,se,fa;uniform vec3 ti,li;
      vec3 fit(vec3 v){vec3 a=v*(v+.0245786)-.000090537;vec3 b=v*(.983729*v+.4329510)+.238081;return a/b;}
      vec3 aces(vec3 c){const mat3 I=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777);const mat3 O=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);return clamp(O*fit(I*c),0.,1.);}
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+se)*43758.5453);}
      void main(){vec3 c=texture2D(t,u).rgb+bl*texture2D(b,u).rgb;c*=ex*ti;vec2 d=(u-.5)*vec2(.85,1.);c*=1.-vi*smoothstep(.15,.75,dot(d,d)*2.2);
      c=aces(c*1.25);c=pow(c,vec3(1./2.2));c+=li*(1.-c);float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,sa);c=(c-.5)*co+.5;c+=(h(gl_FragCoord.xy)-.5)*gr*(1.-.6*l);gl_FragColor=vec4(clamp(c,0.,1.)*fa,1.);}`,
      uniforms:{t:{value:null},b:{value:null},ex:{value:1},bl:{value:.3},sa:{value:1},co:{value:1},vi:{value:.3},gr:{value:0},se:{value:0},fa:{value:1},ti:{value:new T.Vector3(1,1,1)},li:{value:new T.Vector3()}},depthTest:false,depthWrite:false});
  }
  pass(m,to){this.q.material=m;this.r.setRenderTarget(to);this.r.render(this.qs,this.qc);}
  // set(i,n,dt): place the scene for sub-render i; dt in [-.5,.5] of the shutter
  frame(scene,cam,{n=8,aperture=0,focus=3,set=null,seed=0}={}){
    const r=this.r;r.setRenderTarget(this.sum);r.setClearColor(0,0);r.clear();const M=new T.Matrix4(),P=cam.position.clone(),Q=cam.quaternion.clone();
    r.autoClear=true;
    for(let i=0;i<n;i++){
      if(set)set(i,n,(i+.5)/n-.5);else{cam.position.copy(P);cam.quaternion.copy(Q);}
      cam.updateMatrixWorld();cam.updateProjectionMatrix();
      const jx=halton(i+1,2)-.5,jy=halton(i+1,3)-.5,a=2*Math.PI*halton(i+1,5),R=Math.sqrt((i+.5)/n)*aperture,lx=R*Math.cos(a),ly=R*Math.sin(a);
      const e=cam.projectionMatrix.elements;e[8]+=2*jx/this.w-e[0]*lx/focus;e[9]+=2*jy/this.h-e[5]*ly/focus;cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      if(R){const p=cam.position.clone();cam.translateX(lx);cam.translateY(ly);cam.updateMatrixWorld();cam.position.copy(p);}
      cam.matrixAutoUpdate=false;cam.matrixWorldAutoUpdate=false;
      r.setRenderTarget(this.a);r.setClearColor(scene.userData.clear??0,1);r.clear();r.render(scene,cam);
      cam.matrixAutoUpdate=true;cam.matrixWorldAutoUpdate=true;
      r.autoClear=false;this.add.uniforms.t.value=this.a.texture;this.add.uniforms.k.value=1/n;this.add.uniforms.m.value=this.clamp||6;this.pass(this.add,this.sum);r.autoClear=true;
    }
    const L=this.look,B=this.blur.uniforms,o=this.out.uniforms;
    B.t.value=this.sum.texture;B.d.value.set(1/(this.w>>2),0);B.th.value=L.threshold;this.pass(this.blur,this.b1);
    B.t.value=this.b1.texture;B.d.value.set(0,1/(this.h>>2));B.th.value=0;this.pass(this.blur,this.b2);for(const k of[1.7,2.9]){B.t.value=this.b2.texture;B.d.value.set(k/(this.w>>2),0);this.pass(this.blur,this.b1);B.t.value=this.b1.texture;B.d.value.set(0,k/(this.h>>2));this.pass(this.blur,this.b2);}
    o.t.value=this.sum.texture;o.b.value=this.b2.texture;o.ex.value=L.exposure;o.bl.value=L.bloom;o.sa.value=L.sat;o.co.value=L.contrast;o.vi.value=L.vig;o.gr.value=L.grain;o.se.value=(seed*7.13)%31;o.fa.value=L.fade;o.ti.value.fromArray(L.tint);o.li.value.fromArray(L.lift);
    if(this.ss>1){this.pass(this.out,this.o8);this.down.uniforms.t.value=this.o8.texture;this.pass(this.down,null);}else this.pass(this.out,null);
  }
}
// key light with a disc of size `r`; dome: the sky as many shadowed directions, one per sub-render
export class Rig{
  constructor(scene){this.s=scene;this.keys=[];this.dome=null;}
  key({pos,to=[0,1,0],color=0xffffff,power=3,r=.4,size=3,map=1024,near=.1,far=30,spot=null,pen=.6,bias=-.0004,nb=.012}){
    let l;if(spot){l=new T.SpotLight(color,power,0,spot,pen,2);l.shadow.camera.near=near;l.shadow.camera.far=far;}
    else{l=new T.DirectionalLight(color,power);const c=l.shadow.camera;c.left=c.bottom=-size;c.right=c.top=size;c.near=near;c.far=far;}
    l.castShadow=true;l.shadow.mapSize.set(map,map);l.shadow.bias=bias;l.shadow.normalBias=nb;l.shadow.radius=1.5;l.target.position.fromArray(to);this.s.add(l,l.target);const k={l,p:new T.Vector3(...pos),t:new T.Vector3(...to),r};this.keys.push(k);l.position.copy(k.p);return k;}
  sky({color=0xbfd4ff,ground=0x6b5540,power=1.2,size=4,map=1024,to=[0,1,0],up=.25,warm=null}){const l=new T.DirectionalLight(color,power);l.castShadow=true;l.shadow.mapSize.set(map,map);const c=l.shadow.camera;c.left=c.bottom=-size;c.right=c.top=size;c.near=.1;c.far=40;l.shadow.bias=-.0006;l.shadow.normalBias=.03;l.shadow.radius=2.5;l.target.position.fromArray(to);this.s.add(l,l.target);this.dome={l,t:new T.Vector3(...to),power,up,warm,c:new T.Color(color)};
    if(ground){this.g=new T.HemisphereLight(0,ground,power*.35);this.s.add(this.g);}return this.dome;}
  set(i,n){const X=new T.Vector3(),Y=new T.Vector3(),D=new T.Vector3();
    this.keys.forEach((k,j)=>{D.subVectors(k.t,k.p).normalize();X.set(0,1,0);if(Math.abs(D.y)>.95)X.set(1,0,0);X.cross(D).normalize();Y.crossVectors(D,X);const a=2*Math.PI*halton(i+1+j*3,2),r=Math.sqrt(halton(i+1+j*5,3))*k.r;k.l.position.copy(k.p).addScaledVector(X,r*Math.cos(a)).addScaledVector(Y,r*Math.sin(a));});
    if(this.dome){const d=this.dome,a=2*Math.PI*((i*.618034+.13)%1),y=d.up+(1-d.up)*((i+.5)/n),q=Math.sqrt(1-y*y);d.l.position.set(q*Math.cos(a),y,q*Math.sin(a)).multiplyScalar(15).add(d.t);d.l.intensity=d.power;if(d.warm)d.l.color.copy(d.c).lerp(d.warm.c,Math.max(0,Math.cos(a-d.warm.a))*(1-y));}}
}
const tl=new T.TextureLoader(),gl=new GLTFLoader();
export const tex=(u,{srgb=false,rep=null,aniso=8}={})=>new Promise((ok,no)=>tl.load(u,t=>{t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;if(rep)t.repeat.set(rep[0],rep[1]);t.anisotropy=aniso;t.flipY=false;ok(t);},0,()=>no(new Error('texture '+u))));
export const model=u=>gl.loadAsync(u);
export const env=async(film,u)=>{const t=await new RGBELoader().loadAsync(u);t.mapping=T.EquirectangularReflectionMapping;const p=new T.PMREMGenerator(film.r);const e=p.fromEquirectangular(t).texture;p.dispose();return{env:e,bg:t};};
export {T,skClone};
