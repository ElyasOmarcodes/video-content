// real relief as a mesh: n*n heights in film/geo, w metres wide, `up` metres from lowest to highest point
export async function terrain({T,K},name,n,w,d,up,o={}){const h=new Uint16Array(await(await fetch(`geo/${name}_h.bin`)).arrayBuffer()),g=new T.PlaneGeometry(w,d,n-1,n-1);g.rotateX(-Math.PI/2);const p=g.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,h[i]/65535*up);g.computeVertexNormals();
  if(o.skirt!==false){}
  const [c,e]=await Promise.all([K.tex(`geo/${name}_c.jpg`,{srgb:true}),o.glow?K.tex(`geo/${name}_e.jpg`,{srgb:true}):null]);for(const t of[c,e])if(t){t.flipY=true;t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.needsUpdate=true;}const m=K.std({map:c,roughness:.92,...(e?{emissiveMap:e,emissive:0xffffff,emissiveIntensity:o.glow}:{}),...(o.mat||{})}),q=K.mesh(null,g,m);
  q.at=(u,v)=>{const X=Math.min(n-1,Math.max(0,Math.round(u*(n-1)))),Y=Math.min(n-1,Math.max(0,Math.round(v*(n-1))));return h[Y*n+X]/65535*up;};return q;}
