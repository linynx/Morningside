"""Compile driveable lane masks and the inverse local survey transform."""
from pathlib import Path
from math import sin, cos
import gzip,json,sys
import numpy as np
from PIL import Image,ImageDraw
from pyproj import Transformer
from gis import x0,y0,a,project
from survey_city import clip_streets,OUT

def grid():
    # Fit a second-order local representation of the inverse UTM transform.
    inv=Transformer.from_crs(32618,4326,always_xy=True)
    X,Y=np.meshgrid(np.linspace(-1024,1024,45),np.linspace(-1024,1024,45))
    x=X.ravel();y=Y.ravel()
    lon,lat=inv.transform(x0+(x+17.15)*cos(a)+y*sin(a),y0-(x+17.15)*sin(a)+y*cos(a))
    def terms(x,y):return np.column_stack([np.ones_like(x),x,y,x*x,x*y,y*y])
    coeff=np.linalg.lstsq(terms(x,y),np.column_stack([lat,lon]),rcond=None)[0]
    rng=np.random.default_rng(1754)
    u,v=rng.uniform(-1000,1000,(2,800))
    back=terms(u,v)@coeff
    d=np.array([project(lon,lat) for lat,lon in back])-np.column_stack([u,v])
    max_error=float(np.linalg.norm(d,axis=1).max())
    print('Projection round trip, worst error (m)',max_error)
    assert max_error<.004
    return coeff.T.tolist()

def write_mask(dest):
    scale=2
    road=Image.new('1',(4096,4096),0)
    draw=ImageDraw.Draw(road)
    def points(r):return [tuple(xy) for xy in np.round(np.array(r)*scale+2048).astype(int)]
    _,surfaces,_=json.loads(gzip.decompress((OUT/'skyline.bin').read_bytes()))
    for layer,rings,xy,ix in surfaces:
        if layer!=1:continue
        v=np.array(xy).reshape(-1,2)*.01
        for i,t in enumerate(rings):
            draw.polygon(points(v[(rings[i-1] if i else 0):t]),fill=int(i==0))
    scene=json.loads(Path('output/scene.json').read_bytes())
    clip_streets(scene)
    for m in scene['meshes']:
        if m['name']!='City • Streets' or m['material']!='Road':continue
        for box in np.array(m['vertices']).reshape(-1,8,3):
            draw.polygon(points(box[:4,:2]),fill=1)
    # Connect the two carriageways at the actual marked median breaks.
    for y in (-248,-168,-88,317):
        draw.rectangle(points([(-145,y-5),(-137,y+5)]),fill=1)
    binary=gzip.compress(road.tobytes(),compresslevel=8,mtime=0)
    (dest/'streets.bin').write_bytes(binary)
    (dest/'georef.json').write_text(json.dumps(grid(),separators=(',',':')))
    print('driving mask',len(binary))

if __name__=='__main__':write_mask(Path(sys.argv[1] if len(sys.argv)>1 else 'web/dist/assets'))
