"""Candid groups to give the Blender promenade scale. No identifiable people."""

from math import cos, sin, tau
from random import Random

import bpy
from mathutils import Vector

from photography import rgb

PALETTE = [
    "24262d",
    "3b4958",
    "e1d8c4",
    "a34528",
    "3b5341",
    "795740",
    "314866",
    "567899",
    "987048",
    "653335",
    "5b5959",
    "bb8d43",
    "141419",
    "463124",
    "c9906e",
    "905f47",
    "6c4333",
    "e9b998",
    "c3ac86",
    "b7c2c3",
    "e4b255",
    "863225",
    "312823",
    "2b3032",
]


def build_life(col):
    mats = []
    for i, h in enumerate(PALETTE):
        m = bpy.data.materials.new(f"Campus • wool {i:02d}")
        m.use_nodes = True
        m.diffuse_color = rgb(bytes.fromhex(h))
        bs = m.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = m.diffuse_color
        bs.inputs["Roughness"].default_value = 0.66
        if i < 12:
            bs.inputs["Sheen Weight"].default_value = 0.18
        mats.append(m)
    r = Random(2905)

    def person(x, y, z, yaw, sitting=False, duffel=True):
        # +Y is the back of the figure. In a seated pose the pelvis pivots over the stair.
        pts = []
        tri = []
        mi = []

        def shape(colour, rings, n=10):
            first = len(pts)
            for j, (u, v, h, a, b) in enumerate(rings):
                for k in range(n):
                    ang = tau * k / n
                    pts.append((u + a * cos(ang), v + b * sin(ang), h))
                    if j > 0:
                        lo = first + (j - 1) * n
                        i = lo + k
                        f = lo + (k + 1) % n
                        tri.append((i, f, f + n, i + n))
                        mi.append(colour)
            tri.append(tuple(first + k for k in reversed(range(n))))
            mi.append(colour)
            tri.append(tuple(first + (len(rings) - 1) * n + k for k in range(n)))
            mi.append(colour)

        def limb(colour, p, q, a, b, n=9):
            p, q = Vector(p), Vector(q)
            axis = (q - p).normalized()
            u = axis.orthogonal().normalized()
            v = axis.cross(u)
            start = len(pts)
            for j, (t, f) in enumerate(
                (
                    (-0.07, 0.48),
                    (0.04, 1),
                    (0.32, 1.06),
                    (0.83, 0.97),
                    (1.02, 0.88),
                    (1.08, 0.32),
                )
            ):
                mid = p.lerp(q, t)
                for i in range(n):
                    ang = tau * i / n
                    pts.append(
                        mid
                        + (u * cos(ang) + v * sin(ang)) * ((a * (1 - t) + b * t) * f)
                    )
                    if j:
                        k = start + n * (j - 1)
                        lo = k + i
                        hi = k + (i + 1) % n
                        tri.append((lo, hi, hi + n, lo + n))
                        mi.append(colour)

        jacket = r.choice([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 23])
        hair = r.choice([12, 12, 13, 13, 18, 22])
        skin = r.choice([14, 15, 16, 17])
        pants = r.choice([0, 1, 5, 6, 7, 10, 12])
        shoe = r.choice([2, 19, 12, 22])
        bag = r.choice([0, 5, 6, 13, 21])
        slim = r.random() < 0.51
        size = r.uniform(0.90, 0.99) if slim else r.uniform(0.95, 1.075)
        w = 0.92 if slim else 1.025
        shift = 0.028 if sitting else r.uniform(-0.031, 0.031)
        base = 0.104 if sitting else 0.887
        phone = r.random() < 0.43
        coat = r.random() < 0.34 and not sitting
        for side in (-1, 1):
            hx = 0.096 * side
            hip = (hx, 0, base)
            if sitting:
                knee = (hx * 1.13, -0.438, 0.17)
                ankle = (hx * 1.30, -0.57, -0.228)
            else:
                knee = (hx * 1.09, side * 0.052 - 0.022, 0.498)
                ankle = (hx * r.uniform(1.2, 1.62), side * 0.105, 0.103)
            limb(pants, hip, knee, 0.105, 0.084)
            limb(pants, knee, ankle, 0.085, 0.062)
            a, b, h = ankle
            shape(
                shoe,
                [
                    (a, b - 0.044, h - 0.097, 0.058, 0.143),
                    (a, b - 0.042, h - 0.071, 0.066, 0.148),
                    (a, b - 0.049, h - 0.032, 0.066, 0.134),
                    (a, b - 0.01, h + 0.025, 0.05, 0.077),
                ],
            )
            shape(
                2 if shoe not in (12, 22) else 0,
                [
                    (a, b - 0.042, h - 0.102, 0.065, 0.15),
                    (a, b - 0.042, h - 0.083, 0.067, 0.15),
                ],
            )
            shoulder = (0.20 * side * w, -shift, base + 0.49)
            elbow = (0.237 * side * w, -0.042, base + 0.211)
            hand = (0.234 * side * w, -0.104, base - 0.033)
            if sitting:
                elbow = (0.218 * side, -0.21, base + 0.225)
                hand = (0.11 * side, -0.41, base + 0.19)
            if phone and side == 1:
                elbow = (0.215, -0.09, base + 0.231)
                hand = (0.102, -0.291, base + 0.421)
                limb(
                    12,
                    (0.093, -0.299, base + 0.38),
                    (0.090, -0.321, base + 0.526),
                    0.027,
                    0.032,
                    6,
                )
            if duffel and side == -1 and not sitting:
                elbow = (-0.249, -0.075, base + 0.255)
                hand = (-0.147, -0.19, base + 0.42)
            limb(jacket, shoulder, elbow, 0.086, 0.075)
            limb(jacket, elbow, hand, 0.076, 0.056)
            limb(
                skin,
                hand,
                tuple(1.24 * a - 0.24 * b for a, b in zip(hand, elbow)),
                0.041,
                0.037,
            )
        shape(
            jacket,
            [
                (0, 0, base - (0.27 if coat else 0.045), 0.218 * w, 0.155),
                (0, 0, base + 0.052, 0.217 * w, 0.15),
                (0, 0.004, base + 0.193, 0.193 * w, 0.14),
                (0, -shift * 0.76, base + 0.39, 0.227 * w, 0.15),
                (0, -shift, base + 0.5, 0.238 * w, 0.134),
                (0, -shift, base + 0.557, 0.175 * w, 0.101),
                (0, -shift, base + 0.58, 0.079, 0.074),
            ],
            14,
        )
        shape(
            skin,
            [
                (0, -shift, base + 0.542, 0.064, 0.062),
                (0, -shift - 0.01, base + 0.66, 0.062, 0.061),
            ],
        )
        head = -shift - (0.088 if phone else 0.041)
        h = base + 0.742
        shape(
            skin,
            [
                (0, head - 0.048, h - 0.115, 0.047, 0.036),
                (0, head - 0.027, h - 0.088, 0.078, 0.081),
                (0, head, h - 0.006, 0.092, 0.111),
                (0, head, h + 0.083, 0.087, 0.084),
                (0, head, h + 0.121, 0.053, 0.059),
            ],
            14,
        )
        shape(
            hair,
            [
                (0, head + 0.045, h - (0.23 if slim else 0.064), 0.079, 0.065),
                (0, head + 0.028, h - 0.006, 0.104, 0.092),
                (0, head, h + 0.067, 0.111, 0.125),
                (0, head + 0.007, h + 0.117, 0.093, 0.095),
                (0, head + 0.012, h + 0.151, 0.034, 0.039),
            ],
            14,
        )
        if slim and r.random() < 0.6:
            limb(
                hair,
                (0, head + 0.095, h + 0.033),
                (0.062, head + 0.17, h - 0.236),
                0.061,
                0.04,
            )
        shape(
            r.choice([jacket, 2, 9, 10, 18]),
            [
                (0, -shift, base + 0.505, 0.157, 0.14),
                (0, -shift, base + 0.574, 0.146, 0.136),
                (0, -shift, base + 0.62, 0.107, 0.101),
            ],
        )
        if duffel:
            shape(
                bag,
                [
                    (0, 0.169, base + 0.037, 0.117, 0.08),
                    (0, 0.183, base + 0.098, 0.176, 0.105),
                    (0, 0.179, base + 0.332, 0.179, 0.10),
                    (0, 0.166, base + 0.455, 0.149, 0.091),
                    (0, 0.151, base + 0.488, 0.075, 0.068),
                ],
                12,
            )
            shape(
                23,
                [
                    (0, 0.267, base + 0.073, 0.11, 0.047),
                    (0, 0.265, base + 0.208, 0.125, 0.041),
                ],
            )
            for sign in (-1, 1):
                limb(
                    bag,
                    (sign * 0.139, 0.155, base + 0.433),
                    (sign * 0.147, -0.014, base + 0.568),
                    0.031,
                    0.029,
                )
                limb(
                    bag,
                    (sign * 0.147, -0.014, base + 0.568),
                    (sign * 0.137, -0.16, base + 0.31),
                    0.027,
                    0.024,
                )
        mesh = bpy.data.meshes.new("Fall semester")
        mesh.from_pydata(pts, [], tri)
        for m in mats:
            mesh.materials.append(m)
        mesh.polygons.foreach_set("material_index", mi)
        mesh.shade_smooth()
        mesh.update()
        obj = bpy.data.objects.new("Between classes", mesh)
        col.objects.link(obj)
        obj.scale = (size, size, size)
        obj.location = (x, y, z + 0.006)
        obj.rotation_euler.z = yaw

    for x, y, a in [
        (-12, 31, 1.9),
        (-10.8, 30.8, -1.6),
        (8.9, 37, 2.78),
        (9.87, 36.85, 3.63),
        (15, 28, 1.75),
        (-5.85, 56.6, -2.72),
        (-7.1, 56.5, 2.16),
        (8, 54.6, 0.19),
        (-3.43, 72.3, 2.02),
        (-2.35, 72, -1.35),
        (17.1, 8, -1.5),
        (15.9, 8.2, 1.16),
    ]:
        person(x, y, 9 if y >= 72 else 6 if y >= 54 else 2 if y > 20 else 0.033, a)
    for x, i in [
        (-7.6, 5),
        (-6.65, 5),
        (-4.3, 3),
        (6.1, 4),
        (7.05, 4),
        (14.2, 1),
        (-11.1, 13),
        (12.4, 16),
        (-5.7, 17),
        (4.98, 19),
    ]:
        if i < 7:
            y, z = 40 + i * 4 / 7, 2 + (i + 1) * 1.2 / 7
        elif i < 15:
            y, z = 44 + (i - 7) * 0.5, 3.2 + (i - 6) * 1.3 / 8
        else:
            y, z = 50.5 + (i - 15) * 3.5 / 9, 4.5 + (i - 14) * 1.5 / 9
        person(x, y + 0.10, z, r.uniform(-0.25, 0.25), True, r.random() > 0.5)
    for x, y, a in [
        (-53, -0.21, 0.9),
        (-52, -0.7, -1.4),
        (-22, -3.4, -2.0),
        (-23, -3.23, 1.63),
        (16, -0.12, -0.43),
        (15.2, -1.38, 2.24),
        (59, -4, 2.45),
        (60, -3.31, -0.3),
        (4.7, -50.01, 0.6),
        (5.17, -51.43, 3.12),
        (-5.63, -79, 1.67),
        (-4.42, -78.6, -1.32),
        (2.41, -98.81, 1.74),
        (3.71, -98.53, -1.17),
    ]:
        person(x, y, 0.034, a)
