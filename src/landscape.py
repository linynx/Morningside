"""College Walk, the two campus terraces, neighborhood streets and planting."""

import itertools
from math import cos, pi, sin, tau
from random import Random

from shapely import union_all
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry import box as rect

from architecture import edges
from geom import ball, box, cone, emit, group, poly, quad, rod, tri
from gis import osm
from planting import details
from planting import tree as grove

rng = Random(1754)


def wedge(x, width, ya, yb, base, top_a, top_b, material, collision=False):
    """Continuous, sloping masonry coping or parapet in a vertical YZ plane."""
    xl, xr = x - width / 2, x + width / 2
    if isinstance(base, tuple):
        ba, bb = base
    else:
        ba = bb = base
    corners = [
        (xl, ya, ba),
        (xr, ya, ba),
        (xr, yb, bb),
        (xl, yb, bb),
        (xl, ya, top_a),
        (xr, ya, top_a),
        (xr, yb, top_b),
        (xl, yb, top_b),
    ]
    emit(
        material,
        corners,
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


def coping(x, w, ya, yb, a, b):
    for d, h, m in [
        (0, 0.05, "Shade"),
        (0.06, 0.17, "Limestone"),
        (0.16, 0.21, "Ivory"),
    ]:
        wedge(
            x,
            w + d,
            ya,
            yb,
            (a + h - (0.10 if d else 0.045), b + h - (0.10 if d else 0.045)),
            a + h,
            b + h,
            m,
        )
    n = max(2, round((yb - ya) / 1.9))
    for j in range(1, n):
        y = ya + (yb - ya) * j / n
        box("Shade", x, y, a + (b - a) * j / n + 0.215, w + 0.15, 0.021, 0.013)


def stairs(x, width, y0, y1, z0, z1, n, sidewalls=False):
    # The original walking profile remains a single closed box per tread.
    # Narrow dark joints over it articulate the separate stone slabs.
    rand = Random(583 + n + int(y0 * 128))
    dz = (z1 - z0) / n
    step = (y1 - y0) / n
    for j in range(n):
        z = z0 + (j + 1) * dz
        y = y0 + j * step
        box(
            "Limestone",
            x,
            y + step * 0.5,
            (z + z0) / 2 - 0.015,
            width,
            step + 0.002,
            z - z0 + 0.03,
            collision=True,
        )
        box("Band", x, y - 0.009, z - 0.036, width, 0.025, 0.035)
        box("Ivory", x, y - 0.005, z - 0.009, width, 0.042, 0.018)
        stride = 1.94 if width < 60 else 2.28
        u = x - width / 2 + stride * (0.17 if j % 2 else 0.68)
        while u < x + width / 2 - 0.06:
            lo, hi = u - 0.011, u + 0.011
            quad(
                "Shade",
                (lo, y - 0.022, z + 0.004),
                (hi, y - 0.022, z + 0.004),
                (hi, y + step, z + 0.004),
                (lo, y + step, z + 0.004),
            )
            quad(
                "Shade",
                (lo, y - 0.024, z - dz),
                (hi, y - 0.024, z - dz),
                (hi, y - 0.024, z + 0.004),
                (lo, y - 0.024, z + 0.004),
            )
            u += stride + rand.uniform(-0.065, 0.065)
    if sidewalls:
        for side in (-1, 1):
            xx = x + side * (width / 2 + 0.59)
            wedge(xx, 1.2, y0, y1, z0, z0 + 0.92, z1 + 0.92, "Band", True)
            coping(xx, 1.2, y0, y1, z0 + 0.92, z1 + 0.92)
            # The switch from inclined cheek to monumental lamp pedestal.
            box("Limestone", xx, y0 + 0.24, z0 + 0.544, 1.27, 0.67, 1.09)
            box("Ivory", xx, y0 + 0.24, z0 + 1.162, 1.42, 0.78, 0.147)
            for i in range(5):
                u = y0 + 0.68 + 2.18 * i
                length = 2.13
                za = z0 + 0.87 + (u - y0) * (z1 - z0) / (y1 - y0)
                zb = za + length * (z1 - z0) / (y1 - y0)
                wedge(xx, 1.236, u, u + length, z0 + 0.025, za, zb, "Limestone")
    if 40 <= y0 < 54:
        for side in (-1, 1):
            xx = side * 20.6
            wedge(xx, 1.045, y0, y1, z0 - 0.12, z0 + 0.44, z1 + 0.44, "Band", True)
            coping(xx, 1.065, y0, y1, z0 + 0.44, z1 + 0.44)
            # Two restrained metal handrails on either side of the broad flight.
            for rail in (17.4, 19.36):
                t = side * rail
                for i in range(0, n, 3):
                    yy = y0 + step * (i + 0.5)
                    za = z0 + (i + 1) * dz
                    rod("Steel", (t, yy, za), (t, yy, za + 0.91), 0.034, 6)
                rod("Metal", (t, y0, z0 + 0.985), (t, y1, z1 + 0.985), 0.044, 7)
                if y0 == 40 or y0 == 50.5:
                    rod("Metal", (t, y0, z0 + 0.985), (t, y0, z0), 0.044, 7)
                if y1 == 48 or y1 == 54:
                    rod("Metal", (t, y1, z1 + 0.985), (t, y1, z1 + 0.018), 0.044, 7)


def lathe(x, y, z, rows, n=32):
    """Rows list radius, elevation, and material for the next bevel."""
    for (r0, h0, m), (r1, h1, _) in itertools.pairwise(rows):
        points = []
        faces = []
        for j in range(n):
            a = j * tau / n
            points.extend(
                (
                    (x + cos(a) * r0, y + sin(a) * r0, z + h0),
                    (x + cos(a) * r1, y + sin(a) * r1, z + h1),
                )
            )
            k, l = j * 2, ((j + 1) % n) * 2
            faces.extend((k, l, l + 1, k, l + 1, k + 1))
        emit(m, points, faces)


def fountain(x, y, z):
    # Rolled granite basin and high shallow bowl with intermittent streams.
    s, l, d = "Limestone", "Ivory", "Band"
    cone("Granite", x, y, z + 0.008, 3.08, 3.23, 0.26, 40, True)
    lathe(
        x,
        y,
        z,
        [
            (3.20, 0.22, d),
            (3.31, 0.39, s),
            (3.345, 0.53, l),
            (3.30, 0.615, l),
            (3.18, 0.66, s),
            (3.03, 0.64, d),
            (2.94, 0.56, d),
            (2.84, 0.38, d),
        ],
        48,
    )
    cone("Water", x, y, z + 0.376, 2.89, 2.89, 0.022, 48)
    cone("Granite", x, y, z + 0.36, 0.57, 0.425, 1.55, 18, True)
    lathe(
        x,
        y,
        z,
        [
            (0.77, 0.395, d),
            (0.73, 0.72, s),
            (0.58, 0.77, l),
            (0.54, 0.85, s),
            (0.425, 1.49, d),
            (0.445, 1.59, s),
            (0.7, 1.72, s),
            (1.51, 1.91, l),
            (1.673, 2.0, s),
            (1.705, 2.101, l),
            (1.58, 2.158, d),
            (1.38, 2.04, d),
        ],
        32,
    )
    cone("Water", x, y, z + 2.134, 1.57, 1.57, 0.028, 32)
    lathe(
        x,
        y,
        z,
        [
            (0.39, 2.16, d),
            (0.29, 2.31, s),
            (0.31, 2.75, d),
            (0.24, 2.87, s),
            (0.125, 2.93, l),
        ],
        24,
    )
    ball("Water", x, y, z + 2.95, 0.17, 0.17, 0.185)
    for i in range(28):
        a = tau * i / 28
        c, v = cos(a), sin(a)

        def point(r, h, c=c, v=v):
            return (x + r * c, y + r * v, z + h)

        length = 0.23 + 0.13 * (1 + sin(i * 81.47))
        ps = [
            point(1.54 + length * t, 2.158 + 0.095 * t - 1.85 * t * t)
            for t in (0, 0.32, 0.64, 1.0)
        ]
        for j, (p, q) in enumerate(itertools.pairwise(ps)):
            rod("Water", p, q, 0.021 + 0.004 * (i % 3), 3)
        u, w, _ = ps[-1]
        if i % 2 == 0:
            cone("Grey", u, w, z + 0.405, 0.14, 0.07, 0.026, 5)
            rod("Water", point(0.11, 2.93), point(0.275, 3.04), 0.032, 3)
            rod("Water", point(0.275, 3.04), point(0.465, 2.85), 0.025, 3)
            rod("Water", point(0.465, 2.85), point(0.62, 2.16), 0.02, 3)


def sundial():
    # The historic sphere was removed. The granite pedestal remains.
    x, y = -0.437, -18.304
    # Low curb and three shallow thresholds, walkable from all directions.
    # The whole profile is below the character controller's 43 cm step.
    cone("Granite", x, y, 0.022, 1.72, 1.72, 0.084, 48, True)
    cone("Band", x, y, 0.106, 1.53, 1.53, 0.111, 48, True)
    cone("Granite", x, y, 0.217, 1.374, 1.374, 0.158, 48, True)
    lathe(
        x,
        y,
        0,
        [
            (1.73, 0.032, "Shade"),
            (1.76, 0.071, "Granite"),
            (1.69, 0.111, "Band"),
            (1.55, 0.117, "Shade"),
            (1.535, 0.163, "Band"),
            (1.45, 0.214, "Granite"),
            (1.406, 0.219, "Granite"),
            (1.412, 0.303, "Shade"),
            (1.477, 0.338, "Band"),
            (1.456, 0.385, "Mortar"),
            (1.22, 0.385, "Granite"),
        ],
        48,
    )
    for i in range(24):
        a = tau * i / 24
        rod(
            "Metal",
            (x + 1.21 * cos(a), y + 1.21 * sin(a), 0.392),
            (x + 1.38 * cos(a), y + 1.38 * sin(a), 0.392),
            0.012,
            4,
        )
    cone("Granite", x, y, 0.378, 1.23, 1.23, 0.013, 48)
    cone("CopperDark", x, y, 0.391, 0.28, 0.28, 0.012, 24)


def lamp(x, y, z, banner=False):
    cone("Metal", x, y, z, 0.32, 0.26, 0.35, 10)
    cone("Black", x, y, z + 0.35, 0.19, 0.13, 0.82, 8)
    cone("Metal", x, y, z + 1.17, 0.097, 0.065, 3.48, 8)
    cone("Metal", x, y, z + 4.63, 0.12, 0.39, 0.21, 8)
    ball("Glow", x, y, z + 5.14, 0.33, 0.33, 0.46, 8)
    cone("Metal", x, y, z + 5.46, 0.37, 0.1, 0.15, 8)
    cone("Metal", x, y, z + 5.61, 0.06, 0.02, 0.23, 6)
    if banner:
        box("Metal", x + 0.41, y, z + 4.26, 1.23, 0.06, 0.065)
        box("Flag", x + 0.6, y, z + 3.17, 0.91, 0.038, 2.15)
        for j in [-1, 1]:
            box("Ivory", x + 0.6, y + j * 0.022, z + 3.25, 0.55, 0.013, 0.065)
            for k in range(3):
                xx = x + 0.37 + 0.23 * k
                tri(
                    "Ivory",
                    (xx - 0.125, y + j * 0.023, z + 3.36),
                    (xx + 0.125, y + j * 0.023, z + 3.36),
                    (xx, y + j * 0.023, z + 3.67),
                )
                tri(
                    "Ivory",
                    (xx + 0.125, y + j * 0.023, z + 3.36),
                    (xx - 0.125, y + j * 0.023, z + 3.36),
                    (xx, y + j * 0.023, z + 3.67),
                )


def bench(x, y, z, a):
    # Cast ends, two armrests, narrow red oak slats with open joints.
    def pt(u, v, h):
        return (x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a), z + h)

    for side in (-1, 1):
        u = side * 0.87
        for v in (-0.22, 0.22):
            rod("Metal", pt(u, v * 1.19, 0.014), pt(u, v * 0.64, 0.43), 0.04, 5)
        rod("Metal", pt(u, -0.29, 0.43), pt(u, 0.305, 0.43), 0.044, 5)
        rod("Metal", pt(u, 0.21, 0.4), pt(u, 0.378, 0.97), 0.038, 5)
        rod("Metal", pt(u, -0.205, 0.43), pt(u, -0.191, 0.686), 0.032, 5)
        rod("Metal", pt(u, -0.191, 0.686), pt(u, 0.305, 0.708), 0.035, 6)
    box("Bark", *pt(0, 0, 0.441), 2.17, 0.49, 0.043, a, True)
    for i in range(5):
        box("Oak", *pt(0, (i - 2) * 0.112, 0.493), 2.23, 0.099, 0.055, a)
    for i in range(4):
        box("Oak", *pt(0, 0.24 + i * 0.036, 0.609 + i * 0.119), 2.23, 0.064, 0.098, a)


