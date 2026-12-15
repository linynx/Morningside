"""Bake the 114th Street / Amsterdam Avenue approach, in the AV50 format.

Run with uv run --frozen python -B output/hero44/avenue52.py [--audit].
Source plane: district east and north in metres. Packet: north, east, elevation
in cm, distance to curb in metres, M_Paving50 finish. No photos are packaged.

Data: NYC OTI Planimetric Roadbed https://data.cityofnewyork.us/d/i36f-5ih7
Marking reference: NYC OTI 2024 orthos, e.g. /tile/20/393887/308858 at
https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_2024/MapServer
See also the project's OSM ways 5672656, 1503457828, 1504714263 and 1504714216.
Paint, ramps, curb height and tree pit outlines are estimates, not survey data.
"""
import argparse
import gzip
import json
import struct

import numpy as np
import shapely as s
from shapely.geometry import LineString, Polygon, box

from pathlib import Path

from avenue50 import BASE, ROOT, project

OUT = BASE / "Campus/Content/Amsterdam52"
# Match the C++ replacement test at district triangle centres. The east
# campus deck at N -132…-96 has its western edge pulled back to E158 in UE.
RECTS = [(118, -236, 150, -182), (96, -182, 328, -162),
         (122, -162, 328, -150), (122, -150, 158, -80)]
PATCH = s.union_all([box(*bounds) for bounds in RECTS])
TREES = [(123.37, -230.66), (142.70, -216.45), (143.18, -230.61),
         (236.34, -163.02), (229.62, -162.95), (325.05, -163.86),
         (157.451, -162.877), (170.142, -162.897), (193.313, -162.927),
         (261.031, -163.258), (269.748, -163.113), (142.688, -197.821),
         (142.703, -186.311), (143.125, -146.857),
         (187.242, -175.25), (196.567, -175.25),
         (143.074, -134.179), (143.042, -125.358), (143.013, -117.677),
         (142.970, -107.772), (123.086, -132.861), (123.053, -118.157),
         (123.034, -109.431), (156.226, -83.26), (155.038, -94.06)]


def street():
    data = json.loads(gzip.decompress((ROOT / "output/street-trees/roadbed.geojson.gz").read_bytes()))
    zone = PATCH.buffer(6)
    outlines = [s.transform(s.geometry.shape(f["geometry"]), project) for f in data["features"]]
    return s.union_all([g for g in outlines if g.intersects(zone)]).intersection(zone)


def upper_grade(east, north, z):
    """Remove the false raised plaza from the Amsterdam road and sidewalk.

    Re-sample the project's 2017 NOAA 9307 bare-earth DEM (metres NAVD88).
    Heights under the building are an interpolation onto the retained pad.
    No changes to the outer grid posts or to the southern 114th St fix.
    """
    dem = np.load(ROOT / "output/terrain-data/dem.npy", mmap_mode="r")
    i = np.flatnonzero((east >= 124) & (east <= 156))
    j = np.flatnonzero((north >= -148) & (north <= -82))
    x, y = np.meshgrid(east[i], north[j])
    assert x.shape == (34, 17)
    posts = np.ix_(j, i)
    base = z[posts]
    # A shallow 3x3 filter limits isolated tree or facade returns without
    # wiping out the gently crowned carriageway. The DEM includes the higher
    # walk. Its upstand is already represented in the separate surface layers.
    sample = np.zeros_like(base)
    for dx, wx in [(-1, .14), (0, .72), (1, .14)]:
        for dy, wy in [(-1, .14), (0, .72), (1, .14)]:
            sample += (dem[y+950+dy, x+1100+dx] - 40.50) * 100 * wx * wy
    sample -= 9. * ((x >= 144) & (y <= -96))
    # Northbound sidewalk at E144–150. Limit the grade under the window
    # returns where DEM interpolation crosses the facade. The plaza joins
    # the street under the closed building east of its west wall (E150.79).
    k = int(np.searchsorted(east[i], 150))
    sample[:, k] = np.clip(sample[:, k], sample[:, k-1] - 7., sample[:, k-1] + 11.)
    end = z[j, np.searchsorted(east, 158)]
    t = (x[:, k:] - 150) / 8.
    sample[:, k:] = (1-t)*sample[:, k:k+1] + t*end[:, None]
    weight = np.clip(np.minimum((y+150)/6., (-80-y)/6.), 0., 1.)
    fitted = np.rint(sample * weight + base * (1-weight))
    delta = fitted != base
    changes = np.column_stack((x[delta], y[delta], fitted[delta])).astype("<i2")
    z[posts] = fitted
    return struct.pack("<4sI", b"GR52", len(changes)) + changes.tobytes()


