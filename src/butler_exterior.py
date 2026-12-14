"""Reconstruct the Butler envelope in the campus frame, keeping the whole interior.

Primary elevation reference: references/landmarks/Butler3.jpg.
South Hall (Columbia University, 1935), p. 8 documents three stone seals,
the 32 ft Ionic order and the three friezes. The centre is the *north* wall.
The inner floor plates are deliberately retained, including the broad level
11 which exceeds the small upper penthouse in CityGML DOITT 913176.
See output/butler-exterior/README.md for sources, estimates and test procedure.
"""

from math import sin, cos, pi, tau
from random import Random
from geom import group, poly
from shapely.geometry import box as rectangle
from stonework import _capture, _weld
from landmarks import (
    Frame,
    _text,
    _ribbon,
    _ionic,
    _palmette,
    _arch,
    _lathe,
    _laurel,
    _ashlar,
    BRICK,
    BRONZE,
    STONE,
    SHADE,
    ASH,
    LIGHT,
    DARK,
    INK,
    GILT,
    GLASS,
    BLUE,
    PEARL,
    VERDIGRIS,
)

SCREEN = "Butler • Colonnade"
SHELL = "Butler Library • Facade"
NORTH = (
    "HOMER · HERODOTUS · SOPHOCLES · PLATO · ARISTOTLE · DEMOSTHENES · CICERO · VERGIL"
)
EAST = "CERVANTES · SHAKESPEARE · MILTON · VOLTAIRE · GOETHE"
WEST = "HORACE · TACITUS · ST · AUGUSTINE · ST · THOMAS · AQUINAS · DANTE"
ORDER = 32 * 0.3048
SEAT = 7.83
PITCH = 3.61


def _sash(f, x, y, z, w, h, glass, cols=1, rows=2, rim=STONE, depth=0.122):
    """Recess with splayed stone reveals and a returned bottom sill."""
    k = f.wall(x, y, z)
    a, b = w * 0.5, h * 0.5
    k.panel(DARK, 0, 0, 0, w + 0.031, h + 0.031)
    k.panel(glass, 0, -0.011, 0, w - 0.115, h - 0.125)
    for j in range(1, rows):
        v = h * (j / rows - 0.5)
        k.panel(BRONZE, 0, -0.033, v, w - 0.06, 0.063)
        k.panel(INK, 0, -0.036, v - 0.018, w - 0.06, 0.032)
    for j in range(1, cols):
        k.panel(DARK, w * (j / cols - 0.5), -0.039, 0, 0.062, h - 0.056)
    for s in (-1, 1):
        k.q(
            SHADE,
            (s * a, 0, -b),
            (s * a, 0, b),
            (s * (a + 0.044), -depth, b + 0.04),
            (s * (a + 0.044), -depth, -b - 0.04),
        )
        k.panel(rim, s * (a + 0.103), -depth, 0, 0.12, h + 0.27)
    k.q(
        ASH,
        (-a, 0, b),
        (a, 0, b),
        (a + 0.044, -depth, b + 0.04),
        (-a - 0.044, -depth, b + 0.04),
    )
    k.q(
        LIGHT,
        (-a, 0, -b),
        (a, 0, -b),
        (a + 0.044, -depth, -b - 0.04),
        (-a - 0.044, -depth, -b - 0.04),
    )
    k.b(rim, 0, -depth * 0.39, b + 0.096, w + 0.326, depth * 1.23, 0.116)
    k.b(rim, 0, -depth * 0.74, -b - 0.093, w + 0.362, depth * 1.28, 0.111)
    k.panel(SHADE, 0, -depth * 0.813, -b - 0.17, w + 0.298, 0.042)


