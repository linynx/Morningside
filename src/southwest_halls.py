"""Southwest corner, in campus metres. See output/southwest-halls/README.md.

Use the existing packet of interior levels and walkable ramps. Fit the west
offices, theatre, atrium, dormitory and mechanical roofs independently to
survey. Model the outer metalwork as geometry to keep it in all renderers.
"""

from itertools import pairwise
from math import atan2, cos, hypot, pi, sin

import numpy as np

import geom
from landmarks import (
    ASH,
    BLUE,
    BRICK,
    BRONZE,
    DARK,
    GLASS,
    LIGHT,
    PATINA,
    PEARL,
    SHADE,
    STONE,
    VERDIGRIS,
    Frame,
    _text,
)
from stonework import _capture

LERNER = "Alfred J. Lerner Hall"
CARMAN = "Carman Hall"
AL = "Lerner_Aluminium"
TEAL = "Lerner_Steel"
SP = "Lerner_Spandrel"
SKIN = "Lerner_Glazing"
Z0 = -1.10
HEIGHT = (40.65 - Z0) / 13
W = Frame(0, 0, 0)


def _slab(m, x0, x1, y0, y1, z0, z1, solid=False):
    W.b(m, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, solid)


def _wall(f, m, a, b, z0, z1):
    # fenestration.js and the two native exporters match 320 mm walls and
    # backing panels. Keep these unjoined even when the fascia is continuous.
    f.b(m, (a + b) / 2, 0, (z0 + z1) / 2, b - a, 0.32, z1 - z0, True)


def _win(f, u, z, w, h, seed=0, frame=AL, wide=False):
    f.panel("Ink", u, -0.166, z, w + 0.135, h + 0.135)
    f.panel(("Glass0", "Glass4", "Glass2", "Glass1", "Glass3", BLUE, GLASS)[seed % 7], u, -0.185, z, w, h)
    f.b(frame, u, -0.215, z - h / 2 - 0.038, w + 0.19, 0.18, 0.076)
    if wide:
        f.panel(frame, u, -0.194, z + h / 2 + 0.033, w + 0.15, 0.065)
        for s in [-1, 1]:
            f.panel(frame, u + s * (w / 2 + 0.036), -0.194, z, 0.075, h + 0.065)
            f.panel(frame, u + s * w * 0.264, -0.195, z, 0.047, h)
        f.panel(frame, u, -0.196, z + h * 0.18, w, 0.048)
    else:
        f.panel(frame, u, -0.202, z + h * 0.20, w, 0.048)


def _ashlar(f, a, b, z0, z1, nx, nz, v=-0.164):
    # Limestone slab joints. Slightly separated from the surround of the
    # openings, on plain areas of stonework only.
    for u in np.linspace(a, b, nx + 1)[1:-1]:
        f.panel(ASH, u, v, (z0 + z1) / 2, 0.013, z1 - z0)
    for z in np.linspace(z0, z1, nz + 1)[1:-1]:
        f.panel(ASH, (a + b) / 2, v, z, b - a, 0.012)


def _screen(f, a, b, z0, z1, nx, nz, v=-0.19, glass=GLASS, frame=AL, solid=False):
    if solid:
        f.b(DARK, (a + b) / 2, v + 0.12, (z0 + z1) / 2, b - a, 0.12, z1 - z0, True)
    f.panel(glass, (a + b) / 2, v, (z0 + z1) / 2, b - a, z1 - z0)
    for u in np.linspace(a, b, nx + 1):
        f.b(frame, u, v - 0.055, (z0 + z1) / 2, 0.075, 0.145, z1 - z0)
    for z in np.linspace(z0, z1, nz + 1):
        f.b(frame, (a + b) / 2, v - 0.066, z, b - a + 0.055, 0.12, 0.066)


def _louvre(f, a, b, z0, z1, n=8, v=-0.18):
    f.panel(PATINA, (a + b) / 2, v, (z0 + z1) / 2, b - a, z1 - z0)
    for z in np.linspace(z0, z1, n):
        f.panel(AL, (a + b) / 2, v - 0.012, z, b - a, 0.054)


def _roof_plane(x0, x1, y0, y1, z0, z1, bottom, m="Roof", across=False):
    zs = (z0, z0, z1, z1) if across else (z0, z1, z1, z0)
    ring = [(x0, y0, zs[0]), (x1, y0, zs[1]), (x1, y1, zs[2]), (x0, y1, zs[3])]
    W.q(m, *ring, True)
    for p, q in pairwise(ring + ring[:1]):
        W.q("Band", (*p[:2], bottom), (*q[:2], bottom), q, p)


