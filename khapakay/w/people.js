import {T,tex,model} from './core.js';
const std=(o)=>new T.MeshPhysicalMaterial(o);
// strands: light along the hair direction (Kajiya-Kay), direction comes in the vertex colour
export function hairMat(color,{gloss=1}={}){
  const m=new T.MeshStandardMaterial({color,roughness:.42,side:T.DoubleSide,vertexColors:false});
  m.onBeforeCompile=s=>{
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec3 color;varying vec3 vTn;varying float vR;varying float vL;').replace('#include <skinnormal_vertex>','vec3 hT=color*2.-1.;\n#include <skinnormal_vertex>\n#ifdef USE_SKINNING\n hT=vec4(skinMatrix*vec4(hT,0.)).xyz;\n#endif\n vTn=normalize(normalMatrix*hT);vR=uv.x;vL=uv.y;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vTn;varying float vR;varying float vL;').replace('#include <color_fragment>','#include <color_fragment>\n diffuseColor.rgb*=.55+.95*vR;')
     .replace('#include <lights_physical_pars_fragment>',C2);
  };m.defines={...m.defines,USE_UV:''};m.defines.GLOSS=gloss.toFixed(2);m.customProgramCacheKey=()=>'hair'+gloss;return m;
}
const C2=T.ShaderChunk.lights_physical_pars_fragment.replace('reflectedLight.directSpecular += irrS * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );',`
 vec3 tt=normalize(vTn+geometryNormal*(vR-.5)*.35);vec3 hh=normalize(directLight.direction+geometryViewDir);float th=dot(tt,hh),sT=sqrt(max(0.,1.-th*th));float th2=dot(normalize(tt-geometryNormal*.18),hh),sT2=sqrt(max(0.,1.-th2*th2));
 float wrapN=clamp(dot(geometryNormal,directLight.direction)*.6+.4,0.,1.);
 reflectedLight.directSpecular += GLOSS*directLight.color*wrapN*(pow(sT,90.)*.055*vec3(1.)+pow(sT2,22.)*.16*(material.diffuseColor*5.+.02));`);
export async function person(name,{hair=0x1a1512,over={}}={}){
  const g=(await model('ch/'+name+'.glb')).scene,U='ch/'+name+'_';
  const sk=async n=>std({map:await tex(U+n+'.jpg',{srgb:true}),normalMap:await tex(U+n+'_n.jpg'),roughness:.58,normalScale:new T.Vector2(1,1),specularIntensity:.75});
  const head=await sk('skin'),hand=await sk('hand');head.roughnessMap=await tex(U+'skin_r.jpg');head.roughness=1;for(const m of [head,hand])m.defines={...m.defines,SKIN:'',IBLD:.35};
  const eye=std({map:await tex('ch/eye.jpg',{srgb:true}),roughness:.5,specularIntensity:.3,envMapIntensity:.4});
  const cor=std({color:0,roughness:.04,specularIntensity:1,envMapIntensity:.6,transparent:true,blending:T.AdditiveBlending,depthWrite:false});
  const lash=std({map:await tex('mha/eyelashes/eyelashes02/eyelashes02.png',{srgb:true}),transparent:true,opacity:.5,depthWrite:false,side:2,roughness:.8,color:0x443830});
  const G2=hairMat(0x4a433d,{gloss:.5}),H=hairMat({civ2:0x8a8580}[name]||hair),B=hairMat(hair),D=hairMat(hair,{gloss:.25});
  const mats={head,hands:hand,eyes:eye,cornea:cor,lashes:lash,hair:H,brows:D,moustache:name==='general'?B:D,goatee:name==='general'?G2:D,...over},P={root:g,bones:{},mesh:{},mats};
  g.traverse(o=>{if(o.isBone)P.bones[o.name]=o;if(o.isSkinnedMesh){o.frustumCulled=false;o.castShadow=!/lashes|cornea|eyes/.test(o.name);o.receiveShadow=true;o.material=mats[o.name]||std({color:0x888888,roughness:.8,side:2});P.mesh[o.name]=o;}});
  P.face=(k,v)=>{for(const m of Object.values(P.mesh)){const i=m.morphTargetDictionary?.[k];if(i!==undefined)m.morphTargetInfluences[i]=v;}};
  P.rest={};for(const[k,b]of Object.entries(P.bones))P.rest[k]=b.position.clone();
  return P;
}
export const cloth=async(n,o={})=>std({map:await tex('ch/'+n+'.jpg',{srgb:true}),normalMap:await tex('ch/'+n+'_n.jpg'),roughness:.88,side:2,specularIntensity:.5,sheen:.35,sheenRoughness:.7,sheenColor:new T.Color(.5,.48,.42),...o});
const shoe=async(n,c)=>std({map:await tex(`mha/clothes/${n}/${n}_diffuse.png`,{srgb:true}),color:c,roughness:.5,side:2});
const extra=async k=>{const cor=await tex('ch/cordura_n.jpg',{rep:[3,3]}),kn=await tex('ch/knit_n.jpg',{rep:[7,7]}),m=(color,normalMap=cor,o={})=>std({color,normalMap,roughness:.9,side:2,...o});return{vest:m(0x3a3a28),pouch:m(0x45442f),waskat:m({civ1:0x2b2622,civ2:0x3d4438,fighter2:0x241f1c}[k]||0x2b2622,cor,{normalScale:new T.Vector2(.35,.35)}),topi:m(k==='civ2'?0xe6e2d6:0x2a2826,kn),pakol:k==='fighter'?m(0x6f5b45,await tex('ch/qaderi_pakol_n.jpg'),{sheen:1,sheenRoughness:.55,sheenColor:new T.Color(.3,.26,.2)}):m(0x888888)};};
export const WARDROBE={
  general:async()=>({uniform:await cloth('general_uniform'),badge:await cloth('general_badge',{roughness:.7}),shoes:await shoe('shoes03',0x1c1815)}),
  agent:async()=>({suit:await cloth('agent_suit',{roughness:.75}),shoes:await shoe('shoes03',0x1c1815)}),
  masked:async()=>{const kn=await tex('ch/knit_n.jpg',{rep:[7,7]}),cor=await tex('ch/cordura_n.jpg',{rep:[3,3]});return{hands:std({color:0x17181b,normalMap:kn,roughness:.8}),uniform:await cloth('masked_uniform'),mask:std({color:0x1b1c20,normalMap:kn,roughness:.95,side:2,sheen:.6,sheenRoughness:.6,sheenColor:new T.Color(.16,.17,.19)}),vest:std({color:0x23261d,normalMap:cor,roughness:.85,side:2}),pouch:std({color:0x2a2d22,normalMap:cor,roughness:.85,side:2}),cap:std({color:0x2c2f24,normalMap:cor,roughness:.95,side:2}),shoes:await shoe('shoes03',0x1c1815)};},
  soldier2:async()=>({uniform:await cloth('soldier_uniform'),cap:std({color:0x5d5238,roughness:.95,side:2}),shoes:await shoe('shoes03',0x1c1815)}),
  soldier:async()=>({uniform:await cloth('soldier_uniform'),cap:std({color:0x5d5238,roughness:.95,side:2}),shoes:await shoe('shoes03',0x1c1815)}),
  ...Object.fromEntries(['fighter','fighter2','civ1','civ2','civ3'].map(k=>[k,async()=>({...(await extra(k)),kameez:await cloth(k+'_kameez',{roughness:.92}),shoes:await shoe('shoes01',0x8a6a50)})])),
  qaderi:async()=>({parka:await cloth('qaderi_parka',{roughness:.8}),pakol:await cloth('qaderi_pakol',{roughness:1,sheen:1,sheenRoughness:.55,sheenColor:new T.Color(.5,.46,.38)}),shoes:await shoe('shoes01',0x9a8270)}),
};