def _lantern(k):
    """The dark six-sided lamps have a slender pendant and pronged finials."""
    k.b(DARK, 0, -0.09, 3.37, 0.133, 0.146, 3.55)
    k.b(DARK, 0, -0.4, 3.07, 0.133, 0.734, 0.086)
    k.b(DARK, 0, -0.4, 4.62, 0.114, 0.737, 0.079)
    _ribbon(
        k,
        [(-0.08, 2.16), (-0.14, 2.416), (-0.074, 2.656), (0, 2.73)],
        -0.165,
        0.038,
        DARK,
        BRONZE,
    )
    b = k.wall(0, -0.786, 0)
    _lathe(
        b,
        [
            (0, 1.737),
            (0.062, 1.817),
            (0.138, 2.14),
            (0.106, 2.272),
            (0.246, 2.457),
            (0.19, 2.573),
            (0.43, 2.85),
            (0.492, 2.915),
            (0.492, 3.033),
            (0.397, 3.12),
        ],
        [BRONZE, DARK, BRONZE, DARK, BRONZE, DARK, BRONZE, DARK, BRONZE],
        8,
    )
    _lathe(
        b,
        [
            (0.407, 4.405),
            (0.506, 4.503),
            (0.514, 4.594),
            (0.414, 4.637),
            (0.207, 4.899),
            (0.161, 5.076),
            (0.068, 5.301),
            (0.027, 5.786),
        ],
        [DARK, BRONZE, DARK, DARK, BRONZE, DARK, BRONZE],
        8,
    )
    b.cylinder(DARK, 0, 0, 5.752, 0.026, 0.005, 0.241, 8)
    for s in (-1, 1):
        k.r(DARK, (0, -0.786, 4.472), (s * 0.73, 0, 4.234), 0.018, 6)
        k.sphere(BRONZE, s * 0.73, -0.013, 4.234, 0.042)
    for n in range(8):
        a = n * tau / 8
        g = b.wall(0, 0, 0, a)
        g.b(DARK, 0, -0.38, 3.74, 0.327, 0.053, 1.49)
        g.panel(PEARL, 0, -0.418, 3.753, 0.145, 0.943)
        g.b(BRONZE, 0.147, -0.414, 3.765, 0.04, 0.066, 1.41)
        for h in (3.235, 4.265):
            g.b(BRONZE, 0, -0.411, h, 0.219, 0.063, 0.048)
        for i in range(-2, 3):
            g.b(BRONZE, 0.044 * i, -0.426, 3.174, 0.016, 0.021, 0.119)
        g.r(DARK, (0, -0.386, 4.54), (0, -0.414, 4.985), 0.034, 6)
        g.r(DARK, (0, -0.414, 4.985), (0, -0.486, 5.245), 0.027, 6)
        g.r(BRONZE, (0, -0.486, 5.245), (0, -0.612, 5.419), 0.014, 6)
        g.sphere(DARK, 0, -0.421, 4.726, 0.049, n=8)


def _rosette(f, x, z):
    g = f.wall(x, -2.858, z)
    for i in range(8):
        a = i * tau / 8

        def at(t, r, v):
            return (r * cos(t), v, r * sin(t))

        g.q(
            STONE,
            at(a - 0.386, 0.049, -0.019),
            at(a, 0.119, -0.006),
            at(a + 0.386, 0.049, -0.019),
            (0, -0.056, 0),
        )
        g.q(
            SHADE,
            at(a - 0.407, 0.045, 0.0),
            at(a - 0.407, 0.113, 0),
            at(a + 0.407, 0.113, 0.0),
            at(a + 0.407, 0.045, 0),
        )
    g.r(LIGHT, (0, -0.043, 0), (0, -0.075, 0), 0.033, 8)


