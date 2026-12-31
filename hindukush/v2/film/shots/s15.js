// ټاپه پر دوسیه لګي
import {office,file,desk} from '../sets/office.js';
export default async function(c){const {K,T,scene:s,view,film,actor}=c,{V,seg,mix}=K,O=await office(c),D=desk(K,s),f=await file(K,s,T),S=D.stamp('فساد'),A=await actor('soldier2');A.mesh.cap.visible=false;f.position.set(0,O.top,.0);S.mark.position.set(-.028,O.top+.0072,.09);S.mark.rotation.z=.14;
  return{aperture:.010,draw(t,u){const H=52.52,d=t<H?1-Math.pow(K.cl((t-52.18)/(H-52.18)),2):seg(t,52.78,53.4),up=mix(0,.24,d);S.g.position.set(-.028-.08*d*(t>H?1:.3),O.top+.0075+up,.09-.06*d);S.g.rotation.set(.12*d,.14,0);S.mark.visible=t>H;const sh=t>H?Math.exp(-(t-H)*11)*.006*Math.sin((t-H)*70):0;
    K.at(A,.02,0,-.62);K.sit(A,{seat:.50,lean:.30+.06*(1-d),feet:.42});K.look(A,.42,-.05);K.blink(A,t,1);const p=S.g.position;K.hand(A,'Right',V(p.x-.072,p.y+.112,p.z-.060),{pole:V(-.9,1.1,-.5),grip:1.05});K.palm(A,'Right',V(.42,-.45,.8),V(.1,-.9,-.35),.95);K.hand(A,'Left',V(.155,O.top+.03,-.06),{pole:V(.8,.8,-.7),grip:.22});K.palm(A,'Left',V(-.35,-.1,.9),V(0,-1,0),.95);
    view([mix(.36,.16,u),mix(1.30,1.18,u)+sh,mix(.80,.62,u)],[-.01,.84+sh,-.02],mix(42,40,u));film.f0=mix(.95,.68,u);}};}
