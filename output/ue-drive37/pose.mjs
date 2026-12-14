import {registerHooks} from 'node:module';
import {pathToFileURL} from 'node:url';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const root=pathToFileURL((process.env.WEB_DIST||'web-cross36/.sites-checkout/dist')+'/');
registerHooks({resolve(s,c,next){return s==='three'?{url:new URL('three.module.min.js',root).href,shortCircuit:true}:next(s,c)}});
const T=await import('three');

import {gunzipSync} from 'node:zlib';
const {rig,createActor}=await import(new URL('actor.js',root));
const {sitBehindWheel,duration,opening}=await import(new URL('boarding-pose.js',root));
const {leftDoor}=await import(new URL('left-door.js',root));
const {GLTFLoader}=await import(new URL('GLTFLoader.js',root));
const file=new URL('campus-cast.js',root);
// Export the exact campus remapping helper in memory. No site files change.
registerHooks({load(url,c,next){
 if(url===file.href+'?drive37')return {format:'module',source:fs.readFileSync(file,'utf8')+'\nexport {dress};\n',shortCircuit:true};
 return next(url,c);
}});
const {dress}=await import(file.href+'?drive37');
const id='priya';
let src=gunzipSync(fs.readFileSync(new URL('assets/cast/'+id+'.glb.bin',root)));
let stop=src.readUInt32LE(12)+20;
const gltf=JSON.parse(src.subarray(20,stop));
const images=[];
for(let m of gltf.materials){
 const tex=gltf.textures[m.pbrMetallicRoughness.baseColorTexture.index];
 const im=gltf.images[tex.extensions.EXT_texture_webp.source];
 const b=gltf.bufferViews[im.bufferView],i=stop+8+(b.byteOffset||0);
 images.push(src.subarray(i,i+b.byteLength));
 m.pbrMetallicRoughness={metallicFactor:0};delete m.normalTexture;delete m.emissiveTexture;delete m.occlusionTexture;
}
delete gltf.images;delete gltf.textures;delete gltf.samplers;
delete gltf.extensionsRequired;delete gltf.extensionsUsed;
const chunk=Buffer.from(JSON.stringify(gltf));
src.fill(32,20,stop);chunk.copy(src,20);
const model=await new GLTFLoader().parseAsync(src.buffer.slice(src.byteOffset,src.byteOffset+src.byteLength),'');
model.scene.updateMatrixWorld(true);
const parts=[];
model.scene.traverse(obj=>{if(obj.isSkinnedMesh)parts.push(dress(obj))});
const floor=Math.min(...parts.map(p=>p.geometry.boundingBox.min.y));
for(const p of parts)p.geometry.translate(0,.003-floor,0);
const actor=await createActor(new T.Scene(),null,{uniforms:{}});
actor.student=()=>id;actor.communication={};
const r=actor.rig,sk=actor.root.children[0].skeleton;
const vehicle={root:new T.Group(),style:'suv'};
Object.assign(vehicle,leftDoor(vehicle.root));

