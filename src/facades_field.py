"""South Court • Hamilton and Journalism, after landform.refine.

Architectural reference and placement notes in output/facades-field/README.md.
Keep the structural walls and every upper storey from uppercity. The new facing
uses separate mullions and planar glass for both the far LOD and the dynamic
window cutter. Existing jambs and the collision gap at each portal stay intact.
"""

from math import cos, pi, sin
from random import Random

import numpy as np
from shapely.geometry import Polygon

import architecture
import geom
from landmarks import (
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
    STONE,
    WOOD,
    Frame,
    _ionic,
    _sculpt,
    _text,
)
from stonework import _capture, _weld

HAMILTON = "Hamilton Hall"
PULITZER = "Pulitzer Hall"
# OSM nodes 3846182257 and 6259917258 in the campus UTM frame.
STATUES = {HAMILTON: (85.886, -42.883), PULITZER: (-86.807, -42.862)}
PITCH = 3.39


def arch(f, x, center, w, rusticated):
    """Masonry voussoirs around a fan-shaped fixed light."""
    r = w / 2
    for j in range(16):
        a = j * pi / 16
        b = (j + 1) * pi / 16

        def p(t, d, y):
            return x + d * cos(t), y, center + d * sin(t)

        f.t(GLASS, (x, -0.188, center), p(a, r, -0.188), p(b, r, -0.188))
        for d, v, m in [
            (r, 0.268, SHADE),
            (r + 0.07, 0.338, LIGHT),
            (r + 0.15, 0.292, STONE),
        ]:
            h = (
                0.07
                if d == r
                else 0.08
                if d == r + 0.07
                else 0.175
                if rusticated
                else 0.064
            )
            f.q(m, p(a, d, -v), p(a, d + h, -v), p(b, d + h, -v), p(b, d, -v))
            f.q(SHADE, p(a, d, -0.183), p(a, d, -v), p(b, d, -v), p(b, d, -0.183))
        if rusticated:
            f.stroke(
                ASH, *p(a, r + 0.15, 0)[::2], *p(a, r + 0.33, 0)[::2], -0.306, 0.025
            )
    f.b(STONE, x, -0.288, center + r + 0.112, 0.262, 0.31, 0.324)
    f.b(LIGHT, x, -0.29, center + r + 0.266, 0.308, 0.341, 0.078)
    f.panel(STONE, x, -0.211, center + r / 2, 0.09, r + 0.02)
    f.panel(STONE, x, -0.215, center, w + 0.1, 0.087)


def sash(f, x, z, w, h, glass, wide=False, arched=False, hood=False):
    # web/dist/fenestration.js looks for these exact pairs and the retained
    # 0.32 m structural wall. Identical sill and head across a single row.
    f.panel("Band", x, -0.168, z, w + 0.295, h + 0.295)
    f.panel("Ink", x, -0.175, z, w + 0.135, h + 0.135)
    f.panel(glass, x, -0.185, z, w, h)
    for sign in (-1, 1):
        f.b(STONE, x + sign * (w / 2 + 0.086), -0.199, z, 0.142, 0.146, h + 0.118)
    f.b(SHADE, x, -0.201, z - h / 2 - 0.154, w + 0.327, 0.201, 0.058)
    f.b(LIGHT, x, -0.233, z - h / 2 - 0.067, w + 0.406, 0.236, 0.131)
    f.b(STONE, x, -0.222, z + h / 2 + 0.06, w + 0.33, 0.164, 0.105)
    f.panel(STONE, x, -0.202, z - 0.012, w, 0.08)
    if wide:
        f.b(LIGHT, x, -0.216, z, 0.095, 0.083, h)
        f.panel(DARK, x, -0.203, z + 0.29 * h, w, 0.026)
    else:
        for sign in (-1, 1):
            f.panel(DARK, x + sign * w * 0.267, -0.205, z, 0.018, h)
    if hood:
        f.b(SHADE, x, -0.238, z + h / 2 + 0.204, w + 0.416, 0.298, 0.143)
        f.b(LIGHT, x, -0.268, z + h / 2 + 0.304, w + 0.59, 0.432, 0.092)
    if arched:
        arch(f, x, z + h / 2 + 0.025, w, wide)


