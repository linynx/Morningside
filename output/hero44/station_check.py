"""Read-only check for 116 St–Columbia University's five sidewalk stairways.

Run uv run --frozen python -B output/hero44/station_check.py from the project.
--facts-only needs just the Python standard library and this file. Ordinary mode
also checks any cached survey and import files. --strict requires those files.
Distances are campus east, north and up in metres. MTA points indicate access,
not surveyed edges. LiDAR fits estimate lamp pairs and the back of each railing.
This does not measure the underground stair runs or test gameplay.
"""
from dataclasses import dataclass
import argparse
import gzip
import json
from math import dist
import mmap
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parent
MTA = "https://data.ny.gov/resource/i9wp-a4ja.json?station_id=307"
LIDAR = "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/laz/geoid18/9306/"
ROAD = "https://data.cityofnewyork.us/d/i36f-5ih7"


@dataclass(frozen=True)
class Stair:
    label: str
    entry: bool  # All five stairways permit exit in the MTA 2024 snapshot.
    wgs: tuple
    mta: tuple
    osm_id: int
    osm: tuple
    lamps: tuple  # Median E,N of returns in each of two separated high clusters.
    lip: tuple    # Chosen E,N and modeled ground height at their midpoint.
    back: float   # Median N of transverse high returns at the opposite end.

    def bounds(self):
        e, n, _ = self.lip
        return e-1.1, min(n, self.back), e+1.1, max(n, self.back)


# MTA Subway Entrances and Exits 2024, complex 307, GTFS 117, route 1.
# Cross-references from OpenStreetMap contributors, references/map.osm.
# Rounded measurements from NYC 2017 first returns via src/laser.py.
STAIRS = (
    Stair("Columbia S", True, (-73.9636063, 40.8081156), (-124.491, 18.812),
          3271250937, (-123.710, 16.542), ((-124.35, 17.80), (-122.44, 17.89)),
          (-123.40, 17.85, -.160), 22.45),
    Stair("Columbia N", True, (-73.9634977, 40.8082611), (-124.277, 37.380),
          3271250938, (-123.685, 37.250), ((-124.44, 36.64), (-122.54, 36.66)),
          (-123.48, 36.65, -.034), 31.67),
    Stair("Barnard S", True, (-73.9639636, 40.8082656), (-158.925, 18.826),
          3271250936, (-158.186, 18.815), ((-158.38, 17.75), (-156.68, 17.80)),
          (-157.55, 17.78, -.435), 22.49),
    Stair("Barnard N", True, (-73.9638543, 40.8084113), (-158.669, 37.443),
          3271250935, (-158.358, 37.437), ((-158.56, 36.79), (-156.62, 36.52)),
          (-157.59, 36.65, -.045), 31.72),
    Stair("Columbia exit", False, (-73.9640135, 40.8075562), (-124.553, -52.157),
          3271250939, (-123.874, -51.833), ((-124.43, -52.99), (-122.60, -53.24)),
          (-123.52, -53.12, -2.009), -57.47),
)


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def facts():
    check(len({s.osm_id for s in STAIRS}) == 5 and sum(s.entry for s in STAIRS) == 4,
          "Expected four bidirectional stairways and one exit")
    rows = {}
    for s, direction in zip(STAIRS, (1, -1, 1, -1, -1), strict=True):
        p = s.lip[:2]
        center = tuple((a+b)/2 for a, b in zip(*s.lamps))
        check(dist(p, center) < .03, s.label+" lamp midpoint")
        check(1.6 < dist(*s.lamps) < 2.1, s.label+" lamp separation")
        check(dist(p, s.mta) < 1.8 and dist(p, s.osm) < 1.4, s.label+" control points")
        check(4.2 < direction*(s.back-p[1]) < 5.1, s.label+" surface opening")
        check(s.entry == (p[1] > 0), s.label+" access")
        rows[s.label] = dict(lip=s.lip, back_n=s.back, down_n=direction, entry=s.entry,
                             exit=True, mta_offset=round(dist(p, s.mta), 3),
                             osm_offset=round(dist(p, s.osm), 3))
    return rows


