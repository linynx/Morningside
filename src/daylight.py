"""Precompute indirect illumination using src/skylight.cpp. No ray tracing on the client."""
import gzip
import json
import struct
import subprocess
import sys
from pathlib import Path
import numpy as np

cache = Path("output/irradiance")
cache.mkdir(exist_ok=True)
# Cell corner in east/north/up, spacing in m, counts in each axis.
# All dimensions <= 256 (guaranteed minimum WebGL 2 3D texture limit).
regions = [
    ((-180, -225, -12), 3., (188, 248, 32)),
    ((-114, -119, -3.15), 1.05, (220, 250, 48)),
    ((-32, 43, -.8), .40, (160, 218, 112)),
    ((-29, -124, 3.2), .23, (252, 78, 64)),
    ((-119, 160, -11.), 1.1, (220, 142, 48)),
    ((108, -9, -4.), .87, (220, 206, 56)),
]

def bake(scene, dest):
    engine = cache / "solve"
    subprocess.run(["clang++", "-O3", "-ffast-math", "-std=c++17", "src/skylight.cpp", "-o", engine],check=True)
    parts = []
    for mesh in scene["meshes"]:
        name, mat = mesh["name"], mesh["material"]
        if name in ("Garden • Fallen leaves","Garden • Chains","Low • Alma Mater") or name.startswith("People"): continue
        verts = np.array(mesh['vertices'], dtype='f').reshape(-1,3)
        if not len(verts): continue
        color = (np.array(scene["materials"][mat],dtype='f')/255)**2.2
        tree = "Crowns" in name
        op = .19 if tree else 1.
        source = (0,0,0)
        if mat in ('Glow','Lamp','Columbia_Opal'):
            source = (9.7,5.87,2.63) if mat=='Lamp' else (2.9,1.89,.86)
        if mat=='Columbia_Transom' and name.startswith("Low •"):
            source = (2.65,2.77,2.9)
        if mat=='Glass4' and name=='Butler Library • Level 3':
            source = (.68,.77,.91)
        if mat=='Columbia_Parchment':
            source=(1.55,1.26,.80)
        idx=np.array(mesh['indices'],dtype='i').reshape(-1,3)
        t=verts[idx]
        if not any(source):
            # Discard sub-resolution faces except narrow emissive frames.
            axes=np.ptp(t,axis=1)
            t=t[np.max(axes,axis=1)>.16]
        if len(t)==0:continue
        parts.append((t,color,source,op,verts.min(0),verts.max(0),name,mat))
    tri=cache/'triangles.raw'
    cubes=[]
    manifest=[]
    for num,(origin,pitch,dims) in enumerate(regions):
        limit=np.array(origin)+pitch*np.array(dims)
        with tri.open('wb') as f:
            f.write(struct.pack('<3i4f',*dims,pitch,*origin))
            for t,color,source,op,mn,mx,name,mat in parts:
                if (mx<origin).any() or (mn>limit).any():continue
                if pitch>=1. and not any(source) and ' • Level ' in name and mat not in ['Panel','Floor','Terrazzo','Carpet']:continue
                if num==3 and mat=='Glass4' and name.startswith('Butler Library • Level'):
                    source=(.68,.77,.91)
                a=np.empty((len(t),16),dtype='<f4')
                a[:,:9]=t.reshape(-1,9)
                a[:,9:12]=color*.80
                a[:,12:15]=np.array(source)*min(1.,.37/pitch) if mat not in ('Columbia_Transom','Glass4') else source
                a[:,15]=op
                a.tofile(f)
        file=cache/f"grid{num}.raw"
        subprocess.run([engine,tri,file],check=True)
        raw=file.read_bytes()
        count=int(np.prod(dims))
        assert len(raw)==count*2
        # Second 30-direction solve, without daylight or window daylight.
        # Keep the existing four WebGL samplers. The alpha channel stores
        # emitter-only sqrt radiance to preserve dim bounce at the horizon.
        a=np.memmap(tri,dtype='<f4',mode='r+',offset=28).reshape(-1,16)
        # Window transmittance sources are blue-biased. Artificial sources
        # in this model (desk lamps, pendants and opal) are warm.
        a[a[:,14]>a[:,12],12:15]=0
        a.flush()
        del a
        emission=cache/f"emitters{num}.raw"
        subprocess.run([engine,'--emitters',tri,emission],check=True)
        lamps=emission.read_bytes()[:count]
        assert len(lamps)==count
        raw+=lamps
        packet=gzip.compress(raw,compresslevel=6,mtime=0)
        print(num,len(raw),len(packet),flush=True)
        cubes.append(packet)
        manifest.append([origin,pitch,dims,len(packet)])
    tri.unlink()
    data=json.dumps(manifest,separators=(',',':')).encode()
    (dest/'probes.bin').write_bytes(struct.pack("<I",len(data))+data+b''.join(cubes))

if __name__=="__main__":
    scene=json.loads(Path('output/scene.json').read_bytes())
    if '--refine' in sys.argv:
        from stonework import refine
        refine(scene)
    bake(scene,Path(sys.argv[1] if len(sys.argv)>1 else 'web/dist/assets'))
