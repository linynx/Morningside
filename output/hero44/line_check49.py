"""Offline evidence for the 1 train section in the native district.

uv run --frozen python -B output/hero44/line_check49.py [--strict | --facts-only]

--facts-only uses only Python, the embedded controls and the native source.
Default checks any available local sources. --strict requires all local datasets.
Street positions are estimates from first returns on both globe lamps and the
rear sign. Underground grade, widths and depths are design assumptions. These
checks compare modelled surfaces, not survey measurements below the street.
"""
import argparse
import json
from math import dist, hypot
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
NATIVE = HERE / "Campus/Source/Morningside"
ROOT = HERE.parents[1]
OUT = ROOT / "output"
MTA = "https://data.ny.gov/resource/i9wp-a4ja.json?station_id=308"
LAS = "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/laz/geoid18/9306/20170504_992230.copc.laz"
# MTA station 308, GTFS 118, 2024 stairs. Longitude first. The 3 stairways
# serve both entry and exit, but the platforms have separate fare areas.
# (MTA WGS84, MTA campus E/N, estimated lip E/N/Z, rear sign N)
STAIRS = {
    "NW": ((-73.966777, 40.8044061), (-159.656, -470.976),
           (-158.60, -472.38, -7.33), -476.70),
    "NE": ((-73.966413, 40.8042714), (-125.547, -469.231),
           (-124.52, -470.11, -7.40), -474.34),
    "SE": ((-73.9666339, 40.8039646), (-125.404, -508.055),
           (-124.51, -509.10, -7.77), -504.90),
}
# OpenStreetMap contributors, refs, south and north bounds in district metres.
LIMITS = {
    "116": ((449067977, 449067978), -110.103, 53.459),
    "110": ((449067973, 449067974), -565.403, -400.964),
}


def check(ok, label):
    if not ok:
        raise ValueError(label)


def facts():
    code = (NATIVE / "Line49.h").read_text()
    portals = (NATIVE / "Station48.inl").read_text()
    number = r"(-?(?:\d+(?:\.\d*)?|\.\d+))"

    def value(key):
        return float(re.search(r"\b" + key + r"\s*=\s*" + number, code)[1]) / 100

    north, south, half = value("Columbia"), value("Cathedral"), value("Half")
    off = re.search(r"Offset\(\)\{return FVector\(Cathedral," + number + "," + number, code)
    check(off and tuple(map(float, off.groups())) == (-110., -520.), "station offset")
    check("Origin(0.,-14100.,-800.)" in portals, "116 origin")
    check(abs(value("Ease") * 100 - .19) < 1e-6, "grade transition")
    for label, station in (("110", south), ("116", north)):
        _, lo, hi = LIMITS[label]
        check(abs(station - (lo+hi)/2) < .01, label + " OSM centre")
        check(lo < station-half and hi > station+half, label + " stops inside mapped lengths")
    check(half * 2 > 10 * value("Pitch"), "ten-car stop length")
    row = "Line49::Offset\\(\\)\\+FVector\\(" + ",".join([number]*3) + r"\)," + ",".join([number]*3) + ",false,true"
    positions = re.findall(row, portals)
    check(len(positions) == 3, "three bidirectional stairs")
    stairs = {}
    for (name, (_, mta, lip, back)), p in zip(STAIRS.items(), positions, strict=True):
        x, y, z, direction, width, run = map(float, p)
        check(dist((y/100-142.1, x/100+south, z/100-13.2), lip) < .01, name + " native lip")
        check(abs(back-lip[1]-direction*run/100) < .01 and width == 87, name + " opening")
        check(dist(mta, lip[:2]) < 1.9, name + " MTA control")
        stairs[name] = dict(lip=lip, back_n=back, mta_delta=round(dist(mta, lip[:2]), 3))
    length = north-south
    grade = 5.2 / ((length-2*half)*.81)
    return dict(centres_n=[north, south], length_m=round(length, 2), max_grade_pct=round(100*grade, 3),
                stairs=stairs, checks=["native controls and embedded bounds"], unavailable=[])