def _portal(f):
    # Keep a wide central passage. The paired open doors are set back from the
    # wall and the complete transom remains overhead even in chase view.
    f.b(ASH, 0, -1.22, 3.669, 4.606, 2.49, 0.323)
    f.b(BRONZE, 0, -2.605, 3.358, 4.67, 0.24, 0.275)
    f.b(DARK, 0, -2.571, 4.265, 4.477, 0.31, 1.732)
    f.panel(INK, 0, -2.748, 4.239, 4.199, 1.411)
    for i in range(-9, 10):
        for j in range(7):
            x = i * 0.214 + 0.107 * (j % 2)
            z = 3.553 + j * 0.189
            for s in (-1, 1):
                f.stroke(
                    BRONZE, x + s * 0.106, z, x + s * 0.071, z + 0.128, -2.768, 0.014
                )
                f.stroke(BRONZE, x + s * 0.071, z + 0.128, x, z + 0.211, -2.768, 0.014)
    for h in (3.531, 4.964):
        f.b(BRONZE, 0, -2.823, h, 4.228, 0.099, 0.068)
    for word, z, w in (("BUTLER", 4.459, 1.464), ("LIBRARY", 4.042, 1.638)):
        f.b(DARK, 0, -2.807, z, w + 0.18, 0.046, 0.387)
        _text(f, word, 0, -2.844, z, w, 0.298, GILT, 10)
    for i in range(-3, 4):
        _rosette(f, i * 0.673, 5.379)
    for s in (-1, 1):
        # Deep bronze lining and mitred stone jambs.
        f.b(BRONZE, s * 2.20, -2.123, 2.495, 0.179, 1.132, 4.975)
        for u, y, w, m in [
            (2.29, -2.647, 0.089, DARK),
            (2.435, -2.673, 0.226, STONE),
            (2.59, -2.716, 0.085, LIGHT),
            (2.699, -2.627, 0.118, STONE),
        ]:
            f.b(m, s * u, y, 2.54, w, 0.281, 5.05)
        f.b(SHADE, s * 2.52, -2.68, 0.258, 0.468, 0.384, 0.493)
        f.b(LIGHT, s * 2.52, -2.709, 0.524, 0.507, 0.429, 0.071)
        for i in range(9):
            _rosette(f, s * 2.57, 0.226 + i * 0.582)
        for z, u in [(5.518, 2.682), (5.405, 2.787), (5.244, 2.808), (4.957, 2.722)]:
            f.b(STONE, s * u, -2.81, z, 0.181, 0.298, 0.199)
        for dx in (-0.066, 0.066):
            _ribbon(
                f,
                [
                    (s * 2.80 + dx, 5.721),
                    (s * 2.83 + dx, 5.434),
                    (s * 2.81 + dx, 5.133),
                    (s * 2.828 + dx, 4.89),
                    (s * 2.716 + dx, 4.816),
                ],
                -2.969,
                0.056,
                LIGHT,
                SHADE,
            )
        # The outer fixed sidelights are solid. Inner leaves stand open.
        f.b(DARK, s * 1.856, -2.522, 1.608, 0.632, 0.16, 3.194, True)
        f.panel(GLASS, s * 1.856, -2.621, 1.759, 0.51, 2.434)
        for x in (1.564, 2.139):
            f.b(BRONZE, x * s, -2.62, 1.613, 0.091, 0.13, 3.23)
        for h in (0.241, 0.482, 2.967, 3.128):
            f.b(BRONZE, s * 1.856, -2.649, h, 0.6, 0.094, 0.08)
        g = f.wall(s * 1.50, -1.739, 0, s * pi / 2)
        g.b(BRONZE, 0, 0, 1.608, 1.511, 0.102, 3.163, True)
        for side in (0, pi):
            d = g.wall(0, 0, 0, side)
            d.panel(GLASS, 0, -0.058, 1.751, 1.298, 2.474)
            for u in (-0.644, 0.644):
                d.b(DARK, u, -0.075, 1.75, 0.048, 0.065, 2.51)
            for z in (0.495, 1.119, 3.02):
                d.b(DARK, 0, -0.086, z, 1.319, 0.059, 0.076)
            d.b(BRONZE, 0, -0.064, 0.239, 1.303, 0.052, 0.304)
            u = 0.55 * s * (1 if side == 0 else -1)
            for z in (0.93, 1.52):
                d.r(GILT, (u, -0.067, z), (u, -0.174, z), 0.032, 8)
            d.r(GILT, (u, -0.175, 0.929), (u, -0.175, 1.518), 0.024, 10)
        f.b(BRONZE, s * 3.108, -2.526, 1.577, 0.433, 0.04, 0.254)
        f.panel(DARK, s * 3.108, -2.554, 1.577, 0.396, 0.218)
        for dx in (-0.171, 0.171):
            for dz in (-0.083, 0.083):
                f.r(
                    GILT,
                    (s * 3.108 + dx, -2.554, 1.577 + dz),
                    (s * 3.108 + dx, -2.564, 1.577 + dz),
                    0.01,
                    6,
                )
        _lantern(f.wall(4.347 * s, -2.545, 0))
        f.b(ASH, 4.56 * s, -2.912, 0.429, 3.293, 0.683, 0.127, True)
        for u in (3.267, 4.558, 5.869):
            f.b(SHADE, u * s, -2.912, 0.205, 0.193, 0.517, 0.383)
            f.b(LIGHT, u * s, -2.912, 0.309, 0.321, 0.591, 0.099)
    for height, width, depth, h, col in [
        (5.034, 5.427, 2.851, 0.189, STONE),
        (5.18, 5.61, 2.972, 0.104, LIGHT),
        (5.395, 5.697, 2.836, 0.319, STONE),
        (5.662, 5.801, 2.952, 0.191, STONE),
        (5.807, 5.976, 3.12, 0.118, LIGHT),
        (5.912, 6.158, 3.17, 0.114, SHADE),
    ]:
        f.b(col, 0, -depth + 0.321, height, width, 0.642, h)
    for i in range(-11, 12):
        f.b(STONE, i * 0.235, -2.924, 5.54, 0.131, 0.183, 0.126)
        _palmette(f, i * 0.247, -3.013, 5.562, 0.178, LIGHT, 5)
    f.b(ASH, 0, -1.341, 0.047, 4.622, 2.615, 0.047)
    for i in range(-3, 4):
        f.b(BRONZE, i * 0.605, -1.343, 0.074, 0.013, 2.578, 0.007)


