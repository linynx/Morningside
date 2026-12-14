"""Test the browser packet at source points other than the encoded grid's
vertices, including the transition strips and the manually leveled areas.
This is fidelity to the raster, never an estimate of physical accuracy.
"""
import sys,json,gzip,struct,hashlib
from pathlib import Path
import numpy as np
from landform import XS,YS,sample,DATUM,HERE
dest=Path(sys.argv[1] if len(sys.argv)>1 else 'web/dist/assets')
asset=dest/'terrain.bin'
raw=gzip.decompress(asset.read_bytes())
pos=4+struct.unpack('<I',raw[:4])[0]
h=json.loads(raw[4:pos])
def read(n):
    global pos
    pos+=n*2
    return np.frombuffer(raw,'<i2',count=n,offset=pos-n*2)
assert np.array_equal(XS,read(h['nx'])) and np.array_equal(YS,read(h['ny']))
z=read(len(XS)*len(YS)).reshape(len(YS),len(XS)).cumsum(axis=1)*.01
assert np.allclose(z,np.load(HERE/'grade.npy'))
cover=np.frombuffer(raw,'u1',offset=pos).reshape(4096,1024)
def layer(x,y):
    i=np.rint(x*2).astype(int)+2048;j=np.rint(y*2).astype(int)+2048
    return (cover[j,i//4]>>(2*(i%4)))&3
def stats(X):
    A=np.abs(X)
    return dict(samples=int(X.size),abs_median=float(np.median(A)),mean_abs=float(A.mean()),p95=float(np.quantile(A,.95)),p99=float(np.quantile(A,.99)),max=float(A.max()))
dem=np.load('output/terrain-data/dem.npy')
valid=np.load('output/terrain-data/valid.npy')
# Evaluate every 1m source sample in the tiled area, excluding shared
# vertices and the water plane. Include the entire boundary between tiles.
errors={k:[] for k in ('all_land','padded_or_deck','exterior','road')}
for j in range(-924,992,64):
    x,y=np.meshgrid(np.arange(-976,960),np.arange(j,min(j+64,992)))
    sel=valid[y+950,x+1100] & (layer(x,y)!=3) & ~(np.isin(x,XS)&np.isin(y,YS))
    x=x[sel];y=y[sel]
    inside=np.zeros_like(x,dtype=bool)
    for a,b,c,d,f in h["holes"]:inside|=(x>=a)&(x<=c)&(y>=b)&(y<=d)
    delta=sample(z,x,y)+DATUM-dem[y+950,x+1100]
    for k,v in zip(errors,(delta,delta[inside],delta[~inside],delta[layer(x,y)==1])):
        errors[k].append(v)
out={k:stats(np.concatenate(v)) for k,v in errors.items()}
out['terrain_sha256']=hashlib.sha256(asset.read_bytes()).hexdigest()
out['main_lanes']=[]
for x in [-129.1,-152.8,129.4,136.4]:
    y=np.arange(-330,480,.25)
    zz=sample(z,x,y)
    assert np.all(layer(np.full_like(y,x),y)==1)
    out['main_lanes'].append(dict(x=x,low=float(np.min(zz)),high=float(np.max(zz)),max_grade=float(np.max(np.abs(np.diff(zz)))*4)))
print(json.dumps(out,indent=1))
(HERE/'accuracy.json').write_text(json.dumps(out,indent=2))
