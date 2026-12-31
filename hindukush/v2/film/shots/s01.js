// جنرال پر لویه تخته؛ شاته په تیاره کې پټ لوبغاړی
import {chess} from '../sets/chess.js';
export default async function(c){const {K,view,film}=c,{seg,mix,V,wob}=K,C=await chess(c),G=await c.actor('general'),L=[['pawn','white',1,4],['pawn','white',6,4],['pawn','black',1,2],['rook','black',6,2],['knight','black',0,6],['bishop','white',7,6],['king','black',4,1]].map(a=>[C.piece(a[0],a[1]),a]);
  return{aperture:.03,draw(t,u){for(const[p,a]of L)C.put(p,a[2],a[3]);const g=C.sq(3.5,5);K.at(G,g.x,g.y,g.z,0);K.rest(G);K.stance(G,t);const up=seg(t,1.0,2.3);K.look(G,mix(.05,-.30,up),mix(0,-.30,up)+.02*wob(t),0,-.1*up,-.12*up);K.blink(G,t,1);G.face('browUp',.4*up);
    const e=K.sm(u);C.player(t,[mix(-2.6,-.75,e),mix(5.4,3.35,e),mix(-1.6,.55,e)],undefined,{grip:mix(.2,.7,e),lean:.05*e});
    view([mix(.9,.35,e),mix(1.35,1.15,e),mix(5.4,4.3,e)],[mix(-.05,-.05,e),mix(1.75,1.95,e),0],mix(46,48,e));film.f0=mix(4.0,3.0,e);}};}
