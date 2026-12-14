// Extract same digital terrain, grade, steps, forest and stream geometry in
// local metres. No changes are written to the browser source.
import fs from 'node:fs';
import {registerHooks} from 'node:module';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {resolve} from 'node:path';
const here=import.meta.dirname+'/';
const web=resolve(process.env.WEB_DIST||'web-glen38/.sites-checkout/dist');
const root=pathToFileURL(web+'/');
const report={source:web.split('/').slice(-3).join('/'),inputs:{},sets:{},n:0,tri:0,solid:0};
const digest=a=>createHash('sha256').update(a).digest('hex');
registerHooks({
 resolve(s,c,r){if(s==='three')return{shortCircuit:true,url:new URL('three.module.min.js',root).href};return r(s,c)},
 load(url,c,r){if(!url.startsWith(root.href))return r(url,c);
   const text=fs.readFileSync(new URL(url),'utf8');
   report.inputs[url.slice(root.href.length)]=digest(text);
   return {shortCircuit:true,format:'module',source:text+(url.endsWith('/trunks.js')?'\nexport {makeWood,inPark};':'')}}
});
globalThis.fetch=async f=>{const ref=new URL(f,root);assert(ref.href.startsWith(root.href));const data=fs.readFileSync(ref);report.inputs[ref.href.slice(root.href.length)]=digest(data);return new Response(data)};
const load=s=>import(new URL(s+'.js',root));
const T=await import('three'),t=await(await load('terrain')).readTerrain(),p=t.park;
const routes=await load('woodland/routes'),net=await routes.loadNet(),walk=routes.route(net,'stairs','pond');
const probes=routes.stops.map(([id,n,name,title,x,y])=>[id,...net.nodes[n],x,y]);
if(probes[18]?.[0]==='landing'){
 const {glen}=await load('glen-shape'),{axis}=await load('glen-steps');
 let level=-30.82;const centers=[];
 for(const [a,b,h,n] of glen.runs){
   for(let j=1;j<=n;j++)centers.push(axis(a+(b-a)*j/n,0,level+(h-level)*j/n));
   level=h;
 }
 fs.writeFileSync(here+'steps.dat',new Float32Array(centers.flat()));
 report.profile38={runs:glen.runs.length,n:centers.length,total:glen.dist.at(-1),centers};
 const [a,b,z]=glen.runs[8],d=(b+glen.runs[9][0])*.5;
 probes[18].splice(1,3,...axis(d,0,z));
}
probes[2].splice(4,2,315,315);probes[14].splice(4,2,500,-310);
const abs=Math.abs,sin=Math.sin,cos=Math.cos,max=Math.max,min=Math.min,sqrt=Math.sqrt,hypot=Math.hypot;
const take=(x,y)=>x>=236&&x<538&&y>=-490&&y<560&&(x>=328||y>=-120);
assert.deepEqual([p.a,p.b,p.c,p.d],[236,-490,538,560]);
let seed=97427;const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const fd=fs.openSync(here+'forest.dat.tmp','w');
const put=a=>fs.writeSync(fd,a);
const head=a=>put(new Uint32Array(a));
const all=new Map();
const white=[255,255,255],bucket=(kind,rgb,flag=0)=>({kind,rgb,flag,v:[],f:[]});
const pack=([r,g,b])=>((r&255)|((g&255)<<8)|((b&255)<<16))>>>0;
const shade=f=>{let n=max(1,min(255,Math.round(f*255)));return n*65793};
function vert(o,x,y,z,nx=0,ny=0,nz=1,u=x*.42,v=y*.42,col=16777215,r=0,s=0){
 const k=o.v.length/11;
 o.v.push(x,y,z,nx,ny,nz,u,v,r,s,col);return k
}
function flush(tag,obj){
 const {kind,rgb,flag,v,f}=obj;if(!f.length)return;
 let stats=report.sets[tag]??=[0,0,0];stats[0]++;stats[1]+=v.length/11;stats[2]+=f.length/3;
 assert(v.length%11===0&&f.length%3===0);
 assert(v.every(Number.isFinite),tag);
 assert(f.every(i=>i>=0&&i<v.length/11&&Number.isInteger(i)),tag);
 head([kind,flag,pack(rgb),v.length/11,f.length]);
 put(new Float32Array(v));put(new Uint32Array(f));
 report.n++;report.tri+=f.length/3;if(flag&1)report.solid+=f.length/3;
}
head([0x384e4c47,0]);
const rgba=(await load('woodland-floor')).forestRGBA(p,t.trees);
for(let j=0;j<p.h;j++)for(let i=0;i<p.w;i++){
 const x=p.a+(i+.5)/3,y=p.b+(j+.5)/3,k=(i+j*p.w)*4;
 const cls=t.cover(x,y);
 const wet=rgba[k+1]===255;
 rgba[k+2]=wet?0:rgba[k+2]>198?241:rgba[k+2]>100?157:cls===1?44:cls===0&&!p.field.inside(x,y)?81:0;
 if(wet){rgba[k+1]=0;rgba[k]=0;}
}
put(rgba);put(p.z);
head([walk.points.length,probes.length]);put(new Float32Array(walk.points.flat()));put(new Float32Array(probes.flatMap(a=>a.slice(1))));
report.walk=walk;report.stops=probes;
console.log('Path',walk.total,walk.points[0],walk.points.at(-1));
let terrainFaces=0,oldDiff=0;
for(let a=236;a<538;a+=46)for(let b=-490;b<560;b+=46){
 const obj=bucket(0,white,1);
 const n=min(538,a+46)-a,m=min(560,b+46)-b;
 for(let j=0;j<=m;j++)for(let i=0;i<=n;i++){
  const x=a+i,y=b+j,t0=x-236,l=y+490,k=l*p.nx+t0;
  const e=t0>0?1:0,f=t0+1<p.nx?1:0,g=l>0?1:0,h=l+1<p.ny?1:0;
  const dx=(p.z[k-e]-p.z[k+f])/(e+f),dy=(p.z[k-g*p.nx]-p.z[k+h*p.nx])/(g+h);
  const s=1/hypot(dx,dy,1);
  let w=vert(obj,x,y,p.z[k],dx*s,dy*s,s,t0/302,l/1050);
  if(i<n&&j<m&&take(x,y)&&!p.mask[k]){
    obj.f.push(w,w+1,w+n+1,w+1,w+n+2,w+n+1);
    terrainFaces+=2;
  }
 }
 flush('terrain',obj)
}
console.log('Terrain',terrainFaces);
const grid=bucket(1,white),fence=bucket(11,white,3);
function lake(i,j){return p.layer((i+.5)/3,(j+.5)/3,1)>127}
let ponds=0;
for(let j=-807;j< -518;j++)for(let i=1242;i<1430;i++){
 if(!lake(i,j))continue;
 const x=i/3,y=j/3,z=-31.521;
 let k=grid.v.length/11;
 const square=[[0,0],[1,0],[1,1],[0,1]];
 for(const [u,v] of square)vert(grid,x+u/3,y+v/3,z,0,0,1,x+u/3,y+v/3)
 grid.f.push(k,k+1,k+2,k,k+2,k+3);
 // deep-water shore acts as a two-sided movement limit
 for(let a=0;a<4;a++){
  const [du,dv]=[[0,-1],[1,0],[0,1],[-1,0]][a];if(lake(i+du,j+dv))continue;
  let h=fence.v.length/11;
  for(let r of [a,(a+1)%4])for(let alt of [-.93,1.04])vert(fence,x+square[r][0]/3,y+square[r][1]/3,z+alt)
  fence.f.push(h,h+1,h+2,h+1,h+3,h+2)
 }
 ponds++;
}
flush('water',grid);flush('shore',fence);report.water=ponds/9;
const dataset=await(await load('model')).unpack(),scene=new T.Scene(),faces=dataset.walker.faces;
console.log('Inventory',dataset.tiles.length,faces.length);
const solidset=new Set(),id=(x,y,z)=>((Math.round(100*x)+200000)*500000+Math.round(100*y)+200000)*10000+Math.round(100*z);
for(let k=0;k<faces.length;k+=12){
 if(faces[k]<232)continue;
 solidset.add(id(faces[k]+faces[k+3]+faces[k+6],faces[k+1]+faces[k+4]+faces[k+7],faces[k+2]+faces[k+5]+faces[k+8]))
}
for(const {name,geo} of dataset.tiles){
 if(!/^(Morningside Park|Park •|Glen|113th.*[Ss]teps)/.test(name))continue;
 const mesh=new T.Mesh(geo,new T.MeshBasicMaterial());mesh.name=name;scene.add(mesh)
}
(await load('ravine')).cascade(scene,T,{});
const types=new Set();
scene.traverse(o=>{
 if(!o.isMesh||!o.geometry?.index)return;
 const name=o.name,g=o.geometry,{position:pos,color,pigment,surface,current}=g.attributes;
 const entries=new Map(),ix=g.index.array;
 const get=i=>[pos.getX(i),-pos.getZ(i),pos.getY(i)];
 const rock=name.includes('schist')||name.includes('sills'),reeds=name.includes('reed');
 if(name.includes("reeds and sedges"))return;
 const tag=name.includes('steps ')?'steps':name;
 if(!g.attributes.normal)g.computeVertexNormals();
 const normal=g.attributes.normal;
 let solidCount=0;
 for(let k=0;k<ix.length;k+=3){
  let u=ix[k],v=ix[k+1],w=ix[k+2];if(u===v||v===w||u===w)continue;
  let [x,y,z]=get(u),[a,b,c]=get(v),[l,m,n]=get(w);
  let solid=solidset.has(id(x+a+l,y+b+m,z+c+n));
  if(solid)solidCount++;
  let rgb=pigment?Array.from(pigment.array.slice(u*3,u*3+3)):white;
  const hdr=surface?.getY(u);
  const kind=current?2:rock?4:reeds?8:hdr===3?5:hdr===4?9:3;
  const chromatic=name.includes('113th')||name.includes('116th')||name.includes('Schurz');
  if(current||color||chromatic)rgb=white;
  if(rock)rgb=[86,88,83];
  let key=kind+'.'+pack(rgb)+'.'+Number(solid);
  if(!entries.has(key))entries.set(key,{obj:bucket(kind,rgb,Number(solid)),places:new Map()});
  let {obj,places}=entries.get(key);
  for(let i of [u,v,w]){
   if(!places.has(i)){
    const [x,y,z]=get(i);
    let nx=normal.getX(i),ny=-normal.getZ(i),nz=normal.getY(i);
    const across=abs(nx)>.72?y:x,up=abs(nz)>.62?y:z;
    let d=shade(.945+.053*sin(x*1.1+z*3.31));
    if(chromatic&&pigment){
      let s=Array.from(pigment.array.slice(i*3,i*3+3));
      d=pack(s.map(v=>max(1,Math.round(255*Math.pow((v+14.025)/269.025,2.4)))));
    }
    if(rock){
      const wet=Math.max(0,1-hypot(.68*(x-427.56+.744*(z+31.54)),y+201.05-.11*(z+31.54))/3);
      d=shade((.83+.06*sin(3.4*z+2*x)+.07*sin(3.6*y))*(1-.59*wet)*(z< -31.18?.65:1.));
    }
    if(color)d=pack([0,1,2].map(j=>min(255,max(3,Math.round(color.array[3*i+j]*255)))));
    let l=current?current.getX(i):across*.55,r=current?current.getY(i):up*.55;
    if(rock){l=-y-.22*x-.22*z;r=z-.56*x-.28*y;}
    if(chromatic){l=x-.69*y+.26*z;r=z-.55*x-.24*y;}
    places.set(i,vert(obj,x,y,z,nx,ny,nz,l,r,d,current?.getZ(i)||(rock?x:0),current?g.attributes.channel.getZ(i)*(1+g.attributes.channel.getX(i)):(rock?z:0)))
   }
   obj.f.push(places.get(i))
  }
 }
 for(const {obj} of entries.values())flush(tag,obj)
 console.log(name,ix.length/3,solidCount);
});

