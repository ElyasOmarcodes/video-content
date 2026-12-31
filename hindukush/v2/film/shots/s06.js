// د لمر لوېدو په وخت لیکه؛ یو کس شا اړوي او یوازې ځي
import {yard} from '../sets/yard.js';
export default async function(c){const {K,view,film}=c,{seg,mix,V}=K,Y=await yard(c,{tod:'dusk',wall:false,wire:false,to:[0,.9,-1]}),N=['fighter','civ3','masked','fighter2'],A=[];for(const n of N)A.push(await c.actor(n));
  return{aperture:.02,draw(t,u){A.forEach((a,i)=>{const last=i===3,x=-2.1+i*1.02,g=t-19.75,go=last&&g>0,tr=last?seg(t,19.2,19.9):0;K.at(a,x+(go?.18*g:0),0,-1-.28*(i%2)-(go?.85*g:0),.10+tr*(Math.PI-.3));K.rest(a);if(go)K.walk(a,t,{v:.85,stride:.52});else K.stance(a,t,{s:i*1.9,arms:['down','fold','down','down'][i]});const lk=seg(t,17.6+i*.45,18.2+i*.45);K.look(a,.05+.10*(1-lk),mix(-.35,.12,lk)*(1-tr),0,0,.05);K.blink(a,t,i);a.face('browDown',.4);});
    const e=K.sm(u);view([mix(-2.7,1.5,e),mix(1.55,1.5,e),mix(2.0,2.9,e)],[mix(-1.55,.95,e),mix(1.32,1.25,e),mix(-1,-1.6,e)],mix(40,44,e));film.f0=mix(3.1,4.4,e);}};}