def _west_roof():
    # The patinated roof on Broadway occupies only the L-shaped west and
    # north pitches. At the east and south the edge is almost vertical.
    # Hollow the eaves inside the hip. In particular level 8 must not have
    # a solid slab across its upper landing under the ridge.
    for a, b, c, d in [
        (-118.13, -116.04, -134.95, -93.47),
        (-116.04, -99.56, -95.36, -93.47),
        (-116.04, -99.56, -134.95, -134.79),
        (-99.56, -97.97, -134.95, -93.47),
    ]:
        _slab("Roof", a, b, c, d, 26.98, 27.26, True)
    rings = [(-116.04, -99.56, -134.79, -95.36, 27.21), (-111.15, -100.00, -133.76, -100.17, 31.68)]
    for j in range(4):

        def edge(t, r, j=j):
            x0, x1, y0, y1, z = r
            return [
                (x0 + t * (x1 - x0), y0, z),
                (x1, y0 + t * (y1 - y0), z),
                (x1 + t * (x0 - x1), y1, z),
                (x0, y1 + t * (y0 - y1), z),
            ][j]

        W.q(VERDIGRIS, edge(0, rings[0]), edge(1, rings[0]), edge(1, rings[1]), edge(0, rings[1]), True)
        for t in np.linspace(0, 1, 24 if j % 2 == 0 else 56):
            W.r("Lerner_Seam", edge(t, rings[0]), edge(t, rings[1]), 0.032, 4)
        W.r("Lerner_Seam", edge(0, rings[1]), edge(1, rings[1]), 0.105, 6)
    _slab("Roof", -111.15, -100.00, -133.76, -100.17, 31.46, 31.68, True)
    for y in [-101.6, -112.2, -121.2, -130.4]:
        _slab(AL, -109.83, -109.1, y - 0.35, y + 0.35, 31.68, 31.92)
    _slab("CutStone", -118.12, -98, -139.42, -134.95, 14.4, 16.36, True)
    _slab("Roof", -118.12, -98, -139.42, -134.95, 16.35, 16.43)


def _lerner_roofs():
    _west_roof()
    # Stage volume and L-shaped upper east service strip.
    for a, b, c, d in [
        (-98, -69.05, -130.05, -110),
        (-69.05, -59.60, -135, -104),
        (-69.05, -64.35, -139.45, -135),
    ]:
        _slab("CutStone", a, b, c, d, 14.36, 19.76, True)
        _slab("Roof", a, b, c, d, 19.76, 19.91, True)
    for a, b, c, d in [
        (-69.05, -59.6, -104, -93.56),
        (-59.6, -54.33, -139.43, -93.56),
        (-64.35, -59.6, -139.45, -135),
    ]:
        _slab("Roof", a, b, c, d, 14.73, 14.76, True)
    _roof_plane(-98, -69.05, -135, -130.05, 14.76, 19.8, 14.4, across=True)
    # Sunken service court between the theatre and Carman Hall. The
    # return blocks continue south on either side of the theatre.
    _slab("Roof", -98, -69.05, -139.45, -135, 8.57, 8.61)
    _slab("Band", -98, -69.05, -135.04, -134.81, 8.51, 14.73, True)
    for a, b in [(-118.07, -98), (-69.05, -54.38)]:
        _slab("Floor", a, b, -139.45, -135, 12.667, 12.857, True)
        _slab(BRICK, a, b, -139.5, -139.28, 8.55, 14.69, True)
    _slab("Band", -98.19, -98, -139.45, -135, 8.56, 14.55, True)
    _slab("Band", -69.05, -68.91, -139.45, -135, 8.56, 14.55, True)
    _roof_plane(-98, -69.05, -110, -97.15, 16.84, 15.03, 14.69)
    # A small return behind the front lip clears the top accessible ramp.
    _roof_plane(-98, -69.05, -94.65, -93.32, 12.49, 14.36, 12.28, SKIN)
    _roof_plane(-98, -69.05, -97.15, -94.65, 12.94, 14.81, 12.46, SKIN)
    # Clerestory between the two opposing pitches.
    W.q(SP, (-69.05, -97.11, 14.31), (-98, -97.11, 12.43), (-98, -97.11, 16.84), (-69.05, -97.11, 15.03))
    for x in np.linspace(-98, -69.05, 16):
        t = (x + 98) / 28.95
        z = 12.49 + t * 1.87
        W.b(AL, x, -94.00, z, 0.046, 1.3, 0.056)
        W.b(AL, x, -95.90, z + 0.45, 0.046, 2.5, 0.056)
        W.b(AL, x, -97.08, (z + 16.84 - t * 1.81) / 2, 0.077, 0.08, 16.84 - t * 1.81 - z)
        W.b(STONE, x, -103.56, 16.84 - t * 1.81, 0.112, 12.80, 0.084)
    for y in np.linspace(-109.94, -97.2, 6):
        W.r(STONE, (-98, y, 16.86), (-69.05, y, 15.05), 0.052, 4)
    # Upper east plant screen and the two short stacks visible in ortho.
    f = Frame(-64.33, -104, 0, pi)
    _louvre(f, -2.84, 2.84, 15.4, 17.45, 19)
    for x in [-65.9, -63.9]:
        for y in [-114.7, -119.6]:
            W.cylinder("Shade", x, y, 19.9, 0.62, 0.62, 0.39, 12)
            W.cylinder(PATINA, x, y, 20.29, 0.52, 0.52, 0.025, 12)
    for x in [-95.26, -92.4, -89.42, -86.34]:
        _slab(AL, x - 0.56, x + 0.56, -129.63, -127.56, 19.9, 20.54)
        _slab(DARK, x - 0.35, x + 0.35, -129.19, -128.05, 20.53, 20.56)


