"""Build the web neighborhood extension from NYC OTI planimetric layers.

Run from the morningside project root using uv run --frozen python src/survey_city.py.
Pass --download to refresh the four public extracts. The existing city mesh and
campus blocks remain authoritative inside their own footprints.
"""
from __future__ import annotations

import gzip
import json
import sys
from collections import Counter
from hashlib import sha256
from math import cos, sin
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import mapbox_earcut as earcut
import numpy as np
import shapely as shp
from shapely.geometry import Polygon, box, shape
from shapely.geometry.polygon import orient

from gis import a, utm, x0, y0, polygons

OUT = Path("output/survey")
OUT.mkdir(exist_ok=True, parents=True)
DATASETS = {
    "outer": "5zhs-2jue",
    "roadbed": "i36f-5ih7",
    "parks": "y6ja-fw4f",
    "water": "pjs3-c3z5",
}
EXTENT = box(-975, -925, 960, 992)
BASE = box(-690, -530, 690, 670)
CAMPUS = shp.union_all([box(-122, -162, 123, 306), box(145, 8, 292, 156)])
SOURCE = {}
def get_data(layer):
    path = OUT / (layer + ".geojson")
    query = {"$where": 'intersects(the_geom, "POLYGON((-73.974 40.798,-73.974 40.817,-73.950 40.817,-73.950 40.798,-73.974 40.798))")', "$limit": "10000"}
    if layer == "outer":
        query = {"$where": "within_box(the_geom,40.817,-73.974,40.798,-73.950)",
                 "$select": "the_geom,doitt_id,ground_elevation,height_roof,construction_year,feature_code,geom_source,bin,last_status_type",
                 "$limit": "10000", "$order": "doitt_id"}
    url = f"https://data.cityofnewyork.us/resource/{DATASETS[layer]}.geojson?" + urlencode(query)
    if "--download" in sys.argv:
        data = urlopen(url, timeout=150).read()
        assert 0 < len(json.loads(data)["features"]) < 10000
        path.write_bytes(data)
    raw = path.read_bytes()
    rows = json.loads(raw)["features"]
    SOURCE[layer] = dict(url=url, rows=len(rows), sha256=sha256(raw).hexdigest())
    return rows


def xy(coords):
    x, y = utm.transform(coords[:, 0], coords[:, 1])
    u, v = x - x0, y - y0
    return np.stack([u * cos(a) - v * sin(a) - 17.15, u * sin(a) + v * cos(a)], axis=1)


def features(layer):
    for f in get_data(layer):
        p = shp.transform(shape(f["geometry"]), xy)
        if not p.is_valid:
            p = shp.make_valid(p)
        if p.intersects(EXTENT):
            yield f["properties"], p.intersection(EXTENT)


def parts(p, min_area=0.1):
    if not p.is_empty and p.area >= min_area:
        if p.geom_type == "Polygon":
            yield orient(p, sign=1.0)
        elif hasattr(p, "geoms"):
            for q in p.geoms:
                yield from parts(q, min_area)


# The original artwork uses straight rectangular streets. Stop the painted
# east-west streets short of each park and retain the central lanes only where
# the OTI roadbed supports a through street. For 118th west of Broadway there
# is no cross street, and 121st does not form a through street at all. The
# outer intersections and the *curved* Morningside Drive come from OTI.
SPANS = {
    -248: [(-320,283)],
    -168: [(-328,283)],
    -88: [(-328,-155),(141,283)],
    -2: [(-296,-176),(141,283)],
    163: [(141,283)],
    242: [(141,283)],
    317: [(-310,273)],
}

