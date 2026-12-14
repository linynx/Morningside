"""Lerner Hall, campus entrance and circulation hub.

Orientation follows Columbia's floor plans and the two opposed ramp stacks
described in The Arup Journal 2/2000, pp. 24–25. The game has continuous
storey datums, so the Broadway-side half levels are modelled as landings.
The open panels in the steel grid stand for the transparent vision panes.
"""

import itertools
from math import pi

from geom import box, group, mat, quad, rod
from landmarks import (
    ASH,
    BLUE,
    BRICK,
    DARK,
    GLASS,
    LIGHT,
    PEARL,
    STONE,
    WOOD,
    Frame,
    _text,
    _window,
)

TEAL = mat("Lerner_Steel", "#33616A")
SPANDREL = mat("Lerner_Spandrel", "#498082")
GLAZING = mat("Lerner_Glazing", "#8FC2C7")
ALUMINUM = mat("Lerner_Aluminium", "#AEBCBC")


def _flight(y, west, east, north):
    """A continuous, collidable ramp with clear, level entrances at both ends."""
    x0, x1 = -95.7, -69.0
    l, r = y - 1.51, y + 1.51

    def point(t, yy, dz=0):
        return (x0 + (x1 - x0) * t, yy, west + (east - west) * t + dz)

    def ribbon(m, yy, lo, hi, solid=False):
        quad(
            m,
            point(0, yy, lo),
            point(1, yy, lo),
            point(1, yy, hi),
            point(0, yy, hi),
            solid,
        )
        quad(
            m,
            point(1, yy + 0.012, lo),
            point(0, yy + 0.012, lo),
            point(0, yy + 0.012, hi),
            point(1, yy + 0.012, hi),
        )

    quad(
        GLAZING if north else STONE,
        point(0, l),
        point(1, l),
        point(1, r),
        point(0, r),
        True,
    )
    quad(
        ALUMINUM if north else ASH,
        point(0, r, -0.21),
        point(1, r, -0.21),
        point(1, l, -0.21),
        point(0, l, -0.21),
    )
    for yy in (l, r):
        ribbon(TEAL if north else ASH, yy, -0.23, 0.095)
        ribbon(ALUMINUM, yy, 0.18, 0.30)
        rod(DARK, point(0, yy, 1.09), point(1, yy, 1.09), 0.053, 6, True)
        rod(ALUMINUM, point(0, yy, 0.63), point(1, yy, 0.63), 0.028, 6)
        for i in range(19):
            rod(TEAL, point(i / 18, yy, 0.02), point(i / 18, yy, 1.10), 0.032, 5)
    if north:
        for j in range(9):
            a, b, c = j / 9, (j + 0.5) / 9, (j + 1) / 9
            for yy in (l, r):
                rod(TEAL, point(a, yy, -0.16), point(b, y, -0.62), 0.081, 5)
                rod(TEAL, point(b, y, -0.62), point(c, yy, -0.16), 0.081, 5)
            rod(ALUMINUM, point(b, l, 0.004), point(b, r, 0.004), 0.02, 4)


