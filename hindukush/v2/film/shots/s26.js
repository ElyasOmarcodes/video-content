// غورځېدلې دانه پورته کېږي او د پخوانیو کارول شویو دانو څنګ ته اچول کېږي
import {chess} from '../sets/chess.js';
export default async function(c){const {K,view,film}=c,{seg,mix,V}=K,C=await chess(c,{side:[4.9,0,1.2]}),kg=C.piece('king','white'),L=[['pawn','white',5.6,3.2],['pawn','black',1,3.4],['rook','black',.6,1.2],['queen','black',3.6,.8]].map(a=>[C.piece(a[0],a[1]),a]),dead=[['pawn',8.9,5.6,.7],['pawn',9.7,4.4,2.2],['bishop',8.7,3.2,-.6],['knight',9.9,6.1,1.4],['pawn',9.2,6.8,-1.2],['rook',10.2,3.1,.2]].map(a=>[C.piece(a[0],'white'),a]);
  return{aperture:.03,draw(t,u){for(const[p,a]of L)C.put(p,a[2],a[3]);for(const[p,a]of dead){C.put(p,a[1],a[2],{tip:Math.PI/2,dir:a[3]});p.position.y=p.rad*.9;}
    const fl=C.fall(t,95.35,.6),g=seg(t,96.5,97.1),m=seg(t,97.25,98.5),dn=seg(t,98.45,98.95);C.put(kg,mix(3.5,8.3,m),mix(4.1,5.0,m),{tip:fl,dir:1.2});kg.position.y+=1.35*Math.sin(Math.PI*Math.min(1,m*.5+dn*.5))*1-.15*dn-.02;
    const p=kg.position,rest=seg(t,99.1,99.7);C.player(t,[p.x+.45-.2*rest,p.y+mix(3.6,.62,g)+1.1*rest,p.z-.75-.4*rest],undefined,{grip:mix(.3,.75,g)*(1-.4*rest),lean:.07,rf:[.1,-.72,.68],rn:[0,-.68,-.72]});
    const e=seg(t,97.1,98.9);view([mix(1.5,5.6,e),mix(1.9,2.7,e),mix(7.4,7.6,e)],[mix(.35,4.75,e),mix(1.45,.9,e),mix(.5,.9,e)],mix(46,46,e));film.f0=mix(6.9,6.8,e);}};}
