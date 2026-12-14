// Produce the native 113th St strip from the same JS height sampler used for
// the published world. Retain Float32 break lines, collision and diagonals.
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
export async function deck(scene,dir){
 const root=pathToFileURL(process.env.WEB_DIST+'/');
 const original=globalThis.fetch;
 globalThis.fetch=async x=>new Response(fs.readFileSync(new URL(x,root)));
 const city=await(await import(new URL('terrain.js',root))).readTerrain();
 globalThis.fetch=original;
 const {xs,ys,z,nx,ny}=city.deck;
 const k0=xs[0],k1=xs[nx-1],y0=ys[0],y1=ys[ny-1];
 assert.deepEqual([k0,k1,y0,y1,nx,ny],[146,328,-256,-242,183,19]);
 let removed=0;
 for(const m of scene.meshes){
  if(!m.name.startsWith('District • Terrain / '))continue;
  const p=m.vertices,ix=m.indices,keep=[];
  for(let j=0;j<ix.length;j+=3){
   const a=ix[j]*3,b=ix[j+1]*3,c=ix[j+2]*3;
   const e=(p[a]+p[b]+p[c])/3,n=(p[a+1]+p[b+1]+p[c+1])/3;
   if(e>=k0&&e<k1&&n>=y0&&n<y1){removed++;continue}
   keep.push(ix[j],ix[j+1],ix[j+2])
  }
  m.indices=keep;
 }
 assert(removed>1200);
 for(const t of scene.district.trees)if(t[0]>=k0&&t[0]<k1&&t[1]>=y0&&t[1]<y1)t[2]=city.height(t[0],t[1]);
 const make=(material,collision=true)=>({name:'West 113 • '+material,material,collision,vertices:[],indices:[]});
 const road=make('Road'),stone=make('Sidewalk'),skirt=make('Sidewalk',false);
 for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){
  const m=(j>=5&&j<=12)?road:stone;
  const w=m.vertices.length/3;
  for(const [h,v] of [[i,j],[i+1,j],[i,j+1],[i+1,j+1]])m.vertices.push(xs[h],ys[v],z[v*nx+h]);
  m.indices.push(w,w+1,w+2,w+1,w+3,w+2);
 }
 function edge(a,b){
  const w=skirt.vertices.length/3;
  for(const v of [a,b])for(const dh of [0,-.03])skirt.vertices.push(xs[v%nx],ys[Math.floor(v/nx)],z[v]+dh);
  skirt.indices.push(w,w+1,w+2,w+1,w+3,w+2);
 }
 for(let i=0;i<nx-1;i++){edge(i,i+1);edge(z.length-i-1,z.length-i-2)}
 for(let j=0;j<ny-1;j++){edge((j+1)*nx,j*nx);edge((j+1)*nx-1,(j+2)*nx-1)}
 scene.meshes.push(road,stone,skirt);
 const buf=Buffer.alloc(12+(nx+ny+nx*ny)*4);
 buf.write('113D');buf.writeUInt32LE(nx,4);buf.writeUInt32LE(ny,8);
 let cur=12;
 for(const a of [xs,ys,z])for(const val of a){buf.writeFloatLE(val,cur);cur+=4}
 fs.writeFileSync(dir+'district.dat.deck',buf);
 console.log('113th',removed,'retired triangles,',z.length,'breakline samples,',(road.indices.length+stone.indices.length)/3,'solid faces');
}
