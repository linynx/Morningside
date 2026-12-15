"""Match the six original exterior shells by city ID, including glazing.

The district batches faces by material rather than address. Rebuild the
selected IDs with the same exporter, then require each resulting triangle
to be present in the base scene before admitting a cut. No bounding-box
culling on adjacent / shared lots, including 30 Morningside Drive.
"""
from pathlib import Path
from collections import Counter
import gzip
import json
import re
import tempfile
import sys
import numpy as np

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
sys.path.insert(0,str(ROOT/"src"))
import district

PACKET=ROOT/"output/ue-cathedral36"
DEST=BASE/"Campus/Content/Amsterdam52"
IDS={1296263,722536,78844,58341,1269538,1269914}
TILE="District • Blocks / 0,-1"

def shell():
    subset=PACKET/"subset"
    rows=json.loads(gzip.decompress((subset/"shells.bin").read_bytes()))
    chosen=[a for a in rows if a[0] in IDS]
    if {a[0] for a in chosen}!=IDS: raise ValueError("Missing hospital buildings")
    with (PACKET/"district.dat").open("rb") as f:
        if f.read(4)!=b"MSD2": raise ValueError("Wrong grade grid")
        nx,ny,*_=np.fromfile(f,"<u4",4)
        f.seek(int(nx+ny)*2,1)
        h=np.fromfile(f,"<i2",int(nx*ny)).reshape(ny,nx)*.01
    scene=dict(meshes=[],district={})
    old=district.ASSETS
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        (folder/"shells.bin").write_bytes(gzip.compress(json.dumps(chosen).encode()))
        (folder/"fronts.json").write_bytes((subset/"fronts.json").read_bytes())
        try:
            district.ASSETS=folder
            district.blocks(scene,h)
        finally:
            district.ASSETS=old
    return scene["meshes"]


def triangles(mesh):
    xy=np.rint(np.array(mesh["vertices"]).reshape(-1,3)*1000).astype("<i4")
    return xy[np.array(mesh["indices"]).reshape(-1,3)]

def key(m):
    return m["material"],int(m["collision"])

def main():
    todo={key(m):Counter(f.tobytes() for f in triangles(m)) for m in shell()}
    data=(PACKET/"scene.json").read_bytes()
    records=[]
    for m in re.finditer(rb'\{"name":"'+re.escape(TILE.encode())+rb'","material":',data):
        base=json.loads(data[m.start():data.index(b'}',m.start())+1])
        k=key(base)
        if k not in todo:continue
        faces=triangles(base)
        mask=np.zeros(len(faces),np.uint8)
        needed=todo[k]
        for i,face in enumerate(faces):
            t=face.tobytes()
            if needed[t]:
                needed[t]-=1
                mask[i]=1
        if mask.any():
            records.append(dict(mat=k[0],solid=k[1],size=len(mask),remove=np.flatnonzero(mask).tolist()))
    missing={k:a.total() for k,a in todo.items() if a.total()}
    if missing:raise ValueError(f"Unmatched triangle count per batch {missing}")
    DEST.mkdir(exist_ok=True)
    (DEST/"Shells52.json").write_text(json.dumps(records,separators=(",",":"))+"\n")
    print("Original exterior faces matched",sum(len(a["remove"]) for a in records),"in",len(records),"batches")

if __name__=="__main__": main()
