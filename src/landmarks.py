"""Sculptural and architectural details for Columbia's east–west and north–south axes.

Distances in metres. The general scene builder supplies the main shell, slabs,
open doors, plaza grading and exterior stairs. These details are interpretations
of the buildings, not measured construction documents. See references/landmarks.
"""

import itertools
from functools import cache, lru_cache
from math import cos, hypot, pi, sin, sqrt, tau

import mapbox_earcut
import numpy as np
from PIL import ImageFont
from shapely import box as rect
from shapely import union_all

from geom import ball, box, cone, mat, quad, rod, tri


def _color(code, color):
    return mat("Columbia_" + code, "#" + color)


STONE = _color("IndianaLimestone", "D6C7B0")
SHADE = _color("AgedLimestone", "B6A58F")
LIGHT = _color("Marble", "F0E5CE")
ASH = _color("Granite", "9D9489")
BRICK = _color("BurntClay", "965747")
WOOD = _color("Oak", "754632")
DARK = _color("Iron", "292D31")
BRONZE = _color("Bronze", "52473B")
GLASS = _color("LeadGlass", "2C4557")
BLUE = _color("Reflections", "506C7B")
SKY = _color("Transom", "A4C9D8")
GILT = _color("Gilt", "C29A56")
VERDIGRIS = _color("Copper", "3A776E")
PEARL = _color("Opal", "FFF0BF")
GRN = _color("Connemara", "485C53")
OPAL = _color("Parchment", "EFDAA5")
CLAY = _color("Terracotta", "B37351")
CERAMIC = _color("GlazedTile", "436F64")
MALACHITE = _color("TileHighlight", "5C8D7B")
PATINA = _color("FrenchBronze", "384649")
RIDGE = _color("FrenchBronzeLight", "52605E")
INK = _color("Shadow", "202931")


class Frame:
    """The front of every local facade looks toward local -Y. +X goes right."""

    def __init__(self, x, y, z, angle=0):
        self.x, self.y, self.z, self.a = x, y, z, angle
        self.c, self.s = cos(angle), sin(angle)

    def p(self, u, v, h):
        return (
            self.x + self.c * u - self.s * v,
            self.y + self.s * u + self.c * v,
            self.z + h,
        )

    def wall(self, u, v, h, a=0):
        return Frame(*self.p(u, v, h), self.a + a)

    def b(self, m, x, y, z, w, d, h, solid=False, turn=0):
        box(m, *self.p(x, y, z), w, d, h, self.a + turn, collision=solid)

    def q(self, m, p, q, r, s, solid=False):
        quad(m, self.p(*p), self.p(*q), self.p(*r), self.p(*s), collision=solid)

    def t(self, m, p, q, r, solid=False):
        tri(m, self.p(*p), self.p(*q), self.p(*r), collision=solid)

    def panel(self, m, x, y, z, width, height):
        x0, x1, z0, z1 = (
            x - width * 0.5,
            x + width * 0.5,
            z - height * 0.5,
            z + height * 0.5,
        )
        self.q(m, (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))

    def stroke(self, m, x0, z0, x1, z1, y, width):
        k = 0.5 * width / hypot(x1 - x0, z1 - z0)
        a, b = k * (z1 - z0), k * (x0 - x1)
        self.q(
            m,
            (x0 + a, y, z0 + b),
            (x1 + a, y, z1 + b),
            (x1 - a, y, z1 - b),
            (x0 - a, y, z0 - b),
        )

    def r(self, m, p, q, radius, sides=8, solid=False):
        rod(m, self.p(*p), self.p(*q), radius, sides, collision=solid)

    def sphere(self, m, u, v, z, rx, ry=None, rz=None, n=8):
        # The primitive is axis-aligned, so exchange axes for the chapel.
        ry, rz = ry or rx, rz or rx
        if abs(self.s) > 0.707:
            rx, ry = ry, rx
        ball(m, *self.p(u, v, z), rx, ry, rz, n=n)

    def cylinder(self, m, u, v, z, r0, r1, h, n=16, solid=False):
        cone(m, *self.p(u, v, z), r0, r1, h, n=n, collision=solid)


@lru_cache(maxsize=1)
def _face():
    """Outline a locally available serif at build time. No font is bundled."""
    for font in (
        "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
        "/Library/Fonts/Times New Roman.ttf",
        "DejaVuSerif.ttf",
        "LiberationSerif-Regular.ttf",
    ):
        try:
            return ImageFont.truetype(font, size=80)
        except OSError:
            pass
    return ImageFont.load_default(size=80)


@cache
def _letter(ch):
    font = _face()
    mask = font.getmask(ch, mode="L")
    a = np.array(mask, dtype=np.uint8).reshape(mask.size[::-1])
    # Union runs of ink. Triangulate the resulting outlines including counters.
    runs = []
    for row, line in enumerate(a[::-1]):
        spans = np.flatnonzero(np.diff(np.pad((line > 95).astype("i1"), 1)))
        for lo, hi in spans.reshape(-1, 2):
            runs.append(rect(lo, row, hi, row + 1))
    glyph = union_all(runs).buffer(0.12, quad_segs=1).simplify(1.15)
    triangles = []
    for part in getattr(glyph, "geoms", [glyph]):
        if part.is_empty:
            continue
        rings = [list(r.coords)[:-1] for r in [part.exterior, *part.interiors]]
        points = np.asarray([v for ring in rings for v in ring], dtype="f8")
        ends = np.cumsum([len(ring) for ring in rings], dtype="u4")
        inds = mapbox_earcut.triangulate_float64(points, ends)
        for i, j, k in inds.reshape(-1, 3):
            triangles.append([points[idx].tolist() for idx in (i, j, k)])
    return font.getlength(ch), triangles


def _text(f, text, x, y, z, width, height, ink=BRONZE, spacing=7):
    chars = [_letter(ch) for ch in text]
    dx = width / (sum(w for w, _ in chars) + spacing * (len(chars) - 1))
    dy = height / _face().getmask("M").size[1]
    xo = x - 0.5 * width
    for ch, (w, triangles) in zip(text, chars):
        zo = (
            z
            - 0.5 * height
            + (height * 0.68 if ch == "'" else height * 0.44 if ch in "·-" else 0)
        )
        for triangle in triangles:
            f.t(ink, *[(xo + u * dx, y, zo + v * dy) for u, v in triangle])
        xo += (w + spacing) * dx


def _lathe(f, profile, m, n=32, reverse=False, solid=False):
    """An open ring strip. Profile walks upwards along the visible outside."""
    circle = [(cos(tau * i / n), sin(tau * i / n)) for i in range(n)]
    rows = [[(r * c, r * s, z) for c, s in circle] for r, z in profile]
    for j, (a, b) in enumerate(itertools.pairwise(rows)):
        color = m[j] if isinstance(m, (tuple, list)) else m
        for i in range(n):
            pts = [a[i - 1], a[i], b[i], b[i - 1]]
            if profile[j][0] == 0:
                pts.pop(0)
            elif profile[j + 1][0] == 0:
                pts.pop()
            if reverse:
                pts.reverse()
            (f.t if len(pts) == 3 else f.q)(color, *pts, solid=solid)


def _arch(f, x, y, z, r, rim, glass, trim, n=20, full=False, leaded=False):
    """Inset semicircular or circular window with stone archivolt and mullions."""
    sweep = tau if full else pi
    for i in range(n):
        a, b = sweep * i / n, sweep * (i + 1) / n

        def rimpt(t, rad, v):
            return x + rad * cos(t), v, z + rad * sin(t)

        f.t(glass, (x, y, z), rimpt(a, r, y), rimpt(b, r, y))
        f.q(
            trim if i % 5 else SHADE,
            rimpt(a, r + rim, y - 0.06),
            rimpt(b, r + rim, y - 0.06),
            rimpt(b, r, y - 0.06),
            rimpt(a, r, y - 0.06),
        )
        f.q(
            SHADE,
            rimpt(b, r, y),
            rimpt(a, r, y),
            rimpt(a, r, y - 0.06),
            rimpt(b, r, y - 0.06),
        )
    if leaded:
        for j in range(-5, 6):
            t = j / 6
            h = r * sqrt(1 - t * t)
            f.panel(
                BRONZE if j % 2 else trim,
                x + t * r,
                y - 0.035,
                z + h * 0.5,
                r * (0.017 if j % 2 else 0.039),
                h,
            )
        for j in range(1, 8):
            t = j / 8
            f.panel(DARK, x, y - 0.017, z + t * r, 2 * r * sqrt(1 - t * t), r * 0.009)


def _window(f, x, y, z, w, h, cols=2, rows=3, glass=GLASS, trim=LIGHT):
    """Glazed face with recess, highlights, muntins, lintel and sill."""
    f.panel(DARK, x, y, z, w + 0.18, h + 0.18)
    f.panel(glass, x, y - 0.017, z, w, h)
    f.panel(BLUE if glass == GLASS else SKY, x, y - 0.025, z + h * 0.31, w, h * 0.38)
    for i in range(1, cols):
        f.panel(BRONZE, x + w * (i / cols - 0.5), y - 0.037, z, 0.06, h)
    for i in range(1, rows):
        f.panel(BRONZE, x, y - 0.045, z + h * (i / rows - 0.5), w, 0.064)
    for k in (-1, 1):
        f.panel(trim, x + k * (w / 2 + 0.14), y - 0.02, z, 0.10, h + 0.39)
    f.b(trim, x, y - 0.073, z - h / 2 - 0.117, w + 0.55, 0.24, 0.16)
    f.panel(trim, x, y - 0.025, z + h / 2 + 0.142, w + 0.41, 0.11)


