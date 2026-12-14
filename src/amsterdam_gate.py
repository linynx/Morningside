"""Amsterdam Avenue, W 116th St. Local Z=0 is the threshold, raised by the site pass.

Dimensions and visual sources in output/amsterdam-gate. The iron doors are
posed open. Solids follow their actual positions, including the folded leaves.
"""

from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

import numpy as np

import geom
from landmarks import (
    ASH,
    BRONZE,
    DARK,
    LIGHT,
    PATINA,
    PEARL,
    RIDGE,
    SHADE,
    STONE,
    Frame,
    _lathe,
)
from stonework import _capture, _weld

GROUP = "Gate • Amsterdam"
X, Y = 117.88, -3.16
GOLD = "Amsterdam_Gilt"
PALE = "Ivory"
PEWTER = "Amsterdam_Iron"
GREEN = ("Yew dark", "Yew green", "Yew light")
PALETTE = {GOLD: "F8D887", PEWTER: "1E2529"}


def _clear(scene):
    """Extract the old pair of globes, slabs, pylons, bars and stray bench feet."""
    for mesh in scene["meshes"]:
        if mesh["name"] != "Ground • Terraces":
            continue
        m = mesh["material"]
        if m == "Granite" and not mesh["collision"]:
            continue
        if m not in ("Granite", "CutStone", "Ivory", "Black", "Glow", "Metal"):
            continue
        v = np.asarray(mesh["vertices"]).reshape(-1, 3)
        i = np.asarray(mesh["indices"]).reshape(-1, 3)
        x, y, z = v[i].transpose(2, 0, 1)
        mask = (x.min(1) >= 119.1) & (x.max(1) <= 120.90) & (y.min(1) >= -14.61) & (y.max(1) <= 10.61)
        if m == "Metal":
            mask = (
                (x.min(1) > 116.32)
                & (x.max(1) < 116.42)
                & (y.min(1) > -7)
                & (y.max(1) < 3)
                & (z.max(1) < 1)
            )
        if mask.any():
            used, indices = np.unique(i[~mask].ravel(), return_inverse=True)
            mesh.update(vertices=v[used].ravel().tolist(), indices=indices.tolist())


def _square(f, profile):
    """Cut stone or cast square moulding with sloping bevels."""
    for (z, r, _), (h, s, m) in pairwise(profile):
        for k in range(4):
            g = f.wall(0, 0, 0, k * pi / 2)
            g.q(m, (-r, -r, z), (r, -r, z), (s, -s, h), (-s, -s, h))
    z, r, m = profile[-1]
    f.q(m, (-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z))


def _pier(f):
    f.b(ASH, 0, 0, 0.61, 1.65, 1.65, 1.78, True)
    _square(
        f,
        [
            (-0.28, 0.95, None),
            (0.38, 0.95, ASH),
            (0.44, 0.90, SHADE),
            (0.48, 0.90, STONE),
            (0.53, 0.85, PALE),
            (1.58, 0.85, PALE),
            (1.63, 0.885, STONE),
            (1.685, 0.885, PALE),
            (1.74, 0.78, LIGHT),
        ],
    )
    for j in range(4):
        z = 1.74 + j * 1.06
        f.b(PALE if j % 2 == 0 else STONE, 0, 0, z + 0.53, 1.526, 1.526, 1.05, True)
        f.b(ASH, 0, 0, z, 1.5, 1.5, 0.014)
    _square(
        f,
        [
            (5.97, 0.767, None),
            (6.01, 0.81, PALE),
            (6.075, 0.81, LIGHT),
            (6.10, 0.78, SHADE),
            (6.31, 0.78, PALE),
            (6.34, 0.854, SHADE),
            (6.39, 0.854, PALE),
            (6.455, 0.944, SHADE),
            (6.54, 0.944, STONE),
            (6.58, 0.877, LIGHT),
            (6.61, 0.877, PALE),
        ],
    )
    for k in range(4):
        g = f.wall(0, 0, 0, k * pi / 2)
        for j in range(-6, 7):
            g.b(STONE, 0.124 * j, -0.797, 6.279, 0.075, 0.105, 0.10)
    f.b(STONE, 0, 0, 6.655, 1.03, 1.03, 0.10)
    _lathe(
        f,
        [
            (0.49, 6.705),
            (0.48, 6.77),
            (0.355, 6.816),
            (0.31, 6.88),
            (0.238, 6.93),
            (0.238, 7.0),
            (0.325, 7.035),
            (0.333, 7.096),
            (0.28, 7.131),
            (0.34, 7.15),
            (0.4, 7.22),
            (0.435, 7.305),
        ],
        [PALE, LIGHT, STONE, PALE, SHADE, LIGHT, STONE, SHADE, PALE, STONE, PALE],
        32,
    )
    # A lobed bell on a turned foot. Spiral highlights follow the cut flutes.
    rings = []
    for z, r, amp in [
        (7.305, 0.435, 0),
        (7.394, 0.476, 0.016),
        (7.68, 0.489, 0.022),
        (7.96, 0.569, 0.020),
        (8.092, 0.650, 0.012),
        (8.14, 0.67, 0),
    ]:
        ring = []
        for i in range(80):
            a = tau * i / 80
            radius = r + amp * cos(20 * a)
            ring.append((radius * cos(a), radius * sin(a), z))
        rings.append(ring)
    for a, b in pairwise(rings):
        for i in range(len(a)):
            f.q(PALE if i % 4 in (0, 1) else STONE, a[i - 1], a[i], b[i], b[i - 1])
    _lathe(
        f,
        [
            (0.67, 8.14),
            (0.675, 8.174),
            (0.72, 8.199),
            (0.722, 8.243),
            (0.694, 8.26),
            (0.674, 8.314),
            (0.539, 8.314),
            (0.48, 8.053),
            (0, 8.053),
        ],
        [STONE, SHADE, PALE, LIGHT, STONE, LIGHT, SHADE, ASH],
        40,
    )