def terrain(packet_only=False):
    """Keep the actual grade grid, including the last 6 x 2 m column."""
    with (ROOT / "output/ue-cathedral36/district.dat").open("rb") as f:
        if f.read(4) != b"MSD2":
            raise ValueError("District header")
        nx, ny, _, _ = np.fromfile(f, "<u4", 4)
        east = np.fromfile(f, "<i2", nx)
        north = np.fromfile(f, "<i2", ny)
        z = np.fromfile(f, "<i2", nx * ny).reshape(ny, nx).astype(float)

    packet = upper_grade(east, north, z)
    if packet_only:
        return packet

    # The old east pad contaminates six grid rows: the surface rose 1.21 m
    # across a single 2 m row at E144. Interpolate between street shoulders,
    # keeping all outer posts and using C++ integer division towards zero.
    columns = (east >= 124) & (east <= 170)
    j = np.searchsorted(north, -176)
    assert north[j+7] == -162
    for k in range(1, 7):
        z[j+k, columns] = np.trunc(((7-k)*z[j, columns] + k*z[j+7, columns]) / 7)

    def level(p):
        e, n = p.T
        i, j = np.searchsorted(east, e) - 1, np.searchsorted(north, n) - 1
        a = (e - east[i]) / (east[i + 1] - east[i])
        b = (n - north[j]) / (north[j + 1] - north[j])
        return np.where(a + b <= 1,
            z[j, i] * (1-a-b) + z[j, i+1] * a + z[j+1, i] * b,
            z[j+1, i+1] * (a+b-1) + z[j, i+1] * (1-b) + z[j+1, i] * (1-a))

    # Subdivide at 1 m posts and the original DEM diagonals. This also
    # preserves the heights along each seam where an old tile meets the patch.
    lo, bottom, hi, top = map(int, PATCH.bounds)
    grid = [[(x, bottom), (x, top)] for x in range(lo, hi+1)]
    grid += [[(lo, y), (hi, y)] for y in range(bottom, top+1)]
    coverage = 0
    for west, south, right, up in RECTS:
        assert west in east and right in east and south in north and up in north
        for x, u in zip(east, east[1:]):
            if not west <= x < right:
                continue
            for y, v in zip(north, north[1:]):
                if south <= y < up:
                    grid.append([(x, v), (u, y)])
                    coverage += int((u-x)*(v-y))
    assert coverage == PATCH.area
    return level, s.multilinestrings(np.asarray(grid)).intersection(PATCH)


def stripe(a, b, width):
    return LineString([a, b]).buffer(width / 2, cap_style="flat")


def only(e, n):
    """Southbound left-turn pocket. Letter shapes read from the north."""
    parts = []
    strokes = [[(0,0), (0,1), (1,1), (1,0), (0,0)],
               [(0,0), (0,1), (1,0), (1,1)],
               [(0,1), (0,0), (1,0)], [(0,1), (.5,.45), (1,1)], [(.5,.45), (.5,0)]]
    for idx, path in zip([0, 1, 2, 3, 3], strokes):
        pts = [(e + .56 * (1.5-idx) - .34*(x-.5), n - 2.23*(y-.5)) for x, y in path]
        parts.append(LineString(pts).buffer(.064, cap_style="flat", join_style="mitre"))
    y = n - 4.6
    parts.append(LineString([(e-.28, y+1.45), (e-.28, y+.05), (e-.17, y-.37),
                             (e+.09, y-.61), (e+.45, y-.7), (e+.72, y-.7)]).buffer(.173))
    parts.append(Polygon([(e+.41, y-.02), (e+1.29, y-.7), (e+.41, y-1.38)]))
    return parts


