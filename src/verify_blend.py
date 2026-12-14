"""Check the saved Blender edition in a new process without depending on working paths."""

import json
from pathlib import Path

import bpy

root = Path(__file__).resolve().parents[1]
model = json.loads((root / "data" / "plan.json").read_bytes())
scene = bpy.context.scene
missing = []
floor_count = 0
for entry in model:
    name = entry["name"]
    if not bpy.data.collections.get(name):
        missing.append(name)
    for level in entry["levels"]:
        obj = bpy.data.objects.get(f"{name} • Level {level}")
        if (
            not obj
            or obj.type != "MESH"
            or not obj.data.polygons
            or obj.get("Level") != level
        ):
            missing.append(f"{name} / {level}")
        floor_count += 1
assert not missing, missing
cameras = [obj.name for obj in scene.objects if obj.type == "CAMERA"]
images = [im for im in bpy.data.images if im.source == "FILE"]
assert all(im.packed_file for im in images) and len(images) >= 28
assert len(scene.timeline_markers) == len(cameras) and len(cameras) >= 40
if 'District SHA256' in scene:
    import gzip, os, hashlib
    dist = root / (os.environ.get('WEB_DIST') or 'web/dist')
    packet = (dist / 'assets/campus.bin').read_bytes()
    manifest = json.loads((root/'output/district/manifest.json').read_bytes())
    assert hashlib.sha256(packet).hexdigest() == manifest['sha256']['campus.bin']
    with gzip.open(dist / 'assets/campus.bin') as data:
        info = json.loads(data.read(int.from_bytes(data.read(4),'little')))
    trees,anchors = info['trees'],info['anchors']
else:
    canopy = next(m for m in json.loads((root/'output/scene.json').read_bytes())['meshes'] if 'trees' in m)
    trees,anchors = canopy['trees'],canopy['anchors']
from mathutils import Vector
assert len([o for o in scene.objects if o.name.startswith('Crown ')]) == len(anchors) > 0
for i,tree in enumerate(trees):
    for j in range(tree['count']):
        xyz = anchors[tree['first'] + j][:3]
        obj = scene.objects[f'Crown {i:03d}.{j:02d}']
        assert (obj.location-Vector(xyz)).length < .0001, obj.name
# Validate each continuous shot, including any camera switches within its range.
for start, end, name in [(1201, 1264, "On the walk"), (1265, 1320, "In bronze"), (1321, 1392, "The steps")]:
    assert not [m.name for m in scene.timeline_markers if start < m.frame <= end and m.camera and m.camera.name != name]
    for frame in (start, end):
        scene.frame_set(frame)
        assert scene.camera.name == name, (frame, scene.camera.name)
if "Broadway Gate" in cameras:
    for frame, name in [(1393, "Broadway Gate"), (1397, "Letters"), (1401, "Amsterdam Gate"), (1405, "Cherry Walk"), (1409, "Furnald Gate"), (1413, "South Court West"), (1417, "John Jay"), (1421, "Residence Wings"), (1425,"Pupin Terrace"), (1429,"Schapiro Court"), (1433,"Mudd Plaza"), (1437,"Science Walk"), (1441,"Wien Garden"), (1445,"Ancel Square"), (1449,"Revson"), (1453,"Townhouses"), (1457,"Wien Walk")]:
        scene.frame_set(frame)
        assert scene.camera.name == name and frame <= scene.frame_end, (frame, scene.camera.name)
assert not [
    o
    for o in scene.objects
    if o.type == "MESH" and o.data.materials and not all(o.data.materials)
]
counts = {m.name: sum(len(p.vertices) - 2 for p in m.polygons) for m in bpy.data.meshes}
report = {
    "campus_trees": len(trees),
    "crown_positions_checked": len(anchors),
    "buildings": len(model),
    "floor_objects": floor_count,
    "cameras": cameras,
    "timeline_end": scene.frame_end,
    "unique_triangles": sum(counts.values()),
    "instanced_triangles": sum(
        counts[obj.data.name] for obj in scene.objects if obj.type == "MESH"
    ),
    "materials": len(bpy.data.materials),
    "packed_images": len(images),
    "missing": missing,
}
print(report)
(Path(bpy.data.filepath).parent / "Blender-check.json").write_text(
    json.dumps(report, indent=2)
)
