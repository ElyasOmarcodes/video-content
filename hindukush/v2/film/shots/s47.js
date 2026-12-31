// لاس ټولې دانې یوځای له تختې ړنګوي
import {chess} from '../sets/chess.js';
export default async function(c){const {K,view,film}=c,{seg,mix,V}=K,C=await chess(c),W=[[.9,4.2],[1.7,5.1],[2.5,4.0],[3.3,5.0],[4.1,4.1],[4.9,5.2],[5.7,4.2]].map((a,i)=>[C.piece(['pawn','pawn','knight','pawn','bishop','pawn','pawn'][i],'white'),a]),L=[['king','black',4.4,.6],['queen','black',2.6,.6]].map(a=>[C.piece(a[0],a[1]),a]);
  return{aperture:.03,shutter:.7,draw(t,u){for(const[p,a]of L)C.put(p,a[2],a[3]);const T0=176.55,T1=177.75,e=seg(t,T0,T1),hx=mix(-4.2,3.4,e),inv=x=>{let l=0,h=1;for(let i=0;i<24;i++){const m=(l+h)/2;(K.sm(m)<x)?l=m:h=m;}return l;};
    W.forEach(([p,a],i)=>{const x=C.sq(a[0],a[1]).x,hit=T0+(T1-T0)*inv(K.cl((x-.35+4.2)/7.6)),d=Math.max(0,t-hit),k=Math.min(d,1.0),s=1.5+.35*Math.sin(i*2.3);C.put(p,a[0]+s*(k-.42*k*k)*1.35,a[1]+.35*Math.sin(i*1.9)*k,{tip:C.fall(t,hit,.34),dir:1.35+.5*Math.sin(i*1.7),lift:Math.max(0,1.5*k-4.2*k*k)});p.rotateY(k*(1.2+Math.sin(i)));});
    C.player(t,[hx,C.BY+.52+.25*(1-seg(t,T0,T0+.3))+.6*seg(t,T1,T1+.6),1.15],undefined,{grip:.12,lean:.17,rf:[.35,-.12,.93],rn:[1,0,-.35]});
    view([mix(.9,.4,u),mix(2.7,2.3,u),mix(7.2,6.6,u)],[mix(-.4,.4,u),mix(.85,.85,u),mix(.4,.6,u)],45);film.f0=mix(6.3,5.8,u);}};}
