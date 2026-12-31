// جنرال د شپې په کوڅه کې درېږي
import {office,file} from '../sets/office.js';
export default async function(c){const {K,T,scene:s,actor,view,film,start,len}=c,{V,seg,mix,wob,bump}=K,O=await office(c),G=await actor('general'),f=await file(K,s,T);f.position.set(0,O.top,.10);f.rotation.y=.04;
  const pg=K.group(s);K.box(pg,K.std({map:K.sheet('راپور'),roughness:.9}),.105,0,0,.21,.0015,.30);
  return{aperture:.007,focus:()=>film.f0,draw(t,u){t-=start;O.flag.wave(t);K.at(G,0,0,-.80);K.sit(G,{seat:.50,lean:.16+.012*Math.sin(t*1.7),feet:.40});
    // turns a page, then lifts his eyes slowly to the door
    const up=seg(t,1.5,2.5),pt=seg(t,.25,1.05);K.look(G,mix(.34,-.03,up)+.012*wob(t),mix(.04,.26,up),.02,mix(.06,-.02,up),mix(0,.16,up));K.blink(G,t+.9,1);G.face('browDown',.5+.5*up);G.face('squint',.35*up);
    pg.position.set(-.115,O.top+.012,.10);pg.rotation.set(0,.04,Math.PI*pt*.98+.01);
    const a=Math.PI*pt,hx=-.115+.20*Math.cos(a),hy=O.top+.035+.19*Math.sin(a);const back=seg(t,1.05,1.6);
    K.hand(G,'Left',V(mix(hx+.05,.20,back),mix(hy+.02,O.top+.035,back),mix(.02,-.06,back)),{pole:V(.9,.9,-.6),grip:.28});K.palm(G,'Left',V(-.55,-.25,.75),V(-.25,-1,.1),.9);
    K.hand(G,'Right',V(-.24,O.top+.035,-.08),{pole:V(-.9,.9,-.6),grip:.25});K.palm(G,'Right',V(.5,-.12,.8),V(.1,-1,0),.9);
    u=K.sm(u);view([mix(.62,.24,u),mix(1.42,1.36,u),mix(1.55,.78,u)],[mix(.02,.0,u),mix(1.12,1.14,u),-.62],mix(38,36,u));film.f0=mix(2.2,1.42,u);}};
}
