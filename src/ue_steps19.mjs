// Export only the V19 replacement meshes. All other geometry comes directly
// from the local, fenestrated Blender District model and its 17,928 openings.
import {registerHooks} from 'node:module';
import {readFile,writeFile,rename} from 'node:fs/promises';
import {createWriteStream} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {once} from 'node:events';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const out='output/ue-steps19/';
const base=pathToFileURL(process.env.WEB_DIST.replace(/\/+$/,'')+'/');
const file=name=>new URL(name,base);
const hash=x=>createHash('sha256').update(x).digest('hex');
registerHooks({resolve(id,ctx,next){
  if(id==='three')return {url:file('three.module.min.js').href,shortCircuit:true};
  return next(id,ctx)
}});
globalThis.fetch=async f=>new Response(await readFile(file(f)));
const T=await import('three');
const {unpack}=await import(file('model.js'));
const {cutSteps,stepLevel,flights}=await import(file('low-steps.js'));
const {installAlma}=await import(file('alma.js'));
const {installLowGarden}=await import(file('low-garden.js'));
const {tiles,layers}=await unpack();
const scene=new T.Scene(),material=new T.MeshBasicMaterial();
material.defines={SCAN_CONCRETE:layers.indexOf('concrete')};
const alma='Low • Alma Mater',trees='Garden • Low evergreens';
const statue=new T.Mesh(tiles.find(t=>t.name===alma).geo,material);
statue.name=alma;scene.add(statue);
installAlma({scene,uniforms:{}});
assert(await scene.userData.almaReady,'Failed to load bronze');
const standIn=new T.Object3D();
standIn.name=trees;scene.add(standIn);
// Only the sprig texture needs a browser canvas. Native foliage uses the
// Unreal District leaf-cluster shader. Keep the geometry generator intact.
globalThis.document={createElement:tag=>{
  assert.equal(tag,'canvas');
  return {getContext:()=>new Proxy({},{get:()=>()=>{}})};
}};
installLowGarden({scene,uniforms:{},material});
delete globalThis.document;
assert(!standIn.visible,'Expected the measured gardens');
scene.updateMatrixWorld();
const data=JSON.parse(await readFile('output/blender-district/render.json','utf8'));
assert.equal(data.district.sha256['terrain.bin'],hash(await readFile(file('assets/terrain.bin'))));
const inputHash=data.district.sha256['campus.bin'];
assert.equal(inputHash,hash(await readFile(file('assets/campus.bin'))));
const stats={inputHash,flights,trianglesBefore:0,trianglesAfter:0,removed:{},added:{},landmarks:{}};
const round=x=>Math.round(x*1e5)/1e5;
// The old stairs and both retaining walls share the same two vertical
// planes. In the Blender survey frame (east, north, up), the wall normals
// point toward the stair axis. The obsolete tread ends point away from it.
const wingArea=[0,0];
function terraceWings(v,tri){
  const faces=[];
  for(let i=0;i<tri.length;i+=3){
    const a=3*tri[i],b=3*tri[i+1],c=3*tri[i+2];
    const side=Math.sign(v[a]);
    if(!side||![a,b,c].every(j=>Math.abs(v[j]-side*21.10)<1e-5&&v[j+1]>=40&&v[j+1]<=54))continue;
    const normalX=(v[b+1]-v[a+1])*(v[c+2]-v[a+2])-(v[b+2]-v[a+2])*(v[c+1]-v[a+1]);
    if(side*normalX>=0)continue;
    wingArea[side>0?1:0]+=Math.abs(normalX)*.5;
    faces.push([i,tri[i],tri[i+1],tri[i+2]]);
  }
  return faces;
}
const keep=[];
for(const mesh of data.meshes){
  const {name,material,collision,vertices:v,indices:tri}=mesh;
  stats.trianglesBefore+=tri.length/3;
  if(name===trees||name==='Ground • Bronze railings'||name===alma||name==='Ground • Terraces'){
    if(name==='Ground • Terraces'){
      const wings=collision&&material==='CutStone'?terraceWings(v,tri):[];
      cutSteps(v,tri,0,0,v.length/3,tri.length,material==='Pavers'?25:-1,collision);
      // Restore each original slot in place, even if a newer cut already kept it.
      for(const [i,a,b,c] of wings){tri[i]=a;tri[i+1]=b;tri[i+2]=c;}
      for(let k=2;k<v.length;k+=3)v[k]=round(v[k]);
    }
    mesh.indices=[];
    if(name===alma||name==='Ground • Terraces'){
      for(let i=0;i<tri.length;i+=3){
        const a=tri[i],b=tri[i+1],c=tri[i+2];
        if(a===b||a===c||b===c)continue;
        if(name===alma&&Math.max(v[3*a+2],v[3*b+2],v[3*c+2])>=6.063)continue;
        mesh.indices.push(a,b,c);
      }
    }
    stats.removed[name]=(stats.removed[name]||0)+(tri.length-mesh.indices.length)/3;
  }
  if(mesh.indices.length||mesh.anchors?.length)keep.push(mesh);
}
// Both wings extend 14 m north and have a constant 4.04 m structural depth.
for(const area of wingArea)assert(Math.abs(area-14*4.04)<1e-4,'Incomplete Low Steps retaining wall');
data.meshes=keep;
const bins=new Map();
function bin(name,material,rgb,collision=false){
  const key=name+' / '+material+' / '+collision;
  if(!bins.has(key)){
    data.materials[material]??=rgb;
    const mesh={name,material,collision,vertices:[],indices:[]};
    bins.set(key,mesh);
    data.meshes.push(mesh);
  }
  return bins.get(key);
}
const p=new T.Vector3();
function vertex(v){
  v.push(round(p.x),round(-p.z),round(p.y));
}
function append(mesh,geo,matrix){
  const v=mesh.vertices,base=v.length/3;
  const positions=geo.attributes.position;
  for(let k=0;k<positions.count;k++){
    p.fromBufferAttribute(positions,k);
    if(matrix)p.applyMatrix4(matrix);
    vertex(v);
  }
  for(const i of geo.index.array)mesh.indices.push(base+i);
}
function granite(name,geo,bench){
  // Preserve the tread/riser colour pattern, recessed joints and catchlights.
  // Granite and bronze are split because UE chooses a material per section.
  const {position,pigment,surface}=geo.attributes;
  const px=pigment.array,ix=geo.index.array;
  for(let i=0;i<ix.length;i+=3){
    const k=3*ix[i],l=Math.round(px[k]*(bench?255:1));
    let color=Math.min(225,Math.max(90,Math.round(l/8)*8));
    const layer=surface.array[k];
    let mesh;
    if(bench)mesh=bin(name,'Seat granite '+color,[color+3,color,color-4],true);
    else if(layer===0)mesh=bin(name,l>100?'Rail gilt':'Rail bronze',[l,px[k+1],px[k+2]],true);
    else if(layer===layers.indexOf('pavers')+1)mesh=bin(name,'Pavers',[153,127,117],true);
    else{
      let tread=false;
      for(const [a,b] of flights){
        const half=a>56?13.01:20.09;
        if([ix[i],ix[i+1],ix[i+2]].every(q=>Math.abs(position.getX(q))<=half&&
          -position.getZ(q)>=a-.001&&-position.getZ(q)<=b+.001))tread=true;
      }
      mesh=bin(name,'Flight granite '+color,[color,color+1,color+5],!tread);
    }
    for(let j=0;j<3;j++){
      p.fromBufferAttribute(position,ix[i+j]);
      mesh.indices.push(mesh.vertices.length/3);
      vertex(mesh.vertices);
    }
  }
}
const steps=tiles.find(t=>t.name==='Low • Granite flights');
granite(steps.name,steps.geo,false);
// A capsule must not catch on the stone nosings. Retain every visible
// bevel but cook a single inclined backing face under each flight. The
// backing touches the rear edge of each tread within 4 mm.
const slope=bin('Low • Flight backing','Flight backing',[115,115,115],true);
for(const [a,b,lo,hi] of flights){
  const half=a>56?13:20.08;
  const n=slope.vertices.length/3;
  slope.vertices.push(-half,a,lo-.004,half,a,lo-.004,half,b,hi-.004,-half,b,hi-.004);
  slope.indices.push(n,n+1,n+2,n,n+2,n+3);
}
const bench=scene.getObjectByName('Low garden • stone benches');
granite(bench.name,bench.geometry,true);
const cast=scene.getObjectByName('Alma • Bronze');
append(bin(cast.name,'Monument bronze',[89,103,97]),cast.geometry,cast.matrixWorld);
// Close to the stone bench a projected transparency map reads as a flat
// rectangular sheet. Form paired blades in the original branch frame instead.
// Their size is in shoot-local coordinates, typically 45–85 mm per blade.
function border(mesh,matrix,seed){
  const {vertices:v,indices:ix}=mesh;
  for(let j=0;j<9;j++){
    const t=(j+.62)/10, side=j%2?1:-1,theta=j*2.4+seed*1.3;
    const x=.087*Math.sin(theta),z=.21*Math.cos(theta);
    const dx=side*(.22-.06*t),dy=.19+.07*Math.sin(theta*1.7);
    const bend=.13*Math.sin(theta*2.7), width=.22+.12*t;
    const k=v.length/3;
    function point(a,b,c){
      p.set(x+a*dx-b*dy*width,t+a*dy+b*dx*width,z+a*bend+c);
      p.applyMatrix4(matrix);vertex(v);
    }
    point(0,0,0);point(.45,-1,.068);point(1,0,-.04);point(.54,1,.057);
    ix.push(k,k+1,k+2,k,k+2,k+3,k+2,k+1,k,k+3,k+2,k);
  }
}
for(const side of ['east','west']){
  const garden=scene.getObjectByName('Low garden • '+side);
  const matrix=new T.Matrix4(),rgb=new T.Color();
  const tones=[[69,94,64],[86,111,70],[106,139,69],[125,158,87],[140,174,95]];
  garden.traverse(o=>{
    if(!o.isMesh)return;
    if(!o.isInstancedMesh){
      append(bin(garden.name+' • branches','Low bark',[82,64,46]),o.geometry,o.matrixWorld);
      return;
    }
    const fan=o.parent===garden;
    // The native procedural mesh expands vertices per triangle. Retain the
    // complete crowns, then distribute a subset of 3-D tips through each bed.
    for(let i=0;i<o.count;i++){
      o.getMatrixAt(i,matrix);matrix.premultiply(o.matrixWorld);
      o.getColorAt(i,rgb);rgb.convertLinearToSRGB();
      const tone=Math.max(0,Math.min(4,Math.floor((rgb.g*255-56)/18)));
      if(fan&&/\/[67]$/.test(o.name)){
        const l=Math.min(4,Math.max(0,tone+1));
        border(bin(garden.name+' • border','Low broad grass '+l,tones[l]),matrix,i);
        continue;
      }
      if(!fan&&i%(-matrix.elements[14]<62.3?2:4)!==0)continue;
      const tag=fan?' foliage ':' shoots ';
      append(bin(garden.name+(fan?' • fans':' • shoots'),'Low'+tag+tone,tones[tone]),o.geometry,matrix);
    }
  });
}
for(const mesh of bins.values()){
  const {name,vertices:v,indices:i}=mesh;
  assert(v.every(Number.isFinite)&&v.length%3===0);
  assert(i.every(n=>n>=0&&3*n<v.length)&&i.length%3===0);
  stats.added[name]=(stats.added[name]||0)+i.length/3;
}
for(const m of data.meshes)stats.trianglesAfter+=m.indices.length/3;
assert.equal(stats.trianglesBefore-Object.values(stats.removed).reduce((a,b)=>a+b)+Object.values(stats.added).reduce((a,b)=>a+b),stats.trianglesAfter);
const landmarks=[
  ['Low Steps',-3.5,40.39,6],
  ['Alma Mater',1.60,45.48,-23],
  ['East stone bench',19.25,54.64,0],
  ['West stone bench',-17.39,55.45,-22],
  ['Low portico',-5,57.11,10],
  ['High landing',6.1,69.83,177],
  ['Middle flight',-4.57,48.59,0],
  ['High flight',3.8,63,0]
];
const start=data.spawns.findIndex(d=>d.building);
assert.equal(start,9);
data.spawns.splice(start,0,...landmarks.map(([name,x,y,yaw],i)=>{
  const z=round(stepLevel(x,y)+.006);
  assert(Number.isFinite(z));
  stats.landmarks[name]=i+start;
  return {name,x,y,z,yaw,building:'',level:''};
}));
stats.destinations=data.spawns.length;
const stream=createWriteStream(out+'scene.json.tmp');
const {meshes,...header}=data;
stream.write(JSON.stringify(header).slice(0,-1)+',"meshes":[');
for(const [i,m] of meshes.entries()){
  if(!stream.write((i?',':'')+JSON.stringify(m)))await once(stream,'drain');
}
stream.end(']}');
await once(stream,'finish');
await rename(out+'scene.json.tmp',out+'scene.json');
await writeFile(out+'geometry.json',JSON.stringify(stats,null,2));
console.log(JSON.stringify(stats,null,2));
