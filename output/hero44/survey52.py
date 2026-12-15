"""Re-measure W 114 St exteriors locally. No network, cached crops or UE runtime.

uv run --frozen python -B output/hero44/survey52.py
Inputs: references/{nyc.geojson,map.osm}, output/survey/{gml-tail.bin,gml-da13.bin}
and output/stone/{992232,995232,992230,995230}.laz (NOAA 9306, 2017-05-04).
NYC's 2014 DA13 record 722536 spans the two newer footprint IDs. The 2016
bridges do not have matching surfaces in that archive.
E,N in campus metres. Z in NAVD88 metres minus 40.50. The boxes and return
bands are manually chosen, so this is a reproducibility check, not independent
validation of a building, a game render or the undersides of glass structures.
"""
import json
import os
from pathlib import Path
import re
import sys

import laspy
import numpy as np
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from gis import a, x0, y0, osm, polygons
import survey_roofs

TILES = (992232, 995232, 992230, 995230)
IDS = {1296263, 722536, 1269538, 1269914, 78844, 58341}
DATUM = 40.50
OUT = ROOT / 'output/sinai52/survey52.json'


def check(ok, label):
    if not ok:
        raise ValueError(f'W 114 St survey mismatch: {label}')


def plans():
    footprints = {i: dict(bounds_EN=np.round(p.bounds, 3).tolist(), ground=round(g-DATUM, 2),
                          nominal_top=round(g+h-DATUM, 2))
                  for i, p, h, g in polygons() if i in IDS}
    check(footprints.keys() == IDS, 'NYC footprint IDs')
    entries = {t['addr:housenumber']: dict(node=i, EN=p[0]) for i, t, p in osm()
               if t.get('addr:street') == 'West 114th Street' and t.get('entrance')
               and t.get('addr:housenumber') in ('419', '440') and len(p) == 1}
    for num, loc in [('419', (176.24, -159.60)), ('440', (168.07, -178.45))]:
        check(num in entries and np.linalg.norm(np.subtract(entries[num]['EN'], loc)) < .15, num)
    # Read the original city archive member using its CRC-checked local byte ranges.
    for part in ('gml-tail.bin', 'gml-da13.bin'):
        if not (survey_roofs.OUT / part).is_file():
            raise FileNotFoundError(survey_roofs.OUT / part)
    for member in survey_roofs.members():
        match = re.search(rb'name="DOITT_ID">\s*<gen:value>(\d+)', member[:2750])
        if not match or (key := int(match[1])) not in IDS:
            continue
        shapes = re.findall(rb'<bldg:RoofSurface .*?</bldg:RoofSurface>', member, re.S)
        faces = [s for shape in shapes for s in re.findall(rb'<gml:Polygon>(.*?)</gml:Polygon>', shape, re.S)]
        tops = [float(re.search(rb'<gml:posList>\S+ \S+ (\S+)', s)[1])*1200/3937-DATUM for s in faces]
        footprints[key]['roof_2014_z'] = sorted(set(round(z, 2) for z in tops))
        footprints[key]['roof_polygons'] = len(faces)
    check(all(footprints[k].get('roof_polygons') == n for k, n in [(722536, 19), (78844, 43), (58341, 3)]),
          'CityGML DA13 surfaces')
    return footprints, entries


def returns():
    chunks = []
    to_utm = Transformer.from_crs(6347, 32618, always_xy=True)
    for tile in TILES:
        with laspy.open(ROOT / f'output/stone/{tile}.laz') as src:
            check([c.to_epsg() for c in src.header.parse_crs().sub_crs_list] == [6347, 5703], tile)
            for part in src.chunk_iterator(800000):
                u, v = np.asarray(part.x), np.asarray(part.y)
                take = ((u > 587420) & (u < 587766) & (v > 4517490) & (v < 4517820) &
                        (np.asarray(part.return_number) == 1) & np.isin(part.classification, [1, 2]))
                if not take.any():
                    continue
                U, V = to_utm.transform(u[take], v[take])
                U -= x0
                V -= y0
                e, n = U*np.cos(a)-V*np.sin(a)-17.15, U*np.sin(a)+V*np.cos(a)
                mask = (e > 114) & (e < 320) & (n > -260) & (n < -88)
                chunks.append(np.column_stack((e, n, np.asarray(part.z)[take]-DATUM,
                                                np.asarray(part.classification)[take]))[mask])
    return np.vstack(chunks).astype('<f4').T