def markings():
    white, yellow, tactile = [], [], []

    def crossing(a, b, width, count):
        # Transverse bars are perpendicular to travel in the skewed eastern
        # crosswalks too. The two end points mark the curb centre locations.
        start, end = np.array(a), np.array(b)
        unit = (end-start) / np.linalg.norm(end-start)
        normal = np.array([-unit[1], unit[0]]) * width / 2
        for f in (np.arange(count) + .5) / count:
            p = start + f * (end-start)
            white.append(stripe(p-normal, p+normal, .51))
        for p, direction in [(start, -1), (end, 1)]:
            q = p + unit * direction * .61
            lateral = normal * .81
            tactile.append(stripe(q-lateral, q+lateral, .78))

    # Hand-picked ends of zebras from OTI tiles 393887–8/308857–8.
    crossing((123.85, -161.06), (142.48, -161.2), 3.68, 19)
    crossing((123.67, -176.17), (142.14, -176.01), 3.73, 19)
    crossing((120.01, -174.35), (120.16, -163.81), 5.97, 11)
    crossing((144.37, -174.42), (144.51, -164.27), 5.85, 11)
    # W 114th runs eastbound with no central divider. The stop bar on
    # the west approach and the dashed bike extension are separate features.
    white.append(stripe((114.36, -171.35), (114.40, -165.37), .48))
    white.append(stripe((126.75, -156.36), (134.05, -156.25), .49))
    white.append(stripe((132.76, -180.44), (139.61, -180.28), .48))
    for x in (125.25, 127.46):
        for n in np.arange(-173.60, -163.42, 1.94):
            white.append(stripe((x, n), (x+.01, n+.93), .11))
    for x in (127.48, 130.70):
        white.append(stripe((x, -156.06), (x+.09, -134), .12))
    white.append(stripe((125.48, -156.4), (125.57, -134), .11))
    white += only(132.37, -148.54) + only(132.40, -132.88) + only(132.1, -211.59)
    for dx in (-.145, .145):
        yellow.append(stripe((134.24+dx, -156.10), (134.29+dx, -134), .102))
        yellow.append(stripe((133.47+dx, -207.53), (133.21+dx, -236), .102))
        yellow.append(stripe((133.47+dx, -207.53), (131.72+dx, -194.15), .102))
        yellow.append(stripe((131.72+dx, -194.15), (131.81+dx, -180.45), .102))
    white.append(stripe((139.69, -180.3), (139.31, -236), .12))
    white.append(stripe((137.69, -202.6), (137.42, -236), .125))
    white.append(stripe((130.21, -205.44), (129.97, -236), .115))
    for n in np.arange(-203.98, -181.47, 5.9):
        white.append(stripe((127.95, n), (127.95, n+2.84), .135))
    for n in np.arange(-235.5, -219.5, 7.6):
        white.append(stripe((127.13, n), (127.15, n+3.05), .12))

    # W 115th ends at the west side of Amsterdam. Two east-west
    # crossings plus the eastern T arm, traced from 393885/308859.
    crossing((124.03, -82.16), (142.78, -81.86), 3.55, 19)
    crossing((124.1, -95.85), (142.8, -95.43), 3.58, 19)
    crossing((145.63, -93.54), (145.78, -84.74), 4.17, 9)
    white.append(stripe((133.18, -101.10), (137.72, -100.96), .46))
    white.append(stripe((151.12, -93.19), (151.01, -86.11), .48))
    for x in (125.57, 127.57):
        white.append(stripe((x, -134), (x+.13, -98.08), .12))
        for n in (-92.1, -89.9, -87.7, -85.5):
            white.append(stripe((x+.14, n), (x+.15, n+.94), .12))
    white.append(stripe((130.79, -134), (130.85, -121.29), .12))
    for dx in (-.145, .145):
        yellow.append(stripe((134.29+dx, -134), (134.28+dx, -121.4), .102))
        yellow.append(stripe((134.28+dx, -121.4), (132.74+dx, -109.81), .102))
        yellow.append(stripe((132.74+dx, -109.81), (132.79+dx, -101.34), .102))
    # Morningside Dr runs obliquely at the park. OTI tiles 393890–1/308863.
    crossing((310.79, -160.02), (322.35, -160.27), 3.54, 13)
    crossing((314.38, -175.94), (326.27, -172.39), 3.7, 13)
    crossing((310.84, -162.12), (308.06, -173.73), 3.07, 12)
    white.append(stripe((306.45, -164.97), (305.11, -171.04), .44))
    white.append(stripe((311.79, -154.86), (315.17, -155.69), .45))
    white.append(stripe((321.47, -180.06), (325.16, -178.92), .44))
    yellow.extend([stripe((314.44, -150), (315.64, -155.64), .14),
                   stripe((321.68, -179.82), (322.34, -182), .14)])
    return s.union_all(white), s.union_all(yellow), s.union_all(tactile)

