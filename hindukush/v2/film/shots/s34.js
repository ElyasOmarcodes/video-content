// د ډلې مشر په کوڅه کې ځي، شاته ګوري؛ یو سیوری ورپسې دی
import {street} from '../sets/street.js';
export default async function(c){const {K,view,film,rig}=c,{seg,mix,V}=K,O=await street(c,{lamp:[-2.2,-2.6,4.0],car:[1.5,-3.6]}),A=await c.actor('fighter'),B=await c.actor('masked'),v=.80;rig.key({pos:[-1.6,2.3,4.6],to:[-.1,1.3,-.2],color:0xc8d6ff,power:46,r:.35,spot:.5,pen:1,near:.4,far:12,map:1024});
  return{aperture:.02,draw(t,u){const z=-3.9+v*(t-119.98);K.at(A,-.15,0,z,.03);K.rest(A);K.walk(A,t,{v,stride:.52});const bk=K.bump(t,121.6,122.1,122.9,123.4),fr=K.bump(t,124.0,124.4,125.2,125.6);K.turn(A,'Spine2',0,.45*bk);K.look(A,.03,1.05*bk-.55*fr,0,0,.2*bk-.1*fr);K.blink(A,t,2);A.face('browUp',.5*bk);A.face('browSad',.5);
    const zb=-9.4+.86*(t-119.98),hide=seg(t,122.0,122.5);K.at(B,mix(.55,1.05,hide),0,zb,0);K.rest(B);K.walk(B,t+.4,{v:.86,stride:.54});K.look(B,.06,-.1);
    const e=u;view([mix(.55,.30,e),mix(1.5,1.52,e),mix(.4,3.0,e)],[mix(-.10,.0,e),mix(1.42,1.42,e),mix(-4,-1.2,e)],mix(44,42,e));film.f0=Math.abs(mix(.4,3.0,e)-z)-.1;}};}