const V=(a)=>new T.Vector3(...a),QQ=()=>new T.Quaternion();
export function aim(P,bone,child,dir,up=null){ // turn `bone` so that the bone->child line points along world dir
  const b=P.bones[bone],c=P.bones[child];b.updateWorldMatrix(true,true);const a=b.getWorldPosition(new T.Vector3()),d=c.getWorldPosition(new T.Vector3()).sub(a).normalize(),q=QQ().setFromUnitVectors(d,dir.clone().normalize()),w=q.multiply(b.getWorldQuaternion(QQ())),p=b.parent.getWorldQuaternion(QQ()).invert();b.quaternion.copy(p.multiply(w));b.updateWorldMatrix(false,true);}
export function reach(P,S,target,pole,arm=true){const n=arm?['Arm','ForeArm','Hand']:['UpLeg','Leg','Foot'],[A,B,C]=n.map(x=>P.bones[S+x]);A.quaternion.identity();B.quaternion.identity();A.updateWorldMatrix(true,true);
  const pa=A.getWorldPosition(new T.Vector3()),pb=B.getWorldPosition(new T.Vector3()),pc=C.getWorldPosition(new T.Vector3()),l1=pa.distanceTo(pb),l2=pb.distanceTo(pc),d=target.clone().sub(pa),L=Math.min(d.length(),(l1+l2)*.999);d.normalize();const x=(L*L+l1*l1-l2*l2)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x)),k=pole.clone().sub(pa);k.addScaledVector(d,-k.dot(d)).normalize();const e=pa.clone().addScaledVector(d,x).addScaledVector(k,h);
  aim(P,S+n[0],S+n[1],e.clone().sub(pa));aim(P,S+n[1],S+n[2],pa.clone().addScaledVector(d,L).sub(e));}
export function twist(P,bone,child,ang){const b=P.bones[bone],ax=P.bones[child].position.clone().normalize();b.quaternion.multiply(QQ().setFromAxisAngle(ax,ang));b.updateWorldMatrix(false,true);}
export function curl(P,S,c,thumb=c*.5,spread=0){if(P.flex){for(const f of['Index','Middle','Ring','Pinky','Thumb'])for(let j=1;j<4;j++)P.bones[S+'Hand'+f+j].quaternion.setFromAxisAngle(P.flex[S+f],f==='Thumb'?thumb*.55:c*(j===1?.8:1.1));return;}const k=S==='Left'?1:-1;['Index','Middle','Ring','Pinky'].forEach((f,i)=>{for(let j=1;j<4;j++){const b=P.bones[S+'Hand'+f+j];b.quaternion.setFromEuler(new T.Euler(0,j===1?k*spread*(1.5-i)*.5:0,-k*c*(j===1?.8:1.1)*(1+i*.06)));}});for(let j=1;j<4;j++){const b=P.bones[S+'HandThumb'+j];b.quaternion.setFromEuler(new T.Euler(thumb*.3,k*-thumb*.5,-k*thumb*.4));}}
export function stand(P,{sway=0}={}){const g=P.root;for(const[S,k]of[['Left',1],['Right',-1]]){aim(P,S+'Arm',S+'ForeArm',V([k*.24,-1,.02]).applyQuaternion(g.quaternion));aim(P,S+'ForeArm',S+'Hand',V([k*.08,-1,.22]).applyQuaternion(g.quaternion));twist(P,S+'ForeArm',S+'Hand',k*.9);curl(P,S,.35,.3);aim(P,S+'UpLeg',S+'Leg',V([k*.06,-1,.02]).applyQuaternion(g.quaternion));aim(P,S+'Leg',S+'Foot',V([k*.02,-1,-.04]).applyQuaternion(g.quaternion));}}
