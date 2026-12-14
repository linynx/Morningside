"""Facade, roof, floor and collision meshes. Interiors outside landmarks are study spaces."""

from itertools import pairwise
from math import atan2, cos, dist, pi, sin, sqrt
from random import Random

from shapely.geometry import Point, Polygon
from shapely.geometry import box as rect
from shapely.geometry.polygon import orient
from shapely.ops import polylabel

import palette  # noqa: F401 - register the shared material swatches
from geom import ball, box, cone, group, poly, quad, rod, tri

rnd = Random(116)


def spawn(name, x, y, z, yaw=0, building="", level=""):
    return {
        "name": name,
        "x": round(x, 3),
        "y": round(y, 3),
        "z": round(z, 3),
        "yaw": yaw,
        "building": building,
        "level": level,
    }


class Edge:
    def __init__(self, a, b):
        self.x = (a[0] + b[0]) / 2
        self.y = (a[1] + b[1]) / 2
        self.a = atan2(b[1] - a[1], b[0] - a[0])
        self.w = dist(a, b)
        self.c, self.s = cos(self.a), sin(self.a)

    def xyz(self, u, v, z):
        return self.x + self.c * u + self.s * v, self.y + self.s * u - self.c * v, z

    def block(self, m, u, v, z, w, d, h, solid=False):
        box(m, *self.xyz(u, v, z), w, d, h, self.a, collision=solid)

    def panel(self, m, u, v, z, w, h):
        if w <= 0 or h <= 0:
            return
        quad(
            m,
            *(
                self.xyz(u + i * w / 2, v, z + j * h / 2)
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ),
        )


def edges(p):
    return [
        Edge(a, b) for a, b in pairwise(orient(p).exterior.coords) if dist(a, b) > 0.03
    ]


def front(b, p):
    nx, ny = {"W": (-1, 0), "N": (0, 1), "E": (1, 0), "S": (0, -1)}[b["front"]]

    def score(e):
        facing = e.s * nx - e.c * ny
        return 100 * min(facing, 0.92) + e.w + (e.x * nx + e.y * ny) * 0.4

    eligible = edges(p)
    if b["name"] == "John Jay Hall":
        eligible = [e for e in eligible if e.x < 96]
    if b["name"] == "Pupin Hall":
        eligible = [e for e in eligible if e.y < 279]
    if b["name"] == "Kent Hall":
        eligible = [e for e in eligible if e.y > 32]
    return max(eligible, key=score)


def arch(e, u, h, r):
    for j in range(8):
        a, b = pi * j / 8, pi * (j + 1) / 8

        def pt(t, k):
            return e.xyz(u + cos(t) * k, 0.195, h + sin(t) * k)

        quad("Band", pt(a, r), pt(a, r + 0.21), pt(b, r + 0.21), pt(b, r))
        tri("Glass0", e.xyz(u, 0.185, h), pt(a, r), pt(b, r))


