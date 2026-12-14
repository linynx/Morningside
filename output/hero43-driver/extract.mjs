// Run from this directory. Replays only the old rig constraints and reads
// the original character id from the matching motion bake, never meshes.
import {registerHooks} from 'node:module';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const root=new URL('../../web-cross36/.sites-checkout/dist/',import.meta.url);
registerHooks({resolve(s,c,next){return s==='three'?{url:new URL('three.module.min.js',root).href,shortCircuit:true}:next(s,c)}});
const T=await import('three');
const {createActor}=await import(new URL('actor.js',root));
const {sitBehindWheel,duration}=await import(new URL('boarding-pose.js',root));
const {leftDoor}=await import(new URL('left-door.js',root));
const meta=JSON.parse(fs.readFileSync('../ue-drive37/driver.json'));
const fd=fs.openSync('../ue-drive37/driver.dat','r');
const actor=await createActor(new T.Scene(),null,{uniforms:{}});
actor.student=()=>meta.student;actor.communication={};
const r=actor.rig,vehicle={root:new T.Group(),style:'suv'};
Object.assign(vehicle,leftDoor(vehicle.root));
const reset=()=>{actor.root.position.set(0,0,0);actor.root.rotation.set(0,0,0);actor.root.scale.setScalar(1);actor.update(0);actor.releaseBelt?.()};
const {frame,total,board,grip}=meta,oldStride=32+24*total,base=fs.fstatSync(fd).size-oldStride*frame;
const start=frame-3*(2*board+grip);
assert.equal(start,186);
const key=Buffer.alloc(32),track=[],metrics={frames:0,maxCM:0,maxDoor:0,degenerate:0,maxWristDelta:0};
const V=new T.Vector3(),Q=new T.Quaternion();
const pos=o=>{o.getWorldPosition(V);return [-V.z*100,V.x*100,V.y*100]};
const orientation=o=>{o.getWorldQuaternion(Q);return [Q.z,-Q.x,-Q.y,Q.w]};
const pole=(a,b,c)=>{
 const A=a.getWorldPosition(new T.Vector3()),B=b.getWorldPosition(new T.Vector3()),C=c.getWorldPosition(new T.Vector3());
 const direction=C.sub(A).normalize(),joint=B.sub(A);
 joint.addScaledVector(direction,-joint.dot(direction));
 if(joint.length()<1e-5)metrics.degenerate++;
 joint.normalize();return [-joint.z,joint.x,joint.y];
};
const capture=(s,t)=>{
 actor.root.updateMatrixWorld(true);
 const hip=pos(r.hip),head=pos(r.head);
 fs.readSync(fd,key,0,32,base+(start+metrics.frames)*oldStride);
 const residual=[...hip,...head].map((v,i)=>Math.abs(v-key.readFloatLE(i*4+8)));
 metrics.maxCM=Math.max(metrics.maxCM,...residual);
 metrics.maxDoor=Math.max(metrics.maxDoor,Math.abs(s.door-key.readFloatLE(0)));
 const data=[s.inside, ...orientation(actor.root), ...orientation(r.hip),...orientation(r.spine),...orientation(r.chest),...orientation(r.neck),...orientation(r.head)];
 for(const {arm,elbow,hand,knuckles,leg,knee,foot} of r.pairs){
   data.push(...pos(hand),...pole(arm,elbow,hand),...orientation(hand),...pos(foot),...pole(leg,knee,foot),...orientation(foot),
     Math.min(1,Math.max(0,(Math.abs(knuckles.rotation.z)-.131)/.99)));
 }
 assert.equal(data.length,67);
 assert(data.every(Number.isFinite));
 track.push(data);
 if(metrics.frames%303&&metrics.frames%303!==127&&metrics.frames%303!==254)for(const k of [25,46]){
   const p=track.at(-2);metrics.maxWristDelta=Math.max(metrics.maxWristDelta,Math.hypot(...[0,1,2].map(i=>p[k+i]-data[k+i])));
 }
 metrics.frames++;
};
sitBehindWheel(actor,vehicle,duration,()=>0,0,0);
for(const style of ['estate','suv','sport']){
 vehicle.style=style;
 for(const leaving of [false,true]){
   reset();
   for(let j=0;j<board;j++){
     const f=j/(board-1),clock=duration*f,u=f*2*Math.PI;
     const t=leaving?Math.max(0,duration-clock+.153*Math.sin(u)+.043*Math.sin(2*u)):clock;
     const check=leaving?.72*T.MathUtils.smoothstep(clock,0,.34)*(1-T.MathUtils.smoothstep(clock,.52,1.28)):0;
     capture(sitBehindWheel(actor,vehicle,t,()=>-.024,0,clock,()=>{},leaving?{check}:null),t);
   }
 }
 for(let j=0;j<grip;j++){
   const steer=(j/(grip-1)*2-1)*.575;
   capture(sitBehindWheel(actor,vehicle,duration,()=>0,steer,4.18,null,{pitch:0,side:0}),duration);
 }
}
fs.closeSync(fd);
console.log(metrics);
for(const i of [0,16,63,126,127,253,254+24])console.log(i,track[i].map(v=>v.toFixed(2)).join(' '));
assert.equal(metrics.frames,909);
assert(metrics.maxCM<1e-4 && metrics.maxDoor<1e-6 && !metrics.degenerate);
const header=Buffer.from(new Uint32Array([0x33484d44,1,909,67]).buffer);
const payload=Buffer.from(new Float32Array(track.flat()).buffer);
fs.writeFileSync('Campus/Content/Movement/Board43.bin',Buffer.concat([header,payload]));
fs.writeFileSync('metrics.json',JSON.stringify(metrics,null,2)+'\n');
