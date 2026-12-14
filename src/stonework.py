"""Low Library sculpture and stonecutting pass for the browser exporter.

Call refine(scene) once, before material assignment and batching.  Distances
are metres in the campus frame.  The emitted details are a reconstruction
from references/landmarks/{Alma4,Low4,Low19,Low22,Low23}; no image is used
on the model.  Spawns and collision triangles remain exactly as authored.
"""

from collections import Counter
from contextlib import contextmanager
from itertools import pairwise
from math import cos, pi, sin, sqrt, tau
from random import Random

import numpy as np
import geom
from landmarks import (
    Frame,
    _lathe,
    _arch,
    _ribbon,
    _sculpt,
    _drape,
    ASH,
    BRONZE,
    DARK,
    GILT,
    GLASS,
    LIGHT,
    PATINA,
    PEARL,
    RIDGE,
    SHADE,
    SKY,
    STONE,
    GRN,
)

ALMA = "Low • Alma Mater"
HALL = "Low • Rotunda and portico"
STEPS = "Ground • Terraces"
BLUE = "Oculus blue"
CUT = "CutStone"
RUNS = (
    (106, 10, 20, 0, 2, 13),
    (42.2, 40, 44, 2, 3.2, 7),
    (42.2, 44, 48, 3.2, 4.5, 8),
    (42.2, 50.5, 54, 4.5, 6, 9),
    (26, 59.5, 71.5, 6, 9, 18),
)


@contextmanager
def _capture():
    previous, active = geom.meshes, geom.active
    geom.meshes = {}
    try:
        yield geom.meshes
    finally:
        geom.meshes = previous
        geom.group(active)


def _weld(mesh, sharp=False):
    """Share vertices on continuous surfaces. Keep distinct normals on creases.

    WebGL can now computeVertexNormals on the statue, which started out as
    tens of thousands of disconnected flat quads. The adjacency test works
    at a shared edge; a fold merely touching its neighbour is never welded.
    """
    v = np.asarray(mesh["vertices"]).reshape(-1, 3)
    i = np.asarray(mesh["indices"]).reshape(-1, 3)
    t = v[i]
    normals = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    area = np.linalg.norm(normals, axis=1)
    keep = area > 1.0e-9
    i = i[keep]
    normals = normals[keep] / area[keep, None]
    # Preserve first use order to retain locality in the delta packet.
    coords, inverse = np.unique(v, axis=0, return_inverse=True)
    i = inverse.reshape(-1)[i]
    if sharp:
        boundary = cos(33 * pi / 180)
        edges = {}
        labels = list(range(i.size))

        def root(a):
            while labels[a] != a:
                labels[a] = labels[labels[a]]
                a = labels[a]
            return a

        for j, face in enumerate(i.tolist()):
            for p in range(3):
                q = (p + 1) % 3
                key = face[p], face[q]
                match = edges.pop(key[::-1], None)
                if match is None:
                    edges[key] = (j, 3 * j + p, 3 * j + q)
                elif np.dot(normals[j], normals[match[0]]) > boundary:
                    labels[root(3 * j + p)] = root(match[2])
                    labels[root(3 * j + q)] = root(match[1])
        coords = coords[i.ravel()]
        i = np.fromiter((root(k) for k in range(len(labels))), dtype="i")
    _, order, ids = np.unique(i.ravel(), return_index=True, return_inverse=True)
    reorder = np.argsort(order)
    mesh["vertices"] = coords[i.ravel()[order[reorder]]].ravel().tolist()
    mesh["indices"] = np.argsort(reorder)[ids].ravel().tolist()