def tessellate():
    """Build a single noded planar arrangement for contiguous layer seams."""
    level, grid = terrain()
    road = street()
    gutter = road.boundary.intersection(PATCH)
    lip = road.buffer(.205, quad_segs=3).difference(road).intersection(PATCH)
    asphalt = road.intersection(PATCH)
    sidewalk = PATCH.difference(asphalt).difference(lip)
    white, gold, tactile = markings()
    warning = tactile.intersection(sidewalk)
    pits = []
    for e, n in TREES:
        dx, dy = (.77, 1.05) if e < 146 or e > 322 else (1.06, .74)
        pits.append(box(e-dx, n-dy, e+dx, n+dy))
    soil = s.union_all(pits).intersection(sidewalk).difference(warning)
    paving = sidewalk.difference(warning).difference(soil)
    layers = [asphalt, paving, lip, soil, white.intersection(asphalt),
              gold.intersection(asphalt), warning]

    # Densify the grade just at the pedestrian ramps. Keep curb sections
    # aligned with every top and bottom vertex, including pit and lip edges.
    dense = warning.buffer(1.35)
    refinement = []
    for piece in s.get_parts(dense):
        e0, n0, e1, n1 = np.rint(piece.bounds)
        for x in np.arange(e0 + .5, e1, 1):
            refinement.append([(x, n0), (x, n1)])
        for y in np.arange(n0 + .5, n1, 1):
            refinement.append([(e0, y), (e1, y)])
    ramps = s.multilinestrings(refinement).intersection(PATCH)

    def lift(p):
        def blend(line, width):
            a = np.clip(s.distance(s.points(p), line) / width, 0., 1.)
            return a*a*(3-2*a)
        return 9 * blend(PATCH.boundary, 1.8) * (.08 + .92*blend(warning, 1.22))

    def vertices(kind, p, dz):
        distance = s.distance(s.points(p), gutter)
        return np.column_stack((100*p[:, 1], 100*p[:, 0], level(p) + dz,
                                np.minimum(distance, 3.), np.full(len(p), kind))).astype("<f4")

    # Noding first means every face shares exact post coordinates. Round to
    # 0.1 mm to avoid slivers at repeated intersections in the roadbed data.
    network = s.union_all([grid, ramps] + [geom.boundary for geom in layers], grid_size=.0001)
    cells = s.get_parts(s.polygonize(s.get_parts(network)))
    cells = cells[s.area(cells) > 1.e-8]
    interior = s.point_on_surface(cells)
    parts = []
    faces = []
    unique = np.zeros(len(cells), dtype=np.uint8)
    for kind, layer in enumerate(layers):
        s.prepare(layer)
        selected = s.covers(layer, interior)
        if kind not in (4, 5):
            unique += selected
        triangles = s.get_parts(s.constrained_delaunay_triangles(cells[selected]))
        t = s.get_coordinates(s.orient_polygons(triangles)).reshape(-1, 4, 2)[:, :3]
        area = s.area(triangles)
        if abs(area.sum() - layer.area) > .04:
            raise ValueError(f"Layer {kind} lost area {area.sum()-layer.area:.4f}")
        t = t[area > 2.e-8]
        p = t.reshape(-1, 2)
        dz = 0. if kind == 0 else .48 if kind in (4, 5) else lift(p)
        parts.append(vertices(kind, p, dz))
        faces.append(len(t))

        if kind == 0:
            # Derive each curb face from the precise asphalt triangle edges
            # at the perimeter. Match all slab and ramp subdivisions exactly.
            segs = np.stack((t, np.roll(t, -1, axis=1)), 2).reshape(-1, 2, 2)
            ordered = segs.copy()
            rev = (segs[:, 0, 0] > segs[:, 1, 0]) | ((segs[:, 0, 0] == segs[:, 1, 0]) &
                                                     (segs[:, 0, 1] > segs[:, 1, 1]))
            ordered[rev] = ordered[rev, ::-1]
            _, index, counts = np.unique(ordered.reshape(-1, 4), axis=0, return_counts=True, return_index=True)
            edges = segs[index[counts == 1]]
            ab = edges[s.distance(s.points(edges.mean(axis=1)), gutter) < .00015]

    if s.area(cells[unique != 1]).sum() > .0001:
        raise ValueError("Overlapping or missing ground")
    # Clockwise winding seen from the road. Extend only a centimetre below
    # the verge so the reveal remains closed after export to float32.
    h = lift(ab.reshape(-1, 2)).reshape(-1, 2)
    base = -np.ones(len(ab))
    edges = ab[:, [0, 0, 1, 0, 1, 1]].reshape(-1, 2)
    parts.append(vertices(7, edges, np.column_stack((base, h[:, 0], h[:, 1],
                                                     base, h[:, 1], base)).ravel()))
    faces.append(2 * len(ab))
    data = np.concatenate(parts)
    print(json.dumps(dict(surface_m2=PATCH.area, asphalt_m2=asphalt.area, curb_m=gutter.length,
                          triangles=faces, points=len(data), tree_pits=len(pits))))
    return struct.pack("<4sI", b"AV50", len(data)) + data.tobytes()