def lantern(f, x):
    f.b(DARK, x, -0.393, 2.95, 0.154, 0.15, 0.985)
    f.b(DARK, x, -0.597, 2.645, 0.069, 0.47, 0.085)
    f.cylinder(PEARL, x, -0.818, 2.805, 0.113, 0.206, 0.866, 8)
    for z, r, h in [
        (2.56, 0.088, 0.243),
        (2.781, 0.163, 0.084),
        (3.631, 0.282, 0.089),
        (3.714, 0.238, 0.063),
    ]:
        f.cylinder(DARK, x, -0.818, z, r, r * 0.91, h, 8)
    for j in range(6):
        a = j * pi / 3
        f.r(
            DARK,
            (x + 0.134 * cos(a), -0.818 + 0.134 * sin(a), 2.78),
            (x + 0.288 * cos(a), -0.818 + 0.288 * sin(a), 3.951),
            0.022,
            5,
        )


def entry(f, b, ham, flank, ledge):
    # The original collision aperture is retained as one of the three doors.
    # Three thresholds stay within the controller step and clearance budgets.
    gate = -1 if ham else 0
    clear = min(3.12, b["z"][b["levels"].index("1") + 1] - 0.32)
    head = ledge - 1.145
    for j in range(3):
        z = 0.074 + 0.062 * j
        f.b("Granite", 0, -1.225 + 0.236 * j, z * 0.5, 14.86, 2.28 - 0.472 * j, z, True)
        f.b(LIGHT, 0, -2.348 + 0.472 * j, z - 0.014, 14.89, 0.092, 0.031)
    for i in range(-1, 2):
        x = PITCH * i
        w = 2.62 if i == gate else 1.925
        # Recessed doors, continuous nine-light transoms and bronze rails.
        start = clear + 0.023 if i == gate else 0.212
        f.panel(DARK, x, -0.291, (head + start) / 2, w, head - start)
        for side in (-1, 1):
            a = x + side * w * 0.25
            if i != gate:
                f.b(WOOD, a, -0.32, 1.35, w * 0.49, 0.049, 2.29)
                f.panel(BRONZE, a, -0.352, 0.41, w * 0.485, 0.4)
                f.panel(GLASS, a, -0.352, 1.633, w * 0.425, 1.553)
                f.panel(WOOD, a, -0.367, 1.65, w * 0.43, 0.063)
                f.panel(WOOD, a, -0.369, 1.63, 0.063, 1.542)
                f.b(GILT, x + side * 0.126, -0.405, 1.31, 0.044, 0.106, 0.386)
            bottom = clear + 0.113 if i == gate else 2.565
            f.panel(GLASS, a, -0.351, (bottom + head) / 2, w * 0.441, head - bottom)
            f.panel(WOOD, a, -0.369, (bottom + head) / 2, w * 0.445, 0.067)
            f.panel(WOOD, a, -0.371, (bottom + head) / 2, 0.071, head - bottom)
            f.b(
                WOOD, x + side * (w * 0.5 - 0.043), -0.325, head / 2, 0.094, 0.155, head
            )
            f.b(
                STONE, x + side * (w * 0.5 + 0.095), -0.275, head / 2, 0.19, 0.284, head
            )
        f.b(WOOD, x, -0.376, clear + 0.053 if i == gate else 2.493, w, 0.084, 0.14)
        f.b(WOOD, x, -0.369, head, w, 0.11, 0.119)
        f.b(LIGHT, x, -0.33, head + 0.14, w + 0.493, 0.381, 0.201)
    # Rusticated base coursing. Narrow central piers leave the original opening.
    for j in range(4):
        x = (j - 1.5) * PITCH
        w = 1.35 if j in (0, 3) else 1.038
        for k in range(8):
            f.b(STONE, x, -0.26, (k + 0.5) * head / 8, w, 0.279, head / 8 - 0.027)
        lantern(f, x)
    # Four aligned ashlar piers continue between the principal lights.
    for j in range(4):
        x = (j - 1.5) * PITCH
        f.b(SHADE, x, -0.183, (ledge + flank) / 2, 1.245, 0.057, flank - ledge)
        f.b(STONE, x, -0.218, (ledge + flank) / 2, 1.044, 0.036, flank - ledge)
    for i in (-1, 0, 1):
        if i and not ham:
            continue
        x = i * PITCH
        c = ledge - 0.511
        f.r(SHADE, (x, -0.676, c), (x, -0.971, c), 0.434, 24)
        f.r(LIGHT, (x, -0.961, c), (x, -1.024, c), 0.355, 24)
        for j in range(14):
            a = j * pi / 7
            f.sphere(
                STONE,
                x + 0.399 * cos(a),
                -1.027,
                c + 0.399 * sin(a),
                0.062,
                0.046,
                0.079,
                5,
            )
    for z, w, d, h, m in [
        (head + 0.372, 12.034, 0.72, 0.244, SHADE),
        (head + 0.539, 12.341, 0.806, 0.089, LIGHT),
        (ledge - 0.361, 12.315, 0.708, 0.631, STONE),
        (ledge - 0.071, 12.619, 0.882, 0.123, LIGHT),
    ]:
        f.b(m, 0, -0.378, z, w, d, h)
    # Keep the high colonnade above the terrace. The axes follow the doors.
    for j in range(4):
        x = (j - 1.5) * PITCH
        _ionic(f, x, -0.877, ledge, flank - ledge - 0.205, 0.565)
    for z, w, d, h, m in [
        (-0.126, 12.31, 1.819, 0.245, STONE),
        (0.078, 12.62, 1.924, 0.145, LIGHT),
        (0.511, 12.34, 1.81, 0.716, STONE),
        (0.912, 12.75, 2.08, 0.095, SHADE),
        (1.102, 12.966, 2.114, 0.113, STONE),
        (1.218, 13.433, 2.31, 0.117, LIGHT),
    ]:
        f.b(m, 0, -d / 2, flank + z, w, d, h)
    for i in range(45):
        f.b(STONE, (i - 22) * 0.278, -2.023, flank + 0.995, 0.148, 0.262, 0.116)
    _text(
        f,
        "HAMILTON" if ham else "JOURNALISM",
        0,
        -1.882,
        flank + 0.515,
        4.344 if ham else 5.74,
        0.423,
        DARK,
        17,
    )


