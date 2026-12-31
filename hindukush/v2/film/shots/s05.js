// یوازې سړی د کوڅې په تیاره کې لرې کېږي؛ د کوڅې ډېوه مړه کېږي
import {street} from '../sets/street.js';
export default async function(c){const {K,view,film}=c,{seg,mix,V}=K,O=await street(c),A=await c.actor('civ1'),v=.95;
  return{aperture:.018,draw(t,u){const on=t<16.3?1+.04*Math.sin(t*37):t<16.95?mix(1,.12,seg(t,16.3,16.42))+.5*K.bump(t,16.46,16.58,16.72,16.95):mix(.12,0,seg(t,16.95,17.05));O.setLamp(on);K.at(A,-.55,0,-.2-v*(t-13.75),Math.PI);K.rest(A);K.walk(A,t,{v,stride:.58});K.look(A,.10,.75*K.bump(t,15.0,15.4,15.9,16.3));
    const e=K.sm(u);view([mix(.75,.25,e),mix(1.65,1.5,e),mix(3.8,1.4,e)],[mix(-.5,-.55,e),mix(1.7,1.6,e),-4],mix(48,48,e));film.f0=mix(4.6,4.7,e);}};}
