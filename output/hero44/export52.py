"""Compress only the author-built blocks, signs and collision from -WriteStreet52."""
from pathlib import Path
import argparse
import gzip
import struct
import numpy as np

SOURCE = Path(__file__).resolve().parent / "Campus/Saved/Street52.raw"
FORMAT = np.dtype([("batch","u1"),("kind","u1"),("finish","u1"),("n","u1"),
                   ("rgba","u1",4),("p","<f4",(4,3))])


def packet(path):
    if not path.stat().st_size or path.stat().st_size % FORMAT.itemsize:
        raise ValueError("Bad face file")
    rows=np.fromfile(path,dtype=FORMAT)
    groups=sorted(set(map(int,rows["batch"])))
    if groups != [1,2,3,4,*range(8,40)] or not np.isin(rows["n"],[3,4]).all():
        raise ValueError(f"Incomplete capture {groups}")
    parts=[]
    for batch in groups:
        group=rows[rows["batch"]==batch]
        # Opaque and glass faces use separate draw calls. Collision surfaces
        # remain independent so hidden volumes never show in reflections.
        for kind in [0,1,2,4]:
            a=group[group["kind"]==kind]
            if not len(a): continue
            p=a["p"][:,:,[1,0,2]].astype('f8')*.01
            low=p.min(axis=(0,1))
            high=p.max(axis=(0,1))
            origin=np.round((low+high)*.5)
            # Use 1 mm in the core, relax only for very long perimeter groups.
            scale=min(1000,int(65530/max(.01,float(max(high-low))+1)))
            q=np.rint((p-origin)*scale)
            assert np.isfinite(p).all() and abs(q).max()<=32767
            tags=a["rgba"].copy()
            tags[:,3]=a["finish"]+(a["n"]==4)*128
            parts.append(struct.pack("<BBHI3f",batch,kind,scale,len(a),*origin)
                         +tags.tobytes()+q.astype("<i2").tobytes())
    out=b"MS52"+struct.pack("<I",len(parts))+b"".join(parts)
    blob=gzip.compress(out,compresslevel=8,mtime=0)
    if gzip.decompress(blob)!=out:raise ValueError("Compression")
    print(f"{len(rows)} faces, {len(parts)} groups, {len(blob):,} compressed bytes")
    return blob


if __name__=="__main__":
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("output",type=Path)
    args.add_argument("--source",type=Path,default=SOURCE)
    opt=args.parse_args()
    opt.output.write_bytes(packet(opt.source))
