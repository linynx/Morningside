"""Detailed linked leaf clusters in Cycles, tied to the same branch tips used for gameplay."""

import math
from math import cos, sin, tau
from random import Random

import bpy
from mathutils import Vector

from photography import rgb

TINTS = [
    (43, 69, 26),
    (73, 98, 28),
    (125, 126, 30),
    (182, 137, 21),
    (190, 77, 10),
    (132, 39, 12),
    (224, 156, 27),
    (122, 68, 23),
    (235, 112, 13),
    (159, 107, 19),
]
MIX = [
    (0, 0, 1, 2),
    (0, 1, 1, 2),
    (1, 2, 2, 3),
    (2, 3, 6, 9),
    (3, 4, 4, 8),
    (4, 5, 5, 7),
    (3, 6, 6, 8),
]
EDGE = [
    (0, 0),
    (0.48, 0.02),
    (0.36, 0.24),
    (0.72, 0.51),
    (0.29, 0.5),
    (0.33, 0.71),
    (0.15, 0.67),
    (0, 1.10),
    (-0.18, 0.65),
    (-0.34, 0.74),
    (-0.28, 0.52),
    (-0.68, 0.53),
    (-0.39, 0.24),
    (-0.54, 0.06),
]


def pigment(i):
    colour = rgb(TINTS[i])
    m = bpy.data.materials.new(f"November | chlorophyll {i:02d}")
    m.diffuse_color = colour
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.location = (-480, 0)
    bs.inputs["Base Color"].default_value = colour
    bs.inputs["Roughness"].default_value = 0.49
    bs.inputs["Specular IOR Level"].default_value = 0.26
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
    tr.location = (-460, 230)
    tr.inputs["Color"].default_value = tuple(min(1, k * 1.38) for k in colour)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.location = (-80, 20)
    mix.inputs[0].default_value = 0.37
    nt.links.new(bs.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes.get("Material Output").inputs["Surface"])
    return m


class Spray:
    def __init__(self, r):
        self.pts = []
        self.faces = []
        self.mi = []
        self.r = r

    def twig(self, p, q, d):
        direction = (q - p).normalized()
        u = direction.orthogonal().normalized() * d
        v = direction.cross(u)
        idx = len(self.pts)
        for c, a in ((p, 1), (q, 0.29)):
            for i in range(3):
                self.pts.append(c + (u * cos(i * tau / 3) + v * sin(i * tau / 3)) * a)
        for i in range(3):
            j = (i + 1) % 3
            self.faces.append((idx + i, idx + j, idx + 3 + j, idx + 3 + i))
            self.mi.append(len(TINTS))

    def leaf(self, p, a, b, w, tone, ground=False):
        u = Vector((-sin(a), cos(a), 0)) * w
        v = Vector((cos(a) * cos(b), sin(a) * cos(b), sin(b))) * w
        n = u.cross(v).normalized() * w
        k = len(self.pts)
        curl = self.r.uniform(0.08, 0.30)
        if ground:
            self.pts.append(p + v * 0.40)
            for i, (x, y) in enumerate(EDGE):
                self.pts.append(
                    p + u * x + v * y + Vector((0, 0, w * curl * (x * x + y * y * 0.4)))
                )
                self.faces.append((k, k + i + 1, k + 1 + (i + 1) % len(EDGE)))
                self.mi.append(tone)
            self.twig(p, p - v * 0.36, 0.0013)
        else:
            self.pts.extend(
                [
                    p,
                    p + v * 0.48 + u * 0.45 + n * curl,
                    p + v * 1.18,
                    p + v * 0.52 - u * 0.5 + n * curl,
                    p + v * 0.55,
                ]
            )
            self.faces.extend(
                [
                    (k, k + 1, k + 4),
                    (k + 1, k + 2, k + 4),
                    (k + 2, k + 3, k + 4),
                    (k + 3, k, k + 4),
                ]
            )
            self.mi.extend([tone] * 4)

    def mesh(self, name, mats):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.pts, [], self.faces)
        for mat in mats:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set("material_index", self.mi)
        mesh.update()
        return mesh


def prototype(tone, level, materials):
    rng = Random(3400 + tone + level * 10)
    r = rng.uniform
    sp = Spray(rng)
    n = (12, 16, 21)[level]
    for i in range(n):
        a = i * 2.4 + r(-0.46, 0.46)
        theta = math.asin(r(-0.88, 0.95))
        d = Vector((cos(a) * cos(theta), sin(a) * cos(theta), sin(theta)))
        start = Vector((0.0, 0.0, -0.07))
        tip = d * r(0.63, 1.1)
        mid = tip * 0.53 + Vector((r(-0.11, 0.11), r(-0.11, 0.11), r(-0.1, 0.1)))
        sp.twig(start, mid, 0.013)
        sp.twig(mid, tip, 0.007)
        for j in range((3, 4, 5)[level]):
            t = r(0.12, 1.08)
            base = mid.lerp(tip, t)
            a1 = a + j * 2.4 + i * 0.37
            end = base + Vector(
                (cos(a1) * r(0.12, 0.32), sin(a1) * r(0.12, 0.32), r(-0.28, 0.28))
            )
            sp.twig(base, end, 0.0045)
            count = (6, 8, 10)[level]
            for h in range(count):
                p = base.lerp(end, (h + 0.31) / count)
                size = r(0.067, 0.153) * (1.55, 1.19, 1)[level]
                sp.leaf(p, a1 + h * 2.4, r(-1.04, 1.22), size, rng.choice(MIX[tone]))
    return sp.mesh(f"Bud • {tone} • {level}", materials)


