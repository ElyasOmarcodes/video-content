// نقشه: ستن د پېښور پر ټکي کېني
import {warmap} from '../sets/map.js';
export default async function(c){const {K,view,film,start,scene:s,T,rig}=c,{seg,mix,V,wob}=K,M=await warmap(c),p=M.p(...M.city.psh),pin=M.pin(),tg=M.tag('پېښور',.95);
  const ring=K.mesh(s,new T.TorusGeometry(1,.012,8,80),new T.MeshBasicMaterial({color:0xff5a3c,transparent:true}));ring.rotation.x=Math.PI/2;ring.castShadow=false;
  return{get aperture(){return film.ap;},draw(t,u){const d=seg(t,7.85,8.25),q=1-d*d,hit=t-8.25;pin.position.set(p.x,p.y+3.2*q-.10+(hit>0?.03*Math.exp(-hit*7)*Math.sin(hit*40):0),p.z);pin.rotation.z=hit>0?.10*Math.exp(-hit*5)*Math.sin(hit*30):.25*q;
    const w=Math.max(0,hit)*.75%1;ring.visible=hit>0;ring.position.set(p.x,p.y+.06,p.z);ring.scale.setScalar(.08+.75*w);ring.material.opacity=(1-w)*.9;
    const k=seg(t,8.45,8.85);tg.position.set(p.x+.02,p.y+.02+.15*k,p.z+.42);tg.rotation.set(-.35-1.2*(1-k),.0,0);tg.visible=k>.01;
    const e=K.sm(u);view([mix(-.6,p.x+.35,e),mix(7.4,2.15,e),mix(5.6,p.z+2.35,e)],[mix(-.5,p.x,e),mix(0,p.y+.18,e),mix(-.6,p.z+.05,e)],mix(40,36,e));film.f0=mix(9,3.05,e);film.ap=mix(.03,.045,e);}};}