def _seal(k, j):
    """Ornamental relief after the three medallions. No invented mottos."""
    k.b(ASH, 0, 0.01, 0, 2.091, 0.073, 1.694)
    k.b(STONE, 0, -0.047, 0, 1.972, 0.049, 1.569)
    _arch(k, 0, -0.082, 0, 0.467, 0.082, SHADE, LIGHT, 32, True)
    _laurel(k, 0, -0.134, 0, 0.61)
    for s in (-1, 1):
        for m in (-1, 1):
            _ribbon(
                k,
                [
                    (s * 0.31, m * 0.52),
                    (s * 0.581, m * 0.62),
                    (s * 0.85, m * 0.618),
                    (s * 0.889, m * 0.407),
                    (s * 0.813, m * 0.314),
                    (s * 0.742, m * 0.421),
                ],
                -0.107,
                0.058,
                STONE,
                ASH,
            )
        for i in range(4):
            x = s * (0.519 + 0.096 * i)
            k.stroke(
                LIGHT,
                x,
                0.37 - i * 0.106,
                x + 0.038 * s,
                0.445 - i * 0.09,
                -0.139,
                0.051,
            )
    if j == 0:
        _palmette(k, 0, -0.181, -0.152, 0.422, LIGHT, 7)
        k.b(LIGHT, 0, -0.135, -0.269, 0.519, 0.121, 0.099)
    else:
        _palmette(k, 0, -0.177, -0.207, 0.451, STONE, 5)
        for i in range(-1, 2):
            k.b(LIGHT, i * 0.127, -0.146, -0.279, 0.062, 0.098, 0.084)


def _tracery(f, x, index):
    # Black bronze glazing bars, diamond motifs, metal lower screens.
    f.b(STONE, x, -0.201, 12.709, PITCH, 0.218, 9.822)
    k = f.wall(x, -0.325, 0)
    z0 = 9.97
    h = 7.453
    w = 2.78
    k.panel(DARK, 0, 0, z0 + h / 2, w + 0.196, h + 0.096)
    for side in (-1, 1):
        k.b(SHADE, side * 1.55, -0.056, 13.68, 0.129, 0.188, 7.603)
        k.b(STONE, side * 1.687, -0.071, 13.65, 0.17, 0.23, 7.656)
        k.b(DARK, side * 1.417, -0.075, 13.678, 0.094, 0.162, 7.551)
    for i in range(3):
        u = (i - 1) * w / 3
        k.panel(
            ["Glass3", GLASS, "Glass0"][abs(index + i) % 3],
            u,
            -0.013,
            z0 + h / 2,
            w / 3 - 0.044,
            h - 0.055,
        )
    for i in (-1, 1):
        k.b(INK, i * w / 6, -0.065, z0 + h / 2, 0.075, 0.116, h)
    for i in range(11):
        z = z0 + i * h / 10
        k.panel(DARK, 0, -0.059, z, w, 0.049)
        if i == 10:
            break
        for n in range(-1, 2):
            x = n * w / 3
            for s in (-1, 1):
                k.stroke(
                    BRONZE,
                    x - 0.425 * s,
                    z + 0.047,
                    x + 0.425 * s,
                    z + h / 10 - 0.047,
                    -0.032,
                    0.022,
                )
            k.panel(DARK, x, -0.044, z + h / 20, 0.119, 0.113)
    k.b(ASH, 0, -0.057, z0 - 0.11, 3.42, 0.248, 0.143)
    k.b(VERDIGRIS, 0, -0.164, z0 - 0.014, 3.122, 0.103, 0.085)
    if abs(index) <= 1:
        _seal(k.wall(0, -0.089, 8.866), index)
    else:
        _sash(k, 0, -0.032, 8.56, 0.968, 1.147, GLASS, 1, 1, SHADE, 0.098)
        for n in range(-4, 5):
            k.panel(DARK, 0.101 * n, -0.086, 8.56, 0.027, 1.057)
        k.b(STONE, 0, -0.06, 9.50, 2.17, 0.152, 0.364)
        k.panel(SHADE, 0, -0.139, 9.50, 2.042, 0.26)
        k.panel(STONE, 0, -0.151, 9.50, 2.002, 0.224)


