// لوبغاړی له تورتم رڼا ته راټیټېږي؛ دواړه لاسونه یې پر تخته
import {chess} from '../sets/chess.js';
export default async function(c){const {K,view,film,rig}=c,{seg,mix,V}=K,C=await chess(c),L=[['pawn','white',2,5],['pawn','white',5,5],['pawn','white',3.5,6],['knight','black',6.3,2.2],['bishop','black',.7,2.2],['rook','black',7,4],['pawn','white',1,6.4]].map(a=>[C.piece(a[0],a[1]),a]);
  return{aperture:.05,draw(t,u){for(const[p,a]of L)C.put(p,a[2],a[3]);const e=seg(t,165.95,168.0),d=bump2(t);C.player(t,[mix(-3.6,-2.0,e),C.BY+.62+.10*d,mix(-3.0,-1.2,e)],[mix(3.4,2.0,e),C.BY+.62,mix(-3.0,-1.2,e)],{lean:.02+.13*e,grip:.18+.2*d,gl:.22,rf:[.25,-.16,.95],rn:[0,-1,.1]});K.look(C.P,mix(.05,-.18,e),.06*Math.sin(t*.9),0,.06,0);C.P.face('browDown',.6);K.blink(C.P,t,2);
    view([0,mix(2.0,2.45,u),mix(8.3,6.6,u)],[0,mix(2.5,2.95,u),-2],48);film.f0=mix(9.6,8.6,u);}};function bump2(t){return Math.max(0,Math.sin(t*9))*.6;}}
