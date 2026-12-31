// لاس له تورتم راځي او یوه دانه غورځوي؛ نور ورته ګوري
import {chess} from '../sets/chess.js';
export default async function(c){const {K,view,film,start}=c,{seg,mix,V,wob,bump}=K,C=await chess(c),A=[await c.actor('fighter'),await c.actor('masked'),await c.actor('fighter2')],pos=[[2.15,2.9,.25],[4.95,2.7,-.2],[5.15,4.2,-.45]],pw=C.piece('pawn','white'),L=[['rook','black',0,1],['rook','black',7,1],['king','black',3.4,.2]].map(a=>[C.piece(a[0],a[1]),a]);
  return{aperture:.03,draw(t,u){for(const[p,a]of L)C.put(p,a[2],a[3]);const T0=5.05,f=C.fall(t,T0,.55);C.put(pw,3.3,4.7,{tip:f,dir:.5});const p=C.sq(3.3,4.7),rd=bump(t,4.55,5.05,5.3,6.4);
    // the finger comes down behind the pawn and pushes it
    C.player(t,[p.x-.25+.30*seg(t,4.95,5.25)-1.6*seg(t,5.5,6.9),mix(4.2,1.50,seg(t,3.6,4.9))+2.6*seg(t,5.6,7),p.z-1.05+.45*seg(t,4.95,5.25)-.6*seg(t,5.6,7)],undefined,{grip:.35,lean:.06*rd,rf:[.12,-.42,.9],rn:[0,-.9,-.42]});
    A.forEach((a,i)=>{const q=C.sq(pos[i][0],pos[i][1]);K.at(a,q.x,q.y,q.z,pos[i][2]);K.rest(a);const j=.10*pulse(t-T0-.45-.05*i);K.stance(a,t,{s:i*2,arms:['down','fold','down'][i],wide:.13});K.turn(a,'Spine1',-j);const d=seg(t,T0+.1+i*.12,T0+.7+i*.1),up=seg(t,6.0,6.8),side=[1,-1,-1][i];K.look(a,mix(-.02,.34,d)-.62*up,side*(.10+.55*d-.35*up),0,0,side*.1*d);K.blink(a,t,i+1);a.face('browUp',.5*d);});
    const e=K.sm(u);view([mix(1.5,.35,e),mix(2.3,1.45,e),mix(8.0,6.4,e)],[mix(.05,.05,e),mix(1.75,1.45,e),mix(0,.4,e)],mix(48,48,e));film.f0=mix(7.2,5.1,e);}};function pulse(x){return x<0?0:Math.exp(-x*5)*Math.sin(x*14);}}