def audit(raw):
    key, count = struct.unpack_from("<4sI", raw)
    if key != b"AV50" or count % 3 or count > 800000 or len(raw) != 8 + 20*count:
        raise ValueError("Paving data")
    tri = np.frombuffer(raw, "<f4", offset=8).reshape(-1, 3, 5).astype(float)
    kind = tri[:, 0, 4]
    if not np.isfinite(tri).all() or (tri[:, :, 4] != kind[:, None]).any() or set(kind) != set(range(8)):
        raise ValueError("Bad paving face")
    xy = tri[:, :, 1::-1]/100
    ground = np.isin(kind, [0, 1, 2, 3, 6])
    flat = s.polygons(xy[ground])
    coverage = s.union_all(flat)
    holes = PATCH.difference(coverage).area
    overlap = float(s.area(flat).sum() - coverage.area)
    if holes + abs(overlap) + coverage.difference(PATCH).area > .001:
        raise ValueError(f"Coverage holes {holes}, overlap {overlap}")
    points = xy[ground].reshape(-1, 2)
    level, _ = terrain()
    points_z = tri[ground, :, 2].ravel()
    dz = points_z - level(points)
    border = s.distance(s.points(points), PATCH.boundary) < 1.e-6
    onroad = tri[kind == 0, :, 2].ravel() - level(xy[kind == 0].reshape(-1, 2))
    error = max(abs(dz[border]).max(), abs(onroad).max())
    assert error < .01 and dz.min() > -.01 and dz.max() < 9.01
    # Check actual serialized edges against original municipal vectors.
    curb = xy[kind == 7].reshape(-1, 6, 2)
    assert np.array_equal(curb, curb[:, [0, 0, 2, 0, 2, 2]])
    baked = s.multilinestrings(curb[:, [0, 2]])
    source = street().boundary.intersection(PATCH)

    def deviation(line, ref):
        samples = s.get_coordinates(s.segmentize(line, .2))
        return float(s.distance(s.points(samples), ref).max()*100)

    gaps = [deviation(baked, source), deviation(source, baked)]
    if abs(baked.length - source.length) > .04 or max(gaps) > .03:
        raise ValueError(f"Curb conversion {gaps}, length {baked.length} vs {source.length}")
    print(json.dumps(dict(area_m2=coverage.area, uncovered_m2=holes, overlap_m2=overlap,
                          curb_m=baked.length, max_projection_delta_cm=max(gaps),
                          max_height_delta_cm=error, bytes=len(raw))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true", help="validate an existing packet")
    parser.add_argument("--out", type=Path, default=OUT, help="target directory for both packets")
    args = parser.parse_args()
    target, grade = args.out / "Avenue52.bin", args.out / "Grade52.bin"
    corrections = terrain(packet_only=True)
    if args.audit:
        if grade.read_bytes() != corrections:
            raise ValueError("North grade records differ from the source terrain")
        audit(target.read_bytes())
    else:
        packet = tessellate()
        audit(packet)
        args.out.mkdir(exist_ok=True, parents=True)
        target.write_bytes(packet)
        grade.write_bytes(corrections)
