"""Scans at world scale, damp surfaces, stone weathering and afternoon light (Blender 5)."""

import json
from math import radians
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

SURFACES = Path(__file__).resolve().parents[1] / "data/pbr"
INDEX = json.loads((SURFACES / "sources.json").read_text())
TYPES = {
    "brick": (
        "Brick",
        "BrickRed",
        "BrickClaret",
        "BrickRose",
        "BrickBrown","East umber","East cream","East russet",
        "Columbia_BurntClay",
    ),
    "pavers": ("Path", "Pavers","Ancel clay","Wien graphite"),
    "limestone": ("Pylon Vermont", "Gate granite", "Pylon relief", "Limestone", "Skyline", "Skyline2", "Skyline3"),
    "marble": ("Carrara", "Sculpture edge", "Drapery", "Columbia_Marble", "Columbia_Connemara", "Terrazzo", "Floor"),
    "wood": ("Oak", "Columbia_Oak"),
    "concrete": (
        "CutStone",
        "Ivory",
        "Sidewalk",
        "Band",
        "Sand",
        "Shade",
        "Granite",
        "Columbia_AgedLimestone",
        "Columbia_IndianaLimestone",
        "Columbia_Granite",
        "Mortar",
        "Columbia_Terracotta",
        "Grey",
        "Panel","Stony rose","Jura","Jura edge","Fleck","Axial granite","Pink urn","Urn shadow","Garden ashlar","Garden lip","Garden shadow","Garden shingles","Garden slate","Cap granite","Ravine granite","Relief granite","Granite reveal",
    ),
    "bark": ("Bark","Schist","Ravine gneiss","Ravine moss","Ravine seam"),
    "asphalt": ("Road", "Roof", "Campus slate"),
    "grass": ("Yew green","Yew dark","Yew light","Hedge", "Grass", "Grass2", "Grass3"),
}
MAP = {n: key for key, names in TYPES.items() for n in names}
DIST = {n: INDEX[t]["repeat_m"] for n, t in MAP.items()}
for stone in ("Schist","Ravine gneiss","Ravine moss","Ravine seam"):DIST[stone]=3.44
DIST.update(
    Limestone=4.3, Carrara=1.15, Grass=2.5, Grass2=2.4, Grass3=2.5, Floor=3.4, Columbia_Marble=3.8
)
# The scans give local contrast. Adjust broad colour to match the McKim stone, not the quarry.
TINTS = {
    "CutStone": (176, 165, 152),
    "Path": (151, 87, 70),
    "Ancel clay": (159,115,85),"Wien graphite": (110,99,95),
    "East umber": (125,71,57),"East cream": (186,159,137),"East russet": (154,77,53),
    "Pavers": (148, 76, 56),
    "Limestone": (177, 167, 155),
    "Ivory": (196, 182, 165),
    "Band": (168, 156, 140),
    "Columbia_IndianaLimestone": (188, 177, 164),
    "Columbia_AgedLimestone": (157, 148, 138),
    "Columbia_Marble": (212, 203, 187),
    "Granite": (144, 139, 136),
    "Sand": (181, 168, 154),
    "Mortar": (181, 170, 154),
    "Columbia_GlazedTile": (73, 83, 86),
    "Columbia_TileHighlight": (115, 119, 118),
    "Grass": (94, 113, 49),
    "Grass2": (80, 104, 46),
    "Grass3": (105, 123, 54),
    "Glow": (255, 197, 125),
    "Lamp": (255, 186, 110),
    "Columbia_Opal": (255, 205, 139),
}