def _office(f, w, cols, z0, top=27.24):
    waist = 5.55
    _wall(f, "Granite", 0, w, z0, waist)
    _wall(f, BRICK, 0, w, max(z0, waist), 23.32)
    _wall(f, STONE, 0, w, 23.32, top)
    for z in [waist, 14.52, 23.28]:
        if z < z0:
            continue
        f.b(STONE, w / 2, -0.22, z, w + 0.18, 0.32, 0.36)
        f.b("Band", w / 2, -0.236, z - 0.234, w + 0.1, 0.18, 0.111)
    f.b(VERDIGRIS, w / 2, -0.275, 27.15, w + 0.74, 0.62, 0.24)
    f.b("Lerner_Seam", w / 2, -0.475, 27.31, w + 0.8, 0.26, 0.112)
    for i in range(cols):
        u = w * (i + 0.5) / cols
        _win(f, u, 25.32, 0.83, 1.96, i + 4)
        for j in range(4):
            if 7.66 + 4.44 * j < z0 + 1.14:
                continue
            _win(f, u, 7.66 + 4.44 * j, 1.23, 2.09, i + 4 * j, PATINA)
        if i in (0, cols - 1):
            f.b(
                STONE,
                u + (-1 if i == 0 else 1) * (w / cols / 2 - 0.17),
                -0.205,
                (23.17 + max(5.69, z0)) / 2,
                0.34,
                0.12,
                23.17 - max(5.69, z0),
            )


def _offices():
    f = Frame(-118.07, -93.56, 0, -pi / 2)
    _office(f, 41.37, 14, -4.12)
    for i in range(14):
        u = 41.37 * (i + 0.5) / 14
        if i < 5 or i > 9:
            _win(f, u, -0.51, 0.92, 2.65, i, PATINA)
            continue
        _screen(f, u - 1.45, u + 1.45, -2.74, 1.34, 2, 2, glass=GLASS)
    _louvre(f, 0.52, 40.8, 2.16, 5.08, 22)
    f.b(STONE, 22.08, -0.64, 1.47, 14.94, 1.28, 0.39)
    _text(f, "ALFRED LERNER HALL", 22.08, -1.305, 1.47, 6.75, 0.23, DARK)
    _wall(f, "Granite", 41.37, 45.85, -4.12, 16.36)
    _louvre(f, 41.57, 45.6, 4.58, 16.1, 68)
    f = Frame(-98, -93.56, 0, pi)
    _office(f, 20.07, 7, -4.12)
    for i in range(7):
        _win(f, (i + 0.5) * 20.07 / 7, 0.28, 1.51, 2.48, i, AL, True)
    _louvre(f, 0.38, 19.62, 3.09, 5.17, 17)
    f = Frame(-98, -134.93, 0, pi / 2)
    _wall(f, BRICK, 0, 41.37, 0, 19.78)
    _office(f, 41.37, 14, 19.78)
    for u in [26.75, 29.72, 32.69, 35.66]:
        _win(f, u, 18.22, 1.23, 2.08, 2, PATINA)
    # The south roof face looks out over the Lower Plaza.
    s = Frame(-118.07, -134.93, 0)
    _office(s, 20.07, 7, 16.24)


def _atrium():
    # Preserve the actual 3D flights in 'Hub ramps'. The outer canopy climbs
    # east while the skylight behind it climbs west. The trusses hang just
    # behind the outer skin, in front of the ramp guards.
    for j in range(3):

        def p(t, y, h, j=j):
            return (-95.7 + 26.7 * t, y, 30 / 7 * (j + 0.5 + 0.5 * t) + h)

        for i in range(18):
            a, b = i / 18, (i + 1) / 18
            W.q(
                (SKIN, "Lerner_Gallery", SKIN, "Lerner_Gallery", "Lerner_Gallery")[i % 5],
                p(b, -94.97, -0.41),
                p(a, -94.97, -0.41),
                p(a, -94.97, -0.018),
                p(b, -94.97, -0.018),
            )
        for dz, m, r in [
            (-0.437, LIGHT, 0.054),
            (-0.066, AL, 0.067),
            (0.115, AL, 0.049),
            (0.982, LIGHT, 0.041),
        ]:
            W.r(m, p(0, -94.947, dz), p(1, -94.947, dz), r, 6)
        for i in range(9):
            W.r(PEARL, p((i + 0.12) / 9, -94.91, -0.362), p((i + 0.83) / 9, -94.91, -0.362), 0.022, 4)
            W.r(AL, p(i / 9, -94.922, 0.063), p(i / 9, -94.922, 1.044), 0.044, 5)
            W.r(AL, p(i / 9, -94.932, 0.064), p((i + 0.5) / 9, -94.932, 1.046), 0.026, 4)
            W.r(AL, p((i + 0.5) / 9, -94.932, 1.046), p((i + 1) / 9, -94.932, 0.064), 0.026, 4)
    # Bright rear fins contrast with the dark glass and expose true parallax.
    rear = Frame(-69, -106.59, 0, pi)
    for j in range(3):
        _screen(rear, 0.22, 28.81, 0.12 + j * 30 / 7, 4.04 + j * 30 / 7, 12, 2, -0.055, BLUE, AL)
        rear.b(AL, 14.5, -0.14, 4.17 + j * 30 / 7, 29, 0.52, 0.19)
    # Floor visible between exterior wall and gallery even with i0 culled.
    _slab("Terrazzo", -98, -69, -106.61, -93.50, -0.21, -0.009)
    # Exposed foundation; collision follows the north wall instead of a
    # floating lower slab over the now graded pavement.
    _slab("Granite", -98, -69, -93.71, -93.39, -4.2, -0.02, True)

    def point(t, s, dy=0):
        return (-98 + 29 * t, -93.365 + dy, -1.98 + 1.50 * t + (14.34 + 0.37 * t) * s)

    for j in range(9):
        s = j / 8
        W.r(AL if j == 8 else TEAL, point(0, s), point(1, s), 0.081 if j == 8 else 0.029, 5)
        if not j % 2:
            W.r(AL, point(0, s, -0.76), point(1, s, -0.76), 0.04, 5)
    for i in range(16):
        t = i / 15
        W.r(TEAL, point(t, 0), point(t, 1), 0.043, 5)
        if i % 3 == 0:
            W.r(AL, point(t, 0, -0.76), point(t, 1, -0.76), 0.068, 6)
            for j in range(9):
                W.r(AL, point(t, j / 8, -0.77), point(t, j / 8), 0.046, 5)
            if i != 15:
                for j in range(0, 8, 2):
                    end = t + 0.2
                    W.r(AL, point(t, j / 8, -0.78), point(end, (j + 2) / 8, -0.78), 0.023, 4)
                    W.r(AL, point(end, j / 8, -0.78), point(t, (j + 2) / 8, -0.78), 0.023, 4)
        for j in range(1, 8):
            W.r(AL, point(t, j / 8, -0.074), point(t, j / 8, 0.066), 0.09, 6)
    # Three-piece glass plinth, entry from the north is in the east wing.
    for i in range(3):
        _screen(
            Frame(-69 - 29 * i / 3, -93.55, 0, pi), 0, 29 / 3, -0.075, 1.81, 7, 1, -0.172, GLASS, AL, True
        )