// Preserve the detailed trunk layout along the main route. Reuse the same
// height, spread profile and crown lobe centers in the northern district.
const {makeWood,inPark}=await load('trunks'),{crown}=await load('crown-shape');
const copse=new Map();
const colors=[[117,136,46],[77,105,36],[135,127,44],[99,126,41],[84,114,42],[185,116,35],[166,73,33]];
function bin(x,y,kind,rgb,flags=0){
 const key=[kind,pack(rgb),flags,Math.floor(x/94),Math.floor(y/94)].join('-');
 if(!copse.has(key))copse.set(key,bucket(kind,rgb,flags));
 const r=copse.get(key);
 if(r.v.length>840000){flush('plants'+kind,r);r.v=[];r.f=[]}
 return r;
}
function tube(g,x,y,z,r,a,b,c,s,m){
 const i=g.v.length/11;
 const axis=new T.Vector3(a-x,b-y,c-z).normalize();
 let U=new T.Vector3(0,1,0).cross(axis).normalize(),V=axis.clone().cross(U);
 for(let j=0;j<=m;j++){
  let phi=j*2*Math.PI/m,h=U.clone().multiplyScalar(cos(phi)).addScaledVector(V,sin(phi));
  vert(g,x+h.x*r,y+h.y*r,z+h.z*r,h.x,h.y,h.z,j/m,0);
  vert(g,a+h.x*s,b+h.y*s,c+h.z*s,h.x,h.y,h.z,j/m,(c-z)*.55);
  if(j<m){let k=i+2*j;g.f.push(k,k+2,k+1,k+1,k+2,k+3)}
 }
}
function sprig(g,x,y,z,w,h,zeta,roll,shade0){
 const U=[w*cos(zeta),w*sin(zeta),0],V=[-h*sin(zeta)*sin(roll),h*cos(zeta)*sin(roll),h*cos(roll)];
 const k=g.v.length/11;
 for(const [s,t] of [[-1,-1],[1,-1],[1,1],[-1,1]]){
  const mix=shade0*(.83+.12*t+.1*rand());
  vert(g,x+s*U[0]+t*V[0],y+s*U[1]+t*V[1],z+t*V[2],sin(zeta)*.67,-cos(zeta)*.67,.746,s*.5+.5,.5-t*.5,shade(mix))
 }
 g.f.push(k,k+1,k+2,k,k+2,k+3)
}
let nTree=0,precise=0,profile=0,cards=0,detailTris=0;
for(const [x,y,h,r,tone] of [...t.trees,[437.7,-209.4,11.7,4.1,4],[439.1,-221.3,10.78,3.4,1],[446.3,-226.6,9.3,3.6,2],[443,-231.3,11.2,3.15,4],[445.6,-222.7,7.1,2.9,3]]){
 if(!take(x,y)||!Number.isFinite(t.height(x,y,true)))continue;
 nTree++;
 const base=t.height(x,y),rad=min(.5,.038+r*.052),row={x,y,h,base,r,t:tone,rad,tips:[]};
 const owner=crown(row);
 if(owner.observed)profile++;
 const fine=x>336&&x<488&&y> -299&&y< -122;
 const trunk=bin(x,y,6,[98,80,66]),leaves=bin(x,y,7,colors[tone]||colors[3]);
 tube(bin(x,y,11,white,3),x,y,base-.78,rad,x+.12*sin(x*31.6+y*17.4),y+.13*cos(x*31.6+y*17.4),base+h*(.41+.06*cos(x*31.6+y*17.4)),rad*.69,6);
 if(fine&&h>2.3&&r>.4){
  const cell={stems:[row],key:1},mesh=makeWood(cell,t,null);
  precise++;
  const {position:a,normal:b,color:c,uv:d}=mesh.geometry.attributes;
  const k=trunk.v.length/11;
  for(let j=0;j<a.count;j++){
   const tint=[c.getX(j),c.getY(j),c.getZ(j)].map(q=>min(255,Math.round(q*459)));
   vert(trunk,a.getX(j),-a.getZ(j),a.getY(j),b.getX(j),-b.getZ(j),b.getY(j),d.getX(j),d.getY(j),pack(tint));
  }
  for(let q of mesh.geometry.index.array)trunk.f.push(q+k);
  detailTris+=mesh.geometry.index.count/3;
  for(let bud of cell.buds){
    if(rand()>.34)continue;
    const {p:{x:u,y:z,z:b},r:scale}=bud;
    const size=.26+rand()*.59;
    sprig(leaves,u,-b,z,size,size*.62,rand()*6.28,rand()*2.8-1.4,.52+rand()*.6);cards++;
  }
 }else{
  tube(trunk,x,y,base-.71,rad,x+.08,y+.019,base+h*.48,rad*.53,8);
  for(const [u,v,w] of row.canopy)tube(trunk,x+.08,y+.019,base+h*.43,rad*.54,u,v,w,.034,5);
 }
 for(const [u,v,w,a] of row.canopy){
  let count=fine?28:11;
  for(let k=0;k<count;k++){
   const az=2.399963*k+rand()*.37,dy=(k+rand())*2/count-1.,q=a*sqrt(1-dy*dy)*(.35+rand()*.64);
   const R=a*(fine?.315+.31*rand():.59+rand()*.38),tint=.71+.19*dy+rand()*.31;
   sprig(leaves,u+cos(az)*q,v+sin(az)*q,w+a*dy*.8,R,R*(.72+rand()*.44),az+1.57+rand()*.65,rand()*2.8-1.4,tint);cards++;
  }
 }
}
console.log('Trees',nTree,precise,profile,cards,detailTris);
Object.assign(report,{nTree,precise,profile,cards,detailTris});
// Seat surfaces and street furniture use surveyed locations. Wood slats,
// curved tubular arm rails and weathered metal legs share the same frame.
let seats=0;
for(let [kind,x,y,a] of t.objects){
 if(!take(x,y)||kind!=='bench'||!Number.isFinite(t.height(x,y,true)))continue;
 let z=t.height(x,y),c=cos(a),s=sin(a);seats++;
 function piece(g,u,v,w,du,dv,dw,lean=0){
   const k=g.v.length/11;
   for(let i=0;i<8;i++){
     let d=(i&4?.5:-.5)*dw,l=(i&1?.5:-.5)*du,b=(i&2?.5:-.5)*dv;
     vert(g,x+(u+l)*c-(v+b+d*lean)*s,y+(v+b+d*lean)*c+(u+l)*s,z+w+d,0,0,1,(u+l)*.73,(v+b+d+w)*2.6)
   }
   for(let [j,l,m,n] of [[0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[1,3,7,5],[0,4,6,2]])g.f.push(k+j,k+l,k+m,k+j,k+m,k+n)
 }
 const M=bin(x,y,5,[48,58,53],1),W=bin(x,y,10,[135,84,49],1);
 for(let sign of [-1,1]){
   piece(M,sign*.69,0,.392,.083,.55,.05);piece(M,sign*.69,.25,.615,.061,.039,.52,.205);
   for(let q of [-1,1])piece(M,sign*.69,q*.185,.071,.049,.048,.63)
 }
 for(let n=-2;n<=2;n++)piece(W,0,n*.095,.442,1.81,.085,.045)
 for(let n=0;n<3;n++)piece(W,0,.204+n*.025,.557+n*.122,1.81,.041,.105,.205)
}
report.benches=seats;
// Windfall of individual leaves on the walks. Keep the elevation sampler
// identical to triangle geometry. Hold back foliage inside walking lanes.
let flecks=0;
for(let n=0;n<147000;n++){
 const x=342+rand()*129,y=-277+rand()*142;
 if(!p.field.inside(x,y)||p.layer(x,y,2)||p.layer(x,y,1))continue;
 const z=t.height(x,y,true);if(!Number.isFinite(z))continue;
 const edge=p.field.distance(x,y),k=edge>-.035;
 if(k&&rand()>.24)continue;
 if(!k&&(rand()>.72||hypot(x-444.3,y+158.34)<6.1))continue;
 let g=bin(x,y,8,k?[207,140,58]:[103,124,46]),m=g.v.length/11;
 const width=k?.027+.025*rand():.006+.009*rand(),a=rand()*6.28;
 const h=k?.014:.034+.129*rand(),l=k?.04+.059*rand():.03+.095*rand();
 const u=width*cos(a),v=width*sin(a);
 const f=.53+rand()*.56;
 for(let i of [-1,1])vert(g,x+i*u,y+i*v,z+(k?.008:-.024),.2,.35,.91,x,y,shade(.5*f));
 vert(g,x+cos(a+1.571)*l,y+sin(a+1.571)*l,z+h,.32,.61,.72,x+.03,y+.17,shade(f))
 g.f.push(m,m+1,m+2,m+2,m+1,m)
 flecks++;
}
report.sprays=flecks;
// Low wood and compound foliage around damp shelves and behind the falls.
for(let j=0;j<1100;j++){
 const x=411+rand()*37,y=-239+rand()*66;
 let z=t.height(x,y);
 if(!Number.isFinite(z)||p.layer(x,y,1)||p.field.distance(x,y)>-.22)continue;
 if(x>413&&x<428&&Math.abs(y+200.4)<2.25)continue;
 if(x>=432&&z>-30.43)continue;
 const L=bin(x,y,7,colors[j%5]);
 const r=.52+rand()*.74;
 for(let k=0;k<24;k++){
   const a=rand()*6.28,h=rand()*r;
   sprig(L,x+cos(a)*h,y+sin(a)*h,z+.32+(.95*r-h)*.54+rand()*.25,.37+rand()*.35,.33+rand()*.39,rand()*6.28,rand()*2.2-1.1,.48+.37*rand());cards++
 }
}
// Each droplet has an initial phase, ballistic velocity and flight time.
// The shader integrates gravity from birth and fades the ends of each arc.
const mist=bucket(12,white);
const spray=scene.getObjectByName('Morningside · plunge spray').geometry.attributes;
for(let j=0;j<spray.position.count;j++){
 const {position:P,velocity:V,cycle:C}=spray;
 const k=mist.v.length/11,r=C.getZ(j)*.47;
 const x=P.getX(j),y=-P.getZ(j),z=P.getY(j),phase=C.getY(j),ttl=C.getX(j),type=C.getW(j);
 let shade=pack([Math.round(255*phase),Math.round(ttl*123),type]);
 for(let [u,v] of [[-1,-1],[1,-1],[1,1],[-1,1]])vert(mist,x,y+r*u,z+r*v*(type===2?2.23:1.),1,0,0,u,v,shade,V.getX(j),-V.getZ(j));
 // Velocity.z is stored with the otherwise unused normal for unlit droplets.
 for(let i=0;i<4;i++)mist.v[(k+i)*11+3]=V.getY(j);
 mist.f.push(k,k+1,k+2,k,k+2,k+3);
}
flush('droplets',mist);
for(let [x,y,r,s,h] of [[444.71,-160.49,.636,.616,1.02],[444.79,-161.38,.708,.749,.962],
        [444.07,-160.31,.568,.516,.925],[443.37,-160.37,.628,.583,.847],
        [443.26,-161.11,.569,.582,.638],[443.96,-161.54,.757,.784,.721],
        [444.37,-162.33,.726,.617,.617],[445.12,-162.36,.456,.536,.566],
        [443.03,-158.05,.524,.39,.412],[442.68,-157.34,.47,.465,.317],
        [442.08,-156.17,.718,.471,.339],[441.28,-155.99,.66,.464,.46],[440.65,-156.58,.679,.512,.418]]){
 const z=t.height(x,y);
 for(let i=0;i<75;i++){
   const a=rand()*6.28,f=rand()**.7,R=Math.sqrt(1-Math.max(0,(f-.7)*2.7)**2),w=.129+rand()*.133;
   const g=bin(x,y,7,colors[i%5]);
   sprig(g,x+r*R*cos(a),y+s*R*sin(a),z+f*h,w,w*1.12,a+1.57,rand()*1.9-.75,.44+.53*f);cards++;
 }
}
for(let [a,b,c,d] of [[370.27,371.52,136.51,145.85],[381.56,382.86,156.32,161.56]]){
 for(let j=0;j<510;j++){
  const x=a+rand()*(b-a),y=c+rand()*(d-c),z=t.height(x,y);
  sprig(bin(x,y,7,colors[j%5]),x,y,z+.155,.175,.24,rand()*6.28,rand()*2.1-1.,.71+rand()*.34);cards++;
 }
}
report.cards=cards;
for(let g of copse.values())flush('plants'+g.kind,g)
const size=new Uint32Array([report.n]);fs.writeSync(fd,size,0,4,4);fs.closeSync(fd);
fs.renameSync(here+'forest.dat.tmp',here+'forest.dat');
report.bytes=fs.statSync(here+'forest.dat').size;
report.sha256=digest(fs.readFileSync(here+'forest.dat'));
console.log('Packed',report.n,report.tri,report.solid,report.bytes,report.benches,flecks);
fs.writeFileSync(here+'inventory.json',JSON.stringify(report,null,2))
