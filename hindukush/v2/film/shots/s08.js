// درې تنه د ډېوې لاندې ګرم بحث کوي
import {street} from '../sets/street.js';
export default async function(c){const {K,view,film,rig}=c,{seg,mix,V}=K,O=await street(c,{lamp:[-1.9,-1.6,4.0],car:[1.5,-6.2]}),A=await c.actor('civ1'),B=await c.actor('civ2'),D=await c.actor('civ3');rig.key({pos:[1.8,2.0,2.8],to:[0,1.35,-1.1],color:0xffc890,power:26,r:.4,spot:.5,pen:1,near:.4,far:8,map:1024});
  B.mesh.topi.material.color.multiplyScalar(.45);
  return{aperture:.02,draw(t,u){const g=(a,k,s)=>{for(const[S,q]of[['Left',1],['Right',-1]]){const w=Math.sin(t*(5.2+.8*q)+s+q);K.hand(a,S,K.W(a,q*mix(.31,.24+.06*w,k),mix(.83,1.22+.09*w,k),mix(.06,.42+.05*w,k)),{pole:K.W(a,q*.75,.85,-.4),grip:mix(.4,.15,k)});K.palm(a,S,K.W(a,-q*.15*k,mix(-1,.25+.3*w,k),mix(.1,.95,k)).sub(K.W(a,0,0,0)),K.W(a,-q*mix(1,.7,k),.5*k,0).sub(K.W(a,0,0,0)),.95);}a.face('open',k*(.35+.35*Math.sin(t*17+s)));a.face('browUp',.4*k);};
    const s1=1-seg(t,24.95,25.2),s2=seg(t,24.95,25.2);K.at(A,-.62,0,-1.05,.85);K.rest(A);K.stance(A,t);g(A,s1,0);K.look(A,.02+.05*Math.sin(t*6)*s1,mix(.05,-.10,s2));K.blink(A,t,1);
    K.at(B,.66,0,-1.10,-.85);K.rest(B);K.stance(B,t,{s:2});g(B,s2,2);K.look(B,.02+.05*Math.sin(t*5.4)*s2+.10*Math.sin(t*3)*s1*0,.10*Math.sin(t*4)*s1);K.blink(B,t,3);
    K.at(D,.03,0,-1.85,0);K.rest(D);K.stance(D,t,{s:4,arms:'fold'});K.look(D,.03+.05*Math.sin(t*4.4),mix(-.38,.38,s2));K.blink(D,t,5);D.face('browDown',.5);
    view([mix(.55,-.15,u),1.55,mix(3.0,2.5,u)],[0,1.36,-1.2],46);film.f0=mix(4.2,3.7,u);}};}
