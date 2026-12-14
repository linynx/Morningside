"""Stone base and north sidewalk of College Walk.

The north terrace rises from the street to +6 m before both buildings.
Only the existing face receives a skin, retaining the offset and all the
structural walls, original openings, building plans and walking surfaces.
See output/fronts-field/README.md for which details are approximate.
"""

from math import cos, pi, sin
from random import Random

from shapely.geometry import Polygon

from architecture import edges
from geom import group
from landmarks import ASH, BRONZE, DARK, GLASS, LIGHT, SHADE, STONE, Frame
from stonework import _capture

BATCH = "Ground • College Walk masonry"


def grill(f, x, lower=2.18, height=2.84, width=1.21):
    """Recessed-looking basement light behind a fixed black iron grille."""
    center = lower + 0.5 * height
    f.panel(DARK, x, -0.079, center, width + 0.087, height + 0.074)
    f.panel(GLASS, x, -0.086, center, width - 0.085, height - 0.116)
    f.b(ASH, x, -0.086, lower - 0.062, width + 0.307, 0.145, 0.106)
    f.b(LIGHT, x, -0.101, lower - 0.018, width + 0.339, 0.172, 0.066)
    f.b(SHADE, x, -0.079, lower + height + 0.049, width + 0.19, 0.107, 0.087)
    for side in (-1, 1):
        f.b(DARK, x + side * width / 2, -0.114, center, 0.055, 0.079, height + 0.055)
        f.b(DARK, x, -0.118, center + side * height * 0.49, width + 0.04, 0.076, 0.079)
    for i in range(-3, 4):
        f.b(DARK, x + i * width / 8, -0.142, center, 0.026, 0.034, height - 0.011)
    for j in range(1, 7):
        z = lower + j * height / 7
        f.b(BRONZE, x, -0.163, z, width + 0.042, 0.034, 0.031)
        if j in (2, 5):
            for i in (-3, -1, 1, 3):
                f.b(DARK, x + i * width / 8, -0.181, z, 0.058, 0.034, 0.064)


def blocks(f, w, z, rng):
    """Dress the granite substrate with narrow joints and returned edges."""
    f.b(ASH, 0, -0.03, (5.98 + z) / 2, w, 0.065, 5.98 - z)
    start = z + 0.41
    f.b("Granite", 0, -0.049, z + 0.205, w, 0.107, 0.391)
    rows = round((5.51 - start) / 0.608)
    for j in range(rows):
        h = (5.51 - start) / rows
        n = round(w / 2.36)
        pitch = w / n
        for i in range(n + (j % 2)):
            x = (i + (1 - j % 2) * 0.5) * pitch - w / 2
            a = max(-w / 2, x - pitch / 2)
            b = min(w / 2, x + pitch / 2)
            mat = SHADE if rng.random() < 0.102 else STONE
            f.b(
                mat,
                (a + b) / 2,
                -0.044,
                start + (j + 0.5) * h,
                b - a - 0.013,
                0.059,
                h - 0.018,
            )
    for y, h, d, m in [
        (5.537, 0.081, 0.179, SHADE),
        (5.631, 0.096, 0.237, STONE),
        (5.792, 0.204, 0.207, STONE),
        (5.948, 0.109, 0.304, LIGHT),
    ]:
        f.b(m, 0, -d * 0.46, y, w + 0.037, d, h)


def college(b, side, rng):
    """Sidewalk frontage follows the projection of each hall onto the deck."""
    f = Frame(87 * side, 10.0, 0)
    # 68 m retained face. Opening rhythm inferred from the building above.
    blocks(f, 68, 0.022, rng)
    a, c = min(p[0] for p in b["polygon"]), max(p[0] for p in b["polygon"])
    pitch = (c - a) / 18
    for j in range(18):
        x = a + pitch * (j + 0.5) - 87 * side
        grill(f, x)
        # Low slotted vents and flush rectangular pavement gratings.
        if j % 3 == 1:
            f.panel(DARK, x, -0.114, 0.316, 1.49, 0.425)
            for s in range(1, 6):
                f.b("Metal", x, -0.135, 0.104 + s * 0.071, 1.464, 0.037, 0.02)
            f.b(DARK, x, -0.449, 0.038, 1.763, 0.604, 0.022)
            for i in range(-14, 15):
                f.b("Metal", x + i * 0.058, -0.449, 0.052, 0.019, 0.561, 0.008)
            for s in (-1, 1):
                f.b("Steel", x, -0.449 + s * 0.274, 0.053, 1.741, 0.036, 0.015)
        # One shallow reveal between adjacent bays.
        if j:
            xx = x - 0.5 * pitch
            f.panel(SHADE, xx, -0.076, 3.47, 0.016, 3.97)
    # Return the battered plinth onto the plaza-facing wall. The installed
    # flights rise to a landing at y=20 and the lateral stair at y=28.25.
    inner = Frame(53.01 * side, 10, 0, -side * pi / 2)
    for start, end, z in [
        (0.0, 9.98, 0.022),
        (10.01, 18.22, 2.022),
        (23.79, 29.9, 2.022),
    ]:
        g = inner.wall(-side * (start + end) / 2, 0, 0)
        blocks(g, end - start, z, rng)
        for j in (-1, 1):
            x = j * (end - start) * 0.226
            if z < 1:
                grill(g, x)
            else:
                grill(g, x, 3.21, 1.791, 1.049)
    # Keep the jambs clear of the iron gates at both avenues.
    for end in (-1, 1):
        for j in range(9):
            f.b(STONE, 33.55 * end, -0.078, 0.706 + j * 0.553, 0.851, 0.143, 0.53)


