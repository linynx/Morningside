"""The allées, November foliage and planting beds of Morningside Heights.

All vegetation is generated geometry, in metres. Only boles block the avatar.
The dense foreground uses additional forked limbs and independent leaf sprays.
Each tree publishes its geometry seed and canopy tip positions in the trunk
batch so a renderer can instance detailed foliage without tracing the mesh.
"""

from math import cos, hypot, sin, sqrt, tau
from random import Random

import geom
from geom import cone, emit, group, rod

TRUNKS = "Garden • Trunks"
CROWNS = "Garden • Crowns"
# Darker tips at the base, yellower tips on the south-facing crown.
GRADIENTS = (
    (0, 0, 1, 2),
    (0, 1, 2, 3),
    (1, 2, 3, 6),
    (2, 3, 6, 4),
    (5, 4, 6, 6),
    (5, 5, 4, 4),
    (3, 4, 6, 6),
)
LEAVES = tuple("Leaf" + str(j) for j in range(7))


def limb(start, end, base, cap, n=4):
    """Tapered branches. Both ends overlap the parent joint or a leaf spray."""
    x, y, z = start
    a, b, c = (u - v for u, v in zip(end, start))
    length = sqrt(a * a + b * b + c * c)
    a, b, c = a / length, b / length, c / length
    length2 = hypot(a, b)
    u, v = (-b / length2, a / length2) if length2 else (1.0, 0.0)
    verts, indices = [], []
    for i in range(n):
        ang = tau * i / n
        k, m = cos(ang), sin(ang)
        dx, dy, dz = u * k - c * v * m, v * k + c * u * m, (a * v - b * u) * m
        verts.extend(
            (
                (x + dx * base, y + dy * base, z + dz * base),
                (end[0] + dx * cap, end[1] + dy * cap, end[2] + dz * cap),
            )
        )
        j, l = 2 * i, 2 * ((i + 1) % n)
        indices.extend((j, l, l + 1, j, l + 1, j + 1))
    emit("Bark", verts, indices)


def crown(anchor, scale, tint, lod, rng):
    """A layered spray of whorls. Lobes are staggered in 3D, not billboards."""
    x, y, z = anchor
    r = rng.uniform
    nr = (3, 4, 6)[lod]
    count = (6, 7, 8)[lod]
    phase = r(0, tau)
    for wheel in range(nr):
        a = phase + wheel * 2.4
        c, s = cos(a), sin(a)
        f = r(0.18, 0.68) * scale if wheel else 0
        cx, cy = x + f * c, y + f * s
        cz = z + scale * (wheel / (nr - 1) - 0.5) * 1.23
        slope = r(0.37, 1.4)
        rise = scale * r(0.19, 0.39)
        span = scale * r(0.65, 1.05) * (1.14 if lod == 0 else 1)
        verts = [(cx, cy, cz + rise * (1 if wheel % 2 else -1))]
        faces = []
        for k in range(count):
            t = tau * (k + r(-0.14, 0.14)) / count + a
            length = span * (r(0.82, 1.32) if k % 2 else r(0.52, 0.90))
            dx, dy = length * cos(t), length * sin(t)
            verts.append(
                (
                    cx + dx,
                    cy + dy,
                    cz + (dx * s - dy * c) * slope * 0.72 + r(-0.29, 0.29) * span,
                )
            )
            u, v = 1 + k, 1 + (k + 1) % count
            faces.extend((0, u, v) if wheel % 2 else (0, v, u))
        material = LEAVES[GRADIENTS[tint][min(3, round(3 * wheel / (nr - 1)))]]
        emit(material, verts, faces)
    # Small folded vanes break up the edge and throw flecked shadows.
    for j in range((0, 4, 11)[lod]):
        a = phase + j * 2.399
        c, s = cos(a), sin(a)
        span = r(0.24, 0.52) * scale
        d = r(0.68, 1.16) * scale
        cx, cy, cz = x + c * d, y + s * d, z + scale * r(-0.86, 0.91)
        points = [
            (cx - c * span, cy - s * span, cz + 0.38 * span),
            (cx - s * 0.52 * span, cy + c * 0.52 * span, cz + r(-0.35, 0.4) * span),
            (cx + c * span, cy + s * span, cz + r(-1, 0.33) * span),
            (cx + s * 0.44 * span, cy - c * 0.44 * span, cz + 0.33 * span),
        ]
        emit(
            LEAVES[rng.choice(GRADIENTS[tint])],
            points,
            (0, 1, 2, 0, 2, 3) if j % 2 else (0, 2, 1, 0, 3, 2),
        )


