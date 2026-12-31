// رحمت الله قادري د تحقیق په خونه کې؛ شاته پر دېوال زړه شوې لوګو
export default async function({scene:s,rig,T,K,env,actor,view,film,start}){const len=7.05,CUT=2.45;
  const {V,pbr,plane,tbox,box,cyl,group,mesh,prop,logo,wear,std,seg,mix,wob,bump,PI,pul,canvas}=K;
  await env('hdr/brown_photostudio_02',.10);s.userData.clear=0x05070a;
  const wall=await pbr('worn_plaster_wall',{color:0xc3c6c0,normalScale:new T.Vector2(1.4,1.4)}),flo=await pbr('concrete_floor_worn_001',{color:0xb8b2a8}),steel=await pbr('green_metal_rust',{metalness:.35,color:0xc8cfd8}),dark=std({color:0x2a2d30,roughness:.45,metalness:.8});
  const F=plane(s,flo,6,7,1.6);F.rotation.x=-PI/2;F.position.z=.6;const B=plane(s,wall,5.2,3.6,2.3,{off:[.31,.12]});B.position.set(0,1.8,-1.9);
  tbox(s,wall,-2.35,1.8,.6,.2,3.6,6,2.3);for(const[y,h,z,d]of[[1.15,2.3,.6,6],[3.55,.3,.6,6],[2.85,1.1,-1.75,2.3],[2.85,1.1,2.55,2.7]])tbox(s,wall,2.35,y,z,.2,h,d,2.3);tbox(s,wall,0,3.7,.6,5.2,.2,6,2.3);
  for(let i=0;i<8;i++)cyl(s,dark,2.33,2.85,-.45+i*.23,.017,1.15);box(s,dark,2.33,2.85,.3,.02,.03,1.9);
  const lw=group(s,.10,2.12,-1.9);wear(lw,2.9,1.7);const L=logo(lw,{w:1.62,depth:.05});L.position.z=.004;
  // table, chairs, lamp, camera
  const TB=group(s,0,0,0);tbox(TB,steel,0,.735,0,1.35,.035,.72,1.1);for(const x of[-.62,.62])for(const z of[-.31,.31])box(TB,dark,x,.36,z,.04,.72,.04);box(TB,dark,0,.69,.33,1.27,.05,.025);box(TB,dark,0,.69,-.33,1.27,.05,.025);
  await prop(s,'SchoolChair_01',0,0,-.72,0);const lamp=await prop(null,'hanging_industrial_lamp'),LG=group(s,.0,3.55,.10);LG.add(lamp);const cctv=await prop(s,'security_camera_02',-1.75,2.95,-1.86,.5);
  const cone=mesh(LG,new T.ConeGeometry(1.15,1.6,48,1,true),new T.ShaderMaterial({transparent:true,depthWrite:false,side:2,blending:T.AdditiveBlending,vertexShader:'varying float h;varying vec3 n;varying vec3 v;void main(){h=uv.y;n=normalMatrix*normal;vec4 p=modelViewMatrix*vec4(position,1.);v=-p.xyz;gl_Position=projectionMatrix*p;}',fragmentShader:'varying float h;varying vec3 n;varying vec3 v;void main(){float f=abs(dot(normalize(n),normalize(v)));gl_FragColor=vec4(vec3(1.,.72,.42)*.05*pow(h,1.6)*f*f,1.);}'}),0,-2.12,0);cone.castShadow=cone.receiveShadow=false;
  // folder with a photo sheet, handcuffs
  const paper=std({color:0xe9e2d0,roughness:.9}),card=std({color:0xa98350,roughness:.85}),FD=group(s,.30,.756,.16,.25);box(FD,card,0,.002,0,.25,.004,.33);const sh=box(FD,std({map:canvas(360,480,(x,w,h)=>{x.fillStyle='#ece5d3';x.fillRect(0,0,w,h);x.fillStyle='#22262b';x.fillRect(30,34,110,130);x.fillStyle='#59616a';x.beginPath();x.arc(85,86,26,0,7);x.fill();x.beginPath();x.ellipse(85,160,44,44,0,PI,0);x.fill();x.fillStyle='#7c776b';for(let i=0;i<13;i++)x.fillRect(i<4?160:30,i<4?48+i*30:200+(i-4)*28,(i<4?170:300)*(.7+.3*((i*7)%5)/5),9);x.strokeStyle='#a01c22';x.lineWidth=6;x.strokeRect(210,410,110,44);}),roughness:.9}),.004,.0055,.0,.21,.002,.29);
  const cuffM=std({color:0xc9ced2,roughness:.28,metalness:1}),cuffs=['Left','Right'].map(()=>{const g=group(s);for(const o of[-.006,.006]){const r=mesh(g,new T.TorusGeometry(.035,.005,10,36),cuffM);r.position.z=o;}return g;}),links=[...Array(5)].map(()=>mesh(s,new T.TorusGeometry(.010,.0025,8,18),cuffM));
  // bars between the camera and the room
  const BR=group(s,0,0,2.35);for(let i=-6;i<=6;i++)cyl(BR,dark,i*.27+.02,1.8,0,.014,3.6);for(const y of[.55,2.75])box(BR,dark,0,y,0,3,.05,.02);
  const Q=await actor('qaderi'),A=await actor('masked');
  // light: warm lamp over the table, cold moon through the barred window
  const key=rig.key({pos:[0,2.3,.10],to:[0,.7,.10],color:0xffcf96,power:17,r:.09,spot:1.12,pen:.75,near:.15,far:6,map:1024,bias:-.0008,nb:.01});
  rig.key({pos:[6.0,4.05,3.72],to:[-.1,2.1,-1.9],color:0xa9c9ff,power:620,r:.07,spot:.36,pen:.3,near:2,far:14,map:2048,bias:-.0004,nb:.01});
  rig.key({pos:[-1.5,1.9,1.5],to:[0,1.2,-.6],color:0xb7c8e4,power:15,r:.35,spot:.55,pen:1,near:.3,far:7,map:512});
  rig.sky({color:0x8fa6c4,ground:0x7a5c3c,power:.45,size:4,map:512,to:[0,1,0]});rig.g.intensity=1.3;
  film.clamp=2.6;film.look={...film.look,exposure:1.12,bloom:.5,threshold:1.0,sat:.98,contrast:1.10,tint:[1.02,1,.98],lift:[.004,.008,.014],vig:.55,grain:.022};
  const wr=new T.Vector3(),w2=new T.Vector3();
  return{get aperture(){return film.ap??.01;},focus:()=>film.f0,draw(T0){let t=T0-start;t=t<CUT?t*1.18:t+.85;
    LG.rotation.z=.055*Math.sin(t*1.9)*Math.exp(-t*.10);LG.rotation.x=.03*Math.sin(t*1.5+1);LG.updateMatrixWorld(true);key.p.copy(LG.localToWorld(V(0,-1.27,0)));key.t.copy(LG.localToWorld(V(0,-3,0)));
    // Qaderi: head low, looks up when the sheet lands, denies, looks down again
    K.at(Q,0,0,-.66);K.sit(Q,{seat:.45,lean:.10+.012*Math.sin(t*1.8),feet:.36});const up=bump(t,1.9,2.6,6.2,7.2),no=bump(t,3.6,3.9,5.2,5.6)*Math.sin((t-3.6)*5.2);
    K.look(Q,mix(.30,-.10,up)+.02*wob(t),mix(0,.42,up)+.17*no,.03*wob(t,2),mix(.04,-.04,up),mix(0,.16,up)-.12*no);K.blink(Q,t,2);Q.face('browSad',.5*up+.2);Q.face('browUp',.35*up);Q.face('open',.22*bump(t,3.6,3.8,5.0,5.4)*(.5+.5*Math.sin(t*13)));
    const f=.006*wob(t*2.2);K.hand(Q,'Left',V(.105+f,.80,-.24),{pole:V(.8,.75,-.5),grip:.55+.1*wob(t),roll:.5});K.hand(Q,'Right',V(-.105+f,.80,-.22),{pole:V(-.8,.75,-.5),grip:.5+.1*wob(t,3),roll:.5});
    K.palm(Q,'Left',V(-.75,-.12,.62),V(-.1,-1,0));K.palm(Q,'Right',V(.75,-.05,.62),V(.1,-1,0));
    ['Left','Right'].forEach((S,i)=>{Q.bones[S+'Hand'].getWorldPosition(wr);Q.bones[S+'ForeArm'].getWorldPosition(w2);cuffs[i].position.copy(wr).lerp(w2,-.10);cuffs[i].lookAt(w2);});links.forEach((l,i)=>{const k=(i+1)/6;l.position.lerpVectors(cuffs[0].position,cuffs[1].position,k);l.position.y-=.028*Math.sin(PI*k)+.012;l.rotation.set(i%2?PI/2:0,.4,.2);});
    // interrogator: steps in, puts the sheet down, leans over the table, taps the paper
    const e=seg(t,-.4,1.2),ln=seg(t,.9,1.9);K.at(A,mix(1.40,.84,e),0,mix(.55,.02,e),-PI/2-mix(.8,.22,e));K.rest(A);A.bones.Hips.position.y-=.03*ln;A.root.updateMatrixWorld(true);const st=(1-e)*Math.sin(t*6);
    for(const[S,k]of[['Left',1],['Right',-1]])K.legTo(A,S,K.W(A,k*.13,.085+.05*Math.max(0,k*st),k*.12*st+(k>0?.10:-.12)*ln));
    K.turn(A,'Spine',.20*ln+.03);K.turn(A,'Spine1',.22*ln);K.turn(A,'Spine2',.14*ln);K.look(A,-.18*ln+.05,.12-.06*no);K.face?.(A);
    const tap=t>3?.018*Math.max(0,Math.sin((t-3)*8))*bump(t,3,3.1,4.4,4.6):0,sl=seg(t,.9,1.9),px=mix(.52,.22,sl),pz=mix(.18,.12,sl);FD.position.set(px,.756+.10*(1-sl),pz);
    K.hand(A,'Right',V(px+.17,.782+.10*(1-sl)+tap,pz-.03),{pole:V(1.2,1.1,-1.4),grip:.18,roll:.2});K.hand(A,'Left',V(mix(.90,.52,ln),mix(.98,.782,ln),mix(.5,.26,ln)),{pole:V(1.3,1.0,1.4),grip:.12,roll:.2});K.palm(A,'Right',V(-1,-.12-tap*6,.12),V(0,-1,0));K.palm(A,'Left',V(-.8,-.10,-.5),V(0,-1,0),ln);K.blink(A,t,5);
    // wide through the bars, then close on the face with the logo behind it
    if(T0-start<CUT){const c=K.sm(t/3.7),z=mix(3.45,2.05,c);view([mix(-.30,-.12,c),mix(1.52,1.46,c),z],[mix(.12,.20,c),mix(1.54,1.56,c),-.8],mix(44,49,c));film.f0=z+.55;film.ap=.007;}
    else{const c=(t-3.3)/4.6;view([mix(-.10,.06,c),mix(1.03,1.06,c),mix(1.12,.96,c)],[mix(.03,.04,c),mix(1.49,1.47,c),-.62],53);film.f0=mix(1.70,1.54,c);film.ap=.005;}}};
}