def cornice(f, w, z):
    for dz, d, h, m in [
        (-0.851, 0.529, 0.256, STONE),
        (-0.69, 0.591, 0.074, SHADE),
        (-0.371, 0.754, 0.172, STONE),
        (-0.23, 0.823, 0.112, SHADE),
        (-0.116, 0.922, 0.135, LIGHT),
        (0.022, 0.885, 0.137, STONE),
    ]:
        f.b(m, 0, 0.063 - d * 0.5, z + dz, w + 0.339, d, h)
    n = round(w / 0.39)
    for i in range(n):
        f.b(STONE, ((i + 0.5) / n - 0.5) * w, -0.541, z - 0.553, 0.174, 0.28, 0.173)


def orders(f, x, top, bottom, ham):
    z = (bottom + top) / 2
    h = top - bottom
    f.b(STONE, x, -0.218, z, 0.909, 0.239, h)
    f.b(LIGHT, x, -0.35, z, 0.801, 0.089, h - 0.368)
    for s in (-1, 1):
        f.b(STONE, x, -0.293, z + s * (h / 2 - 0.283), 1.092, 0.414, 0.535)
        f.b(LIGHT, x, -0.339, z + s * (h / 2 - 0.062), 1.226, 0.521, 0.115)
        f.b(SHADE, x, -0.225, z + s * (h / 2 - 0.607), 0.995, 0.367, 0.097)
        if ham:
            f.stroke(SHADE, x - 0.31, z, x, z + s * 0.357, -0.409, 0.053)
            f.stroke(SHADE, x + 0.31, z, x, z + s * 0.357, -0.409, 0.053)
    if not ham:
        for i in range(1, 21):
            f.panel(ASH, x, -0.399, bottom + h * i / 21, 0.8, 0.031)


