// په تارونو تړل شوي نظامیان مخته بیول کېږي
import {chess,strings} from '../sets/chess.js';
export default async function(c){const {K,view,film}=c,{seg,mix,V}=K,C=await chess(c),S=strings(c),A=[await c.actor('fighter2'),await c.actor('masked'),await c.actor('fighter')],R=A.map(()=>S.make()),X=[-1.25,0,1.25],v=.62;
  return{aperture:.03,draw(t,u){const H=[];A.forEach((a,i)=>{const z=-1.6-.55*(i%2?-1:1)*.6+v*(t-169.2);K.at(a,X[i],C.BY,z,0);K.rest(a);K.walk(a,t,{v,s:i*.29,stride:.46,arms:0});K.look(a,.22,.06*Math.sin(t*2+i),.10*Math.sin(t*2.6+i));const w=t*4.2+i*1.9;for(const[Sd,k]of[['Left',1],['Right',-1]]){const y=k*Math.sin(w);K.hand(a,Sd,K.W(a,k*.36,1.22+.16*y,.36),{pole:K.W(a,k*.9,1.0,-.4),grip:.6});K.palm(a,Sd,K.W(a,k*.1,-.6,.8).sub(K.W(a,0,0,0)),K.W(a,0,-.9,-.3).sub(K.W(a,0,0,0)),.8);}
      const cy=3.7+.12*Math.sin(w),cx=X[i]+.08*Math.sin(w*.5);R[i].set(a,cx,cy,z+.1,w*.5);H.push([cx,cy,z]);});
    C.player(t,[H[0][0],H[0][1]+.62,H[0][2]-.95],[H[2][0],H[2][1]+.62,H[2][2]-.95],{grip:.8,gl:.8,lean:.10+.05*u,rf:[.05,-.35,.93],rn:[0,-.93,-.35],lf:[-.05,-.35,.93],ln:[0,-.93,-.35]});
    const e=K.sm(u);view([mix(2.2,-1.0,e),mix(1.2,1.5,e),mix(7.6,8.0,e)],[mix(.05,-.05,e),mix(2.1,2.4,e),0],mix(52,54,e));film.f0=mix(8.0,7.2,e);}};}