def _hub(ls):
    # North is the glass face. Each full circuit gains one storey.
    for i, (a, b) in enumerate(itertools.pairwise(ls)):
        mid = (a + b) * 0.5
        _flight(-104.58, mid, a, False)
        _flight(-96.54, mid, b, True)
        box("Terrazzo", -97.35, -100.56, mid - 0.12, 3.30, 11.18, 0.24, collision=True)
        for x in (-98.94, -95.78):
            length = 10.89 if x < -96 else 4.94
            box(TEAL, x, -100.56, mid + 0.54, 0.08, length, 1.08, collision=True)
            box(ALUMINUM, x, -100.56, mid + 1.09, 0.12, length, 0.094)
        for yy in (-95.02, -106.09):
            box(TEAL, -97.35, yy, mid + 0.52, 3.30, 0.081, 1.04, collision=True)
        # Bronze storey plaques at the eastern landing.
        box(DARK, -68.76, -100.49, a + 1.16, 0.15, 2.48, 2.32, collision=True)
        g = Frame(-68.67, -100.49, a, pi / 2)
        _text(g, "LEVEL " + str(i + 2), 0, -0.036, 1.42, 1.91, 0.28, LIGHT)
        _text(g, "LERNER", 0, -0.036, 0.76, 1.12, 0.14, GLAZING)
        # Gallery rails along the cut edges, leaving the ramp landings open.
        if i:
            box(TEAL, -84, -106.43, a + 0.61, 30, 0.085, 1.22, collision=True)
            box(ALUMINUM, -84, -106.43, a + 1.24, 30, 0.14, 0.098)

        # Narrow turquoise spandrels follow the inclination of the glass ramps.
        def panel(t, dz, mid=mid, b=b):
            return -99 + 30 * t, -93.46, mid + (b - mid) * t + dz

        for j in range(15):
            p, q = j / 15, (j + 1) / 15
            quad(
                SPANDREL if (j + i) % 3 else TEAL,
                panel(q, -0.74),
                panel(p, -0.74),
                panel(p, -0.14),
                panel(q, -0.14),
            )
        for z in (-0.77, -0.12, 0.91, 1.63):
            rod(ALUMINUM, panel(0, z), panel(1, z), 0.048, 5, True)
    # Sky lounge link across the top of the atrium.
    top = ls[-1]
    box("Terrazzo", -84, -104.31, top - 0.115, 30, 4.19, 0.23, collision=True)
    box(TEAL, -84, -102.22, top + 0.57, 30, 0.09, 1.14, collision=True)
    box(ALUMINUM, -84, -102.22, top + 1.18, 30, 0.14, 0.12)
    box(TEAL, -69.01, -100.14, top + 0.53, 0.12, 4.3, 1.07, collision=True)
    for i in range(1, len(ls)):
        box(TEAL, -99.02, -100.00, ls[i] + 0.55, 0.12, 12.7, 1.10, collision=True)
    box("Terrazzo", -91.36, -100.35, top - 0.12, 4.75, 3.8, 0.24, collision=True)
    for s in (-1, 1):
        box(
            TEAL,
            -91.36 + s * 2.33,
            -100.35,
            top + 0.52,
            0.089,
            3.71,
            1.04,
            collision=True,
        )
        box(
            WOOD,
            -91.36 + s * 1.56,
            -100.23,
            top + 0.26,
            0.66,
            2.21,
            0.52,
            collision=True,
        )
    box(TEAL, -91.36, -98.49, top + 0.52, 4.75, 0.084, 1.04, collision=True)


def _facade(zs):
    cap = zs[-1]
    # Glass-to-steel fixings and floor edge along the full north span.
    for j in range(16):
        u = -99 + 2 * j
        box(TEAL, u, -93.59, cap / 2, 0.085, 0.127, cap, collision=True)
        if j % 2:
            box(ALUMINUM, u, -98.10, (cap + 2.26) / 2, 0.059, 0.059, cap - 2.26)
        for i in range(1, 4):
            z = zs[i] - (zs[i] - zs[i - 1]) * 0.5 * (1 - j / 15)
            box(GLAZING, u, -93.397, z - 0.38, 0.199, 0.089, 0.199)
            rod(TEAL, (u, -93.59, z - 0.44), (u, -95.06, z - 0.17), 0.055, 6)
    for j in range(10):
        u = -99 + j * 3
        z1 = cap - 0.3 if j % 2 else cap - 3.32
        z2 = cap - 3.32 if j % 2 else cap - 0.3
        rod(TEAL, (u, -93.88, z1), (u + 3, -93.88, z2), 0.115, 7)
        rod(ALUMINUM, (u, -93.49, 0), (u + 3, -93.49, 1.44), 0.056, 6)
    for z in (0.13, 1.11, cap - 0.21, cap - 3.38):
        box(TEAL, -84, -93.51, z, 30, 0.22, 0.16, collision=True)
    box(SPANDREL, -84, -93.50, cap - 0.44, 30, 0.23, 0.68)
    # North-facing masonry shoulders.
    for cx, width, count in ((-108.53, 19.06, 5), (-61.69, 14.62, 4)):
        g = Frame(cx, -93.56, 0, pi)
        g.b(BRICK, 0, 0, cap / 2, width, 0.34, cap, True)
        for j, (a, b) in enumerate(itertools.pairwise(zs)):
            if not j:
                g.b(ASH, 0, -0.18, (a + b) * 0.5, width, 0.14, b - a)
            g.b(STONE, 0, -0.21, b - 0.19, width, 0.31, 0.31)
            for k in range(count):
                u = (k - (count - 1) * 0.5) * (width - 0.62) / count
                _window(
                    g,
                    u,
                    -0.32,
                    (a + b) * 0.5,
                    2.26,
                    2.64,
                    3,
                    2,
                    BLUE if (j + k) % 3 else GLASS,
                )
        g.b(LIGHT, 0, -0.21, cap + 0.06, width + 0.51, 0.94, 0.29)


