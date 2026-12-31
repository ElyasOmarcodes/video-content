// لوبغاړی آس پورته کوي او پر بله خونه یې ږدي
import {chess} from '../sets/chess.js';
export default async function(c){const {K,view,film}=c,{seg,mix,V}=K,C=await chess(c),kn=C.piece('knight','black'),L=[['pawn','white',1,5],['pawn','white',5.0,5.6],['pawn','white',6,3.6],['king','white',7,6],['rook','black',5,1],['bishop','black',1,2]].map(a=>[C.piece(a[0],a[1]),a]);
  return{aperture:.03,draw(t,u){for(const[p,a]of L)C.put(p,a[2],a[3]);const g=seg(t,21.24,21.55),e=seg(t,21.75,23.0),l=1.0*Math.sin(Math.PI*e)+.0,r=seg(t,23.15,23.8),f=mix(1.9,3.4,e),rk=mix(1.6,5.0,e);C.put(kn,f,rk,{lift:l});kn.rotation.y=.25;const p=kn.position;
    C.player(t,[p.x-.26-.5*r,p.y+mix(2.6,1.72,g)+1.0*r,p.z-.20-.5*r],undefined,{grip:mix(.3,.85,g)*(1-.5*r),lean:.05+.05*e,rf:[.10,-.80,.58],rn:[0,-.58,-.80]});
    view([mix(2.1,.9,u),mix(1.7,1.35,u),mix(6.3,5.6,u)],[mix(-.35,-.05,u),mix(1.3,1.35,u),.3],44);film.f0=mix(6.1,4.2,e);}};}