def _east_lerner():
    # Northwest corner of the lower, pale campus wing. Both the recessed
    # side entrance and the north doors are visible in the CUFO photograph.
    n = Frame(-54.38, -93.59, 0, pi)
    e = Frame(-54.38, -139.45, 0, pi / 2)
    h = 45.86
    # Stone screens and slotted windows on the Butler side.
    for f, w in [(e, h), (n, 14.67)]:
        _wall(f, STONE, 0, w, 10.83, 14.76)
        _ashlar(f, 0, w, 10.85, 14.76, 1, 5)
        for u in np.linspace(0, w, round(w / 1.5) + 1):
            for z in [11.32, 14.27]:
                f.panel(ASH, u, -0.166, z, 0.012, 0.89)
        f.b(LIGHT, w / 2, -0.186, 14.83, w + 0.3, 0.33, 0.153)
        f.b("Band", w / 2, -0.23, 10.83, w + 0.34, 0.37, 0.154)
    for i in range(17):
        _win(e, 2.22 + i * 2.63, 12.86, 0.83, 1.93, i + 1, BRONZE)
    for i in range(3):
        _win(n, 1.26 + i * 2.36, 12.86, 0.85, 1.93, 3 - i, BRONZE)
    _wall(e, "Brick", 0, 34.18, 2.98, 10.83)
    _wall(e, "Granite", 0, 45.86, -5.56, -0.407)
    _wall(e, STONE, 0, 40.61, -0.407, 2.98)
    e.b("Band", 19.92, -0.19, -0.33, 39.84, 0.16, 0.36)
    e.b(LIGHT, 22.93, -0.18, 2.97, 45.86, 0.46, 0.21)
    for i in range(12):
        u = 2.08 + i * 2.81
        _win(e, u, 1.22, 0.95, 2.39, i + 5, PATINA)
        for j in range(2):
            _win(e, u, 4.98 + 3.84 * j, 0.91, 2.37, i + 3 * j, DARK)
            for s in [-1, 1]:
                e.panel("BrickBrown", u + s * 0.565, -0.194, 4.98 + 3.84 * j, 0.089, 2.54)
    for i in range(2):
        _win(e, 35.78 + 2.35 * i, 1.20, 0.95, 2.43, i + 6, PATINA)
    # The central bay reads as an exposed curved glass cylinder behind a
    # two-storey opening. Real cylindrical segments and railings, no decal.
    _screen(e, 34.18, 45.81, 3.17, 10.77, 10, 6, -0.015, GLASS, AL, True)
    _screen(n, 0.56, 7.25, 3.18, 10.78, 6, 6, -0.186, GLASS, AL, True)
    for u in [35.16, 45.15]:
        e.cylinder(STONE if u < 40 else BRICK, u, -0.27, 3.16, 0.39, 0.39, 7.69, 20)
        for z in [3.16, 10.76]:
            e.cylinder("Shade", u, -0.27, z, 0.408, 0.408, 0.092, 20)
    u0 = 38.55
    for j in range(12):

        def edge(i, z):
            t = (-0.5 + i / 12) * pi
            return (u0 + 1.48 * sin(t), 0.012 - 0.97 * cos(t), z)

        a, b, c, d = edge(j, 3.13), edge(j + 1, 3.13), edge(j + 1, 10.78), edge(j, 10.78)
        e.q((BLUE, GLASS, BLUE, SKIN)[j % 4], a, b, c, d)
        if not j % 2:
            e.r(AL, a, d, 0.044, 6)
        for z in np.linspace(3.13, 10.78, 7):
            e.r(AL, edge(j, z), edge(j + 1, z), 0.046, 5)
    e.b(STONE, 39.85, -0.54, 3.055, 11.99, 1.25, 0.48)
    for z in np.linspace(3.39, 4.24, 6):
        e.r(AL, (34.3, -1.13, z), (45.47, -1.13, z), 0.018 if z < 4.2 else 0.043, 5)
    for u in np.linspace(34.3, 45.47, 10):
        e.b("Steel", u, -1.13, 3.74, 0.052, 0.066, 1.05)
    # East doorway is recessed behind a broad stone lintel. The working
    # interior aperture and registered closure keep the existing position.
    _wall(e, STONE, 43.81, 45.86, -0.42, 3.18)
    _wall(e, STONE, 40.61, 43.81, -0.41, 0.0)
    e.b(STONE, 42.25, -0.65, 3.19, 7.83, 1.38, 0.59)
    _text(e, "ALFRED LERNER HALL", 42.25, -1.365, 3.19, 5.22, 0.274, DARK)
    for u in [40.45, 45.43]:
        e.b(STONE, u, -0.613, 1.31, 0.46, 1.43, 3.3, True)
        e.b("Granite", u, -0.61, -0.212, 0.50, 1.47, 0.45)
    for k in range(3):
        d = 0.72 + 0.32 * k
        e.b("CutStone", 42.83, -d * 0.5, -0.266 - 0.066 * k, 4.31, d, 0.53 - 0.132 * k, True)
    # North portal centred on OSM 8375719536. Its glazed leaves are closed.
    _wall(n, STONE, 7.25, 14.67, -4, 10.83)
    _ashlar(n, 7.25, 14.67, -0.42, 10.82, 5, 14)
    _wall(n, "Granite", 0, 7.25, -4, -0.408)
    _wall(n, STONE, 0, 0.6, -0.42, 3.22)
    _wall(n, STONE, 6.7, 7.25, -0.42, 3.22)
    _screen(n, 0.61, 6.71, -0.395, 2.91, 6, 1, -0.186, GLASS, AL, True)
    n.b(AL, 3.66, -0.263, 2.11, 6.12, 0.14, 0.091)
    n.b(AL, 3.66, -0.263, -0.295, 6.12, 0.14, 0.153)
    n.b(STONE, 3.57, -0.212, 3.09, 7.42, 0.48, 0.57)
    _text(n, "ALFRED LERNER HALL", 3.6, -0.467, 3.09, 5.14, 0.266, DARK)
    for u in [1.63, 3.66, 5.69]:
        for s in [-1, 1]:
            x = u + 0.116 * s
            n.b(AL, x, -0.34, 0.76, 0.032, 0.045, 0.71)
            for z in [0.43, 1.09]:
                n.b(AL, x, -0.293, z, 0.034, 0.126, 0.034)
    n.b("Granite", 3.67, -0.28, -0.437, 6.18, 0.56, 0.106, True)
    # Large translucent glass-block panel beside the entry.
    _screen(n, 10.45, 14.03, -0.31, 14.52, 15, 58, -0.184, "Lerner_Block", AL)
    for z in [3.10, 6.89, 10.71]:
        n.b(LIGHT, 12.23, -0.264, z, 3.61, 0.08, 0.165)
    _wall(Frame(-118.07, -139.45, 0), BRICK, 0, 63.67, -4.14, 8.61)


