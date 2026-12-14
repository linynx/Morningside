"""Selected shared spaces on 44 floors of six residences in the web model.

Register Columbia Housing's diagrams by the campus axes and extents of the
modelled wing. The room furniture and finishes are original to the game.
The references, differences and limits are in references/commons/README.md.
Call after public_floors.refine, which supplies the library palette.
"""

from dataclasses import dataclass, field
from itertools import pairwise
from math import atan2, degrees, dist, pi
from random import Random

from shapely.geometry import LineString, Polygon, box as rect
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

import geom
from architecture import spawn
from landmarks import Frame
from public_floors import shelf, table
from stonework import _capture

CARMAN = 'Carman Hall'
HARTLEY = 'Hartley Hall'
EAST = 'East Campus'
WIEN = 'Wien Hall'
WALLACH = 'Wallach Hall'
FURNALD = 'Furnald Hall'

PLANS = {
    CARMAN: {
        '2': '横廊和北侧前厅',
        **{str(k): '横廊与北侧休息区' for k in range(3, 6)},
        **{str(k): '西段延长的横廊和北侧休息区' for k in range(6, 14)},
    },
    HARTLEY: {
        '2': '北翼起居区和中部柱厅',
        **{str(k): '两翼起居区和中部共用区' for k in (3, 5, 6, 8)},
        **{str(k): '两翼起居区和分段共用区' for k in (4, 7)},
        '9': '北翼起居区',
        '10': '带凸窗的中央休息厅',
    },
    EAST: {
        '6': '塔楼宽廊和西南角休息区',
        **{str(k): '塔楼纵廊和西南角休息区' for k in range(8, 21, 2)},
    },
    WIEN: {
        '2': '西侧休息区和电脑室',
        '3': '带短北端的纵廊和东南角休息区',
        **{str(k): '两端横廊和东南角休息区' for k in range(4, 10)},
        '10': '退台内的纵廊和东北角休息区',
        **{str(k): '上部纵廊和东北角休息区' for k in (11, 12)},
    },
    WALLACH: {
        '2': '北侧休息区与柱厅',
        '9': '北翼起居区',
        '10': '带凸窗的柱厅与南端休息区',
    },
    FURNALD: {'2': '北翼起居区与共享厨房'},
}

BASE = 'https://www.housing.columbia.edu/'
NOTES = {
    CARMAN: ('carman', '按住宿图区分二层前厅、三至五层横廊和六层以上的西段延伸。'),
    HARTLEY: ('hartley', '依据翻新前住宿图概括共用厅，九层只做北翼。未核实翻新后的空间。'),
    EAST: ('eastcampus', '仅据偶数层图中的塔楼本层绘出共用走廊和休息区，未推演复式下层或联排楼。'),
    WIEN: ('wien', '按住宿图分出二层电脑室和高低层起居区，十层起改用东北角休息区。'),
    WALLACH: ('wallach', '另据二、九、十层住宿图处理共用厅。九层只做北翼。'),
    FURNALD: ('furnald', '另据二层住宿图处理北翼的起居区和共享厨房。'),
}


def annotate(records):
    for name, plans in PLANS.items():
        r = records[name]
        page, note = NOTES[name]
        urls = [BASE + page]
        if name == HARTLEY:
            urls.append('https://roomselection.housing.columbia.edu/hartley')
        for url in urls:
            if url not in r['additional_sources']:
                r['additional_sources'].append(url)
        if note not in r['notes']:
            r['notes'] += '　' + note + '公共空间的比例、家具和通行宽度为估算，未制作私人卧室。'
        layers = set(r.get('plan_levels', [])) | set(plans)
        assert layers <= set(r['levels'])
        r['plan_levels'] = [level for level in r['levels'] if level in layers]


def meaning(name, level):
    if label := PLANS.get(name, {}).get(str(level)):
        return ('改造前住宿图' if name == HARTLEY else '住宿示意图') + ' · ' + label
    return None


