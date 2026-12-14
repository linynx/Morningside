import {registerHooks} from 'node:module';
import {pathToFileURL} from 'node:url';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const root=pathToFileURL((process.env.WEB_DIST||'web-cross36/.sites-checkout/dist')+'/');
registerHooks({resolve(s,c,next){return s==='three'?{url:new URL('three.module.min.js',root).href,shortCircuit:true}:next(s,c)}});
const T=await import('three');

const {streetPeople}=await import(new URL('parkpeople.js',root));
const {streetPaths}=await import(new URL('pedestrians.js',root));
streetPeople({deck:true});
const paths=streetPaths.filter(p=>p.cross36).map(p=>{
 const samples=Math.ceil(p.total/.085);
 return {count:p.count,total:p.total,name:p.name,points:Array.from({length:samples},(_,i)=>{
   const {x,y,dx,dy}=p.sample(i*p.total/samples,0,{});
   return [100*y,100*x,dy,dx];
 })};
});
assert.equal(paths.reduce((a,p)=>a+p.count,0),25);
console.log(JSON.stringify(paths));
