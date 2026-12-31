// دوه مخامخ څېرې، سترګې په سترګو کې
import {office} from '../sets/office.js';
export default async function(c){const {K,view,film,actor,rig}=c,{V,seg,mix}=K,O=await office(c),G=await actor('general'),A=await actor('fighter2');O.desk.visible=false;O.lamp.visible=false;rig.key({pos:[0,2.5,-1.5],to:[0,1.6,.3],color:0xffb060,power:14,r:.1,spot:.8,pen:1,near:.2,far:5,map:512});rig.key({pos:[0,1.9,2.0],to:[0,1.6,.3],color:0xc0d0f0,power:7,r:.4,spot:.6,pen:1,near:.2,far:5,map:512});
  return{aperture:.013,draw(t,u){const e=.035*K.sm(u);K.at(G,-.31+e,0,.30,Math.PI/2);K.rest(G);K.stance(G,t);K.look(G,.03+.05*u,0);G.face('browDown',1);G.face('squint',.5);K.at(A,.31-e,0,.30,-Math.PI/2);K.rest(A);K.stance(A,t,{s:3});K.look(A,-.04+.05*u,0);A.face('browDown',1);A.face('squint',.5);K.blink(A,t+.4,2);
    view([0,1.62,mix(1.66,1.44,u)],[0,1.60,.30],44);film.f0=mix(1.34,1.13,u);}};}