def _wing(f):
    f.b(STONE, 0, -0.294, 3.878, 10.525, 0.59, 7.78)
    _ashlar(f, 0, -0.595, 0.88, 10.449, 6.429, 1.773, 0.692)
    f.b(ASH, 0, -0.382, 0.35, 10.603, 0.766, 0.698)
    f.b(LIGHT, 0, -0.479, 0.744, 10.55, 0.889, 0.107)
    _sash(f, 0, -0.638, 3.46, 1.64, 2.74, "Glass1")
    f.b(BRICK, 0, -0.278, 12.11, 10.496, 0.581, 8.95)
    f.b(BRICK, 0, -0.283, 17.882, 10.496, 0.579, 2.81)
    for side in (-1, 1):
        for x in (1.99, 4.699):
            f.b(STONE, side * x, -0.578, 13.367, 0.648, 0.306, 11.513)
        _sash(f, side * 0.823, -0.614, 17.904, 1.139, 1.989, BLUE, 1, 2)
        _palmette(f, side * 2.697, -0.646, 14.434, 0.712, LIGHT, 5)
        f.b(STONE, side * 1.625, -0.69, 10.446, 0.324, 0.309, 5.493)
        f.b(LIGHT, side * 1.625, -0.754, 13.102, 0.451, 0.399, 0.174)
    for z, d, h, m in [
        (7.504, 0.883, 0.195, SHADE),
        (7.718, 0.977, 0.241, LIGHT),
        (16.302, 0.805, 0.486, STONE),
        (16.6, 0.856, 0.087, LIGHT),
        (19.319, 0.719, 0.271, SHADE),
        (19.572, 0.886, 0.286, STONE),
        (20.187, 0.776, 0.984, STONE),
        (20.778, 1.03, 0.234, LIGHT),
        (21.098, 0.74, 0.548, STONE),
        (21.482, 0.811, 0.269, LIGHT),
    ]:
        f.b(m, 0, -d / 2, z, 10.562, d, h)
    _sash(f, 0, -0.66, 9.101, 2.844, 2.475, GLASS, 3, 1)
    _sash(f, 0, -0.666, 12.061, 2.84, 2.172, "Glass0", 3, 1)
    f.b(STONE, 0, -0.733, 10.636, 3.281, 0.306, 0.583)
    for side in (-1, 1):
        f.stroke(LIGHT, 0, 10.864, side * 1.394, 10.466, -0.903, 0.109)
    _arch(f, 0, -0.694, 13.164, 1.422, 0.347, GLASS, STONE, 24)
    _arch(f, 0, -0.756, 13.164, 1.171, 0.083, BLUE, BRONZE, 24)
    for i in range(7):
        t = pi * (i + 0.5) / 7
        f.stroke(
            DARK, 0, 13.164, 1.155 * cos(t), 13.164 + 1.155 * sin(t), -0.776, 0.052
        )
    f.b(LIGHT, 0, -0.81, 14.806, 0.298, 0.396, 0.612)
    f.b(STONE, 0, -0.666, 14.669, 0.519, 0.288, 0.196)