def banding(b, side):
    """Dress only existing arch heads. Never place a panel over a cut pane."""
    p = Polygon(b["polygon"])
    za, zb = b["z"][b["levels"].index(b["entry"]) :][:2]
    h = zb - za
    for e in edges(p):
        south = e.c > 0.99 and e.w > 54
        court = e.s * (-side) > 0.99 and e.w > 13
        if not south and not court:
            continue
        f = Frame(e.x, e.y, 0, e.a)
        count = round(e.w / 3.46)
        pitch = e.w / count
        radius = min(0.48 * pitch, 1.92) / 2
        spring = za + 0.512 * h + 0.5 * min(0.565 * h, 3.3)
        sill = za + 0.512 * h - 0.5 * min(0.565 * h, 3.3)
        for j in range(count):
            x = (j + 0.5) * pitch - e.w / 2
            for sign in (-1, 1):
                u = x + sign * (radius + 0.151)
                f.b(
                    STONE,
                    u,
                    -0.248,
                    (sill + spring) / 2,
                    0.192,
                    0.223,
                    spring - sill + 0.127,
                )
                f.b(LIGHT, u, -0.286, spring - 0.026, 0.256, 0.244, 0.122)
                for i in range(1, 5):
                    f.panel(
                        SHADE, u, -0.364, sill + (spring - sill) * i / 5, 0.176, 0.021
                    )
            for i in range(13):
                a = i * pi / 13 + 0.007
                c = (i + 1) * pi / 13 - 0.007

                def pt(t, r, d, x=x, spring=spring):
                    return (x + r * cos(t), -d, spring + r * sin(t))

                f.q(
                    STONE,
                    pt(a, radius, 0.357),
                    pt(a, radius + 0.251, 0.357),
                    pt(c, radius + 0.251, 0.357),
                    pt(c, radius, 0.357),
                )
                f.q(
                    SHADE,
                    pt(a, radius, 0.192),
                    pt(a, radius, 0.357),
                    pt(c, radius, 0.357),
                    pt(c, radius, 0.192),
                )
            f.b(LIGHT, x, -0.288, spring + radius + 0.136, 0.29, 0.254, 0.309)
            for sign in (-1, 1):
                f.stroke(
                    STONE,
                    x,
                    spring,
                    x + sign * 0.612 * radius,
                    spring + 0.77 * radius,
                    -0.219,
                    0.031,
                )
            f.panel(STONE, x, -0.22, spring + radius / 2, 0.04, radius)
        for z, d, width, m in [
            (6.404, 0.409, 0.104, SHADE),
            (6.551, 0.54, 0.186, STONE),
            (6.68, 0.61, 0.071, LIGHT),
        ]:
            f.b(m, 0, -0.09, z, e.w + 0.123, d, width)
        for i in range(1, count):
            if i % 3:
                continue
            x = i * pitch - e.w / 2
            for j in range(7):
                f.b(
                    STONE,
                    x,
                    -0.198,
                    6.7 + (j + 0.5) * (zb - 6.7) / 7,
                    0.523,
                    0.154,
                    (zb - 6.7) / 7 - 0.016,
                )


def refine(scene):
    buildings = {b["name"]: b for b in scene["buildings"]}
    rng = Random(116)
    with _capture() as out:
        group(BATCH)
        for side, name in [(-1, "Dodge Hall"), (1, "Kent Hall")]:
            b = buildings[name]
            college(b, side, rng)
            banding(b, side)
    assert all(
        not m["collision"] and m["material"] in scene["materials"] for m in out.values()
    )
    scene["meshes"].extend(out.values())
    return scene
