// Node only. No editor startup or asset conversion. The asset pass verifies
// serialized identifiers, not control evaluation. The optional log pass checks
// native, post-process bone samples from runs made by the integrator.
import {readFile,readdir} from 'node:fs/promises';
import {resolve, dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
const base=dirname(fileURLToPath(import.meta.url));
const [root=resolve(base,'Campus'),name='MC_Lin',...logs]=process.argv.slice(2);
const common=resolve(root,'Content/MetaHumans/Common/Face'),dir=resolve(root,'Content/MetaHumans',name,'Face');
const source=await readFile(join(base,'Campus/Source/Morningside/HeroFace43.cpp'),'utf8');
const names=[...source.matchAll(/TEXT\("(CTRL_expressions_[a-zA-Z0-9]+)"\)/g)].map(x=>x[1]);
assert.equal(names.length,29);assert.equal(new Set(names).size,29);
const files=await readdir(dir);
const find=r=>{const item=files.find(n=>r.test(n));assert(item,String(r));return readFile(join(dir,item))};
const dna=await find(/_DNA\.uasset$/),mesh=await find(/FaceMesh\.uasset$/);
const skeleton=await readFile(join(common,'Face_Archetype_Skeleton.uasset'));
const post=await readFile(join(common,'ABP_Face_PostProcess.uasset'));
const missing=names.filter(n=>!skeleton.includes(n)||!dna.includes(n.replace('expressions_','expressions.')));
const joints=[...source.matchAll(/TEXT\("(FACIAL_[a-zA-Z0-9_]+)"\)/g)].map(x=>x[1]);
console.log({name,controls:names.length,missing,joints:joints.length,mappingOnly:true});
assert.deepEqual(missing,[]);
for(const id of joints)assert(mesh.includes(id),id);
for(const id of ['AnimNode_RigLogic','AnimNode_LinkedInputPose'])assert(post.includes(id),id);
const samples=[];
for(const log of logs){
 const s=await readFile(log,'utf8');
 const install=s.match(/Face43 installed [^\n\r]+mode=(\d+)/);
 assert(install,'missing install message in '+log);
 const rows=s.split(/\r?\n/).filter(l=>l.includes('Face43 t=')).map(l=>{
   const get=k=>l.split(k+'=')[1].split(/\s/)[0].split(/[,:]/).map(Number);
   return {time:get('t')[0],lod:get('lod')[0],gap:get('headGap')[0],blink:get('blink')[0],
     output:get('read')[1],has:get('read')[0],lid:get('lidCM')[0],eye:get('eye'),jaw:get('jawDeg')}
 }).filter(v=>v.time>0);
 assert(rows.length, 'no finalized bone sample in '+log);
 const span=xs=>[Math.min(...xs),Math.max(...xs)];
 const low=Math.min(...rows.map(v=>v.lod));
 const data=rows.filter(v=>v.lod===low);
 const bounds=k=>span(data.map(v=>v[k]));
 const angle=k=>[0,1,2].map(i=>span(data.map(v=>v[k][i])));
 const item={log,mode:+install[1],lod:low,frames:data.length,headGapCM:bounds('gap'),
    blink:bounds('blink'),readback:bounds('output'),readValid:bounds('has'),
    eyelidCM:bounds('lid'),eyeDegrees:angle('eye'),jawDegrees:angle('jaw')};
 console.log(JSON.stringify(item,null,2));samples.push(item);
 if(item.headGapCM[1]>.25)console.warn('Check actual head/body separation at matching LOD');
 if(item.mode===0&&item.blink[1]>.78&&item.eyelidCM[1]-item.eyelidCM[0]<.002)console.warn('No discernible lid displacement on this joint. Compare close-up forced tests at LOD0');
}
const open=samples.find(x=>x.mode===1),blink=samples.find(x=>x.mode===2);
if(open&&blink&&open.lod===blink.lod)console.log('open minus closed lid separation, cm',open.eyelidCM[1]-blink.eyelidCM[0]);