def _front(f):
    # Granite foot, rusticated stone base and the high band supporting the order.
    f.b(STONE, 0, -1.238, 5.61, 59.1, 2.482, 4.23, True)
    for s in (-1, 1):
        f.b(STONE, s * 15.92, -1.233, 1.75, 27.22, 2.466, 3.5, True)
        f.b(ASH, s * 15.92, -1.284, 0.382, 27.234, 2.581, 0.775)
        f.b(SHADE, s * 15.92, -1.283, 0.827, 27.233, 2.727, 0.139)
        f.b(LIGHT, s * 15.92, -1.29, 0.945, 27.239, 2.759, 0.108)
        _ashlar(f, s * 16.23, -2.487, 1.019, 26.607, 6.133, 1.808, 0.705)
        for i in range(2, 8):
            x = s * PITCH * i
            _sash(f, x, -2.507, 3.637, 1.606, 2.897, "Glass1" if i % 3 else GLASS, 1, 2)
            for dx in (-0.592, 0.592):
                f.b(SHADE, x + dx, -2.591, 2.017, 0.211, 0.274, 0.201)
            for dx in (-0.485, 0.485):
                u = x + dx
                f.b(STONE, u, -2.532, 5.91, 0.818, 0.109, 0.344)
                f.q(
                    SHADE,
                    (u - 0.407, -2.589, 5.752),
                    (u, -2.643, 5.602),
                    (u + 0.407, -2.589, 5.752),
                    (u, -2.597, 5.822),
                )
        _wing(f.wall(s * 34.761, 0, 0))
        f.b(STONE, s * 28.378, -1.205, 12.659, 2.381, 2.41, 10.207, True)
        _ashlar(f, s * 28.378, -2.418, 7.936, 2.38, 9.442, 2.39, 0.729)
        for z, height, w, d, m in [
            (7.938, 0.323, 2.577, 2.577, SHADE),
            (8.187, 0.197, 2.583, 2.504, LIGHT),
            (17.394, 0.19, 2.621, 2.611, SHADE),
            (17.516, 0.128, 2.732, 2.673, LIGHT),
        ]:
            f.b(m, s * 28.378, -d * 0.5, z, w, d, height)
    for z, d, h, m in [
        (7.055, 2.552, 0.161, SHADE),
        (7.174, 2.694, 0.091, LIGHT),
        (7.327, 2.731, 0.225, STONE),
        (7.517, 2.773, 0.166, LIGHT),
        (7.693, 2.609, 0.181, STONE),
        (7.798, 2.678, 0.064, SHADE),
    ]:
        f.b(m, 0, -d / 2, z, 59.271, d, h)
    _portal(f)
    for i in range(-7, 8):
        _tracery(f, i * PITCH, i)
    for i in range(14):
        x = (i - 6.5) * PITCH
        _ionic(f, x, -1.702, SEAT, ORDER, 0.658)
        g = f.wall(x, -1.702, SEAT)
        _lathe(
            g,
            [
                (0.808, 0.163),
                (0.877, 0.177),
                (0.894, 0.211),
                (0.887, 0.242),
                (0.861, 0.275),
                (0.835, 0.316),
            ],
            [SHADE, STONE, LIGHT, STONE, SHADE],
            48,
        )
        for j in range(7):
            g.sphere(
                STONE, (j - 3) * 0.119, -0.759, ORDER - 0.347, 0.058, 0.042, 0.076, n=6
            )
    # Shadow ledges, stepped entablature and square dentils.
    for z, d, h, w, m in [
        (17.771, 2.617, 0.393, 59.145, STONE),
        (18.058, 2.669, 0.196, 59.274, LIGHT),
        (18.208, 2.724, 0.142, 59.37, STONE),
        (18.343, 2.797, 0.133, 59.54, LIGHT),
        (18.434, 2.806, 0.048, 59.566, BRONZE),
        (19.073, 2.746, 1.239, 59.33, STONE),
        (19.782, 2.862, 0.191, 59.562, SHADE),
        (19.934, 2.93, 0.138, 59.691, LIGHT),
        (20.111, 2.767, 0.226, 59.392, STONE),
        (20.292, 3.071, 0.133, 59.742, SHADE),
        (20.446, 3.166, 0.192, 59.881, LIGHT),
        (20.587, 3.026, 0.128, 59.738, SHADE),
        (20.794, 2.862, 0.325, 59.632, STONE),
    ]:
        f.b(m, 0, -d / 2, z, w, d, h)
    for n in range(-56, 57):
        f.b(STONE, n * 0.523, -2.811, 20.103, 0.226, 0.282, 0.245)
    _text(f, NORTH, 0, -2.769, 19.046, 46.536, 0.696, DARK, 7)
    for s in (-1, 1):
        _arch(f, s * 28.239, -2.77, 19.066, 0.425, 0.102, STONE, SHADE, 28, True)
        _laurel(f, s * 28.239, -2.893, 19.066, 0.543)
        _palmette(f, s * 28.239, -2.879, 18.84, 0.497, STONE, 9)
        for i in (-1, 1):
            x = s * 28.239 + i * 0.721
            _ribbon(
                f,
                [
                    (x, 18.801),
                    (x + i * 0.171, 18.968),
                    (x + i * 0.078, 19.243),
                    (x - i * 0.129, 19.286),
                    (x - i * 0.091, 19.161),
                ],
                -2.787,
                0.081,
                STONE,
                ASH,
            )


def _inked_wings(frame, w, title):
    # Street façades share the upper order but only the east and west carry
    # the short name friezes. The rear sash spacing is an interpretation.
    f = frame
    rng = Random(int(w * 107) + len(title))
    n = 15 if title else 23
    stride = (w - 1.515) / n
    f.b(ASH, 0, -0.195, 0.5, w, 0.074, 1.01)
    f.b(STONE, 0, -0.199, 4.337, w, 0.071, 6.669)
    f.b(BRICK, 0, -0.181, 13.485, w, 0.078, 11.73)
    f.b(STONE, 0, -0.204, 19.011, w, 0.092, 1.53)
    for j in range(n):
        x = (j - (n - 1) / 2) * stride
        for i, (z, h, c, r) in enumerate(
            (
                (3.611, 2.766, 1, 2),
                (9.361, 2.562, 2, 2),
                (13.025, 3.469, 2, 3),
                (16.811, 1.78, 2, 1),
            )
        ):
            glass = rng.choice(["Glass0", GLASS, "Glass1", "Glass3"])
            _sash(f, x, -0.247, z, 1.614, h, glass, c, r, STONE, 0.087)
        if j:
            f.b(STONE, x - stride * 0.5, -0.209, 13.1, 0.548, 0.264, 10.529)
    for z, h, d, m in [
        (7.532, 0.312, 0.568, LIGHT),
        (7.747, 0.167, 0.432, SHADE),
        (11.1, 0.348, 0.413, STONE),
        (15.267, 0.393, 0.401, STONE),
        (18.242, 0.205, 0.448, SHADE),
        (18.435, 0.173, 0.493, LIGHT),
        (19.684, 0.124, 0.421, ASH),
        (19.877, 0.318, 0.532, LIGHT),
        (20.214, 0.421, 0.335, STONE),
        (20.521, 0.155, 0.537, LIGHT),
        (20.888, 0.583, 0.405, STONE),
        (21.294, 0.227, 0.551, LIGHT),
    ]:
        f.b(m, 0, -d / 2, z, w + 0.376, d, h)
    if title:
        _text(f, title, 0, -0.266, 19.063, 36.842, 0.671, DARK, 7)


