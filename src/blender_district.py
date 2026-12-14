"""Build and inspect the independent district edition in background Blender 5.

See output/blender-district/README.md for the three preparation commands.
"""

import argparse
from collections import defaultdict
import json
import math
import os
from math import sin, cos, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
out = root / "output/blender-district"
web = root / (os.environ.get("WEB_DIST") or "web/dist") / "assets"
source = root / "output/district"
edition = out / "Morningside District.blend"


def load(path):
    return json.loads(path.read_text())


def glazing(mat):
    """A thin sheet, so sunlight passes through without a volume boundary."""
    nt = mat.node_tree
    nt.nodes.clear()

    def add(kind, x, y):
        n = nt.nodes.new("ShaderNode" + kind)
        n.location = x, y
        return n

    link = nt.links.new
    clear = add("BsdfTransparent", -480, 0)
    clear.inputs[0].default_value = (0.824, 0.887, 0.914, 1)
    spec = add("BsdfPrincipled", -480, -180)
    spec.inputs["Base Color"].default_value = (0.81, 0.888, 0.976, 1)
    spec.inputs["Metallic"].default_value = 1
    spec.inputs["Roughness"].default_value = 0.086
    # A flat sheet can have opposite winding on adjacent façades.
    # Layer Weight's Facing term works on either side.
    angle = add("LayerWeight", -960, 270)
    angle.inputs["Blend"].default_value = 0.50
    fall = add("Math", -755, 265)
    fall.operation = "POWER"
    fall.inputs[1].default_value = 4
    link(angle.outputs["Facing"], fall.inputs[0])
    fresnel = add("Math", -480, 255)
    fresnel.operation = "MULTIPLY_ADD"
    fresnel.inputs[1].default_value = 0.89
    fresnel.inputs[2].default_value = 0.11
    link(fall.outputs[0], fresnel.inputs[0])
    mix = add("MixShader", -90, 30)
    link(fresnel.outputs[0], mix.inputs[0])
    link(clear.outputs[0], mix.inputs[1])
    link(spec.outputs[0], mix.inputs[2])
    link(mix.outputs[0], add("OutputMaterial", 138, 30).inputs["Surface"])


def ortho(mat, weight):
    """Same rotated, two-resolution NYS ortho lookup as the online viewer."""
    nt = mat.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    dst = bs.inputs["Base Color"]

    def new(kind, x, y):
        n = nt.nodes.new("ShaderNode" + kind)
        n.location = x, y
        return n

    link = nt.links.new
    coord = new("NewGeometry", -2300, -1150)
    # Use the web's column-major mat2() exactly. World XYZ here is east/north/up.
    a, b = 0.881138447, 0.472858369
    dot = []
    for i, axis in enumerate(((a, b, 0), (-b, a, 0))):
        n = new("VectorMath", -2100, -1140 - 235 * i)
        n.operation = "DOT_PRODUCT"
        n.inputs[1].default_value = axis
        link(coord.outputs["Position"], n.inputs[0])
        dot.append(n.outputs["Value"])
    point = new("CombineXYZ", -1870, -1120)
    for i in range(2):
        link(dot[i], point.inputs[i])
    shifted = new("VectorMath", -1660, -1120)
    shifted.operation = "ADD"
    shifted.inputs[1].default_value = (17.15 * a - 19.021001, -17.15 * b + 5.808792, 0)
    link(point.outputs[0], shifted.inputs[0])
    bound = new("VectorMath", -1440, -820)
    bound.operation = "ABSOLUTE"
    link(shifted.outputs[0], bound.inputs[0])
    split = new("SeparateXYZ", -1240, -820)
    link(bound.outputs[0], split.inputs[0])
    extent = new("Math", -1070, -800)
    extent.operation = "MAXIMUM"
    for i in range(2):
        link(split.outputs[i], extent.inputs[i])
    fade = new("MapRange", -890, -800)
    fade.inputs[1].default_value = 474
    fade.inputs[2].default_value = 509
    fade.interpolation_type = "SMOOTHSTEP"
    link(extent.outputs[0], fade.inputs[0])
    blend = new("MixRGB", -650, -980)
    link(fade.outputs[0], blend.inputs[0])
    for i, (label, span) in enumerate((("quad", 1024), ("heights", 2820))):
        uv = new("VectorMath", -1390, -1130 - i * 345)
        uv.operation = "MULTIPLY_ADD"
        uv.inputs[1].default_value = (1 / span, 1 / span, 0)
        uv.inputs[2].default_value = (0.5, 0.5, 0)
        link(shifted.outputs[0], uv.inputs[0])
        sample = new("TexImage", -1090, -1130 - i * 345)
        sample.image = bpy.data.images.load(
            str(web / (label + "-ortho.webp")), check_existing=True
        )
        sample.extension = "EXTEND"
        link(uv.outputs[0], sample.inputs[0])
        link(sample.outputs[0], blend.inputs[i + 1])
    tint = new("MixRGB", -380, -890)
    tint.inputs[0].default_value = weight
    if dst.links:
        link(dst.links[0].from_socket, tint.inputs[1])
    else:
        tint.inputs[1].default_value = dst.default_value
    link(blend.outputs[0], tint.inputs[2])
    link(tint.outputs[0], dst)


