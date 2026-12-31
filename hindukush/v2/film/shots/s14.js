// د لیکې مخې ته ګرځي؛ هر سرتېری ورته سلام کوي
import {yard} from '../sets/yard.js';
export default async function(c){const {K,view,film}=c,{seg,mix,V}=K,Y=await yard(c,{tod:'day',flag:[3.4,-9,7.5,3],to:[0,1,-1.5]}),G=await c.actor('general'),S=[];for(const n of['soldier','soldier2','soldier','soldier2','soldier'])S.push(await c.actor(n));const v=.78;
  return{aperture:.02,draw(t,u){Y.flag.wave(t);const x=-1.75+v*(t-47.86);K.at(G,x,0,-.55,Math.PI/2);K.rest(G);K.walk(G,t,{v,stride:.55});K.look(G,.0,-.62,0,0,-.1);K.blink(G,t,1);G.face('browDown',.4);
    S.forEach((a,i)=>{const X=-1.9+i*.98;K.at(a,X,0,-1.95,0);K.rest(a);K.stance(a,t,{s:i});const p=47.86+(X+1.75)/v;K.salute(a,seg(t,p-1.0,p-.55)*(1-seg(t,p+.7,p+1.1)));K.look(a,-.04,K.cl((x-X)*.55,-.6,.6));K.blink(a,t,i*2);});
    const e=u;view([mix(-1.5,.85,e),mix(1.42,1.5,e),mix(2.7,2.5,e)],[mix(-1.05,.75,e),mix(1.38,1.40,e),-.9],mix(46,46,e));film.f0=mix(3.3,3.1,e);}};}
