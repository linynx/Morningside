import {readFile,writeFile,stat} from "node:fs/promises";
import {strict as assert} from "node:assert";
import {dirname,resolve} from "node:path";
import {fileURLToPath} from "node:url";
const dir=dirname(fileURLToPath(import.meta.url));
const suite=process.argv[2]??"walk";
const read=async file=>readFile(resolve(dir,file),"utf8");
const data=await read(suite+".log");
const lines=data.split("\n").filter(l=>l.includes("Hero42 t="));
assert(data.includes("Hero42 ready="));
assert(lines.length>14,lines.length);
const records=lines.map(line=>{
  const n=key=>+line.split(key+"=")[1].split(" ")[0];
  return {t:n('t'),state:line.split(' t=')[1].split(' ')[1],speed:n('speed'),headGap:n('headGap'),hand:n('dHand'),foot:n('dFoot'),faceRevision:n('faceRev'),bodyRevision:n('bodyRev'),floor:n('floor'),garment:line.split("cloth=")[1],world:line.split(' world=')[1].split(' floor=')[0]};
});
const hi=(rows,k)=>Math.max(...rows.map(o=>o[k]));
const phases=['idle','walk','run'].map(state=>{
  const set=records.filter(o=>o.state===state);
  assert(set.length>1);
  return {state,samples:set.length,speed_cm_s:hi(set,'speed'),maxHandChange_cm:hi(set,'hand'),maxFootChange_cm:hi(set,'foot')};
});
const info={phases,peakHeadGap_cm:hi(records.slice(1),'headGap'),grounded:records.filter(o=>o.floor).length,n:records.length,records};
await writeFile(resolve(dir,suite,"motion.json"),JSON.stringify(info,null,2));
console.log(suite,JSON.stringify({...info,records:undefined}));
for(let i=1;i<=6;i++)assert((await stat(resolve(dir,suite,'hero-0'+i+'.png'))).size>50000);
assert.equal(records.at(-1).state,'idle');
assert(phases[1].maxHandChange_cm>2&&phases[2].maxHandChange_cm>2);
assert(phases[1].maxFootChange_cm>8&&phases[2].maxFootChange_cm>8);
assert(!data.match(/Fatal error|Assertion failed|Hero42 cannot load|Failed to compile Material|Blueprint Runtime Error/));
