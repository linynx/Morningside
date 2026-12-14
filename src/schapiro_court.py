"""Schapiro and Fairchild exteriors. Coordinates are campus metres.

Measured roof pitches and footprints, photographic bay counts and inferred
joint and reveal dimensions. See output/schapiro-court/README.md.
"""

from itertools import pairwise
from math import atan2, hypot, pi
from random import Random

import numpy as np
from shapely.geometry import Polygon
from shapely.geometry import box as rect
from shapely.geometry.polygon import orient

import geom
from campus_roofs import _slope
from landmarks import (
    ASH,
    BLUE,
    DARK,
    GLASS,
    LIGHT,
    PEARL,
    SHADE,
    SKY,
    STONE,
    Frame,
    _text,
)
from stonework import _capture
from uppercity import array_bank, shed

SCH = "Schapiro CEPSR"
FAIR = "Fairchild Center"
W = Frame(0, 0, 0)
AL = "Court_Aluminium"
TILE = "Fairchild_Ceramic"
JOINT = "Fairchild_Joint"
GLAZING = ["Glass0", "Glass2", GLASS, "Glass3", BLUE, "Glass1"]


def slab(m, x1, x2, y1, y2, z1, z2, solid=False):
    W.b(m, (x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2, x2 - x1, y2 - y1, z2 - z1, solid)


def wall(f, l, r, a, b, m=STONE):
    # Standard 320 mm collision wall consumed by the aperture pass.
    f.b(m, (l + r) / 2, 0, (a + b) / 2, r - l, 0.32, b - a, True)


def ashlar(f, l, r, a, b, nx, nz, v=-0.165):
    for i in range(1, nx):
        f.panel(ASH, l + (r - l) * i / nx, v, (a + b) / 2, 0.018, b - a)
    for j in range(1, nz):
        f.panel(ASH, (l + r) / 2, v, a + (b - a) * j / nz, r - l, 0.018)


def pane(f, u, z, w, h, k=0, mode="pair"):
    f.panel("Ink", u, -0.166, z, w + 0.135, h + 0.135)
    f.panel(GLAZING[k % 6], u, -0.185, z, w, h)
    f.b(AL, u, -0.222, z - h / 2 - 0.042, w + 0.19, 0.205, 0.078)
    if mode == "square":
        return
    f.panel(AL, u, -0.205, z, 0.056, h)
    for s in (-1, 1):
        f.panel(AL, u + s * (w / 2 + 0.039), -0.199, z, 0.063, h + 0.068)
    if mode == "upper":
        for s in [-1, 1]:
            f.panel(AL, u + s * w * 0.25, -0.201, z + h * 0.353, 0.034, h * 0.284)
            f.b(SHADE, u + s * (0.145 + w / 2), -0.232, z - h / 2 - 0.079, 0.109, 0.175, 0.208)
        f.panel(AL, u, -0.205, z + h * 0.208, w, 0.068)
        f.panel(AL, u, -0.205, z + h * 0.347, w, 0.042)
        f.b(LIGHT, u, -0.203, z + h / 2 + 0.116, w + 0.23, 0.155, 0.16)
    if mode == "split":
        f.panel(AL, u, -0.21, z - h * 0.242, w, 0.064)


def screen(f, l, r, a, b, n, zs=(), m=BLUE, v=-0.193):
    f.panel(m, (l + r) / 2, v, (a + b) / 2, r - l, b - a)
    for u in np.linspace(l, r, n + 1):
        f.b(AL, u, v - 0.032, (a + b) / 2, 0.070, 0.092, b - a)
    for z in [a, b, *zs]:
        f.b(AL, (l + r) / 2, v - 0.032, z, r - l, 0.104, 0.069)


def lintel(f, l, r, z, depth=0.62):
    for dz, h, d, m in [
        (0, 0.3, depth, STONE),
        (0.19, 0.12, depth + 0.15, LIGHT),
        (0.27, 0.08, depth + 0.14, ASH),
    ]:
        f.b(m, (l + r) / 2, -0.06, z + dz, r - l + 0.15, d, h)


def doors(f, u, z, w=2.1):
    # Recessed closed leaves. The generic web door is suppressed.
    f.b(DARK, u, -0.202, z + 1.205, w + 0.24, 0.114, 2.41, True)
    for s in [-1, 1]:
        x = u + s * w * 0.25
        f.panel(GLASS, x, -0.266, z + 1.204, w / 2 - 0.108, 2.20)
        for t in [-1, 1]:
            f.b(AL, x + t * w * 0.25, -0.275, z + 1.205, 0.07, 0.062, 2.41)
        for y, h in [(0.075, 0.15), (0.996, 0.081), (2.347, 0.095)]:
            f.b(AL, x, -0.277, z + y, w / 2, 0.068, h)
        x = u + s * 0.135
        f.r("Metal", (x, -0.38, z + 0.765), (x, -0.38, z + 1.31), 0.023, 7)
        for dz in [0.805, 1.27]:
            f.r(AL, (x, -0.298, z + dz), (x, -0.38, z + dz), 0.024, 7)
    f.b(AL, u, -0.29, z + 2.45, w + 0.24, 0.13, 0.091)
    for s in [-1, 1]:
        f.b(LIGHT, u + s * (w / 2 + 0.11), -0.264, z + 1.206, 0.12, 0.156, 2.42)
        f.b(SKY, u + s * 0.533, -0.299, z + 2.20, 0.704, 0.029, 0.042)


def pier(f, x):
    f.b(LIGHT, x, 0.11, 9.815, 1.053, 1.48, 6.25, True)
    f.b(LIGHT, x, 0.11, 12.36, 1.084, 1.51, 0.906)
    f.b(SHADE, x, 0.11, 11.91, 1.095, 1.51, 0.063)
    f.b(ASH, x, 0.11, 6.816, 1.105, 1.537, 0.265)
    f.b(SHADE, x, -0.663, 12.33, 0.316, 0.043, 0.326)
    f.b(STONE, x, -0.695, 12.33, 0.244, 0.054, 0.252)
    for s in [-1, 1]:
        f.panel(SHADE, x + s * 0.345, -0.636, 9.45, 0.018, 4.91)
        f.r(LIGHT, (x + s * 0.327, -0.648, 7.0), (x + s * 0.327, -0.648, 11.86), 0.014, 5)
    for h in (7.25, 8.7, 10.15):
        f.b(SHADE, x, 0.11, h, 1.068, 1.51, 0.02)


def lobby(f):
    for s in (-1, 1):
        wall(f, s * 18.22 - 2.27, s * 18.22 + 2.27, 6.68, 13.27)
        side = f.wall(15.98 * s, 1.08, 0, -s * pi / 2)
        wall(side, -1.14, 1.16, 6.68, 13.24)
        slot = s * 17.8
        f.panel(SHADE, slot, -0.18, 9.55, 1.45, 5.77)
        screen(f, slot - 0.61, slot + 0.61, 6.76, 12.25, 1, [10.53], GLASS)
    _text(f, "MORRIS A. SCHAPIRO", -19.44, -0.187, 7.449, 1.74, 0.135, DARK, 3)
    # The two-storey portico cuts into levels 4 and 5. A single lower
    # exterior floor extends to the back of the colonnade.
    back = f.wall(0, 2.20, 0)
    wall(back, -16.0, 16.0, 6.69, 13.15, "Metal")
    f.b("CutStone", 0, 1.16, 6.59, 32.08, 3.47, 0.228, True)
    f.b(SHADE, 0, 1.0, 12.99, 32.1, 3.30, 0.365, True)
    for k in range(-4, 5):
        x = k * 3.554
        screen(back, x - 1.755, x + 1.755, 6.78, 12.61, 3, [9.23, 10.19, 11.65], GLASS)
        f.b(ASH, x, 1.04, 12.78, 3.46, 2.86, 0.034)
        f.b(PEARL, x, 0.92, 12.737, 0.31, 0.31, 0.075)
        if abs(k) <= 1:
            doors(back, x, 6.70)
        else:
            for side in (-1, 1):
                back.panel("Columbia_Transom", x + 0.682 * side, -0.207, 8.85, 1.263, 3.68)
    for i in range(10):
        pier(f, (i - 4.5) * 3.554)
    f.b(ASH, 0, -0.438, 12.971, 32.95, 0.458, 0.135)
    f.b(STONE, 0, -0.395, 13.18, 33.1, 0.582, 0.37)
    for s in [-1, 1]:
        for j in range(4):
            x = s * (1.777 + 3.554 * j)
            f.b(AL, x, -0.724, 13.15, 0.082, 0.126, 0.061)
    f.b(LIGHT, 0, -0.55, 13.39, 33.23, 0.34, 0.065)


def sch_long(f, south):
    if south:
        lobby(f)
    else:
        wall(f, -20.47, 20.47, -6.12, 13.27)
        for j in range(-5, 6):
            u = j * 3.554
            if j == 0:
                screen(f, -2.04, 2.04, -4.74, 1.07, 4, [-2.25, 0.03], GLASS)
                doors(f, 0, -4.74)
            for i, z in enumerate([-0.63, 3.83, 9.34]):
                if j == 0 and i == 0:
                    continue
                pane(f, u, z, 1.75, 2.45, j + i, "upper")
        # The 120th Street portal and gate, accessible from the street.
        for s in (-1, 1):
            f.b("Granite", 2.52 * s, -0.52, -2.152, 0.67, 1.22, 5.25, True)
            f.b("Granite", 2.52 * s, -0.52, 0.579, 0.79, 1.33, 0.237)
            for k in range(9):
                x = s * (1.35 + 0.107 * k)
                f.b(DARK, x, -0.952, -3.12, 0.027, 0.059, 3.23)
            for z in (-4.51, -2.07, -1.72):
                f.b(DARK, 1.8 * s, -0.952, z, 0.98, 0.084, 0.063)
        f.b(DARK, 0, -0.868, 0.15, 4.5, 0.2, 0.41)
        _text(f, "530", 0, -0.998, 0.155, 0.63, 0.215, PEARL)
        lintel(f, -20.44, 20.44, 6.17)
        ashlar(f, -20.4, 20.4, -5.4, 13.14, 14, 25)
    wall(f, -20.47, 20.47, 13.15, 46.58)
    # Five courses of tall paired windows, bounded by square lights.
    pitch = 4.838
    for j in range(-5, 6):
        u = j * 3.554
        edge = abs(j) == 5
        for i in range(5):
            z = 16.32 + i * pitch
            pane(
                f,
                u,
                z,
                1.54 if edge else 1.71,
                1.61 if edge else 2.784,
                i * 3 + j,
                "square" if edge else "upper",
            )
            for side in [-1, 1]:
                f.panel(ASH, u + side * 1.056, -0.164, z, 0.017, pitch)
                for t in [-2, -1, 0, 1, 2]:
                    f.panel(ASH, u + side * 1.44, -0.164, z + t * pitch / 6, 0.75, 0.021)
            f.panel(ASH, u, -0.163, z - 1.797, 3.55, 0.017)
            if not edge:
                f.panel(LIGHT, u, -0.179, z - 1.968, 1.657, 0.578)
                f.panel(STONE, u, -0.184, z - 1.968, 1.511, 0.444)
        if not edge:
            f.b(LIGHT, u, -0.215, 13.993, 1.677, 0.144, 0.695)
            for n in range(8):
                f.b(STONE, u + (n - 3.5) * 0.198, -0.301, 13.993, 0.161, 0.068, 0.49)
    # Full-height square bays on the top arcade with crossed railings.
    for k in range(-4, 5):
        u = k * 3.554
        pane(f, u, 41.38, 2.262, 5.25, k, "pair")
        for s in (-1, 1):
            f.b(STONE, u + s * 1.46, -0.56, 41.58, 0.627, 0.814, 5.77)
            f.b(SHADE, u + s * 1.46, -0.579, 43.97, 0.674, 0.86, 0.285)
            f.r(AL, (u - s * 1.11, -0.902, 38.96), (u + s * 1.11, -0.902, 39.99), 0.04, 5)
        for z in [38.92, 40.02]:
            f.b(AL, u, -0.9, z, 2.4, 0.093, 0.087)
    for s in (-1, 1):
        u = s * 17.77
        pane(f, u, 41.42, 1.732, 5.17, 1, "square")
        for k in range(-1, 2):
            f.panel("Metal", u + k * 0.46, -0.22, 41.4, 0.067, 5.22)
        for k in range(9):
            f.panel("Metal", u, -0.224, 39.13 + k * 0.587, 1.8, 0.053)
    for z in [38.26, 44.46]:
        f.b(STONE, 0, -0.484, z, 40.98, 1.064, 0.65)
    lintel(f, -20.65, 20.65, 46.11, 1.71)


def schapiro(b):
    pts = b["polygon"]
    edges = list(pairwise(pts + pts[:1]))
    for i, (p, q) in enumerate(edges):
        if i == 18:
            continue
        if i == 17:
            q = pts[19]
        x, y = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        dx, dy = q[0] - p[0], q[1] - p[1]
        f = Frame(x, y, 0, atan2(dy, dx))
        h = hypot(dx, dy) / 2
        if i in (2, 12):
            sch_long(f, i == 12)
            continue
        wing = i not in (1, 3, 11, 13)
        cap = 37.5 if wing else 46.5
        central = i in (7, 17)
        mat = STONE if central or not wing else "BrickBrown"
        wall(f, -h, h, -6.25, 13.15, STONE)
        wall(f, -h, h, 13.15, cap, mat)
        if h < 0.82:
            continue
        lintel(f, -h, h, cap if not wing else 39.47)
        if wing:
            f.b(mat, 0, 0.02, 38.52, 2 * h, 0.34, 2.1)
            for side in (-1, 1):
                f.b(STONE, side * (h - 0.18), -0.143, 26.35, 0.37, 0.164, 26.38)
        if central:
            lintel(f, -h, h, 13.06, 1.23)
            ashlar(f, -h, h, 6.56, 13.12, 6, 7)
            for j in range(5):
                z = 16.08 + 4.86 * j
                for k in (-1.5, -0.5, 0.5, 1.5):
                    pane(f, k * 1.526, z, 1.12, 2.01, j * 3 + int(k * 2), "square")
                for s in [-1, 1]:
                    pane(f, s * (h - 0.77), z, 1.09, 1.785, j, "square")
                    f.b(STONE, s * (h - 0.77), -0.298, z + 1.01, 1.405, 0.428, 0.129)
                    f.b(STONE, s * (h - 0.77), -0.298, z - 0.988, 1.405, 0.428, 0.129)
                for dz in [-1.87, -1.22, 1.28, 1.93]:
                    f.panel(ASH, 0, -0.167, z + dz, 2 * h, 0.021)
        elif wing:
            lintel(f, -h, h, 13.14)
            if i in (0, 4, 10, 14):
                u = 1.415 if i in (0, 10) else -1.415
                for j in range(5):
                    z = 16.07 + 4.838 * j
                    pane(f, u, z, 1.33, 1.863, j, "square")
                    f.panel(STONE, u, -0.177, z + 1.742, 1.47, 1.407)
                    f.panel(SHADE, u, -0.181, z + 1.742, 1.247, 1.229)
                    f.panel(LIGHT, u, -0.188, z + 1.742, 1.154, 1.13)
                screen(f, -1.22, 1.22, 6.72, 9.53, 2, [7.12, 8.77], GLASS)
                screen(f, -0.964, 0.964, 10.33, 12.49, 7, np.linspace(10.64, 12.18, 6), DARK)
            if i in (5, 9, 15, 20):
                lintel(f, -h, h, 34.94)
                ashlar(f, -h, h, 5.79, 13.08, 3, 8)
        else:
            for j in range(5):
                pane(f, 0, 16.32 + j * 4.838, 1.53, 1.61, j + 1, "square")
            pane(f, 0, 41.1, 1.62, 4.87, 3, "square")
            for j in range(6):
                f.panel(ASH, 0, -0.164, 13.73 + j * 4.838, h * 2, 0.026)
        if i in (0, 4, 5, 20):
            for j in range(2):
                pane(f, 0, -1.35 + j * 4.68, 1.65, 1.83, j, "pair")
    for sign, x in [(-1, -20.05), (1, 20.83)]:
        f = Frame(x, 279.92, 0, sign * pi / 2)
        wall(f, -12.85, 12.85, 37.5, 46.58)
        for j in range(7):
            u = (j - 3) * 3.42
            pane(f, u, 41.53, 1.53, 3.89, j, "pair")
            f.panel(ASH, u + 1.34, -0.17, 41.52, 0.024, 8.15)
        lintel(f, -17.38, 17.38, 46.11, 1.46)
    # Side roof on the intermediate setbacks. Keep the main roof plate
    # and its penthouse from the city-surface reconstruction.
    poly = Polygon(pts)
    geom.poly("Roof", poly.difference(Polygon(b["level_polygons"][-1])), 37.51, 0.255, True)
    for x in (-23.4, 24.22):
        shed(rect(x - 1.67, 267.49, x + 1.67, 274.04), 37.75, 39.21)
        for u in (x - 1.29, x + 0.73):
            slab("Steel", u, u + 0.32, 270.05, 273.41, 39.21, 40.57)


def bridges():
    # Both bridges have a segmental supporting arch, and an insulated
    # apron with blue-green spandrel panels below the panes.
    for a, b in ((-34.99, -25.54), (26.18, 37.42)):
        w = b - a
        slab("Steel", a, b, 287.62, 290.61, 27.51, 31.31, True)
        slab("Roof", a, b, 287.58, 290.65, 31.31, 31.42)
        n = round(w / 1.42)
        for side in [-1, 1]:
            f = Frame((a + b) / 2, 289.115 + side * 1.50, 0, 0 if side < 0 else pi)
            for j in range(n):
                u = (j + 0.5) * w / n - w / 2
                f.panel(BLUE, u, -0.023, 29.99, w / n - 0.13, 2.157)
                f.panel("Lerner_Spandrel", u, -0.024, 28.391, w / n - 0.112, 0.86)
                f.panel(AL, u, -0.053, 30.68, w / n - 0.08, 0.058)
                f.panel(AL, u, -0.053, 29.09, w / n - 0.08, 0.058)
            for z in (27.715, 28.86, 31.175, 31.415):
                f.b(AL, 0, -0.058, z, w, 0.112, 0.112)
            for t in np.linspace(-w / 2, w / 2, n + 1):
                h = 27.484 - 0.827 * (2 * t / w) ** 2
                f.b(LIGHT, t, -0.064, 29.55, 0.11, 0.205, 3.919)
                f.b(AL, t, -0.069, (h + 27.6) / 2, 0.096, 0.174, 27.6 - h)
            curve = [
                (t, -0.063, 27.437 - 0.852 * (2 * t / w) ** 2)
                for t in np.linspace(-w / 2, w / 2, 17)
            ]
            for l, r in pairwise(curve):
                f.r(AL, l, r, 0.115, 6)


def copper():
    # The median planes of the returns meet at an opening displaced
    # toward 120th Street's opposite edge from the footprint midpoint.
    cx, cy = 0.59, 279.17
    width, depth = 20.70, 17.25
    for i in range(4):
        f = Frame(cx, cy, 0, i * pi / 2)
        u, v = (width, depth) if not i % 2 else (depth, width)
        top, run = u - 6.11, 6.11
        base = 47.66
        _slope(f.wall(0, -v, base), u, top, run, 55.91 - base, 2, Random(177 + i))
        f.b("CopperDark", 0, -v + 0.16, 47.04, 2 * u, 0.327, 1.31)
        f.b(SHADE, 0, -v + 0.302, 46.525, 2 * u + 0.49, 1.04, 0.254)
        f.b("Verdigris4", 0, -v + 0.077, 46.67, 2 * u + 0.64, 0.804, 0.146)
        f.b("Steel", 0, -v + run, 50.42, top * 2, 0.218, 10.86)
        f.b("Band", 0, -v + run, 55.897, 2 * top + 0.272, 0.407, 0.153)
        for s in [-1, 1]:
            f.r("Verdigris4", (u * s, -v, base), (top * s, -v + run, 55.92), 0.086, 7)
        for j in range(1, 15):
            f.b("Metal", (j / 15 - 0.5) * top * 2, -v + run + 0.12, 50.41, 0.084, 0.154, 10.69)
    # Service risers and the exhaust stacks projecting above the open
    # court appear in the aerial returns at 59.4 and 59.8 m.
    for x, y, h, r in [(4.13, 283.44, 59.75, 1.29), (-1.38, 277.54, 59.38, 1.07)]:
        W.cylinder("Metal", x, y, 45, r + 0.32, r + 0.32, 2, 20)
        W.cylinder("Steel", x, y, 46.97, r, r, h - 46.97, 20)
        W.cylinder("Ink", x, y, h + 0.004, r * 0.855, r * 0.855, 0.019, 20)
        for k in range(6):
            W.cylinder(AL, x, y, h - k * 1.785 - 0.095, r + 0.048, r + 0.048, 0.105, 20)
    for x in [-11.4, 12.08]:
        shed(rect(x - 2.155, 273.57, x + 2.155, 284.93), 45, 52.55)
        for y in np.linspace(274.55, 283.88, 5):
            slab("Steel", x - 1.61, x + 1.61, y, y + 0.575, 52.57, 52.79)
    for x in [-4.62, 5.0]:
        shed(rect(x - 4.36, 269.31, x + 4.36, 274.11), 45, 52.48)
        for j in range(7):
            u = x + (j - 3) * 1.105
            slab("Grey", u, u + 0.156, 269.63, 273.56, 52.48, 52.77)
    for x in (-8.81, 8.78):
        for j in range(4):
            W.cylinder("Grey", x + j * 0.52, 279.18, 45, 0.145, 0.145, 2.17, 7)


def tiles(f, l, r, a, b, nx=1, ny=1, v=-0.204):
    if r - l < 0.013 or b - a < 0.013:
        return
    f.panel(TILE, (l + r) / 2, v, (a + b) / 2, r - l, b - a)
    for x in np.linspace(l, r, nx + 1):
        f.panel(AL, x, v - 0.012, (a + b) / 2, 0.055, b - a)
    for z in np.linspace(a, b, ny + 1):
        f.panel(AL, (l + r) / 2, v - 0.012, z, r - l, 0.048)
    # Vitrified square tiles interrupted by the wider aluminium joints.
    for i in range(1, round((r - l) / 0.207)):
        f.panel(
            JOINT, l + (r - l) * i / round((r - l) / 0.207), v - 0.008, (a + b) / 2, 0.015, b - a
        )
    for j in range(1, round((b - a) / 0.207)):
        f.panel(
            JOINT, (l + r) / 2, v - 0.008, a + (b - a) * j / round((b - a) / 0.207), r - l, 0.013
        )


def fair_reveal(f, x, z, w, h, i, depth=1.26):
    r = f.wall(0, depth, 0)
    pane(r, x, z, w, h, i, "split")
    a, b = x - w / 2 - 0.068, x + w / 2 + 0.068
    low, hi = z - h / 2 - 0.06, z + h / 2 + 0.07
    v = depth - 0.163
    for u in [a, b]:
        f.q("Grey", (u, -0.204, low), (u, v, low), (u, v, hi), (u, -0.204, hi))
        f.panel(AL, u, -0.218, z, 0.052, hi - low + 0.033)
    for y in [low, hi]:
        f.q(SHADE if y > z else "Steel", (a, -0.211, y), (b, -0.211, y), (b, v, y), (a, v, y))
        f.b(AL, x, -0.219, y, b - a + 0.051, 0.07, 0.052)
    f.panel("Metal", x, v - 0.039, hi - 0.231, b - a - 0.126, 0.341)


def fair_main():
    # The stepped glass and sign face SOUTH, on the elevation with three
    # deep reveals. Do not project this facade across the west passage.
    f = Frame(56.94, 220.48, 0)
    v = -4.26
    wall(f, v, 20.235, 5.48, 9.747, "Band")
    for a, b in [(v, 1.3), (1.3, 5), (5, 20.24)]:
        screen(f, a, b, 8.245, 9.444, max(1, round((b - a) / 1.47)), [], GLASS)
    for s in (-1, 1):
        f.panel(GLASS, 3.073 + s * 1.41, -0.209, 7.064, 0.619, 2.385)
    doors(f, 3.17, 5.741)
    _text(f, "THE SHERMAN FAIRCHILD CENTER", -1.42, -0.22, 7.58, 3.954, 0.132, DARK)
    for x in [-4.26, -2.38, -0.53, 1.343, 4.86, 7.4, 10.04, 12.65, 15.24, 17.72]:
        f.panel(ASH, x, -0.181, 6.979, 0.022, 2.402)
    screen(f, 8.93, 14.39, 5.87, 8.158, 5, [], GLASS)
    f.b("Granite", -1.48, -0.254, 5.813, 5.59, 0.235, 0.18)
    f.b("Granite", 12.42, -0.254, 5.813, 15.46, 0.235, 0.18)
    # One open connection beneath the bridge, then a kink in the path.
    g=Frame(52.68,220.48,0,-pi/2)
    wall(g,-7.01,0,5.57,10.23,"Band")
    screen(g,-6.83,-.062,8.19,9.33,5,[],GLASS)
    wall(Frame(52.68,227.49,0,pi),-2.10,0,5.58,10.34,"Band")
    slab("Band",40.92,52.88,220.4,226.61,9.16,9.45,True)
    slab("Band",40.92,52.88,220.4,226.61,13.44,13.62,True)
    for x in (42,44.62,47.24,49.86,52.48):
        for y in (221.28,225.44):
            W.b("Lamp",x,y,9.134,.26,.26,.048)
    f.b(AL,-7.29,-.296,9.28,14.63,.205,1.03)
    for u in np.arange(-14.6,-.05,1.46):
        f.panel("Steel",u,-.404,9.28,.032,1.02)
    screen(f,-11.98,-2.02,9.803,13.49,7,[],GLASS)
    wall(f.wall(0,1.34,0),-11.98,v,9.44,13.651,"Steel")
    for x in (-15.32,-13.12):
        f.b("Steel",x,0,10.04,.073,.08,1.15)
    for z in (9.89,10.56):
        f.b("Metal",-14,0,z,4.04,.065,.054)
    f.t(TILE, (-6.38, -0.232, 13.68), (-0.008, -0.232, 13.68), (-0.008, -0.232, 9.033))
    f.stroke(LIGHT, -6.38, 13.685, 0, 9.033, -0.249, 0.196)
    for i in range(1, 4):
        f.panel(AL, -6.38 + i * 1.595, -0.243, 13.68 - 0.582 * i, 0.043, 1.164 * i)
    # The recessed windows sit at the back of a 1.26 m tiled screen.
    wall(f.wall(0, 1.26, 0), 0, 12.76, 9.43, 43.91, "Grey")
    wall(f, 12.76, 20.24, 9.439, 43.91, TILE)
    wall(f.wall(0, 1.34, 0), v, 0, 9.44, 13.651, "Steel")
    # Keep the oblique strip behind the glass.

    wall(f, -16.05, 0, 13.56, 43.918, TILE)
    # Central bay of the lower band aligns with the doors.
    for k in range(3):
        u = 3.17 + 3.99 * k
        tiles(f, u - (3.167 if not k else 2.396), u - 1.588, 9.072, 39.44, 1, 7)
        f.b(TILE, u, -0.08, 11.365, 3.135, 0.251, 4.596)
        tiles(f, u - 1.584, u + 1.584, 9.072, 11.512)
        tiles(f, u - 1.584, u + 1.584, 13.071, 13.72)
        screen(f, u - 1.487, u + 1.487, 11.569, 12.98, 2, [], GLASS, v=-0.222)
        f.b(AL, u, -0.322, 11.534, 3.34, 0.334, 0.088)
        for j in range(6):
            bottom = 13.72 + 4.286 * j
            tiles(f, u - 1.585, u + 1.585, bottom, bottom + 1.024)
            z = bottom + 2.651
            fair_reveal(f, u, z, 3.012, 3.057, k + j)
        tiles(f, u - 1.585, u + 1.585, 39.432, 40.82)
    tiles(f, 12.76, 20.218, 9.06, 40.84, 3, 7)
    # Two much shallower pairs of sash windows in the projecting wing.
    for j in range(6):
        z = 16.365 + 4.286 * j
        for i, u in enumerate([-13.49, -9.57]):
            pane(f, u, z, 3.53, 3.055, i + j, "split")
            tiles(f, u - 1.826, u + 1.826, z - 2.68, z - 1.629)
            tiles(f, u - 1.822, u + 1.822, z + 1.627, z + 1.765)
        if j == 2:
            screen(f, -7.42, -0.097, z - 1.535, z + 1.11, 5, [], GLASS, v=-0.232)
        else:
            tiles(f, -7.36, -0.069, z - 2.64, z + 1.627, 3)
        screen(f, -7.92, -7.77, z - 1.553, z + 1.574, 1, [], GLASS, v=-0.224)
    for l, r in [(-16.05, -15.31), (-11.67, -11.39), (-7.75, -7.74), (-7.77, -7.36)]:
        tiles(f, l, r, 13.68, 39.45, 1, 6)
    f.b(AL, -8.02, -0.126, 13.63, 16.08, 0.323, 0.112)
    for j in range(2):
        screen(
            f,
            -16.04,
            -7.426,
            39.523 + j * 2.142,
            41.614 + j * 2.142,
            8,
            [40.31 + j * 2.142],
            BLUE,
            v=-0.231,
        )
    tiles(f, -7.42, 0.08, 39.5, 40.83, 3)
    screen(f, -7.42, 20.12, 40.861, 43.797, 16, [42.032], GLASS, v=-0.235)
    for u in np.arange(-16.01, 20.234, 2.232):
        f.b(AL, u, 0.165, 44.278, 0.057, 0.057, 0.669)
    f.b(AL, 0, 0.165, 44.61, 40.53, 0.059, 0.063)
    lintel(f, -16.02, 20.21, 43.884, 0.55)


def fair_sides(b):
    from fairchild_walk import colonnade
    colonnade()
    p = b["polygon"]
    for layer, ring in enumerate([p, b["level_polygons"][-1]]):
        for (x, y), (xx, yy) in pairwise(ring + ring[:1]):
            w = hypot(xx - x, yy - y)
            if w < 0.1:
                continue
            f = Frame(x, y, 0, atan2(yy - y, xx - x))
            if y<221 and yy<221 and w>32:
                if not layer:wall(f,0,w,-9.35,5.67,"Granite")
                continue
            if abs(x - 47.8) < 0.1 and abs(xx - 47.8) < 0.1:
                if not layer:
                    wall(f, 0, w, -9.35, 5.735, "Granite")
                continue
            lo, hi = (36.9, 43.91) if layer else (-9.35, 36.9)
            if not layer and max(x,xx)<53 and max(y,yy)<231:
                lo=9.44
            if not layer and y > 268 and yy > 268 and min(x, xx) < 48:
                lo = 13.5
            if not layer and abs(x - 54.77) < 0.02 and abs(xx - 54.77) < 0.02:
                lo = 9.64
            wall(f, 0, w, lo, hi, TILE)
            if not layer and lo < 5:
                f.b("Granite", w / 2, -0.149, -1.8385, w, 0.044, 15.023)
            if w < 2.94:
                continue
            count = max(1, round(w / 4.19))
            bay = w / count
            for u in np.linspace(0.027, w - 0.027, count + 1):
                f.panel(AL, u, -0.179, (lo + hi) / 2, 0.073, hi - lo)
            if layer:
                screen(f, 0.065, w - 0.065, 37.69, 43.39, count * 2, [39.91, 41.71], GLASS, v=-0.19)
                lintel(f, 0, w, 43.81)
                continue
            for j in range(7):
                z = 7.835 + j * 4.371
                if z - 1.39 < lo:
                    continue
                f.panel(AL, w / 2, -0.177, z - 2.067, w, 0.044)
                for k in range(count):
                    u = (k + 0.5) * bay
                    if (k == count - 1 and count > 4) or (count == 1 and j % 3 != 2):
                        continue
                    pane(f, u, z, bay * 0.708, 2.737 if j != 1 else 1.24, j + k, "split")
            lintel(f, 0, w, 36.8)
    geom.poly("Roof", Polygon(p).difference(Polygon(b["level_polygons"][-1])), 36.9, 0.049, True)
    # The ventilated stair tower at the split in the two red wings.
    f = Frame(47.926, 228.041, 0, -pi / 2)
    for k in range(7):
        if not k:continue
        z = 5.8 + k * 4.42
        screen(f, -1.175, 1.159, z, z + 4.35, 1, [z + 2.4], BLUE, v=-0.21)
        f.stroke(AL, -1.145, z + 0.06, 1.128, z + 2.22, -0.25, 0.11)
        f.stroke(AL, 1.128, z + 2.22, -1.145, z + 4.331, -0.25, 0.11)
    f.b("Roof", 0, 1.91, 36.96, 2.632, 4.29, 0.17)


def fair_roof():
    array_bank(62.42, 248.24, 6.58, 42.70, 43.90, 52.30, 9, True)
    for x in (58.22, 66.46):
        slab("Grey", x - 0.363, x + 0.363, 225.1, 269.95, 43.90, 46.31)
        for y in np.arange(226.78, 268.2, 4.62):
            slab("Steel", x - 0.373, x + 0.373, y - 0.264, y + 0.264, 46.31, 48.7)
            slab(AL, x - 0.448, x + 0.448, y - 0.324, y + 0.324, 48.70, 48.82)
    for x in (50.33, 74.35):
        for y in np.arange(230.77, 269.5, 3.65):
            slab("Steel", x - 0.23, x + 0.23, y - 0.42, y + 0.42, 43.90, 44.39)
            slab(AL, x - 0.34, x + 0.34, y - 0.427, y + 0.427, 44.39, 44.44)
    for j in range(9):
        y = 229.31 + 4.73 * j
        for x in (60.62, 64.24):
            slab("Metal", x - 0.15, x + 0.15, y - 0.133, y + 0.133, 52.35, 53.35)
            slab(AL, x - 0.15, x + 0.15, y - 0.133, y + 0.133, 53.35, 53.48)


def update_registry(scene, s, f):
    portal = {SCH: [0.403, 264.9, 6.70], FAIR: [60.11, 220.48, 5.741]}
    footprints = {}
    for b in [s, f]:
        key = b["name"]
        z = portal[key][-1]
        b["ground"] = b["z"][3] = z
        b["door"] = portal[key]
        shape = Polygon(b["polygon"])
        if key == SCH:
            shape = shape.difference(rect(-15.57, 260, 16.36, 264.91))
        else:
            # The publicly accessible ground plane follows the backing wall
            # inside the cantilever. The upper storeys retain the survey ring.
            shape = shape.difference(rect(37, 218, 52.68, 228))
            shape = shape.difference(rect(37, 227.49, 54.775, 270.17))
        shape = orient(shape)
        for i in (3, 4):
            b["level_polygons"][i] = [
                [round(x, 3), round(y, 3)] for x, y in list(shape.exterior.coords)[:-1]
            ]
        footprints[key] = shape
    for spawn in scene["spawns"]:
        if spawn["building"] in portal and spawn["level"] == "4":
            spawn["z"] = portal[spawn["building"]][-1]
    keep = []
    for m in scene["meshes"]:
        n, _, part = m["name"].partition(" • ")
        if n not in portal:
            if m["name"] == "City • Foundations" and m["material"] in ("Steel", "Glass1"):
                v = np.asarray(m["vertices"]).reshape(-1, 3)
                if len(v) == 16 and np.max(abs(v[:, 1] - 290)) < 2:
                    continue
            keep.append(m)
            continue
        if part == "Roof" or (
            part.startswith("Level ") and part not in ("Level 3", "Level 4", "Level 5")
        ):
            keep.append(m)
            continue
        if not part.startswith("Level "):
            continue
        b = s if n == SCH else f
        a = np.array(m["vertices"], float).reshape(-1, 3)
        x, y, z = a.T
        if part == "Level 5" and m["material"] == "Floor":
            geom.group(m["name"])
            geom.poly("Floor", footprints[n], b["z"][4] - 0.19, 0.19, True)
            continue
        if part == "Level 4" and m["material"] == "Terrazzo":
            # The plate spans both the enclosed area and the public walk.
            geom.group(m["name"])
            geom.poly("Terrazzo", footprints[n], b["z"][3] - 0.19, 0.19, True)
            geom.group(n + " • Outdoor entrance")
            outside = Polygon(b["polygon"]).difference(footprints[n])
            if n == FAIR:
                # engineering_plaza fills this cut with the graded walk.
                assert outside.area > 300
            continue
        if part in ("Level 4", "Level 3"):
            shift = b["z"][3] - 6
            if part == "Level 3":
                z += shift * np.clip((z - 2.25) / 3.56, 0, 1)
            else:
                z += shift * np.clip((b["z"][4] - 0.19 - z) / (b["z"][4] - 0.19 - 6), 0, 1)
        if n == FAIR and part in ("Level 4", "Level 5"):
            x += np.clip((58 - x) / 3.0, 0.0, 1.0) * np.clip((y - 255) / 2, 0.0, 1.0) * 2.12
        m["vertices"] = a.round(3).ravel().tolist()
        keep.append(m)
    scene["meshes"] = keep


def refine(scene):
    names = {b["name"]: b for b in scene["buildings"]}
    s, f = names[SCH], names[FAIR]
    scene["materials"].update({AL: [176, 181, 180], TILE: [179, 86, 67], JOINT: [197, 135, 107],
                               'Porcelain': [228,226,216], 'Prussian': [25,61,96]})
    with _capture() as detail:
        update_registry(scene, s, f)
        geom.group(SCH + " • Masonry and portico")
        # Raised landing at the back of the portico, above a closed plinth.
        wall(Frame(0.398, 262.698, 0, -0.00212), -20.5, 20.5, -6.35, 6.58, "Granite")
        schapiro(s)
        geom.group(SCH + " • Copper court")
        copper()
        geom.group(SCH + " • Skywalks")
        bridges()
        geom.group(FAIR + " • West court")
        fair_main()
        fair_sides(f)
        geom.group(FAIR + " • Mechanical spine")
        fair_roof()
    scene["meshes"].extend(detail.values())
