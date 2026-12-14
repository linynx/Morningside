// Independently decode transposed little-endian deltas in the shipped web asset.
// Compare every vertex coordinate and triangle corner against the native scene,
// not just the serialised metadata or the number of meshes.
export function crossCheck(assert,packet,scene,meta){
 const start=4+packet.readUInt32LE(0);
 const hdr=JSON.parse(packet.subarray(4,start).toString());
 const names=new Set(Object.keys(meta.sources));
 const parts=scene.meshes.filter(m=>names.has(m.name));
 let p=start,k=0,xyz=0,corners=0,glassFaces=0,extraGlass=0;
 function match(values,n,step,off,mul){
   let value=0;
   for(let i=0;i<n;i++){
     const a=p+i;
     const delta=packet[a]|(packet[a+n]<<8)|(packet[a+n*2]<<16)|(packet[a+n*3]<<24);
     value+=delta;
     assert(Math.abs(values[off+i*step]*mul-value)<1e-5);
   }
   p+=n*4;
 }
 for(const [name,batches] of hdr.batches) for(const [nv,ni,mat,solid] of batches){
    if(!names.has(name)){p+=(3*nv+ni)*4;continue}
    const m=parts[k++];
    assert.equal(m.name,name);
    assert.equal(m.indices.length,ni);
    assert.equal(m.vertices.length,nv*3);
    if(m.name==='Enclave • Entry glass'){assert.equal(m.collision,!!solid);glassFaces+=ni/3;if(!solid)extraGlass+=ni/3}
    else assert.equal(m.collision,!!solid);
    for(let j=0;j<3;j++)match(m.vertices,nv,3,j,1000);
    match(m.indices,ni,1,0,1);
    xyz+=nv*3;corners+=ni;
 }
 assert.equal(k,parts.length);
 assert.equal(xyz,meta.vertices*3);
 assert.equal(corners,Object.values(meta.sources).reduce((s,r)=>s+r.faces*3,0));
 assert.equal(p,start+hdr.meshBytes);
 assert.equal(glassFaces,meta.sources['Enclave • Entry glass'].faces);
 assert.equal(extraGlass,6);
 assert.equal(2*meta.native_entry_panes,meta.extra_solid_triangles);
 const baked=Buffer.concat(parts.map(m=>Buffer.from(m.sky36,'base64')));
 assert.equal(baked.length,meta.sky_visibility);
 assert(baked.equals(packet.subarray(p)));
 console.log('Verified',baked.length,'sky visibility samples');
 console.log('Verified all',xyz,'XYZ components and',corners,'triangle corners in',parts.length,'material batches');
}