def _ribbon(f, coords, depth, thickness, material, side=SHADE):
    """Relief stroke with a bright ridge and two sloping bevels in the XZ plane."""
    last = None
    for i, (x, z) in enumerate(coords):
        a, b = coords[max(0, i - 1)], coords[min(i + 1, len(coords) - 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        w = thickness * (1 - 0.58 * i / len(coords))
        k = w / hypot(dx, dz)
        row = (
            (x + k * dz, depth, z - k * dx),
            (x, depth - w, z),
            (x - k * dz, depth, z + k * dx),
        )
        if last:
            f.q(side, last[0], row[0], row[1], last[1])
            f.q(material, last[1], row[1], row[2], last[2])
        last = row


def _palmette(f, x, y, z, r, m=STONE, count=7):
    """Stone anthemion, fanning out above a common palmette foot."""
    for j in range(count):
        a = ((2 * j) / (count - 1) - 1) * 1.07
        h = r * (1 - 0.27 * a * a)
        dx, dz = h * sin(a), h * cos(a)
        root = (x, y, z)
        tip = (x + dx, y, z + dz)
        b = (x + 0.68 * dx, y - 0.105 * h, z + 0.68 * dz)
        for s in (-1, 1):
            edge = (x + 0.71 * dx + s * 0.11 * dz, y, z + 0.71 * dz - s * 0.11 * dx)
            p = [root, edge, b]
            q = [b, edge, tip]
            f.t(
                m if s > 0 or m == PATINA else (GRN if m == VERDIGRIS else SHADE),
                *p[::s],
            )
            f.t(
                m if s > 0 or m == PATINA else (GRN if m == VERDIGRIS else SHADE),
                *q[::s],
            )
    f.b(m, x, y, z + 0.018, 0.56 * r, 0.20 * r, 0.15 * r)


def _flutes(g, h, r):
    # 24 shallow channels separated by a narrow flat fillet. The shaft swells
    # very slightly below the midpoint and the flutes close into the neck rings.
    arc = [
        (cos(a), sin(a), d)
        for i in range(24)
        for t, d in [(0, 0), (0.205, 0.035), (0.427, 0.044), (0.65, 0.035), (0.855, 0)]
        for a in [tau * (i + t) / 24]
    ]

    def row(t, k):
        z = 0.47 + t * (h - 1.10)
        radius = r * (1 - 0.103 * t + 0.023 * sin(pi * t))
        return [
            (radius * (1 - k * d) * c, radius * (1 - k * d) * s, z) for c, s, d in arc
        ]

    rows = (
        [row(0, 0), row(0.012, 1), row(0.41, 1), row(0.988, 1), row(1, 0)]
        if r < 0.65
        else [row(0, 1), row(0.41, 1), row(1, 1)]
    )
    for a, b in itertools.pairwise(rows):
        for i in range(len(arc)):
            g.q(STONE, a[i - 1], a[i], b[i], b[i - 1])


def _capital(g, h, r):
    # Egg-and-dart band between the stone scrolls on the south face.
    g.b(LIGHT, 0, -1.163 * r, h - 0.2, 2.14 * r, 0.074 * r, 0.125)
    g.b(SHADE, 0, -1.084 * r, h - 0.34, 1.69 * r, 0.072 * r, 0.18)
    for i in range(-3, 4):
        u = i * 0.178 * r
        z = h - 0.35
        g.t(
            STONE,
            (u - 0.074 * r, -1.128 * r, z + 0.077),
            (u, -1.128 * r, z - 0.104),
            (u, -1.193 * r, z + 0.056),
        )
        g.t(
            LIGHT,
            (u, -1.128 * r, z - 0.104),
            (u + 0.074 * r, -1.128 * r, z + 0.077),
            (u, -1.193 * r, z + 0.056),
        )
    for s in (-1, 1):
        x = s * 1.01 * r
        z = h - 0.36
        g.r(SHADE, (x, -1.17 * r, z), (x, 1.17 * r, z), 0.468 * r, 18)
        g.r(STONE, (x, 1.15 * r, z), (x, 1.201 * r, z), 0.399 * r, 16)
        # Archimedean volute with a raised central eye.
        path = []
        for j in range(39):
            a = j * 3.75 * pi / 38
            radius = r * (0.41 - 0.345 * j / 38)
            path.append((x + s * radius * sin(a), z + radius * cos(a)))
        _ribbon(g, path, -1.175 * r, 0.091 * r, LIGHT, STONE)
        g.r(LIGHT, (x, -1.18 * r, z), (x, -1.267 * r, z), 0.077 * r, 10)
        for i in range(4):
            u = x * (i + 0.5) / 4
            g.t(
                SHADE,
                (u - 0.064, -1.201 * r, h - 0.089),
                (u, -1.207 * r, h - 0.165),
                (u + 0.064, -1.201 * r, h - 0.089),
            )
    _lathe(
        g,
        [
            (0.917 * r, h - 0.72),
            (0.975 * r, h - 0.694),
            (0.99 * r, h - 0.648),
            (0.904 * r, h - 0.599),
        ],
        (SHADE, LIGHT, STONE),
        32,
    )


def _ionic(f, x, y, base, h, r, inside=False):
    """A tapered shaft, torus mouldings, abacus and paired Ionic volutes."""
    g = f.wall(x, y, base)
    cap = GILT if inside else LIGHT
    shaft = GRN if inside else STONE
    g.b(STONE, 0, 0, 0.075, 2.60 * r, 2.60 * r, 0.15)
    _lathe(
        g,
        [
            (r * t, z)
            for t, z in [
                (1.27, 0.15),
                (1.34, 0.21),
                (1.27, 0.32),
                (1.1, 0.37),
                (1.13, 0.44),
                (1, 0.51),
            ]
        ],
        (SHADE, LIGHT, STONE, SHADE, LIGHT),
        16 if inside else 32,
    )
    if inside:
        g.cylinder(shaft, 0, 0, 0.39, r, 0.9 * r, h - 0.90, n=16, solid=True)
    else:
        _flutes(g, h, r)
        # Thin internal collision column prevents the avatar clipping the shafts.
        g.cylinder(shaft, 0, 0, 0.0, 0.83 * r, 0.82 * r, h, n=8, solid=True)
    _lathe(
        g,
        [
            (0.9 * r, h - 0.70),
            (1.02 * r, h - 0.62),
            (1.03 * r, h - 0.51),
            (1.19 * r, h - 0.32),
            (1.18 * r, h - 0.22),
        ],
        (cap, SHADE, cap, STONE),
        16,
    )
    g.b(cap, 0, 0, h - 0.12, 2.76 * r, 2.33 * r, 0.24)
    if not inside:
        _capital(g, h, r)
        return
    for side in (-1, 1):
        u = side * 1.01 * r
        g.r(cap, (u, -1.17 * r, h - 0.36), (u, 1.17 * r, h - 0.36), 0.47 * r, 10)
        # Whorls on the visible front face.
        for i, m in enumerate((BRONZE, cap, BRONZE)):
            g.r(
                m,
                (u, -(1.17 + i * 0.018) * r, h - 0.36),
                (u, -(1.19 + i * 0.018) * r, h - 0.36),
                (0.34 - 0.109 * i) * r,
                10,
            )


def _lamp(f, x, y, base, h, m=VERDIGRIS):
    g = f.wall(x, y, base)
    t = h / 4.0
    _lathe(
        g,
        [
            (a * t, b * t)
            for a, b in [
                (0.55, 0),
                (0.58, 0.12),
                (0.35, 0.29),
                (0.24, 0.65),
                (0.18, 0.73),
                (0.16, 1.38),
                (0.305, 1.49),
                (0.2, 1.67),
                (0.16, 2.3),
                (0.32, 2.48),
                (0.29, 2.6),
                (0.58, 2.87),
                (0.58, 2.98),
                (0.29, 3.1),
            ]
        ],
        m,
        10,
    )
    for level, r in [(0.63, 0.27), (1.53, 0.327), (2.53, 0.342), (2.913, 0.61)]:
        _lathe(
            g,
            [
                ((r + d) * t, (level + z) * t)
                for d, z in [(0, -0.049), (0.042, 0), (0, 0.049)]
            ],
            m,
            16,
        )
    for j in range(8):
        a = j * pi / 4
        k = g.wall(0, 0, 0, a)
        if t > 1:
            _palmette(k, 0, -0.212 * t, 1.57 * t, 0.322 * t, m, 5)
        k.r(m, (0, -0.29 * t, 2.41 * t), (0, -0.51 * t, 2.85 * t), 0.04 * t, 5)
    g.cylinder(m, 0, 0, 2.98 * t, 0.16 * t, 0.094 * t, 0.45 * t, 12)
    g.sphere(PEARL, 0, 0, 3.55 * t, 0.24 * t, n=14 if t > 1 else 10)
    for i in range(4):
        u, v = 0.42 * cos(i * pi / 2) * t, 0.42 * sin(i * pi / 2) * t
        g.r(m, (0, 0, 2.7 * t), (u, v, 3.14 * t), 0.055 * t, 5)
        g.sphere(PEARL, u, v, 3.23 * t, 0.172 * t, n=10 if t > 1 else 8)


def _guard(f, radius, z, n=48):
    """Solid parapet, open rails and bronze handrail around a floor opening."""
    for i in range(n):
        t = i * tau / n
        g = f.wall(radius * sin(t), -radius * cos(t), z, t)
        length = 2 * radius * sin(pi / n) / cos(pi / n)
        g.b(SHADE, 0, 0, 0.16, length, 0.26, 0.32, True)
        g.b(BRONZE, 0, 0, 1.08, length + 0.03, 0.11, 0.10, True)
        for u in (-0.45, 0, 0.45):
            g.b(STONE, u * length, 0, 0.68, 0.092, 0.13, 0.76)


def _rotunda(f, h):
    # Entry is level 2. Floors 3 and 4 have a 13 m void in the scene builder.
    for level in (8.5, 14.0):
        _guard(f, 13.04, level)
    # Marble inlay and seal in the rotunda, slightly raised from the slab.
    _lathe(
        f,
        [
            (12, 3.013),
            (10.5, 3.013),
            (10.37, 3.013),
            (9.5, 3.013),
            (9.35, 3.013),
            (8, 3.013),
            (7.7, 3.013),
            (4, 3.013),
            (3.78, 3.013),
            (3.66, 3.013),
            (1.48, 3.013),
            (1.12, 3.013),
            (0, 3.013),
        ],
        (ASH, WOOD, STONE, BRONZE, STONE, WOOD, LIGHT, ASH, GILT, STONE, BRONZE, GILT),
        64,
    )
    for i in range(32):
        t = tau * i / 32
        g = f.wall(0, 0, 0, t)
        g.b(WOOD, 0, -8.69, 3.023, 0.72, 0.72, 0.012, turn=pi / 4)
        g.b(ASH, 0, -5.89, 3.023, 0.046, 3.66, 0.012)
        if i % 2 == 0:
            g.t(BRONZE, (-0.25, -1.1, 3.03), (0, -2.7, 3.03), (0.25, -1.1, 3.03))
    for i in range(4):
        g = f.wall(0, 0, 0, i * pi / 2)
        k = g.wall(0, 11.0, 0)
        for u in (-4.8, -1.6, 1.6, 4.8):
            _ionic(k, u, 0, 3, 8.8, 0.54, True)
        for z, d, m in [
            (11.93, 0.26, STONE),
            (12.2, 0.29, SHADE),
            (12.79, 0.89, STONE),
            (13.33, 0.19, LIGHT),
            (13.56, 0.28, GILT),
            (13.858, 0.32, LIGHT),
        ]:
            k.b(m, 0, 0.46, z, 13.47, 2.76, d)
        k.b(STONE, 0, 0.15, 15.13, 13.4, 0.72, 0.21)
        for j in range(25):
            k.b(STONE, (j - 12) * 0.54, 0.15, 14.52, 0.115, 0.32, 1.03)
        for j in range(6):
            k.b(STONE, (j - 2.5) * 2.54, 0.15, 14.55, 0.42, 0.61, 1.06)
        # Four half-round lights visible from the interior, framed by gold coffers.
        k.b(STONE, 0, 0.6, 20.47, 13.2, 0.45, 10.35)
        _arch(k, 0, 0.25, 16.65, 5.91, 0.54, SKY, STONE, 28, leaded=True)
        for j in range(16):
            t = (j + 0.5) * pi / 16
            k.sphere(
                GILT,
                6.18 * cos(t),
                0.128,
                16.65 + 6.18 * sin(t),
                0.133,
                0.077,
                0.133,
                n=6,
            )
        k.b(SHADE, 0, 0.11, 16.56, 13.29, 0.72, 0.23)
        if i == 0:  # The four figures on the north gallery.
            for u in (-4.73, -1.53, 1.53, 4.73):
                k.b(STONE, u, -0.21, 15.33, 0.83, 0.85, 0.27)
                k.cylinder(LIGHT, u, -0.21, 15.46, 0.38, 0.22, 1.47, 10)
                k.sphere(LIGHT, u, -0.21, 16.86, 0.33, 0.22, 0.22)
                k.sphere(LIGHT, u, -0.21, 17.28, 0.191, 0.214, 0.29)
        # The short angled walls of the ambulatory close the four corners.
        corner = g.wall(8.74, 8.74, 0, -pi / 4)
        corner.b(STONE, 0, 0, 14.37, 6.84, 1.02, 22.74, True)
        for level in (3.43, 13.36, 14.08, 22.4, 23.55):
            corner.b(SHADE, 0, -0.57, level, 6.94, 0.23, 0.21)
        _text(
            corner,
            ("THEOLOGY", "MEDICINE", "LAW", "PHILOSOPHY")[i],
            0,
            -0.53,
            13.73,
            3.92,
            0.33,
        )
        _arch(corner, 0, -0.56, 20, 1.92, 0.17, GILT, SHADE, 24, full=True)
    # A suspended cobalt vault below the exterior stone dome.
    _lathe(
        f,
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
    f.r(GILT, (0, 0, 25.65), (0, 0, 31.24), 0.078)
    f.cylinder(GILT, 0, 0, 25.39, 1.27, 0.55, 0.48, 24)
    f.sphere(PEARL, 0, 0, 25.28, 1.09, 1.09, 0.48, 16)
    # Two green marble columns between vestibule and ambulatory.
    for side in (-1, 1):
        f.cylinder(GRN, side * 2.7, -16.4, 3, 0.57, 0.50, 5.34, n=16, solid=True)
        f.cylinder(GILT, side * 2.7, -16.4, 8.02, 0.50, 0.70, 0.36, n=16)


def _low_roof(f, h):
    # Octagonal drum with longer cardinal faces and four Diocletian windows.
    ap, half = 15.8, 8.34
    diagonal = (ap - half) * sqrt(2)
    for i in range(8):
        v, width = (ap, 2 * half) if i % 2 == 0 else ((ap + half) / sqrt(2), diagonal)
        g = f.wall(0, 0, 0, i * pi / 4).wall(0, -v, 0)
        g.b(STONE, 0, 0.22, (h + 29.34) * 0.5, width, 0.45, 29.34 - h, True)
        if i % 2 == 0:
            _arch(g, 0, -0.038, h + 0.53, 6.77, 0.52, GLASS, LIGHT, 32, leaded=True)
            g.b(LIGHT, 0, -0.15, h + 0.42, 14.71, 0.42, 0.23)
            for u in (-0.4, 0, 0.4):
                g.b(STONE, u, -0.18, h + 7.54, 0.33, 0.41, 0.86)
        for level, thickness, depth, m in [
            (28.12, 0.16, 0.34, SHADE),
            (28.44, 0.47, 0.43, STONE),
            (28.74, 0.18, 0.64, LIGHT),
            (29.32, 0.31, 1.11, LIGHT),
            (29.67, 0.39, 0.72, SHADE),
            (30.05, 0.47, 0.87, STONE),
        ]:
            g.b(m, 0, 0.07, level, width + 0.42 * depth, depth, thickness)
        count = int(width / 0.69)
        for j in range(count):
            u = width * ((j + 0.5) / count - 0.5)
            g.b(STONE, u, -0.07, 28.99, 0.28, 0.92, 0.35)
            if j % 2 == 0:
                if i in (0, 1, 7):
                    _palmette(g, u, -0.386, 30.247, 0.511, STONE, 5)
                else:
                    g.t(
                        STONE,
                        (u - 0.213, -0.321, 30.25),
                        (u + 0.213, -0.321, 30.25),
                        (u, -0.321, 30.675),
                    )
        _ashlar(g, 0, -0.013, h + 0.015, width - 0.055, 8.91, 2.325, 0.744)
        g.b(SHADE, 0, -0.271, 29.608, width + 0.281, 0.279, 0.102)
        g.b(BRONZE, 0, -0.337, 30.132, width + 0.238, 0.105, 0.055)
        if i % 2 == 0:
            for j in (-4, -2, 0, 2, 4):
                u = j * 6.77 / 6
                height = sqrt(6.77**2 - u * u)
                g.b(STONE, u, -0.089, h + 0.53 + height * 0.5, 0.242, 0.265, height)
            for j in range(-12, 13):
                u = j * 6.77 / 13
                height = sqrt(6.77**2 - u * u)
                g.panel(BRONZE, u, -0.061, h + 0.53 + height * 0.5, 0.044, height)
        # Fine metal rail just inside the octagonal gutter parapet.
        g.b(DARK, 0, 0.079, 31.437, width - 0.012, 0.037, 0.036)
        for j in range(10):
            g.b(BRONZE, (j - 4.5) * width / 10, 0.079, 30.864, 0.035, 0.037, 1.144)
    # Octagonal coping closes the drum around a genuinely circular springing.
    # Use the wall polygon itself to avoid a protruding disk beneath the skyline.
    for i in range(8):
        v, width = (ap, 2 * half) if i % 2 == 0 else ((ap + half) / sqrt(2), diagonal)
        g = f.wall(0, 0, 0, i * pi / 4)
        g.t(SHADE, (-width / 2, -v, 30.189), (width / 2, -v, 30.189), (0, 0, 30.189))
    _lathe(
        f,
        [
            (15.731, 30.096),
            (15.772, 30.459),
            (15.672, 30.511),
            (15.612, 30.856),
            (15.562, 30.914),
            (15.55, 31.694),
            (15.568, 31.863),
        ],
        (STONE, SHADE, STONE, LIGHT, SHADE, STONE),
        96,
    )
    # Staggered joints follow latitude on the masonry cap. Each course walks a
    # constant angular interval so the last stone does not become a flat disc.
    radius, z0, top = 15.56, 31.83, 41.0
    sphere_r = (radius**2 + (top - z0) ** 2) / (2 * (top - z0))
    zc = top - sphere_r
    from math import asin

    start = asin(radius / sphere_r)
    bands = 26

    def elevation(a):
        return sphere_r * sin(a), zc + sphere_r * cos(a)

    for j in range(bands):
        a = start * (1 - j / bands)
        b = start * (1 - (j + 1) / bands)
        joint = a - 0.0017
        r0, h0 = elevation(a)
        r1, h1 = elevation(joint)
        r2, h2 = elevation(b)
        _lathe(
            f,
            [(r0, h0), (r1, h1), (r2, h2)],
            (ASH, SHADE if j in (0, 2) else STONE),
            96,
            solid=True,
        )
        if j == bands - 1:
            continue
        # A narrow joint is inset on every other chord of the latitude ring.
        for jx in range(j % 2, 96, 2 if j < 19 else 4):
            t = tau * jx / 96

            def seam(r, z, k, t=t):
                d = 0.016 / r
                return (
                    (r + 0.004) * cos(t + k * d),
                    (r + 0.004) * sin(t + k * d),
                    z + 0.003,
                )

            f.q(
                ASH,
                seam(r1, h1, -1),
                seam(r1, h1, 1),
                seam(r2, h2, 1),
                seam(r2, h2, -1),
            )


def _ashlar(f, x, y, base, width, height, span=1.78, course=0.695):
    """Staggered flush stone joints. Actual openings project ahead of these lines."""
    count = max(1, round(height / course))
    pitch = height / count
    for j in range(count):
        z = base + j * pitch
        f.panel(SHADE, x, y, z, width, 0.015)
        f.panel(LIGHT, x, y, z - 0.012, width, 0.007)
        u = x - width / 2 + (0.27 if j % 2 else 0.77) * span
        while u < x + width / 2:
            f.panel(SHADE, u, y, z + pitch * 0.5, 0.012, pitch - 0.028)
            u += span


def _low_wings(root):
    for s in (-1, 1):
        # Side wings and their engaged piers. Keep the original interior envelope.
        f = root.wall(25.525 * s, -17, 0)
        f.b(STONE, 0, -0.245, 9.48, 8.66, 0.334, 18.98)
        _ashlar(f, 0, -0.415, 0.04, 8.60, 18.96)
        for level, height, depth, m in [
            (0.43, 0.8, 0.51, ASH),
            (2.48, 0.33, 0.61, SHADE),
            (2.72, 0.19, 0.68, STONE),
            (12.46, 0.19, 0.61, STONE),
            (12.67, 0.15, 0.65, LIGHT),
            (13.70, 0.17, 0.61, SHADE),
            (13.92, 0.19, 0.82, LIGHT),
            (14.17, 0.23, 0.76, STONE),
            (18.15, 0.135, 0.64, SHADE),
            (18.54, 0.25, 0.88, LIGHT),
            (18.79, 0.25, 0.79, STONE),
            (19.03, 0.265, 0.63, SHADE),
        ]:
            f.b(m, 0, -depth * 0.5, level, 8.77, depth, height)
        for i in range(26):
            f.b(STONE, (i - 12.5) * 0.335, -0.62, 18.32, 0.193, 0.316, 0.201)
        for i in range(12):
            _palmette(f, (i - 5.5) * 0.731, -0.55, 19.125, 0.446, STONE, 5)
        for t in (-1, 1):
            u = t * 3.65
            f.b(STONE, u, -0.49, 7.61, 0.83, 0.46, 9.68)
            f.b(LIGHT, u, -0.53, 12.22, 1.05, 0.57, 0.31)
            f.b(SHADE, u, -0.53, 3.12, 1.02, 0.61, 0.587)
        for z, h, w in [(4.49, 2.60, 1.85), (9.84, 2.29, 1.92), (16.15, 1.94, 1.24)]:
            _window(f, 0, -0.449, z, w, h, 1, 2, GLASS, SHADE)
            for t in (-1, 1):
                f.b(STONE, t * (w * 0.5 + 0.19), -0.565, z, 0.28, 0.36, h + 0.43)
                f.b(SHADE, t * (w * 0.5 + 0.079), -0.661, z, 0.036, 0.071, h + 0.07)
            f.b(STONE, 0, -0.59, z + h * 0.5 + 0.211, w + 0.72, 0.45, 0.29)
            f.b(LIGHT, 0, -0.62, z + h * 0.5 + 0.398, w + 1.02, 0.62, 0.127)
            f.b(LIGHT, 0, -0.619, z - h * 0.5 - 0.151, w + 0.89, 0.453, 0.135)
            if z < 6:
                f.b(SHADE, 0, -0.58, z + h * 0.5 + 0.75, w + 0.79, 0.445, 0.56)
                f.b(STONE, 0, -0.6, z + h * 0.5 + 1.02, w + 0.86, 0.517, 0.21)
                f.b(LIGHT, 0, -0.615, z + h * 0.5 + 1.159, w + 1.09, 0.608, 0.116)
        # Cornices return along the four-metre wall, then turn the diagonal.
        corner = root.wall(17.2 * s, -23, 0, pi / 2 * s)
        diagonal = root.wall(19.2 * s, -19, 0, pi / 4 * s)
        for g, w in ((corner, 4.0), (diagonal, 5.657)):
            for z, d, h, m in [
                (2.55, 0.42, 0.33, STONE),
                (13.83, 0.61, 0.23, LIGHT),
                (18.16, 0.54, 0.17, SHADE),
                (18.55, 0.82, 0.24, STONE),
                (18.81, 0.7, 0.21, LIGHT),
            ]:
                g.b(m, 0, -d * 0.5, z, w + 0.34, d, h)
        # Side pilasters outline the outermost bays beyond the portico.
        p = root.wall(s * 16.39, -25, 0)
        p.b(STONE, 0, -0.4, 8.45, 1.62, 0.55, 10.51)
        p.b(STONE, 0, -0.39, 1.61, 1.66, 0.64, 3.23)
        for z, h, d, m in [
            (2.94, 0.29, 0.95, SHADE),
            (3.17, 0.19, 1, LIGHT),
            (13.41, 0.19, 0.87, SHADE),
            (13.59, 0.24, 1.04, LIGHT),
            (13.87, 0.32, 1.12, STONE),
        ]:
            p.b(m, 0, -d * 0.5, z, 1.91, d, h)
        _ashlar(p, 0, -0.68, 3.31, 1.60, 9.97, 2.37)

    # Across the whole south arm is a shallow parapet with a floral crest.
    g = root.wall(0, -25, 0)
    g.b(STONE, 0, -0.331, 16.42, 34.42, 0.67, 4.89)
    _ashlar(g, 0, -0.671, 14, 34.4, 4.82)
    for z, h, d, m in [
        (14.16, 0.24, 0.96, LIGHT),
        (17.91, 0.116, 0.84, SHADE),
        (18.29, 0.18, 1.15, STONE),
        (18.46, 0.184, 1.28, LIGHT),
        (18.77, 0.421, 0.76, SHADE),
        (19.06, 0.199, 0.81, STONE),
    ]:
        g.b(m, 0, -d * 0.5, z, 34.551, d, h)
    for s in (-1, 1):
        for j in range(10):
            g.b(STONE, s * (14.745 + 0.265 * j), -0.817, 18.092, 0.164, 0.372, 0.244)
        for j in range(5):
            _palmette(g, s * (14.565 + 0.627 * j), -0.71, 19.14, 0.472)


def _coffers(f):
    # Shallow coffers underneath the portico, between the pilasters and columns.
    for j in range(-4, 5):
        for y in (-1.34, -3.18):
            x = j * 3.02
            f.b(SHADE, x, y, 13.712, 2.62, 1.592, 0.049)
            f.b(STONE, x, y, 13.679, 2.35, 1.33, 0.03)
            for s in (-1, 1):
                f.b(LIGHT, x + 1.306 * s, y, 13.651, 0.116, 1.729, 0.182)
                f.b(LIGHT, x, y + 0.811 * s, 13.651, 2.622, 0.118, 0.182)
            f.cylinder(SHADE, x, y, 13.572, 0.208, 0.282, 0.091, 12)
            f.cylinder(STONE, x, y, 13.526, 0.102, 0.166, 0.052, 10)


def _portal(f):
    """Deep paneled bronze entry doors with a clear passage between open leaves."""
    _coffers(f)
    # The painted-bronze outer frame and paired lower lights.
    f.b(DARK, 0, -0.357, 8.508, 4.68, 0.29, 4.017)
    for s in (-1, 1):
        x = 0.988 * s
        f.b(BRONZE, x, -0.509, 8.472, 1.93, 0.055, 3.757)
        for z, h in [(7.06, 0.57), (9.993, 0.49)]:
            f.b(DARK, x, -0.562, z, 1.631, 0.051, h)
            f.b(BRONZE, x, -0.596, z, 1.531, 0.053, h - 0.121)
        f.b(DARK, x, -0.556, 8.517, 1.12, 0.062, 2.121)
        f.panel(BLUE, x, -0.596, 8.517, 0.966, 1.98)
        f.panel(GLASS, x, -0.605, 8.741, 0.946, 1.481)
        for dx in (-0.46, 0.46):
            f.b(BRONZE, x + dx, -0.613, 8.517, 0.055, 0.045, 2.002)
        f.b(STONE, s * 2.485, -0.543, 6.84, 0.157, 0.242, 7.62)
        f.b(LIGHT, s * 2.966, -0.531, 6.84, 0.111, 0.281, 7.62)
        # Door leaves are shown open against the inside of each jamb.
        k = f.wall(s * 2.232, -0.30, 3, s * pi / 2)
        k.b(DARK, 0.931, 0, 1.734, 1.884, 0.116, 3.461)
        for face in (-1, 1):
            door = k.wall(0.931, 0, 0, pi if face < 0 else 0)
            door.panel(GLASS, 0, -0.061, 1.958, 1.343, 2.25)
            for u in (-0.713, 0.713):
                door.b(BRONZE, u, -0.082, 1.949, 0.113, 0.088, 2.52)
            for z in (0.73, 3.152):
                door.b(BRONZE, 0, -0.084, z, 1.532, 0.086, 0.127)
            door.b(BRONZE, 0, -0.086, 0.163, 1.772, 0.074, 0.285)
            for j in range(3):
                door.b(BRONZE, (j - 1) * 0.52, -0.079, 0.488, 0.463, 0.072, 0.227)
            u = s * face * 0.816
            door.r(GILT, (u, -0.195, 0.969), (u, -0.195, 1.596), 0.026, 10)
            for z in (0.989, 1.57):
                door.r(GILT, (u, -0.079, z), (u, -0.194, z), 0.035, 8)
        # Bronze dedication tablets and discrete corner pins.
        f.b(BRONZE, s * 3.69, -0.31, 4.52, 0.723, 0.191, 0.483)
        f.panel(DARK, s * 3.69, -0.413, 4.52, 0.666, 0.424)
        for j in range(6):
            f.panel(
                RIDGE,
                3.69 * s,
                -0.425,
                4.644 - j * 0.045,
                0.392 if j == 0 else 0.535,
                0.009,
            )
    for z, h, d, m in [
        (6.521, 0.12, 0.668, DARK),
        (10.394, 0.149, 0.708, SHADE),
        (10.71, 0.305, 0.823, STONE),
        (10.989, 0.211, 0.923, LIGHT),
    ]:
        f.b(m, 0, -d * 0.5, z, 5.973, d, h)
    for j in range(23):
        f.b(STONE, 0.229 * (j - 11), -0.698, 10.513, 0.131, 0.192, 0.125)
    f.b(INK, 0, -0.37, 12.402, 4.931, 0.235, 2.731)
    for j in range(-7, 8):
        x = 0.313 * j
        f.panel(GLASS, x, -0.49, 12.728, 0.263, 1.742)
        f.b(BRONZE, x, -0.521, 12.728, 0.053, 0.054, 1.747)
    for z in (12.087, 12.65, 13.209):
        f.b(BRONZE, 0, -0.531, z, 4.821, 0.055, 0.063)
    for s in (-1, 1):
        for j in range(2):
            center = s * (0.448 + 1.127 * j)
            path = []
            for i in range(34):
                a = i * 0.29
                r = 0.367 - 0.0094 * i
                path.append((center + s * cos(a) * r, 11.531 + r * sin(a)))
            _ribbon(f, path, -0.713, 0.086, STONE)
        _ribbon(
            f,
            [
                (s * 0.42, 11.88),
                (s * 0.753, 11.826),
                (s * 1.281, 11.319),
                (s * 1.636, 11.187),
            ],
            -0.733,
            0.096,
            STONE,
        )
    _palmette(f, 0, -0.661, 11.642, 0.561, LIGHT)


def _laurel(f, x, y, z, r):
    # Raised leaves around the end medallions flanking the two dates.
    for j in range(21):
        a = tau * j / 21
        b = a + 0.42
        p = (x + r * cos(a), y, z + r * sin(a))
        t = (x + r * cos(b), y - 0.02, z + r * sin(b))
        v = (x + r * cos(a + 0.213), y - 0.062, z + r * sin(a + 0.213))
        for s in (-1, 1):
            edge = (
                x + (r + s * 0.083) * cos(a + 0.214),
                y - 0.008,
                z + (r + s * 0.083) * sin(a + 0.214),
            )
            f.t(SHADE if s < 0 else STONE, *[p, edge, v][::s])
            f.t(STONE if s < 0 else ASH, *[v, edge, t][::s])


def _portico_trim(f):
    for z, depth, width, h, m in [
        (13.762, 5.585, 30.844, 0.071, LIGHT),
        (13.952, 5.57, 30.78, 0.058, SHADE),
        (14.212, 5.693, 30.937, 0.062, STONE),
        (14.385, 5.812, 31.099, 0.053, LIGHT),
        (14.483, 5.873, 31.18, 0.102, BRONZE),
        (14.555, 5.816, 31.121, 0.049, LIGHT),
        (15.512, 5.837, 31.171, 0.076, SHADE),
        (15.616, 5.936, 31.283, 0.069, BRONZE),
        (15.843, 6.092, 31.59, 0.076, SHADE),
        (16.132, 6.28, 31.974, 0.091, SHADE),
        (16.386, 6.042, 31.671, 0.109, LIGHT),
        (16.461, 5.779, 31.108, 0.063, SHADE),
        (18.686, 5.63, 30.682, 0.102, BRONZE),
        (18.74, 5.747, 30.797, 0.057, SHADE),
        (19.215, 5.68, 30.74, 0.072, STONE),
    ]:
        f.b(m, 0, -depth + 0.179, z, width, 0.358, h)
    for j in range(117):
        x = (j - 58) * 0.264
        f.t(
            SHADE,
            (x - 0.097, -5.947, 15.646),
            (x, -6.014, 15.566),
            (x + 0.097, -5.947, 15.646),
        )
        f.t(
            STONE,
            (x - 0.073, -5.88, 14.518),
            (x, -5.91, 14.427),
            (x + 0.073, -5.88, 14.518),
        )
    for j in range(-7, 8):
        f.panel(SHADE, j * 2.049, -5.726, 15.024, 0.016, 0.935)
    _ashlar(f, 0, -5.434, 16.49, 28.42, 2.102, 3.2, 0.72)
    for s in (-1, 1):
        for x in (11.243, 14.666):
            _laurel(f, s * x, -5.817, 15.066, 0.351)
        f.b(STONE, s * 14.523, -5.562, 18.606, 1.255, 0.767, 0.22)
        f.b(SHADE, s * 14.523, -5.579, 18.451, 1.103, 0.676, 0.101)
        f.b(STONE, s * 14.523, -5.461, 17.472, 1.024, 0.688, 1.918)


def low(x, y, z, w, d, h):
    """Low Memorial Library. Origin at the centre of the upper terrace."""
    root = Frame(x, y, z)
    f = root.wall(0, -d * 0.5 + 5, 0)
    # Stylobate meets the stairs at y=71.5 and the entrance at y=77.
    f.b(ASH, 0, -2.75, 1.5, 32.21, 5.5, 3, True)
    for level, t, m in ((0.32, 0.36, SHADE), (2.51, 0.21, STONE), (2.86, 0.27, LIGHT)):
        f.b(m, 0, -2.77, level, 32.48, 5.53, t)
    f.b(STONE, 0, -0.115, 11.53, 34.3, 0.23, 9.05)
    for side in (-1, 1):
        f.b(STONE, side * 9.73, -0.12, 4.97, 14.85, 0.24, 4.19)
        for u in (6, 9, 12):
            for level in (5.57, 11.016):
                _window(
                    f,
                    side * u,
                    -0.26,
                    level,
                    1.31,
                    3.12 if level < 7 else 2.56,
                    1,
                    2,
                    GLASS,
                    SHADE,
                )
                x = side * u
                f.b(ASH, x, -0.339, level - 0.754, 0.047, 0.099, 1.247)
                f.b(BRONZE, x, -0.378, level + 0.06, 1.328, 0.135, 0.076)
                top = level + (1.128 if level < 7 else 0.967)
                f.b(DARK, x, -0.427, top, 0.802, 0.264, 0.436)
                f.panel(ASH, x, -0.566, top, 0.741, 0.402)
                for j in range(6):
                    f.panel(DARK, x, -0.575, top + (j - 2.5) * 0.054, 0.649, 0.032)
        for u in (4.5, 7.5, 10.5, 13.5, 16.5):
            f.b(STONE, side * u, -0.23, 8.43, 1.063, 0.35, 10.73)
            f.b(STONE, side * u, -0.308, 3.341, 1.282, 0.453, 0.666)
            f.b(LIGHT, side * u, -0.319, 13.442, 1.363, 0.468, 0.196)
            for j in range(1, 10):
                f.panel(SHADE, side * u, -0.41, 3.4 + j, 1.059, 0.014)
        f.b(LIGHT, side * 2.77, -0.36, 6.84, 0.49, 0.54, 7.63)
        f.b(BRONZE, side * 2.38, -0.43, 5.08, 0.13, 0.31, 4.16)
        f.b(SHADE, side * 15.46, -2.83, 8.33, 0.95, 5.61, 10.74, True)
        f.b(STONE, side * 15.46, -5.73, 8.33, 1.15, 0.25, 10.59)
        f.b(STONE, side * 15.46, -5.5, 13.61, 1.47, 0.87, 0.49)
        # Bronze lamps flanking the upper flight.
        f.b(ASH, side * 15.48, -6.71, 2.08, 2.51, 2.61, 4.16, True)
        f.b(SHADE, side * 15.48, -6.71, 2.51, 2.64, 2.73, 2.816)
        f.b(STONE, side * 15.48, -6.71, 3.902, 2.748, 2.851, 0.191)
        f.b(LIGHT, side * 15.48, -6.71, 4.016, 2.865, 2.921, 0.108)
        f.b(STONE, side * 15.48, -6.71, 1.186, 2.794, 2.821, 0.491)
        for dz in (1.565, 2.687, 3.736):
            f.b(ASH, side * 15.48, -6.71, dz, 2.651, 2.751, 0.024)
        f.b(LIGHT, side * 15.48, -6.71, 4.12, 2.68, 2.75, 0.19)
        _lamp(f, side * 15.48, -6.71, 4.18, 4.34)
    _portal(f)
    _low_wings(root)
    _portico_trim(f)
    for s in (-1, 1):
        _ashlar(f, s * 9.79, -0.245, 3.05, 14.601, 4.045)
        _ashlar(f, s * 9.79, -0.235, 7.095, 14.602, 6.61)
    for j in range(10):
        _ionic(f, (j - 4.5) * 3.02, -4.59, 3, 10.76, 0.61)
    # Ionic entablature. The thin edge courses cast the strongest shadows.
    for level, t, width, depth, m in [
        (13.85, 0.24, 30.53, 5.49, STONE),
        (14.08, 0.22, 30.8, 5.62, LIGHT),
        (14.29, 0.22, 31.0, 5.75, STONE),
        (14.46, 0.16, 31.15, 5.84, SHADE),
        (15.04, 1.04, 30.93, 5.72, STONE),
        (15.64, 0.19, 31.24, 5.93, BRONZE),
        (15.99, 0.28, 31.81, 6.19, LIGHT),
        (16.24, 0.23, 32, 6.25, STONE),
        (17.58, 2.49, 30.55, 5.43, STONE),
        (18.86, 0.18, 30.91, 5.73, LIGHT),
        (19.08, 0.3, 30.6, 5.49, SHADE),
    ]:
        f.b(m, 0, -depth * 0.5, level, width, depth, t)
    for i in range(61):
        f.b(STONE, (i - 30) * 0.51, -5.89, 15.77, 0.28, 0.37, 0.26)
    _text(
        f, "THE · LIBRARY · OF · COLUMBIA · UNIVERSITY", 0, -5.739, 15.04, 18.92, 0.614
    )
    for side, num in ((-1, "MDCCLIV"), (1, "MDCCCXCVII")):
        _text(f, num, side * 12.94, -5.739, 15.03, 2.58, 0.37)
        for u in (11.25, 14.66):
            _arch(f, side * u, -5.75, 15.08, 0.32, 0.092, STONE, BRONZE, 12, True)
        f.b(LIGHT, side * 14.48, -5.49, 17.58, 0.68, 0.53, 2.46)
    # Incised lines on the upper attic panel follow the original alignment.
    for j, (line, width) in enumerate(
        [
            ("KING'S COLLEGE FOUNDED IN THE PROVINCE OF NEW YORK", 20.0),
            ("BY ROYAL CHARTER IN THE REIGN OF GEORGE II", 14.6),
            (
                "PERPETUATED AS COLUMBIA COLLEGE BY THE PEOPLE OF THE STATE OF NEW YORK",
                21.3,
            ),
            (
                "WHEN THEY BECAME FREE AND INDEPENDENT - MAINTAINED AND CHERISHED FROM GENERATION TO GENERATION",
                25.8,
            ),
            (
                "FOR THE ADVANCEMENT OF THE PUBLIC GOOD AND THE GLORY OF ALMIGHTY GOD",
                19.2,
            ),
        ]
    ):
        _text(
            f, line, 0, -5.449, 18.291 - 0.389 * j, width, 0.255 if j else 0.331, BRONZE
        )
    _low_roof(root, h)
    _rotunda(root, h)


def butler(x, y, z, w, d, h):
    """Butler Library, viewed from South Field. Above the door lies the piano nobile."""
    f = Frame(x, y + d / 2, z, pi)
    # The street level is faced in stone. Its central opening stays traversable.
    f.b(STONE, 0, -1.48, 5.235, 59, 2.96, 3.47, True)
    f.b(STONE, 0, -0.11, 5.18, w, 0.22, 3.36)
    for side in (-1, 1):
        f.b(STONE, side * 15.90, -1.48, 1.75, 27.18, 2.96, 3.5, True)
        f.b(SHADE, side * 15.90, -1.54, 0.54, 27.18, 3.08, 1.06)
        f.b(LIGHT, side * 15.90, -1.54, 1.11, 27.18, 3.12, 0.19)
        f.b(STONE, side * 34.75, -0.134, 1.76, 10.5, 0.27, 3.52)
        f.b(SHADE, side * 34.75, -0.15, 0.56, 10.5, 0.33, 1.12)
        _window(f, side * 34.64, -0.329, 3.2, 1.54, 2.64, 1, 2)
        for i in range(2, 8):
            pos = side * 3.64 * i
            _window(f, pos, -2.993, 3.27, 1.52, 2.66, 1, 2, BLUE if i % 3 else GLASS)
        for i in range(2, 9):
            f.b(SHADE, side * 3.41 * i, -2.99, 5.87, 0.87, 0.12, 0.31)
        # Bronze lantern on a slender bracket.
        u = side * 3.74
        f.b(DARK, u, -3.04, 3.14, 0.18, 0.14, 2.8)
        f.b(DARK, u, -3.42, 3.43, 0.18, 0.77, 0.18)
        f.b(DARK, u, -3.64, 4.41, 0.61, 0.61, 1.38)
        f.panel(PEARL, u, -3.955, 4.41, 0.38, 0.95)
        f.cylinder(BRONZE, u, -3.64, 5.09, 0.5, 0.065, 0.48, 6)
        f.cylinder(BRONZE, u, -3.64, 3.1, 0.095, 0.45, 0.63, 6)
        # Architrave and projecting entrance surround.
        f.b(LIGHT, side * 2.53, -3.14, 2.47, 0.44, 0.62, 4.94)
        f.b(BRONZE, side * 2.31, -3.08, 1.75, 0.09, 0.37, 3.5)
        # Brick end bays with inset Palladian openings.
        wing = f.wall(side * 34.75, 0, 0)
        wing.b(BRICK, 0, -0.154, 12.86, 10.47, 0.31, 12.81)
        for u in (-4.59, -1.87, 1.87, 4.59):
            wing.b(STONE, u, -0.22, 12.34, 0.67, 0.37, 10.89)
        wing.b(STONE, 0, -0.26, 15.69, 9.58, 0.43, 0.49)
        wing.b(STONE, 0, -0.35, 9.9, 3.66, 0.28, 0.77)
        _window(wing, 0, -0.339, 8.41, 2.65, 2.26, 3, 1)
        _window(wing, 0, -0.339, 11.44, 2.65, 2.32, 3, 1, BLUE)
        _arch(wing, 0, -0.411, 12.71, 1.43, 0.34, GLASS, LIGHT, 16, leaded=True)
        wing.b(LIGHT, 0, -0.48, 14.28, 0.31, 0.31, 0.74)
        for u in (-0.84, 0.84):
            _window(wing, u, -0.33, 17.12, 1.13, 1.91, 1, 2)
        # The solid pilasters at the outer ends of the column screen.
        f.b(STONE, side * 28.41, -1.46, 12.15, 2.17, 2.92, 10.78, True)
        f.b(LIGHT, side * 28.41, -1.52, 16.97, 2.51, 3.1, 0.56)
        f.b(SHADE, side * 28.41, -1.52, 7.21, 2.51, 3.1, 0.44)
    f.panel(DARK, 0, -3.034, 4.22, 4.48, 1.42)
    for i in range(7):
        f.panel(BLUE, (i - 3) * 0.62, -3.05, 4.22, 0.52, 1.15)
    f.b(LIGHT, 0, -3.11, 5.09, 5.99, 0.86, 0.28)
    f.b(SHADE, 0, -3.04, 5.38, 5.61, 0.62, 0.31)
    f.b(STONE, 0, -0.21, 6.77, w, 0.62, 0.37)
    f.b(LIGHT, 0, -1.58, 6.86, 59.34, 3.16, 0.34)
    # Steel and leaded glass, fifteen bays screened by fourteen columns.
    for i in range(-7, 8):
        u = i * 3.61
        f.b(STONE, u, -0.17, 12.26, 3.61, 0.33, 10.52)
        _window(f, u, -0.36, 12.89, 3.14, 7.92, 5, 12, GLASS if i % 3 else BLUE, SHADE)
        f.panel(BRONZE, u, -0.419, 7.96, 1.14, 1.29)
        f.panel(DARK, u, -0.43, 7.96, 0.96, 1.1)
        for k in range(-2, 3):
            f.panel(SHADE, u + k * 0.19, -0.44, 7.96, 0.037, 1.11)
    for i in range(14):
        _ionic(f, (i - 6.5) * 3.61, -2.02, 7.03, 10.30, 0.673)
    for level, t, width, depth, m in [
        (17.56, 0.51, 59.23, 3.06, STONE),
        (17.89, 0.16, 59.38, 3.12, LIGHT),
        (18.06, 0.17, 59.52, 3.29, SHADE),
        (18.72, 1.17, 59.11, 3.14, STONE),
        (19.44, 0.27, 59.58, 3.36, LIGHT),
        (19.68, 0.25, 59.67, 3.51, STONE),
        (19.89, 0.2, 59.28, 3.27, SHADE),
    ]:
        f.b(m, 0, -depth * 0.5, level, width, depth, t)
    _text(
        f,
        "HOMER · HERODOTUS · SOPHOCLES · PLATO · ARISTOTLE · DEMOSTHENES · CICERO · VERGIL",
        0,
        -3.166,
        18.72,
        45.97,
        0.702,
        DARK,
        6,
    )
    for side in (-1, 1):
        _arch(f, side * 28.15, -3.181, 18.71, 0.37, 0.16, STONE, SHADE, 16, True)
        f.b(STONE, side * 34.75, -0.27, 19.17, 10.5, 0.79, 1.54)
        f.b(LIGHT, side * 34.75, -0.42, 19.74, 10.5, 0.93, 0.22)
    # Two setbacks recede before the tall stack tower. Align each bay with the
    # actual scene's slabs at 20, 23.42, 26.84, 30.26, 33.68 and 37.1 m.
    for j, (front, width, bays, base, top) in enumerate(
        [
            (0.34, 57.35, 15, 20, 23.42),
            (2.97, 55.87, 15, 23.42, 26.84),
            (6.63, 49.26, 13, 26.84, 30.26),
            (9, 46.0, 13, 30.26, 33.68),
            (9, 46.0, 13, 33.68, h),
        ]
    ):
        center = 0.5 * (base + top)
        if j < 3:
            f.b(
                STONE,
                0,
                (front + 9.0) * 0.5,
                center,
                width,
                9.0 - front,
                top - base,
                True,
            )
        else:
            f.b(SHADE, 0, front - 0.085, center, width, 0.17, top - base)
        for k in range(bays):
            u = (k - (bays - 1) / 2) * (width - 2.51) / bays
            _window(
                f,
                u,
                front - 0.209,
                center,
                1.21 if j else 1.37,
                1.56 if j else 2.31,
                2 if j else 1,
                2,
                GLASS if (k + j) % 3 else BLUE,
            )
            if j == 0:
                f.panel(SHADE, u + 1.66, front - 0.08, center, 0.072, top - base)
        f.b(SHADE, 0, front - 0.071, top - 0.21, width + 0.38, 0.53, 0.37)
        f.b(LIGHT, 0, front - 0.19, top - 0.03, width + 0.74, 0.76, 0.16)
        if j in (1, 4):
            f.b(CERAMIC, 0, front - 0.25, top + 0.15, width + 0.87, 0.91, 0.21)
            for i in range(33):
                f.b(
                    VERDIGRIS,
                    (i - 16) * (width / 32),
                    front - 0.32,
                    top + 0.29,
                    0.27,
                    0.43,
                    0.32,
                )
    for side in (-1, 1):
        f.b(VERDIGRIS, side * 22.87, 25, h + 0.12, 0.43, 32, 0.32)
        f.b(STONE, side * 14.26, 29.41, h + 0.8, 5.67, 7, 1.61, True)
        f.b(SHADE, side * 14.26, 29.41, h + 1.70, 5.93, 7.31, 0.22)


def _chapel_gallery(f):
    """The longitudinal opening on level 2 meets the round crossing at +/-3.61 m."""

    def rail(frame, length):
        frame.b(STONE, 0, 0, 4.67, length, 0.24, 0.34, True)
        frame.b(SHADE, 0, 0, 5.51, length, 0.22, 0.17, True)
        count = max(2, round(length / 0.36))
        for i in range(count):
            frame.b(
                LIGHT, length * ((i + 0.5) / count - 0.5), 0, 5.13, 0.109, 0.176, 0.65
            )

    for s in (-1, 1):
        rail(f.wall(0, s * 14.04, 0), 12.12)
        for sign in (-1, 1):
            rail(f.wall(sign * 6.04, s * 8.84, 0, pi / 2), 10.46)
        for i in range(6):
            t = (i - 2.5) * 0.176
            rail(f.wall(7.07 * s * cos(t), 7.07 * s * sin(t), 0, pi / 2 + t), 1.25)
        # Slender brick supports to either side of the pews.
        for v in (-13.72, -9.26, -4.8, 4.8, 9.26, 13.72):
            f.cylinder(CLAY, s * 5.97, v, 0, 0.298, 0.293, 8.45, 12, True)
            for level in (0.12, 3.67, 8.03):
                f.b(STONE, s * 5.97, v, level, 0.78, 0.78, 0.24)
    # Two shallow, brick barrel vaults. Each strip follows the curve of the nave.
    for s in (-1, 1):

        def pt(a, v, scale=1):
            return 6.05 * cos(a) * scale, v, 8.26 + 4.6 * sin(a) * scale

        start, end = sorted([s * 4.68, s * 14.02])
        for j in range(30):
            a, b = j * pi / 30, (j + 1) * pi / 30
            f.q(
                CLAY if j % 3 else BRICK,
                pt(a, start),
                pt(b, start),
                pt(b, end),
                pt(a, end),
            )
            for axis in (start, (start + end) / 2, end - 0.23):
                f.q(
                    STONE,
                    pt(a, axis, 0.968),
                    pt(b, axis, 0.968),
                    pt(b, axis + 0.21, 0.968),
                    pt(a, axis + 0.21, 0.968),
                )
        # Spandrels between the vault and its gallery.
        for sign in (-1, 1):
            f.b(BRICK, 6.08 * sign, (start + end) * 0.5, 6.98, 0.25, end - start, 2.72)
            for v in (s * 6.91, s * 11.36):
                g = f.wall(6.08 * sign, v, 0, -pi / 2 * sign)
                g.panel(CLAY, 0, -0.16, 6.76, 3.86, 1.86)
                _arch(g, 0, -0.19, 6.48, 1.21, 0.135, WOOD, CLAY, 16)
                for j in range(13):
                    u = (j - 6) * 0.167
                    g.panel(GILT, u, -0.208, 6.26, 0.104, 1.28)
                    g.panel(
                        GILT,
                        u,
                        -0.208,
                        6.851 - 0.19 * abs(u),
                        0.104,
                        1.49 - 0.48 * abs(u),
                    )
        # Crossing arches and stone ribs, open underneath to retain sightlines.
        for j in range(20):
            a, b = pi * j / 20, pi * (j + 1) / 20
            v = 4.83 * s
            for t in (v - 0.24, v + 0.24):
                f.q(
                    STONE,
                    pt(a, t, 0.935),
                    pt(b, t, 0.935),
                    pt(b, t, 1.04),
                    pt(a, t, 1.04),
                )
            f.q(
                CLAY,
                pt(a, v - 0.24, 0.935),
                pt(b, v - 0.24, 0.935),
                pt(b, v + 0.24, 0.935),
                pt(a, v + 0.24, 0.935),
            )
        for u in (-4.68, 4.68):
            for v in (s * 6.91, s * 11.36):
                f.r(BRONZE, (u, v, 6.15), (u, v, 10.99), 0.02, 5)
                f.cylinder(BRONZE, u, v, 5.92, 0.42, 0.09, 0.28, 10)
                f.cylinder(PEARL, u, v, 5.39, 0.25, 0.29, 0.55, 10)
                f.cylinder(BRONZE, u, v, 5.28, 0.19, 0.302, 0.14, 10)
    # A compact mosaic interpretation of the three chancel windows.
    f.b(BRICK, 0, 13.82, 6.69, 11.80, 0.31, 13.38, True)
    for u in (-2.82, 0, 2.82):
        g = f.wall(u, 13.61, 0)
        g.b(WOOD, 0, 0, 5.15, 2.41, 0.14, 6.08)
        g.panel(GLASS, 0, -0.086, 5.15, 2.14, 5.92)
        _arch(g, 0, -0.096, 8.09, 1.08, 0.135, BLUE, STONE, 18)
        for a in range(5):
            for b in range(11):
                m = (SKY, CERAMIC, BRICK, GILT, GLASS, BLUE, WOOD)[(a * 5 + 3 * b) % 7]
                g.panel(
                    m, 0.411 * (a - 2), -0.113, 5.14 + 0.521 * (b - 5), 0.377, 0.472
                )
        for level in (3.82, 5.60, 7.36):
            _arch(g, 0, -0.14, level, 0.599, 0.056, SKY, GILT, 16, True)
            _arch(g, 0, -0.22, level, 0.425, 0.069, GLASS, WOOD, 16, True)
            g.panel(GILT, 0, -0.251, level, 0.083, 0.691)
            g.panel(GILT, 0, -0.261, level + 0.071, 0.49, 0.091)
        for offset in (-1.16, 1.16):
            g.b(STONE, offset, -0.17, 5.1, 0.155, 0.22, 6.05)
    f.b(WOOD, 0, 13.25, 0.93, 11.68, 0.86, 1.87, True)
    for j in range(13):
        f.b(BRONZE, (j - 6) * 0.88, 12.74, 1.0, 0.72, 0.17, 1.63)
        f.b(WOOD, (j - 6) * 0.88, 12.601, 1.0, 0.57, 0.16, 1.43)


def _chapel_nave(f, h):
    _chapel_gallery(f)
    # Central aisle, pews and chancel. The main crossing stays open.
    f.b(BRICK, 0, -3.27, 0.059, 2.91, 32.71, 0.022)
    for side in (-1, 1):
        f.b(GILT, side * 1.36, -3.27, 0.076, 0.064, 32.71, 0.012)
        for i in range(12):
            v = -16.88 + i * 1.13
            f.b(WOOD, side * 3.52, v, 0.46, 3.60, 0.5, 0.125, True)
            f.b(WOOD, side * 3.52, v - 0.24, 0.69, 3.6, 0.106, 0.62, True)
            f.b(BRONZE, side * 3.52, v - 0.24, 1.02, 3.69, 0.128, 0.087)
            for x in (1.77, 5.25):
                f.b(WOOD, side * x, v, 0.436, 0.175, 0.65, 0.837, True)
        for j in range(4):
            v = -2.18 + j * 1.14
            f.b(WOOD, side * 3.52, v, 0.46, 3.60, 0.5, 0.125, True)
            f.b(WOOD, side * 3.52, v - 0.24, 0.69, 3.6, 0.106, 0.62, True)
            for x in (1.77, 5.25):
                f.b(WOOD, side * x, v, 0.436, 0.175, 0.65, 0.837, True)
    f.b(STONE, 0, 10.85, 0.14, 9.33, 6.38, 0.28, True)
    f.b(STONE, 0, 11.29, 0.41, 8.47, 5.53, 0.28, True)
    f.b(STONE, 0, 10.68, 1.09, 3.48, 1.2, 1.11, True)
    f.b(LIGHT, 0, 10.68, 1.71, 3.8, 1.43, 0.16)
    f.panel(GILT, 0, 10.068, 1.12, 0.084, 0.73)
    f.panel(GILT, 0, 10.067, 1.23, 0.48, 0.083)
    # Hollow crossing drum. Inner and outer faces differ in brick and trim.
    for i in range(16):
        g = f.wall(0, 0, 0, i * pi / 8).wall(0, 6.75, 0)
        g.b(CLAY, 0, 0.2, h + 3.68, 2.77, 0.33, 7.62)
        _arch(g, 0, -0.034, h + 4.67, 0.84, 0.129, SKY, STONE, 12)
        g.panel(SKY, 0, -0.034, h + 2.74, 1.68, 3.87)
        g.panel(GILT, 0, -0.062, h + 2.98, 0.07, 4.63)
        g.panel(GILT, 0, -0.064, h + 2.67, 1.68, 0.104)
        g.b(STONE, 1.24, -0.026, h + 3.66, 0.31, 0.34, 7.44)
    for i in range(4):
        g = f.wall(0, 0, 0, i * pi / 2)
        g.cylinder(CLAY, 4.78, 4.78, 0, 0.698, 0.677, h, 12, True)
        for k in (1, 2, 3):
            g.cylinder(STONE, 4.78, 4.78, k * 4.46, 0.79, 0.84, 0.24, 12)
    _lathe(
        f,
        [
            (7.24, h - 0.23),
            (6.43, h - 0.23),
            (6.46, h + 0.12),
            (6.79, h + 0.32),
            (6.79, 21.32),
            (6.31, 21.68),
            (5.31, 23.59),
            (3.55, 25.09),
            (0, 25.86),
        ],
        (STONE, LIGHT, SHADE, CLAY, STONE, CLAY, CLAY, CLAY),
        32,
        reverse=True,
    )
    f.r(BRONZE, (0, 0, 16.22), (0, 0, 25.95), 0.047)
    f.cylinder(GILT, 0, 0, 16.02, 1.15, 0.62, 0.27)
    f.sphere(PEARL, 0, 0, 15.88, 0.83, 0.83, 0.48, 12)


def chapel(x, y, z, w, d, h):
    """West portico, green tile dome and lantern of St. Paul's Chapel."""
    root = Frame(x, y, z, -pi / 2)
    f = root.wall(0, -w * 0.5, 0)
    for side in (-1, 1):
        # Back of the porch and the two projecting side wings.
        f.b(BRICK, side * 5.29, -0.105, 4.36, 7.35, 0.21, 8.72)
        f.b(BRICK, side * 7.17, -1.93, 4.68, 3.65, 3.86, 9.36, True)
        f.b(SHADE, side * 7.17, -2.01, 0.36, 3.79, 4.02, 0.67)
        f.b(CLAY, side * 7.17, -3.89, 4.84, 2.68, 0.13, 6.96)
        f.panel(WOOD, side * 7.17, -3.978, 2.42, 1.64, 3.62)
        _arch(f, side * 7.17, -3.998, 4.23, 0.82, 0.13, WOOD, SHADE, 12)
        f.b(LIGHT, side * 7.17, -2.0, 8.52, 3.76, 4.0, 0.24)
        f.panel(BRONZE, side * 7.17, -3.93, 9.18, 2.77, 0.87)
        _arch(f, side * 7.17, -3.94, 9.18, 0.28, 0.064, CLAY, STONE, 12, True)
        f.b(LIGHT, side * 1.91, -0.27, 2.34, 0.47, 0.54, 4.7)
        f.b(WOOD, side * 1.643, -0.23, 1.74, 0.11, 0.46, 3.48)
        f.b(STONE, side * 7.17, -4.61, 0.35, 1.32, 1.4, 0.69, True)
        _lamp(f, side * 7.17, -4.61, 0.69, 3.19)
    f.b(BRICK, 0, -0.113, 6.13, 3.38, 0.21, 5.26)
    f.b(STONE, 0, -0.314, 4.02, 4.36, 0.59, 1.04)
    f.b(LIGHT, 0, -0.361, 4.61, 4.67, 0.73, 0.18)
    _text(f, "IN LUMINE TUO VIDEBIMUS LUMEN", 0, -0.629, 4.01, 3.74, 0.13)
    f.b(BRICK, 0, -0.11, 10.94, 17.87, 0.21, 6.12)
    for u in (-5.23, -1.75, 1.75, 5.23):
        _ionic(f, u, -3.29, 0, 8.20, 0.482)
    # Flat Italianate porch with a Latin inscription, mosaic panels and balustrade.
    for t, level, width, depth, m in [
        (0.19, 8.285, 11.14, 4.02, LIGHT),
        (0.19, 8.474, 11.20, 4.08, SHADE),
        (1.11, 9.12, 11.09, 3.98, STONE),
        (0.21, 9.77, 18.24, 4.14, SHADE),
        (0.27, 9.99, 18.50, 4.31, LIGHT),
        (0.16, 10.195, 18.19, 4.15, STONE),
    ]:
        f.b(m, 0, -depth / 2, level, width, depth, t)
    _text(f, "· PRO · ECCLESIA · DEI ·", 0, -4.004, 9.13, 9.61, 0.61, BRONZE)
    for i in range(-22, 23):
        f.cylinder(STONE, i * 0.397, -3.77, 10.23, 0.085, 0.142, 0.82, n=6)
    for i in (-8.53, -5.34, -1.78, 1.78, 5.34, 8.53):
        f.b(STONE, i, -3.77, 10.61, 0.69, 0.59, 1.0)
    f.b(SHADE, 0, -3.77, 11.08, 18.13, 0.68, 0.23)
    # Pediment roof, stone oculus and tiled gable.
    f.t(BRICK, (-8.96, -0.25, 13.44), (8.96, -0.25, 13.44), (0, -0.25, 16.55))
    for side in (-1, 1):
        u = side * 9.14
        f.stroke(LIGHT, 0, 16.5, u, 13.32, -0.393, 0.38)
        f.stroke(STONE, 0, 16.75, u, 13.57, -0.406, 0.11)
        f.stroke(STONE, side * 2.19, 15.33, side * 5.17, 14.35, -0.328, 0.19)
        f.panel(STONE, side * 5.17, -0.327, 12.99, 0.19, 2.79)
        verts = [
            (0, -0.45, 16.69),
            (u, -0.45, 13.57),
            (u, 18.3, 13.57),
            (0, 18.3, 16.69),
        ]
        f.q(CERAMIC, *(verts if side == 1 else verts[::-1]))
    _arch(f, 0, -0.44, 13.21, 2.04, 0.33, CLAY, LIGHT, 32, full=True)
    _arch(f, 0, -0.52, 13.21, 1.71, 0.13, OPAL, SHADE, 32, full=True)
    for i in range(16):
        a = tau * i / 16
        f.stroke(
            GILT,
            0.47 * cos(a),
            13.21 + 0.47 * sin(a),
            1.59 * cos(a),
            13.21 + 1.59 * sin(a),
            -0.566,
            0.067,
        )
    _arch(f, 0, -0.57, 13.21, 0.43, 0.085, CLAY, GILT, 16, True)
    f.panel(LIGHT, 0, -0.61, 13.21, 0.106, 0.69)
    f.panel(LIGHT, 0, -0.62, 13.31, 0.44, 0.105)
    f.b(LIGHT, 0, -0.24, 16.98, 0.25, 0.25, 1.06)
    f.b(LIGHT, 0, -0.24, 17.14, 0.78, 0.25, 0.23)
    # Sixteen arched clerestory windows, one per bay of the drum.
    for i in range(16):
        g = root.wall(0, 0, 0, tau * i / 16).wall(0, -8.39, 0)
        g.b(BRICK, 0, 0.186, 17.83, 3.35, 0.39, 7.92, True)
        _arch(g, 0, -0.07, 19.35, 1.03, 0.24, GLASS, CLAY, 12)
        g.panel(GLASS, 0, -0.067, 17.46, 2.06, 3.78)
        g.panel(BRONZE, 0, -0.09, 17.66, 0.092, 4.77)
        for j in range(4):
            g.panel(BRONZE, 0, -0.091, 16.19 + 0.84 * j, 2.11, 0.092)
        g.b(STONE, 0, -0.092, 15.51, 2.41, 0.33, 0.22)
        g.b(BRICK, 1.65, -0.145, 17.99, 0.56, 0.45, 7.15)
        for level in (15.42, 19.35, 21.04):
            g.b(STONE, 1.65, -0.23, level, 0.64, 0.56, 0.14)
    _lathe(
        root,
        [
            (8.61, 20.96),
            (8.81, 21.12),
            (9.09, 21.38),
            (9.1, 21.53),
            (7.95, 21.83),
            (7.84, 22.78),
            (8.12, 22.98),
        ],
        (STONE, BRICK, CERAMIC, MALACHITE, BRICK, LIGHT),
        48,
    )
    # Dome with a ribbed, gently stepped green roof.
    profile = [
        (8.18, 22.97),
        (8.26, 23.18),
        (7.69, 23.76),
        (7.11, 24.48),
        (6.18, 25.22),
        (5.1, 26.06),
        (3.51, 26.96),
        (2.25, 27.43),
        (1.57, 27.74),
    ]
    for i in range(64):
        a, b = tau * i / 64, tau * (i + 1) / 64
        for (r1, z1), (r2, z2) in itertools.pairwise(profile):
            root.q(
                CERAMIC if i % 4 else MALACHITE,
                (r1 * cos(a), r1 * sin(a), z1),
                (r1 * cos(b), r1 * sin(b), z1),
                (r2 * cos(b), r2 * sin(b), z2),
                (r2 * cos(a), r2 * sin(a), z2),
                True,
            )
    root.cylinder(CLAY, 0, 0, 27.49, 1.72, 1.49, 0.66, 24)
    root.cylinder(LIGHT, 0, 0, 28.09, 1.57, 1.52, 0.26, 24)
    for i in range(8):
        g = root.wall(0, 0, 0, pi * i / 4)
        g.cylinder(STONE, 0, -1.21, 28.31, 0.188, 0.157, 2.97, 10)
        g.b(BRICK, 0, -1.21, 31.11, 0.46, 0.46, 0.46)
    root.cylinder(CLAY, 0, 0, 31.17, 1.39, 1.62, 0.59, 24)
    root.cylinder(LIGHT, 0, 0, 31.73, 1.66, 1.72, 0.19, 24)
    _lathe(
        root,
        [(1.73, 31.89), (1.51, 32.39), (0.96, 32.84), (0.34, 33.08), (0, 33.28)],
        MALACHITE,
        24,
    )
    root.b(VERDIGRIS, 0, 0, 34.13, 0.32, 0.32, 2.34)
    root.b(VERDIGRIS, 0, 0, 34.44, 1.64, 0.32, 0.33)
    _chapel_nave(root, h)


def _drape(f, levels, n=24, material=PATINA, frequency=8):
    """Loft elliptical sections with corrugated hems, used on the bronze robe."""
    rows = []
    for z, x, y, rx, ry, ripple in levels:
        points = []
        for i in range(n):
            t = tau * i / n
            wave = 1 + ripple * cos(frequency * t + z * 1.34)
            points.append((x + rx * wave * cos(t), y + ry * wave * sin(t), z))
        rows.append(points)
    for row, nextrow in itertools.pairwise(rows):
        for i in range(n):
            f.q(material, row[i - 1], row[i], nextrow[i], nextrow[i - 1])
    for row, k in ((rows[0], -1), (rows[-1], 1)):
        for i in range(2, n):
            f.t(material, row[0], row[k * (i - 1)], row[k * i])


def _sculpt(f, stations, n=10, material=PATINA, pleats=0):
    """Loft a tapered arm, curled lock, blade or ribbon along a 3D path.

    Each section carries two perpendicular radii, with the first across the
    projected curve. The second controls the relief toward the viewer.
    """
    path = np.asarray(stations)
    prev = None
    if len(path) >= 6 and np.max(path[:, 3]) >= 0.016:
        # Refine long ridges and limbs along the tangent of each loft section.
        v = np.vstack([path[0], path, path[-1]])
        mid = (-v[:-3] + 9 * v[1:-2] + 9 * v[2:-1] - v[3:]) / 16
        curve = np.empty((2 * len(path) - 1, 5))
        curve[::2] = path
        curve[1::2] = mid
        path = curve
    for i, (x, y, z, r, w) in enumerate(path):
        a, b, c = path[min(i + 1, len(path) - 1), :3] - path[max(i - 1, 0), :3]
        k = hypot(a, c)
        v = hypot(k, b)
        dx, dz = (c / k, -a / k) if k else (1, 0)
        cx, cy, cz = dz * b / v, (c * dx - a * dz) / v, -dx * b / v
        points = []
        for j in range(n):
            t = tau * j / n
            d = 1 + 0.114 * cos(pleats * t + z * 3.19) if pleats else 1
            A, B = r * cos(t) * d, w * sin(t) * d
            points.append((x + A * dx + B * cx, y + B * cy, z + A * dz + B * cz))
        if prev:
            for j in range(n):
                f.q(material, prev[j - 1], prev[j], points[j], points[j - 1])
        else:
            for j in range(2, n):
                f.t(material, points[0], points[j], points[j - 1])
        prev = points
    for j in range(2, n):
        f.t(material, points[0], points[j - 1], points[j])


def _bronze_arm(f, s):
    # Long folds thrown over each elbow into a bell-shaped academic sleeve.
    _sculpt(
        f,
        [
            (0.238 * s, 0.178, 1.331, 0.092, 0.137),
            (0.303 * s, 0.152, 1.289, 0.16, 0.18),
            (0.379 * s, 0.115, 1.247, 0.172, 0.198),
            (0.478 * s, 0.038, 1.192, 0.208, 0.237),
            (0.51 * s, -0.039, 1.151, 0.213, 0.249),
            (0.548 * s, -0.087, 1.156, 0.191, 0.201),
            (0.553 * s, -0.097, 1.163, 0.182, 0.184),
            (0.521 * s, -0.024, 1.156, 0.172, 0.173),
            (0.475 * s, 0.048, 1.197, 0.148, 0.194),
        ],
        32,
        PATINA,
        7,
    )
    for j in range(3):
        u = j * 0.034
        _sculpt(
            f,
            [
                (s * (0.253 + u), 0.033, 1.407 - u, 0.017, 0.015),
                (s * (0.304 + u), -0.063, 1.341 - u, 0.022, 0.029),
                (s * (0.391 + u), -0.161, 1.176 - u, 0.027, 0.024),
                (s * (0.428 + u), -0.206, 1.084 - u, 0.022, 0.019),
                (s * (0.451 + u), -0.175, 1.097 - u, 0.011, 0.008),
            ],
            8,
        )
    elbow = (s * 0.558, -0.116, 1.243, 0.091, 0.101)
    wrist = (
        s * (0.717 if s < 0 else 0.744),
        -0.382,
        1.646 if s < 0 else 1.618,
        0.047,
        0.045,
    )
    _sculpt(
        f,
        [
            (s * 0.36, 0.096, 1.321, 0.104, 0.121),
            (s * 0.487, -0.067, 1.251, 0.094, 0.102),
            elbow,
            (s * 0.603, -0.148, 1.268, 0.086, 0.093),
            (s * 0.631, -0.202, 1.344, 0.078, 0.083),
            (s * 0.667, -0.27, 1.456, 0.072, 0.069),
            (s * 0.699, -0.339, 1.552, 0.054, 0.051),
            wrist,
        ],
        18,
    )
    if s < 0:
        _sculpt(
            f,
            [
                wrist,
                (-0.742, -0.384, 1.717, 0.063, 0.05),
                (-0.75, -0.394, 1.766, 0.054, 0.036),
                (-0.72, -0.403, 1.812, 0.034, 0.028),
            ],
            12,
        )
        for i in range(4):
            z = 1.698 + i * 0.027
            p = -0.762 - 0.007 * i
            _sculpt(
                f,
                [
                    (p, -0.391, z - 0.018, 0.016, 0.019),
                    (p - 0.006, -0.428, z + 0.019, 0.015, 0.017),
                    (p + 0.029, -0.471, z + 0.046, 0.014, 0.015),
                    (p + 0.063, -0.482, z + 0.042, 0.013, 0.014),
                    (p + 0.088, -0.458, z + 0.028, 0.011, 0.012),
                    (p + 0.091, -0.449, z + 0.021, 0.006, 0.007),
                ],
                8,
            )
        _sculpt(
            f,
            [
                (-0.739, -0.385, 1.735, 0.027, 0.023),
                (-0.779, -0.406, 1.802, 0.022, 0.02),
                (-0.773, -0.423, 1.852, 0.016, 0.017),
                (-0.74, -0.426, 1.869, 0.013, 0.014),
                (-0.726, -0.426, 1.874, 0.007, 0.008),
            ],
            9,
        )
    else:
        f.sphere(PATINA, *wrist[:3], 0.048, 0.048, 0.045, 14)
        _sculpt(
            f,
            [
                wrist,
                (0.791, -0.412, 1.647, 0.043, 0.064),
                (0.844, -0.435, 1.682, 0.037, 0.073),
                (0.862, -0.448, 1.698, 0.024, 0.061),
            ],
            14,
        )
        for i in range(4):
            x = 0.814 + i * 0.023
            y = -0.508 + i * 0.035
            q = 1.667 + i * 0.016
            _sculpt(
                f,
                [
                    (x - 0.019, y + 0.031, q - 0.001, 0.019, 0.02),
                    (x + 0.014, y, q + 0.013, 0.015, 0.017),
                    (x + 0.033, y - 0.006, q + 0.041, 0.014, 0.016),
                    (x + 0.033, y - 0.008, q + 0.079, 0.013, 0.014),
                    (x + 0.024, y - 0.005, q + 0.101, 0.009, 0.011),
                    (x + 0.018, y - 0.004, q + 0.105, 0.005, 0.007),
                ],
                8,
            )
        _sculpt(
            f,
            [
                (0.764, -0.443, 1.637, 0.021, 0.024),
                (0.796, -0.497, 1.675, 0.022, 0.02),
                (0.824, -0.51, 1.714, 0.016, 0.017),
                (0.842, -0.501, 1.737, 0.011, 0.012),
                (0.848, -0.498, 1.74, 0.005, 0.006),
            ],
            9,
        )


def _portrait(f):
    # The face is modelled as transverse sections from chin to crown. A bridge
    # blended into the orbital plane and the joined lips soften the silhouette.
    from math import exp

    _drape(
        f,
        [
            (1.324, 0, 0.154, 0.139, 0.146, 0),
            (1.421, 0, 0.133, 0.082, 0.09, 0),
            (1.487, 0, 0.137, 0.069, 0.087, 0),
            (1.55, 0, 0.135, 0.072, 0.079, 0),
            (1.61, 0, 0.141, 0.076, 0.075, 0),
        ],
        24,
    )
    profile = [
        # level, width, centre, depth, nasal projection, brow, cheek
        (1.486, 0.036, 0.064, 0.041, 0, 0, 0),
        (1.494, 0.053, 0.078, 0.067, 0, 0, 0),
        (1.507, 0.07, 0.094, 0.091, 0, 0, 0),
        (1.52, 0.078, 0.106, 0.097, 0, 0, 0.002),
        (1.536, 0.081, 0.114, 0.108, 0, 0, 0.005),
        (1.551, 0.085, 0.119, 0.114, 0.002, 0, 0.008),
        (1.563, 0.088, 0.121, 0.114, 0.007, 0, 0.01),
        (1.573, 0.09, 0.122, 0.113, 0.026, 0, 0.012),
        (1.584, 0.092, 0.123, 0.112, 0.042, 0, 0.014),
        (1.595, 0.095, 0.124, 0.111, 0.039, 0, 0.017),
        (1.607, 0.099, 0.125, 0.111, 0.031, 0, 0.02),
        (1.621, 0.10, 0.125, 0.112, 0.027, -0.005, 0.017),
        (1.636, 0.102, 0.127, 0.113, 0.021, -0.008, 0.011),
        (1.648, 0.103, 0.129, 0.114, 0.018, -0.002, 0.008),
        (1.659, 0.104, 0.131, 0.115, 0.015, 0.011, 0.005),
        (1.67, 0.106, 0.132, 0.117, 0.01, 0.015, 0.003),
        (1.681, 0.107, 0.134, 0.119, 0.004, 0.013, 0.002),
        (1.709, 0.109, 0.139, 0.124, 0, 0.009, 0.002),
        (1.744, 0.1, 0.146, 0.116, 0, 0, 0),
        (1.77, 0.079, 0.15, 0.085, 0, 0, 0),
        (1.787, 0.035, 0.146, 0.05, 0, 0, 0),
        (1.791, 0.013, 0.146, 0.015, 0, 0, 0),
    ]
    n = 72
    prev = None
    for z, rx, y, ry, nose, brow, cheek in profile:
        row = []
        for j in range(n):
            t = tau * j / n
            x = rx * sin(t)
            val = abs(x)
            relief = (
                nose * exp(-((x / 0.017) ** 2))
                + brow * exp(-(((val - 0.042) / 0.032) ** 2))
                + cheek * exp(-(((val - 0.056) / 0.027) ** 2))
            ) * max(0, cos(t))
            row.append((x, y - ry * cos(t) - relief, z))
        if prev:
            for j in range(n):
                f.q(PATINA, prev[j - 1], prev[j], row[j], row[j - 1])
        prev = row
    for s in (-1, 1):
        f.sphere(PATINA, s * 0.014, -0.003, 1.58, 0.011, 0.014, 0.009, 10)
        f.sphere(INK, s * 0.012, -0.013, 1.574, 0.004, 0.003, 0.003, 8)
        f.sphere(PATINA, s * 0.103, 0.123, 1.59, 0.018, 0.023, 0.039, 10)
        f.sphere(PATINA, s * 0.046, 0.026, 1.634, 0.027, 0.013, 0.012, 14)
        _sculpt(
            f,
            [
                (s * 0.028, 0.014, 1.63, 0.003, 0.003),
                (s * 0.04, 0.014, 1.625, 0.003, 0.003),
                (s * 0.054, 0.017, 1.626, 0.003, 0.003),
                (s * 0.065, 0.023, 1.632, 0.002, 0.002),
            ],
            7,
        )
        _sculpt(
            f,
            [
                (s * 0.02, 0.014, 1.633, 0.003, 0.004),
                (s * 0.032, 0.009, 1.641, 0.005, 0.004),
                (s * 0.046, 0.012, 1.643, 0.005, 0.005),
                (s * 0.062, 0.022, 1.64, 0.004, 0.004),
                (s * 0.074, 0.032, 1.635, 0.002, 0.003),
            ],
            7,
        )
        _sculpt(
            f,
            [
                (s * 0.019, 0.012, 1.634, 0.002, 0.003),
                (s * 0.034, 0.008, 1.636, 0.002, 0.003),
                (s * 0.048, 0.012, 1.637, 0.002, 0.003),
                (s * 0.063, 0.022, 1.635, 0.002, 0.003),
                (s * 0.073, 0.031, 1.635, 0.002, 0.002),
            ],
            6,
            INK,
        )
        _sculpt(
            f,
            [
                (s * 0.009, 0.0, 1.663, 0.004, 0.006),
                (s * 0.027, -0.001, 1.669, 0.005, 0.007),
                (s * 0.049, 0.008, 1.671, 0.007, 0.007),
                (s * 0.069, 0.025, 1.665, 0.005, 0.006),
                (s * 0.086, 0.05, 1.652, 0.002, 0.003),
            ],
            7,
        )
        _sculpt(
            f,
            [
                (0, 0.003, 1.547, 0.005, 0.008),
                (s * 0.011, 0.004, 1.549, 0.006, 0.009),
                (s * 0.024, 0.007, 1.546, 0.005, 0.007),
                (s * 0.037, 0.014, 1.54, 0.002, 0.003),
            ],
            7,
        )
        _sculpt(
            f,
            [
                (0, 0.002, 1.541, 0.002, 0.005),
                (s * 0.016, 0.004, 1.541, 0.002, 0.005),
                (s * 0.037, 0.013, 1.54, 0.002, 0.003),
            ],
            6,
            INK,
        )
    _sculpt(
        f,
        [
            (-0.032, 0.011, 1.539, 0.002, 0.004),
            (-0.018, 0.005, 1.535, 0.007, 0.008),
            (0, 0.003, 1.534, 0.007, 0.009),
            (0.018, 0.005, 1.535, 0.007, 0.008),
            (0.032, 0.011, 1.539, 0.002, 0.004),
        ],
        10,
    )
    # Centre part with waved locks, laurel stems and individual pointed leaves.
    f.sphere(PATINA, 0, 0.182, 1.682, 0.129, 0.126, 0.118, 18)
    f.sphere(PATINA, 0, 0.24, 1.633, 0.1, 0.103, 0.086, 12)
    for s in (-1, 1):
        for j in range(4):
            u = j * 0.019
            _sculpt(
                f,
                [
                    (s * 0.003, 0.044 + u, 1.74 + 0.65 * u, 0.012, 0.018),
                    (s * 0.035, 0.026 + u, 1.721 + 0.61 * u, 0.021, 0.021),
                    (s * 0.068, 0.035 + u, 1.717 + 0.59 * u, 0.022, 0.028),
                    (s * (0.092 + 0.33 * u), 0.053 + u, 1.694 + 0.61 * u, 0.019, 0.022),
                    (s * (0.11 + 0.22 * u), 0.086 + u, 1.657 + 0.51 * u, 0.019, 0.022),
                    (s * 0.119, 0.127 + u, 1.622 + 0.36 * u, 0.019, 0.024),
                    (s * 0.102, 0.187 + u, 1.581 + 0.38 * u, 0.017, 0.016),
                    (s * 0.031, 0.239 + u, 1.596 + 0.35 * u, 0.009, 0.011),
                ],
                9,
            )
        _sculpt(
            f,
            [
                (s * 0.116, 0.171, 1.682, 0.01, 0.009),
                (s * 0.126, 0.158, 1.747, 0.009, 0.008),
                (s * 0.109, 0.153, 1.807, 0.008, 0.007),
                (s * 0.071, 0.147, 1.841, 0.007, 0.006),
                (s * 0.035, 0.134, 1.863, 0.004, 0.004),
            ],
            7,
        )
        for j in range(6):
            a = 0.116 + j * 0.177
            x = 0.124 * cos(a)
            z = 1.709 + 0.146 * sin(a)
            for k in (-1, 1):
                b = a - 0.711 * k
                dx, dz = -sin(b) * 0.05, cos(b) * 0.05
                _sculpt(
                    f,
                    [
                        (s * x, 0.156, z, 0.005, 0.004),
                        (s * (x + dx * 0.37), 0.145, z + 0.37 * dz, 0.014, 0.008),
                        (s * (x + dx * 0.75), 0.141, z + 0.75 * dz, 0.012, 0.007),
                        (s * (x + dx), 0.144, z + dz, 0.003, 0.002),
                    ],
                    6,
                )


def _stoles(f):
    for s in (-1, 1):
        _sculpt(
            f,
            [
                (s * 0.164, 0.164, 1.395, 0.044, 0.017),
                (s * 0.174, 0.039, 1.379, 0.046, 0.026),
                (s * 0.189, -0.071, 1.32, 0.052, 0.021),
                (s * 0.201, -0.115, 1.243, 0.055, 0.022),
                (s * 0.207, -0.095, 1.179, 0.061, 0.026),
                (s * 0.214, -0.106, 1.088, 0.063, 0.021),
                (s * 0.215, -0.149, 1.02, 0.064, 0.017),
            ],
            15,
        )
        for edge in (-1, 1):
            d = 0.046 * edge
            _sculpt(
                f,
                [
                    (s * (0.164 + d), 0.14, 1.405, 0.007, 0.005),
                    (s * (0.174 + d), 0.03, 1.389, 0.007, 0.006),
                    (s * (0.189 + d), -0.08, 1.33, 0.007, 0.006),
                    (s * (0.201 + d), -0.126, 1.243, 0.007, 0.006),
                    (s * (0.207 + d), -0.112, 1.179, 0.007, 0.006),
                    (s * (0.214 + d), -0.121, 1.088, 0.007, 0.006),
                    (s * (0.215 + d), -0.158, 1.02, 0.007, 0.006),
                ],
                6,
                RIDGE,
            )
        for j in range(4):
            x = 0.026 + 0.03 * j
            _sculpt(
                f,
                [
                    (s * x, 0.022, 1.385, 0.006, 0.006),
                    (s * (x + 0.017), -0.068, 1.292, 0.009, 0.009),
                    (s * (x + 0.02), -0.094, 1.239, 0.009, 0.012),
                    (s * (x + 0.013), -0.072, 1.158, 0.012, 0.013),
                    (s * (x + 0.003), -0.078, 1.061, 0.014, 0.012),
                ],
                7,
            )


def _folio(f):
    # Upper and lower page blocks curve away from the spine, with turned leaves.
    for s in (-1, 1):
        for z, extent, m in [
            (0.979, 0.367, PATINA),
            (0.996, 0.352, RIDGE),
            (1.014, 0.338, PATINA),
            (1.027, 0.315, PATINA),
            (1.04, 0.308, PATINA),
        ]:
            prev = None
            for k in range(10):
                t = k / 9
                x = extent * t
                depth = 0.232 - 0.014 * t
                h = z + 0.032 * sin(1.38 * pi * t) + 0.012 * sin(1.8 * pi * t) ** 2
                row = [
                    (s * x, -0.341 - depth, h),
                    (s * x, -0.341 + depth, h + 0.055),
                    (s * x, -0.341 + depth, h + 0.036),
                    (s * x, -0.341 - depth, h - 0.019),
                ]
                if prev:
                    for i in range(4):
                        f.q(m, *[prev[i - 1], row[i - 1], row[i], prev[i]][::s])
                prev = row
            f.q(m, *row[::-s])


def _lap(f):
    # A raised knee, loose outside folds and one foot drawn back. Highlights
    # are carried by the rolled edges of the robe rather than painted strips.
    for s in (-1, 1):
        tip = 0.035 if s > 0 else -0.187
        heel = -0.733 if s > 0 else -0.625
        _drape(
            f,
            [
                (0.174, tip, heel - 0.012, 0.099, 0.178, 0.011),
                (0.194, tip, heel - 0.023, 0.106, 0.189, 0.008),
                (0.216, tip, heel - 0.027, 0.099, 0.183, 0.006),
                (0.25, tip, heel + 0.013, 0.087, 0.135, 0.009),
                (0.291, tip, heel + 0.064, 0.077, 0.109, 0.014),
                (0.339, tip, heel + 0.091, 0.073, 0.089, 0.012),
            ],
            24,
        )
        for j in range(5):
            a = j / 4
            dx = (0.058 - 0.13 * a) * s
            f.sphere(
                PATINA,
                tip + dx,
                heel - 0.165 + 0.06 * a * a,
                0.218 - 0.009 * a,
                0.021 - 0.01 * a,
                0.051 - 0.008 * a,
                0.023 - 0.01 * a,
                8,
            )
        for j in range(2):
            _sculpt(
                f,
                [
                    (tip - 0.101, heel - 0.112 + 0.093 * j, 0.193, 0.009, 0.009),
                    (
                        tip - 0.066,
                        heel - 0.127 + 0.074 * j,
                        0.241 + 0.018 * j,
                        0.011,
                        0.011,
                    ),
                    (tip, heel - 0.139 + 0.074 * j, 0.247 + 0.024 * j, 0.013, 0.013),
                    (
                        tip + 0.069,
                        heel - 0.117 + 0.09 * j,
                        0.231 + 0.018 * j,
                        0.011,
                        0.011,
                    ),
                    (tip + 0.103, heel - 0.081 + 0.092 * j, 0.192, 0.008, 0.008),
                ],
                8,
                RIDGE,
            )
        for j in range(3):
            d = 0.048 * j
            _sculpt(
                f,
                [
                    (s * (0.18 + d), -0.395, 0.977, 0.021, 0.023),
                    (s * (0.242 + d), -0.505, 0.873 - 0.04 * j, 0.067, 0.101),
                    (s * (0.261 + d), -0.526, 0.787 - 0.069 * j, 0.083, 0.128),
                    (s * (0.319 + d), -0.553, 0.672 - 0.058 * j, 0.069, 0.114),
                    (s * (0.291 + d), -0.539, 0.514 - 0.066 * j, 0.071, 0.113),
                    (s * (0.312 + d), -0.531, 0.386 - 0.068 * j, 0.084, 0.13),
                    (s * (0.347 + d), -0.524, 0.297 - 0.067 * j, 0.083, 0.091),
                    (s * (0.321 + d), -0.492, 0.277 - 0.067 * j, 0.043, 0.081),
                ],
                12,
            )
        _sculpt(
            f,
            [
                (s * 0.235, -0.193, 0.98, 0.022, 0.027),
                (s * 0.362, -0.284, 0.829, 0.074, 0.055),
                (s * 0.455, -0.414, 0.677, 0.117, 0.082),
                (s * 0.498, -0.464, 0.491, 0.121, 0.062),
                (s * 0.524, -0.492, 0.353, 0.124, 0.074),
                (s * 0.541, -0.493, 0.283, 0.137, 0.058),
                (s * 0.53, -0.467, 0.267, 0.121, 0.049),
                (s * 0.491, -0.411, 0.302, 0.103, 0.046),
            ],
            24,
            PATINA,
            5,
        )
        _sculpt(
            f,
            [
                (s * 0.406, -0.449, 0.285, 0.018, 0.019),
                (s * 0.493, -0.544, 0.263, 0.028, 0.021),
                (s * 0.547, -0.551, 0.271, 0.024, 0.02),
                (s * 0.619, -0.498, 0.294, 0.019, 0.016),
                (s * 0.687, -0.437, 0.268, 0.015, 0.012),
            ],
            10,
        )
    _sculpt(
        f,
        [
            (0.014, -0.518, 0.981, 0.02, 0.015),
            (0.015, -0.656, 0.897, 0.052, 0.044),
            (0.019, -0.686, 0.762, 0.035, 0.08),
            (-0.014, -0.709, 0.652, 0.037, 0.084),
            (-0.033, -0.726, 0.468, 0.036, 0.081),
            (-0.051, -0.757, 0.371, 0.033, 0.079),
            (-0.082, -0.791, 0.317, 0.028, 0.061),
            (-0.133, -0.816, 0.267, 0.027, 0.055),
            (-0.19, -0.804, 0.209, 0.028, 0.061),
            (-0.274, -0.845, 0.193, 0.013, 0.025),
        ],
        16,
    )
    for i in range(2):
        _sculpt(
            f,
            [
                (0.077, -0.718, 0.418 + 0.073 * i, 0.013, 0.027),
                (0.086, -0.79, 0.373 + 0.047 * i, 0.021, 0.032),
                (0.126, -0.774, 0.329 + 0.061 * i, 0.031, 0.04),
                (0.164, -0.754, 0.293 + 0.065 * i, 0.031, 0.036),
                (0.191, -0.748, 0.251 + 0.059 * i, 0.024, 0.029),
                (0.224, -0.707, 0.219 + 0.051 * i, 0.012, 0.012),
            ],
            10,
        )


def _throne(f):
    for s in (-1, 1):
        x = s * 0.69
        f.b(PATINA, x, 0.135, 0.981, 0.123, 0.854, 0.454)
        f.b(RIDGE, x, 0.138, 1.198, 0.133, 0.878, 0.043)
        f.b(PATINA, x, -0.23, 1.021, 0.153, 0.211, 0.37)
        for j in range(4):
            f.b(PATINA, x + s * 0.064, -0.121 + 0.178 * j, 0.981, 0.019, 0.028, 0.388)
        for j in range(-2, 3):
            u = x + 0.036 * j
            _sculpt(
                f,
                [
                    (u, -0.496, 0.11, 0.009, 0.009),
                    (u - 0.006, -0.516, 0.278, 0.013, 0.012),
                    (u - 0.009, -0.53, 0.415, 0.017, 0.013),
                    (u, -0.548, 0.526, 0.021, 0.017),
                    (u, -0.559, 0.596, 0.018, 0.012),
                    (u, -0.542, 0.619, 0.011, 0.012),
                ],
                7,
            )
        for j in range(4):
            c = cos(j * pi / 2)
            d = sin(j * pi / 2)
            _sculpt(
                f,
                [
                    (x + 0.021 * c, -0.443 + 0.021 * d, 0.906, 0.033, 0.022),
                    (x + 0.051 * c, -0.443 + 0.051 * d, 0.943, 0.027, 0.022),
                    (
                        x + 0.033 * c + 0.017 * d,
                        -0.453 + 0.033 * d,
                        0.982,
                        0.017,
                        0.015,
                    ),
                    (x + 0.01 * c - 0.009 * d, -0.445 + 0.01 * d, 1.018, 0.008, 0.008),
                ],
                8,
            )
        for z in (0.593, 0.679, 0.764):
            f.b(RIDGE, x, -0.44, z, 0.202, 0.211, 0.029)
        for j in range(4):
            tick = f.wall(x, -0.442, 0, j * pi / 2)
            _palmette(tick, 0, -0.106, 0.591, 0.083, PATINA, 5)
    for x in (-0.682, 0.682):
        f.b(RIDGE, x, 0.821, 0.644, 0.068, 0.053, 1.19)
    for z in (0.121, 0.784, 1.191):
        f.b(RIDGE, 0, 0.824, z, 1.443, 0.041, 0.051)
    # Back of the chair carries an ornamental frame around its central medallion.
    g = f.wall(0, 0.828, 0.617, pi)
    _arch(g, 0, -0.026, 0, 0.288, 0.046, PATINA, RIDGE, 36, True)
    _laurel(g, 0, -0.091, 0, 0.319)
    _palmette(g, 0, -0.096, -0.135, 0.315, RIDGE, 9)
    for x in (-0.476, 0.476):
        g.b(RIDGE, x, -0.038, 0, 0.056, 0.054, 0.894)
    f.b(PATINA, 0, -0.953, -0.03, 1.774, 0.034, 0.05)
    for j in range(23):
        x = (j - 11) * 0.072
        f.b(PATINA, x, -0.961, -0.032, 0.044, 0.029, 0.038)
        f.b(RIDGE, x, -0.98, -0.033, 0.009, 0.007, 0.031)


def alma(x, y, z):
    """Interpretation of Daniel Chester French's Alma Mater in cast bronze."""
    f = Frame(x, y, z)
    f.b(SHADE, 0, 0, 0.104, 2.63, 2.44, 0.208, True)
    f.b(ASH, 0, 0, 0.291, 2.42, 2.28, 0.166, True)
    f.b(STONE, 0, 0, 0.75, 2.03, 2.07, 0.754, True)
    _text(f, "ALMA MATER", 0, -1.048, 0.749, 1.315, 0.144, DARK, 12)
    f.b(SHADE, 0, 0, 1.16, 2.11, 2.13, 0.079)
    f.b(PATINA, 0, 0, 1.24, 1.84, 1.94, 0.112, True)
    f.b(RIDGE, 0, 0, 1.315, 1.78, 1.91, 0.044)
    g = f.wall(0, 0, 1.337)
    # Throne, torch finials and footrest.
    g.b(PATINA, 0, 0.378, 0.47, 1.54, 0.89, 0.94, True)
    g.b(PATINA, 0, 0.732, 1.021, 1.55, 0.17, 0.456, True)
    g.b(RIDGE, 0, 0.722, 1.25, 1.59, 0.195, 0.062)
    g.b(PATINA, 0, -0.664, 0.074, 0.601, 0.572, 0.148)
    g.b(RIDGE, 0, -0.664, 0.152, 0.652, 0.601, 0.041)
    for s in (-1, 1):
        u = s * 0.689
        g.b(PATINA, u, 0.128, 0.699, 0.182, 1.26, 0.129)
        g.b(RIDGE, u, 0.11, 0.761, 0.209, 1.29, 0.057)
        g.cylinder(PATINA, u, -0.443, 0, 0.076, 0.119, 0.691, n=10)
        g.sphere(RIDGE, u, -0.456, 0.066, 0.092, 0.113, 0.063)
        for j in (-1, 0, 1):
            g.sphere(PATINA, u + 0.054 * j, -0.553, 0.043, 0.029, 0.041, 0.048, n=6)
        _lathe(
            g.wall(u, -0.443, 0),
            [
                (0.048, 0.785),
                (0.102, 0.83),
                (0.119, 0.884),
                (0.113, 0.902),
                (0.051, 0.919),
                (0.071, 0.951),
                (0.048, 0.992),
                (0.009, 1.04),
            ],
            (PATINA, PATINA, RIDGE, PATINA, RIDGE, RIDGE, PATINA),
            12,
        )
    # A gathered skirt and a smaller drape over each knee.
    _drape(
        g,
        [
            (0.013, 0, 0.018, 0.586, 0.628, 0.102),
            (0.085, 0, -0.023, 0.563, 0.658, 0.101),
            (0.22, 0, -0.052, 0.551, 0.597, 0.092),
            (0.471, 0, -0.063, 0.523, 0.584, 0.099),
            (0.729, 0, -0.074, 0.491, 0.599, 0.102),
            (0.885, 0, -0.054, 0.476, 0.604, 0.086),
            (0.977, 0, -0.031, 0.401, 0.511, 0.061),
            (1.021, 0, 0.045, 0.301, 0.374, 0.039),
        ],
        72,
        frequency=13,
    )
    for s in (-1, 1):
        _drape(
            g,
            [
                (
                    0.23 if s > 0 else 0.178,
                    0.041 if s > 0 else -0.182,
                    -0.595 if s > 0 else -0.499,
                    0.17,
                    0.157,
                    0.087,
                ),
                (
                    0.316,
                    0.068 if s > 0 else -0.179,
                    -0.606 if s > 0 else -0.503,
                    0.152,
                    0.184,
                    0.104,
                ),
                (
                    0.593,
                    0.099 if s > 0 else -0.163,
                    -0.586 if s > 0 else -0.55,
                    0.158,
                    0.193,
                    0.081,
                ),
                (0.741, s * 0.144, -0.539, 0.161, 0.205, 0.074),
                (0.848, s * 0.153, -0.491, 0.166, 0.216, 0.081),
                (0.963, s * 0.147, -0.413, 0.178, 0.214, 0.047),
                (1.012, s * 0.147, -0.346, 0.14, 0.131, 0.032),
            ],
            48,
            frequency=7,
        )
        _drape(
            g,
            [
                (0.012, s * 0.496, -0.359, 0.139, 0.219, 0.147),
                (0.089, s * 0.515, -0.289, 0.17, 0.241, 0.135),
                (0.433, s * 0.495, -0.253, 0.15, 0.237, 0.132),
                (0.779, s * 0.426, -0.171, 0.178, 0.276, 0.112),
                (0.966, s * 0.38, -0.15, 0.128, 0.242, 0.092),
                (1.079, s * 0.335, -0.001, 0.112, 0.174, 0.062),
            ],
            48,
            frequency=7,
        )
    _drape(
        g,
        [
            (0.84, 0, 0.137, 0.316, 0.24, 0.062),
            (0.977, 0, 0.103, 0.299, 0.219, 0.071),
            (1.062, 0, 0.107, 0.274, 0.18, 0.068),
            (1.124, 0, 0.111, 0.265, 0.181, 0.072),
            (1.228, 0, 0.126, 0.294, 0.214, 0.066),
            (1.271, 0, 0.117, 0.304, 0.205, 0.047),
            (1.325, 0, 0.128, 0.312, 0.176, 0.043),
            (1.383, 0, 0.126, 0.236, 0.143, 0.036),
            (1.412, 0, 0.14, 0.123, 0.13, 0.042),
        ],
        54,
        frequency=14,
    )
    for s in (-1, 1):
        _bronze_arm(g, s)
    # The little owl hides in the folds of the gown.
    g.sphere(INK, -0.361, -0.656, 0.58, 0.055, 0.039, 0.078)
    for s in (-1, 1):
        g.sphere(RIDGE, -0.361 + 0.023 * s, -0.692, 0.607, 0.022, 0.011, 0.023)
        g.sphere(INK, -0.361 + 0.023 * s, -0.702, 0.607, 0.01)
    g.t(
        RIDGE, (-0.368, -0.702, 0.595), (-0.361, -0.712, 0.571), (-0.351, -0.702, 0.595)
    )
    _portrait(g)
    _lap(g)
    _throne(g)
    _stoles(g)
    _folio(g)
    # Sceptre in her right hand, with stylized wheat and the king's crown.
    g.r(RIDGE, (-0.612, -0.45, 0.766), (-0.782, -0.42, 2.287), 0.019, 10)
    g.r(PATINA, (-0.76, -0.419, 2.127), (-0.777, -0.384, 2.31), 0.031, 10)
    for j in range(7):
        a = tau * j / 7
        u, v = cos(a), sin(a)
        _sculpt(
            g,
            [
                (-0.765 + 0.026 * u, -0.403 + 0.026 * v, 2.131, 0.007, 0.006),
                (-0.766 + 0.038 * u, -0.4 + 0.038 * v, 2.198, 0.014, 0.012),
                (-0.778 + 0.056 * u, -0.391 + 0.056 * v, 2.266, 0.019, 0.014),
                (-0.778 + 0.052 * u, -0.388 + 0.052 * v, 2.323, 0.005, 0.006),
            ],
            7,
        )
        _sculpt(
            g,
            [
                (-0.777 + 0.054 * u, -0.384 + 0.054 * v, 2.381, 0.01, 0.007),
                (-0.777 + 0.101 * u, -0.384 + 0.101 * v, 2.418, 0.013, 0.012),
                (-0.777 + 0.111 * u, -0.384 + 0.111 * v, 2.454, 0.012, 0.009),
                (-0.777 + 0.096 * u, -0.384 + 0.096 * v, 2.479, 0.013, 0.011),
                (-0.777 + 0.029 * u, -0.384 + 0.029 * v, 2.503, 0.007, 0.007),
            ],
            7,
            RIDGE,
        )
    for s in (-1, 1):
        g.r(RIDGE, (-0.77, -0.388, 2.184), (-0.776 + s * 0.05, -0.384, 2.301), 0.013, 6)
    _lathe(
        g.wall(-0.777, -0.384, 0),
        [
            (0.041, 2.279),
            (0.063, 2.351),
            (0.046, 2.39),
            (0.094, 2.449),
            (0.077, 2.475),
            (0.025, 2.497),
        ],
        RIDGE,
        10,
    )
    g.sphere(PATINA, -0.777, -0.384, 2.516, 0.027)
    g.b(RIDGE, -0.777, -0.384, 2.561, 0.014, 0.014, 0.069)
    g.b(RIDGE, -0.777, -0.384, 2.566, 0.061, 0.014, 0.014)