def _old_hall(root):
    """Recreate only the old cards and components replaced by relief."""
    geom.group(HALL)
    _coping(root, True)
    for i in range(4):
        k = root.wall(0, 0, 0, i * pi / 2).wall(0, 11, 0)
        for j in range(25):
            k.b(STONE, (j - 12) * 0.54, 0.15, 14.52, 0.115, 0.32, 1.03)
        for j in range(6):
            k.b(STONE, (j - 2.5) * 2.54, 0.15, 14.55, 0.42, 0.61, 1.06)
        k.b(STONE, 0, 0.6, 20.47, 13.2, 0.45, 10.35)
        _arch(k, 0, 0.25, 16.65, 5.91, 0.54, SKY, STONE, 28, leaded=True)
        for j in range(16):
            a = (j + 0.5) * pi / 16
            k.sphere(
                GILT,
                6.18 * cos(a),
                0.128,
                16.65 + 6.18 * sin(a),
                0.133,
                0.077,
                0.133,
                n=6,
            )
        k.b(SHADE, 0, 0.11, 16.56, 13.29, 0.72, 0.23)
        if i == 0:
            for x in (-4.73, -1.53, 1.53, 4.73):
                k.b(STONE, x, -0.21, 15.33, 0.83, 0.85, 0.27)
                k.cylinder(LIGHT, x, -0.21, 15.46, 0.38, 0.22, 1.47, 10)
                k.sphere(LIGHT, x, -0.21, 16.86, 0.33, 0.22, 0.22)
                k.sphere(LIGHT, x, -0.21, 17.28, 0.191, 0.214, 0.29)
    _lathe(
        root,
        [
            (14.1, 24.1),
            (11.3, 24.1),
            (10.9, 24.35),
            (10.5, 24.4),
            (9.45, 26.46),
            (7.52, 28.82),
            (5.47, 30.12),
            (3, 30.83),
            (0, 31.02),
        ],
        (STONE, GILT, SHADE, GLASS, GLASS, GLASS, GLASS, GLASS),
        48,
        reverse=True,
    )
    root.cylinder(GILT, 0, 0, 25.39, 1.27, 0.55, 0.48, 24)
    root.sphere(PEARL, 0, 0, 25.28, 1.09, 1.09, 0.48, 16)


def _coping(f, previous):
    """The horizontal drum cap needs a clear centre over the inner dome."""
    for i in range(8):
        v, w = (15.8, 8.34) if i % 2 == 0 else (24.14 / sqrt(2), 7.46 / sqrt(2))
        g = f.wall(0, 0, 0, i * pi / 4)
        a, b = (-w, -v, 30.189), (w, -v, 30.189)
        if previous:
            g.t(SHADE, a, b, (0, 0, 30.189))
        else:
            g.q(
                SHADE,
                a,
                b,
                (w * 0.44, -v * 0.44, 30.189),
                (-w * 0.44, -v * 0.44, 30.189),
            )