def plaza():
    """One continuous, flush collision surface. No buried faces below the inlays."""
    group("Ground • Low Plaza")

    def band(x, y, w, d, material, ix=0, iy=0):
        def rect_face(a, b, c, d):
            quad(material, (a, b, 2), (c, b, 2), (c, d, 2), (a, d, 2), True)

        if not ix:
            rect_face(x - w, y - d, x + w, y + d)
            return
        rect_face(x - w, y - d, x + w, y - iy)
        rect_face(x - w, y + iy, x + w, y + d)
        rect_face(x - w, y - iy, x - ix, y + iy)
        rect_face(x + ix, y - iy, x + w, y + iy)

    half = 3.125
    for i in range(-3, 4):
        for j in range(-1, 2):
            x, y = i * 2 * half, 30 + j * 20 / 3
            band(x, y, half, 10 / 3, "Ivory", 2.89, 3.1)
            band(x, y, 2.89, 3.1, "Pavers", 1.91, 2.047)
            band(x, y, 1.91, 2.047, "Ivory", 1.70, 1.837)
            band(x, y, 1.70, 1.837, "Path")
    for sign in (-1, 1):
        edge = 7 * half
        band(sign * (53 + edge) / 2, 30, (53 - edge) / 2, 10, "Path")
    group("Ground • Terraces")


