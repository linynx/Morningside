"""Stepped floor plates constrained by 2014 NYC roof survey, in the web build.

A floor split is a modelling choice. No part of the aerial survey is a measured
internal room or floor. Use current outlines below the first setback. Above it
take the union of all higher surveyed roofs and intersect with the previous
slab, excluding detached equipment and small perimeter appendages.
"""
from itertools import pairwise
from pathlib import Path
import json,gzip
import numpy as np
import shapely as shp
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
import architecture as arch
import geom
from geom import poly,group,rod
from stonework import _capture

# Survey absolute elevations are tied to the campus datum for the northern
# plateau around Low (46.48 m at the foot of the building, 6 m local). East
# Campus has its own street datum. A small penthouse is not an entire floor.
# Each line: offset, finish level index (exclusive), roof threshold, material.
DATA={
 "East Campus":(41.5,[(4,49.9,'BrickBrown'),(7,58.5,'BrickBrown'),(24,102.9,'BrickBrown')], [109.4]),
 "Uris Hall":(40.5,[(7,60.3,'Band'),(12,82.7,'Grey')],[85.3,88.2]),
 "Mudd Building":(40.5,[(4,46.5,'Grey'),(14,83.7,'Grey'),(16,90.5,'Steel'),(19,102.4,'Steel')],[]),
 "Schapiro CEPSR":(40.5,[(10,78.0,'BrickRed'),(12,85.5,'BrickRed')],[88.9]),
 "Northwest Corner Building":(40.5,[(9,74.8,'Steel'),(14,105.3,'Steel')],[108.9]),
 "Fairchild Center":(40.5,[(10,77.4,'Grey'),(12,84.4,'Grey')],[]),
 "Schermerhorn Extension":(40.5,[(11,74.9,'BrickRed'),(13,80.8,'BrickRed')],[]),
 "Chandler Hall":(40.5,[(9,70.7,'BrickRed'),(11,75.8,'BrickRed')],[78.3]),
 # 2017 airborne returns showed an error of ~17.6 m on the previous
 # full parcel extrusion. Preserve entrance at z=6 and allow 2.85 m of
 # headroom at the podium. The first floor division is inferred.
 "John Jay Hall":(40.5,[(3,47.22,'BrickBrown'),(16,85.25,'BrickBrown')],[]),
 "Furnald Hall":(40.5,[(3,46.9,'BrickRed'),(11,71.33,'BrickRed')],[]),
 "Wallach Hall":(40.5,[(3,46.1,'BrickRed'),(11,71.06,'BrickRed')],[]),
 "Heyman Center":(40.5,[(4,57.79,'Band')],[]),
 "44 Morningside Drive":(40.5,[(7,59.1,'Brick')],[62.15]),
 "University Hall":(40.5,[(4,54.77,'Band')],[]),
 "Jerome Greene Hall":(40.5,[(4,49.35,'Band'),(5,53.4,'Grey'),(11,75.47,'Band')],[77.69]),
 "Kent Hall":(40.5,[(3,58.6,'BrickRed'),(5,71.8,'BrickRed')],[]),
}
# The Mudd street-level patch at 46.1 is at the elevation of the landing,
# not a 40 cm high storey. Keep the public floor open against its surveyed
# podium. One split falls at its raised campus entry.


def outline(p):
    return [[round(x,3),round(y,3)] for x,y in orient(p).exterior.coords[:-1]]

def upper(record,level,below):
    high=[Polygon([(x-.55,y+.75) for x,y,z in rings[0]]).buffer(0)
          for rings in record["RoofSurface"] if rings[0][0][2]>=level-.075]
    raw=shp.union_all(high)
    p=below.intersection(raw.buffer(.035,join_style=2).buffer(-.035,join_style=2))
    parts=[s for s in shp.get_parts(p) if s.geom_type=='Polygon']
    cap=max(parts,key=lambda s:s.area)
    assert cap.area>20 and cap.area>.89*p.area,(record['DOITT_ID'],level,cap.area,p.area)
    return Polygon(outline(Polygon(cap.exterior).simplify(.145)))

