"""Right-handed, +Y up-campus in plan, +Z vertical. All geometry is in meters."""

import json
import math
from math import cos, dist, pi, sin

import mapbox_earcut
import numpy as np
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

meshes = {}
materials = {}
active = "Ground"


def group(name):
    global active
    active = name


def mat(name, color):
    materials[name] = (
        list(bytes.fromhex(color.lstrip("#")))
        if isinstance(color, str)
        else list(color)
    )
    return name


def emit(m, verts, faces, collision=False):
    key = active, m, collision
    if key not in meshes:
        meshes[key] = {
            "name": active,
            "material": m,
            "collision": bool(collision),
            "vertices": [],
            "indices": [],
        }
    rec = meshes[key]
    pos = rec["vertices"]
    i = len(pos) // 3
    for x, y, z in verts:
        pos.extend((round(float(x), 3), round(float(y), 3), round(float(z), 3)))
    rec["indices"].extend(i + int(k) for k in faces)


def tri(m, p, q, r, collision=False):
    emit(m, (p, q, r), (0, 1, 2), collision)


def quad(m, p, q, r, s, collision=False):
    emit(m, (p, q, r, s), (0, 1, 2, 0, 2, 3), collision)


def box(m, x, y, z, w, d, h, a=0, collision=False):
    if min(w, d, h) <= 0:
        return
    u, v = cos(a) * w * 0.5, sin(a) * w * 0.5
    p, q = -sin(a) * d * 0.5, cos(a) * d * 0.5
    pts = [
        (x - u - p, y - v - q),
        (x + u - p, y + v - q),
        (x + u + p, y + v + q),
        (x - u + p, y - v + q),
    ]
    emit(
        m,
        [(a, b, c) for c in (z - h / 2, z + h / 2) for a, b in pts],
        (
            2,
            1,
            0,
            3,
            2,
            0,
            4,
            5,
            6,
            4,
            6,
            7,
            0,
            1,
            5,
            0,
            5,
            4,
            1,
            2,
            6,
            1,
            6,
            5,
            2,
            3,
            7,
            2,
            7,
            6,
            3,
            0,
            4,
            3,
            4,
            7,
        ),
        collision,
    )


def poly(m, pts, z, h, collision=False):
    p = pts if hasattr(pts, "geom_type") else Polygon(pts)
    if p.is_empty or p.area < 0.00001:
        return
    if p.geom_type != "Polygon":
        for part in getattr(p, "geoms", ()):
            poly(m, part, z, h, collision)
        return
    p = orient(p)
    pts = []
    rings = []
    edges = []
    for ring in [p.exterior, *p.interiors]:
        start = len(pts)
        pts.extend((x, y) for x, y, *_ in ring.coords[:-1])
        end = len(pts)
        rings.append(end)
        edges.extend((k, k + 1 if k + 1 < end else start) for k in range(start, end))
    faces = mapbox_earcut.triangulate_float64(
        np.array(pts), np.array(rings, dtype=np.uint32)
    ).tolist()
    n = len(pts)
    if not h:
        emit(m, [(x, y, z) for x, y in pts], faces, collision)
        return
    ind = faces[::-1] + [i + n for i in faces]
    for i, j in edges:
        ind.extend((i, j, j + n, i, j + n, i + n))
    emit(m, [(x, y, v) for v in (z, z + h) for x, y in pts], ind, collision)


def _rings(m, rows, collision):
    n = len(rows[0])
    faces = []
    for k in range(len(rows) - 1):
        for j in range(n):
            a, b = k * n + j, k * n + (j + 1) % n
            faces.extend((a, b, b + n, a, b + n, a + n))
    e = n * (len(rows) - 1)
    for j in range(1, n - 1):
        faces.extend((0, j + 1, j, e, e + j, e + j + 1))
    emit(m, [p for row in rows for p in row], faces, collision)


def rod(m, p1, p2, r, n=8, collision=False):
    if r <= 0:
        return
    l = dist(p1, p2)
    if l < 1e-5:
        return
    a, b, c = [(v - u) / l for u, v in zip(p1, p2)]
    s = math.hypot(a, b)
    u, v = (-b / s, a / s) if s > 1e-6 else (1, 0)
    off = []
    for i in range(n):
        t = 2 * pi * i / n
        A = r * cos(t)
        B = r * sin(t)
        off.append((u * A - c * v * B, v * A + c * u * B, (a * v - b * u) * B))
    _rings(
        m,
        [[(x + i, y + j, z + k) for i, j, k in off] for x, y, z in (p1, p2)],
        collision,
    )


def cone(m, x, y, z, r1, r2, h, n=12, collision=False):
    _rings(
        m,
        [
            [
                (x + cos(2 * pi * i / n) * r, y + sin(2 * pi * i / n) * r, H)
                for i in range(n)
            ]
            for r, H in [(r1, z), (r2, z + h)]
        ],
        collision,
    )


def ball(m, x, y, z, rx, ry, rz, n=8, collision=False):
    k = max(3, n // 2)
    _rings(
        m,
        [
            [
                (
                    x + rx * cos(2 * pi * i / n) * sin(pi * j / k),
                    y + ry * sin(2 * pi * i / n) * sin(pi * j / k),
                    z - rz * cos(pi * j / k),
                )
                for i in range(n)
            ]
            for j in range(k + 1)
        ],
        collision,
    )


def save(path, spawns, buildings):
    from collections import Counter

    sums = Counter()
    for (name, m, c), mesh in meshes.items():
        assert m in materials, m
        sums[name] += len(mesh["indices"]) // 3
    print(len(meshes), "batches", sum(sums.values()), "triangles", sums.most_common(10))
    with open(path, "w") as f:
        json.dump(
            {
                "materials": materials,
                "spawns": spawns,
                "buildings": buildings,
                "meshes": list(meshes.values()),
            },
            f,
            separators=(",", ":"),
            allow_nan=False,
        )