def _upper(f):
    # Surveyed roof breaks, rounded to the axis-aligned envelope. Shells are
    # constructed around the interior core rather than extruded through it.
    # 913176 west/east sides are slightly asymmetric in the city data.
    terraces = rectangle(-40, -158, 40, -108).difference(
        rectangle(-23.16, -149.16, 23.16, -116.84)
    )
    poly("Roof", terraces, 20.005, 1.234, True)
    f.b(STONE, 0, 3.864, 23.571, 59.533, 8.528, 5.654, True)
    f.b(STONE, 0, 45.935, 24.176, 70.23, 8.811, 6.116, True)
    f.b(STONE, 0, 8.379, 26.844, 61.908, 1.08, 11.183, True)
    f.b(STONE, 0, 42.761, 26.871, 61.908, 3.281, 11.239, True)
    for side in (-1, 1):
        f.b(STONE, side * 27.162, 25.021, 26.874, 7.936, 33.281, 11.24, True)
        f.b(STONE, side * 33.06, 29.049, 24.191, 4.01, 41.429, 6.164, True)
        f.b(STONE, side * 37.287, 45.554, 23.209, 5.46, 8.933, 4.105, True)
    # Outermost strip, fifteen high sashes and the scroll-shaped corner blocks.
    rng = Random(1934)
    for j in range(-7, 8):
        x = 3.618 * j
        _sash(
            f,
            x,
            -0.427,
            22.678,
            1.354,
            2.583,
            rng.choice(["Glass0", "Glass1", GLASS]),
            1,
            2,
        )
        for s in (-1, 1):
            f.b(STONE, x + 1.473 * s, -0.418, 22.93, 0.151, 0.165, 3.773)
            f.b(SHADE, x + 1.473 * s, -0.483, 21.172, 0.299, 0.219, 0.348)
    for z, d, h, w, m in [
        (24.875, 0.575, 0.244, 59.76, SHADE),
        (25.123, 0.871, 0.252, 59.97, LIGHT),
        (25.31, 0.674, 0.16, 59.81, SHADE),
        (26.441, 0.553, 0.167, 59.72, STONE),
    ]:
        f.b(m, 0, -d + 0.234, z, w, 0.468, h)
    _ashlar(f, 0, -0.408, 25.447, 59.485, 0.973, 2.481, 0.47)
    for side in (-1, 1):
        x = 28.721 * side
        f.b(STONE, x, -0.479, 25.46, 2.319, 0.481, 1.063)
        _arch(f, x, -0.714, 25.794, 0.861, 0.122, SHADE, STONE, 22)
        _palmette(f, x, -0.797, 25.779, 0.813, LIGHT, 9)
    # A raised parapet returns around the 7.8 m setback. The surviving
    # upper-storey envelope constrains its height in this reconstruction.
    curb = rectangle(-31.125, -152.36, 31.125, -115.84).difference(
        rectangle(-23.2, -149.2, 23.2, -116.8)
    )
    poly("Roof", curb, 32.438, 1.663, True)
    g = f.wall(0, 7.839, 1.765)
    for j in range(-7, 8):
        x = j * 3.744
        _sash(
            g,
            x,
            -0.034,
            28.634,
            1.467,
            1.828,
            rng.choice(["Glass1", "Glass0", GLASS]),
            2,
            3,
        )
    _ashlar(g, 0, -0.009, 24.8, 61.839, 5.497, 2.468, 0.811)
    for z, w, d, h, m in [
        (26.56, 62.241, 0.332, 0.294, LIGHT),
        (30.374, 62.271, 0.236, 0.193, SHADE),
        (30.542, 62.31, 0.343, 0.147, LIGHT),
        (30.89, 62.22, 0.419, 0.547, STONE),
        (31.256, 62.45, 0.58, 0.227, SHADE),
        (31.784, 62.311, 0.296, 0.829, STONE),
        (32.253, 62.665, 0.826, 0.187, VERDIGRIS),
        (32.462, 62.884, 0.945, 0.269, "CopperDark"),
    ]:
        g.b(m, 0, -d + 0.199, z, w, 0.398, h)
    for i in range(-35, 36):
        x = i * 0.871
        g.b(SHADE, x, -0.331, 31.714, 0.312, 0.702, 0.693)
        g.b(STONE, x, -0.472, 32.074, 0.371, 0.638, 0.185)
        if i % 2 == 0:
            _palmette(g, x, -0.287, 32.558, 0.396, VERDIGRIS, 5)
    for j, (k, w, n) in enumerate(
        [
            (Frame(-31.13, -133, 0, -pi / 2), 33.3, 14),
            (Frame(31.13, -133, 0, pi / 2), 33.3, 14),
            (Frame(0, -152.408, 0), 61.9, 23),
        ]
    ):
        for i in range(n):
            _sash(
                k,
                (i - (n - 1) / 2) * (w - 1.6) / n,
                -0.067,
                29.541,
                1.142,
                1.634,
                GLASS,
                2,
                2,
            )
        k.b(STONE, 0, -0.009, 33.192, w + 0.088, 0.11, 1.721)
        k.b(VERDIGRIS, 0, -0.048, 34.186, w + 0.37, 0.29, 0.264)
    for side in (-1, 1):
        band = Frame(side * 35.071, -133.031, 0, side * pi / 2)
        for i in range(-5, 6):
            _sash(band, i * 2.821, -0.029, 24.10, 1.256, 2.41, GLASS, 2, 2)
        band.b(LIGHT, 0, -0.131, 26.974, 33.242, 0.365, 0.171)
        cap = Frame(side * 37.306, -149.09, 0, pi)
        for u in (-0.83, 0.83):
            _sash(cap, u, -0.029, 23.505, 1.071, 1.664, BLUE, 1, 2)
        cap.b(LIGHT, 0, -0.153, 25.262, 5.736, 0.368, 0.197)
    # Existing upper floors extend beyond the historic mechanical volume.
    # Surround their visible roofline with a simple louvred metal screen.
    for k, w in [
        (Frame(0, -117, 0, pi), 46.0),
        (Frame(0, -149, 0), 46.0),
        (Frame(23, -133, 0, pi / 2), 32.0),
        (Frame(-23, -133, 0, -pi / 2), 32.0),
    ]:
        k.b("CopperDark", 0, -0.159, 34.835, w + 0.35, 0.161, 4.65)
        k.b("Roof", 0, -0.298, 34.834, w + 0.478, 0.169, 3.899)
        for j in range(16):
            k.b("Steel", 0, -0.409, 33.032 + j * 0.238, w + 0.686, 0.104, 0.056)
        n = round(w / 2.29)
        for j in range(n + 1):
            k.b("CopperDark", w * (j / n - 0.5), -0.398, 34.849, 0.114, 0.179, 4.008)
        k.b(VERDIGRIS, 0, -0.242, 37.164, w + 0.884, 0.484, 0.174)
    # The L-shaped cap follows the six surveyed corners of roof 913176.
    # The published roof peak is 76.313 m, or 38.34 above survey ground.
    cap = rectangle(-7.45, -141.31, 7.14, -133.75).union(
        rectangle(7.14, -137.59, 12.05, -133.75)
    )
    poly(SHADE, cap, 37.099, 1.157, True)
    poly("Roof", cap.buffer(0.12, join_style=2), 38.256, 0.084)
    for i in range(-6, 7):
        f.b("Steel", i * 3.51, 25, 37.116, 0.026, 31.65, 0.021)
    for i in range(-4, 5):
        f.b("Steel", 0, 25 + i * 3.41, 37.113, 45.625, 0.021, 0.016)
    for x in (-16.22, 17.51):
        for i in (-1, 1):
            f.b("Metal", x, 26 + i * 3.06, 37.236, 1.195, 2.318, 0.273)
            for j in range(12):
                f.b(
                    "Steel",
                    x,
                    26 + i * 3.06 + (j - 5.5) * 0.183,
                    37.415,
                    1.138,
                    0.063,
                    0.092,
                )


def refine(scene):
    """Replace the outer skin and order only. No floor or spawn is rewritten."""
    b = next(b for b in scene["buildings"] if b["name"] == "Butler Library")
    assert b["door"] == [0, -108, 0] and b["z"][-1] == 37.1
    scene["meshes"] = [
        m
        for m in scene["meshes"]
        if m["name"] != SCREEN and (m["name"] != SHELL or m["collision"])
    ]
    with _capture() as result:
        group(SCREEN)
        f = Frame(0, -108, 0, pi)
        _front(f)
        _upper(f)
        group(SHELL)
        _inked_wings(Frame(-40, -133, 0, -pi / 2), 50, WEST)
        _inked_wings(Frame(40, -133, 0, pi / 2), 50, EAST)
        _inked_wings(Frame(0, -158, 0), 80, "")
    for m in result.values():
        if not m["collision"]:
            _weld(m)
        assert m["material"] in scene["materials"]
        scene["meshes"].append(m)
    return scene