def _campus_entry(zs):
    cap = zs[-1]
    g = Frame(-54.38, -97.2, 0, pi / 2)
    # Brick East Wing and its glazed corner entrance beneath a steel canopy.
    g.b(BRICK, -22.98, 0, cap * 0.5, 38.53, 0.34, cap, True)
    g.b(ASH, -22.98, -0.18, 2.04, 38.53, 0.14, 4.08)
    for i, (a, b) in enumerate(itertools.pairwise(zs)):
        g.b(STONE, -22.98, -0.24, b - 0.18, 38.53, 0.31, 0.34)
        for j in range(11):
            _window(
                g,
                -40.48 + j * 3.50,
                -0.32,
                (a + b) * 0.5,
                2.17,
                2.56,
                3,
                2,
                BLUE if (j + i) % 3 else GLASS,
            )
    g.b(TEAL, 0, 0, (cap + 3.35) / 2, 7.36, 0.32, cap - 3.35, True)
    for s in (-1, 1):
        g.b(GLASS, s * 2.61, 0, 1.71, 2.04, 0.31, 3.42, True)
        g.b(ALUMINUM, s * 1.59, -0.22, 1.67, 0.12, 0.26, 3.34)
        g.b(TEAL, s * 3.22, -2.64, 1.92, 0.21, 0.21, 3.84, True)
        g.r(ALUMINUM, (s * 3.22, -2.65, 3.44), (s * 3.22, -0.22, 5.76), 0.059, 7)
    for j in range(1, len(zs) - 1):
        for k in range(3):
            _window(
                g,
                (k - 1) * 2.39,
                -0.19,
                (zs[j] + zs[j + 1]) / 2,
                1.94,
                3.41,
                1,
                2,
                BLUE,
            )
    g.b(TEAL, 0, -1.44, 3.67, 8.23, 3.53, 0.57)
    g.b(LIGHT, 0, -1.46, 3.99, 8.44, 3.73, 0.14)
    _text(g, "ALFRED J. LERNER HALL", 0, -3.231, 3.68, 6.69, 0.343, PEARL)
    g.b(STONE, -19.28, -0.19, cap + 0.07, 46.15, 0.91, 0.26)
    # Welcome desk on the side of the entrance passage. Keep the ramp approach clear.
    g.b(WOOD, -3.07, 8, 0.533, 1.48, 4.18, 1.066, True)
    g.b(ASH, -3.07, 8, 1.103, 1.64, 4.39, 0.085)
    g.b(DARK, -3.05, 7.38, 1.44, 0.53, 0.15, 0.43)
    g.b(BLUE, -3.05, 7.28, 1.44, 0.47, 0.024, 0.36)


def detail(b):
    """Needs the level 3–5 slab opening x[-99,-69], y[-106.4,-93]."""
    zs = [b["z"][b["levels"].index(str(i))] for i in (2, 3, 4, 5, 6)]
    group("Alfred J. Lerner Hall • Hub ramps")
    _hub(zs[:4])
    group("Alfred J. Lerner Hall • Glass wall")
    _facade(zs)
    group("Alfred J. Lerner Hall • Campus wing")
    _campus_entry(zs)