def _steps(previous):
    """Slabs with a riser, eased nose and a shallow, recessed bed joint."""
    geom.group(STEPS)
    variation = Random(1911)
    for width, y0, y1, z0, z1, count in RUNS:
        rng = Random(583 + count + int(y0 * 128))
        rise = (z1 - z0) / count
        depth = (y1 - y0) / count
        for j in range(count):
            y, z = y0 + j * depth, z0 + (j + 1) * rise
            stride = 1.94 if width < 60 else 2.28
            u = -width / 2 + stride * (0.17 if j % 2 else 0.68)
            cuts = [-width / 2]
            while u < width / 2 - 0.06:
                cuts.append(u)
                u += stride + rng.uniform(-0.065, 0.065)
            cuts.append(width / 2)
            if previous:
                geom.box("Band", 0, y - 0.009, z - 0.036, width, 0.025, 0.035)
                geom.box("Ivory", 0, y - 0.005, z - 0.009, width, 0.042, 0.018)
                for u in cuts[1:-1]:
                    a, b = u - 0.011, u + 0.011
                    geom.quad(
                        "Shade",
                        (a, y - 0.022, z + 0.004),
                        (b, y - 0.022, z + 0.004),
                        (b, y + depth, z + 0.004),
                        (a, y + depth, z + 0.004),
                    )
                    geom.quad(
                        "Shade",
                        (a, y - 0.024, z - rise),
                        (b, y - 0.024, z - rise),
                        (b, y - 0.024, z + 0.004),
                        (a, y - 0.024, z + 0.004),
                    )
                continue
            for start, end in pairwise(cuts):
                stone = variation.choice([CUT, CUT, CUT, CUT, "Mortar", "Sand", STONE])
                a, b = start + 0.005, end - 0.005
                crown = 0.010 + variation.random() * 0.003
                # Cross-section wraps around each slab. Heights remain within
                # 13 mm of the original stair collider even at the arris.
                profile = [
                    (-0.010, -rise + 0.005),
                    (-0.018, -rise + 0.018),
                    (-0.018, -0.031),
                    (-0.024, -0.024),
                    (-0.024, -0.004),
                    (-0.016, 0.006),
                    (-0.002, crown),
                    (depth - 0.009, crown),
                ]
                verts = [(x, y + v, z + w) for v, w in profile for x in (a, b)]
                ind = [
                    k + p
                    for k in range(0, len(verts) - 2, 2)
                    for p in (0, 1, 3, 0, 3, 2)
                ]
                geom.emit(stone, verts, ind)
                # Recess lines sit behind the top and front of the slab.
                if start > -width / 2:
                    lo, hi = start - 0.005, start + 0.005
                    geom.quad(
                        "Shade",
                        (lo, y - 0.014, z + 0.004),
                        (hi, y - 0.014, z + 0.004),
                        (hi, y + depth - 0.009, z + 0.004),
                        (lo, y + depth - 0.009, z + 0.004),
                    )
                    geom.quad(
                        "Shade",
                        (lo, y - 0.014, z - rise + 0.011),
                        (hi, y - 0.014, z - rise + 0.011),
                        (hi, y - 0.014, z + 0.004),
                        (lo, y - 0.014, z + 0.004),
                    )
            geom.quad(
                "Shade",
                (-width / 2, y - 0.013, z - rise + 0.003),
                (width / 2, y - 0.013, z - rise + 0.003),
                (width / 2, y - 0.013, z - rise + 0.02),
                (-width / 2, y - 0.013, z - rise + 0.02),
            )


def _framed_arc(f, z, rings, colors, segments=44, full=False):
    """A radial moulding on a wall, returned towards the spring line."""
    for j in range(segments):
        a, b = [k * (tau if full else pi) / segments for k in (j, j + 1)]

        def p(t, row):
            r, y = row
            return (r * cos(t), y, z + r * sin(t))

        for col, (inner, outer) in zip(colors, pairwise(rings)):
            f.q(col, p(a, inner), p(a, outer), p(b, outer), p(b, inner))