def grove(base, trees):
    from canopy import MIX, Spray

    col = base.collection("07 / Street and park trees")
    pigments = [
        bpy.data.materials[f"November | chlorophyll {i:02d}"] for i in range(10)
    ]
    pigments.append(base.mats["Bark"])

    # Linked meshes: use a few crowns per tint, retain one editable transform
    # for each inventory point. In local coordinates the tree is 3 m x 9 m.
    def make(tone, variant):
        rng = Random(3301 + 32 * tone + variant)
        r = rng.uniform
        plant = Spray(rng)
        hub = Vector((0.07, -0.082, 3.44 + r(-0.5, 0.6)))
        plant.twig(Vector((0, 0, -0.52)), hub, 0.245)
        for j in range(3):
            angle = 2.094 * j
            arm = 0.35 if j == 0 else 1.91
            tip = Vector(
                (arm * cos(angle), arm * sin(angle), 7.04 if j == 0 else r(5.13, 6.00))
            )
            plant.twig(hub, tip, 0.111)
            for k in range(9):
                a = 2.4 * k + r(-0.26, 0.36)
                h = r(-0.82, 0.88)
                width = r(1.22, 2.0) if j == 0 else r(0.90, 1.48)
                ray = Vector((cos(a), sin(a), h))
                mid = tip + ray * width
                plant.twig(tip, mid, 0.048)
                for branch in range(3):
                    az = a + 2.4 * branch
                    end = mid + Vector((cos(az) * 0.65, sin(az) * 0.65, r(-0.72, 0.75)))
                    plant.twig(mid, end, 0.022)
                    for leaf in range(9):
                        p = mid.lerp(end, (leaf + 0.24) / 9)
                        plant.leaf(
                            p,
                            az + 2.4 * leaf,
                            r(-0.91, 1.12),
                            r(0.26, 0.59),
                            rng.choice(MIX[tone]),
                        )
        return plant.mesh(f"Block canopy {tone}.{variant}", pigments)

    prototypes = {}
    for i, (x, y, z, height, radius, tone) in enumerate(trees):
        k = (tone, i % 4)
        if k not in prototypes:
            prototypes[k] = make(*k)
        obj = bpy.data.objects.new(f"District tree {i:04d}", prototypes[k])
        col.objects.link(obj)
        obj.location = x, y, z
        obj.rotation_euler.z = x * 31.6 + y * 17.4
        obj.scale = radius / 3, radius / 3, height / 9
        obj["Inventory index"] = i
        obj["Nominal height m"] = height
        obj["Nominal radius m"] = radius


