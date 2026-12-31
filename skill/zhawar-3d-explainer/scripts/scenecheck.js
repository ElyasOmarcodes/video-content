// Scene check for any three.js film. Runs in the page or in node; needs no picture.
// checkScene({THREE, scene, length, setTime(t)->camera, ground(x,z)->height | null,
//   objects:[{name, node, stands:true, touches:['name'], from, to}],   stands = must rest on the ground; from/to = only checked in this time
//   points:[{t, name, hold:1.5}] })                                     the voice says "here" at t and means this object
// -> list of problems, empty when all is well
export function checkScene({THREE:T,scene,length,setTime,ground=null,objects=[],points=[],step=.1,minArea=.03}){
  const out=[],box=n=>new T.Box3().setFromObject(n,true),by=Object.fromEntries(objects.map(o=>[o.name,o])),V=(x,y,z)=>new T.Vector3(x,y,z);
  const at=t=>{const c=setTime(t);scene.updateMatrixWorld(true);c.updateMatrixWorld(true);return c;};
  const seen=n=>{for(let p=n;p;p=p.parent)if(!p.visible)return false;return true;};
  const solid=o=>{const m=[].concat(o.material||[])[0];return o.isMesh&&seen(o)&&m&&!(m.transparent&&m.opacity<.5);};
  const once=new Set(),say=(k,s)=>{if(!once.has(k)){once.add(k);out.push(s);}};
  // the camera stays above the ground
  if(ground)for(let t=0;t<=length;t+=step){const p=at(t).getWorldPosition(V());if(p.y<ground(p.x,p.z)+.05)say('cam'+Math.floor(t),`camera under the ground at ${t.toFixed(1)} s`);}
  // things rest on the ground and do not run through each other
  for(const t of [0,.25,.5,.75,.999].map(k=>k*length)){at(t);const L=objects.filter(o=>seen(o.node)&&t>=(o.from??0)&&t<=(o.to??1e9)).map(o=>[o,box(o.node)]);
    if(ground)for(const[o,b]of L)if(o.stands){const s=b.getSize(V()),tol=Math.max(.02,.01*s.y);let hi=-1e9,lo=1e9;for(let i=0;i<=4;i++)for(let j=0;j<=4;j++){const y=ground(b.min.x+s.x*i/4,b.min.z+s.z*j/4);hi=Math.max(hi,y);lo=Math.min(lo,y);}
      if(b.min.y>lo+tol)say('f'+o.name,`${o.name} floats: ${(b.min.y-lo).toFixed(2)} above the lowest ground below it`);if(hi>b.min.y+.6*s.y)say('b'+o.name,`${o.name} is buried`);}
    for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const[a,A]=L[i],[b,B]=L[j];if(a.touches?.includes(b.name)||b.touches?.includes(a.name))continue;const I=A.clone().intersect(B);if(!I.isEmpty()){const s=I.getSize(V()),m=Math.min(...A.getSize(V()).toArray(),...B.getSize(V()).toArray());if(Math.min(s.x,s.y,s.z)>.03*m)say(a.name+b.name,`${a.name} and ${b.name} may run into each other (boxes overlap): look`);}}}
  // when the voice points, the picture points
  const ray=new T.Raycaster();
  for(const{t,name,hold=1.5}of points){const o=by[name],n=o?.node;if(!n){out.push(`"${name}" at ${t} s is not in the list of objects`);continue;}
    const cam=at(t),w=`${name} at ${t} s`;if(!seen(n)){out.push(w+' is not visible');continue;}
    const eye=cam.getWorldPosition(V()),P=[];n.traverse(m=>{if(!m.isMesh||!seen(m))return;const p=m.geometry.attributes.position,k=Math.max(1,Math.floor(p.count/150));for(let i=0;i<p.count;i+=k)P.push(m.localToWorld(V().fromBufferAttribute(p,i)));});
    const Q=P.filter(p=>p.clone().applyMatrix4(cam.matrixWorldInverse).z<0).map(p=>p.clone().project(cam));if(!Q.length){out.push(w+' is behind the camera');continue;}
    const xs=Q.map(q=>q.x),ys=Q.map(q=>q.y),c=(a)=>Math.max(-1,Math.min(1,a)),x0=c(Math.min(...xs)),x1=c(Math.max(...xs)),y0=c(Math.min(...ys)),y1=c(Math.max(...ys)),area=(x1-x0)*(y1-y0)/4;
    if(area<=0){out.push(w+' is outside the frame');continue;}if(Math.abs(x0+x1)/2>.34||Math.abs(y0+y1)/2>.4)out.push(w+` is not in the middle (${((x0+x1)/2).toFixed(2)}, ${((y0+y1)/2).toFixed(2)})`);if(area<minArea)out.push(w+` is too small: ${(area*100).toFixed(1)}% of the frame`);
    const mine=new Set();n.traverse(m=>mine.add(m));const rest=[];scene.traverse(m=>{if(!mine.has(m)&&solid(m))rest.push(m);});let hid=0;for(const p of P){const d=p.clone().sub(eye),l=d.length();ray.set(eye,d.normalize());ray.near=cam.near;ray.far=l*.995;if(ray.intersectObjects(rest,false).length)hid++;}
    if(hid/P.length>.5)out.push(w+` is covered by other things: ${Math.round(100*hid/P.length)}%`);
    const m=box(n).getCenter(V()),a=m.clone().project(cam),cam2=at(Math.min(length,t+hold)),b=m.project(cam2);if(Math.hypot(a.x-b.x,a.y-b.y)>.35)out.push(w+` : the camera does not stay calm for ${hold} s`);}
  return out;
}