def campus(bs):
    group("Ground • Terraces")
    outer = rect(-690, -530, 690, 670)
    holes = union_all(
        [Polygon(b["polygon"]).buffer(-0.09) for b in bs if b["style"] != "below"]
    )
    # Cut out all occupied footprints so basement ceilings are never intersected by a ground plane.
    north = rect(-121, 10, 121, 306)
    poly("Sidewalk", outer.difference(holes).difference(north), -0.06, 0.06, True)
    plane = rect(-121, -160, 121, 10).difference(holes)
    poly("Pavers", plane, 0.012, 0)
    for y in [-14.6, 9.08]:
        box("Sand", 0, y, 0.021, 239, 0.24, 0.01)
    box("Path", 0, -1.95, 0.025, 245, 7.86, 0.015)
    for y in [-5.62, 1.7]:
        box("Limestone", 0, y, 0.041, 245, 0.18, 0.012)
    for x in range(-120, 121, 6):
        box("Mortar", x, -1.95, 0.039, 0.095, 7.45, 0.012)
    for t in [-1, 1]:
        box("Sand", t * 6.43, -61.2, 0.027, 3.08, 79.1, 0.006)
        box("Path", t * 47.93, -61, 0.025, 3.5, 81, 0.006)
    # Two landings separate College Walk from the upper campus.
    for x in (-87, 87):
        pad = rect(x - 34, 10, x + 34, 306).difference(holes)
        poly("Pavers", pad, 5.8, 0.2, True)
        box("Granite", x, 10.15, 2.9, 68, 0.3, 5.8, collision=True)
        for s in [-1, 1]:
            box("Granite", x + s * 33.94, 157.98, 2.92, 0.10, 296, 5.85, collision=True)
        box("Granite", x, 305.9, 2.9, 68, 0.2, 5.8, collision=True)
    poly("Pavers", rect(-53, 54, 53, 306).difference(holes), 5.8, 0.2, True)
    box("Granite", 0, 305.9, 2.9, 106, 0.2, 5.8, collision=True)
    sundial()
    stairs(0, 106, 10, 20, 0, 2, 13)
    plaza()
    # replace visible retaining face along the central staircase with wing walls only
    for t in [-1, 1]:
        box("Limestone", t * 37.05, 47, 3.98, 31.9, 14, 4.04, collision=True)
        box("Ivory", t * 37.05, 40.07, 6.12, 31.9, 0.83, 0.25, collision=True)
        box("Limestone", t * 37.05, 40.07, 6.59, 31.9, 0.63, 0.14, collision=True)
        for j in range(58):
            xx = t * (21.6 + j * 0.54)
            cone("Band", xx, 40.06, 6.19, 0.135, 0.09, 0.36, 6)
        fountain(t * 23, 30.8, 2)
        for xx in (t * 21.75, t * 50.8):
            box("Limestone", xx, 39.83, 4.35, 1.36, 1.36, 4.7, collision=True)
            for z, w, h, m in [
                (2.21, 1.59, 0.42, "Granite"),
                (2.54, 1.48, 0.24, "Band"),
                (6.48, 1.52, 0.31, "Band"),
                (6.77, 1.62, 0.22, "Ivory"),
            ]:
                box(m, xx, 39.83, z, w, w, h)
            lamp(xx, 39.83, 6.88)
        # Retaining wall plinth, string course and staggered ashlar joints.
        for height, depth, thickness, mat in [
            (2.27, 0.33, 0.54, "Granite"),
            (2.61, 0.27, 0.18, "Band"),
            (5.75, 0.24, 0.16, "Ivory"),
            (5.88, 0.19, 0.07, "Shade"),
        ]:
            box(mat, t * 37.05, 39.94, height, 31.85, depth, thickness)
        for row in range(6):
            zz = 2.69 + 0.494 * row
            box("Band", t * 37.05, 39.99, zz, 31.85, 0.033, 0.021)
            for col in range(18):
                xx = t * (21.68 + col * 1.72 + 0.86 * (row % 2))
                box("Band", xx, 39.991, zz + 0.247, 0.022, 0.031, 0.48)
        # Side return to the adjacent campus terrace.
        for j in range(20):
            xx = t * (41 + (j + 0.5) * 0.6)
            h = 2 + (j + 1) * 0.2
            box("Limestone", xx, 31, (2 + h) * 0.5, 0.602, 5.5, h - 2, collision=True)
        box("Sand", 52 * t, 31, 5.91, 2.05, 5.52, 0.18, collision=True)
    stairs(0, 42.2, 40, 44, 2, 3.2, 7)
    stairs(0, 42.2, 44, 48, 3.2, 4.5, 8)
    box("Limestone", 0, 49.25, 4.43, 42.2, 2.5, 0.14, collision=True)
    stairs(0, 42.2, 50.5, 54, 4.5, 6, 9)
    for x in (-20.6, 20.6):
        box("Band", x, 49.25, 4.73, 1.045, 2.5, 0.5, collision=True)
        coping(x, 1.065, 48, 50.5, 4.94, 4.94)
    stairs(0, 26, 59.5, 71.5, 6, 9, 18, True)
    # Revson pedestrian bridge, above Amsterdam.
    box("Granite", 134.8, 59.0, 5.59, 28, 55, 0.82, collision=True)
    for y in [31.58, 86.42]:
        box("Band", 134.8, y, 6.49, 28, 0.38, 0.99, collision=True)
    for x in (-120, 120):
        # Flank gates and wrought iron rails at the avenue ends of College Walk.
        for sign in (-1, 1):
            y = -2 + sign * 5.7
            box("Granite", x, y, 2, 1.4, 1.5, 4, collision=True)
            box("Limestone", x, y, 3.8, 1.61, 1.77, 0.3)
            box("Ivory", x, y, 4.26, 1.73, 1.93, 0.19)
            ball("Glow", x, y, 4.79, 0.35, 0.35, 0.48)
            for j in range(29):
                yy = y + sign * (0.6 + 0.22 * j)
                box("Black", x, yy, 1.36, 0.065, 0.064, 2.7)
            box("Black", x, y + sign * 3.5, 2.45, 0.13, 6.8, 0.11)
        for y0, y1 in ((-160, -17), (11, 305)):
            box("Granite", x, (y0 + y1) / 2, 0.42, 0.53, y1 - y0, 0.84)
    for x in [-51, 51]:
        for y in range(65, 240, 20):
            lamp(x, y, 6, y % 40 == 5)
    for x in range(-112, 113, 16):
        if abs(x) < 7:
            continue
        for sign in [-1, 1]:
            y = -2 + sign * 4.58
            lamp(x, y, 0, abs(x) > 40 and x % 32 == 0)
            if abs(x) > 22:
                bench(x + 3.5, y, 0, pi if sign < 0 else 0)
    for t in [-1, 1]:
        for y in range(-94, -24, 13):
            bench(t * 44.65, y, 0, pi / 2 * t)
            lamp(t * 46.1, y + 4, 0)
        for x in [12, 34, 52, 92]:
            lamp(x * t, -17, 0)
        for y in [-78, -56, -34]:
            bench(t * 9.2, y, 0, -pi / 2 * t)
        # Alexander Hamilton and Thomas Jefferson on plinths
        x = t * 86
        y = -42.85
        box("Granite", x, y, 0.42, 2.9, 2.6, 0.83, collision=True)
        box("Band", x, y, 1.55, 2, 1.91, 1.55, collision=True)
        box("Ivory", x, y, 2.45, 2.38, 2.3, 0.27)
        cone("CopperDark", x, y, 2.58, 0.6, 0.25, 2.35, 9)
        ball("CopperDark", x, y, 5.11, 0.27, 0.27, 0.34, 8)
        rod("CopperDark", (x, y, 4.57), (x + 0.57, y - 0.35, 3.97), 0.15, 7)
    # Van Amringe Memorial
    for i in range(8):
        a = tau * i / 8
        cone(
            "Ivory", 85.9 + 2.64 * cos(a), -89 + 2.64 * sin(a), 0.1, 0.22, 0.19, 4.1, 10
        )
    cone("Granite", 85.9, -89, 0, 3.46, 3.46, 0.22, 24)
    cone("Limestone", 85.9, -89, 4.2, 3.34, 3.34, 0.5, 24)
    cone("Copper", 85.9, -89, 4.7, 3.34, 0.22, 1.45, 24)
    # Deliberate openings for the Broadwalk walks and the building doors.
    return holes