def _carman_range(f, w, cols, first=1):
    # Narrow, continuous projecting brick mullions. Broad metal ribbon
    # windows and pale vertical spandrel insets between them.
    z0 = Z0 + first * HEIGHT
    _wall(f, "BrickBrown", 0, w, z0, 40.65)
    f.b("Band", w / 2, -0.181, 40.28, w + 0.14, 0.33, 0.232)
    f.b("Ivory", w / 2, -0.216, 40.58, w + 0.38, 0.72, 0.183)
    pitch = w / cols
    width = pitch - 0.64
    for i in range(cols):
        u = (i + 0.5) * pitch
        if first >= 4 and i == 0:
            f.b(BRICK, 0.16, -0.238, (z0 + 40.26) / 2, 0.32, 0.16, 40.26 - z0)
        for s in [-1, 1]:
            f.b(AL, u + s * (width / 2 + 0.045), -0.216, (z0 + 40.26) / 2, 0.068, 0.09, 40.26 - z0)
        for j in range(first, 13):
            a = Z0 + HEIGHT * j
            m = (i * 19 + j * 24) % 13
            _win(f, u, a + 1.897, width, 1.53, m, AL, True)
            # Alternating transoms reveal the cream blinds seen in long view.
            f.panel("Brick" if j != first else SHADE, u, -0.168, a + 0.565, width, 1.023)
            f.panel(AL, u, -0.179, a + 1.025, width, 0.119)
            if m in [0, 1, 3, 5, 8, 10]:
                f.panel(AL, u, -0.212, a + 2.56, width, 0.12 if m > 3 else 0.22)
            if j == first and first < 3:
                _louvre(f, u - width * 0.46, u + width * 0.46, a + 0.18, a + 0.58, 5)
        if i > 0:
            f.b("Brick", u - pitch * 0.5, -0.256, (z0 + 40.4) / 2, 0.492, 0.253, 40.4 - z0)
    if first == 1:
        _wall(f, "Brick", 0, w, -4, z0)
        f.b("Granite", w / 2, -0.193, -2.67, w, 0.16, 1.02)
        for j in range(cols):
            u = (j + 0.5) * pitch
            _win(f, u, 0.56, width, 1.8, j + 5, AL, True)


