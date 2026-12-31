// تارونه: ګوډاګیان د پورته لاسونو په حرکت خوځېږي
import {chess,strings} from '../sets/chess.js';
export default async function(c){const {K,view,film}=c,{seg,mix,V}=K,C=await chess(c),S=strings(c),A=[await c.actor('fighter'),await c.actor('fighter2'),await c.actor('civ3')],R=A.map(()=>S.make()),X=[-1.2,.05,1.28],Z=[.9,.1,.8];
  return{aperture:.03,draw(t,u){const H=[];A.forEach((a,i)=>{const w=t*2.1+i*1.7,s=Math.sin(w),q=Math.sin(w*.5);K.at(a,X[i],C.BY,Z[i],.12*q);K.rest(a);a.bones.Hips.position.y+=.012*s;a.root.updateMatrixWorld(true);K.legTo(a,'Left',K.W(a,.13,.085+.10*Math.max(0,q),.02+.10*Math.max(0,q)));K.legTo(a,'Right',K.W(a,-.13,.085+.10*Math.max(0,-q),.02+.10*Math.max(0,-q)));K.turn(a,'Spine',.10,0,.05*s);K.turn(a,'Spine2',.05);K.look(a,.36,.10*q,.16*s);
      for(const[Sd,k,z]of[['Left',1,s],['Right',-1,-s]]){K.hand(a,Sd,K.W(a,k*.52,1.30+.20*z,.26),{pole:K.W(a,k*1.0,1.15,-.3),grip:.45});K.palm(a,Sd,K.W(a,k*.35,-.85,.25).sub(K.W(a,0,0,0)),K.W(a,0,-.3,-1).sub(K.W(a,0,0,0)),.9);}K.blink(a,t,i);
      const cx=X[i]+.12*Math.sin(w*.8),cy=3.75+.13*s;R[i].set(a,cx,cy,Z[i]+.12,w);H.push([cx,cy,Z[i]]);});
    C.player(t,[H[0][0]-.05,H[0][1]+.62,H[0][2]-.95],[H[2][0]+.05,H[2][1]+.62,H[2][2]-.95],{grip:.8,gl:.8,lean:.10,rf:[.05,-.35,.93],rn:[0,-.93,-.35],lf:[-.05,-.35,.93],ln:[0,-.93,-.35]});
    const e=K.sm(u);view([mix(.25,.9,e),mix(1.25,2.0,e),mix(5.2,8.4,e)],[mix(.05,.05,e),mix(1.6,2.55,e),0],mix(48,54,e));film.f0=mix(4.9,7.9,e);}};}
