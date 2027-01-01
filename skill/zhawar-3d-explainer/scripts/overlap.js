// Does one body run into another? Looks at the real triangles (bent by bones too), not at boxes. Runs in the page.
// overlap({THREE, scene, setTime(t), times:[...], things:[{name, node, parts?:/regex/, from, to, depth:.03, share:.05}], against?:[nodes]})
//   things  = every person, animal, house, tool, vehicle... ; against = ground, walls, other things (default: everything solid and visible)
//   depth   = how far in metres a point may be inside (a foot pressed into earth); share = how much of one part (shoes, shirt, ...) may be
// -> [{t, name, part, into, percent, depth}] ; empty = clean.  How: from each point of the body a ray goes up; if the first surface of the other thing above it faces UP, the point lies under that surface = in the ground or in the other thing. A ceiling or a tunnel roof faces down and is no alarm.
// A thin sheet whose normals point up (awning, tent) gives a false alarm: put it in ignore:[nodes].
export function overlap({THREE:T,scene,setTime,times,things,against=null,ignore=[],points=400}){
  const out=[],V=()=>new T.Vector3(),vis=n=>{for(let p=n;p;p=p.parent)if(!p.visible)return false;return true;};
  const mats=o=>[].concat(o.material||[]),solid=o=>o.isMesh&&!o.isInstancedMesh&&vis(o)&&mats(o).length&&!mats(o).some(m=>m.transparent||m.opacity<.9||m.alphaTest>0);
  const D=new T.Vector3(.0131,1,.0071).normalize();
  for(const t of times){setTime(t);scene.updateMatrixWorld(true);const L=things.filter(a=>vis(a.node)&&t>=(a.from??-1e9)&&t<=(a.to??1e9)),pts=new Map();
    for(const a of L){const P=[];a.node.traverse(m=>{if(!m.isMesh||!vis(m)||a.parts&&!a.parts.test(m.name))return;const n=m.geometry.attributes.position.count;P.push([m,n]);});const Q=[],W=[],B=new T.Box3();for(const[m,n]of P){const k=Math.max(1,Math.round(n/points));for(let i=0;i<n;i+=k){const v=V();m.getVertexPosition(i,v).applyMatrix4(m.matrixWorld);Q.push(v);W.push(m.name||'body');B.expandByPoint(v);}}pts.set(a,[Q,B,W]);}
    const no=new Set();ignore.forEach(r=>r.traverse(o=>no.add(o)));const S=[];(against||[scene]).forEach(r=>r.traverse(o=>{if(solid(o)&&!no.has(o))S.push(o);}));
    for(const a of L){const mine=new Set();a.node.traverse(m=>mine.add(m));const[Q,B,part]=pts.get(a);if(!Q.length)continue;
      const hit=new Map();                                                       // other body -> per point list of distances
      for(const o of S){if(mine.has(o))continue;const own=things.find(x=>{let y=false;x.node.traverse(m=>{if(m===o)y=true;});return y;}),key=(own?own.name:(o.name||'ground or wall'))+'#'+o.id,back=mats(o)[0].side===T.BackSide?-1:1,N=o.geometry.attributes.normal,nm=new T.Matrix3().getNormalMatrix(o.matrixWorld),nv=V();
        const g=o.geometry,p=g.attributes.position,ix=g.index,n=(ix?ix.count:p.count)/3,W=new Float32Array(p.count*3),v=V();for(let i=0;i<p.count;i++){o.getVertexPosition(i,v).applyMatrix4(o.matrixWorld);v.toArray(W,i*3);}
        const q=i=>ix?ix.getX(i):i,A=V(),E=V(),F=V(),C=V(),s=V(),r=V();
        for(let f=0;f<n;f++){const i=q(3*f)*3,j=q(3*f+1)*3,k=q(3*f+2)*3,x0=Math.min(W[i],W[j],W[k]),x1=Math.max(W[i],W[j],W[k]),z0=Math.min(W[i+2],W[j+2],W[k+2]),z1=Math.max(W[i+2],W[j+2],W[k+2]);
          if(x0>B.max.x+.1||x1<B.min.x-.1||z0>B.max.z+.1||z1<B.min.z-.1||Math.max(W[i+1],W[j+1],W[k+1])<B.min.y)continue;
          A.fromArray(W,i);E.fromArray(W,j).sub(A);F.fromArray(W,k).sub(A);C.crossVectors(D,F);const det=E.dot(C);if(Math.abs(det)<1e-12)continue;
          for(let u=0;u<Q.length;u++){const pt=Q[u];s.subVectors(pt,A);const b=s.dot(C)/det;if(b<0||b>1)continue;r.crossVectors(s,E);const c=D.dot(r)/det;if(c<0||b+c>1)continue;const d=F.dot(r)/det;if(d>1e-5){let h=hit.get(key);if(!h)hit.set(key,h=[]);if(!h[u]||d<h[u][0]){const up=(N?nv.fromBufferAttribute(N,i/3).applyMatrix3(nm):nv.crossVectors(E,F)).y*back;h[u]=[d,up>0];}}}}}
      for(const[key,h]of hit){const C={},N={};part.forEach(n=>N[n]=(N[n]||0)+1);h.forEach(([d,up],u)=>{if(up&&d>(a.depth??.03)){const c=C[part[u]]??=[0,0];c[0]++;c[1]=Math.max(c[1],d);}});
        for(const[n,[c,deep]]of Object.entries(C)){const pc=c/N[n];if(pc>(a.share??.05))out.push({t:+t.toFixed(2),name:a.name,part:n,into:key.split('#')[0],percent:Math.round(pc*100),depth:+deep.toFixed(2)});}}}}   // each part by itself: hair has so many points that buried shoes would not count
  return out;}
