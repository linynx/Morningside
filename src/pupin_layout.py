"""Approximate public circulation in Pupin Hall.

Source: Columbia Department of Physics visitor diagrams, April 2026,
https://www.physics.columbia.edu/content/pupin-hall
The pictorial diagrams on pages 1 and 2 have perspective, so the main
east/west corridor and bays are registered to the footprint by proportions.
Each interval is a broad room or group of rooms. The diagram is not a survey.
"""

import itertools

from geom import box

LANDING = (-62.75, 293.45)
# Breaks from west to east, in metres relative to the central hall.
# The north face has a shared central vestibule at [-8,8].
# For the two open south lobbies (2 and 5) omit the middle interval.
# West/east shades are visual wayfinding inspired by the visitor diagrams.
FLOORS = {
    "1": ((-16, -8, 8, 14, 18), (-15, -10, -2, 5, 14), "Shade", "Glass2"),
    "2": ((-18, -11, -8, 8, 15), (-15, -8, -2, 2, 6, 15), "Copper", "Glass2"),
    "3": ((-15, -8, 8, 14), (-15, -11, 14), "Copper", "Copper"),
    "4": ((-15, -8, 8, 14), (-15, -8, 1, 8, 14), "Copper", "Copper"),
    "5": ((-18, -8, 8, 18), (-20, -14, -5, 5, 9, 14, 20), "Copper", "Copper"),
    "6": (
        (-16, -11, -8, 8, 14, 20),
        (-15, -8, -2, 5, 10, 15, 19),
        "Glass2",
        "BrickRose",
    ),
    "7": (
        (-21, -17, -11, -8, 8, 11, 18),
        (-19, -14, -10, -5, 2, 8, 15, 23),
        "Shade",
        "Oak",
    ),
    "8": (
        (-18, -14, -8, 8, 14, 18, 23),
        (-18, -14, -8, -5, 1, 8, 14),
        "Glass2",
        "GlassGold",
    ),
    "9": (
        (-21, -14, -8, 8, 14, 18, 24),
        (-20, -14, -8, -2, 5, 9, 14),
        "Shade",
        "GlassGold",
    ),
    "10": (
        (-18, -14, -8, 8, 13, 17, 21),
        (-18, -14, -8, -2, 5, 9, 14, 19),
        "Glass2",
        "Glass2",
    ),
    "11": (
        (-18, -11, -8, 8, 11, 23),
        (-20, -14, -10, -5, 1, 5, 11, 23),
        "Glass2",
        "GlassGold",
    ),
    "12": ((-18, -11, -8, 8, 18), (-14, -10, -5, 1, 5, 11, 15, 20), "Glass2", "Glass2"),
    "13": (
        (-20, -17, -14, -10.9, -8, 8, 14, 18, 21.5, 24.5),
        (-21, -14, -8, -5, -2, 1, 5, 8, 11, 14, 21),
        "BrickClaret",
        "Glass2",
    ),
    "14": ((-8, 8, 13, 19), (-8, -2, 2.5, 8, 13, 19), "BrickClaret", "BrickClaret"),
}


