import json
import xml.etree.ElementTree as ET
from math import cos, radians, sin
from pathlib import Path

from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform

utm = Transformer.from_crs(4326, 32618, always_xy=True)
x0, y0 = utm.transform(-73.9626, 40.8075)
a = radians(28.22)


def project(lon, lat):
    x, y = utm.transform(lon, lat)
    u, v = x - x0, y - y0
    return round(u * cos(a) - v * sin(a) - 17.15, 3), round(u * sin(a) + v * cos(a), 3)


def polygons():
    for f in json.loads(Path("references/nyc.geojson").read_bytes())["features"]:
        props = f["properties"]
        for p in shape(f["geometry"]).geoms:
            p = transform(project, p)
            yield (
                int(props["doitt_id"]),
                p,
                round(float(props["height_roof"] or 0) * 0.3048, 1),
                round(float(props["ground_elevation"] or 0) * 0.3048, 1),
            )


if __name__ == "__main__":
    for k, p, h, z in sorted(polygons(), key=lambda v: -v[1].centroid.y):
        x, y = p.centroid.coords[0]
        if -140 < x < 330 and -260 < y < 265 and p.area > 25:
            print(
                k,
                f"{x:.1f} {y:.1f} {h:.1f} {z:.1f}",
                *[round(t, 1) for t in p.bounds],
                int(p.area),
            )
    for f in json.loads(Path("data/floors.json").read_bytes()):
        if f.get("lon"):
            print(f["name"], project(f["lon"], f["lat"]), f["stories_count"])


def osm():
    root = ET.parse("references/map.osm")
    pts = {}
    for node in root.iter("node"):
        p = project(float(node.get("lon")), float(node.get("lat")))
        pts[node.get("id")] = p
        tags = {t.get("k"): t.get("v") for t in node.findall("tag")}
        if tags:
            yield node.get("id"), tags, [p]
    for way in root.iter("way"):
        tags = {t.get("k"): t.get("v") for t in way.findall("tag")}
        ps = [pts[n.get("ref")] for n in way.findall("nd") if n.get("ref") in pts]
        if len(ps) >= 2:
            yield way.get("id"), tags, ps