def _carman_base():
    for west in [True, False]:
        f = Frame(-118.13, -139.45, 0, -pi / 2) if west else Frame(-118.13, -158.67, 0)
        w = 19.22 if west else 17.42
        _wall(f, "Granite", 0, w, -4.13, 5.44)
        _wall(f, STONE, 0, w, 5.44, 17.71)
        _ashlar(f, 0, w, -2.81, 5.44, 9, 8)
        _ashlar(f, 0, w, 5.44, 17.71, 9, 11)
        f.b("Band", w / 2, -0.213, 5.51, w + 0.23, 0.27, 0.28)
        f.b("Ivory", w / 2, -0.202, 17.66, w + 0.29, 0.28, 0.204)
        for i in range(5):
            u = w * (0.5 + i) / 5
            for j in range(4):
                if west and i in [1, 2, 3] and j < 3:
                    continue
                if not west and j == 0 and i > 1:
                    continue
                _win(f, u, 3.17 + 3.98 * j, 1.035, 1.97, i + 4 * j, PATINA)
        if west:
            _screen(f, 7.16, 12.3, -0.13, 11.79, 21, 48, -0.192, "Lerner_Block", AL)
            _screen(f, 12.83, 17.65, -2.73, 0.23, 5, 1, -0.183, GLASS, AL)
        else:
            for u in [2.39, 10.25, 15.06]:
                _screen(f, u - 1.72, u + 1.72, -2.66, 0.25, 3, 1, -0.175, GLASS, AL)
    _slab("Roof", -118.13, -116.15, -158.67, -139.45, 17.51, 17.71, True)
    _slab("Roof", -116.15, -100.71, -158.67, -156.875, 17.51, 17.71, True)
    _slab("Granite", -100.83, -100.63, -158.67, -156.75, -4.2, 5.48, True)
    _slab(STONE, -100.83, -100.63, -158.67, -156.75, 5.48, 17.71, True)
    f = Frame(-116.15, -139.45, 0, -pi / 2)
    _wall(f, "BrickBrown", 0, 17.425, 17.66, 40.65)
    f.b("Ivory", 8.72, -0.192, 40.56, 17.86, 0.59, 0.22)
    u = 9.57
    for i in range(6, 13):
        a = Z0 + HEIGHT * i
        _win(f, u, a + 1.68, 2.61, 1.97, i + 3, AL, True)
        f.panel(SHADE, u, -0.168, a + 0.312, 2.67, 0.573)
        f.panel(SHADE, u, -0.168, a + 2.953, 2.67, 0.467)
    for s in [-1, 1]:
        f.b(AL, u + s * 1.365, -0.236, 29.08, 0.137, 0.175, 22.47)