def hip(e, n, z, cx):
    # Fit a square pyramid by iteratively assigning samples to its four faces.
    seed = cx
    cy = -155.75
    inside = (abs(e-cx) < 3.88) & (abs(n-cy) < 3.88) & (z > 5.03) & (z < 6.55)
    e, n, z = e[inside], n[inside], z[inside]
    test = np.arange(z.size) % 5 == 0
    slope, peak = -.33, 6.45
    for _ in range(6):
        u, v = e-cx, n-cy
        east = abs(u) > abs(v)
        r = np.maximum(abs(u), abs(v))
        fit = ~test & (abs(slope*r+peak-z) < .18) & (r > .27) & (r < 3.47)
        A = np.column_stack((r, np.ones_like(r), np.sign(u)*east, np.sign(v)*~east))
        slope, peak, de, dn = np.linalg.lstsq(A[fit], z[fit], rcond=None)[0]
        cx -= de/slope
        cy -= dn/slope
    errors = abs(z[test]-(slope*np.maximum(abs(e[test]-cx), abs(n[test]-cy))+peak))
    check(abs(cx-seed) < .30 and abs(cy+155.75) < .30, '419 roof centre')
    check(errors.size > 100 and np.median(errors) < .08 and .30 < -slope < .38 and 6.3 < peak < 6.6, '419 hip')
    return dict(centre_EN=[cx, cy], peak=peak, slope=-slope, holdout=errors.size,
                median_abs_error=np.median(errors), p90_abs_error=np.quantile(errors, .9))


def bridge(e, n, z, west):
    lo, hi, top, width, lower = (161, 169, 19.47, 3.98, 13.15) if west else (175, 184, 12.93, 4.66, 5.17)
    clip = (n > -176) & (n < -162) & (e > lo) & (e < hi)
    deck = clip & (abs(z-top) < .8)
    # The lower band is the observed side edge, not a measured soffit clearance.
    edge = clip & (abs(z-lower) < (.65 if west else .25))
    strips = []
    for north in range(-175, -161, 2):
        points = e[deck & (abs(n-north) < 1)]
        check(len(points) > 60, 'bridge strip coverage')
        left, right = np.quantile(points, [.01, .99])
        strips.append([north, left, right, right-left])
    span = np.median(np.array(strips)[:, 3])
    centre = np.mean(np.array(strips)[:, 1:3])
    check(abs(centre-(164.95 if west else 179.70)) < .22, 'bridge centre')
    check(abs(span-width) < .30 and abs(np.median(z[deck])-top) < .10 and edge.sum() > 15, 'bridge profile')
    return dict(centre_e=round(float(centre), 3),
                sections_N_W_E_width=np.round(strips, 3).tolist(), median_width=round(float(span), 3), roof_z=np.median(z[deck]),
                roof_returns=int(deck.sum()), side_edge_z=np.median(z[edge]), edge_returns=int(edge.sum()))


def main():
    check(len(sys.argv) == 1, 'run without arguments')
    os.chdir(ROOT)
    footprints, doors = plans()
    e, n, z, _ = returns()
    rows = {}
    for name, left, bottom, right, top, ref in [
        ('north_west', 151.5, -154, 156, -101, 35), ('north_east', 203.7, -155, 208, -100, 35),
        ('north_centre', 168, -143, 189, -137, 40.4), ('north_rear', 168, -115, 189, -99, 16.7),
        ('north_lobby', 168, -149.6, 189, -147.6, 15.7), ('south_west', 151, -199, 156, -182, 12.7),
        ('south_tower_front', 187, -183.7, 216, -179.6, 45.9), ('south_upper', 208, -195, 216, -192, 54.6),
        ('south_penthouse', 188, -199, 199, -195, 61),
        ('south_east', 223, -193, 233, -186, 33.3), ('avenue_canopy', 145.4, -215.2, 147.5, -202.5, 1.63)]:
        hit = z[(e > left) & (e < right) & (n > bottom) & (n < top)]
        check(hit.size > 100 and abs(np.median(hit)-ref) < .85, name)
        rows[name] = dict(bounds_EN=[left, bottom, right, top], count=hit.size, median_z=np.median(hit))
    result = dict(frame='E,N metres, NAVD88 minus 40.50 m', first_returns=e.size, tiles=TILES,
                  nyc=footprints, osm=doors, roofs=rows, hips=[hip(e, n, z, x) for x in (171.5, 186.3)],
                  bridges={key: bridge(e, n, z, key == 'west') for key in ('west', 'east')})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, default=lambda v: round(float(v), 4), indent=2, allow_nan=False)+'\n')
    print('Checked', len(footprints), 'footprints,', len(rows), 'roof zones, two bridge profiles and both 419 hips.', OUT)


if __name__ == '__main__':
    main()