def tree(x, y, z, h, slender=False):
    previous = geom.active
    seed = (
        int((x + 1000) * 1175) * 31337 ^ int((y + 500) * 4321) * 833 ^ int(h * 1911)
    ) & 0x7FFFFFFF
    rng = Random(seed)
    r = rng.uniform
    avenue = abs(y + 2) < 13.5 and abs(x) < 120
    close = (abs(x) < 54 and -108 < y < 80) or avenue
    lod = 2 if close else (1 if abs(x) < 125 and -160 < y < 304 or x == -141 else 0)
    elm = not slender and (rng.random() < (0.27 if avenue else 0.44))
    species = "columnar" if slender else ("elm" if elm else "plane")
    h = h * r(1.02, 1.15) if avenue else h
    radius = h * (
        r(0.17, 0.22) if slender else r(0.405, 0.47) if avenue else r(0.31, 0.397)
    )
    tint = rng.choices(
        range(7),
        weights=(7, 12, 11, 13, 30, 11, 16) if avenue else (12, 21, 18, 9, 20, 10, 10),
    )[0]
    if slender and x != -141:
        tint = rng.choice([0, 1])
    group(TRUNKS)
    girth = h * r(0.016, 0.023)
    top = z + max(2.7, h * (0.38 if elm else 0.29))
    # Only the lower straight section is collidable, providing canopy clearance.
    cone(
        "Bark",
        x,
        y,
        z - 0.08,
        girth * 1.2,
        girth,
        top - z + 0.08,
        (5, 7, 10)[lod],
        True,
    )
    table = geom.meshes[(TRUNKS, "Bark", True)]
    anchors = table.setdefault("anchors", [])
    first = len(anchors)
    if lod == 2:
        for j in range(5):
            a = j * 1.2566 + r(-0.26, 0.26)
            limb(
                (x, y, z + girth * 2.8),
                (x + girth * 2 * cos(a), y + girth * 2 * sin(a), z + 0.05),
                girth * 0.52,
                girth * 0.24,
                4,
            )
    axis = r(0, tau)
    lean = r(0.045, 0.16) * radius
    leader = (x + cos(axis) * lean, y + sin(axis) * lean, z + 0.8 * h)
    limb((x, y, top - 0.23), leader, girth * 1.06, girth * 0.24, (5, 6, 8)[lod])
    tips = []
    n = (5, 7, 9)[lod]
    # Staggered vase-like limbs, springing higher on an elm.
    for j in range(n):
        a = axis + j * 2.4 + r(-0.34, 0.34)
        c, s = cos(a), sin(a)
        f = j / (n - 1)
        base = (
            x + cos(axis) * f * lean * 0.64,
            y + sin(axis) * f * lean * 0.64,
            top - 0.135 + f * (leader[2] - top) * 0.65,
        )
        d = radius * r(0.56, 0.81) * (1 - 0.45 * f**3)
        lift = r(0.53, 0.64) + 0.23 * f + (0.055 if elm else 0)
        length = h * lift
        knee = (
            base[0] + d * c * 0.54,
            base[1] + d * s * 0.54,
            base[2] + (z + length - base[2]) * (0.68 if elm else 0.47),
        )
        limb(base, knee, girth * (0.6 - 0.17 * f), girth * 0.26, (3, 4, 5)[lod])
        n_tips = (2, 2, 3)[lod]
        for k in range(n_tips):
            b = a + (k - (n_tips - 1) * 0.5) * r(0.62, 1.15)
            off = d * r(0.42, 0.77)
            tip = (
                knee[0] + off * cos(b),
                knee[1] + off * sin(b),
                z + length + r(-0.045, 0.127) * h,
            )
            limb(knee, tip, girth * 0.305, girth * 0.053, 3)
            if lod == 2:
                t = r(0.38, 0.62)
                mid = tuple((1 - t) * p + t * q for p, q in zip(knee, tip))
                limb(
                    mid,
                    (
                        mid[0] + off * 0.64 * cos(b + 0.91),
                        mid[1] + off * 0.64 * sin(b + 0.91),
                        tip[2] - 0.17,
                    ),
                    girth * 0.147,
                    0.009,
                    3,
                )
            scale = radius * r(0.29, 0.434) * (1.22, 1.08, 0.92)[lod]
            tips.append((tip, scale))
    tips.append(((leader[0], leader[1], z + 0.91 * h), radius * 0.385))
    group(CROWNS)
    for p, sz in tips:
        # Never put the low fringe of a crown at head level.
        _px, _py, pz = p
        sz = min(sz, (pz - z - 2.54) / 1.7)
        if sz <= 0.18:
            continue
        tone = tint if rng.random() < 0.72 else rng.choice(GRADIENTS[tint])
        crown(p, sz, tone, lod, rng)
        anchors.append([round(a, 3) for a in (*p, sz)] + [tone])
    rec = {
        "x": round(x, 3),
        "y": round(y, 3),
        "z": round(z, 3),
        "height": round(h, 3),
        "radius": round(radius, 3),
        "tint": tint,
        "seed": seed,
        "species": species,
        "lod": lod,
        "first": first,
        "count": len(anchors) - first,
    }
    table.setdefault("trees", []).append(rec)
    group(previous)