def streets(base):
    from photography import rgb

    col = base.collection("08 / Broadway and Amsterdam")
    data = load(out / "streets.json")
    batches = defaultdict(list)
    for part in data["parts"]:
        xyz = np.array(part["positions"]).reshape(-1, 3)
        tri = np.array(part["indices"]).reshape(-1, 3)
        for hexes, strength, *pose in part["poses"]:
            m = np.array(pose).reshape(4, 4)
            v = xyz @ m[:3, :3] + m[3, :3]
            v = v[:, [0, 2, 1]]
            v[:, 1] *= -1
            batches[(part["label"], hexes, strength)].append((v, tri))
    for (label, color, light), parts in batches.items():
        mat = bpy.data.materials.new("Enamel " + color)
        mat.diffuse_color = rgb(bytes.fromhex(color))
        mat.use_nodes = True
        bs = mat.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = mat.diffuse_color
        bs.inputs["Roughness"].default_value = 0.48
        bs.inputs["Metallic"].default_value = 0.15
        if light > 1:
            bs.inputs["Emission Color"].default_value = mat.diffuse_color
            bs.inputs["Emission Strength"].default_value = light
        verts, faces = [], []
        for v, f in parts:
            faces.extend((f + len(verts)).tolist())
            verts.extend(v.tolist())
        me = bpy.data.meshes.new(f"{label} • {color}")
        me.from_pydata(verts, [], faces)
        me.materials.append(mat)
        me.update()
        obj = bpy.data.objects.new(me.name, me)
        col.objects.link(obj)
        obj["Components"] = len(parts)
    return data["stats"]


def traffic(base):
    """Shared meshes on the web game's 24 fps vehicle paths."""
    from photography import rgb

    data = load(out / "traffic.json")
    col = base.collection("09 / Traffic | 24 fps")
    palette, shapes = {}, {}
    for shape in data["meshes"]:
        label = f"Rolling stock {shape['id']:02d}"
        mesh = bpy.data.meshes.new(label)
        xyz = np.array(shape["px"]).reshape(-1, 3)[:, [0, 2, 1]]
        xyz[:, 1] *= -1
        mesh.from_pydata(
            xyz.tolist(), [], np.array(shape["faces"]).reshape(-1, 3).tolist()
        )
        tints = sorted(set(shape["paint"]))
        for tone in tints:
            if tone not in palette:
                mat = bpy.data.materials.new("Coachwork | " + tone)
                mat.use_nodes = True
                mat.diffuse_color = rgb(bytes.fromhex(tone))
                bs = mat.node_tree.nodes.get("Principled BSDF")
                bs.inputs["Base Color"].default_value = mat.diffuse_color
                bs.inputs["Metallic"].default_value = 0.32
                bs.inputs["Roughness"].default_value = 0.235
                bs.inputs["Coat Weight"].default_value = 0.62
                palette[tone] = mat
            mesh.materials.append(palette[tone])
        mesh.polygons.foreach_set(
            "material_index", [tints.index(t) for t in shape["paint"]]
        )
        mesh.validate()
        mesh.update()
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(42))
        shapes[shape["id"]] = mesh
    for i, car in enumerate(data["fleet"]):
        label = "Van" if car["van"] else "Sedan"
        o = bpy.data.objects.new(f"{label} | {i:02d}", shapes[car["id"]])
        col.objects.link(o)
        o.rotation_mode = "YXZ"
        for frame, x, y, z, pitch, roll, yaw in car["keys"]:
            o.location = x, y, z
            o.rotation_euler = pitch, roll, yaw
            o.keyframe_insert("location", frame=frame)
            o.keyframe_insert("rotation_euler", frame=frame)
    return len(data["fleet"])


def weathering(base):
    """Give the flat oxidized copper a mottled finish at metre scale."""
    for name, mat in base.mats.items():
        if not name.startswith("Verdigris"):
            continue
        nt = mat.node_tree
        bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = 0.615
        bs.inputs["Metallic"].default_value = 0.145
        coords = nt.nodes.new("ShaderNodeTexCoord")
        coords.location = -900, 410
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.location = -640, 410
        noise.inputs["Scale"].default_value = 0.68
        noise.inputs["Detail"].default_value = 6.6
        noise.inputs["Roughness"].default_value = 0.735
        nt.links.new(coords.outputs["Object"], noise.inputs[0])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.location = -260, 410
        for stop, value, gain in zip(
            ramp.color_ramp.elements, (0.31, 0.73), (0.38, 0.93)
        ):
            stop.position = value
            stop.color = tuple(gain * k for k in mat.diffuse_color[:3]) + (1,)
        nt.links.new(noise.outputs[0], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], bs.inputs["Base Color"])


