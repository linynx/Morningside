"""Prepare the native road mask, triangle heights and street centre lines."""
from __future__ import annotations

import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import struct

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / os.getenv('WEB_DIST', 'web/dist') / 'assets'
OUT = ROOT / 'output/ue-district'


def packet():
    raw = gzip.decompress((ASSETS/'terrain.bin').read_bytes())
    i = struct.unpack_from('<I', raw)[0] + 4
    meta = json.loads(raw[4:i])
    nx, ny = meta['nx'], meta['ny']
    assert (nx, ny) == (539, 601)
    axes = np.frombuffer(raw, '<i2', nx+ny, i)
    x, y = axes[:nx], axes[nx:]
    assert (np.diff(x)>0).all() and (np.diff(y)>0).all()
    h = np.frombuffer(raw, '<i2', nx*ny, i+axes.nbytes).reshape(ny,nx)
    z = h.cumsum(axis=1)
    assert z.min()>-32768 and z.max()<32768
    roads = gzip.decompress((ASSETS/'streets.bin').read_bytes())
    assert len(roads) == 4096*512
    # Keep the 1/2 m packed mask authoritative, do not widen roads to fit cars.
    cover = np.frombuffer(raw, 'u1', offset=i+axes.nbytes+h.nbytes)
    full = np.empty((len(cover),4),'u1')
    for k in range(4):
        full[:,k] = ((cover >> (k*2)) & 3) == 1
    assert np.packbits(full).tobytes()==roads

    graph = json.loads((ASSETS/'streets.json').read_bytes())
    names, points = graph['names'], graph['vertices']
    data = bytearray(struct.pack('<4sIIII',b'MSD2',nx,ny,len(names),len(graph['links'])))
    data += axes.tobytes() + z.astype('<i2').tobytes() + roads
    for name in names:
        label=name.encode('utf8')
        assert 0<len(label)<64
        data += label.ljust(64,b'\0')
    # Segments are in UE horizontal axes, in millimetres, preserving all source vertices.
    for a,b,k,_,_ in graph['links']:
        ax,ay = points[a]
        bx,by = points[b]
        data += struct.pack('<iiiiI',round(1000*ay),round(1000*ax),round(1000*by),round(1000*bx),k)
    return data,dict(roads=len(names),segments=len(graph['links']),nx=nx,ny=ny,
                     datum=meta['datum'],credit=graph['credit'])


if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    binary,stats=packet()
    stats['assets']=os.getenv('WEB_DIST', 'web/dist')
    stats['inputs']={f:sha256((ASSETS/f).read_bytes()).hexdigest()
                     for f in ['streets.bin','streets.json','terrain.bin']}
    stats['bytes']=len(binary)
    stats['sha256']=sha256(binary).hexdigest()
    scene = ROOT/'output/district/scene.json'
    if scene.exists():
        with scene.open('rb') as stream:
            import hashlib
            stats['scene_sha256']=hashlib.file_digest(stream,'sha256').hexdigest()
    (OUT/'district.dat').write_bytes(binary)
    (OUT/'input.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False))
    print(json.dumps(stats,ensure_ascii=False))
