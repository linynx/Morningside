"""Fictional commons in buildings without reliable room surveys.
Leave the landing and primary sight lines clear. Do not assign real room names.
"""

from math import pi

from shapely import box as rect

from geom import box


def commons(name, level, p, landing, z, height):
    x, y = landing
    x0, y0, x1, y1 = p.bounds
    turn = y1 - y0 > x1 - x0
    a = pi * 0.5 if turn else 0.0

    def coords(u, v):
        return (x - v, y + u) if turn else (x + u, y + v)

    def block(m, u, v, h, w, d, t, c=False):
        box(m, *coords(u, v), z + h, w, d, t, a, c)

    def free(u, v, w, d):
        xx, yy = coords(u, v)
        w, d = (d, w) if turn else (w, d)
        return p.contains(rect(xx - w / 2, yy - d / 2, xx + w / 2, yy + d / 2))

    h = height - 0.19
    theme = ["CopperDark", "Glass1", "BrickClaret", "BrickBrown"][
        (sum(map(ord, name + level))) % 4
    ]
    width = max(x1 - x0, y1 - y0)
    if name in (
        "St. Paul's Chapel",
        "Low Library",
        "Butler Library",
        "Alfred J. Lerner Hall",
    ):
        return
    if name in ("Mudd Building",) and level in ("14", "15", "16", "17", "18"):
        return
    # Carpet runner and recessed light panels create an obvious axis through each floor.
    for i in range(-int(width // 4), int(width // 4) + 1):
        u = 4 * i
        if not free(u, 0, 4, 2.25):
            continue
        block("Carpet", u, 0, 0.009, 4.0, 2.22, 0.014)
        block("Lamp", u, 0, h - 0.07, 2.5, 0.33, 0.093)
    # Open study bays are deliberately sparse and avoid blocking the exterior threshold.
    for sign in [-1, 1]:
        for i in range(-int(width // 10), int(width // 10) + 1):
            u = i * 8.6
            if not free(u, sign * 5.15, 8.5, 5.7):
                continue
            for k in [-1, 1]:
                block("Panel", u + 2.8 * k, sign * 2.57, h * 0.5, 2.98, 0.18, h, True)
                block(theme, u + 2.8 * k, sign * 2.57, 1.05, 2.98, 0.22, 0.14)
            block("Panel", u + 4.22, sign * 4.8, h * 0.5, 0.15, 4.63, h, True)
            block("Lamp", u, sign * 4.6, h - 0.14, 3.15, 0.26, 0.13)
            for j in [-1, 1]:
                block("Oak", u + j * 2.14, sign * 5, 0.74, 2.17, 1.04, 0.13, True)
                block("Shade", u + j * 2.14, sign * 5, 0.34, 0.7, 0.67, 0.68)
                block(theme, u + j * 2.14, sign * 5.95, 0.44, 1.46, 0.57, 0.13)
                block("Steel", u + j * 2.14, sign * 5.95, 0.22, 0.66, 0.38, 0.43)
    # A directional floor directory near the landing with an elevator motif.
    for sign in [1, -1]:
        if not free(0, sign * 7.21, 3.1, 1.47):
            continue
        block("Granite", 0, sign * 7.2, h * 0.5, 2.65, 0.56, h, True)
        for k in [-1, 1]:
            block("Steel", k * 0.485, sign * 6.9, 1.15, 0.944, 0.085, 2.3)
        block("Glow", 0, sign * 6.86, 2.42, 0.6, 0.09, 0.12)
        block("Metal", 1.14, sign * 6.88, 1.2, 0.11, 0.09, 0.49)
        break