@dataclass
class Layout:
    # All measurements in metres. Path samples the circulation for tests.
    path: list
    areas: list = field(default_factory=list)
    lights: list = field(default_factory=list)
    lounges: list = field(default_factory=list)
    columns: list = field(default_factory=list)
    counters: list = field(default_factory=list)
    desks: list = field(default_factory=list)
    view: list = field(default_factory=list)

    def hall(self, x0, y0, x1, y1):
        self.areas.append(rect(x0, y0, x1, y1))
        dx, dy = x1 - x0, y1 - y0
        n = max(1, round(max(dx, dy) / 4.6))
        for i in range(n):
            t = (i + .5) / n
            self.lights.append((x0 + dx * (t if dx > dy else .5),
                                y0 + dy * (.5 if dx > dy else t), dx < dy))

    def lounge(self, x, y, a=0, width=5.0, depth=5.0):
        dx, dy = (depth, width) if abs(a) == pi / 2 else (width, depth)
        self.areas.append(rect(x - dx / 2, y - dy / 2, x + dx / 2, y + dy / 2))
        self.lounges.append((x, y, a, width, depth))

    @property
    def space(self):
        return orient(unary_union(self.areas).simplify(.005), sign=-1)


def layout(name, level):
    n = int(level)
    if name == CARMAN:
        # Diagrams have north to the left, and the 114th Street edge to the right.
        # The service-dominated second floor has a forecourt but no labelled lounge.
        west = -114.1 if n >= 6 else -101.0
        east = -59.8 if n == 2 else -63.9
        c = -148.99 if n < 6 else -148.37
        p = Layout([(west + 6, c), (-74.9, c), (-74.9, -145.8)])
        p.hall(west, c - 1.59, east, c + 1.59)
        p.hall(-77.4, c + 1.45, -73.5, -140.6)
        p.areas += [rect(-81.3, c - 2.27, -73.7, c + 2.42),
                    rect(-100.2, c - 1.94, -95.9, c + 3.06)]
        if n >= 3:
            p.lounge(-79.34, -143.83, 0, 5.33, 6.42)
            p.view = [(-77.17 if n % 2 else -80.88, c + .56),
                      (-79.48, -144.26)]
        if n >= 6:
            p.areas.append(rect(-114.2, c - 3.05, -112.26, c + 3.13))
        if n in (3, 4, 5):
            p.areas.append(rect(-65.4, c - 3.01, -63.5, c + 2.79))
        return p

    if name == EAST:
        # Main high-rise sheets show the numbered storey on the left and
        # its companion duplex storey on the right. Only the former has this hall.
        c = 272.9 if n == 6 else 271.97
        p = Layout([(c, 124.4), (c, 89.03), (271.15, 89.03), (271.15, 86.72)])
        p.hall(c - 1.69, 87.43, c + (2.66 if n == 6 else 1.69), 146.91)
        p.areas += [rect(270.14, 86.93, 279.51, 89.52),
                    rect(c - 1.6, 145.57, 279.59, 148.12)]
        p.lounge(270.79, 85.59, pi, 5.88, 5.03)
        p.view = [(c+.41 if n % 4 else c-.58, 91.15), (271.34, 86.41)]
        for i in range(5):
            p.columns.append((c + (1.27 if n == 6 else 1.15), 96.24 + i * 10.6, .45))
        return p

    if name == WIEN:
        if n == 2:
            p = Layout([(241.31, 52.57), (241.31, 31.29)])
            p.hall(233.99, 47.68, 247.14, 51.03)
            p.hall(233.33, 30.34, 246.8, 48.61)
            p.areas.append(rect(239.24, 50, 247.09, 54.7))
            p.lounge(236.09, 53.22, 0, 5.77, 5.74)
            for y in (33.08, 37.51, 41.94, 46.37):
                p.desks.extend([(237.7, y, 3.68), (244.06, y, 3.65)])
            p.columns += [(235.0, y, .36) for y in (34.54, 43.22)]
            return p
        top = n >= 10
        c = 241.57 if not top else 240.83
        a, b = ((24.76 if n == 10 else 26.18), 58.95) if top else (17.07, 70.35)
        p = Layout([(c, 33.54 if top else 52.94), (c, b - 1.43 if top else a + 1.68)])
        p.hall(c - 1.45, a, c + 1.45, b)
        p.hall(c + 1.16, 40.04, 247.71, 44.37)
        if top:
            p.lounge(245.1, 59.75, -pi / 2, 7.31, 5.9)
            p.view = [(240.39, 57.04 if n % 2 else 57.67), (244.32, 59.42)]
            if n == 10:
                p.areas.append(rect(239.44, 21.6, 242.33, 26.45))
        else:
            if n >= 4:
                p.hall(233.97, 66.19, c - .72, 68.8)
            else:
                p.areas.append(rect(239.18, 68.62, 242.71, 71.91))
            p.hall(233.94, 17.46, c - .69, 20.25)
            p.lounge(244.68, 16.22, -pi / 2, 5.86, 5.88)
            p.view = [(238.66, 19.49 if n % 2 else 19.12), (244.04, 16.29)]
        return p

    if name == FURNALD:
        # Only the northern cluster is represented. No bridge across the middle.
        p = Layout([(-104.68, -45.39), (-109.23, -45.39), (-109.23, -42.84)])
        p.hall(-112.72, -47.03, -102.87, -43.75)
        p.areas += [rect(-112.72, -50.04, -109.94, -40.0),
                    rect(-106.17, -50.09, -103.1, -41.17)]
        p.lounge(-108.23, -41.12, 0, 6.3, 5.51)
        p.counters.append((-110.86, -40.84, pi / 2))
        p.view = [(-106.72, -46.13), (-108.71, -41.87)]
        return p

    # The eastern South Lawn residences have deeply recessed central bays.
    # The two upper halls have matching pairs of piers and three projecting bays.
    assert name in (HARTLEY, WALLACH)
    north = -42.36 if name == HARTLEY else -92.76
    length = 50.35 if name == HARTLEY else 42.24
    south, mid = north - length, north - length * .5
    if n == 10:
        p = Layout([(111.34, mid + 11.39), (111.34, mid - 11.44)])
        p.hall(109.34, mid - 13.63, 112.99, mid + 13.56)
        p.areas.append(rect(108.02, mid - 6.83, 115.11, mid + 6.83))
        for y in (mid - 4.81, mid, mid + 4.81):
            p.areas.append(rect(106.72, y - 1.33, 116.45, y + 1.33))
            if abs(y - mid) > 4:
                p.lights.append((114.15, y, False))
        p.columns.extend((x, mid + dy, .49) for x in (110.0, 113.08) for dy in (-2.33, 2.33))
        if name == HARTLEY:
            p.lounge(111.44, north - 4.82, 0, 4.91, 5.09)
            p.hall(101.16, north - 8.13, 115.07, north - 5.42)
            p.areas.append(rect(109.34, north - 12.5, 112.99, north - 6.62))
            for y in (mid - 4.79, mid + 4.79):
                p.lounge(111.57, y, -pi / 2, 3.83, 7.25)
        else:
            p.hall(101.12, north - 7.04, 112.99, north - 4.85)
            p.areas.append(rect(109.34, north - 9.25, 112.99, north - 5.25))
            p.hall(101.25, south + 3.78, 112.99, south + 6.47)
            p.areas.append(rect(109.34, south + 4.07, 112.99, south + 9.7))
            p.lounge(113.53, south + 5.32, -pi / 2, 3.92, 5.18)
            p.view = [(108.39, south + 5.96), (112.73, south + 5.39)]
        return p

    c = 110.61 if name == WALLACH else 110.95
    # Ninth-floor middle blocks are unlabelled or shaded. Limit the visit
    # to the north wing instead of inserting speculative connecting passages.
    if n == 9:
        p = Layout([(c, north - 13.45), (c, north - 6.07)])
        p.hall(c - 1.6, north - 15.25, c + 1.6, north - 4.76)
    elif n == 2:
        p = Layout([(c, mid - 2.35), (c, north - 6.14)])
        p.hall(c - 1.6, mid - 5.18, c + 1.6, north - 4.76)
        p.areas.append(rect(99.33, mid - 5.12, 116.55, mid + 5.23))
        p.columns += [(x, mid + d, .43) for x in (103.47, 107.54, 112.81, 114.9)
                      for d in (-2.24, 2.24)]
        p.lights += [(x, mid, False) for x in (101.4, 105.17, 114.17)]
    else:
        # Simplify shifts between shared areas. These widened thresholds
        # are an interpretation for continuous movement in the game.
        p = Layout([(c, south + 9.43), (c, north - 6.38)])
        p.hall(c - 1.62, south + 4.81, c + 1.62, north - 4.81)
        p.hall(101.98, south + 4.36, 114.07, south + 6.93)
        p.lounge(110.47, south + 3.24, pi, 4.74, 4.76)
        p.areas.append(rect(106.41, mid - 7.4, 114.47, mid + 7.4))
        offsets = (-4.43, 4.43) if n in (4, 7) else (4.64,) if n == 3 else (-4.64,)
        for dy in offsets:
            p.lounge(108.74, mid + dy, pi / 2, 4.51, 4.97)
        if n in (4, 7):
            p.lounge(106.97, north - 3.32, 0, 3.98, 4.92)
    p.hall(101.18, north - 6.91, 113.79, north - 4.4)
    x = 111.41 if n in (4, 7) else 110.06
    p.lounge(x, north - 3.55, 0, 4.59, 5.23)
    p.areas.append(rect(106.07, north - 12.6, 112.7, north - 6.1))
    p.counters.append((106.67, north - 9.21, pi / 2))
    if n in (2, 4, 5, 7):
        p.view = [(c+.53, north-11.6), (109.87, north-4.68)]
    return p