def uv_metres(mesh, slots):
    """Per-face box projection, right-handed tangent basis. Preserve mortar size across buildings."""
    if not any(n in MAP for n in slots):
        return
    count = len(mesh.polygons)
    normal = np.empty(count * 3, "f")
    mesh.polygons.foreach_get("normal", normal)
    normal = normal.reshape(-1, 3)
    axis = np.argmax(abs(normal), axis=1)
    sign = np.where(normal[np.arange(count), axis] < 0, -1, 1)
    mat = np.empty(count, "i")
    mesh.polygons.foreach_get("material_index", mat)
    scale = np.array([DIST.get(s, 1) for s in slots])[mat]
    pts = np.empty(len(mesh.vertices) * 3, "f")
    mesh.vertices.foreach_get("co", pts)
    idx = np.empty(len(mesh.loops), "i")
    mesh.loops.foreach_get("vertex_index", idx)
    x, y, z = pts.reshape(-1, 3)[idx].reshape(-1, 3, 3).transpose(2, 0, 1)
    uv = np.empty((count, 3, 2), "f")
    uv[:, :, 0] = (
        np.where(axis[:, None] == 0, y, -x)
        * np.where(axis == 2, -1, 1)[:, None]
        * (sign / scale)[:, None]
    )
    uv[:, :, 1] = np.where(axis[:, None] == 2, y, z) / scale[:, None]
    layer = mesh.uv_layers.new(name="Survey metres", do_init=False)
    layer.uv.foreach_set("vector", uv.ravel())


def rgb(vals):
    return tuple(
        ((v / 255 + 0.055) / 1.055) ** 2.4 if v > 10 else v / 3294.6 for v in vals[:3]
    ) + (1.0,)


def image(name):
    im = bpy.data.images.load(str(SURFACES / name), check_existing=True)
    if name.endswith(("_normal.jpg", "_roughness.jpg")):
        im.colorspace_settings.name = "Non-Color"
    return im


