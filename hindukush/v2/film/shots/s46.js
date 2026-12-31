// لاس وزیر راکاږي او دوې دانې له تختې غورځوي
import {chess} from '../sets/chess.js';
export default async function(c){const {K,view,film}=c,{seg,mix,V}=K,C=await chess(c),q=C.piece('queen','black'),W=[['pawn',3.15,4.6,-.5],['pawn',4.05,5.3,.7],['bishop',4.45,6.0,.9]].map(a=>[C.piece(a[0],'white'),a]),L=[['king','black',5.4,.8],['rook','black',1,1.2],['pawn','white',6.4,5.4]].map(a=>[C.piece(a[0],a[1]),a]);
  return{aperture:.03,draw(t,u){for(const[p,a]of L)C.put(p,a[2],a[3]);const e=seg(t,173.5,175.3),r=mix(1.8,6.0,e);C.put(q,3.6,r);W.forEach(([p,a])=>{const inv=x=>{let l=0,h=1;for(let i=0;i<24;i++){const m=(l+h)/2;(K.sm(m)<x)?l=m:h=m;}return l;},hit=173.5+1.8*inv(Math.min(.999,(a[2]-.62-1.8)/4.2)),f=C.fall(t,hit,.45),k=seg(t,hit,hit+.6);C.put(p,a[1]+a[3]*k*.9,a[2]+.55*k,{tip:f,dir:Math.sign(a[3])*1.15});});
    const p=q.position;C.player(t,[p.x-.24,p.y+2.10,p.z-.30],undefined,{grip:.85,lean:.04+.12*e,rf:[.08,-.78,.62],rn:[0,-.62,-.78]});
    view([mix(-2.4,-1.5,u),mix(1.6,1.35,u),mix(6.6,6.2,u)],[mix(-.2,.0,u),mix(1.35,1.1,u),mix(0,.9,u)],44);film.f0=mix(6.6,4.7,e);}};}