def chain(a, b):
    """Short iron bollards linked by a slack black chain."""
    x, y, z = a
    n = max(1, round(hypot(b[0] - x, b[1] - y) / 3.22))
    dx, dy = (b[0] - x) / n, (b[1] - y) / n
    for i in range(n + 1):
        u, v = x + dx * i, y + dy * i
        cone("Metal", u, v, z - 0.08, 0.048, 0.035, 0.79, 5)
        cone("Black", u, v, z + 0.71, 0.065, 0.018, 0.087, 5)
        if i == n:
            continue
        p = (u, v, z + 0.638)
        for j in range(1, 6):
            t = j / 5
            q = (u + t * dx, v + t * dy, z + 0.638 - 1.06 * t * (1 - t))
            rod("Black", p, q, 0.014, 3)
            p = q


def details():
    """Nonblocking garden accents. Concentrate leaf drift against kerbs."""
    rng = Random(1825)
    r = rng.uniform
    group("Garden • Chains")
    for side in (-1, 1):
        # Breaks at the middle of both lawns.
        for lo, hi in [(-98, -65), (-60, -26)]:
            chain((side * 8.58, lo, 0.085), (side * 8.58, hi))
        for lo, hi in [(-87, -65), (-60, -36)]:
            chain((side * 3.68, lo, 0.085), (side * 3.68, hi))
        for yy in (-6.99, 2.99):
            for u, v in ((11, 42), (49, 79), (89, 117)):
                chain((side * u, yy, 0.11), (side * v, yy))

    group("Garden • Shrubs")

    def shrub(u, v, z, scale):
        height = scale * r(0.53, 0.92)
        cone("Hedge", u, v, z, scale * 0.94, scale * 0.71, height, 6)
        for i in range(13):
            a = i * 2.39996
            c, s = cos(a), sin(a)
            d = r(0.2, 0.94) * scale
            x, y = u + c * d, v + s * d
            w = scale * r(0.14, 0.53)
            h = z + height * (1.075 - 0.5 * (d / scale) ** 2)
            p = (x - s * w, y + c * w, h - 0.09)
            q = (x + c * w, y + s * w, h + r(0.06, 0.22))
            b = (x + s * w, y - c * w, h - 0.07)
            emit(
                rng.choice(("Leaf0", "Leaf1", "Leaf2", "Hedge")),
                [b, q, p, (x - c * w, y - s * w, h - 0.155)],
                (0, 1, 2, 0, 2, 3),
            )

    for side in (-1, 1):
        for i in range(21):
            shrub(side * r(17.92, 18.68), 60.34 + i * 0.61, 6.098, r(0.53, 0.83))
        for i in range(24):
            shrub(side * (23.25 + i * 0.65), r(41.31, 41.85), 6.1, r(0.55, 0.74))
        for i in range(20):
            shrub(side * (24.39 + i * 0.64), r(-20.2, -19.69), 0.078, r(0.42, 0.65))
        for i in range(10):
            for y in (22.09, 38.96):
                shrub(
                    side * (33.31 + 0.64 * i), y + r(-0.23, 0.23), 2.074, r(0.53, 0.67)
                )

    group("Garden • Fallen leaves")

    def leaf(x, y, z):
        span = r(0.054, 0.126)
        a = r(0, tau)
        c, s = cos(a) * span, sin(a) * span
        z += r(0.002, 0.014)
        points = [
            (x - c, y - s, z),
            (x + 0.58 * s, y - 0.58 * c, z + r(0.012, 0.032)),
            (x + 0.76 * c, y + 0.76 * s, z + 0.001),
            (x - 0.46 * s, y + 0.46 * c, z + r(0.002, 0.021)),
        ]
        emit(
            rng.choice(("Leaf3", "Leaf4", "Leaf4", "Leaf5", "Leaf5", "Leaf6")),
            points,
            (0, 1, 2, 0, 2, 3),
        )

    for side in (-1, 1):
        for i in range(820):
            leaf(r(-116, 116), -1.95 + side * (3.58 - r(0, 1) ** 3 * 3.48), 0.041)
        for i in range(380):
            x = r(-113, 113)
            if abs(x) < 12:
                continue
            leaf(x, -2 + side * r(4.95, 8.39), 0.129)
        for i in range(530):
            leaf(side * r(39, 43), r(-98, -25), 0.131)
        for i in range(185):
            leaf(side * (20 - r(0, 1) ** 2 * 10), r(20.15, 39.8), 2.005)
