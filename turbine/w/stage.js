// the set: sky, sun, land, turbine
import {T,Rig,env} from './core.js';import {buildTurbine} from './turbine.js';import {buildWorld,HAZE,TIME,SUN} from './world.js';
const V=a=>new T.Vector3(...a);
export async function setup(film,{q=1,W,H,world=true}={}){
  const scene=new T.Scene(),cam=new T.PerspectiveCamera(38,W/H,.05,60000),rig=new Rig(scene);
  const e=await env(film,'ph/kloofendal_48d_partly_cloudy_puresky.hdr');e.bg.mapping=T.EquirectangularReflectionMapping;scene.background=e.bg;scene.environment=e.env;scene.environmentIntensity=.85;scene.backgroundIntensity=1.25;
  // the sky picture is turned so that its sun sits upwind and on the viewer's side
  const az=Math.atan2(.62,-.70),el=47.9*Math.PI/180,sun=new T.Vector3(Math.cos(el)*Math.cos(az),Math.sin(el),Math.cos(el)*Math.sin(az));SUN.value.copy(sun);
  const u=.59497,a0=(u-.5)*2*Math.PI; // direction of the picture's sun: atan2(z,x)
  scene.backgroundRotation.y=scene.environmentRotation.y=a0-az;
  const S={film,scene,cam,rig,sun,W,H,look(p,a,fov=38,roll=0){cam.position.set(...p);cam.fov=fov;cam.up.set(Math.sin(roll),Math.cos(roll),0);cam.lookAt(...a);cam.updateProjectionMatrix();S.at=V(a);}};
  S.key=rig.key({pos:[0,10,0],to:[0,0,0],color:0xfff0da,power:4.6,r:1,size:60,map:4096,near:1,far:400});S.dome=rig.sky({color:0xb9d3ff,ground:0x5d6a3a,power:.75,size:60,map:2048,up:.12});
  // light covers a square of half-width R round the point P (default: what the camera looks at)
  S.rig3=(R,P=S.at)=>{const k=S.key,c=k.l.shadow.camera,D=Math.max(30,R*2.2);k.t.copy(P);k.l.target.position.copy(P);k.p.copy(P).addScaledVector(sun,D);k.r=D*.011;c.left=c.bottom=-R;c.right=c.top=R;c.near=1;c.far=D*2.2+60;c.updateProjectionMatrix();k.l.shadow.normalBias=Math.max(.004,R*.0011);k.l.shadow.bias=-.00025;
    const d=S.dome,dc=d.l.shadow.camera,r2=Math.min(R,26);d.t.copy(P);d.l.target.position.copy(P);dc.left=dc.bottom=-r2;dc.right=dc.top=r2;dc.near=.1;dc.far=60;dc.updateProjectionMatrix();d.l.shadow.normalBias=Math.max(.006,r2*.003);};
  const tb=S.tb=buildTurbine();scene.add(tb.root);
  if(world){const w=S.world=await buildWorld(scene,{q});tb.root.position.y=.12;w.meadow([[-45,42,9,q<.6?26000:52000],[-38,38,22,q<.6?22000:70000]]);w.bench(-41.2,40.6,2.4);w.chalet(62,-118,-.55);w.chalet(-150,-210,.4,.95);w.chalet(180,-260,.2);
    // three sister machines on the next rises
    S.far=[];for(const[x,z,s]of[[150,-330,1.3],[-190,-420,2.6],[420,-560,.4],[640,-300,4.1]]){const g=new T.Group();const y=w.gd(x,z)-.25;g.position.set(x,y,z);const t=new T.Group();tb.root.traverse(()=>{});for(const o of tb.root.children)if(o.isMesh)g.add(o.clone());const n=new T.Group();n.position.copy(tb.nac.position);g.add(n);for(const o of tb.nac.children)if(o.isMesh&&o.material===tb.m.cover)n.add(o.clone());const r=tb.rotor.clone();n.add(r);scene.add(g);S.far.push([r,s]);}
    S.birds=w.flyers(9,.55,0x1b1d20,(i,t)=>{const a=t*.16+i*.11+Math.sin(i)*.1,R=70+6*Math.sin(i*2.1+t*.3);return new T.Vector3(30+R*Math.cos(a),44+5*Math.sin(i*1.7+t*.4)+i*.9,-95+R*.8*Math.sin(a));},(i,t)=>.12+.42*Math.sin(t*7+i*1.9)*(.5+.5*Math.sin(t*.7+i)));
    S.butter=w.flyers(6,.034,0xf6c945,(i,t)=>new T.Vector3(-41+Math.sin(t*.9+i*2.2)*1.6+i*.5,w.H(-41,36)+.62+.16*Math.sin(t*2.3+i*1.3)+.05*i,36.5+Math.cos(t*.7+i*1.7)*1.5-i*.4),(i,t)=>.15+1.05*Math.abs(Math.sin(t*11+i)));}
  S.pose=(th,tm)=>{TIME.value=tm;tb.set(th,tm*9);S.birds?.(tm);S.butter?.(tm);S.far?.forEach(([r,s])=>r.rotation.x=tm*1.5+s);tb.root.updateMatrixWorld(true);tb.sync();};
  return S;
}