def _gallery(f, ring, h, accent, rng, counters):
    # Rings face into the common space. All reveal details are inside the
    # playable area. No numbered doors, unit plans or private furnishings.
    for start, end in pairwise(ring.coords):
        x0, y0 = start
        x1, y1 = end
        length = dist(start, end)
        side = f.wall((x0+x1) / 2, (y0+y1) / 2, 0, atan2(y1-y0, x1-x0))
        side.b('Panel', 0, 0, h/2, length + .02, .13, h, True)
        side.b('Stained', 0, -.065, .078, length, .069, .156)
        side.panel('Oak', 0, -.068, .496, length, .691)
        side.panel(accent, 0, -.071, .488, length, .554)
        side.b('Oak', 0, -.081, .856, length, .069, .045)
        side.panel('Shade', 0, -.069, h-.058, length, .115)
        if length > 2.3:
            count = round(length/1.27)
            for k in range(1, count):
                side.panel('Oak', length*(k/count-.5), -.076, .494, .043, .621)
        if length < 5.57:
            continue
        # Framed abstract prints made of a few shallow colour planes.
        count = round(length/5.26)
        if length > 14.25:
            t = (.24 if rng.random() < .5 else -.24)*length
            bench = side.wall(t, -.357, 0)
            bench.b('Stained', 0, 0, .258, 2.26, .473, .48, True)
            bench.b('Oak', 0, -.021, .52, 2.31, .519, .069)
            for u in (-.707, 0, .707):
                bench.b(accent, u, -.041, .597, .669, .435, .105)
        for k in range(count):
            g = side.wall(length*((k+.5)/count-.5), -.087, 1.581)
            if any(dist((g.x, g.y), (x, y)) < 2.24 for x, y, _ in counters):
                continue
            g.b('Stained', 0, 0, 0, 1.14, .052, .787)
            g.panel('Linen', 0, -.028, 0, 1.089, .732)
            g.panel('Bindings%02d' % rng.randrange(8), 0, -.034, 0, .91, .585)
            for j in range(4):
                top = rng.uniform(.085, .483)
                g.panel(rng.choice(('Linen', 'Baize', 'Oak', 'Skyline2')),
                        j*.182-.269, -.04, top/2-.236, .166, top)