def populate(trees, anchors, col, mats):
    pigments = [pigment(i) for i in range(len(TINTS))] + [mats["Bark"]]
    cache = {}
    for ti, t in enumerate(trees):
        rng = Random(t["seed"])
        r = rng.uniform
        for j, (x, y, z, rad, tone) in enumerate(
            anchors[t["first"] : t["first"] + t["count"]]
        ):
            key = tone, t["lod"]
            if key not in cache:
                cache[key] = prototype(*key, pigments)
            obj = bpy.data.objects.new(f"Crown {ti:03d}.{j:02d}", cache[key])
            col.objects.link(obj)
            obj.location = x, y, z
            obj.rotation_euler = r(-0.36, 0.36), r(-0.36, 0.36), r(0, tau)
            obj.scale = rad * r(0.94, 1.24), rad * r(0.99, 1.21), rad * r(0.84, 1.21)
    print("Instanced tree crowns:", len(anchors), "on", len(trees), "trees", flush=True)
    # A few windrows of broad curled leaves on the paths, built in 3D.
    rng = Random(10027)
    r = rng.uniform
    sp = Spray(rng)
    for i in range(198):
        cx = r(-65, 65)
        cy = r(-15, 9)
        if i % 3:
            cy = rng.choice([-5.204, 1.56, 8.51, -9.15, -14.19]) + r(-0.35, 0.35)
        for _ in range(rng.randint(6, 28)):
            x = cx + rng.gauss(0, 1.25)
            y = cy + rng.gauss(0, 0.39)
            if abs(x) > 40 and (y > 2.2 or y < -6.22):
                continue
            z = 0.0345 if -5.83 < y < 1.95 else 0.0185
            if -5.68 < y < -5.51 or 1.60 < y < 1.8:
                z = 0.048
            sp.leaf(
                Vector((x, y, z)),
                r(0, tau),
                0,
                r(0.055, 0.158),
                rng.choice((3, 4, 5, 6, 7, 7, 7, 8, 9)),
                True,
            )
    obj = bpy.data.objects.new(
        "Windfall • College Walk", sp.mesh("Fallen plane leaves", pigments)
    )
    col.objects.link(obj)


def detail(col, mats):
    """Irregular turf around the avenue, plus the dark ribs and caps of the old gas lamps."""
    rng = Random(75231)
    r = rng.uniform
    palette = [
        mats[k]
        for k in [
            "Grass",
            "Grass2",
            "Grass3",
            "Leaf0",
            "Leaf1",
            "Leaf2",
            "Leaf3",
            "Metal",
            "Black",
            "CopperDark",
        ]
    ]

    def attach(name, sp):
        ob = bpy.data.objects.new(name, sp.mesh(name, palette))
        col.objects.link(ob)
        return ob

    blades = Spray(rng)
    for j in range(1750):
        x = r(-0.5, 0.5)
        y = r(-0.5, 0.5)
        for k in range(3):
            u, v = r(-0.048, 0.048), r(-0.048, 0.048)
            z = r(0.021, 0.072)
            a = r(0, tau)
            dx = cos(a) * 0.004
            dy = sin(a) * 0.004
            i = len(blades.pts)
            blades.pts.extend(
                [(x + dx, y + dy, -0.004), (x - dx, y - dy, -0.004), (x + u, y + v, z)]
            )
            blades.faces.append((i, i + 1, i + 2))
            blades.mi.append(rng.choice([0, 1, 1, 1, 2, 3, 4, 5]))
    tuft = blades.mesh("Turf | rye and fescue", palette)
    for side in (-1, 1):
        for x in range(-81, 82):
            if not 48 <= abs(x) <= 81:
                continue
            for j in range(4):
                ob = bpy.data.objects.new("Turf | College Walk", tuft)
                col.objects.link(ob)
                ob.location = x, -2 + side * (5.21 + j), 0.118
                ob.rotation_euler.z = rng.randrange(4) * tau / 4
                ob.scale.z = r(0.63, 1.14)
    sp = Spray(rng)

    def pt(x, y, a, rad, h):
        return Vector((x + cos(a) * rad, y + sin(a) * rad, h))

    for x in range(-112, 113, 16):
        if x == 0:
            continue
        for sign in (-1, 1):
            y = -2 + sign * 4.58
            for j in range(8):
                a = j * tau / 8

                for ra, rb, za, zb in [
                    (0.115, 0.093, 1.21, 2.82),
                    (0.093, 0.073, 2.82, 4.53),
                    (0.22, 0.34, 4.76, 4.95),
                    (0.34, 0.353, 4.95, 5.18),
                    (0.353, 0.291, 5.18, 5.44),
                    (0.292, 0.316, 5.44, 5.50),
                ]:
                    sp.twig(
                        pt(x, y, a, ra, za),
                        pt(x, y, a, rb, zb),
                        0.026 if za > 4 else 0.018,
                    )
                    sp.mi[-3:] = [7] * 3
            for h, rad, d in [
                (0.09, 0.303, 0.035),
                (0.34, 0.26, 0.028),
                (1.1, 0.173, 0.023),
                (1.18, 0.136, 0.026),
                (4.5, 0.113, 0.019),
                (4.86, 0.326, 0.025),
                (5.14, 0.345, 0.014),
                (5.44, 0.315, 0.021),
            ]:
                for j in range(24):
                    a = j * tau / 24
                    p = pt(x, y, a, rad, h)
                    a += tau / 24
                    sp.twig(p, pt(x, y, a, rad, h), d)
                    sp.mi[-3:] = [8] * 3
    attach("Reeded lampposts | cage and collars", sp)