def _carman_east():
    f = Frame(-55.142, -149.206, Z0, pi / 2)
    _wall(f, STONE, -7.67, -1.54, -2.1, 3.43)
    _wall(f, STONE, 1.54, 7.69, -2.1, 3.43)
    _wall(f, STONE, -1.54, 1.54, -2.1, 0)
    _wall(f, STONE, -1.54, 1.54, 3.06, 3.43)
    _ashlar(f, -7.67, -1.54, 0, 3.43, 4, 3)
    _ashlar(f, 1.54, 7.69, 0, 3.43, 4, 3)
    _text(f, "CARMAN", -2.127, -0.195, 1.667, 1.018, 0.137, BRONZE)
    _screen(f, 1.91, 5.37, 0.203, 3.044, 4, 1, -0.19, GLASS, AL)
    for u in [-1.49, -0.514, 0.514, 1.49]:
        f.b(AL, u, -0.19, 1.544, 0.074, 0.092, 3.09)
    for z in [0.078, 2.21, 3.054]:
        f.b(AL, 0, -0.19, z, 3.04, 0.10, 0.081)
    _slab("CutStone", -55.17, -52.34, -152.71, -143.35, Z0 - 0.21, Z0, True)
    # Suspended plate and short square limestone piers.
    for u in [-3.17, 2.05, 5.53]:
        f.b(STONE, u, -2.288, 1.671, 0.585, 0.59, 3.341, True)
        for z in [0.175, 1.38, 2.52]:
            f.b("Band", u, -2.288, z, 0.59, 0.6, 0.026)
    f.b("Ivory", 1.14, -1.43, 3.42, 9.94, 3.02, 0.258, True)
    f.b(AL, 1.14, -1.46, 3.552, 10.02, 3.06, 0.082)
    for u in np.linspace(-3.5, 5.8, 12):
        f.b("Band", u, -1.46, 3.281, 0.016, 2.91, 0.027)
    for u in [-2.2, 0.4, 3.4, 5.13]:
        f.b(PEARL, u, -1.57, 3.271, 0.424, 0.424, 0.037)
    for i in range(6):
        f.b("Oak", 3.59, -0.916 + 0.085 * i, 0.45, 1.89, 0.068, 0.075)
        f.b("Oak", 3.59, -0.464, 0.591 + i * 0.085, 1.89, 0.063, 0.064)
    for u in [2.73, 4.44]:
        for d in [-0.91, -0.483]:
            f.b("Oak", u, d, 0.342, 0.089, 0.08, 0.68)
        f.b("Oak", u, -0.686, 0.69, 0.091, 0.6, 0.072)
        f.b("Oak", u, -0.466, 0.69, 0.085, 0.081, 0.801)
    f.b("Oak", 3.59, -0.72, 0.387, 1.803, 0.453, 0.122, True)
    f.b("Oak", 3.59, -0.471, 0.74, 1.82, 0.066, 0.66, True)
    # Brick end elevation with two pale service shafts above the canopy.
    g = Frame(-55.142, -149.206, 0, pi / 2)
    _wall(g, "Brick", -7.67, 7.69, Z0 + 3.43, 40.65)
    for u in [-1.25, 2.46]:
        for i in range(1, 13):
            a = Z0 + HEIGHT * i
            _win(g, u, a + 1.898, 2.021, 1.506, i + int(u), AL, True)
            g.panel("Ivory", u, -0.168, a + 0.689, 2.10, 0.755)
            _louvre(g, u - 0.99, u + 0.99, a + 0.315, a + 0.507, 4)
        for s in [-1, 1]:
            g.b("Ivory", u + s * 1.076, -0.206, 21.28, 0.14, 0.092, 38.26)
    g.b("Band", 0, -0.207, 40.55, 15.76, 0.47, 0.218)


def _carman_roof():
    for a, b, c, d in [(-116.15, -60.61, -156.875, -139.45), (-60.61, -55.142, -156.875, -141.508)]:
        _slab("Roof", a, b, c, d, 40.44, 40.65, True)
    # Rooftop machinery is offset to the north. The opposite side of the
    # court sees the short service penthouse above an uninterrupted parapet.
    for a, b, c, d, z in [
        (-100.51, -95.18, -152.31, -142.52, 45.76),
        (-95.18, -92.21, -151.91, -142.94, 44.45),
        (-77.3, -62.14, -152.24, -148.59, 44.44),
        (-75.2, -62.14, -148.59, -141.89, 47.23),
        (-62.14, -55.25, -154.58, -141.89, 47.23),
        (-77.3, -75.2, -148.59, -142.1, 44.41),
    ]:
        _slab("BrickBrown", a, b, c, d, 40.64, z - 0.22, True)
        _slab("Band", a - 0.089, b + 0.089, c - 0.089, d + 0.089, z - 0.22, z - 0.073)
        _slab("Roof", a, b, c, d, z - 0.073, z)
        f = Frame(a, c, 0)
        if b - a > 3.8:
            _louvre(f, 0.45, b - a - 0.45, 41.32, z - 0.48, 24, -0.011)
    # Raised utility runs along the two sides of the mechanical well.
    for a, b, c, d in [
        (-96, -62.14, -153.10, -152.32),
        (-96, -75.2, -143.01, -142.32),
        (-86.49, -85.55, -152.32, -143.01),
        (-78.0, -77.3, -152.32, -143.01),
    ]:
        _slab("Shade", a, b, c, d, 40.62, 45.59, True)
        _slab("Roof", a, b, c, d, 45.59, 45.77)
    for x in [-99.88, -57.39]:
        W.cylinder("Steel", x, -144.48, 40.57, 0.83, 0.83, 8.19, 14)
        W.cylinder("Ink", x, -144.48, 48.76, 0.736, 0.736, 0.033, 14)
    for x in [-88.91, -83.38]:
        _slab("Grey", x - 1.17, x + 1.17, -148.63, -144.58, 40.65, 42.63)
        for y in [-145.6, -147.5]:
            W.cylinder(AL, x, y, 42.63, 0.821, 0.821, 0.24, 16)
            W.cylinder(PATINA, x, y, 42.87, 0.706, 0.706, 0.08, 16)
            for a in np.linspace(0, pi, 6, endpoint=False):
                W.b(AL, x, y, 42.959, 1.418, 0.029, 0.033, False, a)
    for x in [-90, -81.36]:
        W.r(AL, (x, -152.04, 41.05), (x, -142.6, 41.05), 0.237, 8)
    for y in [-152.04, -142.6]:
        W.r(AL, (-96, y, 41.05), (-75.4, y, 41.05), 0.23, 8)


def _carman():
    _carman_range(Frame(-100.71, -156.875, 0), 45.568, 15)
    _carman_range(Frame(-116.15, -156.875, 0), 15.44, 5, 6)
    _carman_range(Frame(-60.61, -139.45, 0, pi), 55.54, 18)
    _carman_range(Frame(-55.142, -141.508, 0, pi), 5.468, 2)
    _wall(Frame(-60.61, -141.508, 0, pi / 2), "BrickBrown", 0, 2.058, -4, 40.66)
    _wall(Frame(-116.15, -139.45, 0, pi), STONE, 0, 1.98, -4, 17.71)
    _carman_base()
    _carman_east()
    _carman_roof()