def _shade(g, rear, h, rng):
    # Shallow frosted transom with louvres, drawn on top of the original
    # opaque window return. This element is decorative, not a new opening.
    head = min(h-.22, 2.45)
    mid = (head+.993)/2
    y = rear-.162
    g.b('Stained', 0, y, mid, 2.42, .083, head-.97)
    g.panel('Columbia_Transom', 0, y-.045, mid, 2.29, head-1.097)
    g.b('Ivory', 0, y-.088, 1.005, 2.57, .238, .081)
    for x in (-.42,.42):
        g.b('Linen', x, y-.06, mid, .048, .045, head-1.039)
    rows = rng.randrange(5, 10)
    for i in range(rows):
        g.b('Ivory', 0, y-.094, head-.074-i*.072, 2.29, .081, .034, turn=0)
    for x in (-1.234, 1.234):
        for i in range(4):
            g.b('Carpet' if i%2 else 'Bindings02', x+.071*(i-1.5), y-.119,
                mid, .088, .047 if i%2 else .083, head-.96)


def _seating(f, x, y, angle, width, depth, h, accent, rng, room):
    # A low-backed modular settee, two cushions, a woven rug and coffee table.
    g = f.wall(x, y, 0, angle)
    t = depth / 2 - .712
    # Only put a shade over a full-width return, never across the opening.
    if all(room.boundary.distance(LineString([g.p(u,depth/2,0)[:2], g.p(u,depth/2+.01,0)[:2]])) < .012
           for u in (-1.41, -.7, 0, .7, 1.41)):
        _shade(g, depth/2, h, rng)
    wc = min(width - 1.56, 2.58)
    g.b('Carpet', 0, t-1.19, .009, wc+.68, 2.94, .018)
    g.b('Linen', 0, t-1.19, .022, wc+.53, 2.79, .008)
    g.b(accent, 0, t-1.19, .03, wc+.45, 2.71, .008)
    g.b('Stained', 0, t, .213, wc-.123, .69, .35, True)
    g.b(accent, 0, t+.32, .613, wc, .223, .725, True)
    for s in (-1, 1):
        g.b(accent, s*(wc-.21)/2, t, .385, .21, .861, .62, True)
        g.b(accent, s*(wc-.427)/4, t-.097, .43, (wc-.46)/2, .638, .164, True)
        g.b(rng.choice(('Linen', 'Carpet','Velour')), s*(wc*.5-.458),
            t+.052, .71, .423, .191, .395, turn=s*.18)
    g.b('Stained', 0, t-1.316, .207, .884, .422, .386)
    g.b('Oak', 0, t-1.316, .459, 1.282, .671, .117, True)
    g.b('Bindings02', .194, t-1.251, .54, .286, .348, .043, turn=-.154)
    g.b('Linen', .199, t-1.243, .573, .277, .336, .022, turn=-.154)
    g.b('Russet', .198, t-1.252, .595, .287, .346, .022, turn=-.154)
    # A warm reading light on a side stand.
    u = min(width/2-.51, wc/2+.377)
    g.b('Stained', u, t, .303, .441, .464, .606, True)
    g.b('Stained', u, t, .641, .19, .184, .064)
    g.b('Metal', u, t, .824, .048, .048, .448)
    g.b('Lamp', u, t, 1.062, .355, .355, .323)
    g.b('Oak', u, t, 1.232, .374, .374, .023)
    g.b('Lamp', 0, t-1.2, h-.095, 1.197, .593, .111)
    if width >= 4.98 and depth >= 5:
        # Keep the central approach clear even when the furniture changes.
        style = rng.randrange(3)
        if style != 1:
            seat = g.wall(-1.571, t-1.418, 0, pi/2 + rng.uniform(-.19,.14))
            textile = 'Linen' if style == 0 else 'Bindings04'
            seat.b('Stained', 0, 0, .26, .781, .629, .378, True)
            seat.b(textile, 0, -.03, .49, .848, .71, .17, True)
            if style == 0:
                seat.b(textile, 0, .3, .717, .849, .176, .593, True)
                for s in (-1, 1):
                    seat.b('Oak', s*.417, 0, .573, .088, .693, .273)
        if style != 0 and depth >= 5.8:
            shelf(g, width/2-.347, t-1.783, 1.639, -pi/2, 4, False)