def _windows(f):
    """A half-round screen, bronze lattice and two rows of coffered soffits.

    Local inward normal is -Y.  The reveal is inside the upper-floor cutout
    (13 m radius) so the roof slab never crosses the new glazing.
    """
    radius = 5.91
    base = 16.65

    def arc(t, r, y):
        return r * cos(t), y, base + r * sin(t)

    for j in range(44):
        a, b = j * pi / 44, (j + 1) * pi / 44
        f.t(SKY, (0, 11.40, base), arc(a, radius, 11.40), arc(b, radius, 11.40))
        p, q = arc(a, 6.49, 9.53), arc(b, 6.49, 9.53)

        def lip(x):
            return (x, sqrt(11.10**2 - x * x), 24.15)

        f.q(STONE, p, lip(p[0]), lip(q[0]), q)
    for side in (-1, 1):
        f.b(STONE, side * 6.545, 10.5, 20.37, 0.11, 1.94, 7.44)
        # Springing on the end piers leaves the width behind the statues open.
        f.b(STONE, side * 6.179, 10.50, 15.81, 0.645, 1.85, 1.34)
        f.b(SHADE, side * 6.179, 10.50, 16.49, 0.684, 2.04, 0.118)
        f.b(LIGHT, side * 6.179, 10.50, 16.594, 0.772, 2.213, 0.126)
    f.b(STONE, 0, 11.50, 15.88, 13.2, 0.20, 1.47)
    f.b(SHADE, 0, 11.25, 16.56, 13.26, 0.39, 0.23)
    f.b(LIGHT, 0, 11.22, 16.64, 13.31, 0.47, 0.074)
    # The small square lights are crossed by a second diamond mesh.
    for j in range(-8, 9):
        x = radius * j / 9
        h = sqrt(radius**2 - x * x)
        if j % 3 == 0:
            f.b(BRONZE, x, 11.30, base + h / 2, 0.122, 0.142, h)
            f.panel(DARK, x - 0.02, 11.222, base + h / 2, 0.045, h)
        else:
            f.panel(DARK, x, 11.351, base + h / 2, 0.033, h)
    for j in range(1, 9):
        h = radius * j / 9
        f.panel(DARK, 0, 11.34, base + h, 2 * sqrt(radius**2 - h * h), 0.036)
    for sign in (-1, 1):
        for j in range(-8, 13):
            # z = sign*x + offset in the circular segment
            k = radius * j / 9
            d = sqrt(2 * radius**2 - k * k)
            lo = max(-k, (-k - d) / 2)
            hi = (-k + d) / 2
            if hi - lo > 0.03:
                f.stroke(
                    BRONZE,
                    sign * lo,
                    base + lo + k,
                    sign * hi,
                    base + hi + k,
                    11.371 + 0.004 * sign,
                    0.019,
                )
    _framed_arc(
        f,
        base,
        [(5.91, 11.4), (5.91, 11.15), (5.82, 11.09), (5.82, 11.02), (5.94, 10.96)],
        [BRONZE, SHADE, LIGHT, STONE],
    )
    _framed_arc(
        f,
        base,
        [
            (5.94, 9.77),
            (5.83, 9.62),
            (5.83, 9.53),
            (5.92, 9.48),
            (6.04, 9.48),
            (6.07, 9.41),
            (6.16, 9.41),
            (6.25, 9.49),
            (6.35, 9.49),
            (6.40, 9.45),
            (6.46, 9.45),
            (6.49, 9.53),
        ],
        [LIGHT, SHADE, LIGHT, STONE, GILT, LIGHT, SHADE, STONE, SHADE, LIGHT, STONE],
    )
    for j in range(22):
        # Actual stepped recesses, with a small flower carved on the back.
        mid = pi * (j + 0.5) / 22
        for row in range(2):
            y = 9.77 + (row + 0.5) * 0.595

            def frame(inset, r):
                a = pi / 44 - inset / 5.94
                b = 0.2975 - inset
                return [
                    arc(mid + u, r, y + v)
                    for u, v in [(-a, -b), (a, -b), (a, b), (-a, b)]
                ]

            rings = [
                frame(0, 5.94),
                frame(0.046, 5.94),
                frame(0.071, 6.015),
                frame(0.087, 6.084),
            ]
            for (a, b), color in zip(pairwise(rings), (LIGHT, SHADE, BRONZE)):
                for n in range(4):
                    f.q(color, a[n - 1], a[n], b[n], b[n - 1])
            f.q("Shade", *rings[-1])

            def petal(angle, dist, r):
                return arc(mid + cos(angle) * dist / 6, r, y + sin(angle) * dist)

            for p in range(8):
                a = tau * p / 8
                f.q(
                    STONE,
                    petal(a - 0.39, 0.068, 6.008),
                    petal(a, 0.162, 6.042),
                    petal(a + 0.39, 0.068, 6.008),
                    arc(mid, 5.94, y),
                )
    # Radial cut lines read along the lip even from the floor.
    for j in range(1, 22):
        t = pi * j / 22
        f.q(
            SHADE,
            arc(t - 0.0018, 5.90, 9.472),
            arc(t + 0.0018, 5.90, 9.472),
            arc(t + 0.0018, 6.06, 9.472),
            arc(t - 0.0018, 6.06, 9.472),
        )


