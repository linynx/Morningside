import fs from 'node:fs';
const a=fs.readFileSync('Campus/Content/Movement/Board43.bin'),b=Buffer.from(a);
for(let j=0;j<3;j++){
 for(const [first,count] of [[0,127],[127,127],[254,49]]){
  const base=303*j+first;
  for(let k=0;k<count;k++){
   for(const axis of [28,49]){
    const dst=[0,0,0];
    for(let q=-6;q<=6;q++){
     const y=Math.max(0,Math.min(count-1,k+q)),w=Math.exp(-.5*(q/2.45)**2);
     for(let i=0;i<3;i++)dst[i]+=w*a.readFloatLE(16+268*(base+y)+(axis+i)*4);
    }
    if(axis===49 && count===127){
       // Shoulder-to-latch travel passes over the source arm axis. During
       // that narrow interval keep the elbow on its outboard side.
       const u=(k-(first?48.5:78.5))/5;
       const influence=Math.exp(-.5*u*u)*5.2;
       dst[0]+=influence;dst[1]+=influence*.5;
    }
    const n=Math.hypot(...dst);
    for(let i=0;i<3;i++)b.writeFloatLE(dst[i]/n,16+268*(base+k)+(axis+i)*4);
   }
  }
 }
}
fs.writeFileSync('Board43Smooth.bin',b);