def plant(bs, holes):
    group("Ground • Lawns and walks")
    features = list(osm())
    upper = rect(-119.9, 54, 119.9, 304)
    east = rect(147, 9, 290, 155)
    south = rect(-120, -159, 120, 9.9)
    paths = [
        LineString(ps).buffer(1.3, cap_style=2, join_style=2)
        for k, t, ps in features
        if len(ps) > 1
        and t.get("highway") in ("footway", "path", "pedestrian")
        and t.get("indoor") != "yes"
        and t.get("area") != "yes"
    ]
    lines = union_all(paths).difference(holes.buffer(0.29))
    for boundary, z in [(south, 0), (upper, 6), (east, 0)]:
        poly("Path", lines.intersection(boundary).simplify(0.15), z + 0.022, 0)
    lawns = []
    for k, t, ps in features:
        if len(ps) < 3 or not (
            t.get("landuse") in ("grass", "recreation_ground", "flowerbed")
            or t.get("leisure") == "garden"
        ):
            continue
        p = Polygon(ps).buffer(0)
        x, y = p.centroid.coords[0]
        if not (-119 < x < 288 and -159 < y < 300):
            continue
        z = 0
        if x < 121 and y > 10:
            z = 6 if y > 40 else 2
            if 10 < y < 40:
                p = p.intersection(rect(-50, 20.15, 50, 39.7))
            elif 40 < y < 54:
                p = p.intersection(rect(-50.9, 40.62, 50.9, 54.1))
        elif x < 146 and x > 121:
            continue
        p = p.difference(holes.buffer(0.12)).simplify(0.13)
        if p.area < 2:
            continue
        group(
            "Garden • Front lawns"
            if abs(x) < 85 and -106 < y < 80
            else "Ground • Lawns and walks"
        )
        lawns.append((p, z))
        poly("Band", p.buffer(0.17, join_style=2), z + 0.028, 0.064)
        poly(rng.choice(["Grass", "Grass2", "Grass3"]), p, z + 0.088, 0.032)
        if k in ["49432231", "49432232"]:
            for n in range(-100, -24, 7):
                poly("Grass3", p.intersection(rect(-50, n, 50, n + 3.5)), 0.124, 0)
        if t.get("landuse") == "flowerbed":
            poly("Hedge", p.buffer(-0.15), z + 0.11, 0.45)
    group("Garden • Front lawns")
    for t in (-1, 1):
        box("Grass", t * 82, -2 + 6.8, 0.073, 70, 4.4, 0.09)
        box("Grass2", t * 82, -2 - 6.8, 0.073, 70, 4.4, 0.09)
    used = []

    def add(x, y, z, h=10, slim=False):
        if holes.distance(Point(x, y)) < 1.8:
            return
        if 30 < x < 68 and 95 < y < 109 or abs(x) < 20 and -112 < y < -95:
            return
        if any((x - u) ** 2 + (y - v) ** 2 < 16 for u, v in used):
            return
        used.append((x, y))
        grove(x, y, z, h, slim)

    for t in (-1, 1):
        for n in range(-113, 114, 9):
            if abs(n) < 12:
                continue
            add(n, 4.6 if t > 0 else -9, 0, rng.uniform(8.6, 13.6))
        for y in range(-97, -23, 10):
            add(t * 43.6, y, 0, rng.uniform(8.7, 14.4))
            add(t * 52.7, y + 1, 0, rng.uniform(9, 14))
        for y in (46, 67, 76):
            add(t * 32, y, 6, rng.uniform(8, 13), y > 60)
        for y in range(63, 164, 13):
            add(t * 42, y, 6, rng.uniform(9, 15))
        for x in (61, 74, 90):
            for y in [49, 79, 121, 146, 161]:
                add(t * x, y, 6, rng.uniform(8, 14))
    for k, t, ps in features:
        x, y = ps[0]
        if t.get("natural") != "tree" or not (-189 < x < 316 and -208 < y < 330):
            continue
        if -119 < x < 119 and 10 < y < 55 or abs(x) < 12 and -105 < y < 163:
            continue
        if min(abs(x + 132), abs(x + 150), abs(x - 133)) < 6:
            continue
        add(x, y, 6 if abs(x) < 120 and 54 < y < 305 else 0, rng.uniform(7, 12.6))
    for p, z in lawns:
        x, y = p.centroid.coords[0]
        if abs(x) < 45 or p.area < 120 or 12 < y < 54:
            continue
        x0, y0, x1, y1 = p.bounds
        for i in range(round(p.area / 88)):
            xx, yy = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if p.contains(Point(xx, yy)):
                add(xx, yy, z, rng.uniform(6, 12))
    details()
    print(len(used), "individual trees")