def survey(rows, strict):
    import numpy as np
    import shapely as shp
    from shapely.geometry import box, shape
    sys.path.insert(0, str(ROOT/"src"))
    from gis import project, utm, x0, y0, a

    verified = []
    missing = []

    def available(*paths):
        absent = [str(p.relative_to(ROOT)) for p in paths if not p.is_file()]
        missing.extend(absent)
        check(not strict or not absent, "Missing "+str(absent))
        return not absent

    for s in STAIRS:
        check(project(*s.wgs) == s.mta, s.label+" projection")
    verified.append("MTA WGS84 projection")
    cache = OUT/"station48/survey/mta.json"
    if cache.is_file():
        raw = json.loads(cache.read_bytes())
        records = {(float(r["entrance_longitude"]), float(r["entrance_latitude"]),
                    r["entry_allowed"], r["exit_allowed"], r["entrance_type"],
                    r["station_id"], r["gtfs_stop_id"], r["daytime_routes"]) for r in raw}
        check(len(raw) == 5 and records == {
            (*s.wgs, "YES" if s.entry else "NO", "YES", "Stair", "307", "117", "1")
            for s in STAIRS}, "MTA extract differs")
        verified.append("MTA cached extract")
    osm = ROOT/"references/map.osm"
    if available(osm):
        from xml.etree import ElementTree as ET
        nodes = {int(n.get("id")): project(float(n.get("lon")), float(n.get("lat")))
                 for n in ET.parse(osm).iter("node")
                 if n.find("tag[@k='railway'][@v='subway_entrance']") is not None}
        for s in STAIRS:
            check(nodes.get(s.osm_id) == s.osm, s.label+" OSM")
        verified.append("OSM entrance coordinates")
    road = OUT/"street-trees/roadbed.geojson.gz"
    if available(road):
        def xy(coords):
            x, y = utm.transform(*coords.T)
            u, v = x-x0, y-y0
            return np.column_stack((u*np.cos(a)-v*np.sin(a)-17.15, u*np.sin(a)+v*np.cos(a)))
        zone = box(-165, -70, -115, 48)
        shapes = (shp.transform(shape(r["geometry"]), xy)
                  for r in json.loads(gzip.decompress(road.read_bytes()))["features"])
        roads = shp.union_all([g for g in shapes if g.intersects(zone)])
        for s in STAIRS:
            d = box(*s.bounds()).distance(roads)
            check(.2 < d < 1, s.label+" curb clearance")
            rows[s.label]["road_clearance"] = round(d, 3)
        verified.append("NYC roadbed vs 2.2 m outer width")
    dat = OUT/"ue-cathedral36/district.dat"
    cloud = OUT/"stone/samples.npz"
    if available(dat):
        with dat.open("rb") as f:
            check(f.read(4) == b"MSD2", "terrain version")
            nx, ny, *_ = np.fromfile(f, "<u4", count=4)
            ew = np.fromfile(f, "<i2", count=nx).astype(float)
            ns = np.fromfile(f, "<i2", count=ny).astype(float)
            z = np.fromfile(f, "<i2", count=nx*ny).reshape(ny, nx)/100

        def height(e, n):
            i, j = np.searchsorted(ew, e)-1, np.searchsorted(ns, n)-1
            u, v = (e-ew[i])/(ew[i+1]-ew[i]), (n-ns[j])/(ns[j+1]-ns[j])
            return np.where(u+v <= 1,
                            z[j,i]*(1-u-v)+z[j,i+1]*u+z[j+1,i]*v,
                            z[j+1,i+1]*(u+v-1)+z[j,i+1]*(1-v)+z[j+1,i]*(1-u))

        for s in STAIRS:
            e, n, h = s.lip
            check(abs(height(e, n)-h) < .015, s.label+" landing height")
            rows[s.label]["back_ground"] = round(float(height(e, s.back)), 3)
        verified.append("native district height")
        if available(cloud):
            with np.load(cloud) as data:
                p = data["points"]
                p = p[(p[:,0] > -164) & (p[:,0] < -117) & (p[:,1] > -70) & (p[:,1] < 51)]
            x, y, h = p.T
            dh = h-height(x, y)
            for s in STAIRS:
                e, n, _ = s.lip
                for side, control in zip((-1, 1), s.lamps):
                    m = ((abs(x-e-side*.89) < .55) & (abs(y-n) < .85) & (dh > 2.5) & (dh < 3.1))
                    check(m.any() and dist(np.median(p[m,:2], axis=0), control) < .2,
                          s.label+" paired lamp fit")
                m = ((abs(x-e) < 1.2) & (abs(y-s.back) < .85) & (dh > 1.75) & (dh < 2.55))
                check(m.any() and abs(np.median(y[m])-s.back) < .1, s.label+" rear sign fit")
            verified.append("2017 first returns")
    scene = OUT/"ue-cathedral36/scene.json"
    sync = OUT/"ue-dusk39/close/sync.json"
    if available(scene, sync):
        with sync.open("rb") as f:
            omit = set(json.loads(f.read(4096).split(b',"materials":')[0]+b'}')["omit"])
        counts = {s: 0 for s in STAIRS}
        for path in (scene, sync):
            with path.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
                marker = b'"meshes":['
                i = mm.find(marker)
                check(i >= 0, "scene layout")
                if path == scene:
                    district = json.loads(mm[:i-1]+b'}')["district"]
                    for s in STAIRS:
                        left, lo, right, hi = s.bounds()
                        for x, y, *_ in district["trees"]+[p[1:] for p in district["objects"]]:
                            check(not (left-.5 < x < right+.5 and lo-.5 < y < hi+.5),
                                  s.label+" nearby district prop")
                i += len(marker)
                while i >= 0:
                    end = mm.find(b'},{"name":', i)
                    mesh = json.loads(mm[i:end+1 if end >= 0 else len(mm)-2])
                    i = end+2 if end >= 0 else -1
                    if path == scene and mesh["name"] in omit:
                        continue
                    v = np.asarray(mesh["vertices"]).reshape(-1, 3)
                    if not len(v) or v[:,0].min() > -121 or v[:,0].max() < -160:
                        continue
                    t = v[np.asarray(mesh["indices"], dtype=int).reshape(-1,3)]
                    lower, upper = t.min(1), t.max(1)
                    for s in STAIRS:
                        left, lo, right, hi = s.bounds()
                        z = s.lip[2]
                        hit = ((lower < [right+.1, hi+.15, z+3]).all(1) &
                               (upper > [left-.1, lo-.15, z-.5]).all(1))
                        if hit.any():
                            check(mesh["name"].startswith("District • Terrain / ") and
                                  mesh["material"] == "Sidewalk" and mesh["collision"],
                                  s.label+" overlap with "+mesh["name"])
                            counts[s] += int(hit.sum())
        for s, count in counts.items():
            check(count > 0, s.label+" no sidewalk")
            rows[s.label]["sidewalk_triangle_boxes"] = count
        verified.append("native baseline triangle bounds and district prop centers")
    return verified, missing


if __name__ == "__main__":
    flags = argparse.ArgumentParser()
    mode = flags.add_mutually_exclusive_group()
    mode.add_argument("--facts-only", action="store_true")
    mode.add_argument("--strict", action="store_true")
    args = flags.parse_args()
    data = facts()
    verified, missing = ([], []) if args.facts_only else survey(data, args.strict)
    print(json.dumps(dict(station=307, gtfs="117", route="1", metres=data,
                          checks=["embedded access and lamp estimates", *verified],
                          unavailable=missing, sources=[MTA, LIDAR, ROAD]), indent=2))
