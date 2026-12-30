// parts that are modelled in code: moustache, collar with red tabs, shoulder boards
import * as T from './lib/three.js'
export function dress(g,o={}){
const B={};g.updateWorldMatrix(true,true);g.traverse(b=>{if(b.isBone)B[b.name]=b})
const V=(...a)=>new T.Vector3(...a),M=(c,r=.75)=>new T.MeshStandardMaterial({color:c,roughness:r,side:T.DoubleSide})
const add=(bone,m)=>{m.castShadow=m.receiveShadow=true;g.add(m);m.updateMatrixWorld(true);bone.attach(m);return m}
// moustache: hair locks swept outwards and down
const hair=M(0x14100e,.6);let k=1,rnd=()=>(k=k*16807%2147483647)/2147483647
const pos=[],idx=[];
function lock(a,b,c,r){const cv=new T.QuadraticBezierCurve3(a,b,c),tg=new T.TubeGeometry(cv,8,1,6,false),p=tg.attributes.position,base=pos.length/3
for(let i=0;i<p.count;i++){const s=Math.floor(i/7)/8,q=cv.getPoint(s),w=r*(.35+1.1*Math.sin(Math.PI*Math.min(1,.18+s*.82)))
pos.push(q.x+(p.getX(i)-q.x)*w,q.y+(p.getY(i)-q.y)*w,q.z+(p.getZ(i)-q.z)*w)}
for(let i=0;i<tg.index.count;i++)idx.push(base+tg.index.getX(i))}
for(let s of[-1,1])for(let i=0;i<46;i++){const u=i/45,v=rnd(),x0=s*(.001+.022*u),z0=.1185-.022*u*u-.004*v
lock(V(x0,1.572-.004*u-.006*v,z0),V(s*(.012+.026*u),1.566-.007*v-.003*u,z0-.003+.006*(1-v)),V(s*(.024+.023*u+.004*v),1.551-.015*u-.010*v+.006*(1-u),z0-.012-.012*u),.0033+.0016*rnd())}
const mg=new T.BufferGeometry();mg.setAttribute('position',new T.Float32BufferAttribute(pos,3));mg.setIndex(idx);mg.computeVertexNormals();add(B.Head,new T.Mesh(mg,hair))
// collar
const cloth=M(o.collar??0x8f8558,.9),red=M(0xb01f26,.65),gold=M(0xe2b43c,.45)
function patch(f,nu,nv,m){const p=[],id=[];for(let i=0;i<=nu;i++)for(let j=0;j<=nv;j++)p.push(...f(i/nu,j/nv).toArray())
for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){const a=i*(nv+1)+j;id.push(a,a+1,a+nv+1,a+1,a+nv+2,a+nv+1)}
const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(p,3));q.setIndex(id);q.computeVertexNormals();return new T.Mesh(q,m)}
const N=B.Spine
for(let s of[-1,1]){
// u: back of the neck -> front, v: top edge -> folded tip
const f=(off)=>(u,v)=>{const a=Math.PI*(1-u*.95),rx=.080+.022*v+off,rz=.080+.016*v+off,y=1.522-.030*u-v*(.040+.036*Math.pow(u,3))
return V(s*Math.sin(a)*(rx+.012*v*u)+s*.004*u,y,-.034+Math.cos(a)*rz+.012*u*v)}
add(N,patch(f(0),26,6,cloth))
const h=f(.0035);add(N,patch((u,v)=>h(.80+.185*u,.12+.80*v),8,6,red))
const h2=f(.0065);for(let j=0;j<4;j++)add(N,patch((u,v)=>h2(.845+.03*Math.sin(v*3)+.07*u,.24+.15*j+.07*v),4,2,gold))
add(N,patch((u,v)=>h2(.955+.014*u,.2+.6*v),2,6,gold))
// shoulder board
const sb=new T.Mesh(new T.BoxGeometry(.105,.007,.042),red);sb.position.set(s*.140,1.468,-.040);sb.rotation.z=-s*.42;add(N,sb)
for(let j=0;j<2;j++){const st=new T.Mesh(new T.CylinderGeometry(.009,.009,.004,5),gold);st.position.set(s*(.130+.032*j),1.4772-.0142*j,-.040);st.rotation.z=-s*.42;add(N,st)}}
return B}