def roads():
    group("City • Streets")
    for x, w in [(-132, 12), (-150, 12), (133, 17), (295, 12)]:
        box("Road", x, 70, 0.006, w, 860, 0.01)
        for t in [-1, 1]:
            box("Ivory", x + t * (w / 2 - 0.5), 70, 0.017, 0.13, 850, 0.007)
        for y in range(-300, 450, 9):
            box("Ivory", x, y, 0.022, 0.14, 3.6, 0.01)
        if x == 133:
            for t in [-1, 1]:
                box("Lane", x + t * 0.15, 70, 0.03, 0.09, 860, 0.008)
    for y in range(-300, 450, 9):
        if min(abs(y - z) for z in (-168, -88, -2, 163, 242, 317)) < 13:
            continue
        box("Hedge", -141, y, 0.24, 4.3, 8.9, 0.45)
    for y in [-248, -168, -88, -2, 163, 242, 317, 396]:
        spans = [(-420, 475)] if y <= -168 or y >= 317 else [(-420, -155), (141, 475)]
        if y == 242:
            spans = [(141, 475)]
        for lo, hi in spans:
            box("Road", (lo + hi) / 2, y, 0.019, hi - lo, 10, 0.007)
            for x in range(lo, hi, 9):
                box("Lane", x, y, 0.031, 3.4, 0.13, 0.007)
        for cx in [-132, -150, 133, 295]:
            if cx < 0 and y == 242:
                continue
            for t in [-1, 1]:
                for i in range(10):
                    box(
                        "Ivory",
                        cx + (i - 4.5) * 1.09,
                        y + t * 8,
                        0.04,
                        0.57,
                        3.1,
                        0.012,
                    )