const dir=new URL('./',import.meta.url);
const out=fs.openSync(new URL('driver.dat.tmp',dir),'w');
const emit=v=>fs.writeSync(out,Buffer.from(v.buffer,v.byteOffset,v.byteLength));
const uint=(...v)=>emit(Uint32Array.from(v));
const real=(...v)=>emit(Float32Array.from(v));
const body=actor.root.children[0],A=new T.Vector3(),B=new T.Vector3(),H=new T.Vector3();
const reset=()=>{actor.root.position.set(0,0,0);actor.root.rotation.set(0,0,0);actor.root.scale.setScalar(1);actor.update(0);actor.releaseBelt?.()};
const person=actor.root;
const info={student:id,source:'assets/cast/'+id+'.glb.bin',samples:{},parts:[],duration,styles:[]};
const master=sitBehindWheel(actor,vehicle,duration,()=>0,0,0);
const harness=person.getObjectByName('Shoulder and lap webbing');
assert(harness.geometry?.attributes.position.count===294);
const buckle=person.getObjectByName('Passenger • buckle tongue');
const strips=[harness,buckle,...buckle.children];
const rigs=parts.map((p,i)=>({...p,index:i,skin:true})).concat(strips.map((o,i)=>({name:o.name||'Latch',index:i+4,skin:false,geometry:o.geometry,object:o})));
const total=rigs.reduce((s,p)=>s+p.geometry.attributes.position.count,0);
const idle=96,walk=36,run=30,jump=24,board=127,grip=49,each=2*board+grip;
const stride=idle+walk+run+jump+3*each;
uint(0x37305244,rigs.length,total,stride);
for(const p of rigs){
 const g=p.geometry,attrs=g.attributes,n=attrs.position.count;
 const {skinWeight:W,skinIndex:I,position:P,normal:N}=attrs;
 const uv=attrs.uv?.array||new Float32Array(2*n);
 const ix=g.index.array;
 assert.equal(uv.length,2*n);
 uint(n,ix.length);
 emit(Float32Array.from(uv));
 // Source right-handed Y-up -> UE left-handed Z-up. Outward normals retained.
 emit(Uint32Array.from(ix));
 if(p.skin)fs.writeFileSync(new URL('map-'+p.index+'.webp',dir),images[gltf.meshes[p.index].primitives[0].material]);
 info.parts.push({name:p.name,n,faces:ix.length/3,alpha:p.material?.alphaTest||0});
 if(!p.skin) continue;
 // Precompute the joint-weighted input vectors. Skin at fixed time intervals
 // on the same refitted vertex ordering the browser uses.
 const refs=new Float32Array(n*4*8);
 for(let v=0;v<n;v++){
   for(let j=0;j<4;j++){
     const k=(v*4+j)*8,w=W.getComponent(v,j);
     refs.set([I.getComponent(v,j)*16,w,w*P.getX(v),w*P.getY(v),w*P.getZ(v),w*N.getX(v),w*N.getY(v),w*N.getZ(v)],k);
   }
 }
 p.src=refs;
}
const buf=new Float32Array(total*6);
let frame=0,reach=0,leg=0;
function record(photo=null){
 person.updateMatrixWorld(true);sk.update();
 r.head.getWorldPosition(H);r.hip.getWorldPosition(A);
 const belts=!!(photo&&harness.parent.visible);
 real(photo?.door||0,Number(belts),-A.z*100,A.x*100,A.y*100,-H.z*100,H.x*100,H.y*100);
 const m=sk.boneMatrices;
 let offset=0,sole=1000,top=-1000;
 for(const p of rigs){
   const {position:P,normal:N}=p.geometry.attributes;
   if(!p.skin){
     for(let i=0;i<P.count;i++){
       A.fromBufferAttribute(P,i).applyMatrix4(p.object.matrixWorld);
       B.fromBufferAttribute(N,i).transformDirection(p.object.matrixWorld);
       if(!belts){A.set(0,0,0);B.set(0,1,0)}
       buf.set([-A.z*100,A.x*100,A.y*100,-B.z,B.x,B.y],offset);
       offset+=6;
     }
     continue;
   }
   const q=p.src;
   for(let i=0;i<P.count;i++){
     let x=0,y=0,z=0,a=0,b=0,c=0;
     for(let k=i*32;k<(i+1)*32;k+=8){
       const w=q[k+1];if(!w)continue;
       const j=q[k],u=q[k+2],v=q[k+3],r=q[k+4],s=q[k+5],t=q[k+6],l=q[k+7];
       x+=m[j]*u+m[j+4]*v+m[j+8]*r+m[j+12]*w;
       y+=m[j+1]*u+m[j+5]*v+m[j+9]*r+m[j+13]*w;
       z+=m[j+2]*u+m[j+6]*v+m[j+10]*r+m[j+14]*w;
       a+=m[j]*s+m[j+4]*t+m[j+8]*l;
       b+=m[j+1]*s+m[j+5]*t+m[j+9]*l;
       c+=m[j+2]*s+m[j+6]*t+m[j+10]*l;
     }
     const norm=1/Math.max(.001,Math.hypot(a,b,c));
     buf[offset++]=-z*100;buf[offset++]=x*100;buf[offset++]=y*100;
     buf[offset++]=-c*norm;buf[offset++]=a*norm;buf[offset++]=b*norm;
     sole=Math.min(sole,y*100);top=Math.max(top,y*100);
   }
 }
 if(!photo)for(let i=0;i<5403;i++)buf[6*i+2]-=sole;
 assert.equal(offset,buf.length);assert(buf.every(Number.isFinite));
 if(photo){
   reach=Math.max(reach,photo.reach);leg=Math.max(leg,photo.legStretch);
 }
 if(!photo&&frame%36===0||photo&&frame%21===0){
   info.samples[frame]={door:photo?.door,sole,top,head:H.toArray()};
 }
 emit(buf);frame++;
}
for(const [v,n] of [[0,idle],[1.58,walk],[5.2,run],[3.4,jump]]){
 reset();
 const dt=v===0?1/30:2*Math.min(1.97,.41+.225*v)/(v*n);
 for(let k=0;k<n*3;k++){
   actor.update(dt,v,v!==3.4);
   if(k>=n*2) record();
 }
}
for(const style of ['estate','suv','sport']){
 vehicle.style=style;
 info.styles.push({style,start:frame});
 for(const leaving of [false,true]){
   reset();
   for(let j=0;j<board;j++){
     const f=j/(board-1),clock=duration*f,u=f*2*Math.PI;
     const t=leaving?Math.max(0,duration-clock+.153*Math.sin(u)+.043*Math.sin(2*u)):clock;
     const check=leaving?.72*T.MathUtils.smoothstep(clock,0,.34)*(1-T.MathUtils.smoothstep(clock,.52,1.28)):0;
     const s=sitBehindWheel(actor,vehicle,t,()=>-.024,0,clock,()=>{},leaving?{check}:null);
     record(s);
   }
 }
 for(let j=0;j<grip;j++){
   const steer=(j/(grip-1)*2-1)*.575;
   const s=sitBehindWheel(actor,vehicle,duration,()=>0,steer,4.18,null,{pitch:0,side:0});
   record(s);
 }
}
assert.equal(frame,stride);
fs.closeSync(out);
Object.assign(info,{frame,total,idle,walk,run,jump,board,grip,reach,leg});
fs.writeFileSync(new URL('driver.json',dir),JSON.stringify(info,null,2));
fs.renameSync(new URL('driver.dat.tmp',dir),new URL('driver.dat',dir));
console.log('Driver •',id,frame,total,'reach residual',reach,'leg residual',leg);