def _line(f, m, arr, y, width):
    for (x, z), (u, h) in pairwise(arr):
        f.stroke(m, x, z, u, h, y, width)


def _curl(f, x, y, z, w, h, flip=1, m=DARK):
    # Opposed C scrolls of the pierced bands.
    for sign in (-1, 1):
        pts = [(x, z)]
        for i in range(10):
            a = 2.19 - i * 0.61
            r = 1 - 0.072 * i
            pts.append(
                (x + sign * w * (0.25 + r * 0.66 * cos(a)), z + flip * h * (0.505 + r * 0.465 * sin(a)))
            )
        _line(f, m, pts, y, 0.018)


def _lamp(f):
    _lathe(
        f,
        [
            (0.05, 4.195),
            (0.147, 4.222),
            (0.177, 4.28),
            (0.22, 4.292),
            (0.22, 4.335),
            (0.267, 4.648),
            (0.287, 4.67),
            (0.287, 4.701),
            (0.126, 4.786),
            (0.148, 4.826),
            (0.107, 4.87),
            (0, 4.87),
        ],
        [DARK, PATINA, DARK, RIDGE, PEARL, DARK, RIDGE, PEWTER, DARK, PATINA, DARK],
        8,
    )
    for j in range(8):
        g = f.wall(0, 0, 0, j * pi / 4)
        g.r(DARK, (0, -0.219, 4.33), (0, -0.273, 4.67), 0.018, 5)
        g.r(PATINA, (0, -0.281, 4.704), (0, -0.126, 4.79), 0.012, 4)
    _lathe(f, [(0.132, 4.857), (0.155, 4.884), (0.155, 4.926), (0.126, 4.948), (0, 4.948)], GOLD, 12)
    for j in range(6):
        g = f.wall(0, 0, 0, j * pi / 3)
        a = [(0.114, 4.921), (0.193, 5.013), (0.18, 5.067), (0.134, 5.086), (0.045, 5.036), (0, 5.066)]
        for (u, z), (v, h) in pairwise(a):
            g.r(GOLD, (0, u, z), (0, v, h), 0.018, 4)
        g.sphere(GOLD, 0, 0.171, 5.08, 0.027, n=6)
    f.cylinder(GOLD, 0, 0, 5.018, 0.038, 0.025, 0.168, 8)
    f.sphere(GOLD, 0, 0, 5.116, 0.045, n=6)


