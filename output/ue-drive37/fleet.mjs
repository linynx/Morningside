import {registerHooks} from 'node:module';
import {pathToFileURL} from 'node:url';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const root=pathToFileURL((process.env.WEB_DIST||'web-cross36/.sites-checkout/dist')+'/');
registerHooks({resolve(s,c,next){return s==='three'?{url:new URL('three.module.min.js',root).href,shortCircuit:true}:next(s,c)}});
const T=await import('three');
const {streetCars}=await import(new URL('bays.js',root));
const {buildFleet}=await import(new URL('fleet.js',root));
const {createTaxi}=await import(new URL('taxi.js',root));
const scene=new T.Scene(),list=streetCars(),car=list[0];

const types=[...new Set(list.map(v=>v.style))],chunks=[Buffer.from('F113')];
const u=(...v)=>chunks.push(Buffer.from(new Uint32Array(v).buffer));
const f=(...v)=>chunks.push(Buffer.from(new Float32Array(v).buffer));
assert.equal(list.length,18);assert.equal(types.length,4);
u(types.length,list.length);
for(const c of list){ f(c.x,c.y,c.yaw*180/Math.PI); u(types.indexOf(c.style),c.tone); }
const meta=[];
for(const style of types){
 const model=buildFleet(list.find(v=>v.style===style).tone,style,92);
 const groups=new Map();
 for (const key of ['near','glass','door','doorGlass','rightPanel','rightGlass']){
  const mesh=model[key],{position:p,pivot:q,color:c,normal:n,finish:k}=mesh.attributes;
  const indices=mesh.index.array,lut=new Map();
  for(let i=0;i<indices.length;i+=3){
   const j=indices[i],zone=Math.round(k.getZ(j)),wheel=q.getY(j)>.1&&q.getY(j)<.5;
   const panel=key==='door'||key==='doorGlass',handle=q.getZ(j)< -6.5;
   const baseLayer=wheel?4+(q.getX(j)>0)+(q.getZ(j)>0)*2:
      key.toLowerCase().includes('glass')?3:zone===7?2:[9,13,26].includes(zone)?1:0;
   const layer=panel?8+baseLayer :
    (q.getY(j)<-1&&q.getY(j)>-3)?12:
    ([3,17,19].includes(zone)&&p.getZ(j)>.95)?13:baseLayer;
   if(!groups.has(layer))groups.set(layer,{v:[],id:[],origin:wheel?[-q.getZ(j)*100,q.getX(j)*100,q.getY(j)*100]:
    panel?[91,-90,66.5]:layer===12?[44.8,-42.5,90]:[0,0,0]});
   const {v,id,origin}=groups.get(layer);
   if(!lut.has(layer))lut.set(layer,new Map());
   const map=lut.get(layer);
   for(let t=i;t<i+3;t++){
    const a=indices[t];
    if(!map.has(a)){
     map.set(a,v.length/9);
     v.push(-p.getZ(a)*100-origin[0],p.getX(a)*100-origin[1],p.getY(a)*100-origin[2],-n.getZ(a),n.getX(a),n.getY(a),c.getX(a),c.getY(a),c.getZ(a));
    }
    id.push(map.get(a));
   }
   const [a,b,d]=id.slice(-3).map(i=>9*i);
   const x=v[b]-v[a],y=v[b+1]-v[a+1],z=v[b+2]-v[a+2],X=v[d]-v[a],Y=v[d+1]-v[a+1],Z=v[d+2]-v[a+2];
   if((y*Z-z*Y)*v[a+3]+(z*X-x*Z)*v[a+4]+(x*Y-y*X)*v[a+5]>0){
    [id[id.length-1],id[id.length-2]]=[id[id.length-2],id[id.length-1]];
   }
  }
 }
 // Close the footwell at pedal height and add inset cluster dials.
 {
  const {v,id}=groups.get(0),n=v.length/9;
  for(const [x,y] of [[-94,-79],[-94,79],[97,79],[97,-79]])v.push(x,y,22.1,0,0,1,.014,.012,.011);
  id.push(n,n+1,n+2,n,n+2,n+3);
  const {v:marks,id:faces}=groups.get(1);
  for(const center of [-47.7,-36.4]){
   for(let j=0;j<31;j++){
    const theta=-2.31+j*4.62/30,bright=j%5===0,a=marks.length/9;
    const v=bright?.75:.37;
    for(const [R,t] of [[3.56,-.028],[3.56,.028],[bright?2.91:3.19,.028],[bright?2.91:3.19,-.028]]){
      marks.push(59.47, center+R*Math.sin(theta+t),91.4+R*Math.cos(theta+t),-1,0,0,v*.85,v*.95,v);
    }
    faces.push(a,a+1,a+2,a,a+2,a+3,a,a+2,a+1,a,a+3,a+2);
   }
   const a=marks.length/9;
   for(const [y,z] of [[.09,-.12],[-.09,.12],[-2.6,-1.59]])marks.push(59.34,center+y,91.4+z,-1,0,0,.81,.115,.06);
   faces.push(a,a+1,a+2,a,a+2,a+1);
  }
 }
 assert.equal(groups.size,14);
 u(groups.size);
 let vertices=0,triangles=0;
 for(const [layer,{v,id,origin}] of groups){
  // Three renders the lacquer on each side. Mirror the painted sheets for
  // UE's one-sided shader, using reversed normals on the opposite surface.
  if(layer===2||layer===10){
   const n=v.length/9,l=id.length;
   for(let j=0;j<n;j++){
    const a=j*9;
    v.push(v[a],v[a+1],v[a+2],-v[a+3],-v[a+4],-v[a+5],v[a+6],v[a+7],v[a+8]);
   }
   for(let j=0;j<l;j+=3)id.push(n+id[j],n+id[j+2],n+id[j+1]);
  }
  assert(v.every(Number.isFinite));
  u(layer,v.length/9,id.length); f(...origin);
  chunks.push(Buffer.from(new Float32Array(v).buffer),Buffer.from(new Uint32Array(id).buffer));
  vertices+=v.length/9;triangles+=id.length/3;
 }
 meta.push({style,vertices,triangles,instances:list.filter(v=>v.style===style).length});
}
fs.writeFileSync(new URL('fleet.dat', import.meta.url),Buffer.concat(chunks));
fs.writeFileSync(new URL('fleet.json', import.meta.url),JSON.stringify({meta,cars:list},null,2));
console.log('113th Street fleet',meta);