def _dais(f, j):
    """Marble figure on the gallery. Pose and drapery are approximations."""
    s = (-1) ** j
    x = 0.047 * s
    f.b(STONE, 0, 0, 15.31, 0.81, 0.82, 0.34)
    f.b(LIGHT, 0, 0, 15.47, 0.91, 0.88, 0.087)
    f.b(SHADE, 0, 0, 15.552, 0.66, 0.63, 0.092)
    _drape(
        f,
        [
            (15.59, 0, 0, 0.30, 0.23, 0.15),
            (15.68, 0, 0.01, 0.287, 0.226, 0.13),
            (16.12, -x, 0, 0.235, 0.192, 0.153),
            (16.4, 0, 0, 0.194, 0.157, 0.096),
            (16.81, x, 0.01, 0.245, 0.177, 0.101),
            (16.88, x, 0.015, 0.219, 0.149, 0.082),
            (16.93, x, 0.005, 0.074, 0.075, 0.05),
        ],
        24,
        LIGHT,
        9,
    )
    f.cylinder(LIGHT, x, 0, 16.91, 0.067, 0.083, 0.126, 8)
    f.sphere(LIGHT, x, -0.014, 17.073, 0.11, 0.116, 0.163, n=10)
    f.sphere(STONE, x, 0.027, 17.154, 0.127, 0.13, 0.099, n=10)
    for side in (-1, 1):
        reach = 1 if side == s else 0
        _sculpt(
            f,
            [
                (side * 0.176 + x, 0, 16.80, 0.09, 0.113),
                (side * 0.265 + x, -0.015, 16.58, 0.084, 0.092),
                (side * (0.226 + 0.089 * reach) + x, -0.136, 16.485, 0.089, 0.077),
                (
                    side * (0.114 + 0.124 * reach) + x,
                    -0.19,
                    16.37 + reach * 0.27,
                    0.048,
                    0.049,
                ),
            ],
            8,
            LIGHT,
        )
    _sculpt(
        f,
        [
            (x - 0.20, -0.08, 16.842, 0.059, 0.054),
            (x - 0.109, -0.156, 16.665, 0.081, 0.033),
            (0.11, -0.144, 16.457, 0.053, 0.034),
            (0.223, -0.095, 16.20, 0.035, 0.039),
            (0.238, -0.13, 15.73, 0.019, 0.023),
        ],
        7,
        STONE,
    )


def _gallery(f, n):
    # Openwork balustrade. Face shifted towards the hall to seat figures
    # directly on it, avoiding floating plinths in the former gallery.
    for i in range(6):
        u = (i - 2.5) * 2.54
        f.b(STONE, u, 10.02, 14.55, 0.416, 0.612, 1.06)
        f.b(SHADE, u, 10.021, 14.08, 0.54, 0.68, 0.11)
        f.b(LIGHT, u, 10.024, 14.99, 0.51, 0.68, 0.12)
    for i in range(5):
        for k in range(4):
            u = (i - 2) * 2.54 + (k - 1.5) * 0.528
            f.b(STONE, u, 10.02, 14.52, 0.064, 0.275, 1.021)
            for z in (14.29, 14.78):
                f.b(STONE, u, 10.02, z, 0.533, 0.23, 0.056)
                for s in (-1, 1):
                    f.stroke(
                        LIGHT,
                        u - 0.264,
                        z - 0.24 * s,
                        u + 0.264,
                        z + 0.24 * s,
                        9.934,
                        0.072,
                    )
    for z, w, h, d, m in [
        (15.077, 13.45, 0.14, 0.99, LIGHT),
        (14.015, 13.42, 0.089, 0.956, STONE),
        (13.37, 13.5, 0.081, 1.0, LIGHT),
        (12.325, 13.44, 0.063, 1.0, LIGHT),
        (11.976, 13.41, 0.086, 0.99, SHADE),
    ]:
        f.b(m, 0, 10.01, z, w, d, h)
    for j in range(52):
        f.b(STONE, (j - 25.5) * 0.255, 9.57, 13.466, 0.137, 0.236, 0.137)
    for j in range(4):
        x = (j - 1.5) * 3.2
        g = f.wall(x, 11, 3)
        # Skin over the 16-sided collision shaft, exactly following its taper.
        _lathe(g, [(0.548, 0.39), (0.494, 8.29)], GRN, 56)
        _lathe(
            g,
            [
                (0.675, 0.366),
                (0.688, 0.432),
                (0.665, 0.477),
                (0.58, 0.507),
                (0.566, 0.563),
                (0.545, 0.582),
            ],
            [SHADE, LIGHT, STONE, LIGHT, STONE],
            32,
        )
        _lathe(
            g,
            [
                (0.491, 8.016),
                (0.534, 8.072),
                (0.554, 8.103),
                (0.546, 8.145),
                (0.519, 8.177),
            ],
            [BRONZE, GILT, LIGHT, STONE],
            32,
        )
        for sign in (-1, 1):
            path = []
            for k in range(31):
                t = k * 3.73 * pi / 30
                r = 0.213 - 0.185 * k / 30
                path.append((sign * (0.545 + r * sin(t)), 8.44 + r * cos(t)))
            _ribbon(g, path, -0.677, 0.041, LIGHT, GILT)
        # Shallow seal and last band below the gallery mouldings.
        cartouche = f.wall(x, 10.07, 0)
        _framed_arc(
            cartouche,
            12.808,
            [(0.182, -0.044), (0.207, -0.063), (0.224, -0.058), (0.255, -0.018)],
            [SHADE, LIGHT, STONE],
            16,
            True,
        )
        if n == 0:
            _dais(f.wall(x - 0.06, 9.846, 0), j)
    # The diagonal pier meets the floor and turns towards the following bay.
    k = f.wall(8.74, 8.74, 0, -pi / 4)
    for m, y, z, w, h in [
        (ASH, -0.628, 3.157, 6.845, 0.24),
        (LIGHT, -0.639, 3.623, 6.88, 0.082),
        (LIGHT, -0.583, 13.163, 6.92, 0.062),
        (BRONZE, -0.625, 14.23, 6.9, 0.066),
    ]:
        k.b(m, 0, y + 0.077, z, w, 0.154, h)
    for row in range(13):
        z = 3.7 + row * 0.714
        k.panel(SHADE, 0, -0.519, z, 6.83, 0.013)
        for j in range(4):
            x = (j - 1.75 + 0.5 * (row % 2)) * 1.69
            k.panel(SHADE, x, -0.518, z + 0.356, 0.013, 0.687)
    _framed_arc(
        k,
        20,
        [
            (1.80, -0.568),
            (1.84, -0.629),
            (1.898, -0.631),
            (1.94, -0.70),
            (2.067, -0.70),
            (2.124, -0.654),
            (2.185, -0.652),
            (2.243, -0.548),
        ],
        [BRONZE, GILT, SHADE, STONE, LIGHT, SHADE, STONE],
        40,
        True,
    )