def treatment(b, e, bottom, cap, front, rng):
    ham = b["name"] == HAMILTON
    f = Frame(e.x, e.y, 0, e.a)
    z = b["z"][b["levels"].index("1") :]
    pedestal = z[2]
    band = z[6] - 0.797
    # The Hamilton connector projects from the east edge. The lower doorway
    # centre coincides with the western of the three portico bays in this grid.
    offset = (b["door"][0] - e.x) / e.c + (PITCH if ham else 0.0) if front else 0.0
    if front:
        bays = [
            (j, offset + j * PITCH)
            for j in range(-9, 10)
            if abs(offset + j * PITCH) < e.w / 2 - 1.062
        ]
    else:
        bays = [(i, i * e.w / 5.125) for i in range(-2, 3)]
    if bottom < 0.1:
        if front:
            entry(f.wall(offset, 0, 0), b, ham, band, pedestal)
        for q in range(9):
            a = pedestal * q / 9
            c = a + pedestal / 9
            if front and a > pedestal - 0.8:
                f.b(STONE, offset, -0.184, (a + c) / 2, 12.23, 0.046, c - a - 0.024)
            for sign in (-1, 1):
                l, r = (6.064 if front else 0), e.w / 2 - offset * sign
                # A projecting course at sill level, with vertical piers below.
                if a < pedestal * 0.13 or a > pedestal * 0.696:
                    f.b(
                        STONE,
                        offset + sign * (l + r) / 2,
                        -0.171,
                        (a + c) / 2,
                        r - l,
                        0.094,
                        c - a - 0.021,
                    )
        # Continue the rusticated limestone between openings right across
        # the basement, taking care not to put an opaque skin over the glass.
        left = -e.w / 2
        spans = []
        for j, u in bays:
            if front and abs(j) < 2:
                continue
            spans.append((u - 0.783, u + 0.783))
        if front:
            spans.append((offset - 5.847, offset + 5.847))
        for x0, x1 in sorted(spans) + [(e.w / 2, e.w / 2)]:
            if x0 > left:
                for k in range(2, 7):
                    f.b(
                        STONE,
                        (x0 + left) / 2,
                        -0.178,
                        (k + 0.5) * pedestal / 9,
                        x0 - left,
                        0.081,
                        pedestal / 9 - 0.02,
                    )
            left = x1
        for height, d, h, m in [
            (pedestal - 0.684, 0.396, 0.121, SHADE),
            (pedestal - 0.441, 0.425, 0.355, STONE),
            (pedestal - 0.151, 0.534, 0.206, LIGHT),
        ]:
            f.b(m, 0, -0.104, height, e.w + 0.133, d, h)
    if cap > pedestal + 0.1:
        if front and ham:
            for i in range(10):
                u = offset + (i - 4.5) * PITCH * 2 + (0.5 if i < 5 else -0.5) * PITCH
                if abs(u) < e.w / 2 - 0.73:
                    f.b(
                        STONE,
                        u,
                        -0.208,
                        (band + z[-1]) / 2,
                        0.683,
                        0.154,
                        z[-1] - band - 0.037,
                    )
        cornice(f, e.w, z[-1] - 0.09)
        for h, d, t, m in [
            (-0.26, 0.464, 0.113, SHADE),
            (-0.103, 0.649, 0.202, STONE),
            (0.034, 0.712, 0.069, LIGHT),
        ]:
            f.b(m, 0, -0.093, band + h, e.w + 0.274, d, t)
        if front:
            for s in [-1, 1]:
                for x in [8.475, 11.865, 18.645, 28.815]:
                    u = offset + s * x
                    if abs(u) > e.w / 2 - 0.6:
                        continue
                    orders(f, u, band, pedestal, ham)
        else:
            for s in [-1, 1]:
                orders(f, s * (e.w / 2 - 0.637), band, pedestal, ham)
    for j, x in bays:
        principal = front and abs(j) <= 1
        tall = principal or abs(j) in (4, 5, 7, 8) or not front and abs(j) <= 1
        if bottom < 0.1 and not principal:
            w = 1.193
            sash(f, x, pedestal * 0.446, w, pedestal * 0.416, "Glass0")
            for s in (-1, 1):
                f.b(
                    STONE,
                    x + s * (w / 2 + 0.254),
                    -0.194,
                    pedestal * 0.447,
                    0.309,
                    0.138,
                    pedestal * 0.473,
                )
                for k in range(1, 5):
                    f.b(
                        DARK,
                        x + s * 0.134 * k,
                        -0.234,
                        pedestal * 0.446,
                        0.024,
                        0.026,
                        pedestal * 0.41,
                    )
            f.b(DARK, x, -0.226, pedestal * 0.444, w + 0.033, 0.032, 0.055)
        if cap <= pedestal + 0.1:
            continue
        for k in range(2, 8):
            h = z[k + 1] - z[k]
            w = 1.926 if principal else 1.744 if tall and k < 6 else 1.294
            center = z[k] + h * 0.45
            # Arched pair over the tall lower lights, attic separated from the
            # upper cornice. The model floor grid stays visible at the transom.
            curved = k == 3 and tall and (not principal or not ham)
            wh = h * (
                0.485 if k == 3 else 0.489 if k == 5 else 0.44 if k == 7 else 0.537
            )
            g = rng.choice(["Glass0", "Glass1", "Glass2", "Glass3", "Glass4"])
            sash(
                f,
                x,
                center,
                w,
                wh,
                g,
                (principal or tall and k in (2, 3)),
                curved,
                k == 6 and not principal,
            )
            if principal and k == 5:
                f.b(STONE, x, -0.192, z[k] + 0.395, w + 0.38, 0.127, 0.191)
            if k == 2 and tall:
                a = center + wh / 2 + 0.133
                c = z[3] + (z[4] - z[3]) * 0.2075 - 0.176
                f.b(STONE, x, -0.201, (a + c) / 2, w + 0.262, 0.137, c - a)
                f.panel(SHADE, x, -0.274, (a + c) / 2, w - 0.111, c - a - 0.191)
                f.b(LIGHT, x, -0.298, c - 0.045, w + 0.481, 0.241, 0.09)
            if k == 3 and principal and ham:
                for kx in range(-6, 7):
                    f.b(
                        LIGHT,
                        x + kx * 0.143,
                        -0.343,
                        center - wh / 2 + 0.208,
                        0.033,
                        0.046,
                        0.416,
                    )
                f.b(STONE, x, -0.345, center - wh / 2 + 0.435, w + 0.168, 0.072, 0.048)
            if principal and k == 4:
                a = z[k] + 0.77
                f.b(STONE, x, -0.184, a - 0.362, w + 0.401, 0.09, 0.141)
            if k == 6 and ham:
                f.b(LIGHT, x - w / 2 - 0.234, -0.277, center, 0.18, 0.193, wh + 0.513)