def build(args):
    argv = sys.argv
    # Existing builder supplies scanned materials, the editable level collections,
    # sculpture, interior lights and animated dolly. --test suppresses old saves.
    sys.argv = [
        "blender",
        "--",
        "--test",
        "--size",
        "2560",
        "--samples",
        "48",
        "--scene",
        str(out / "render.json"),
        "--cameras",
        "",
    ]
    try:
        import blender_scene as base
    finally:
        sys.argv = argv
    scene = base.scene
    scene.name = "Morningside | Campus and district"
    district = base.src["district"]
    spec, openings = load(source / "manifest.json"), load(out / "openings.json")
    assert spec["sha256_scene"] == openings["sourceHash"]
    scene["District SHA256"] = spec["sha256_scene"]
    scene["Datum m"] = district["datum"]
    scene["Campus openings"] = openings["total"]
    scene["Neighbor envelopes"] = district["neighbors"]
    scene["Neighbor panes"] = district["window_quads"]
    scene["Campus trees"] = len(base.trees)
    scene["Inventory trees"] = len(district["trees"])
    scene["Notes"] = (
        "Measured footprints where available. Segmentation, openings, interiors and trees are interpretive."
    )
    for b in base.structures.values():
        group = base.layers[b["name"]]
        group["Official floor labels"] = (
            ", ".join(b.get("confirmed_levels") or []) or "None recorded"
        )
        for level in b["levels"]:
            obj = bpy.data.objects[f"{b['name']} • Level {level}"]
            obj["Label in source record"] = level in (b.get("confirmed_levels") or [])
        if b["name"] in openings["openings"]:
            group["Reconstructed openings"] = openings["openings"][b["name"]]
    glazing(base.mats["District glazing"])
    maps = {
        "Roof": 0.71,
        "Grey": 0.71,
        "Shade": 0.71,
        "Sidewalk": 0.44,
        "Road": 0.41,
        "Grass": 0.22,
    }
    for tag, amount in maps.items():
        mat = base.mats[tag].copy()
        mat.name = "District | Ortho + " + tag
        ortho(mat, amount)
        for o in base.layers["District"].objects:
            for s in o.material_slots:
                if s.material == base.mats[tag]:
                    s.material = mat
    grove(base, district["trees"])
    scene["Street fittings"] = streets(base)["components"]
    scene["Traffic"] = traffic(base)
    weathering(base)
    scene.view_settings.exposure = -0.085
    for i, (name, eye, point, lens) in enumerate(
        [
            ("Above Low", (-81, -46, 68), (6, 91, 18), 42),
            ("The Heights", (-268, -368, 311), (0, 57, 0), 36),
            ("South Court", (70, -212, 99), (5, 4, 12), 37),
        ]
    ):
        base.camera(name, eye, point, lens)
        scene.timeline_markers.new(name, frame=1111 + 30 * i).camera = base.cameras[
            name
        ]
    base.camera("Jerome Greene", (88, -47, 93), (181, 46, 21), 43)
    scene.timeline_markers.new("Jerome Greene", frame=1186).camera = base.cameras["Jerome Greene"]
    for frame, name, eye, target, lens in [
        (1190, "Uris Lawn", (.26, 136.89, 7.58), (.22, 172.12, 16.37), 20),
        (1194, "Plane Tree", (-85.14, 136.01, 6.72), (-79.28, 142.92, 8.35), 20),
        (1198, "West Porch", (51.82, 95.86, 7.53), (68, 101.43, 12.26), 21),
        (1393, "Broadway Gate", (-144,-2.49,1.29), (-116,-3.1,6.77), 25),
        (1397, "Letters", (-124.78,-7.01,1.51), (-116.35,-11.36,3.61), 19),
        (1401, "Amsterdam Gate", (143,-3.95,4.37), (117.8,-3.13,9.52), 25),
        (1405, "Cherry Walk", (74.27,-3.39,3.73), (115,-3.11,6.06), 25),
        (1409, "Furnald Gate", (-90.2,-65,1.73), (-99.7,-63.4,2.51),20),
        (1413, "South Court West", (-73,-70,2.99), (-85,-96,7.63),20),
        (1417, "John Jay", (65,-91,3.12), (83,-135,13.8),22),
        (1421, "Residence Wings", (74,-86,52), (102,-88,13),24),
        (1425, "Pupin Terrace", (-62.4,239.38,8.14), (-62.22,279.02,21.32),17),
        (1429, "Schapiro Court", (-33.43,240.45,15.59), (.4,267.9,23.91),20),
        (1433, "Mudd Plaza", (42.57,244.65,7.38), (47.15,269.34,11.55),19),
        (1437, "Science Walk", (-62.25,251.2,8.16), (-92.51,265.3,10.68),19),
        (1441, "Wien Garden", (215.94,42.22,4.85), (232.55,42.24,8.00),17),
        (1445, "Ancel Square", (170.13,88.71,9.78), (193.32,126,21.18),17),
        (1449, "Revson", (129.41,36.12,9.81), (163.02,38.47,17.48),19),
        (1453, "Townhouses", (205.13,106.27,9.85), (233.42,96.44,16.02),17),
        (1457, "Wien Walk", (215.49,21.03,4.65), (224.6,46.47,9.4),19),
    ]:
        base.camera(name, eye, target, lens)
        scene.timeline_markers.new(name, frame=frame).camera = base.cameras[name]
    scene.world.mist_settings.start = 16
    scene.world.mist_settings.depth = 984
    for n in scene.compositing_node_group.nodes:
        if n.type == "MATH" and n.operation == "MULTIPLY":
            n.inputs[1].default_value = 0.144
    scene.frame_end=max(scene.frame_end,1457)
    scene.frame_set(1111)
    scene.camera = base.cameras["Above Low"]
    scene.render.filepath = "//Camera/"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(edition), compress=True)