def _vault(f):
    # Close the blue plaster inner vault with smaller lathe rings. The surface
    # is opaque; daylight comes from the four clerestories, never the zenith.
    _coping(f, False)
    profile = [
        (14.1, 24.1),
        (11.3, 24.1),
        (11.07, 24.23),
        (10.92, 24.23),
        (10.86, 24.15),
        (10.72, 24.15),
        (10.58, 24.31),
        (10.5, 24.4),
    ]
    _lathe(
        f, profile, [STONE, LIGHT, GILT, SHADE, STONE, LIGHT, BRONZE], 80, reverse=True
    )
    radius = (10.5**2 + 6.62**2) / (2 * 6.62)
    from math import asin

    arc = asin(10.5 / radius)
    curve = [
        (radius * sin(arc * i / 18), 31.02 - radius * (1 - cos(arc * i / 18)))
        for i in range(18, -1, -1)
    ]
    _lathe(f, curve, BLUE, 80, reverse=True)
    # A shallow suspended diffuser. The early experimental moon was removed
    # in 1965 (https://news.columbia.edu/content/moon-glow-library).
    _lathe(
        f,
        [
            (0, 25.136),
            (0.29, 25.136),
            (0.327, 25.105),
            (0.43, 25.105),
            (0.623, 25.153),
            (0.895, 25.231),
            (0.979, 25.235),
            (1.021, 25.255),
            (1.025, 25.359),
            (0.949, 25.445),
            (0.711, 25.531),
            (0.161, 25.699),
            (0.127, 25.733),
            (0, 25.746),
        ],
        [
            PEARL,
            GILT,
            BRONZE,
            PEARL,
            PEARL,
            GILT,
            LIGHT,
            GILT,
            BRONZE,
            GILT,
            BRONZE,
            GILT,
            GILT,
        ],
        48,
    )
    for j in range(12):
        g = f.wall(0, 0, 0, j * tau / 12)
        g.r(GILT, (0, 0.434, 25.101), (0, 0.952, 25.235), 0.014, 5)
        if j % 3 == 0:
            g.r(BRONZE, (0, 0.907, 25.421), (0, 0.051, 27.47), 0.012, 5)