def context(bs, city):
    group("City • Neighbors")
    keys = {b["city_id"] for b in bs}
    for k, (p, h, z) in city.items():
        x, y = p.centroid.coords[0]
        if k in keys or h < 6 or p.area < 68 or not (-360 < x < 429 and -329 < y < 495):
            continue
        if -122 < x < 123 and -162 < y < 306 or 145 < x < 292 and 8 < y < 156:
            continue
        p = p.simplify(0.82)
        if p.is_empty:
            continue
        col = rng.choice(["Skyline", "Skyline2", "Skyline3", "BrickBrown", "Shade"])
        poly(col, p, 0, h, True)
        poly("Roof", p, h, 0.36)
        if -244 < x < 348 and -253 < y < 387:
            for e in edges(p):
                if e.w < 4:
                    continue
                n = max(1, round(e.w / 3.8))
                s = e.w / n
                for row in range(1, int(h / 3.6)):
                    e.panel("Steel", 0, 0.025, row * 3.6, e.w - 0.6, 1.84)
                for i in range(n + 1):
                    e.panel(col, -e.w / 2 + i * s, 0.07, h / 2, min(s * 0.48, 1.5), h)
    # Pedestrian links between Pupin, Schapiro CEPSR, and Mudd.
    for x, w in [(-30.4, 8.7), (32.2, 11.5)]:
        box("Steel", x, 290, 30.1, w, 3.5, 3.5)
        box("Glass1", x, 290, 30.5, w + 0.02, 3.61, 1.89)


