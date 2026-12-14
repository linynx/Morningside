"""Build the editable Blender edition and optionally render one or more cameras."""

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from photography import daylight, metal_device, optics, surface, uv_metres

out = root / "output" / "Golden"
out.mkdir(exist_ok=True)
args = argparse.ArgumentParser()
args.add_argument("--cameras", default="Low,Steps,College Walk")
args.add_argument("--size", type=int, default=2048)
args.add_argument("--samples", type=int, default=40)
args.add_argument("--test", action="store_true")
args.add_argument("--scene", default=str(root / "output/scene.json"))
args.add_argument("--cpu", action="store_true")
args = args.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.name = "Morningside | Manhattan"
scene.unit_settings.system = "METRIC"
scene.render.engine = "CYCLES"
scene.render.resolution_x = args.size
scene.render.resolution_y = round(args.size * 9 / 16)
scene.render.resolution_percentage = 100
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.cycles.caustics_reflective = False
scene.cycles.caustics_refractive = False
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.015
scene.cycles.use_light_tree = True
scene.render.use_persistent_data = True
if not args.cpu:
    metal_device(scene)
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 2
scene.cycles.sample_clamp_indirect = 4.5
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0.16


def collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c


rig = collection("00 / Cameras and sun")


def light(name, typ, pos, energy, color, angle=0.04, size=1):
    data = bpy.data.lights.new(name, typ)
    data.energy = energy
    data.color = color
    if typ == "SUN":
        data.angle = angle
    if typ == "POINT":
        data.shadow_soft_size = size
    o = bpy.data.objects.new(name, data)
    rig.objects.link(o)
    o.location = pos
    return o


sun = daylight(scene, light)
optics(scene)
lowlight = light(
    "Rotunda | oculus", "POINT", (0, 102, 21), 4600, (1, 0.86, 0.63), size=4.5
)
for x in (-15, 0, 15):
    light(
        "Main reading room", "POINT", (x, -114.4, 12.8), 3400, (1, 0.82, 0.55), size=2.6
    )
light("Lerner gallery", "POINT", (-84, -100, 9.1), 3500, (0.9, 0.97, 1), size=2)
light("Lerner ramp", "POINT", (-79, -101, 3.85), 800, (1, 0.91, 0.73), size=1.1)
light("Chapel", "POINT", (87, 102, 15), 3000, (1, 0.8, 0.61), size=2)
with open(args.scene) as f:
    src = json.load(f)


mats = {name: surface(name, clr) for name, clr in src["materials"].items()}
mats["Oculus blue"] = surface("Oculus blue", (45, 77, 109))
mats["CutStone"] = surface("CutStone", (176, 165, 152))
groups = defaultdict(list)
trees = []
anchors = []
for m in src.pop("meshes"):
    if "trees" in m:
        trees = m["trees"]
        anchors = m["anchors"]
    if m["name"] != "Garden • Crowns":
        groups[m["name"]].append(m)