def facades(b):
    rng = Random(b["city_id"])
    ham = b["name"] == HAMILTON
    z = b["z"]
    stages = [(0, 2), (2, 8)] if ham else [(0, 9)]
    geom.group(b["name"] + " • Facade")
    for n, (start, stop) in enumerate(stages):
        p = Polygon(b["level_polygons"][start])
        bottom = z[start] - (0 if n else 0.18)
        cap = z[stop]
        rows = list(
            zip(
                z[max(start, b["levels"].index("1")) : stop],
                z[max(start, b["levels"].index("1")) + 1 : stop + 1],
            )
        )
        for e in architecture.edges(p):
            south = e.c > 0.97 and e.w > 48
            side = e.w > 13 and e.s * (-1 if ham else 1) > 0.96
            if south or side:
                treatment(b, e, bottom, cap, south, rng)
            else:
                face = b if not n else {**b, "style": "brick"}
                # Capture the secondary ornament only. The originals already
                # contain all solid structural walls, bases and lintels.
                with _capture() as trim:
                    architecture.wall(e, face, bottom, cap, rows, "BrickRed")
                for m in trim.values():
                    if m["collision"]:
                        continue
                    v = m["vertices"]
                    geom.emit(
                        m["material"], zip(v[0::3], v[1::3], v[2::3]), m["indices"]
                    )


def pedestal(name):
    x, y = STATUES[name]
    f = Frame(x, y, 0)
    geom.group("Court • Memorials")
    for bottom, top, w, d, m in [
        (0, 0.145, 1.65, 1.68, ASH),
        (0.145, 0.311, 1.424, 1.456, STONE),
        (0.311, 0.38, 1.35, 1.373, LIGHT),
        (0.38, 1.976, 1.053, 1.103, STONE),
        (1.976, 2.062, 1.184, 1.234, SHADE),
        (2.062, 2.179, 1.298, 1.312, STONE),
        (2.179, 2.264, 1.416, 1.452, LIGHT),
        (2.264, 2.308, 1.132, 1.128, ASH),
        (2.308, 2.39, 0.957, 0.968, PATINA),
    ]:
        f.b(m, 0, 0, (bottom + top) * 0.5, w, d, top - bottom, True)
    for s in [-1, 1]:
        f.b(SHADE, s * 0.442, -0.554, 1.178, 0.027, 0.011, 1.442)
        f.b(SHADE, 0, -0.554, 1.178 + s * 0.72, 0.903, 0.011, 0.023)
    _text(
        f,
        "HAMILTON" if name == HAMILTON else "JEFFERSON",
        0,
        -0.566,
        1.198,
        0.743,
        0.101,
        BRONZE,
        12,
    )