def site(bs, city):
    rng.seed(1754)
    holes = campus(bs)
    roads()
    plant(bs, holes)
    context(bs, city)
    street_detail()


def street_detail():
    from landmarks import Frame, _text

    group("City • Broadway and Amsterdam")
    # Cladding wraps the raised academic platform. The central gap is College Walk.
    for sign in [-1, 1]:
        facade = Frame(sign * 121, 10, 0, sign * pi / 2)
        for z, d, h, m in [
            (5.84, 0.65, 0.33, "Ivory"),
            (5.43, 0.51, 0.48, "Band"),
            (5.08, 0.4, 0.19, "Shade"),
            (0.54, 0.59, 1.06, "Limestone"),
            (1.1, 0.63, 0.16, "Ivory"),
        ]:
            facade.b(m, sign * 148, -0.14, z, 296, d, h)
        for j in range(37):
            t = sign * (j * 8 + 4)
            facade.b("Brick", t, -0.13, 3.09, 7.48, 0.17, 3.84)
            facade.b("Band", t - 3.82, -0.23, 3.08, 0.51, 0.49, 4.28)
            if j % 5 == 0:
                facade.b("Glass0", t, -0.31, 3.1, 6, 0.18, 1.6)
                facade.b("Flag", t, -0.43, 2.41, 6.03, 0.045, 0.093)
                if j < 25:
                    _text(facade, "COLUMBIA", t, -0.416, 3.33, 4.58, 0.52, "Ivory")
                    _text(facade, "UNIVERSITY", t, -0.419, 2.81, 3.24, 0.24, "Ivory")
            else:
                for s in [-1, 0, 1]:
                    facade.b("Shade", t + 2.31 * s, -0.24, 3.1, 1.72, 0.14, 2.98)
                    facade.b("Glass0", t + 2.31 * s, -0.33, 3.1, 1.5, 0.08, 2.8)
                    facade.b("Band", t + 2.31 * s, -0.39, 1.68, 1.87, 0.26, 0.16)
                    facade.b("Grey", t + 2.31 * s, -0.4, 3.55, 1.55, 0.04, 0.055)
                    facade.b("Metal", t + 2.31 * s, -0.405, 3.1, 0.065, 0.04, 2.75)
            if j % 2 == 0:
                yy = 10 + j * 8 + 1
                x = 124.53 * sign
                if sign < 0 or yy < 30 or yy > 90:
                    lamp(x, yy, 0, False)
                    box("Metal", x, yy + 0.51, 4.18, 0.08, 1.35, 0.08)
                    box("Flag", x, yy + 0.65, 3.02, 0.06, 1.03, 2.26)
                    box("Glass0", x, yy + 0.65, 2.15, 0.075, 1.03, 0.32)
                    for dx in [-1, 1]:
                        for idx in range(3):
                            box(
                                "Ivory",
                                x + dx * 0.04,
                                yy + 0.39 + 0.26 * idx,
                                3.11,
                                0.02,
                                0.14,
                                0.58 if idx == 1 else 0.44,
                            )
                if yy < 28 or yy > 83:
                    box("Granite", x - 1.93 * sign, yy + 1, 0.255, 0.87, 5.25, 0.51)
                    box("Hedge", x - 1.93 * sign, yy + 1, 0.732, 0.85, 5.19, 0.53)
        # Expansion joints and kerbs.
        for yy in range(-157, 310, 4):
            box("Granite", sign * 123, yy, 0.026, 4.65, 0.024, 0.026)
        box("Granite", sign * 125.02, 71, 0.037, 0.25, 462, 0.074)
    for y in (-168, -2, 317):
        for x in (-125, 123):
            for s in [-1, 1]:
                y0 = y + s * 10.5
                cone("Metal", x, y0, 0, 0.116, 0.095, 5.68, 8)
                rod("Metal", (x, y0, 5.42), (x - 4.5, y0, 5.26), 0.091, 6)
                box("Metal", x - 4.47, y0, 4.77, 0.521, 0.46, 1.39)
                for i, m in enumerate(["Copper", "Lane", "BrickRed"]):
                    rod(
                        m,
                        (x - 4.47, y0 - 0.28, 4.36 + i * 0.4),
                        (x - 4.47, y0 + 0.28, 4.36 + i * 0.4),
                        0.159,
                        9,
                    )
                box("CopperDark", x + 0.73, y0, 3.7, 1.81, 0.07, 0.43)
    # Green median along Broadway, between carriageways.
    for y in range(-230, 398, 17):
        if min(abs(y - s) for s in [-168, -88, -2, 163, 242, 317]) < 13:
            continue
        grove(-141, y, 0.27, rng.uniform(7.3, 11.5), True)
        lamp(-141, y + 5.5, 0.28)
