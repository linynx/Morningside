"""Audit the exported Low Steps stonework and Low Plaza inlays, offline.

Run with uv run --frozen python -B output/hero44/quarry_check.py.
Measurements are in UE centimetres. The two UV projections are CPU references
applied to input geometry, not observations of the running renderer.
"""
from collections import defaultdict
import json
import mmap
from pathlib import Path
import re

import numpy as np

SCENE = Path(__file__).resolve().parents[1] / "ue-cathedral36/scene.json"
PLAZA = "Ground • Low Plaza"
STEPS = "Low • Granite flights"
BACKING = "Low • Flight backing"
NAMES = re.compile(rb'\{"name":"(?:' + b"|".join(s.encode() for s in (PLAZA, STEPS, BACKING)) + rb')"')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_scene(path):
    """Read only flat mesh objects from the compact export, without loading the entire city."""
    meshes = {}
    with path.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
        start = mm.find(b'"meshes":[')
        require(start >= 0, "Missing compact mesh array")
        for match in NAMES.finditer(mm, start):
            end = mm.find(b"}", match.end())
            require(end >= 0, "Truncated mesh")
            m = json.loads(mm[match.start():end + 1])
            key = m["name"], m["material"], m["collision"]
            require(key not in meshes, f"Duplicate exported batch {key}")
            # East, north, up in metres to north, east, up in cm.
            points = np.asarray(m["vertices"]).reshape(-1, 3)[:, [1, 0, 2]] * 100
            indices = np.asarray(m["indices"]).reshape(-1, 3)
            require(indices.min() >= 0 and indices.max() < len(points), f"Bad indices {key}")
            meshes[key] = points[indices]
    return meshes


def oriented_area(t):
    # The swap of source X and Y reverses winding.
    return np.cross(t[:, 2] - t[:, 0], t[:, 1] - t[:, 0]) * .5


def span(values):
    return np.round([np.min(values), np.max(values)], 4).tolist()