def effigy(name):
    ham = name == HAMILTON
    x, y = STATUES[name]
    f = Frame(x, y, 2.383, 0.1 if ham else -0.154)
    geom.group("Court • Bronze figures")
    # A long frock, breeches, stockings, buckled shoes. The rear tails fall
    # below both hips and open at centre. Distinct left arms carry paper/frock.
    for s in (-1, 1):
        a = 0.223 * s
        b = -0.182 if (s < 0) != ham else 0.136
        f.sphere(PATINA, a, b - 0.086, 0.073, 0.113, 0.245, 0.079, 9)
        f.b(RIDGE, a, b - 0.2, 0.135, 0.13, 0.064, 0.054)
        _sculpt(
            f,
            [
                (a, b, 0.075, 0.074, 0.089),
                (a, b, 0.217, 0.062, 0.071),
                (a, b * 0.83, 0.489, 0.103, 0.119),
                (a * 0.96, b * 0.629, 0.667, 0.079, 0.091),
                (a * 0.89, b * 0.568 - 0.057, 0.787, 0.096, 0.113),
                (a * 0.8, b * 0.398, 0.887, 0.132, 0.142),
                (a * 0.714, b * 0.173, 1.207, 0.145, 0.168),
                (a * 0.66, 0, 1.426, 0.148, 0.191),
            ],
            10,
        )
        _sculpt(
            f,
            [
                (s * 0.316, 0.103, 0.863, 0.13, 0.147),
                (s * 0.307, 0.108, 1.048, 0.113, 0.16),
                (s * 0.257, 0.097, 1.342, 0.134, 0.185),
                (s * 0.228, 0.058, 1.563, 0.092, 0.16),
                (s * 0.27, 0.052, 1.938, 0.111, 0.19),
                (s * 0.282, 0.044, 2.064, 0.126, 0.178),
            ],
            12,
            PATINA,
            5,
        )
        _sculpt(
            f,
            [
                (s * 0.204, 0.223, 0.859, 0.203, 0.119),
                (s * 0.194, 0.183, 1.127, 0.181, 0.122),
                (s * 0.174, 0.197, 1.385, 0.167, 0.113),
                (s * 0.144, 0.124, 1.757, 0.177, 0.12),
            ],
            11,
            PATINA,
            5,
        )
    _sculpt(
        f,
        [
            (0, 0, 1.205, 0.294, 0.201),
            (0, 0, 1.367, 0.342, 0.212),
            (0, 0, 1.58, 0.278, 0.191),
            (0, 0, 1.816, 0.333, 0.223),
            (0, 0, 1.98, 0.376, 0.22),
            (0, 0, 2.09, 0.305, 0.171),
            (0, 0, 2.158, 0.135, 0.126),
            (0, -0.04, 2.294, 0.11, 0.123),
        ],
        16,
    )
    for s in (-1, 1):
        _sculpt(
            f,
            [
                (s * 0.168, -0.162, 2.14, 0.071, 0.043),
                (s * 0.203, -0.205, 2.024, 0.096, 0.046),
                (s * 0.173, -0.227, 1.917, 0.052, 0.023),
                (s * 0.059, -0.222, 1.558, 0.03, 0.022),
            ],
            7,
            RIDGE,
        )
    for i in range(5):
        f.sphere(RIDGE, 0, -0.219, 1.461 + i * 0.103, 0.022, 0.027, 0.023, 6)
    _sculpt(
        f,
        [
            (-0.304, 0.013, 2.013, 0.149, 0.148),
            (-0.38, -0.053, 1.864, 0.121, 0.11),
            (-0.433, -0.123, 1.634, 0.116, 0.103),
            (-0.359, -0.269, 1.607, 0.109, 0.117),
            (-0.167, -0.36, 1.68 if ham else 1.847, 0.092, 0.101),
        ],
        10,
        PATINA,
        4,
    )
    f.sphere(RIDGE, -0.102, -0.352, 1.696 if ham else 1.874, 0.125, 0.087, 0.093, 8)
    if ham:
        _sculpt(
            f,
            [
                (0.299, 0.017, 2.024, 0.132, 0.157),
                (0.397, 0.01, 1.759, 0.118, 0.126),
                (0.445, 0.018, 1.61, 0.115, 0.113),
                (0.523, -0.082, 1.296, 0.088, 0.113),
            ],
            10,
            PATINA,
            4,
        )
        f.sphere(PATINA, 0.548, -0.093, 1.217, 0.076, 0.098, 0.117, 8)
        f.r(RIDGE, (0.437, -0.128, 1.237), (0.764, -0.083, 1.147), 0.039, 8)
    else:
        _sculpt(
            f,
            [
                (0.283, 0, 2.017, 0.167, 0.168),
                (0.446, 0.034, 1.877, 0.179, 0.191),
                (0.497, -0.008, 1.676, 0.156, 0.191),
                (0.311, -0.217, 1.54, 0.151, 0.182),
            ],
            10,
            PATINA,
            5,
        )
        _sculpt(
            f,
            [
                (0.38, -0.114, 0.683, 0.154, 0.093),
                (0.37, -0.037, 0.903, 0.147, 0.137),
                (0.422, -0.017, 1.296, 0.163, 0.155),
                (0.424, -0.115, 1.682, 0.206, 0.161),
            ],
            14,
            PATINA,
            7,
        )
        f.sphere(RIDGE, 0.183, -0.26, 1.52, 0.139, 0.082, 0.089)
    h = f.wall(0, -0.057, 2.393, -0.225 if ham else 0.307)
    h.sphere(PATINA, 0, 0, 0.006, 0.186, 0.205, 0.237, 12)
    h.sphere(PATINA, 0, -0.099, -0.091, 0.138, 0.133, 0.129, 10)
    h.r(RIDGE, (0, -0.187, 0.048), (0, -0.258, -0.047), 0.033, 7)
    h.r(RIDGE, (-0.067, -0.217, -0.113), (0.053, -0.216, -0.113), 0.013, 6)
    for s in (-1, 1):
        h.r(PATINA, (s * 0.025, -0.217, 0.037), (s * 0.131, -0.162, 0.054), 0.029, 6)
        h.sphere(DARK, s * 0.073, -0.19, 0.002, 0.034, 0.018, 0.016, 6)
        h.sphere(PATINA, s * 0.173, 0.011, -0.02, 0.043, 0.035, 0.062, 7)
    for j in range(13):
        t = pi * j / 12
        for k in range(3 if ham else 5):
            h.sphere(
                RIDGE if j % 5 == 2 else PATINA,
                0.151 * cos(t),
                0.15 * sin(t) - 0.029,
                0.188 - k * 0.062,
                0.059,
                0.087,
                0.069,
                6,
            )
    h.sphere(PATINA, 0, 0.165, -0.083, 0.097, 0.089, 0.132, 7)


