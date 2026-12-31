// د نقشې مېز: د سیمې رښتینې لوړې ژورې د جګړې د خونې پر مېز
import {terrain} from './terrain.js';
const my=l=>Math.asinh(Math.tan(l*Math.PI/180)),L0=60,L1=78.5,A0=23.2,A1=39;
export async function warmap(c,o={}){const {scene:s,rig,T,K,env,film}=c,{V,pbr,tbox,box,cyl,group,mesh,std,PI}=K;await env('hdr/brown_photostudio_02',.12);s.userData.clear=0x030405;
  const M={W:10,D:10*(my(A1)-my(A0))/((L1-L0)*PI/180)};M.land=await terrain(c,'region',760,M.W,M.D,.62,{glow:.9});s.add(M.land);const wood=await pbr('wood_table_worn',{color:0x6a4a36});
  for(const[x,z,w,d]of[[0,M.D/2+.25,M.W+1,.5],[0,-M.D/2-.25,M.W+1,.5],[M.W/2+.25,0,.5,M.D],[-M.W/2-.25,0,.5,M.D]])tbox(s,wood,x,.02,z,w,.5,d,2.4);box(s,std({color:0x050608,roughness:1}),0,-3,0,60,.1,60);
  M.p=(lon,lat,up=0)=>{const u=(lon-L0)/(L1-L0),v=(my(A1)-my(lat))/(my(A1)-my(A0));return V((u-.5)*M.W,M.land.at(u,v)+up,(v-.5)*M.D);};
  M.city={psh:[71.52,34.01],kbl:[69.17,34.53],isb:[73.05,33.7],qta:[66.99,30.18],khi:[67,24.86],lhe:[74.35,31.55],jal:[70.45,34.43],kho:[69.92,33.34],kdh:[65.7,31.6],ban:[70.6,32.98],mul:[71.5,30.2]};
  // brass-headed pin with a red ball
  M.pin=(col=0xc2141e,h=.62,r=.085)=>{const g=group(s);const n=cyl(g,std({color:0xd9dce0,metalness:1,roughness:.25}),0,h/2,0,.012,h,.004);const b=mesh(g,new T.SphereGeometry(r,32,24),new T.MeshPhysicalMaterial({color:col,roughness:.18,clearcoat:1,clearcoatRoughness:.05}),0,h,0);g.ball=b;return g;};
  // paper label standing on the map
  M.tag=(txt,w=1.1,col='#f2ead6')=>{const t=K.canvas(700,220,(x,W,H)=>{x.fillStyle=col;x.fillRect(0,0,W,H);x.strokeStyle='#8a2a22';x.lineWidth=10;x.strokeRect(10,10,W-20,H-20);x.fillStyle='#1d1a16';x.direction='rtl';x.textAlign='center';x.font='110px QudsBlack';x.fillText(txt,W/2,H*.68);}),o=box(s,[0,0,0,0,1,0].map(k=>std(k?{map:t,roughness:.9}:{color:0xd8cdb4,roughness:.9})),0,0,0,w,w*220/700,.015);return o;};
  // red thread between two pins, drawn up to k
  M.thread=(a,b,k,lift=.35)=>{const q=[];const n=24;for(let i=0;i<=n;i++){const u=i/n*k,p=a.clone().lerp(b,u);p.y+=lift*4*u*(1-u);q.push(p);}return new T.TubeGeometry(new T.CatmullRomCurve3(q),n*2,.014,8);};
  M.key=rig.key({pos:[-5.5,6.5,-4.5],to:[.6,0,-.6],color:0xffd9a6,power:560,r:.5,spot:.62,pen:.8,near:2,far:22,map:2048,bias:-.0006,nb:.012});M.cool=rig.key({pos:[6,4.5,4],to:[0,0,0],color:0x86aaff,power:120,r:.8,spot:.7,pen:1,near:2,far:22,map:1024,bias:-.0006,nb:.012});rig.sky({color:0x9fb8dc,power:.35,size:7,map:1024,to:[0,0,0],ground:0x2a2a30});
  film.look={...film.look,exposure:1.15,bloom:.45,threshold:.95,sat:1.03,contrast:1.12,vig:.6,grain:.02,lift:[.003,.006,.012]};return M;}
