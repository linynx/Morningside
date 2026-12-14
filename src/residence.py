"""Selected shared spaces from Columbia Housing's visitor floor diagrams.

Sources: https://www.housing.columbia.edu/furnald (3–10),
https://www.housing.columbia.edu/wallach (3–8), and
https://www.housing.columbia.edu/johnjay (5–15).

Coordinates registered to the footprints in data/plan.json. Corridors are
widened to fit the camera. Lounges are schematic, with original furnishings.
Private spaces are omitted. Diagram orientation follows the indicated campus
edge. The campus side is east at Furnald, west at Wallach, north at John Jay.
"""

from itertools import pairwise

from shapely.geometry import box as rect
from shapely.ops import unary_union

from geom import box


def interior(name, level, z, height, fitted=False):
    """Draw shared circulation and return a clear point inside it, or None."""
    if (
        name not in ("Furnald Hall", "Wallach Hall", "John Jay Hall")
        or not str(level).isdigit()
    ):
        return None
    n = int(level)
    lounge = None
    if name == "Furnald Hall" and 3 <= n <= 10:
        # Side corridor, returning into both wings. Roof level shifts inward.
        top = n == 10
        x = -108.25 if top else -111.42
        a, b = (-76.25, -43.5) if top else (-75.8, -42.85)
        hall = [rect(x - 1.73, a - 1.7, x + 1.73, b + 1.7)]
        east = -103.5 if top else -101.9
        for y in (a, b):
            hall.append(rect(-114.25, y - 1.7, east, y + 1.7))
            if not top:
                hall.append(rect(-114.9, y - 2.35, -106.6, y + 2.35))
        if top:
            hall.extend(
                (rect(-115.7, -80.46, -110, -74.72), rect(-111.8, -51.2, -107, -46))
            )
            lounge = (-113.2, -77.64, 1)
        else:
            hall.append(rect(-117.27, -81.24, -112.0, -74.15))
            lounge = (-114.97, -77.86, 1)
        spawn = (x, -59.4, 180)
        theme = "Glass1"
    elif name == "Wallach Hall" and 3 <= n <= 8:
        # East-side long lounge with a wider return at its southern end.
        hall = [
            rect(106.9, -131.3, 110.56, -96.42),
            rect(102.12, -99.67, 113.95, -96.25),
            rect(102.12, -131.4, 113.95, -127.8),
            rect(105.46, -104.95, 112.25, -102.2),
            rect(105.46, -125.11, 112.25, -122.30),
            rect(109.88, -117.98, 116.78, -115.01),
            rect(112.1, -117.98, 116.78, -108.93),
        ]
        lounge = (114.44, -112.7, -1)
        spawn = (108.73, -113.84, 180)
        theme = "CopperDark"
    elif name == "John Jay Hall" and 5 <= n <= 15:
        # One long transverse aisle. The two uppermost levels have setbacks.
        xw, xe = (64.65, 108.48) if n == 15 else (61.32, 110.66)
        y = -144.9 if n == 15 else -143.33
        hall = [rect(xw, y - 1.84, xe, y + 1.84)]
        for x in (xw, xe):
            hall.append(
                rect(
                    x - 1.72,
                    -152.01 if n == 14 and x == xw else -154.05,
                    x + 1.72,
                    -139.71,
                )
            )
        if n < 15:
            hall.append(rect(102.22, -142.58, 107.53, -135.52))
            hall.append(rect(98.67, -145.18, 102.97, -139.38))
            lounge = (105.05, -138.57, -1)
        else:
            # The penthouse plan has no marked lounge.
            hall.append(rect(96.1, -147.12, 100.17, -141.43))
        spawn = (86.0, y, 90)
        theme = "Oak"
    else:
        return None

    if fitted and name == "John Jay Hall":
        # Preserve the circulation pattern, scale the north wing into the
        # tower. Its former lounge was above the podium, outside the wall.
        from shapely.affinity import scale, translate
        def adjust(y):return -152.9+(y+154.05)*.53
        hall = [translate(scale(h,xfact=1,yfact=.53,origin=(0,-154.05)),yoff=1.15) for h in hall]
        if lounge:lounge=(lounge[0],-144.88,lounge[2])
        spawn=(spawn[0],adjust(spawn[1]),spawn[2])
    if fitted and name == "Furnald Hall":
        from shapely.affinity import translate
        hall=[translate(h,yoff=-1.78) for h in hall]
        lounge=(lounge[0],lounge[1]-1.78,lounge[2])
        spawn=(spawn[0],spawn[1]-1.78,spawn[2])
    floor = unary_union(hall)
    assert floor.geom_type == "Polygon" and floor.is_valid
    clear = height - 0.19

    furnishing = False

    def b(m, x, y, h, w, d, t, collision=False):
        if fitted and name == 'John Jay Hall' and furnishing:
            y = lounge[1] + .68 * (y - lounge[1])
            d *= .68
        box(m, x, y, z + h, w, d, t, collision=collision)

    for ring in [floor.exterior, *floor.interiors]:
        for (x0, y0), (x1, y1) in pairwise(ring.coords):
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            w, d = abs(x1 - x0), abs(y1 - y0)
            assert w == 0 or d == 0
            b("Panel", cx, cy, clear / 2, w or 0.14, d or 0.14, clear, True)
            b("Bark", cx, cy, 0.125, w or 0.18, d or 0.18, 0.25)
            b(theme, cx, cy, 1.04, w or 0.166, d or 0.166, 0.085)
            if max(w, d) > 7:
                for k in range(1, int(max(w, d) // 4.5) + 1):
                    # Framed abstract panels, never room entries or numbers.
                    x, y = (
                        min(x0, x1) + min(1, w) * 4.12 * k,
                        min(y0, y1) + min(1, d) * 4.12 * k,
                    )
                    b("Oak", x, y, 1.68, 1.18 if w else 0.19, 1.18 if d else 0.19, 0.84)
                    b(
                        "Carpet",
                        x,
                        y,
                        1.68,
                        1.03 if w else 0.21,
                        1.03 if d else 0.21,
                        0.71,
                    )
                    b(
                        "Flag",
                        x,
                        y,
                        1.73,
                        0.91 if w else 0.225,
                        0.91 if d else 0.225,
                        0.16,
                    )
    for x0, y0, x1, y1 in [hall[0].bounds]:
        horizontal = x1 - x0 > y1 - y0
        for k in range(int(max(x1 - x0, y1 - y0) // 5)):
            x = x0 + 2.5 + 5 * k if horizontal else (x0 + x1) / 2
            y = (y0 + y1) / 2 if horizontal else y0 + 2.5 + 5 * k
            b(
                "Lamp",
                x,
                y,
                clear - 0.11,
                1.93 if horizontal else 0.58,
                0.58 if horizontal else 1.93,
                0.16,
            )
    if lounge:
        furnishing = True
        x, y, side = lounge
        b("Carpet", x, y, 0.011, 3.64, 4.6, 0.02)
        b("Glass2", x - side * 1.35, y, 0.34, 0.77, 2.57, 0.67, True)
        b("Glass1", x - side * 1.69, y, 0.77, 0.18, 2.57, 0.68)
        for t in (-1, 1):
            b("Glass2", x, y + 1.71 * t, 0.33, 1.72, 0.75, 0.65, True)
            b("Glass1", x, y + 2.01 * t, 0.72, 1.72, 0.16, 0.61)
        b("Oak", x + 0.14 * side, y, 0.47, 0.88, 1.65, 0.11, True)
        b("Bark", x + 0.14 * side, y, 0.21, 0.52, 1.05, 0.42)
        b("Ivory", x + 0.14 * side, y + 0.32, 0.56, 0.26, 0.39, 0.072)
        b("Lamp", x, y, clear - 0.13, 1.21, 1.21, 0.18)
    return spawn