def clear_old_statues(mesh):
    if mesh["name"] != "Ground • Terraces" or mesh["material"] not in (
        "Granite",
        "Ivory",
        "Band",
        "CopperDark",
    ):
        return
    v = np.asarray(mesh["vertices"]).reshape(-1, 3)
    affected = (
        (np.abs(np.abs(v[:, 0]) - 86) < 1.501)
        & (abs(v[:, 1] + 42.85) < 1.35)
        & (v[:, 2] > -0.1)
        & (v[:, 2] < 6.3)
    )
    if not affected.any():
        return
    faces = np.asarray(mesh["indices"]).reshape(-1, 3)
    faces = faces[~affected[faces].all(axis=1)]
    ids, inverse = np.unique(faces.ravel(), return_inverse=True)
    mesh["vertices"] = v[ids].ravel().tolist()
    mesh["indices"] = inverse.ravel().tolist()


def refine(scene):
    retained = []
    for m in scene["meshes"]:
        if not m["collision"] and m["name"] in (
            HAMILTON + " • Facade",
            PULITZER + " • Facade",
        ):
            continue
        clear_old_statues(m)
        retained.append(m)
    state = architecture.rnd.getstate()
    try:
        with _capture() as details:
            for b in scene["buildings"]:
                if b["name"] in STATUES:
                    architecture.rnd.seed(b["city_id"])
                    facades(b)
                    pedestal(b["name"])
                    effigy(b["name"])
        for m in details.values():
            assert m["material"] in scene["materials"], m["material"]
            if m["name"] == "Court • Bronze figures":
                _weld(m, True)
            retained.append(m)
        scene["meshes"] = retained
    finally:
        architecture.rnd.setstate(state)
    return scene
