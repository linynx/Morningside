"""Butler public galleries and book core, interpreted from the Columbia
University Libraries 2008–09 Self-Guided Tour, pp. 2,3,5,6,7.
https://www.columbia.edu/cu/lweb/img/assets/5295/SelfGuided.pdf

East is LEFT and the campus door is at the BOTTOM on these diagrams.
Here x increases east and d increases south from the north facade. Room
blocks follow the diagrams scaled to the model. Partitions, accessible door
widths, furniture and shelf spacing are visual approximations. Staff/service
rooms are combined, stack decks are represented at the surrounding floors'
elevations, and no claim is made to reproduce today's fit-out.
"""

import itertools

from geom import box, rod


def interior(level: str, z: float, height: float):
    if level not in {"2", "3", "4", "5", "6"}:
        return
    clear = height - 0.19

    def b(material, x, d, h, width, depth, thickness, solid=False):
        box(material, x, -108 - d, z + h, width, depth, thickness, collision=solid)

    # Doors cut through the full panel. Recessed guides have a larger opening
    # than a real book-stack gate to allow the third person camera through.
    def panel(axis, offset, start, end, *gaps):
        def part(material, a, c, base, top, thick, solid=False):
            if c <= a:
                return
            mid = (a + c) / 2
            if axis == "x":
                b(
                    material,
                    mid,
                    offset,
                    (base + top) / 2,
                    c - a,
                    thick,
                    top - base,
                    solid,
                )
            else:
                b(
                    material,
                    offset,
                    mid,
                    (base + top) / 2,
                    thick,
                    c - a,
                    top - base,
                    solid,
                )

        def full(a, c):
            part("Panel", a, c, 0, clear, 0.18, True)
            part("BrickBrown", a, c, 0, 0.22, 0.21)
            part("Oak", a, c, 1.02, 1.1, 0.21)
            part("Limestone", a, c, clear - 0.24, clear - 0.08, 0.25)

        cursor = start
        for gap in sorted(gaps):
            center, width = gap if isinstance(gap, tuple) else (gap, 2.3)
            lo, hi = center - width / 2, center + width / 2
            assert cursor <= lo and hi <= end
            full(cursor, lo)
            part("Panel", lo, hi, 2.66, clear, 0.18, True)
            part("Oak", lo - 0.14, hi + 0.14, 2.55, 2.75, 0.24)
            for side in (lo, hi):
                part("Oak", side - 0.076, side + 0.076, 0, 2.6, 0.235)
            cursor = hi
        full(cursor, end)

    def across(d, left, right, *gaps):
        panel("x", d, left, right, *gaps)

    def along(x, near, far, *gaps):
        panel("d", x, near, far, *gaps)

    def desk(x, d, computer=False, chairs=True):
        # Walnut reading tables, paired seats and green library lamp.
        b("Oak", x, d, 0.79, 1.43, 3.2, 0.11, True)
        for s in (-1, 1):
            b("BrickBrown", x, d + 1.19 * s, 0.38, 1.24, 0.16, 0.76)
            if chairs:
                for t in (-0.86, 0.86):
                    b("Oak", x + 0.99 * s, d + t, 0.435, 0.53, 0.54, 0.10)
                    b("BrickBrown", x + 1.23 * s, d + t, 0.66, 0.065, 0.52, 0.61)
                    b("BrickBrown", x + 0.99 * s, d + t, 0.19, 0.18, 0.42, 0.38)
        if computer:
            b("Metal", x, d, 1.04, 0.07, 0.23, 0.4)
            b("Ink", x, d, 1.29, 0.09, 1.05, 0.6)
            b("Glass4", x, d, 1.29, 0.105, 0.99, 0.53)
        else:
            b("GlassGold", x, d, 1.03, 0.07, 0.07, 0.4)
            b("CopperDark", x, d, 1.29, 0.35, 0.87, 0.17)
            b("Glow", x, d, 1.205, 0.31, 0.83, 0.05)
            b("Ivory", x + 0.36, d - 0.79, 0.86, 0.39, 0.45, 0.028)
            b("Glass1", x - 0.34, d + 0.63, 0.882, 0.32, 0.44, 0.071)

    def stacks(near, far, count):
        # Long parallel east and west banks around the cross aisle.
        aisle = (near + far) / 2
        for sign in (-1, 1):
            for i in range(count):
                x = sign * (2.65 + i * 17.4 / (count - 1))
                for side in (-1, 1):
                    a, c = (
                        (near + 1.55, aisle - 1.32)
                        if side == -1
                        else (aisle + 1.32, far - 1.55)
                    )
                    d, length = (a + c) / 2, c - a
                    if length < 1:
                        continue
                    b("BrickBrown", x, d, 1.13, 0.62, length, 2.26, True)
                    for j in range(5):
                        material = (
                            "Glass0",
                            "BrickClaret",
                            "CopperDark",
                            "GlassGold",
                            "Bark",
                        )[(j + i + int(level)) % 5]
                        b(material, x, d, 0.33 + j * 0.41, 0.64, length - 0.17, 0.345)
                    b("Oak", x, d, 2.26, 0.72, length + 0.06, 0.08)
                    b("Ivory", x, d - side * length / 2, 1.6, 0.38, 0.035, 0.17)
        for s in (-1, 1):
            for x in (6.5, 15.5):
                b("Lamp", x * s, aisle, clear - 0.09, 4.3, 0.27, 0.12)

    def core(near, far, count):
        for s in (-1, 1):
            along(s * 22, near, far, (near + far) / 2)
            # Recessed end bays represent the lift / stair blocks on each side.
            mid = (near + far) / 2
            for d in (mid - 4.7, mid + 4.7):
                b("Limestone", s * 24.15, d, clear / 2, 4.25, 5.0, clear, True)
                b("Metal", s * 26.30, d, 1.31, 0.11, 2.56, 2.62)
                for t in (-1, 1):
                    b("Steel", s * 26.38, d + t * 0.575, 1.24, 0.065, 1.11, 2.48)
                b("Glow", s * 26.42, d, 2.76, 0.04, 0.91, 0.14)
        across(far, -22, 22, (0, 3.8))
        if level == "3":
            across(near, -22, 22, -9, 9)
            b("Oak", 0, near - 1.35, 0.51, 10, 1.32, 1.02, True)
            b("Band", 0, near - 1.35, 1.06, 10.25, 1.48, 0.11)
        else:
            across(near, -22, 22, (0, 4.6))
        stacks(near, far, count)

    def wing(side, width, near, far, splits, entries):
        edge = side * (40 - width)
        along(edge, near, far, *entries)
        for cut in splits:
            across(cut, min(edge, side * 39.82), max(edge, side * 39.82))

    def back(start, left, right, dividers):
        # Rear reading / service bays each open into the transverse corridor.
        points = [left, *dividers, right]
        across(
            start, left, right, *((a + c) / 2 for a, c in itertools.pairwise(points))
        )
        for x in dividers:
            along(x, start, 49.82)

    if level == "2":
        # Library Information Office and Blue Java flank the campus entrance.
        # Milstein 202/203 east, lounge and lab 213/214 west.
        for s in (-1, 1):
            along(s * 4.3, 0.2, 7.8, 5.2)
            along(s * 10.35, 0.2, 7.8)
            across(7.8, min(s * 4.3, s * 30), max(s * 4.3, s * 30), s * 7.1, s * 17.9)
        b("Oak", -7.42, 3.45, 0.52, 4.2, 0.95, 1.04, True)
        b("GlassGold", -7.42, 3.45, 1.08, 4.42, 1.16, 0.09)
        b("Limestone", 7.18, 2.89, 0.49, 4.5, 1, 0.98, True)
        for x in (-25, -20.8, -15.6, 14.5, 19.9, 25):
            desk(x, 3.85)
        wing(1, 10, 0.2, 39.8, [13.6, 23.8, 30], [9, 18, 26.8, 34])
        wing(-1, 10, 0.2, 49.82, [7.9, 22.5, 31], [5, 12.2, 26, 36])
        back(39.8, -30, 39.82, [12.5, 26.2])
        core(15.5, 36.7, 11)
        for x in (-36.7, -32.9):
            desk(x, 4.1, True)
        for x in (-24, -18.5, -13, -7.5, -2, 3.5, 9):
            desk(x, 45)
        for s in (-1, 1):
            for d in (10.2, 16.7, 27.4, 35.3):
                desk(s * 35.6, d, s == 1 and d > 15)
            # Open central aisle in lieu of the ceremonial stair flight.
            for i in range(3):
                b(
                    "Limestone",
                    s * 4.58,
                    13.3 + i * 0.38,
                    0.19 + i * 0.12,
                    3.9,
                    0.42,
                    0.38 + i * 0.24,
                    True,
                )
            b("Limestone", s * 6.73, 13.8, 0.57, 0.42, 1.56, 1.14)
    elif level == "3":
        # 301 Lawrence A. Wien Reference Room occupies almost the full front.
        across(13, -27.5, 27.5, (0, 6.0))
        tall = clear + 4.0 + 3.8  # Floors 4 and 5 have an opening over 301.
        for j in range(-7, 8):
            x = 3.61 * j
            b("Oak", x, 0.325, 1.35, 3.61, 0.31, 2.7)
            b("GlassGold", x, 0.49, 2.69, 3.61, 0.055, 0.09)
            b("Limestone", x, 0.26, (tall + 2.72) / 2, 3.61, 0.18, tall - 2.72)
            b("Glass4", x, 0.38, (tall + 2.72) / 2, 3.03, 0.10, tall - 3.43)
            for u in (-0.76, 0, 0.76):
                b("Band", x + u, 0.451, (tall + 2.72) / 2, 0.062, 0.074, tall - 3.41)
            for t in range(1, 6):
                b("Band", x, 0.455, 3.075 + (tall - 3.43) * t / 6, 3.04, 0.08, 0.089)
        for d in (1.3, 6.4, 11.5):
            b("Ivory", 0, d, tall - 0.15, 54.97, 0.46, 0.32)
        for s in (-1, 1):
            along(s * 27.5, 0.2, 13, 7.6)
            for i in range(5):
                x = s * (4.9 + 4.6 * i)
                for d in (3.55, 9.5):
                    desk(x, d)
            for x in (5.8, 13, 20.2):
                rod(
                    "GlassGold",
                    (x * s, -114.4, z + 4.6),
                    (x * s, -114.4, z + tall - 0.23),
                    0.05,
                )
                b("GlassGold", x * s, 6.4, 4.6, 1.64, 0.64, 0.12)
                b("Lamp", x * s, 6.4, 4.40, 1.40, 0.49, 0.37)
                b("GlassGold", x * s, 6.4, 4.19, 1.48, 0.56, 0.09)
        wing(1, 10, 0.2, 39.75, [21.2, 33.7], [10.5, 27, 36])
        wing(-1, 10, 0.2, 39.75, [], [10.5, 24.4, 36.4])
        core(21.5, 36.55, 9)
        back(39.75, -39.82, 39.82, [-16.6, -3.1, 7.4, 13.5])
        for d in (6, 15, 25, 31, 36):
            desk(35.7, d)
            b("Oak", -35.6, d, 0.78, 5.22, 1.5, 1.56, True)
            for j in range(3):
                b("GlassGold", -35.6, d, 0.32 + 0.47 * j, 4.99, 1.54, 0.065)
    elif level in ("4", "5"):
        # Guard the open volume above the 301 reading room.
        b("Oak", 0, 13.09, 0.65, 55.25, 0.21, 1.3, True)
        b("GlassGold", 0, 13.09, 1.33, 55.45, 0.28, 0.07)
        for s in (-1, 1):
            b("Oak", s * 27.57, 6.55, 0.65, 0.22, 13.2, 1.3, True)
            b("GlassGold", s * 27.57, 6.55, 1.33, 0.28, 13.2, 0.07)
        if level == "4":
            # Periodicals 401 east. Milstein 403 south. Group study west.
            wing(1, 10, 0.2, 49.82, [], [6, 15, 25, 38.5, 45.5])
            wing(-1, 10, 0.2, 49.82, [13, 17.1, 22.4, 39.1], [7, 15, 20, 29.5, 42])
            core(21.6, 37.8, 11)
            back(40.7, -30, 30, [-22, 19.2])
            for x in (-18, -12.4, -6.8, -1.2, 4.4, 10, 15.6):
                desk(x, 45)
            for d in (5.5, 11, 18.7, 26.5, 34.7, 41.2, 46.4):
                desk(35.6, d)
            for d in (6.1, 19.8, 26.7, 34, 45):
                desk(-35.6, d)
        else:
            # Research rooms 502–504 on the east, office band to the west.
            wing(1, 10, 0.2, 49.82, [19.3, 32.6], [7.1, 15, 26, 37])
            wing(
                -1,
                10,
                0.2,
                49.82,
                [9.5, 15.5, 21.5, 26, 30.5, 39.5],
                [6, 12, 18, 23, 28, 36, 44],
            )
            core(16.9, 38.4, 12)
            back(41.4, -30, 30, [-23, -16, -9, -3, 5, 12.5, 18])
            for d in (4.7, 11, 16, 23, 29, 36.4, 42, 47):
                desk(35.6, d)
    else:
        # RBML to the south, six subject reading rooms on three other sides.
        core(11.4, 37.8, 12)
        across(7.8, -29, 29, -22.5, -9, 8.6, 25)
        for x in (-29, -16.5, -1.9, 20.7, 29):
            along(x, 0.2, 7.8)
        for x in (-25, -19.3, -12.5, -6.5, 1.6, 7, 12.4, 17.6, 24.7):
            desk(x, 3.8)
        for s in (-1, 1):
            wing(s, 10, 0.2, 41.9, [9, 30.4], [6, 16.3, 25, 36.4])
            for d in (12.3, 18.4, 25.3):
                desk(s * 34.25, d)
        across(41.9, -39.8, 39.8, -28, 0, 28)
        for x in (-23.2, -17.5, -11.8, -6.1, 6.1, 11.8, 17.5, 23.2):
            desk(x, 45.9)