def wall(e, b, base, top, rows, wallmat, door=False, featured=False):
    w = e.w
    style = b["style"]
    classical = style in ["red", "brick", "limestone", "library", "chapel"]
    glass = style in ["metal", "curtain", "modern"]
    ed = b["z"][b["levels"].index(b["entry"])]
    dw, dh = (
        (4.6, 4.0)
        if style == "limestone"
        else (4.6, 3.5)
        if style == "library"
        else (3.2, 3.5)
        if style == "chapel"
        else (min(3.1, w * 0.46), min(3.12, rows[0][1] - ed - 0.32) if rows else 2.65)
    )
    if door:
        b["door"] = [round(a, 3) for a in e.xyz(0, 0, ed)]

    def fill(u, width, bottom, cap):
        if cap > bottom:
            e.block(wallmat, u, 0, (bottom + cap) / 2, width, 0.32, cap - bottom, True)

    if door:
        for sign in [-1, 1]:
            fill(sign * (w + dw) / 4, (w - dw) / 2, base, top)
        fill(0, dw, base, ed)
        fill(0, dw, ed + dh, top)
        if not featured:
            for sign in [-1, 1]:
                e.block(
                    "Ivory",
                    sign * (dw / 2 + 0.19),
                    0.12,
                    ed + dh / 2,
                    0.38,
                    0.78,
                    dh + 0.04,
                )
                e.block("Band", sign * (dw / 2 + 0.19), 0.16, ed + 0.2, 0.61, 1, 0.4)
            e.block("Limestone", 0, 0.22, ed + dh + 0.18, dw + 1.6, 1.1, 0.4)
            e.block("Metal", 0, 0.4, ed + dh + 0.46, dw + 1.8, 1.6, 0.13)
            e.block("Flag", 0, 0.79, ed + dh + 0.16, 1.3, 0.03, 0.24)
    else:
        fill(0, w, base, top)
    if featured or w < 1.6:
        return
    for h, m, d, z in [
        (0.34, "Band", 0.36, top - 0.3),
        (0.15, "Shade", 0.31, top - 0.56),
        (0.16, "Ivory", 0.52, top - 0.055),
    ]:
        e.block(m, 0, 0.10, z, w + 0.21, d, h)
    # Give the cornice actual depth along the three central courts.
    court = classical and abs(e.x) < 111 and -136 < e.y < 155 and w >= 3
    if court:
        e.block("Shade", 0, 0.33, top - 0.425, w + 0.18, 0.38, 0.105)
        e.block("Ivory", 0, 0.36, top - 0.212, w + 0.29, 0.48, 0.088)
        for j in range(max(1, round(w / 0.54))):
            u = (j + 0.5) * w / max(1, round(w / 0.54)) - w * 0.5
            e.block("Band", u, 0.406, top - 0.308, 0.214, 0.24, 0.159)
    if not rows:
        return
    for i, (z, ceil) in enumerate(rows):
        h = ceil - z
        if h < 1.8:
            continue
        if i == 0 and not door:
            e.block("Granite", 0, 0.135, z + 0.36, w, 0.13, 0.72)
        if (i in (1, len(rows) - 1) or glass) and i:
            e.block(
                "Band" if not glass else "Steel",
                0,
                0.155,
                z,
                w + 0.06,
                0.23,
                0.23 if not glass else 0.19,
            )
        n = max(1, round(w / (2.75 if glass or style == "dorm" else 3.46)))
        stride = w / n
        ww = min(stride * (0.921 if glass else 0.48), 2.55 if glass else 1.92)
        wh = min(h * (0.756 if glass else 0.565), 3.3)
        for k in range(n):
            u = (k + 0.5) * stride - w / 2
            if door and not i and abs(u) < dw / 2 + ww / 2 + 0.42:
                continue
            mid = z + h * 0.512
            gm = rnd.choices(
                ["Glass0", "Glass1", "Glass2", "Glass3", "Glass4", "GlassGold"],
                [25, 30, 10, 23, 8, 4],
            )[0]
            if not glass:
                e.panel(
                    "Band" if classical else "Metal",
                    u,
                    0.168,
                    mid,
                    ww + 0.24,
                    wh + 0.24,
                )
            e.panel("Ink", u, 0.175, mid, ww + 0.08, wh + 0.08)
            e.panel(gm, u, 0.185, mid, ww - 0.055, wh - 0.055)
            e.panel(
                "Glass4" if gm == "Glass2" else "Steel",
                u,
                0.192,
                mid + wh * 0.29,
                ww,
                0.066,
            )
            if classical or glass:
                e.panel("Metal" if glass else "Band", u, 0.199, mid, 0.068, wh)
            if court and ww > 0.47 and wh > 1.09:
                # Projecting lintel, two masonry jambs and recessed double-hung sashes.
                # Keep the reveal in front of the collision wall, away from the door.
                for sign in (-1, 1):
                    e.block(
                        "Band",
                        u + sign * (ww / 2 + 0.052),
                        0.204,
                        mid,
                        0.111,
                        0.158,
                        wh + 0.15,
                    )
                    e.panel("Metal", u + sign * ww * 0.25, 0.210, mid, 0.028, wh - 0.06)
                e.block(
                    "Shade", u, 0.242, mid + wh * 0.5 + 0.034, ww + 0.34, 0.224, 0.082
                )
                e.block(
                    "Ivory", u, 0.262, mid + wh * 0.5 + 0.109, ww + 0.404, 0.245, 0.075
                )
                e.block("Metal", u, 0.217, mid - 0.034, ww, 0.07, 0.071)
                for sign in (-1, 1):
                    e.panel("Metal", u, 0.211, mid + sign * wh * 0.246, ww, 0.028)
                if gm in ("GlassGold", "Glass3"):
                    blind = 0.46 if gm == "GlassGold" else 0.21
                    e.panel(
                        "Shade",
                        u,
                        0.193,
                        mid + wh * (0.49 - 0.5 * blind),
                        ww - 0.13,
                        wh * blind,
                    )
                    e.panel(
                        "Ink", u, 0.196, mid + wh * (0.49 - blind), ww - 0.13, 0.026
                    )
            if classical:
                e.block("Ivory", u, 0.22, mid - wh / 2 - 0.06, ww + 0.38, 0.30, 0.135)
                if i == 0 and h > 3.7 and style in ("red", "chapel", "brick"):
                    arch(e, u, mid + wh / 2, ww * 0.5)
                elif i == 1:
                    e.panel("Limestone", u, 0.176, mid + wh / 2 + 0.16, ww + 0.38, 0.22)
        if style == "metal" and w > 8:
            for j in range(3):
                e.block("Grey", 0, 0.29, z + 0.3 + j * 0.26, w, 0.23, 0.10)
    if w >= 10 and style == "red":
        for t in (-1, 1):
            e.block("Band", t * (w / 2 - 0.4), 0.15, (ed + top) / 2, 0.7, 0.2, top - ed)
            for j in range(7):
                e.block(
                    "Ivory",
                    t * (w / 2 - 0.44),
                    0.2,
                    ed + 0.27 + j * 0.58,
                    0.95,
                    0.22,
                    0.48,
                )
    if style == "curtain" and w > 15:
        for j in range(int(w // 6)):
            u = -w / 2 + j * 6
            rod(
                "Grey",
                e.xyz(u, 0.4, max(ed, base) + 0.48),
                e.xyz(u + 5.9, 0.4, top),
                0.12,
                6,
            )


def roof(b, p, z):
    name = b["name"]
    x, y = p.centroid.coords[0]
    if name == "Earl Hall":
        for r1, r2, h in [
            (8.9, 9, 0.45),
            (8, 8, 2.7),
            (8.5, 8.4, 0.52),
            (8.2, 7.2, 3.4),
            (7.2, 4.9, 2.6),
            (4.9, 1, 1.8),
            (1.2, 1, 1.6),
        ]:
            cone("Limestone" if h < 3 and r2 >= 8 else "Copper", x, y, z, r1, r2, h, 24)
            z += h
        cone("CopperDark", x, y, z, 0.15, 0.06, 3)
    elif name == "Pupin Hall":
        for cx, r in [(-63.45, 3.45), (-57.25, 1.95)]:
            cone("Granite", cx, 292, z, r, r, 2.2, 20)
            ball("Grey", cx, 292, z + 2.2, r, r, r, 16)
    elif b["style"] in ("red", "brick"):
        # Metal-clad hip roof with seams, ridge and dormer-free perimeter flashing.
        cap = p.buffer(-min(3.5, sqrt(p.area) * 0.12), join_style=2)
        if cap.is_empty:
            return
        height = 2.15 if b["style"] == "red" else 1.2
        for e in edges(p):
            u1, u2 = e.xyz(-e.w / 2, 0, z), e.xyz(e.w / 2, 0, z)
            from shapely.ops import nearest_points

            q1, q2 = [
                (*nearest_points(Point(t[:2]), cap)[1].coords[0], z + height)
                for t in (u1, u2)
            ]
            quad("Copper" if b["style"] == "red" else "Roof", u1, u2, q2, q1)
        poly("CopperDark" if b["style"] == "red" else "Roof", cap, z + height, 0)
        # Conceal residual valleys below the junctions of intersecting hipped roofs.
        for t in [0.15, 0.46, 0.73]:
            inset = p.buffer(-min(3.5, sqrt(p.area) * 0.12) * t, join_style=2)
            poly(
                "CopperDark" if b["style"] == "red" else "Roof",
                inset,
                z,
                height * t - 0.02,
            )

    elif b["style"] in ("modern", "curtain", "dorm", "stone", "metal"):
        cx, cy = p.representative_point().coords[0]
        if p.contains(rect(cx - 4, cy - 3, cx + 4, cy + 3)):
            box("Grey", cx, cy, z + 1.1, 8, 6, 2.2)
            for i in range(4):
                box("Steel", cx, cy - 3.04, z + 0.48 + i * 0.32, 6, 0.1, 0.15)
            for i in (-1, 1):
                cone("Metal", cx + i * 2, cy, z + 2.2, 1.1, 1, 0.36)


def inside(b, p, j, z, ceiling):
    name = b["name"]
    level = b["levels"][j]
    from residence import interior as housing

    lounge = housing(name, level, z, ceiling - z, fitted=bool(b.get('level_polygons')))
    if lounge:
        x, y, yaw = lounge
        b.setdefault("residence_levels", []).append(level)
        return spawn(name + " / " + level, x, y, z, yaw, name, level)
    # Public landmarks have central voids. Keep a full cylinder clear at every landing.
    if name == "Low Library":
        x, y, yaw = 0, 83, 0
    elif name == "St. Paul's Chapel":
        x, y, yaw = 70.5, 102, 90
    elif name == "Butler Library":
        x, y, yaw = 0, -123, 180
    elif name == "Pupin Hall" and level != "B":
        from pupin_layout import LANDING, interior

        interior(level, z, ceiling - z)
        return spawn(name + " / " + level, *LANDING, z, 90, name, level)
    elif name == "Alfred J. Lerner Hall" and level in ("2", "3", "4", "5"):
        return spawn(name + " / " + level, -66, -97.2, z, -90, name, level)
    else:
        safe = polylabel(p, tolerance=0.65)
        x, y = safe.x, safe.y
        yaw = 0 if p.bounds[2] - p.bounds[0] < p.bounds[3] - p.bounds[1] else 90
    dest = spawn(name + " / " + level, x, y, z, yaw, name, level)
    if b["style"] in ("limestone", "chapel") or ceiling - z < 1.5:
        return dest
    # Shared circulation and reading bays are stylised, not a claim about room locations.
    if b["style"] == "library":
        if level in {"2", "3", "4", "5", "6"}:
            from butler_layout import interior

            interior(level, z, ceiling - z)
            return dest
        for dx in [-15, -9, -4, 4, 9, 15]:
            for dy in [-7, 0, 7]:
                ty = -133 + dy
                box("Oak", dx, ty, z + 0.8, 2.6, 4.9, 0.13, collision=True)
                for s in [-1, 1]:
                    box("Shade", dx, ty + s * 2, z + 0.38, 2, 0.18, 0.76)
                    box("Metal", dx, ty + s * 1.65, z + 1.04, 0.06, 0.05, 0.42)
                    box("Glow", dx, ty + s * 1.65, z + 1.29, 1.48, 0.24, 0.18)
    else:
        from study import commons

        commons(name, level, p, (x, y), z, ceiling - z)
    return dest


def build(b):
    name = b["name"]
    style = b["style"]
    levels = b["levels"]
    zs = b["z"]
    ground = b["ground"]
    p = Polygon(b["polygon"])
    top = zs[-1]
    i = levels.index(b["entry"])
    wallmat = {
        "red": "BrickRed",
        "stone": "Band",
        "library": "Limestone",
        "limestone": "Limestone",
        "chapel": "Brick",
        "modern": "Grey",
        "curtain": "Steel",
        "metal": "Steel",
        "dorm": "BrickBrown",
        "below": "Granite",
        "terrace": "Band",
    }.get(style, rnd.choice(["Brick", "BrickRose", "BrickClaret"]))
    group(name + " • Facade")
    parts = [(p, min(zs[0], ground) - 0.18, top, list(zip(zs[i:], zs[i + 1 :])))]
    if style == "library":
        parts = [
            (p, zs[0] - 0.18, 20, list(zip(zs[i:6], zs[i + 1 : 7]))),
            (rect(-23, -149, 23, -117), 20, top, list(pairwise(zs[6:]))),
        ]
    if style == "terrace":
        parts = [(p, zs[0] - 0.18, 6, [])]
    if name == "Alfred J. Lerner Hall":
        parts = [
            (p, zs[0] - 0.18, zs[7], list(zip(zs[i:7], zs[i + 1 : 8]))),
            (
                p.intersection(rect(-125, -145, -98, -90)),
                zs[7],
                top,
                list(pairwise(zs[7:])),
            ),
        ]
    if name == "Mudd Building":
        parts = [
            (p, zs[0] - 0.18, zs[14], list(zip(zs[i:14], zs[i + 1 : 15]))),
            (rect(54, 280, 100, 296), zs[14], top, list(pairwise(zs[14:]))),
        ]
    for part, (shape, base, cap, rows) in enumerate(parts):
        assert all(base <= z < ceiling <= cap for z, ceiling in rows), name
        face = front(b, shape)
        for e in edges(shape):
            if (
                name == "Alfred J. Lerner Hall"
                and not part
                and (e.y > -94 or e.x > -55)
            ):
                e.block("Brick", 0, 0, base / 2, e.w, 0.32, -base, True)
                b["door"] = [-54.38, -97.2, 0.0]
                continue
            seen = dist((e.x, e.y), (face.x, face.y)) < 0.1
            featured = seen and style in ("library", "limestone", "chapel")
            wall(
                e,
                b,
                base,
                cap,
                rows,
                wallmat,
                seen and not part and style not in ("below", "terrace"),
                featured,
            )
        if part == len(parts) - 1 and style not in (
            "below",
            "terrace",
            "chapel",
            "limestone",
            "library",
        ):
            roof(b, shape, cap)
    dest = []
    for j, z in enumerate(zs):
        isroof = j == len(levels)

        group(name + " • " + ("Roof" if isroof else "Level " + levels[j]))
        plan = p if len(parts) == 1 or z <= parts[0][2] else parts[1][0]
        if style == "library" and j in [3, 4]:
            plan = plan.difference(rect(-27.5, -121, 27.5, -107))
        if (
            name == "Alfred J. Lerner Hall"
            and not isroof
            and levels[j] in ("3", "4", "5")
        ):
            plan = plan.difference(rect(-99, -106.4, -69, -93))
        if style == "limestone" and z > 9:
            plan = plan.difference(Point(0, 102).buffer(13, quad_segs=24))
        if style == "chapel" and z > 6:
            void = Point(87, 102).buffer(7, quad_segs=20)
            if not isroof:
                void = void.union(rect(73, 96, 101, 108))
            plan = plan.difference(void)
        poly(
            "Roof" if isroof else ("Terrazzo" if j == i else "Floor"),
            plan,
            z - 0.19,
            0.19,
            True,
        )
        if not isroof:
            dest.append(inside(b, plan, j, z, zs[j + 1]))
    return dest