def survey(result, strict):
    import numpy as np
    sys.path.insert(0, str(ROOT/"src"))
    from gis import project, x0, y0, a

    def exists(p):
        if p.is_file():
            return True
        result["unavailable"].append(str(p.relative_to(ROOT)))
        check(not strict, "missing " + str(p.relative_to(ROOT)))
        return False

    for name, (wgs, point, _, _) in STAIRS.items():
        check(project(*wgs) == point, name + " MTA projection")
    result["checks"].append("MTA WGS84 projection")
    path = OUT/"rail49/survey/mta.json"
    if exists(path):
        data = json.loads(path.read_bytes())
        check(len(data) == 3 and {(tuple(r["entrance_georeference"]["coordinates"]), r["station_id"],
              r["daytime_routes"], r["entry_allowed"], r["exit_allowed"]) for r in data} ==
              {(wgs, "308", "1", "YES", "YES") for wgs, *_ in STAIRS.values()}, "MTA extract")
        result["checks"].append("MTA cached access")
    path = ROOT/"references/map.osm"
    if exists(path):
        from xml.etree import ElementTree as ET
        root = ET.parse(path)
        nodes = {n.get("id"): project(float(n.get("lon")), float(n.get("lat"))) for n in root.iter("node")}
        ways = {int(w.get("id")): [nodes[n.get("ref")] for n in w.findall("nd") if n.get("ref") in nodes]
                for w in root.iter("way")}
        for label, (pair, lo, hi) in LIMITS.items():
            ys = [n for ref in pair for _, n in ways[ref]]
            check((min(ys), max(ys)) == (lo, hi), label + " mapped bounds")
        result["checks"].append("OpenStreetMap platform envelopes")
    dat, tile = OUT/"ue-cathedral36/district.dat", OUT/"stone/992230.laz"
    if not exists(dat):
        return
    with dat.open("rb") as f:
        check(f.read(4) == b"MSD2", "terrain format")
        nx, ny, *_ = np.fromfile(f, "<u4", count=4)
        ew = np.fromfile(f, "<i2", count=nx)
        ns = np.fromfile(f, "<i2", count=ny)
        z = np.fromfile(f, "<i2", count=nx*ny).reshape(ny, nx)/100

    def height(x, y):
        i, j = np.searchsorted(ew, x)-1, np.searchsorted(ns, y)-1
        u, v = (x-ew[i])/(ew[i+1]-ew[i]), (y-ns[j])/(ns[j+1]-ns[j])
        return np.where(u+v <= 1, z[j,i]*(1-u-v)+z[j,i+1]*u+z[j+1,i]*v,
                        z[j+1,i+1]*(u+v-1)+z[j,i+1]*(1-v)+z[j+1,i]*(1-u))

    for name, (_, _, (e, n, h), _) in STAIRS.items():
        check(abs(height(e,n)-h) < .01, name + " street height")
    result["checks"].append("district street height")
    # Centreline and roof estimates in Line49 and Tunnel49. Exclude stairs
    # and mezzanine from this earth-cover check. No buried utilities model.
    cover = {}
    for name, lo, hi, w, rise in (("110", -562.18, -404.18, 10.25, 3.36),
                                   ("tunnel", -404.18, -107.32, 5.34, 3.1),
                                   ("116", -107.32, 50.68, 10.25, 4.1)):
        n = np.arange(lo, hi, .125)
        t = np.clip((-107.32-n)/(404.18-107.32), 0., 1.)
        b = np.where(t < .19, t*t/(2*.19*.81),
                     np.where(t > .81, 1-(1.-t)**2/(2*.19*.81), (t-.095)/.81))
        earth = np.min([height(-141.-1.1*b+k, n) for k in np.arange(-w,w+.125,.125)], axis=0)
        gap = earth-(-8.-5.2*b+rise)
        check(gap.min() > 0., name + " roof vs surface")
        cover[name] = round(float(gap.min()), 3)
    result["model_cover_m"] = cover
    result["checks"].append("modelled section under sampled district terrain")
    if not exists(tile):
        return
    import laspy
    from pyproj import Transformer
    trans = Transformer.from_crs(6347, 32618, always_xy=True)
    rows = []
    with laspy.open(tile) as f:
        for c in f.chunk_iterator(500000):
            x, y = np.asarray(c.x), np.asarray(c.y)
            mask = ((x>587124) & (x<587214) & (y>4517475) & (y<4517598) &
                    (np.asarray(c.return_number)==1) & (np.asarray(c.classification)<=2))
            if not mask.any():
                continue
            x, y = trans.transform(x[mask], y[mask])
            u, v = x-x0, y-y0
            rows.append(np.column_stack((u*np.cos(a)-v*np.sin(a)-17.15,
                                         u*np.sin(a)+v*np.cos(a), np.asarray(c.z)[mask]-40.5)))
    e, n, h = np.vstack(rows).T
    delta = h-height(e, n)
    for name, (_, _, (x, y, _), back) in STAIRS.items():
        lamps = []
        for d in (-1,1):
            m = (abs(e-x-d)<.5) & (abs(n-y)<.6) & (delta>2.72) & (delta<3.2)
            check(m.sum() >= 3, name + " lamp samples")
            lamps.append((np.median(e[m]), np.median(n[m])))
        midpoint = np.mean(lamps, axis=0)
        check(hypot(*(midpoint-[x, y])) < .15, name + " paired globe midpoint")
        m = (abs(e-x)<1.25) & (abs(n-back)<.6) & (delta>1.78) & (delta<2.48)
        check(m.sum() >= 3 and abs(np.median(n[m])-back) < .12, name + " sign")
        result["stairs"][name]["lamp_fit_m"] = midpoint.round(3).tolist()
    result["checks"].append("2017 paired lamps and sign positions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--strict", action="store_true")
    flags.add_argument("--facts-only", action="store_true")
    args = parser.parse_args()
    results = facts()
    if not args.facts_only:
        survey(results, args.strict)
    print(json.dumps(dict(**results, sources=[MTA, LAS]), indent=2))
