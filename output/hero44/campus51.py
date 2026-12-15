"""Transfer the validated Broadway entry geometry into the Mac game.

The base file is a compact UE-exported JSON array with one flat object per
mesh. Keep the full district out of the patch. Only read the four source
groups the entrance builders edit, then retain the new architectural groups.
Run from the project root in the existing environment with uv run --frozen.
"""
import json
import os
from pathlib import Path
import re
import sys
from collections import Counter

import numpy as np

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
sys.path.insert(0,str(ROOT/"src"))
os.chdir(ROOT)
import bookstore28
import earl_gate28
import gatehouse28
import lerner_gate28

OUT=BASE/"Campus/Content/College51"
SOURCE=ROOT/"output/ue-cathedral36/scene.json"
OMIT=["Ground • Terraces","City • Broadway and Amsterdam","Earl Hall • Facade",
      "Alfred J. Lerner Hall • Broadway and campus wings",
      "Alfred J. Lerner Hall • Reveals","Alfred J. Lerner Hall • Through glass"]


def read():
    packet=SOURCE.read_bytes()
    header=packet.index(b'"meshes":')
    mats=json.JSONDecoder().raw_decode(packet[13:header].decode())[0]
    entries=[]
    for match in re.finditer(rb'\{"name":"([^"]+)","material":',packet[header:]):
        if match[1].decode() in OMIT:
            i=header+match.start()
            entries.append(json.loads(packet[i:packet.index(b'}',i)+1]))
    if {g["name"] for g in entries}!=set(OMIT):
        raise ValueError("Different mesh packet, check base campus")
    return dict(meshes=entries,materials=mats)


def build():
    scene=read()
    base=set(scene["materials"])
    removed=len(scene["meshes"])
    # The Mac base already cut the old windows and replaced the masonry
    # with a perforated copy. The web builders only know the uncut source.
    # Retire that second skin too, keeping the north and south returns.
    for m in scene["meshes"]:
        if m["name"] not in OMIT[-2:]:
            continue
        v=np.asarray(m["vertices"]).reshape(-1,3)
        f=np.asarray(m["indices"]).reshape(-1,3)
        xyz=v[f]
        front=(xyz[:,:,0].max(1)<-117.8)&(xyz[:,:,1].mean(1)<-93.72)&(xyz[:,:,1].mean(1)>-134.87)
        front&=(xyz[:,:,2].mean(1)<5.56)
        if front.any():
            if bookstore28._drop(m,v,f[~front]):
                m["indices"]=[]
    scene["meshes"]=[m for m in scene["meshes"] if len(m["indices"])]
    for stage in [earl_gate28,bookstore28,lerner_gate28,gatehouse28]:
        stage.refine(scene)
    counts=Counter()
    solid=0
    for m in scene["meshes"]:
        v=np.asarray(m["vertices"]).reshape(-1,3)
        f=np.asarray(m["indices"]).reshape(-1,3)
        if not np.isfinite(v).all() or f.min()<0 or f.max()>=len(v):
            raise ValueError("Bad geometry "+m['name'])
        if m["material"] not in scene["materials"]:
            raise ValueError("Unknown material "+m["material"])
        counts[m["name"]]+=len(f)
        solid+=len(f)*int(m["collision"])
    packet=dict(omit=OMIT,meshes=scene["meshes"],materials={
        k:v for k,v in scene["materials"].items() if k not in base})
    OUT.mkdir(exist_ok=True,parents=True)
    dest=OUT/"Gates51.json"
    dest.write_text(json.dumps(packet,separators=(",",":"),ensure_ascii=False,allow_nan=False))
    print(json.dumps(dict(replaced=removed,counts=counts,solid=solid,size=dest.stat().st_size),indent=2,ensure_ascii=False))


if __name__=="__main__":
    build()
