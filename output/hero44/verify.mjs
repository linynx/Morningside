// Run from the project directory after the UE walking, portrait and drive runs.
import {readFileSync,writeFileSync,statSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {strict as assert} from 'node:assert';
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const read=p=>readFileSync(p,'utf8'), load=p=>JSON.parse(read(p));
const logs=['face','walk','drive'].map(key=>{
 const s=read(key+'.log');
 assert(s.includes('Denim43 covered leg material installed'),key);
 assert(s.includes('Hero42 ready=BP_MC_Lin_C')&&s.includes('Face43 installed mesh=SKM_MC_Lin_FaceMesh')&&s.includes('Denim43 fitted')&&s.includes('Driver43 ready mesh=SKM_MC_Lin_BodyMesh'),key);
 assert(!/Fatal error|Assertion failed|Hero42 cannot load|Failed to compile Material|Blueprint Runtime Error|Ensure condition failed|LogTemp: Error:/.test(s),'check runtime logs '+key);
 return s;
});
assert(statSync('face/test.png').size>50000);
const walking=load('walk/motion.json');
assert(walking.peakHeadGap_cm<.5&&walking.grounded>=walking.n-1);
const drive=logs[2],states=[...drive.matchAll(/Driver43 stage=(\d).*?reachCM L=(\S+) R=(\S+) ankleCM L=(\S+) R=(\S+) .*?scale=V\(X=(\S+), Y=(\S+), Z=([^)]+)\) eye=(\d)/g)];
const modes=[...new Set(states.map(m=>Number(m[1])))];
// A stationary car enters and leaves state 4 in the same control tick.
assert.deepEqual(modes.filter(m=>m!==4),[2,3,5]);
assert(modes.every(m=>[2,3,4,5].includes(m)));
assert.match(drive,/Drive37 seated after[^]*Drive37 braking complete, safe standing area[^]*Driver43 stage=5[^]*Drive37 landed [^\n]+pawn collision 1/);
assert(!drive.includes('Drive37 exit blocked'));
assert(states.some(m=>m[9]==='1')&&states.some(m=>m[9]==='0'));
assert(states.every(m=>m.slice(6,9).every(x=>+x===1)));
assert(drive.includes('Driver43 restored on-foot rig')&&drive.includes('entries=1 exits=1'));
const errors=states.flatMap(m=>m.slice(2,6).map(Number));
const face=[...logs[1].matchAll(/Face43 t=\S+ lod=\d+ speed=\S+ headGap=(\S+) blink=([^,]+),.*?lidCM=(\S+)/g)];
const opened=Math.max(...face.map(m=>+m[3])),closed=Math.min(...face.map(m=>+m[3]));
assert(face.length>10&&opened-closed>.27);
const crowd=logs.map(s=>{
 const hits=[...s.matchAll(/Crowd44 i=(\d+) hit=(\d+)/g)];
 assert.equal(new Set(hits.map(m=>m[1])).size,14);
 assert(hits.every(m=>m[2]==='1'));
 return hits.length;
});
const output={runtime:'UE 5.8 Mac -game Metal offscreen',name:'MC_Lin',source:'Bo/Aoi/Aera/Mateo',groom:'Hair_S_SideSweptFringe',face:{samples:face.length,opened,closed,peakGapCm:Math.max(...face.map(m=>+m[1]))},walking:{...walking,records:undefined},vehicle:{modes,frames:+drive.match(/Drive37 proof end frames=(\d+)/)[1],samples:states.length,entered:1,exited:1,scale:1,maxSolverErrorCm:Math.max(...errors)},crowd,files:{}};
for(const s of ['Campus/Content/MetaHumans/MC_Lin/BP_MC_Lin.uasset','Campus/Content/MetaHumans/MC_Lin/Grooms/Hair_S_SideSweptFringe_Binding.uasset','Studio/Content/Hero/MC_Lin.uasset','Campus/Binaries/Mac/libUnrealEditor-Morningside.dylib','Campus/Content/Movement/Board43.bin','Campus/Content/Movement/HeroShoes.bin','Campus/Content/Movement/Denim43.bin','Campus/Content/Movement/MI_CampusSleeves.uasset','face/test.png','drive/still-2-0218.png','walk/hero-02.png','../ue-cathedral36/scene.json','../ue-cathedral36/district.dat','../ue-drive37/driver.dat','../ue-park38/forest.dat','../ue-dusk39/close/sync.json']){
 output.files[s]=createHash('sha256').update(readFileSync(s)).digest('hex');
}
const report=JSON.stringify(output,null,2)+'\n';
if(process.argv.includes('--check'))assert.equal(read('verified.json'),report);
else writeFileSync('verified.json',report);
console.log({...output,files:Object.keys(output.files).length});