def _portico(f):
    # Stone abaci, volute backs, bead mouldings and the shadow of each flute.
    for n in range(10):
        g = f.wall((n - 4.5) * 3.02, -4.59, 3)
        _lathe(
            g,
            [
                (0.765, 0.153),
                (0.81, 0.167),
                (0.826, 0.195),
                (0.827, 0.221),
                (0.798, 0.277),
                (0.782, 0.313),
            ],
            [SHADE, STONE, LIGHT, STONE, SHADE],
            48,
        )
        _lathe(
            g,
            [
                (0.616, 0.498),
                (0.659, 0.535),
                (0.673, 0.558),
                (0.666, 0.579),
                (0.615, 0.602),
                (0.614, 0.631),
                (0.607, 0.65),
            ],
            [STONE, SHADE, LIGHT, STONE, SHADE, STONE],
            48,
        )
        # The fluted shaft, unlike the back of each volute, already carries
        # the proper channels. Do not cover them up with a plain cylinder.
        back = g.wall(0, 0, 0, pi)
        for sign in (-1, 1):
            path = []
            for k in range(32):
                a = k * 3.72 * pi / 31
                r = 0.239 - 0.201 * k / 31
                path.append((sign * (0.616 + r * sin(a)), 10.40 + r * cos(a)))
            _ribbon(back, path, -0.74, 0.043, LIGHT, STONE)
        for j in range(7):
            x = (j - 3) * 0.106
            g.sphere(STONE, x, -0.704, 10.392, 0.048, 0.039, 0.076, n=6)
            g.b(LIGHT, x, -0.706, 10.619, 0.082, 0.055, 0.092)
        # Raised chamfers on all four sides of the plinth.
        for j in range(4):
            edge = g.wall(0, 0, 0, j * pi / 2)
            edge.q(
                STONE,
                (-0.798, -0.798, 0.116),
                (0.798, -0.798, 0.116),
                (0.784, -0.784, 0.162),
                (-0.784, -0.784, 0.162),
            )
    # Bands of small raised leaves visible against the coffered ceiling.
    for j in range(-4, 5):
        for y in (-1.34, -3.18):
            g = f.wall(3.02 * j, y, 13.625)
            for k in range(10):
                a = k * tau / 10

                def p(theta, r, height):
                    return (r * cos(theta), r * sin(theta), height)

                g.q(
                    LIGHT,
                    p(a - 0.25, 0.138, -0.039),
                    p(a, 0.277, 0.021),
                    p(a + 0.25, 0.138, -0.039),
                    p(a, 0.083, -0.083),
                )
    for sign in (-1, 1):
        # Corner pins and rosette on the tablets, without inventing text.
        for x in (-0.298, 0.298):
            for z in (4.343, 4.697):
                f.r(
                    GILT,
                    (3.69 * sign + x, -0.408, z),
                    (3.69 * sign + x, -0.43, z),
                    0.014,
                    8,
                )
        f.r(BRONZE, (3.69 * sign, -0.3, 4.752), (3.69 * sign, -0.405, 4.752), 0.091, 16)
        f.r(GILT, (3.69 * sign, -0.404, 4.752), (3.69 * sign, -0.421, 4.752), 0.051, 16)
    # Scribe the broad terrace flags through to the entrance.
    for i in range(1, 6):
        y = -5.5 + i * 5.5 / 6
        f.q(
            SHADE,
            (-14.94, y - 0.009, 3.005),
            (14.94, y - 0.009, 3.005),
            (14.94, y + 0.009, 3.005),
            (-14.94, y + 0.009, 3.005),
        )
    for i in range(6):
        y = -5.5 + i * 5.5 / 6
        for j in range(-9, 10):
            x = (j + 0.5 * (i % 2)) * 1.51
            f.q(
                SHADE,
                (x - 0.008, y + 0.01, 3.005),
                (x + 0.008, y + 0.01, 3.005),
                (x + 0.008, y + 0.906, 3.005),
                (x - 0.008, y + 0.906, 3.005),
            )