def _kitchen(f, x, y, angle):
    g = f.wall(x, y, 0, angle)
    g.b('Oak', 0, 0, .44, 2.85, .674, .88, True)
    g.b('Linen', 0, 0, .914, 2.91, .72, .068, True)
    g.b('Columbia_GlazedTile', 0, .322, 1.27, 2.85, .049, .654)
    g.b('Steel', -.634, 0, .951, .615, .457, .019)
    g.b('Metal', -.64, .274, 1.083, .038, .044, .288)
    g.b('Metal', -.64, .147, 1.22, .038, .283, .037)
    for i in range(5):
        u = (i-2)*.567
        g.b('Oak', u, .164, 1.895, .56, .365, .648, True)
        for z, d in ((.477, -.351), (1.896, -.027)):
            g.b('Stained', u, d, z, .532, .048, .61)
            g.panel('Oak', u, d-.025, z, .467, .534)
            g.b('Steel', u+.162, d-.052, z+.109, .019, .041, .141)


def _build(p, f, h, name, level):
    rng = Random(name + '/' + level)
    accent = (('TealSeat', 'Juniper', 'Velour', 'Bindings02', 'Baize', 'Russet')
              [(list(PLANS).index(name) + int(level)) % 6])
    room = p.space
    for ring in [room.exterior, *room.interiors]:
        _gallery(f, ring, h, accent, rng, p.counters)
    for x, y, vertical in p.lights:
        g = f.wall(x, y, h, pi/2 if vertical else 0)
        g.b('Shade', 0, 0, -.049, 1.737, .419, .098)
        g.b('Lamp', 0, 0, -.105, 1.649, .343, .032)
    for x, y, w in p.columns:
        f.b('Limestone', x, y, h/2, w, w, h, True)
        f.b('Oak', x, y, .12, w+.11, w+.11, .24)
        f.b('Band', x, y, h-.08, w+.115, w+.115, .16)
    for lounge in p.lounges:
        _seating(f, *lounge, h, accent, rng, room)
    for counter in p.counters:
        _kitchen(f, *counter)
    for desk in p.desks:
        table(f, *desk, study=False, computers=True)


