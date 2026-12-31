// جنرال د لوحې مخې ته راځي، درېږي او د سرتېرو سلام ته ځواب وایي
import {yard} from '../sets/yard.js';
export default async function(c){const {K,view,film}=c,{seg,mix,V,wob}=K,Y=await yard(c,{tod:'day',sign:[.12,-5.4,0,1.0],flag:[-1.75,-6.6,7.2,2.6],to:[0,1,-1.5]}),G=await c.actor('general'),S=[await c.actor('soldier'),await c.actor('soldier2')];
  return{aperture:.022,draw(t,u){Y.flag.wave(t);S.forEach((a,i)=>{K.at(a,i?1.75:-1.45,0,-3.5,i?-.12:.12);K.rest(a);K.stance(a,t,{s:i*3});K.salute(a,seg(t,45.1+i*.08,45.6+i*.08));K.look(a,-.03,i?-.12:.12);K.blink(a,t,i+2);});
    const T0=45.55,w=t<T0,z=w?-.9-1.05*(T0-t):-.9;K.at(G,-.05,0,z,.04);K.rest(G);if(w)K.walk(G,t-T0,{v:1.05,s:.1});else{K.stance(G,t);}const sl=K.bump(t,45.75,46.15,46.95,47.35);if(sl>0)K.salute(G,sl);K.look(G,-.03,.10*seg(t,46.6,47.6)+.01*wob(t));K.blink(G,t,1);G.face('browDown',.45);
    const e=K.sm(u);view([mix(.75,.30,e),mix(1.05,1.22,e),mix(3.9,1.75,e)],[mix(.05,.0,e),mix(1.85,1.72,e),-1],mix(50,46,e));film.f0=mix(5.0,2.7,e);}};}