def _plinth(f):
    # A mitred profile covering each stepped edge without touching the type.
    rows = [
        (1.324, 1.228, 0.016),
        (1.324, 1.228, 0.172),
        (1.301, 1.208, 0.224),
        (1.23, 1.157, 0.224),
        (1.219, 1.149, 0.269),
        (1.219, 1.149, 0.35),
        (1.184, 1.117, 0.388),
        (1.067, 1.083, 0.388),
        (1.023, 1.043, 0.437),
    ]
    colors = [ASH, STONE, CUT, SHADE, CUT, STONE, CUT, STONE]
    for j in range(4):
        s = j * pi / 2
        g = f.wall(0, 0, 0, s)

        def corner(row, side):
            a, b, z = row
            return (side * (b if j % 2 else a), -(a if j % 2 else b), z)

        for m, (a, b) in zip(colors, pairwise(rows)):
            g.q(m, corner(a, -1), corner(a, 1), corner(b, 1), corner(b, -1))
    # The recessed block immediately under the open book is on the throne.
    k = f.wall(0, 0, 1.337)
    k.panel(BRONZE, 0, -0.956, 0.070, 0.51, 0.093)
    k.panel(PATINA, 0, -0.963, 0.067, 0.491, 0.081)
    for s in (-1, 1):
        k.b(RIDGE, s * 0.277, -0.947, 0.075, 0.028, 0.038, 0.116)
        k.b(RIDGE, s * 0.277, -0.948, 0.018, 0.054, 0.041, 0.024)


def _faces(m):
    points = np.asarray(m["vertices"]).reshape(-1, 3)
    tri = np.asarray(m["indices"]).reshape(-1, 3)
    return (points[tri] * 1000).round().astype("i4").reshape(-1, 9)


def refine(scene):
    """Refine the shared scene in memory. No change to its physical envelope."""
    if BLUE in scene["materials"]:
        raise ValueError("The stonework pass has already run.")
    field = Frame(0, 102, 6)
    with _capture() as old:
        _old_hall(field)
        _steps(True)
    with _capture() as additions:
        _steps(False)
        geom.group(HALL)
        for i in range(4):
            k = field.wall(0, 0, 0, i * pi / 2)
            _windows(k)
            _gallery(k, i)
        _vault(field)
        _portico(Frame(0, 77, 6))
        geom.group(ALMA)
        _plinth(Frame(0, 49, 4.5))
    scene["materials"].update({BLUE: [45, 77, 109], CUT: [176, 165, 152]})
    for m in scene["meshes"]:
        if m["collision"] or m["name"] not in (HALL, STEPS, ALMA):
            continue
        key = m["name"], m["material"], False
        if key in old:
            # Match triangles by all nine coordinates; a whole-material or
            # AABB delete would also clip unrelated cornices and lettering.
            removed = Counter(v.tobytes() for v in _faces(old.pop(key)))
            keep = np.fromiter(
                (v.tobytes() not in removed for v in _faces(m)), dtype=bool
            )
            if np.count_nonzero(~keep) != removed.total():
                raise ValueError(f"Unexpected source geometry in {key}")
            m["indices"] = (
                np.asarray(m["indices"]).reshape(-1, 3)[keep].ravel().tolist()
            )
        if key in additions:
            add = additions.pop(key)
            n = len(m["vertices"]) // 3
            m["vertices"].extend(add["vertices"])
            m["indices"].extend(n + i for i in add["indices"])
        if m["name"] != STEPS or m["material"] in (
            "Shade",
            "Band",
            "Ivory",
            "Sand",
            "Mortar",
        ):
            _weld(m, m["name"] == ALMA)
    if old:
        raise ValueError(f"Missing source mesh groups: {list(old)}")
    for m in additions.values():
        _weld(m, m["name"] == ALMA)
        scene["meshes"].append(m)
    for m in scene["meshes"]:
        if m["name"] == STEPS and m["material"] == "Limestone":
            m["material"] = CUT
    return scene