def stones(meshes):
    # The export has split vertices and separate material bins. Each individual
    # triangle must independently select the same block as its five neighbours.
    groups = defaultdict(lambda: defaultdict(list))
    for (name, mat, solid), triangles in meshes.items():
        if name != STEPS or solid or not mat.startswith("Flight granite ") or mat == "Flight granite 104":
            continue  # 104 is the recessed bedding and thin joint below the riser.
        for tri in triangles:
            x, left, _ = tri.min(axis=0)
            dx, width, dz = np.ptp(tri, axis=0)
            if not 30 < width < 250:
                continue  # end caps, central foundation and balustrades
            if dx < .001 and 12 < dz < 13:
                role = "riser"
            elif abs(dx - .8) < .002 and abs(dz - .9) < .002:
                role = "bevel"
            elif dz < .001 and 45 < dx < 46:
                role = "tread"
            else:
                raise ValueError(f"Unexpected slab triangle {mat} at {tri[0]}")
            require((mat == "Flight granite 200") == (role == "bevel"), f"Wrong finish for {role}")
            front = x - (.8 if role == "tread" else 0)
            key = tuple(np.floor(np.array([front, left, tri[:, 1].max()]) + .5).astype(int))
            groups[key][role].append(tri)
    require(len(groups) == 739, f"Expected 739 independent slab keys, found {len(groups)}")
    quads = {}
    for role in ("riser", "bevel", "tread"):
        require(all(len(group[role]) == 2 for group in groups.values()), f"Missing or duplicate {role}")
        pair = np.asarray([group[role] for group in groups.values()])
        areas = oriented_area(pair.reshape(-1, 3, 3)).reshape(-1, 2, 3)
        component = -areas[:, :, 0] if role == "riser" else areas[:, :, 2]
        require((component > 0).all(), f"Reversed {role}")
        # Check all four corners and the shared diagonal, not only bounds.
        mins, maxes = pair.min((1, 2)), pair.max((1, 2))
        for (a, b), lo, hi in zip(pair, mins, maxes):
            expected = {(p[0], y, p[2]) for p in (lo, hi) for y in (lo[1], hi[1])}
            require(set(map(tuple, a)) | set(map(tuple, b)) == expected, f"Missing {role} corner")
            diagonal = set(map(tuple, a)) & set(map(tuple, b))
            require(len(diagonal) == 2 and np.array_equal(np.ptp(list(diagonal), axis=0), hi-lo),
                    f"Split {role} quad")
        quads[role] = mins, maxes
    (foot, lip), (bevel, edge), (tread, back) = (quads[k] for k in ("riser", "bevel", "tread"))
    require(np.array_equal(lip[:, [0, 2]], bevel[:, [0, 2]]) and
            np.array_equal(edge[:, [0, 2]], tread[:, [0, 2]]), "Broken riser/bevel/tread junction")
    for left, right in quads.values():
        require(np.array_equal(left[:, 1], foot[:, 1]) and np.array_equal(right[:, 1], back[:, 1]),
                "Inconsistent slab side edges")
    fronts = np.unique(foot[:, 0])
    ramps = meshes[BACKING, "Flight backing", True]
    require(len(fronts) == 43 and len(ramps) == 6, "Missing step or backing plane")
    flights = []
    for start, count in ((0, 10), (10, 10), (20, 23)):
        xs = fronts[start:start+count]
        ramp = ramps[np.isclose(ramps[:, :, 0].min(1), xs[0])]
        require(len(ramp) == 2, f"Missing backing for flight {start}")
        lo, hi = ramp.min((0, 1)), ramp.max((0, 1))
        run, _, rise = (hi - lo) / count
        require(np.allclose(xs, lo[0] + np.arange(count) * run, atol=.002, rtol=0), "Irregular step spacing")
        for j, x in enumerate(xs):
            idx = np.flatnonzero(foot[:, 0] == x)
            idx = idx[np.argsort(foot[idx, 1])]
            require(np.allclose(back[idx, 0], x + run, atol=.002, rtol=0), "Inconsistent tread depth")
            require(np.allclose(back[idx, 2], lo[2] + .4 + (j+1)*rise, atol=.002, rtol=0),
                    "Tread heights disagree with the collision backing")
            require(np.allclose(back[idx, 2] - foot[idx, 2], rise - .5, atol=.002, rtol=0), "Bad riser height")
            left, right = foot[idx, 1], back[idx, 1]
            gaps = left[1:] - right[:-1]
            require(abs(left[0] - lo[1] - .35) < .002 and abs(right[-1] - hi[1] + .35) < .002,
                    "Open side of flight")
            centre = (abs(right[:-1]+132.35) < .002) & (abs(left[1:]-132.35) < .002)
            require(centre.sum() == int(12 <= start+j <= 16) and np.allclose(gaps[~centre], .7, atol=.002),
                    "Unexpected joint width or missing Alma Mater cutout")
        flights.append(dict(steps=count, blocks=int(np.isin(foot[:, 0], xs).sum()), x=span(ramp[:, :, 0]),
                            run=round(float(run), 5), rise=round(float(rise), 5)))
    return dict(slabs=len(groups), steps=len(fronts), width=span(back[:, 1]-foot[:, 1]),
                bevel_run=span(edge[:, 0]-bevel[:, 0]), bevel_rise=span(edge[:, 2]-bevel[:, 2]), flights=flights)


def patches(triangles):
    """Group separate inlays by shared positions even where indices were split."""
    groups = []
    for i, tri in enumerate(triangles):
        vertices, ids = set(map(tuple, tri)), [i]
        for j in range(len(groups)-1, -1, -1):
            if not vertices.isdisjoint(groups[j][0]):
                old, members = groups.pop(j)
                vertices.update(old)
                ids.extend(members)
        groups.append((vertices, ids))
    return [triangles[ids] for _, ids in groups]