def _jamb(f):
    f.b(ASH, 0, 0, 0.016, 0.841, 0.835, 0.578, True)
    _square(f, [(0.302, 0.42, None), (0.344, 0.362, PALE), (0.407, 0.362, PEWTER), (0.497, 0.308, PATINA)])
    for z, h, r in [
        (0.54, 0.084, 0.674),
        (1.314, 0.058, 0.641),
        (1.538, 0.05, 0.65),
        (2.935, 0.059, 0.65),
        (3.122, 0.065, 0.665),
        (3.897, 0.066, 0.694),
    ]:
        f.b(PEWTER, 0, 0, z, r, r, h)
        f.b(RIDGE, 0, 0, z + h * 0.5, r + 0.015, r + 0.015, 0.016)
    for k in range(4):
        g = f.wall(0, 0, 0, k * pi / 2)
        for x, w in ((-0.291, 0.057), (0, 0.038)):
            g.b(PEWTER, x, -0.291, 2.15, w, 0.056, 3.466, True)
        for x in (-0.143, 0.143):
            for z, h in (
                (0.57, 0.325),
                (0.901, 0.316),
                (1.369, 0.144),
                (1.58, 0.316),
                (2.566, 0.325),
                (3.162, 0.339),
                (3.513, 0.325),
            ):
                _curl(g, x, -0.302, z, 0.141, h)
            for s in (-1, 1):
                g.b(DARK, x + s * 0.067, -0.303, 2.217, 0.023, 0.029, 0.91)
        _curl(g, 0, -0.272, 3.93, 0.334, 0.248, 1, PATINA)
        g.r(DARK, (0, -0.272, 3.908), (0, -0.075, 4.172), 0.035, 5)
    f.cylinder(DARK, 0, 0, 3.89, 0.076, 0.075, 0.353, 8)
    _lamp(f)


def _palm(f, u, z):
    # Half of the gilt palmette that joins when the two leaves are closed.
    for i in range(3):
        points = []
        for j in range(15):
            t = j / 14
            x = u - (0.12 + 0.087 * i) * sin(pi * t) ** 1.72 - 0.103 * i * t
            h = z + (0.682 - 0.084 * i) * t
            points.append((x, h))
        for j, ((x, h), (a, b)) in enumerate(pairwise(points)):
            width = 0.009 + 0.031 * sin(pi * (j + 0.5) / 14) ** 1.35
            f.r(GOLD, (x, 0, h), (a, 0, b), width, 5)
    _curl(f, u - 0.165, -0.033, z + 0.006, 0.16, 0.146, 1, GOLD)


def _fence(f, L, leaf=False, side=False):
    count = round(L / 0.172)
    dx = L / count
    bottom = 0.106 if leaf else 0.325

    def top(a):
        return 3.088 + (
            0.878 * (0.5 - 0.5 * cos(pi * max(0, min(1, (a / L - 0.11) / 0.81))))
            if leaf and not side
            else 0
        )

    for h in [bottom, bottom + 0.252, 1.317, 1.504]:
        f.b(PEWTER, L / 2, 0, h, L, 0.078, 0.052)
    if not leaf:
        f.b(ASH, L / 2, 0, 0.023, L, 0.387, 0.512, True)
        f.b(PALE, L / 2, 0, 0.295, L, 0.423, 0.061)
    for i in range(count + 1):
        x = i * dx
        h = top(x)
        w = 0.052 if i in (0, count) else 0.033
        f.b(PEWTER, x, 0, (bottom + h + 0.39) / 2, w, 0.04, h + 0.39 - bottom, True)
        f.b(PATINA, x, 0, h + 0.071, 0.06, 0.059, 0.063)
        f.cylinder(DARK, x, 0, h + 0.39, 0.027, 0.008, 0.231, 5)
        f.cylinder(PATINA, x, 0, h + 0.147, 0.043, 0.017, 0.112, 5)
        for s in (-1, 1):
            f.t(PEWTER, (x, 0, h + 0.1), (x + s * 0.067, 0, h + 0.242), (x, 0, h + 0.175))
        if not i:
            continue
        for k in (0, -0.19):
            f.r(DARK, (x - dx, 0, top(x - dx) + k), (x, 0, h + k), 0.038, 4)
        for q in [bottom + 0.037, 1.346, h - 0.165]:
            _curl(f, x - dx * 0.5, -0.004, q, dx * 0.51, 0.157)
    if leaf:
        for j in range(7):
            _curl(f, L - dx, -0.032, 1.56 + j * (top(L) - 1.8) / 7, dx * 0.93, (top(L) - 1.8) / 7)
        if not side:
            _palm(f, L, top(L) + 0.046)
        for z in (0.431, 1.394, 2.907):
            f.cylinder(PATINA, 0, 0, z - 0.127, 0.069, 0.069, 0.254, 8)
            f.b(DARK, 0.082, 0, z, 0.202, 0.091, 0.09)
    else:
        for i in (0, 0.5, 1):
            f.b(DARK, L * i, 0, 1.95, 0.089, 0.095, 3.29, True)
            f.sphere(PATINA, L * i, 0, 3.57, 0.076, n=6)