def verify():
    scene = bpy.context.scene
    spec, openings = load(source / "manifest.json"), load(out / "openings.json")
    assert spec["sha256_scene"] == scene["District SHA256"] == openings["sourceHash"]
    levels = 0
    model = load(out / "render.json")
    # Compare every retained vertex in source order, including new setback
    # outlines and court walls. Leaf clusters are rebuilt separately.
    parts = defaultdict(list)
    for m in model["meshes"]:
        if m["name"] != "Garden • Crowns":
            parts[m["name"]].append(m["vertices"])
    verified_vertices = 0
    hall = {}
    for name, pieces in parts.items():
        obj = bpy.data.objects[name]
        actual = np.empty(len(obj.data.vertices) * 3, dtype=np.float32)
        obj.data.vertices.foreach_get("co", actual)
        expected = np.concatenate([np.asarray(piece, dtype=np.float32) for piece in pieces])
        assert np.isfinite(actual).all() and np.array_equal(expected, actual), name
        verified_vertices += len(actual) // 3
        if name.startswith("Jerome Greene Hall • "):
            hall[name] = dict(vertices=len(actual)//3, max_z_m=round(float(actual[2::3].max()), 3))
    for item in model["buildings"]:
        for level in item["levels"]:
            o = bpy.data.objects[f"{item['name']} • Level {level}"]
            assert o["Level"] == level and o.data.polygons
            assert math.isclose(
                o["Elevation (model m)"],
                item["z"][item["levels"].index(level)],
                abs_tol=0.0002,
            )
            levels += o["Label in source record"]
    for name, n in openings["openings"].items():
        pane = bpy.data.objects[name + " • Through glass"]
        assert (
            len(pane.data.polygons) == n * 2
            and pane.active_material.name == "District glazing"
        )
    report = {
        "scene": scene.name,
        "source_sha256": scene["District SHA256"],
        "source_label_matches": levels,
        "source_vertex_groups": len(parts),
        "source_vertices_checked": verified_vertices,
        "jerome_greene_hall": hall,
        "openings": openings["total"],
        "campus_trees": scene["Campus trees"],
        "neighbor_envelopes": scene["Neighbor envelopes"],
        "neighbor_panes": scene["Neighbor panes"],
        "street_components": scene["Street fittings"],
    }
    # Blender mesh.validate collapses triangles with identical index sets.
    # Recount the raw source duplicates independently before comparing totals.
    for kind in ("Terrain", "Blocks"):
        tag = "District • " + kind
        actual = sum(
            len(o.data.polygons) for o in scene.objects if o.name.startswith(tag)
        )
        duplicates = 0
        for m in model["meshes"]:
            if not m["name"].startswith(tag):
                continue
            faces = np.sort(
                np.asarray(m["indices"], dtype=np.int64).reshape(-1, 3), axis=1
            )
            n = len(m["vertices"]) // 3
            keys = faces @ [n * n, n, 1]
            duplicates += len(keys) - np.unique(keys).size
        assert actual + duplicates == spec["triangles"][tag], (
            kind,
            actual,
            spec["triangles"][tag],
        )
        report[kind + "_duplicate_faces"] = duplicates
        report[kind] = actual
    trees = [o for o in scene.objects if o.name.startswith("District tree ")]
    assert len(trees) == spec["tree_count"]
    for tree in trees:
        p = model["district"]["trees"][tree["Inventory index"]]
        assert (tree.location - Vector(p[:3])).length < 0.0002
    cars = bpy.data.collections["09 / Traffic | 24 fps"].objects
    assert len(cars) == 46 and all(
        c.animation_data and c.animation_data.action for c in cars
    )
    frame = scene.frame_current
    scene.frame_set(1)
    before = [c.location.copy() for c in cars]
    scene.frame_set(697)
    assert all((p-c.location).length>.1 for p,c in zip(before,cars))
    scene.frame_set(frame)
    report["animated_traffic"] = len(cars)
    report["district_trees"] = len(trees)
    for tag in ("quad-ortho.webp", "heights-ortho.webp"):
        assert bpy.data.images[tag].packed_file
    (out / "District-check.json").write_text(json.dumps(report, indent=2))
    print(report, flush=True)


def render(args):
    from photography import metal_device

    scene = bpy.context.scene
    metal_device(scene)
    scene.render.resolution_x = args.size
    scene.render.resolution_y = round(args.size * 9 / 16)
    scene.cycles.samples = args.samples
    for name in args.render.split(","):
        frame = next(m.frame for m in scene.timeline_markers if m.camera.name == name)
        scene.frame_set(frame)
        scene.camera = bpy.data.objects[name]
        scene.view_settings.exposure = (
            1.48 if name in ("Wien Walk","Wien Garden")
            else .69 if name in ("Revson","Townhouses")
            else .51 if name=="Ancel Square"
            else 1.42 if name == "Science Walk"
            else 1.17 if name == "Pupin Terrace"
            else .51 if name == "Mudd Plaza"
            else 0.275
            if name in ("Rotunda", "Reading Room", "Lerner Hall", "Nave")
            else -0.085
        )
        scene.render.filepath = str(out / (args.prefix + name + ".png"))
        print("Rendering", name, args.size, args.samples, flush=True)
        bpy.ops.render.render(write_still=True)


parser = argparse.ArgumentParser()
parser.add_argument("--build", action="store_true")
parser.add_argument("--verify", action="store_true")
parser.add_argument("--render")
parser.add_argument("--size", type=int, default=2304)
parser.add_argument("--samples", type=int, default=32)
parser.add_argument("--prefix", default="")
opts = parser.parse_args(
    sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
)
if opts.build:
    build(opts)
if opts.verify:
    verify()
if opts.render:
    render(opts)