def clip_streets(scene):
    """In-place adjustment, for web_export after loading output/scene.json."""
    for mesh in scene['meshes']:
        m = mesh['material']
        if mesh['name'] != 'City • Streets' or m not in ('Road','Ivory','Lane'):
            continue
        v = np.asarray(mesh['vertices'],dtype=float).reshape((-1,8,3))
        f = np.asarray(mesh['indices'],dtype=int).reshape((-1,36))
        assert len(v)==len(f)
        local = f - np.arange(len(v))[:,None]*8
        assert local.min()>=0 and local.max()<8
        valid = np.ones(len(v),dtype=bool)
        for n,verts in enumerate(v):
            x,y,z=verts.mean(axis=0)
            w,d,_=np.ptp(verts,axis=0)
            if m=='Ivory' and abs(w-.57)<.01: # painted zebra crossing
                cross=min([*SPANS,396],key=lambda h: abs(h-y))
                valid[n]=x<275 and cross!=396 and not (x<0 and cross==163)
            elif w<d:
                valid[n]=x<275 # Morningside Drive is curved
            else:
                spans=SPANS.get(round(y),[])
                x0,x1=verts[:,0].min(),verts[:,0].max()
                sliced=[(max(x0,a),min(x1,b)) for a,b in spans if min(x1,b)-max(x0,a)>.025]
                valid[n]=len(sliced)>0
                if sliced:
                    assert len(sliced)==1
                    verts[:,0]=np.clip(verts[:,0],*sliced[0])
        mesh['vertices']=v[valid].ravel().tolist()
        mesh['indices']=(local[valid]+np.arange(valid.sum())[:,None]*8).ravel().tolist()
    return scene


def existing():
    bs = json.loads(Path("data/plan.json").read_bytes())
    ids = {b["city_id"] for b in bs}
    blocked = [CAMPUS] + [Polygon(b["polygon"]) for b in bs]
    # Keep these selection rules synchronized with landscape.context().
    neighbors = set()
    for k, p, h, z in polygons():
        x, y = p.centroid.coords[0]
        if k in ids or h < 6 or p.area < 68 or not (-360 < x < 429 and -329 < y < 495):
            continue
        if -122 < x < 123 and -162 < y < 306 or 145 < x < 292 and 8 < y < 156:
            continue
        neighbors.add(k)
        blocked.append(p.simplify(0.82))
    # landscape.roads() intentionally straightens the street network for game play.
    roads = [box(x - w/2, -360, x + w/2, 500) for x,w in [(-132,12),(-150,12),(133,17)]]
    roads += [box(-156, -360, -126, 500)]
    for y,spans in SPANS.items():
        for left,right in spans:
            roads.append(box(left, y-5, right, y+5))
    return ids, neighbors, shp.union_all(blocked), shp.union_all(roads)


def flatten(p):
    coords = [v for ring in [p.exterior,*p.interiors] for v in list(ring.coords)[:-1]]
    rings = np.cumsum([len(r.coords)-1 for r in [p.exterior,*p.interiors]], dtype=np.uint32)
    pts = np.rint(np.array(coords) * 100).astype(np.int32)
    index = earcut.triangulate_int32(pts,rings).reshape(-1,3)
    # Catch mangled holes and missed roof polygons before compression.
    tri = pts[index].astype(np.float64)
    u, v = (tri[:,1] - tri[:,0]), (tri[:,2] - tri[:,0])
    area = np.sum(np.abs(u[:,0] * v[:,1] - u[:,1] * v[:,0])) / 20000
    if abs(area-p.area)>max(.05,p.area*.0003):
        raise ValueError(f"triangulation differs by {area-p.area}")
    return [rings.tolist(), pts.ravel().tolist(), index.ravel().tolist()]


def measure(p):
    return dict(area_m2=round(p.area,2),bounds=[round(n,2) for n in p.bounds])


