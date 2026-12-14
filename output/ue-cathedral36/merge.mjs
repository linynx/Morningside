import fs from 'node:fs';
import {once} from 'node:events';
import assert from 'node:assert/strict';
const out='output/ue-cathedral36/';
const q=JSON.parse(fs.readFileSync(out+'replacement.json','utf8'));
const s=JSON.parse(fs.readFileSync('output/ue-steps19/scene.json','utf8'));
const keep=s.meshes.filter(m=>!m.name.startsWith('District • Terrain / ')&&!q.omit.includes(m.name));
assert(s.meshes.length-keep.length>=4);
Object.assign(s.materials,q.materials);
s.district=q.district;
const id=s.spawns.findIndex(d=>d.building);
assert.equal(id,17);
s.spawns.splice(id,0,...q.views);
const vestibule={name:'30 Morningside • vestibule glazing',material:'District glazing',collision:true,vertices:[],indices:[]};
// The existing native loader assigns M_ClearPane + collision to this key.
// The importer separates the three moving leaves. Only the fixed envelope collides.
s.materials[vestibule.material]??=[65,87,94];
for(const m of q.meshes) if(m.name==='Enclave • Entry glass'){
 m.material='113th glass';
 s.materials[m.material]??=[98,125,127];
 assert.equal(Buffer.from(m.sky36,'base64').length,m.vertices.length/3);
}
for(const m of q.meshes)if(m.name.endsWith('Transept glazing')){
 m.material='113th glass curtain';
 s.materials[m.material]??=[46,63,76];
}
// Match vestibule.js world coordinates, winding faces outward.
function pane(x1,y1,x2,y2,z0,z1){
 const {vertices:v,indices:f}=vestibule;
 const i=v.length/3;
 for(const [u,z] of [[0,z0],[1,z0],[1,z1],[0,z1]]) v.push(304.9-y1-(y2-y1)*u,-208.72+x1+(x2-x1)*u,z);
 if(y2===y1?x2>x1:x1>0) f.push(i,i+1,i+2,i,i+2,i+3);
 else f.push(i,i+2,i+1,i,i+3,i+2);
}
for(const d of [-1,1]){
 for(const [a,b,z] of [[.025,.886,-2.243],[.943,1.307,-1.837]]) pane(a*d,-2.817,b*d,-2.817,z,.399);
 for(let i=0;i<4;i++){
  const a=-2.79+i*.677;
  pane(1.343*d,a,1.343*d,a+.675,-1.789,.411);
  pane(1.343*d,a,1.343*d,a+.675,.49,1.139);
 }
}
for(let j=-2;j<2;j++)pane(j*.656,-2.817,(j+1)*.656,-2.817,.481,1.141);
assert.equal(vestibule.indices.length,144);
s.meshes=[...keep,...q.meshes,vestibule];
const {deck}=await import('./deck.mjs');
await deck(s,out);
const {meshes,...header}=s;
let tri=0;
for(const m of meshes){
 assert(s.materials[m.material],String(m.material));
 assert(m.vertices.length%3===0&&m.indices.length%3===0);
 for(const c of m.vertices)assert(Number.isFinite(c));
 for(const j of m.indices)assert(Number.isInteger(j)&&j>=0&&j*3<m.vertices.length);
 tri+=m.indices.length/3;
}
console.log('meshes',meshes.length,'faces',tri,'views',id,s.spawns.length);
const stream=fs.createWriteStream(out+'scene.json.tmp');
stream.write(JSON.stringify(header).slice(0,-1)+',"meshes":[');
for(const [i,m] of meshes.entries())if(!stream.write((i?',':'')+JSON.stringify(m)))await once(stream,'drain');
stream.end(']}');
await once(stream,'finish');
fs.renameSync(out+'scene.json.tmp',out+'scene.json');