def _carman_z(z):
    return round(Z0 + z * ((40.65 - Z0) / 43.5 if z > 0 else 1.0), 3)


def _survey(scene):
    buildings = {b["name"]: b for b in scene["buildings"]}
    l, c = buildings[LERNER], buildings[CARMAN]
    for idx in range(7, 10):
        l["level_polygons"][idx] = [[x, max(-134.93, y)] for x, y in l["level_polygons"][idx]]
    c["ground"] = c["door"][2] = Z0
    c["z"] = [_carman_z(z) for z in c["z"]]
    c["level_polygons"] = [c["polygon"] for i in range(7)] + [
        [
            [-60.61, -139.45],
            [-116.15, -139.45],
            [-116.15, -156.875],
            [-55.142, -156.875],
            [-55.142, -141.508],
            [-60.61, -141.508],
        ]
        for i in range(7)
    ]
    x0, x1, x2, x3 = l["level_polygons"][6]
    l["level_polygons"][6] = [
        x0,
        x1,
        x2,
        x3,
        [-98, -139.42],
        [-98, -135],
        [-69.05, -135],
        [-69.05, -139.47],
    ]
    for spawn in scene["spawns"]:
        if spawn["building"] == CARMAN:
            spawn["z"] = _carman_z(spawn["z"])
    kept = []
    for m in scene["meshes"]:
        owner, _, part = m["name"].partition(" • ")
        if owner not in [LERNER, CARMAN]:
            kept.append(m)
            continue
        if part == "Hub ramps":
            # Keep original load-bearing ramps, guardrails and landings.
            if m["material"] == "Lerner_Spandrel" or m["collision"] and m["material"] == AL:
                continue
            kept.append(m)
            continue
        if not part.startswith("Level "):
            continue
        level = part.split()[-1]
        a = np.array(m["vertices"], float).reshape(-1, 3)
        x, y, z = a.T
        if owner == CARMAN:
            z[:] = Z0 + np.where(z > 0, z * (40.65 - Z0) / 43.5, z)
            if level.isdecimal() and int(level) >= 7:
                # Above the stone podium the tower pulls back on two sides.
                x[:] += np.maximum(-110 - x, 0) * (1.98 / 8.13)
                y[:] += np.maximum(-152 - y, 0) * (1.78 / 6.66) * np.clip((-100.56 - x) / 0.14, 0, 1)
        elif level in ("6", "7", "8"):
            if part == "Level 6" and m["material"] == "Floor":
                x[:] = np.minimum(x, -98)
            y[:] += np.maximum(-110 - y, 0) * (4.505 / 29.435)
            if level == "8":
                # Compress the edge of high partitions under the mansard.
                inside = np.minimum(
                    np.minimum(x + 116.02, -95.4 - y) / 4.95, np.minimum(-99.86 - x, y + 134.77)
                )
                head = 27.06 + np.clip(inside, 0, 1) * 4.32
                z[:] = np.minimum(z, head)
        elif level == "5":
            if m["material"] == "Floor":
                y[:] = np.maximum(y, -135)
            # Interior gallery fits beneath the lower roof at its east end.
            cap = np.where(
                (x > -59.65) | ((x > -69.1) & (y > -104.1)) | (y < -129.98),
                14.43,
                np.where((x > -98) & (y > -110), 16.60 - 0.063 * (x + 98), 17.14),
            )
            z[:] = np.where(z > 12.857, 12.857 + (z - 12.857) * (cap - 12.857) / 4.283, z)
        else:
            kept.append(m)
            continue
        m["vertices"] = a.round(3).ravel().tolist()
        kept.append(m)
    scene["meshes"] = kept


def refine(scene):
    _survey(scene)
    scene["materials"].update(
        {"Lerner_Seam": [73, 119, 108], "Lerner_Block": [105, 131, 128], "Lerner_Gallery": [125, 182, 182]}
    )
    with _capture() as detail:
        # Keep closed perimeter walls below the exposed granite skirt.
        # These overlap only underground, on the inside of the foundation.
        for building in scene["buildings"]:
            if building["name"] not in (CARMAN, LERNER):
                continue
            geom.group(building["name"] + " • Foundations")
            path = building["polygon"]
            top = -3.12
            bottom = building["z"][0] - 0.19
            for (x, y), (xx, yy) in pairwise(path + path[:1]):
                f = Frame(x, y, 0, atan2(yy - y, xx - x))
                width = hypot(xx - x, yy - y)
                f.b("Granite", width / 2, 0.061, (bottom + top) / 2, width + 0.12, 0.30, top - bottom, True)
        geom.group(LERNER + " • Broadway and campus wings")
        _offices()
        _east_lerner()
        geom.group(LERNER + " • Cable wall")
        _atrium()
        geom.group(LERNER + " • Roof")
        _lerner_roofs()
        geom.group(CARMAN + " • Residence")
        _carman()
    scene["meshes"].extend(detail.values())
