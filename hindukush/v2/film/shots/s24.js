// د چارواکي لوی سیوری د دېوال پر سر؛ خلک ترې لاندې ټیټ تېرېږي
import {yard} from '../sets/yard.js';
export default async function(c){const {K,view,film,rig,scene:s}=c,{seg,mix,V}=K,Y=await yard(c,{tod:'grim',wz:-3.4,wire:false,to:[0,1,-1],fpw:26});Y.sun.l.intensity=260;const key=rig.key({pos:[.9,1.21,13.5],to:[-.2,1.75,-3.4],color:0xffb878,power:1500,r:.06,spot:.24,pen:.5,near:2,far:22,map:3072,bias:-.0003,nb:.01});
  const G=await c.actor('general'),P=[await c.actor('civ3'),await c.actor('civ2'),await c.actor('civ1')],v=.52;G.root.traverse(o=>{if(o.isMesh)o.layers.set(0);});
  return{aperture:.012,draw(t,u){K.at(G,.50,0,7.6,Math.PI);K.rest(G);K.stance(G,t,{arms:'back'});K.look(G,.12,.55*Math.sin((t-87.7)*.8));
    P.forEach((a,i)=>{const x=2.2-i*1.15-v*(t-87.72)+.3*i,z=-1.7+.35*(i%2);K.at(a,x+.6,0,z,-Math.PI/2);K.rest(a);K.walk(a,t,{v,s:i*.37,stride:.40,arms:.5});K.turn(a,'Spine',.22);K.turn(a,'Spine1',.16);K.look(a,.34,(i===1?-.35:0)*seg(t,89.4,90.2));a.face('browSad',.8);K.blink(a,t,i);});
    const e=u;view([mix(1.3,.4,e),mix(1.35,1.55,e),mix(3.9,4.4,e)],[mix(.1,-.1,e),mix(1.55,1.75,e),-2],mix(48,50,e));film.f0=mix(5.6,6.0,e);}};}