def uv_jumps(t, tile):
    """Compare phase at endpoints of exact shared edges within one material."""
    n = oriented_area(t)
    n /= np.linalg.norm(n, axis=1)[:, None]
    u = np.cross(n, [1., 0., 0.])
    u /= np.linalg.norm(u, axis=1)[:, None]
    original = t @ np.stack([u, np.cross(n, u)], axis=2)
    planar = t[:, :, [1, 0]] * [1., -1.]
    edges = defaultdict(list)
    for tri, coords in zip(t, np.stack([original, planar], axis=2)):
        for j in range(3):
            a, b = sorted((j, j-1), key=lambda k: tuple(tri[k]))
            edges[tuple(tri[a]), tuple(tri[b])].append(coords[[a, b]])
    require(all(len(pair) <= 2 for pair in edges.values()), "Non-manifold shared edge")
    delta = np.array([pair[0] - pair[1] for pair in edges.values() if len(pair) == 2])
    wrapped = delta - tile * np.rint(delta/tile)
    old, new = np.linalg.norm(wrapped, axis=3).max(axis=1).T
    require(new.max() < 1.e-6, "Inconsistent planar UV")
    return dict(shared=len(old), original_over_1cm=int((old > 1).sum()),
                original_max_cm=round(float(old.max()), 3), planar_max_cm=float(new.max()))


def relief(base, inlay):
    """Measure visible inlay offsets over the collision surface at corners and centroids."""
    points = np.vstack((inlay.reshape(-1, 3), inlay.mean(axis=1)))
    z = np.full(len(points), -np.inf)
    for a, b, c in base:
        u, v = b-a, c-a
        x, y = (points[:, :2] - a[:2]).T
        det = u[0]*v[1] - u[1]*v[0]
        p, q = (x*v[1]-y*v[0])/det, (u[0]*y-u[1]*x)/det
        inside = (p >= -1.e-8) & (q >= -1.e-8) & (p+q <= 1.00000001)
        np.maximum(z, a[2]+p*u[2]+q*v[2], where=inside, out=z)
    dz = points[:, 2]-z
    require(np.isfinite(z).all() and (dz > 0).all(), "Inlay buried or missing underlying plaza")
    return span(dz)


def plaza(meshes):
    top = {}
    seams = {}
    for (name, mat, solid), triangles in meshes.items():
        if name != PLAZA and (name, mat) != (STEPS, "Pavers"):
            continue
        require(solid == (mat == "Sand" or name == STEPS), f"Unexpected collision on {name}/{mat}")
        n = oriented_area(triangles)
        surface = triangles[n[:, 2] > .94 * np.linalg.norm(n, axis=1)]
        label = mat if name == PLAZA else "Landing"
        top[label] = surface
        seams[label] = uv_jumps(surface, 180 if mat in ("Path", "Pavers") else 200)
    area = {k: round(float(oriented_area(t)[:, 2].sum()/10000), 6) for k, t in top.items()}
    require(abs(area["Sand"] - 2120) < .01 and abs(area["Landing"] - 95.9824) < .01, "Unexpected base area")
    require(len(patches(top["Granite"])) == 2 and len(patches(top["Pavers"])) == 8,
            "Missing fountain surrounds or edge paving")
    paths = patches(top["Path"])
    rings = [p for p in paths if abs(p[:, :, 1]).max() <= 2275]
    require(len(paths) == 22 and len(rings) == 20, "Expected 20 central rings and two side paths")
    layout = []
    for ring in rings:
        lo, hi = ring.min((0, 1)), ring.max((0, 1))
        layout.append(tuple(np.round(np.r_[(hi[:2]+lo[:2])/2, hi[:2]-lo[:2]], 3)))
    expected = [(x, y, a, b) for x in (2505, 3495) for y in range(-1820, 1821, 910)
                for a, b in ((498, 456), (890, 848))]
    require(sorted(layout) == expected, "Unexpected plaza inlay bounds")
    brick = float(oriented_area(np.concatenate(rings))[:, 2].sum()/10000)
    require(abs(brick - 390.711392) < .01, "Unexpected central brick coverage")
    offsets = {mat: relief(top["Sand"], top[mat]) for mat in ("Path", "Granite", "Pavers")}
    # This footprint includes stone, parts of both fountain surrounds and
    # rectangular brick outlines. It does not imply all the remainder is visible.
    return dict(plan_m2=area, central_path_m2=round(brick, 6), central_footprint_m2=910,
                central_path_pct=round(brick/910*100, 3), paired_frames=len(rings)//2,
                sampled_inlay_height_cm=offsets, texture_phase=seams)


if __name__ == "__main__":
    data = read_scene(SCENE)
    print(json.dumps({"stone_cm": stones(data), "plaza": plaza(data)}, indent=2))