def surface(name, colour):
    c = rgb(TINTS.get(name, colour))
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = c
    nt = m.node_tree
    link = nt.links.new

    def node(typ, x, y):
        n = nt.nodes.new("ShaderNode" + typ)
        n.location = x, y
        return n

    def put(socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            link(value, socket)
        else:
            socket.default_value = value

    def mix(a, b, amount, x, y, op="MIX"):
        n = node("MixRGB", x, y)
        n.blend_type = op
        for v, key in ((amount, 0), (a, 1), (b, 2)):
            put(n.inputs[key], v)
        return n.outputs[0]

    def op(t, a, b, x, y):
        n = node("Math", x, y)
        n.operation = t
        put(n.inputs[0], a)
        put(n.inputs[1], b)
        return n.outputs[0]

    def ramp(src, stops, x, y):
        n = node("ValToRGB", x, y)
        for i, (pos, col) in enumerate(stops):
            e = n.color_ramp.elements[i] if i < 2 else n.color_ramp.elements.new(pos)
            e.position = pos
            e.color = (col, col, col, 1) if isinstance(col, (int, float)) else col
        link(src, n.inputs[0])
        return n.outputs[0]

    def noise(scale, detail, x, y, rough=0.64):
        n = node("TexNoise", x, y)
        link(coords.outputs["Object"], n.inputs[0])
        for k, v in [("Scale", scale), ("Detail", detail), ("Roughness", rough)]:
            n.inputs[k].default_value = v
        return n.outputs[0]

    bs = nt.nodes.get("Principled BSDF")
    bs.location = (1010, 250)
    nt.nodes.get("Material Output").location = (1380, 250)
    coords = node("TexCoord", -1570, 40)
    base = c
    normal = None
    rough = 0.66
    metal = 0
    kind = MAP.get(name)
    pane = "Glass" in name or name in (
        "Columbia_Reflections",
        "Lerner_Spandrel",
        "Lerner_Glazing",
    )
    if kind:

        def scan(suffix, y):
            n = node("TexImage", -1210, y)
            n.image = image(kind + "_" + suffix + ".jpg")
            link(coords.outputs["UV"], n.inputs[0])
            return n.outputs[0]

        diff = scan("color", 610)
        norm = scan("normal", 270)
        rgh = scan("roughness", -90)
        orig = rgb(INDEX[kind]["rgb"])
        gain = tuple(a / max(b, 0.01) for a, b in zip(c, orig))
        base = mix(diff, gain, 1, -730, 610, "MULTIPLY")
        if kind == "concrete":
            base = mix(base, c, 0.56, -490, 660)
        if kind == "limestone":
            base = mix(base, c, 0.34, -490, 660)
        macro = noise(0.22, 5, -1210, 1030)
        variation = ramp(
            macro,
            [
                (0.26, 0.63 if kind in ("pavers", "grass", "concrete") else 0.75),
                (0.74, 1.13),
            ],
            -850,
            1040,
        )
        base = mix(base, variation, 1, -195, 670, "MULTIPLY")
        nm = node("NormalMap", -680, 245)
        nm.inputs[0].default_value = {
            "brick": 0.8,
            "concrete": 0.23,
            "limestone": 0.44,
            "pavers": 0.82,
            "grass": 1.1,
            "marble": 0.29,
        }.get(kind, 0.78)
        link(norm, nm.inputs[1])
        normal = nm.outputs[0]
        rough = ramp(rgh, [(0.06, 0.25), (0.94, 0.87)], -675, -50)
        if kind in ("marble", "wood"):
            rough = op("MULTIPLY", rough, 0.65, -220, -50)
        if kind in ("pavers", "asphalt") and name != "Roof":
            # A broken thin film in low spots catches the buildings and the last sun.
            wet = noise(0.38, 6, -1200, -570, 0.59)
            mask = ramp(wet, [(0.421, 1.0), (0.50, 0.17), (0.59, 0.0)], -835, -540)
            rough = mix(rough, (0.047, 0.047, 0.047, 1), mask, 90, -258)
            base = mix(base, (0.34, 0.33, 0.31, 1), mask, 330, 610, "MULTIPLY")
            link(mask, bs.inputs["Coat Weight"])
            bs.inputs["Coat Roughness"].default_value = 0.055
            bs.inputs["Coat IOR"].default_value = 1.335
            g = node("NewGeometry", 290, -720)
            link(g.outputs["Normal"], bs.inputs["Coat Normal"])
        if kind == "concrete" and name not in ("Panel", "Sidewalk", "Grey"):
            # Soot and rain in the sheltered parts of narrow carved mouldings.
            ao = node("AmbientOcclusion", -170, 360)
            ao.samples = 3
            ao.inputs["Distance"].default_value = 0.43
            base = mix(base, ao.outputs[0], 0.45, 395, 380, "MULTIPLY")
        if name in (
            "Columbia_IndianaLimestone",
            "Columbia_AgedLimestone",
            "Columbia_Granite",
            "Band",
            "CutStone",
            "Limestone",
            "Ivory",
        ):
            # Porous limestone picks up rain runoff and sooty bands below each projecting lip.
            scale = node("VectorMath", -1190, -860)
            scale.operation = "MULTIPLY"
            link(coords.outputs["Object"], scale.inputs[0])
            scale.inputs[1].default_value = (6, 6, 0.61)
            streak = node("TexNoise", -890, -940)
            streak.inputs["Scale"].default_value = 1
            streak.inputs["Detail"].default_value = 5.1
            link(scale.outputs[0], streak.inputs["Vector"])
            pigment = ramp(
                streak.outputs[0],
                [(0.30, 0.53), (0.46, 0.89), (0.68, 1.085)],
                -550,
                -862,
            )
            base = mix(base, pigment, 0.67, 672, 438, "MULTIPLY")
        if name == "Columbia_IndianaLimestone":
            # The dome is considerably cooler and darker than the portico.
            axis = node("SeparateXYZ", -535, -1300)
            link(coords.outputs["Object"], axis.inputs[0])
            at_dome = op("GREATER_THAN", axis.outputs[2], 37.73, -235, -1310)
            base = mix(base, (0.50, 0.56, 0.66, 1), at_dome, 720, 787, "MULTIPLY")
    elif pane:
        # Dark insulated windows with slightly warped reflection of the facing court.
        base = tuple(k * 0.19 for k in c[:3]) + (1,)
        metal = 0.49
        rough = 0.078
        bs.inputs["IOR"].default_value = 1.51
        bs.inputs["Coat Weight"].default_value = 0.48
        bs.inputs["Coat Roughness"].default_value = 0.06
        w = node("Bump", 0, -210)
        w.inputs["Strength"].default_value = 0.48
        w.inputs["Distance"].default_value = 0.024
        link(noise(0.82, 2, -500, -210), w.inputs["Height"])
        normal = w.outputs[0]
        if name == "GlassGold":
            bs.inputs["Emission Color"].default_value = rgb((249, 169, 91))
            bs.inputs["Emission Strength"].default_value = 0.3
    elif name == "Water":
        base = rgb((21, 42, 46))
        metal = 0.13
        rough = 0.068
        bs.inputs["IOR"].default_value = 1.333
        bs.inputs["Coat Weight"].default_value = 0.68
        w = node("Bump", 0, -210)
        w.inputs["Distance"].default_value = 0.034
        w.inputs["Strength"].default_value = 0.38
        link(noise(7, 3, -520, -210), w.inputs["Height"])
        normal = w.outputs[0]
    elif name.startswith("Leaf"):
        base = ramp(
            noise(3, 2, -550, 410),
            [(0.18, tuple(k * 0.51 for k in c[:3]) + (1,)), (0.8, c)],
            -260,
            410,
        )
    elif (
        any(
            s in name
            for s in [
                "Copper",
                "Bronze",
                "Metal",
                "Iron",
                "Gilt",
                "Steel",
                "Aluminium",
                "GlazedTile",
                "TileHighlight",
            ]
        )
        or name == "Black"
    ):
        patina = "Bronze" in name or "Copper" in name
        metal = 0.63 if "FrenchBronze" in name else (0.55 if patina else 0.74)
        rough = 0.418 if patina else 0.31
        accent = rgb((54, 104, 92)) if patina else c
        base = ramp(
            noise(3.3, 6, -620, 450),
            [(0.25, tuple(k * 0.34 for k in c[:3]) + (1,)), (0.58, c), (0.76, accent)],
            -320,
            420,
        )
        w = node("Bump", 40, -210)
        w.inputs["Distance"].default_value = 0.0032
        w.inputs["Strength"].default_value = 0.34
        link(noise(38, 3, -480, -210), w.inputs["Height"])
        normal = w.outputs[0]
    if name in (
        "Glow",
        "Lamp",
        "Columbia_Opal",
        "Columbia_Transom",
        "Columbia_Parchment",
    ):
        bs.inputs["Emission Color"].default_value = c
        bs.inputs["Emission Strength"].default_value = (
            7.5 if name in ("Glow", "Lamp", "Columbia_Opal") else 1.82
        )
    for k, v in [
        ("Base Color", base),
        ("Metallic", metal),
        ("Roughness", rough),
        ("Normal", normal),
    ]:
        if v is not None:
            put(bs.inputs[k], v)
    return m


def metal_device(scene):
    devices = bpy.context.preferences.addons["cycles"].preferences
    try:
        devices.compute_device_type = "METAL"
        devices.refresh_devices()
        if any(d.type == "METAL" for d in devices.devices):
            for d in devices.devices:
                d.use = d.type == "METAL"
            scene.cycles.device = "GPU"
    except (TypeError, RuntimeError):
        scene.cycles.device = "CPU"
    print("Render device", scene.cycles.device, flush=True)


def daylight(scene, light):
    scene.world = bpy.data.worlds.new("Hudson | rain clearing")
    scene.world.use_nodes = True
    w = scene.world.node_tree
    bg = w.nodes.get("Background")
    bg.inputs["Strength"].default_value = 0.31
    tex = w.nodes.new("ShaderNodeTexEnvironment")
    tex.image = image("clouds.hdr")
    coord = w.nodes.new("ShaderNodeTexCoord")
    rotation = w.nodes.new("ShaderNodeVectorRotate")
    rotation.rotation_type = "Z_AXIS"
    rotation.inputs["Angle"].default_value = radians(74)
    coord.location = (-1310, 0)
    rotation.location = (-1050, 0)
    tex.location = (-790, 0)
    w.links.new(coord.outputs["Generated"], rotation.inputs["Vector"])
    w.links.new(rotation.outputs[0], tex.inputs[0])
    # Limit the HDR sun peak, then add one finite disc matching its direction for stable shadow sampling.
    clamp = w.nodes.new("ShaderNodeVectorMath")
    clamp.operation = "MINIMUM"
    clamp.inputs[1].default_value = (14, 13, 11)
    clamp.location = (-405, 0)
    w.links.new(tex.outputs[0], clamp.inputs[0])
    w.links.new(clamp.outputs[0], bg.inputs[0])
    path = w.nodes.new("ShaderNodeLightPath")
    path.location = (-820, 550)
    via = w.nodes.new("ShaderNodeMath")
    via.operation = "MULTIPLY_ADD"
    via.location = (-380, 480)
    w.links.new(path.outputs["Is Camera Ray"], via.inputs[0])
    via.inputs[1].default_value = 0.55
    via.inputs[2].default_value = 0.32
    w.links.new(via.outputs[0], bg.inputs["Strength"])
    sun = light(
        "Across the Hudson  |  16:12",
        "SUN",
        (-89, -54, 43),
        6.75,
        (1, 0.708, 0.404),
        0.021,
    )
    sun.rotation_euler = (
        Vector((0.79, 0.59, -0.414)).to_track_quat("-Z", "Y").to_euler()
    )
    return sun


def optics(scene):
    scene.view_layers[0].use_pass_mist = True
    mist = scene.world.mist_settings
    mist.start = 12
    mist.depth = 173
    mist.falloff = "LINEAR"
    tree = bpy.data.node_groups.new("Air and halation", "CompositorNodeTree")
    scene.compositing_node_group = tree
    tree.interface.new_socket(
        name="Image", in_out="OUTPUT", socket_type="NodeSocketColor"
    )
    src = tree.nodes.new("CompositorNodeRLayers")
    src.location = (-840, 50)
    amt = tree.nodes.new("ShaderNodeMath")
    amt.operation = "MULTIPLY"
    amt.location = (-600, -130)
    amt.inputs[1].default_value = 0.105
    tree.links.new(src.outputs["Mist"], amt.inputs[0])
    blend = tree.nodes.new("ShaderNodeMix")
    blend.data_type = "RGBA"
    blend.blend_type = "MIX"
    blend.location = (-340, 20)
    blend.inputs[7].default_value = (0.68, 0.71, 0.79, 1)
    tree.links.new(amt.outputs[0], blend.inputs[0])
    tree.links.new(src.outputs[0], blend.inputs[6])
    bloom = tree.nodes.new("CompositorNodeGlare")
    bloom.location = (-80, 20)
    if bloom.inputs.get("Type"):
        bloom.inputs["Type"].default_value = "Fog Glow"
        bloom.inputs["Threshold"].default_value = 1.22
        bloom.inputs["Strength"].default_value = 0.23
        bloom.inputs["Size"].default_value = 0.48
    else:
        bloom.glare_type = "FOG_GLOW"
        bloom.threshold = 1.22
        bloom.mix = -0.83
    tree.links.new(blend.outputs[2], bloom.inputs[0])
    out = tree.nodes.new("NodeGroupOutput")
    out.location = (240, 20)
    tree.links.new(bloom.outputs[0], out.inputs[0])