structures = {b["name"]: b for b in src["buildings"]}
layers = {}
campus = collection("01 / Morningside")
context = collection("02 / Public realm")
for label, parts in groups.items():
    name, _, level = label.partition(" • ")
    name = {
        "Low": "Low Library",
        "Butler": "Butler Library",
        "Chapel": "St. Paul's Chapel",
    }.get(name, name)
    if name not in layers:
        layers[name] = collection(name, campus if name in structures else context)
    points = []
    faces = []
    mi = []
    slots = []
    for part in parts:
        mat = part["material"]
        if "Level " in label and mat == "BrickBrown":
            mat = "Columbia_Oak"
        v = part["vertices"]
        ii = part["indices"]
        start = len(points)
        if mat not in slots:
            slots.append(mat)
        points.extend(zip(*[iter(v)] * 3))
        indices = iter(i + start for i in ii)
        faces.extend(zip(indices, indices, indices))
        mi.extend([slots.index(mat)] * (len(ii) // 3))
    if label == "Low • Rotunda and portico":
        # The inner suspended vault used to share a window swatch.
        slots.append("Oculus blue")
        for n, face in enumerate(faces):
            if (
                slots[mi[n]] == "Columbia_LeadGlass"
                and min(points[k][2] for k in face) > 30.3
                and max((points[k][1] - 102) ** 2 + points[k][0] ** 2 for k in face)
                < 123
            ):
                mi[n] = len(slots) - 1
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata(points, [], faces)
    for mat in slots:
        mesh.materials.append(mats[mat])
    mesh.polygons.foreach_set("material_index", mi)
    mesh.validate(verbose=False)
    mesh.update()
    # Use finer-grain honed stone on the long stair runs, without wall joints.
    if label.startswith("Ground • Terraces") and "Limestone" in slots:
        i = slots.index("Limestone")
        mesh.materials[i] = mats["CutStone"]
        slots[i] = "CutStone"
    uv_metres(mesh, slots)
    if label == "Low • Alma Mater":
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(33))
    o = bpy.data.objects.new(label, mesh)
    layers[name].objects.link(o)
    if name in structures:
        b = structures[name]
        o["NYC building ID"] = str(b.get("city_id") or "estimated")
        o["Evidence"] = b.get("source") or "See data/floors.json"
        if level.startswith("Level "):
            ident = level[6:]
            o["Level"] = ident
            o["Elevation (model m)"] = b["z"][b["levels"].index(ident)]
            o["Interpretation"] = (
                "Approximate reconstruction, not a measured floor plan."
            )
del groups
if trees:
    from canopy import detail, populate

    detail(collection("05 / Avenue details"), mats)
    populate(trees, anchors, collection("03 / Platanus and maple"), mats)
from campus_life import build_life

build_life(collection("04 / Between classes"))
cameras = {}


def camera(name, point, target, lens, shift=0):
    c = bpy.data.cameras.new(name)
    c.lens = lens
    c.clip_end = 3000
    c.clip_start = 0.07
    c.shift_y = shift
    o = bpy.data.objects.new(name, c)
    rig.objects.link(o)
    o.location = point
    o.rotation_euler = (
        (Vector(target) - Vector(point)).to_track_quat("-Z", "Y").to_euler()
    )
    cameras[name] = o


camera("Low", (-8.45, 20.77, 3.22), (0.46, 78, 14.42), 24.35, 0.065)
camera("Portico", (-7.7, 9, 1.64), (0, 86, 14.1), 33.5, 0.070)
camera("After Rain", (-5.3, -26.1, 1.50), (1, 85, 11.85), 42, 0.086)
camera("October", (-24.7, -2.7, 1.42), (-12, 25, 6), 29, 0.036)
camera("Dusk", (46, -1.92, 1.64), (-16, -2, 5.9), 35, 0.01)
camera("Steps", (0, 22.7, 3.42), (0, 74, 15.6), 26.1, 0.066)
camera("Facade", (-7.2, 19.34, 3.59), (0.2, 75.5, 14.66), 25, 0.066)
camera("Alma", (-5.8, 39.1, 3.29), (-1.35, 55, 9), 22.5, 0.036)
camera("Avenue", (39, -2.54, 0.88), (-21, -1.9, 4.05), 37, 0.046)
camera("Promenade", (-18.5, -3.2, 1.38), (0, 78, 13.65), 33, 0.065)
camera("Steps at four", (4, 22.2, 3.18), (0.5, 79, 14.7), 25.3, 0.085)
camera("Bronze", (2.8, 44.2, 4.75), (0, 49, 6.83), 35, 0.023)
camera("Sundial", (-1.9, -23.8, 1.43), (0.1, 90, 13.9), 39, 0.07)
camera("Water", (-27.2, 25.55, 3.33), (-6, 59, 12.3), 23, 0.043)
camera("Sculpture", (0.8, 42, 6.15), (0, 49, 6.6), 33)
camera("Ionic", (1, 63, 8), (0, 75, 16), 22)
camera("Quad", (20.6, -5.39, 1.67), (1, 83, 14.8), 35, 0.056)
camera("Crown", (-0.46, -34.3, 1.54), (-0.32, 88, 13.4), 43, 0.074)
camera("Gilt", (-3.75, 42.21, 4.9), (0.14, 49.35, 6.82), 41, 0.032)
camera("Morning", (-17.43, -5.4, 1.37), (-0.18, 80, 14.6), 32, 0.045)
camera("West", (-47.2, -3.1, 1.65), (-8, 5.1, 3.8), 36, 0.012)
camera("Arcade", (-12.7, 70.1, 10.57), (4.9, 63, 12.7), 23, 0.04)
camera("Last Sun", (15.2, 63, 8.12), (-12, 14, 4.8), 28, 0.015)
camera("Puddles", (9.35, -10.5, 0.63), (-0.2, 71, 14.2), 30, 0.06)
camera("Hudson", (8, 1.75, 1.56), (-63, -1.9, 5.2), 28, 0.02)
camera("Campus", (215, -392, 370), (2, 64, 5), 42)
camera("College Walk", (0, -16, 1.65), (0, 78, 16), 35, 0.039)
camera("Butler", (-14, -28, 4.6), (0, -127, 14.5), 36, 0.025)
camera("South Field", (87, -260, 135), (0, -31, 7), 38)
camera("Chapel", (39, 102, 9.3), (85, 102, 18), 22, 0.072)
camera("Rotunda", (0, 94, 10.65), (0, 105, 14.7), 15, 0.055)
camera("Reading Room", (-23, -117.6, 5.82), (4, -113.3, 7.3), 23, 0.047)
camera("Engineering", (-72, 167, 125), (5, 274, 23), 33)
camera("Lerner", (-71, -57, 5.5), (-86, -103, 7.3), 28, 0.058)
camera("Lerner Hall", (-68, -100.5, 2.9), (-88, -100, 5.1), 18, 0.058)
camera("Nave", (74.5, 102, 7.8), (89, 102, 12.3), 16, 0.081)
camera("Plaza", (17, 10, 11.4), (0, 90, 18), 29, 0.062)
for j, k in enumerate(cameras):
    marker = scene.timeline_markers.new(k, frame=1 + j * 30)
    marker.camera = cameras[k]
from sequence import animate

animate(scene, collection("06 / Autumn dolly"), mats)
scene.frame_set(1)
scene.camera = cameras["Low"]
scene.render.filepath = "//Camera/"
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            v = area.spaces.active
            v.clip_end = 2600
            v.overlay.show_overlays = False
            v.shading.color_type = "MATERIAL"
            v.shading.show_cavity = True
            v.shading.cavity_type = "BOTH"
            v.region_3d.view_distance = 185
            v.region_3d.view_location = (0, 77, 6)
            v.region_3d.view_perspective = "CAMERA"
if not args.test:
    bpy.ops.file.pack_all()
    print(
        "Packed images", sum(bool(i.packed_file) for i in bpy.data.images), flush=True
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "Morningside.blend"), compress=True)
for key in args.cameras.split(","):
    if key:
        scene.frame_set(list(cameras).index(key) * 30 + 1)
        scene.camera = cameras[key]
        scene.view_settings.exposure = (
            0.59 if key in ("Rotunda", "Reading Room", "Lerner Hall", "Nave") else 0.16
        )
        scene.render.filepath = str(out / (key + ".png"))
        bpy.ops.render.render(write_still=True)
