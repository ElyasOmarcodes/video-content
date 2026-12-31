// پر دېوال یوازې د وسلوالو سیوري؛ بیا رڼا مړه کېږي
import {street} from '../sets/street.js';
export default async function(c){const {K,view,film,rig,scene:s}=c,{seg,mix,V}=K,O=await street(c,{lamp:[2.3,-5.4,4.0],lampPower:90,doors:[[2.55,-1.6,-Math.PI/2]],car:[1.5,-6.4]}),A=[await c.actor('masked'),await c.actor('masked')],r=A.map(()=>K.rifle(s)),key=rig.key({pos:[2.2,1.12,3.9],to:[-2.6,1.55,-1.0],color:0xffb060,power:300,r:.03,spot:.62,pen:.4,near:.3,far:11,map:3072,bias:-.0004,nb:.006}),v=.62;
  // only their shadows are ever seen
  const hide=o=>{for(const m of [].concat(o.material)){m.colorWrite=false;m.depthWrite=false;}};[...A.map(a=>a.root),...r.map(q=>q.isObject3D?q:q.g||q.group||q.root)].forEach(g=>g.traverse(o=>{if(o.isMesh)hide(o);}));
  return{aperture:.008,fade:t=>1-.92*seg(t,131.75,132.4),draw(t,u){const on=t<131.2?1+.05*Math.sin(t*29):t<131.75?mix(1,.12,seg(t,131.2,131.32))+.5*K.bump(t,131.36,131.48,131.60,131.75):mix(.12,0,seg(t,131.75,131.85));key.l.intensity=300*on;O.setLamp(on);
    A.forEach((a,i)=>{const z=2.5-i*1.05-v*(t-128.05)*.92,x=.10-.18*i;K.at(a,x,0,z,Math.PI+.10);K.rest(a);K.walk(a,t+i*.55,{v,stride:.44,arms:0});K.carry(a,r[i],{y:1.20,a:-1.15});K.look(a,.05,.2*Math.sin(t*1.4+i));});
    const e=u;view([mix(1.55,1.25,e),mix(1.35,1.4,e),mix(.5,-.1,e)],[-2.55,mix(1.65,1.75,e),mix(-1.5,-2.4,e)],mix(56,58,e));film.f0=mix(4.2,4.1,e);}};}
