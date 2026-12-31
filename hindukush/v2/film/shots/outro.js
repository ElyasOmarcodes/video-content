// پای: د شپې غرونه، لوګو او یوه لنډه کرښه
import {peaks,words} from './intro.js';
export default async function(c){const {K,T,view,film}=c,{seg,mix}=K,P=await peaks(c,'night'),W=words(c,'له موږ سره پاتې شئ',1.1,-.55,'#e9eef8');const bar=K.box(c.scene,new T.MeshBasicMaterial({color:0xf08a10,fog:false}),0,-.36,.06,1.25,.012,.004);bar.castShadow=false;
  return{aperture:.010,fade:t=>seg(t,0,.6)*(1-seg(t,4.6,5.45)),draw(t,u){const g=seg(t,.1,1.4);P.L.parts.forEach((p,i)=>{p.position.copy(p.p0);p.rotation.set(p.r0.x,p.r0.y+(1-g)*(.9+.12*i),p.r0.z);p.position.z=p.p0.z-(1-g)*(.8+.1*i);});const b=seg(t,1.0,1.5);bar.scale.x=Math.max(.001,b);bar.visible=b>0;const w=seg(t,1.35,1.9);W.visible=w>0;W.material.opacity=w;P.CL.forEach((m,i)=>m.position.x=m.x0-t*(.3+.1*i));
    view([mix(.55,0,K.sm(t/5.5)),mix(.10,.16,u),mix(4.25,4.75,u)],[0,.02,0],38);film.f0=mix(4.25,4.75,u);P.M.position.x=mix(3,6,u);}};}