def _plant(f, rng):
    _square(f, [(0.055, 0.449, None), (0.601, 0.506, PEWTER), (0.64, 0.526, PATINA), (0.705, 0.526, DARK)])
    f.b(DARK, 0, 0, 0.197, 0.857, 0.857, 0.647, True)
    f.cylinder(BRONZE, 0, 0, 0.702, 0.041, 0.024, 0.498, 7)
    f.sphere(GREEN[0], 0, 0, 1.349, 0.496, 0.487, 0.489, n=8)
    for j in range(16):
        a = j * tau / 16
        f.sphere(GREEN[j % 2], 0.33 * cos(a), 0.33 * sin(a), 0.718, 0.151, 0.134, 0.112, n=6)
    for j in range(354):
        u = rng.uniform(-1, 1)
        a = rng.random() * tau
        r = (1 - u * u) ** 0.5 * rng.uniform(0.446, 0.505)
        x, y, z = r * cos(a), r * sin(a), 1.355 + u * 0.48
        m = GREEN[0 if u < -0.335 else (2 if rng.random() < 0.26 and u > 0.24 else 1)]
        s = rng.uniform(0.033, 0.071)
        f.t(
            m,
            (x - s * sin(a), y + s * cos(a), z - s),
            (x + s * sin(a), y - s * cos(a), z - s),
            (x + 0.093 * cos(a), y + 0.093 * sin(a), z + s),
        )


def refine(scene):
    _clear(scene)
    scene["materials"].update({k: list(bytes.fromhex(v)) for k, v in PALETTE.items()})
    rng = Random(116)
    with _capture() as detail:
        geom.group(GROUP)
        f = Frame(X, Y, 0, pi / 2)
        for sign in (-1, 1):
            _pier(f.wall(sign * 8.55, 0.31, 0))
            _jamb(f.wall(sign * 3.11, 0, 0))
            _fence(f.wall(sign * 3.41, 0, 0, 0 if sign > 0 else pi), 4.41)
            _fence(f.wall(sign * 2.842, 0.247, 0, pi / 2 - sign * 0.084), 2.838, True)
            # Smaller wicket folded along the outer side of the stone pier.
            _fence(f.wall(sign * 9.438, 0.084, 0, pi / 2 - sign * 0.022), 2.952, True, True)
            for u in ((4.345, 5.626, 6.907) if sign<0 else (6.907,)):
                _plant(f.wall(sign * u, -0.758, 0), rng)
            end = f.wall(sign * 12.805, 0.016, 0)
            end.b(PALE, 0, 0, 1.47, 0.632, 0.66, 3.48, True)
            end.b(ASH, 0, 0, 0.124, 0.761, 0.729, 0.724, True)
            end.b(STONE, 0, 0, 3.261, 0.866, 0.794, 0.137)
            end.cylinder(STONE, 0, 0, 3.33, 0.205, 0.131, 0.142, 12)
            end.sphere(PALE, 0, 0, 3.555, 0.133, n=10)
            end.b(ASH, 0, -1.437, 0.386, 0.481, 2.671, 1.316, True)
            end.b(PALE, 0, -1.437, 1.047, 0.573, 2.68, 0.145)
            end.b(STONE, 0, -1.437, 1.189, 0.627, 2.689, 0.146)
            for j in range(15):
                end.b(DARK, 0, -0.357 - 0.164 * j, 2.178, 0.034, 0.039, 1.88, True)
            for z in (1.418, 2.791, 2.965):
                end.b(PEWTER, 0, -1.438, z, 0.06, 2.519, 0.06)
        # Turn the south wall into the existing avenue boundary.
        f.b(ASH, -13.337, -2.227, 0.356, 1.102, 0.476, 1.232, True)
        f.b(STONE, -13.337, -2.227, 1.079, 1.116, 0.562, 0.215)
    for m in detail.values():
        _weld(m, sharp=True)
        scene["meshes"].append(m)