def main():
    ids, old, built, old_roads = existing()
    road = shp.union_all([p.simplify(.16) for prop,p in features('roadbed')]).buffer(0)
    river = shp.union_all([p.simplify(.38) for prop,p in features('water')]).buffer(0)
    park = shp.union_all([p.simplify(.22) for prop,p in features('parks')
                          if prop["feat_code"] in ("4980","4985")]).buffer(0)
    keep_clear = shp.union_all([built,old_roads,road,river])
    mask = keep_clear.buffer(.11,quad_segs=2)
    shp.prepare(mask)
    walls, used, evidence, count, places = [],set(),[],Counter(),[]
    # Same local XY projection as the master. Disallow duplicate IDs, skybridges
    # and unmeasured buildings, and never substitute guessed heights.
    blocks = {}
    for props,p in sorted(features("outer"),key=lambda row: -int(row[0]["construction_year"] or 0)):
        k=int(props["doitt_id"])
        h=float(props["height_roof"] or 0)*.3048
        if k in ids or k in old:
            count["already_in_scene"]+=1
            continue
        if k in used or props["feature_code"] not in ("2100","5110") or h<2.5 or p.area<20:
            count["nonbuilding_or_small"]+=1
            continue
        if not EXTENT.buffer(-.1).contains(p):
            count["edge"]+=1
            continue
        # Most original survey vertices lie on party walls. Keep them, with
        # centimeter encoding. Clip against the game's reserved footprints.
        q = shp.set_precision(p,.01)
        if mask.intersects(q):
            q=q.difference(mask)
        q=shp.set_precision(q,.01)
        # Some city surveys overlap slightly at shared party walls. Give the
        # newer record priority. Buffer only the conflicting boundary by 3 cm.
        x,y,u,v=[int(c//64) for c in p.bounds]
        cells=[(i,j) for i in range(x,u+1) for j in range(y,v+1)]
        for j in sorted({i for cell in cells for i in blocks.get(cell,())}):
            prev=places[j]
            if q.intersects(prev) and shp.set_precision(q,0).intersection(shp.set_precision(prev,0)).area>1e-9:
                q=q.difference(prev.buffer(.03,quad_segs=2))
        if q.area < .9*p.area:
            count["conflict"]+=1
            continue
        year=int(props["construction_year"] or 0)
        meshes=list(parts(q,10))
        if not meshes:
            continue
        used.add(k)
        for b in meshes:
            for cell in cells:
                blocks.setdefault(cell,[]).append(len(places))
            walls.append([k,round(h*100),year,*flatten(b)])
            places.append(b)
        evidence.append(dict(id=k,year=year,roof_m=round(h,2),ground_m=round(float(props["ground_elevation"] or 0)*.3048,2),
                             source=props["geom_source"],source_area_m2=round(p.area,2),**measure(shp.union_all(meshes))))
    assert used.isdisjoint(old|ids)
    added=shp.union_all([shp.set_precision(p,0) for p in places])
    assert abs(sum(p.area for p in places)-added.area)<.001
    overlap=added.intersection(keep_clear).area
    assert overlap<.001,overlap
    # Don't paint over the campus, the existing road geometry or occupied lots.
    obstacles=shp.union_all([added,built,old_roads])
    road=road.difference(obstacles.buffer(.05,quad_segs=2))
    river=river.difference(shp.union_all([road,obstacles]).buffer(.05,quad_segs=2))
    park=shp.set_precision(park,.01).difference(shp.union_all([obstacles,road,river],grid_size=.01).buffer(.12,quad_segs=2).buffer(0))
    land=EXTENT.difference(BASE)
    surfaces = []
    for layer,geo in enumerate([land,road,river,park]):
        q=shp.set_precision(geo,.01)
        for p in parts(q,3):
            surfaces.append([layer,*flatten(p)])
    # Approximate a distant canopy inside mapped park lawns. Coordinates are
    # procedural, excluded from the measured building and survey layers.
    rng=np.random.default_rng(1754)
    crowns=[]
    inner=park.buffer(-5,quad_segs=2)
    shp.prepare(inner)
    for x in range(-650,720,14):
        for y in range(-840,880,14):
            a,b=np.rint((np.array([x,y])+rng.uniform(-4,4,2))*10).astype(int).tolist()
            if shp.contains_xy(inner,a*.1,b*.1) and rng.random()<.72:
                crowns.append([a,b,int(rng.integers(71,152)),int(rng.integers(7))])
    raw=json.dumps([walls,surfaces,crowns],separators=(",",":")).encode()
    compressed=gzip.compress(raw,compresslevel=8,mtime=0)
    (OUT/"skyline.bin").write_bytes(compressed)
    report=dict(old_neighbors=len(old),new_ids=len(used),new_pieces=len(walls),new_overlaps_m2=overlap,
                skipped=count,tree_proxies=len(crowns),polygons=len(surfaces),byte_length=len(compressed),
                road=measure(road),water=measure(river),park=measure(park))
    (OUT/"district.json").write_text(json.dumps(dict(summary=report,sources=SOURCE,records=evidence),ensure_ascii=False,indent=1))
    print(report)


if __name__=="__main__":
    main()