def interior(level: str, z: float, height: float):
    """Create only interior partitions. The outer shell and slab come from plan.py."""
    if level not in FLOORS:
        return
    north, south, left, right = FLOORS[level]
    ceiling = height - 0.19

    def block(m, x, y, h, w, d, t, solid=False):
        box(m, LANDING[0] + x, LANDING[1] + y, z + h, w, d, t, collision=solid)

    def interval(a, b, side, opened):
        width = b - a
        x = (a + b) / 2
        y = side * 1.91
        accent = left if x < 0 else right
        gap = min(2.2, width - 0.66) if opened else 0
        if opened:
            block("Panel", x, y, (ceiling + 2.59) / 2, gap, 0.16, ceiling - 2.59, True)
            block("Oak", x, y, 2.58, gap + 0.16, 0.205, 0.18)
            block(accent, x, y - side * 0.1, 2.87, min(1.48, gap - 0.25), 0.09, 0.21)
            for s in (-1, 1):
                block("Oak", x + s * gap / 2, y, 1.27, 0.095, 0.19, 2.54)
        for s in (-1, 1):
            panel = (width - gap) / 2
            u = x + s * (width + gap) / 4
            block("Panel", u, y, ceiling / 2, panel, 0.16, ceiling, True)
            block("Granite", u, y, 0.19, panel, 0.19, 0.38)
            block(accent, u, y - side * 0.09, 1.06, panel, 0.04, 0.12)

    for sign, breaks in ((1, north), (-1, south)):
        bounds = (-27.43, *breaks, 27.58)
        for a, b in itertools.pairwise(bounds):
            if a < 0 < b and (sign == 1 or level in {"2", "5"}):
                continue
            interval(a, b, sign, True)
        for x in breaks:
            # Side wings project toward campus. Stop at their actual south edge.
            end = (
                7.7
                if sign == 1
                else (11 if x < -14.15 else 11.36 if x > 14.1 else 8.06)
            )
            block(
                "Band",
                x,
                sign * (end + 1.91) / 2,
                ceiling / 2,
                0.145,
                end - 1.91,
                ceiling,
                True,
            )

    # Typical north landing. The shallow bays are decorative and do not operate.
    for s in (-1, 1):
        block("Limestone", s * 5.08, 5.4, ceiling / 2, 5.78, 4.52, ceiling, True)
        block("Granite", s * 5.08, 3.1, 0.21, 5.82, 0.15, 0.42)
        block("Metal", s * 4.09, 3.01, 1.3, 2.46, 0.23, 2.60)
        for offset in (-0.55, 0.55):
            block("Steel", s * 4.09 + offset, 2.88, 1.24, 1.06, 0.09, 2.48)
        block("Lamp", s * 4.09, 2.85, 2.82, 0.94, 0.05, 0.11)
        block("Ivory", s * 6.68, 3.025, 1.64, 1.52, 0.1, 1.39)
        block("Glass1", s * 6.68, 2.96, 1.64, 1.36, 0.065, 1.23)
    for x in (-24, -18, -12, -6, 0, 6, 12, 18, 24):
        block("Lamp", x, 0, ceiling - 0.092, 2.8, 0.46, 0.11)
    for s in (-1, 1):
        block("Shade", 0, s * 1.57, 0.009, 54.8, 0.084, 0.016)

    if level == "5":
        # Wide south entrance through the central bay and onto Pupin Plaza.
        for s in (-1, 1):
            for y in (-3.25, -7.47):
                block("Limestone", s * 3.36, y, ceiling / 2, 0.55, 0.55, ceiling, True)
                block("Band", s * 3.36, y, 0.22, 0.78, 0.78, 0.44)
                block("Ivory", s * 3.36, y, ceiling - 0.23, 0.86, 0.86, 0.44)
            block("GlassGold", s * 2.46, -8.55, 0.016, 0.06, 11.27, 0.028)
        for y in (-5.3, -11.8):
            block("Lamp", 0, y, ceiling - 0.17, 2.36, 0.95, 0.25)
    if level in {"3", "4"}:
        # Tiered bays indicated at the two ends of the teaching levels.
        for side in (-1, 1):
            for row in range(4):
                block(
                    "Oak",
                    side * 21,
                    -6.1 - row * 0.96,
                    0.19 + row * 0.09,
                    8.8,
                    0.85,
                    0.38 + row * 0.18,
                    True,
                )
                block(
                    "Shade",
                    side * 21,
                    -6.43 - row * 0.96,
                    0.54 + row * 0.18,
                    8.8,
                    0.13,
                    0.46,
                )
        if level == "3":
            for row in range(3):
                block(
                    "Oak",
                    -21,
                    4.22 + row * 1.04,
                    0.19 + row * 0.09,
                    8.8,
                    0.85,
                    0.38 + row * 0.18,
                    True,
                )