def refine(src):
    """Replace the selected storeys at their original slab heights."""
    buildings = {b['name']: b for b in src['buildings']}
    spots = {(s.get('building'), s.get('level')): s for s in src['spawns']}
    replace = {name + ' • Level ' + level for name, plans in PLANS.items() for level in plans}
    assert replace <= {m['name'] for m in src['meshes']}
    with _capture() as out:
        for name, plans in PLANS.items():
            b = buildings[name]
            for level in plans:
                i = b['levels'].index(level)
                plate = Polygon(b['level_polygons'][i] if b.get('level_polygons') else b['polygon'])
                z, ceiling = b['z'][i:i+2]
                p = layout(name, level)
                room = p.space
                assert room.geom_type == 'Polygon' and room.is_valid, (name, level)
                assert plate.contains(room.buffer(.11)), (name, level)
                assert room.contains(LineString(p.path).buffer(.38)), (name, level)
                geom.group(name + ' • Level ' + level)
                geom.poly('Floor', plate, z-.19, .19, True)
                _build(p, Frame(0, 0, z), ceiling-z-.19, name, level)
                view = p.view or p.path[:2]
                assert room.contains(LineString(view).buffer(.32)), (name, level, 'view')
                (x, y), (x1, y1) = view
                yaw = degrees(atan2(x1-x, y1-y))
                spots[name, level].update(spawn(name+' / '+level, x, y, z, yaw, name, level))
                if level not in b['confirmed_levels']:
                    b['confirmed_levels'].append(level)
    assert all(m['material'] in src['materials'] for m in out.values())
    src['meshes'][:] = [m for m in src['meshes'] if m['name'] not in replace]
    src['meshes'].extend(out.values())
    return src