def build(b,record):
    name=b["name"];ref,steps,sheds=DATA[name]
    levels,entry=b["levels"],b["levels"].index(b["entry"])
    assert len(levels)==steps[-1][0]
    start=entry
    zs=b['z'][:entry+1]
    p=Polygon(b['polygon'])
    mass=[]
    for j,(end,z,material) in enumerate(steps):
        if j:p=upper(record,z,p)
        assert p.is_valid
        if end>start:
            zs.extend(round(float(t),3) for t in np.linspace(zs[-1],z-ref,end-start+1)[1:])
        mass.append((0 if j==0 else start,end,p,material))
        start=end
    if name=='Kent Hall':
        # Preserve the existing entrance-floor height and reserve the transition
        # below the pitched copper cap for the roof, not a phantom sixth storey.
        zs[2:]=[11.26,18.1,23.63,29.15]
    if name=='Chandler Hall':
        zs[8:]=[25.8,29.4,32.35,35.3]
    b['z']=zs
    b['survey_datum_m']=ref
    assert min(np.diff(zs))>2.45,(name,zs)
    b['level_polygons']=[]
    b.pop('residence_levels',None)
    b.pop('door',None)
    landings=[]
    for k,(left,right,p,material) in enumerate(mass):
        face=arch.front(b,p) if left<=entry<right else None
        group(name+" • Facade")
        lo=zs[left]-(.18 if not k else 0)
        cap=zs[right]
        rows=list(pairwise(zs[max(entry,left):right+1]))
        for e in arch.edges(p):
            door=left<=entry<right and abs(e.x-face.x)+abs(e.y-face.y)<.015
            arch.wall(e,b,lo,cap,rows,material,door)
        for j in range(left,right):
            group(name+" • Level "+levels[j])
            # A first slab on a narrower storey is also the terrace roof below.
            slab=mass[k-1][2] if k and j==left else p
            poly('Terrazzo' if j==entry else 'Floor',slab,zs[j]-.19,.19,True)
            if k and j==left:
                # The terrace is exterior even when interior LOD is hidden.
                group(name+" • Facade")
                poly('Roof',slab.difference(p.buffer(.05)),zs[j]+.007,0.)
                for e in arch.edges(slab):
                    e.block("Band",0,-.059,zs[j]+.104,e.w,.19,.205)
                group(name+" • Level "+levels[j])
            dest=arch.inside(b,p,j,zs[j],zs[j+1])
            b['level_polygons'].append(outline(p))
            landings.append(dest)
    assert 'door' in b
    group(name+" • Roof")
    poly("Roof",p,zs[-1]-.19,.19,True)
    if name=='Kent Hall':arch.roof(b,p,zs[-1])
    last=zs[-1]
    for peak in sheds:
        q=upper(record,peak,p)
        h=peak-ref-last
        assert h>.5
        poly("Grey",q,last,h,True)
        poly("Roof",q,peak-ref,.024)
        for e in arch.edges(q):
            if e.w>3.4:
                e.block("Metal",0,.018,last+.57*h,min(5.,e.w-.5),.04,min(1.4,h*.65))
                for row in range(6):
                    e.block("Steel",0,.055,last+.57*h+(row-2.5)*.14,min(5.,e.w-.5),.105,.031)
        p=q;last=peak-ref
    if name=='University Hall':
        for f in record['RoofSurface']:
            z=f[0][0][2]-ref
            if not (16<z<16.5):continue
            cap=Polygon([(x-.55,y+.75) for x,y,_ in f[0]]).buffer(0).intersection(p)
            if cap.area>10:
                poly('Grey',cap,last,z-last,True)
                poly('Roof',cap,z,.02)
    if name=='Jerome Greene Hall':
        for f in record['RoofSurface']:
            z=f[0][0][2]-ref
            if z<40:continue
            cap=Polygon([(x-.55,y+.75) for x,y,_ in f[0]]).buffer(0).intersection(p)
            if cap.area<1:continue
            poly('Steel',cap,last,z-last,True)
            poly('Roof',cap,z,.021)
    return landings

def refine(scene):
    rec=json.loads(gzip.decompress(Path("output/survey/campus-2014.json.gz").read_bytes()))
    state=arch.rnd.getstate()
    arch.rnd.seed(2014)
    try:
        with _capture() as blocks:
            landings={}
            for b in scene['buildings']:
                if b['name'] in DATA:
                    for row in build(b,rec[str(b['city_id'])]):
                        landings[row['name']]=row
            scene['meshes']=[m for m in scene['meshes'] if m['name'].partition(' • ')[0] not in DATA]
            scene['meshes'].extend(blocks.values())
            scene['spawns']=[landings.get(s['name'],s) for s in scene['spawns']]
            assert sum(s in landings for s in (r['name'] for r in scene['spawns']))==len(landings)
    finally:
        arch.rnd.setstate(state)
    return scene
